"""Prepara evidências por execução. Não julga qualidade criativa."""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def nonempty(path):
    return path.is_file() and path.stat().st_size > 0


def watch_frames(report, directory):
    # Watch pode referenciar o índice global. Só aceite as cópias desta execução.
    names = sorted(set(re.findall(r"\bframe_\d+\.(?:jpe?g|png)\b", report, re.I)))
    if not names or any(not nonempty(directory / name) for name in names):
        return []
    return names


def call(*cmd):
    return subprocess.run([str(x) for x in cmd], capture_output=True,
                          encoding="utf8", errors="replace")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video", type=Path)
    p.add_argument("--segundos", type=float, required=True)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--sem-fala", action="store_true")
    mode.add_argument("--sem-audio", action="store_true")
    p.add_argument("--corte", type=float, action="append", default=[],
                   help="Segundo da transição. Repita para cada corte.")
    a = p.parse_args()
    if not math.isfinite(a.segundos) or a.segundos <= 0:
        p.error("Duração inválida")
    os.environ["PYTHONUTF8"] = "1"
    os.environ["PATH"] += os.pathsep + str(Path.home() / ".watch-skill" / "bin")
    if not a.video.is_file():
        p.error("Arquivo de vídeo inexistente")
    f = a.video.resolve(strict=True)
    if not shutil.which("ffprobe") or not shutil.which("ffmpeg"):
        p.error("FFmpeg e FFprobe são necessários")
    sha = digest(f)
    r = call("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f)
    if r.returncode:
        p.error("FFprobe não conseguiu ler a mídia: " + r.stderr[-500:])
    try:
        info = json.loads(r.stdout)
        videos = [x for x in info["streams"] if x["codec_type"] == "video"]
        audios = [x for x in info["streams"] if x["codec_type"] == "audio"]
        if len(videos) != 1 or videos[0].get("disposition", {}).get("attached_pic") or len(audios) > 1:
            p.error("Exporte um vídeo com uma faixa de imagem e no máximo uma faixa de áudio")
        v = videos[0]
        aud = bool(audios)
        duration = float(v.get("duration") or info["format"]["duration"])
        total = float(info["format"]["duration"])
        fps = float(Fraction(v["avg_frame_rate"]))
        if not all(math.isfinite(t) and t > 0 for t in (duration, total, fps)):
            raise ValueError
    except (StopIteration, KeyError, TypeError, ValueError, ZeroDivisionError):
        p.error("Sem vídeo, duração ou taxa de quadros válidos")
    if any(not 0 <= t < duration for t in a.corte):
        p.error("Corte fora do vídeo")

    # Uma execução nova nunca se apoia nos arquivos de outra (inclusive em caso de falha).
    out = Path(tempfile.mkdtemp(prefix=f"{f.stem}-qa-{sha[:10]}-", dir=f.parent))
    errors = []
    def write(name, data):
        (out / name).write_text(data, encoding="utf8")

    def evidence(name, *cmd, files=None):
        result = call(*cmd)
        found = list(files()) if files else [out / name]
        if result.returncode != 0 or not found or any(not nonempty(x) for x in found):
            errors.append("evidência incompleta: " + name)
            write(name + ".erro.txt", result.stderr[-2000:])
            return False
        return True

    if aud and a.sem_audio:
        errors.append("trilha de áudio inesperada")
    if any(abs(t - a.segundos) > 1 / fps + .001 for t in (duration, total)):
        errors.append("duração")
    if not aud and not a.sem_audio:
        errors.append("sem áudio")
    write("probe.json", json.dumps(info, indent=2))
    filters = ["-af", "silencedetect=n=-45dB:d=0.35,ebur128=peak=true:framelog=verbose"] if aud else []
    r = call("ffmpeg", "-hide_banner", "-nostats", "-xerror", "-i", f,
             "-vf", "blackdetect=d=0.015:pix_th=0.04,freezedetect=n=-55dB:d=0.6",
             *filters, "-f", "null", "-")
    write("decodificacao.txt", r.stderr)
    if r.returncode:
        errors.append("erro ao decodificar")
    events = []
    for label, key in [("preto", "black_start"), ("pausa visual", "freeze_start"), ("silêncio", "silence_start")]:
        for match in re.finditer(key + r"[:=]\s*([-+0-9.eE]+)", r.stderr):
            events.append(dict(tipo=label, segundo=float(match[1])))
    events.sort(key=lambda e: e["segundo"])

    def measure(pattern):
        found = re.findall(pattern, r.stderr)
        return float(found[-1]) if found and found[-1] not in ("-inf", "inf", "+inf") else None

    lufs = measure(r"\bI:\s+([-0-9.]+|[-+]?inf) LUFS")
    peak = measure(r"Peak:\s+([-0-9.]+|[-+]?inf) dBFS")
    if peak is not None and peak >= 0:
        errors.append("pico verdadeiro sem margem")
    boards = []
    for i, t in enumerate(sorted(set(a.corte)), 1):
        start = max(0, t - .25)
        name = f"corte-{i:02d}-{t:.3f}s.jpg"
        if evidence(name, "ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-i", f,
                    "-vf", "fps=30:start_time=0:round=up,scale=180:-2,tile=5x3:padding=2", "-frames:v", "1", "-q:v", "2", out/name):
            boards.append(dict(segundo=t, inicio=start, arquivo=name))
    evidence("inicio.jpg", "ffmpeg", "-loglevel", "error", "-y", "-i", f,
             "-frames:v", "1", out/"inicio.jpg")
    evidence("final.jpg", "ffmpeg", "-loglevel", "error", "-y", "-ss", str(max(0, duration-max(.2, 2/fps))),
             "-i", f, "-update", "1", out/"final.jpg")
    evidence("grade", "ffmpeg", "-loglevel", "error", "-y", "-i", f,
             "-vf", "fps=5:start_time=0:round=up,scale=216:-2,tile=5x4:padding=2", "-q:v", "2", out/"grade-%02d.jpg",
             files=lambda: out.glob("grade-*.jpg"))
    if aud:
        evidence("escuta.wav", "ffmpeg", "-loglevel", "error", "-y", "-i", f,
                 "-vn", "-ac", "1", "-ar", "24000", out/"escuta.wav")
    mode = "sem-fala" if a.sem_fala or not aud else "fala"
    watch_ok = False
    frames = []
    if shutil.which("watch-skill"):
        dr = call("watch-skill", "doctor", "--json")
        write("doctor.json", dr.stdout)
        if not dr.returncode:
            r = call("watch-skill", "watch", f, "--resolution", "432", "--max-frames", "60",
                     "--timestamps", "0," + str(max(0, duration-1/fps)), "--out-dir", out/"watch",
                     "--no-cache", *(["--no-whisper"] if mode == "sem-fala" else ["--word-timestamps"]))
            frames = watch_frames(r.stdout, out/"watch"/"frames")
            watch_ok = not r.returncode and "Indexed:" in r.stdout and bool(frames)
            write("watch.txt" if watch_ok else "watch-erro.txt", r.stdout+"\n"+r.stderr)
            if watch_ok:
                write("modo-watch.txt", mode)
    if not watch_ok:
        errors.append("Watch incompleto, conferir e usar MCP ou corrigir ambiente")
    try:
        unchanged = digest(f) == sha
    except OSError:
        unchanged = False
    if not unchanged:
        errors.append("mídia alterada durante a revisão")
    report = dict(arquivo=f.name, sha256=sha, segundos=duration, fps=fps, largura=v["width"],
                  altura=v["height"], audio=aud, alertas=errors, inspecionar=events, cortes=boards,
                  lufs=lufs, pico_dbtp=peak, watch_ok=watch_ok, quadros_watch=frames if watch_ok else [],
                  estado="Falta julgamento audiovisual", pasta=str(out))
    write("estado.json", json.dumps(report, indent=2, ensure_ascii=False))
    print(json.dumps(report, ensure_ascii=False))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
