"""Compara aberturas e cria provas locais do fim seguido do início. Python 3.11+."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess

os.environ["PATH"] += os.pathsep + str(Path.home() / ".watch-skill" / "bin")


def run(*args):
    proc = subprocess.run([str(a) for a in args], capture_output=True,
                          encoding="utf8", errors="replace")
    if proc.returncode:
        raise RuntimeError(proc.stderr[-1600:])
    return proc.stdout


def read(path):
    info = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format",
                          "-of", "json", path))
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    length = float(video.get("duration") or info["format"]["duration"])
    audio = any(s["codec_type"] == "audio" for s in info["streams"])
    return length, audio


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("videos", type=Path, nargs="+")
    p.add_argument("--saida", required=True, type=Path, help="Pasta nova para as provas")
    p.add_argument("--janela", type=float, default=3, help="Segundos de abertura")
    args = p.parse_args()
    if len(args.videos) > 2 or not .5 <= args.janela <= 10:
        p.error("Use um ou dois vídeos e uma janela entre 0,5 e 10 segundos.")
    sources = [v.resolve(strict=True) for v in args.videos]
    if len(set(sources)) != len(sources):
        p.error("Para uma versão só, passe o vídeo apenas uma vez.")
    infos = [read(v) for v in sources]
    window = min(args.janela, *(d for d, _ in infos))
    if not math.isfinite(window) or window < .5:
        p.error("É necessário ao menos meio segundo por vídeo.")
    edge = min(1, window/2)
    folder = args.saida
    folder.mkdir(parents=True, exist_ok=False)
    ff = ["ffmpeg", "-nostdin", "-v", "error", "-n"]
    canvas = "scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:(ow-iw)/2:(oh-ih)/2,setsar=1"
    report = {"janela_s": window, "emenda_s": edge, "versoes": {},
              "tempos_aproximados_s": [round(window*i/6, 3) for i in range(6)]}
    for tag, path, (length, audio) in zip("AB", sources, infos):
        report["versoes"][tag] = {"arquivo": path.name, "duracao_s": length, "audio": audio}
        # Amostra o primeiro quadro e mais cinco em intervalos iguais.
        vf = (f"fps=fps={6/window}:round=up:start_time=0,{canvas},scale=180:320,"
              "tile=6x1:padding=2:margin=2:color=0x252525")
        run(*ff, "-i", path, "-vf", vf, "-frames:v", "1", "-q:v", "2", folder/f"{tag}.jpg")
        # Duas leituras curtas evitam decodificar toda uma peça longa.
        filters = []
        streams = ""
        for i in range(2):
            filters.append(f"[{i}:v:0]trim=duration={edge},setpts=PTS-STARTPTS,"
                           f"fps=60,{canvas},format=yuv420p[v{i}]")
            streams += f"[v{i}]"
            if audio:
                filters.append(f"[{i}:a:0]asetpts=PTS-STARTPTS,aresample=48000,"
                               f"apad,atrim=duration={edge}[a{i}]")
                streams += f"[a{i}]"
        maps = ["-map", "[outv]"]
        if audio:
            maps.extend(["-map", "[outa]", "-c:a", "aac", "-b:a", "160k"])
        filters.append(streams+f"concat=n=2:v=1:a={int(audio)}[outv]"+("[outa]" if audio else ""))
        run(*ff, "-ss", length-edge, "-t", edge, "-i", path, "-t", edge, "-i", path,
            "-filter_complex", ";".join(filters), *maps, "-c:v", "libx264", "-preset", "veryfast",
            "-crf", 17, "-movflags", "+faststart", folder/f"{tag}-emenda.mp4")
    if len(sources)==2:
        run(*ff, "-i", folder/"A.jpg", "-i", folder/"B.jpg", "-filter_complex", "vstack",
            "-frames:v", "1", "-q:v", "2", folder/"aberturas.jpg")
    (folder/"ensaio.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
