import json
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

sys.path.insert(0, str(Path(__file__).parent))
from build_media import build, label_for, slugify  # noqa: E402

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def make_clip(path: Path):
    subprocess.run(
        [FFMPEG, "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=1280x720:rate=25",
         "-t", "2", "-pix_fmt", "yuv420p", str(path)],
        check=True,
    )


def test_slugify():
    assert slugify("Car decoration 🚗") == "car-decoration"
    assert slugify("Baby shower _ dohaljevan") == "baby-shower"
    assert slugify("name ceremony _ bars") == "name-ceremony"
    assert slugify("Anniversary ♥️") == "anniversary"


def test_label_for():
    assert label_for("Wedding decoration 🌸") == "Wedding Decoration"
    assert label_for("Baby shower _ dohaljevan") == "Baby Shower"


def test_build(tmp_path):
    src = tmp_path / "src"
    folder = src / "Car decoration 🚗"
    folder.mkdir(parents=True)
    make_clip(folder / "Video-693.mp4")
    make_clip(folder / "Video-693(1).mp4")
    (folder / "broken.mp4").write_bytes(b"not a video")
    out = tmp_path / "out"

    manifest = build(src, out)

    assert len(manifest) == 1
    entry = manifest[0]
    assert entry["slug"] == "car-decoration"
    assert entry["label"] == "Car Decoration"
    assert len(entry["videos"]) == 2
    for n in ("01", "02"):
        assert (out / "media" / "car-decoration" / f"{n}.mp4").stat().st_size > 0
        assert (out / "media" / "car-decoration" / f"{n}.jpg").stat().st_size > 0
    assert entry["videos"][0] == {"src": "media/car-decoration/01.mp4", "poster": "media/car-decoration/01.jpg"}
    assert json.loads((out / "gallery.json").read_text(encoding="utf-8")) == manifest


def test_folders_with_same_slug_merge(tmp_path):
    src = tmp_path / "src"
    for name in ("Car decoration 🚗", "Car decoration _ extra"):
        (src / name).mkdir(parents=True)
        make_clip(src / name / "a.mp4")
    out = tmp_path / "out"

    manifest = build(src, out)

    assert [e["slug"] for e in manifest] == ["car-decoration"]
    assert len(manifest[0]["videos"]) == 2
    assert (out / "media" / "car-decoration" / "02.mp4").exists()
