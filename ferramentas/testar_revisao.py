"""Regressões de evidência: arquivos reais e falhas controladas do Watch."""
import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--media", action="store_true", help="Exige FFmpeg e usa o MP4 público.")
parser.add_argument("--script", type=Path, default=ROOT/"skills/editing-skill/scripts/revisar.py")
args = parser.parse_args()
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("review", args.script)
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)
with tempfile.TemporaryDirectory(prefix="review-regression-") as tmp:
    folder = Path(tmp)
    # Texto sozinho não vale como evidência; bytes vazios e arquivo ausente tampouco.
    report = "Indexed: test\nframe_0000.jpg\nframe_0001.jpg\nframe_0000.jpg"
    assert review.watch_frames(report, folder) == []
    (folder/"frame_0000.jpg").write_bytes(b"fixture")
    (folder/"frame_0001.jpg").touch()
    assert review.watch_frames(report, folder) == []
    (folder/"frame_0001.jpg").write_bytes(b"fixture")
    assert review.watch_frames(report, folder) == ["frame_0000.jpg", "frame_0001.jpg"]
    assert review.watch_frames("Indexed: test", folder) == []
    if args.media:
        os.environ["PATH"] += os.pathsep + str(Path.home()/".watch-skill"/"bin")
        sample = folder/"sample.mp4"
        shutil.copyfile(ROOT/"exemplos/editing-skill/pulso.mp4", sample)
        sha = hashlib.sha256(sample.read_bytes()).hexdigest()
        real_call = review.call
        real_which = shutil.which

        def controlled_watch(*cmd):
            if cmd[0] == "watch-skill":
                if cmd[1] == "doctor":
                    return subprocess.CompletedProcess(cmd, 0, '{"ok":true}', "")
                # Watch afirma sucesso, mas não escreveu as imagens. Não deve passar.
                return subprocess.CompletedProcess(cmd, 0, report, "")
            return real_call(*cmd)

        def controlled_which(name):
            return "mock-watch" if name == "watch-skill" else real_which(name)

        def run(path, *extra, failed_image=False):
            def command(*cmd):
                if failed_image and str(cmd[-1]).endswith("inicio.jpg"):
                    return subprocess.CompletedProcess(cmd, 0, "", "")
                return controlled_watch(*cmd)

            output = io.StringIO()
            with patch.object(sys, "argv", ["revisar.py", str(path), "--segundos", "6", *extra]), \
                 patch.object(review, "call", command), patch.object(review.shutil, "which", controlled_which), \
                 contextlib.redirect_stdout(output):
                code = review.main()
            data = json.loads(output.getvalue())
            return code, data

        status, a = run(sample, "--sem-fala", "--corte", "2", "--corte", "4")
        assert status == 1 and not a["watch_ok"] and a["quadros_watch"] == []
        assert any("Watch incompleto" in e for e in a["alertas"])
        first = Path(a["pasta"])
        assert (first/"watch-erro.txt").is_file()
        assert not (first/"watch.txt").exists()
        assert len(a["cortes"]) == 2 and all((first/x["arquivo"]).stat().st_size for x in a["cortes"])
        first_report = (first/"estado.json").read_bytes()
        # Simule material antigo que uma implementação ingênua reutilizaria.
        (first/"watch.txt").write_text(report, encoding="utf8")
        (first/"modo-watch.txt").write_text("sem-fala", encoding="utf8")
        status, b = run(sample, "--sem-fala", "--corte", "1", failed_image=True)
        second = Path(b["pasta"])
        assert status == 1 and second != first and not b["watch_ok"]
        assert (first/"estado.json").read_bytes() == first_report
        assert not (second/"inicio.jpg").exists()
        assert not (second/"watch.txt").exists()
        assert any("inicio.jpg" in e for e in b["alertas"])
        assert len(b["cortes"]) == 1
        assert hashlib.sha256(sample.read_bytes()).hexdigest() == sha
        silent = folder/"silent.mp4"
        subprocess.run([real_which("ffmpeg"), "-v", "error", "-i", str(sample),
                        "-an", "-c:v", "copy", str(silent)], check=True)
        _, missing = run(silent, "--sem-fala")
        assert not missing["audio"] and "sem áudio" in missing["alertas"]
        _, requested = run(silent, "--sem-audio")
        assert not requested["audio"] and "sem áudio" not in requested["alertas"]
        assert requested["lufs"] is None and requested["pico_dbtp"] is None
        assert not (Path(requested["pasta"])/"escuta.wav").exists()
        _, unexpected = run(sample, "--sem-audio")
        assert "trilha de áudio inesperada" in unexpected["alertas"]
        # Pré-verificação: argumentos ruins não criam nem modificam evidências.
        n = len(list(folder.glob("sample-qa-*")))
        for extra in (["--corte", "nan"], ["--corte", "6"], ["--sem-audio", "--sem-fala"]):
            p = subprocess.run([sys.executable, str(args.script.resolve()), str(sample),
                                "--segundos", "6", *extra], capture_output=True)
            assert p.returncode == 2
        assert len(list(folder.glob("sample-qa-*"))) == n
print("Regressões de evidência verificadas" + (" com MP4 real." if args.media else "."))
