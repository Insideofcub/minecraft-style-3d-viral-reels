"""Render the 34.6-second courtyard scene. Run from the repository root."""

import argparse
import json
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, features

FPS = 30
FRAMES = 1038
DURATION = FRAMES / FPS


def read_cues(path):
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not rows or rows[0][0] != 0:
        raise ValueError("First cue must start at 0")
    rows.append([DURATION, 0, "", ""])
    for row, nxt in zip(rows, rows[1:]):
        start, second, a, b = row
        if not (
            start < nxt[0]
            and isinstance(a, str)
            and isinstance(b, str)
            and (start <= second < nxt[0] if b else second == 0)
        ):
            raise ValueError(f"Invalid caption or timing: {row}")
    return rows


def audio_energy(path):
    pcm = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-t",
            str(DURATION),
            "-ar",
            "12000",
            "-ac",
            "1",
            "-f",
            "f32le",
            "-",
        ]
    )
    samples = np.frombuffer(pcm, dtype="<f4")
    windows = np.lib.stride_tricks.sliding_window_view(np.pad(samples, (0, 960)), 960)[
        ::240
    ]
    return np.sqrt((windows**2).mean(axis=1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio", type=Path)
    parser.add_argument("--captions", type=Path, default=Path("captions.json"))
    parser.add_argument("--sheet", action="store_true")
    parser.add_argument(
        "--frames",
        type=int,
        default=FRAMES,
        choices=None,
        help="Limit export to the first N frames",
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 1 <= args.frames <= FRAMES:
        parser.error("Choose 1 to 1038 frames")
    if not features.check("raqm"):
        parser.error("Install a Pillow build with RAQM for joined Hindi text")
    if not Path("raster.so").is_file():
        parser.error("Build the native renderer with make raster.so first")
    import film

    film.cues = read_cues(args.captions)
    if args.audio:
        film.energy = audio_energy(args.audio)
    dst = args.output or Path("output/preview.jpg" if args.sheet else "output/reel.mp4")
    if dst.exists():
        parser.error(f"{dst} already exists. Choose a new --output path.")
    dst.parent.mkdir(exist_ok=True, parents=True)
    if args.sheet:
        sheet = Image.new("RGB", (1080, 480))
        for i, t in enumerate([1.4, 10.4, 18.9, 32.66]):
            sheet.paste(
                film.frame(round(t * FPS)).resize((270, 480), Image.Resampling.LANCZOS),
                (270 * i, 0),
            )
        sheet.save(dst, quality=94)
    else:
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-n",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "720x1280",
            "-r",
            str(FPS),
            "-i",
            "-",
        ]
        if args.audio:
            cmd += [
                "-i",
                str(args.audio),
                "-map",
                "0:v",
                "-map",
                "1:a:0",
                "-af",
                "apad",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
            ]
        cmd += [
            "-t",
            str(args.frames / FPS),
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "19",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(dst),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            with proc.stdin:
                for i in range(args.frames):
                    proc.stdin.write(film.frame(i).tobytes())
            if proc.wait():
                raise RuntimeError("FFmpeg export failed")
    print(dst)


if __name__ == "__main__":
    main()
