"""clipforge - turn gameplay clips into vertical shorts in one command.

Takes any video (gameplay capture, stream VOD clip, phone footage) and
produces a 1080x1920 vertical video ready for TikTok / Reels / Shorts:

- center-crop to 9:16, or blur-fill so nothing gets cut off
- optional hook caption burned in at the top
- optional trim (start + duration)
- loudness normalization so clips don't blast or whisper

Requires ffmpeg on PATH. No other dependencies.

Examples:
    python clipforge.py boss-kill.mp4
    python clipforge.py boss-kill.mp4 --caption "MARGIT IN 30 SECONDS"
    python clipforge.py vod.mp4 --start 12:30 --duration 45 --blur-fill
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

WIDTH, HEIGHT = 1080, 1920


def escape_drawtext(text: str) -> str:
    """Escape text for ffmpeg's drawtext filter."""
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
    )


def build_filter(caption: str | None, blur_fill: bool) -> str:
    if blur_fill:
        # Blurred, scaled-up copy of the frame fills the background;
        # the full original frame sits sharp in the middle.
        base = (
            f"[0:v]split[a][b];"
            f"[a]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT},boxblur=40:2[bg];"
            f"[b]scale={WIDTH}:-2[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2"
        )
    else:
        base = (
            f"[0:v]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT}"
        )
    if caption:
        base += (
            f",drawtext=text='{escape_drawtext(caption)}'"
            f":fontsize=64:fontcolor=white:borderw=3:bordercolor=black"
            f":x=(w-text_w)/2:y=140"
        )
    return base + "[v]"


def build_command(args) -> list[str]:
    cmd = ["ffmpeg", "-y"]
    if args.start:
        cmd += ["-ss", args.start]
    cmd += ["-i", str(args.input)]
    if args.duration:
        cmd += ["-t", str(args.duration)]
    cmd += [
        "-filter_complex", build_filter(args.caption, args.blur_fill),
        "-map", "[v]",
        "-map", "0:a?",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k",
        "-movflags", "+faststart",
        str(args.output),
    ]
    return cmd


def default_output(input_path: Path) -> Path:
    return input_path.with_name(f"{input_path.stem}-vertical.mp4")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="clipforge",
        description="Turn a gameplay clip into a 1080x1920 vertical short.",
    )
    parser.add_argument("input", type=Path, help="input video file")
    parser.add_argument("-o", "--output", type=Path,
                        help="output file (default: <input>-vertical.mp4)")
    parser.add_argument("--caption", help="hook text burned in at the top")
    parser.add_argument("--start", help="trim start, e.g. 90 or 1:30")
    parser.add_argument("--duration", type=float,
                        help="trim length in seconds")
    parser.add_argument("--blur-fill", action="store_true",
                        help="blur-fill background instead of center-cropping")
    args = parser.parse_args(argv)

    if shutil.which("ffmpeg") is None:
        print("error: ffmpeg not found on PATH. Install it from ffmpeg.org.",
              file=sys.stderr)
        return 2
    if not args.input.exists():
        print(f"error: input file not found: {args.input}", file=sys.stderr)
        return 2
    if args.output is None:
        args.output = default_output(args.input)

    result = subprocess.run(build_command(args))
    if result.returncode != 0:
        print("error: ffmpeg failed - see output above.", file=sys.stderr)
        return result.returncode
    print(f"Done: {args.output} ({WIDTH}x{HEIGHT})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
