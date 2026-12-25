"""Teste dos arquivos distribuídos em uma pasta vazia. --watch exige o ambiente audiovisual."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--watch", action="store_true", help="Testa também o exemplo público com Watch.")
parser.add_argument("--referencia-lens", type=Path,
                    help="MP4 aprovado local, não distribuído; testa a referência exata.")
args = parser.parse_args()
if args.referencia_lens:
    ref = args.referencia_lens.resolve(strict=True)
    with ref.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == (
            "49229b55ec95e448034f51e093d7bd37e09fc548fb99441c5089c2c6b99b4e58"
        ), "Arquivo diferente da referência aprovada."


def run(script, *args, code=0):
    proc = subprocess.run([sys.executable, str(script), *args], cwd=tmp,
                          capture_output=True, encoding="utf8", errors="replace")
    assert proc.returncode == code, (proc.stdout, proc.stderr)
    return proc.stdout


with tempfile.TemporaryDirectory(prefix="editing skill ") as folder:
    tmp = Path(folder)
    with ZipFile(root / "dist/editing-skill.skill") as pkg:
        assert pkg.testzip() is None
        pkg.extractall(tmp)
    skill = tmp / "editing-skill"
    with ZipFile(root / "dist/editing-skill-chatgpt.zip") as kit:
        assert kit.testzip() is None
        for item in ("references/montagem.md", "references/narrativa.md", "references/google-lens.md", "scripts/ensaio.py",
                     "scripts/efeitos.py", "scripts/revisar.py"):
            assert kit.read("conhecimento/" + Path(item).name) == (skill / item).read_bytes()
    sfx = skill / "scripts/efeitos.py"
    review = skill / "scripts/revisar.py"
    trial = skill / "scripts/ensaio.py"
    subprocess.run([sys.executable, str(root/"ferramentas/testar_revisao.py"),
                    "--script", str(review), *(["--media"] if args.watch else [])], check=True)
    run(trial, "--help")
    run(review, "--help")
    run(sfx, "sons.wav", "--segundos", "3", "--evento", "0:toque:-8",
        "--evento", "1:passagem:-9", "--evento", "1:impacto:-9", "--evento", "2:brilho:-8")
    with wave.open(str(tmp / "sons.wav")) as wav:
        assert wav.getframerate() == 48000 and wav.getnframes() == 144000
        assert wav.getnchannels() == 1 and wav.getsampwidth() == 2
        for second in range(3):
            assert any(wav.readframes(4800))
            wav.readframes(43200)
    run(sfx, "erro.wav", "--segundos", "1", "--evento", "0:passagem:-9", code=2)
    assert not (tmp / "erro.wav").exists()
    if args.watch:
        shutil.copy(root / "exemplos/editing-skill/pulso.mp4", tmp)
        ffmpeg = shutil.which("ffmpeg") or str(Path.home()/".watch-skill"/"bin"/
                                             ("ffmpeg.exe" if sys.platform=="win32" else "ffmpeg"))
        subprocess.run([ffmpeg, "-v", "error", "-i", "pulso.mp4", "-t", "2", "-an",
                        "-vf", "hflip", "alternativa.mp4"], cwd=tmp, check=True)
        data = json.loads(run(trial, "pulso.mp4", "alternativa.mp4", "--saida", "teste"))
        assert data["janela_s"] == 2 and data["versoes"]["A"]["audio"]
        assert not data["versoes"]["B"]["audio"]
        for name in ("aberturas.jpg", "A-emenda.mp4", "B-emenda.mp4"):
            assert (tmp / "teste" / name).stat().st_size > 0
        run(trial, "pulso.mp4", "pulso.mp4", "--saida", "erro", code=2)
        result = json.loads(run(review, "pulso.mp4", "--segundos", "6",
                                "--sem-fala", "--corte", "2", "--corte", "4"))
        assert not result["alertas"] and len(result["cortes"]) == 2
        assert result["watch_ok"] and result["quadros_watch"]
        assert all((Path(result["pasta"]) / row["arquivo"]).stat().st_size
                   for row in result["cortes"])
        assert "silêncio" in {e["tipo"] for e in result["inspecionar"]}
        print("Watch e duas grades de corte verificados.")
    if args.referencia_lens:
        # O teste usa a referência autorizada localmente e não altera o original.
        local = tmp / "referencia.mp4"
        shutil.copyfile(ref, local)
        result = json.loads(run(review, str(local), "--segundos", "10", "--corte", "2.04",
                                "--corte", "3.9", "--corte", "5.525", "--corte", "7.38"))
        assert not result["alertas"] and result["watch_ok"] and result["quadros_watch"]
        assert (result["largura"], result["altura"], result["fps"], result["segundos"]) == (1080, 1920, 60, 10)
        assert result["audio"]
        assert abs(result["lufs"] + 16) <= 0.2
        assert abs(result["pico_dbtp"] + 2.1) <= 0.2
        assert len(result["cortes"]) == 4
        assert all((Path(result["pasta"]) / row["arquivo"]).stat().st_size > 0 for row in result["cortes"])
        assert result["estado"] == "Falta julgamento audiovisual"
        print("Referência aprovada: mídia, mixagem e quatro cortes verificados. Julgamento editorial separado.")
    print("Pacotes e efeitos verificados.")
