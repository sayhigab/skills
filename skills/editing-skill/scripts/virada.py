"""Compare três momentos de um mesmo corte em escala de celular."""
import argparse
import math
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("tempos", type=float, nargs=3, metavar="SEG")
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    a, b, c = args.tempos
    if not (0 <= a < b < c and math.isfinite(c)):
        parser.error("Use três tempos crescentes, em segundos, a partir de zero.")
    if args.saida.suffix.lower() != ".png" or args.saida.exists():
        parser.error("Escolha um novo arquivo .png.")
    ff = ["ffmpeg", "-nostdin", "-v", "error", "-n"]
    with TemporaryDirectory() as tmp:
        inputs = []
        for i, t in enumerate(args.tempos):
            frame = Path(tmp) / f"{i}.png"
            subprocess.run(ff + ["-ss", str(t), "-i", str(args.video.resolve()),
                                 "-map", "0:v:0", "-frames:v", "1", "-vf",
                                 "scale=225:400:force_original_aspect_ratio=decrease,"
                                 "pad=225:400:(ow-iw)/2:(oh-ih)/2,setsar=1,format=rgb24",
                                 str(frame)], check=True)
            if not frame.is_file():
                parser.error(f"Sem quadro em {t}s. Confira a duração.")
            inputs.extend(["-i", str(frame)])
        subprocess.run(ff + inputs + ["-filter_complex", "hstack=inputs=3",
                                      "-frames:v", "1", str(args.saida.resolve())], check=True)
    print(args.saida, " | ".join(f"{t:g}s" for t in args.tempos))


if __name__ == "__main__":
    main()
