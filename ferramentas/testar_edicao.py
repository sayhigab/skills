"""Teste dos arquivos distribuídos em uma pasta vazia. --watch exige o ambiente audiovisual."""
import json
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1]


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
        for item in ("references/montagem.md", "scripts/efeitos.py", "scripts/revisar.py"):
            assert kit.read("conhecimento/" + Path(item).name) == (skill / item).read_bytes()
    sfx = skill / "scripts/efeitos.py"
    review = skill / "scripts/revisar.py"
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
    if "--watch" in sys.argv:
        shutil.copy(root / "exemplos/editing-skill/pulso.mp4", tmp)
        result = json.loads(run(review, "pulso.mp4", "--segundos", "6",
                                "--sem-fala", "--corte", "2", "--corte", "4"))
        assert not result["alertas"] and len(result["cortes"]) == 2
        assert all((Path(result["pasta"]) / row["arquivo"]).stat().st_size
                   for row in result["cortes"])
        assert "silêncio" in {e["tipo"] for e in result["inspecionar"]}
        print("Watch e duas grades de corte verificados.")
    print("Pacotes e efeitos verificados.")
