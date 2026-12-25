import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from clipforge import build_filter, default_output, escape_drawtext


def test_center_crop_filter():
    f = build_filter(None, blur_fill=False)
    assert "crop=1080:1920" in f
    assert f.endswith("[v]")


def test_blur_fill_filter():
    f = build_filter(None, blur_fill=True)
    assert "boxblur" in f
    assert "overlay" in f


def test_caption_is_added_and_escaped():
    f = build_filter("IT'S OVER: 30s", blur_fill=False)
    assert "drawtext" in f
    assert "IT\\'S OVER\\: 30s" in f


def test_escape_drawtext():
    assert escape_drawtext("a:b'c%d") == "a\\:b\\'c\\%d"


def test_default_output_name():
    assert default_output(Path("boss-kill.mp4")) == Path("boss-kill-vertical.mp4")
