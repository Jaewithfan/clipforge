# clipforge

Turn gameplay clips into vertical shorts in **one command**.

Every gamer who posts TikToks/Reels/Shorts does the same dance: open an
editor, crop to 9:16, add a hook caption, fix the volume, export.
clipforge does all of it from the terminal:

```bash
python clipforge.py boss-kill.mp4 --caption "MARGIT IN 30 SECONDS"
# Done: boss-kill-vertical.mp4 (1080x1920)
```

## Features

- **1080x1920 output**, ready for TikTok / Reels / Shorts
- **Center-crop** to 9:16, or `--blur-fill` so nothing gets cut off
- **Hook caption** burned in at the top with `--caption`
- **Trim** with `--start` and `--duration` (clip straight from a VOD)
- **Loudness normalization** so your clip isn't blasting or whispering
- Zero dependencies beyond [ffmpeg](https://ffmpeg.org)

## Examples

```bash
# Basic vertical conversion
python clipforge.py clip.mp4

# Blur-fill background (keeps the full frame, great for HUD-heavy games)
python clipforge.py clip.mp4 --blur-fill

# Pull 45 seconds from a stream VOD, starting at 12:30
python clipforge.py vod.mp4 --start 12:30 --duration 45

# Custom output name
python clipforge.py clip.mp4 -o final.mp4
```

## Requirements

- Python 3.10+
- ffmpeg on your PATH

## Roadmap

- Auto-captions (speech-to-text, burned in)
- Facecam + gameplay stacked layout
- Batch mode for a folder of clips
- Caption style presets

## Tests

```bash
python -m pytest tests
```

## License

MIT
