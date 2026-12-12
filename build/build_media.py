"""Compress decoration videos for the website and write gallery.json.

Usage: python build/build_media.py <source Decoration dir> <site root>
The source folder is only read, never modified.
"""
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
MAX_BYTES = 6 * 1024 * 1024
MAX_SECONDS = 60
ORDER = [
    "wedding-decoration", "birthday-decoration", "name-ceremony", "javal-decoration",
    "couple-entry", "baby-welcome", "baby-shower", "haldi-decoration",
    "mehandi-decoration", "anniversary", "car-decoration",
]
SCALE = "scale='if(gt(iw,ih),min(720,iw),-2)':'if(gt(iw,ih),-2,min(720,ih))'"


def _base(folder_name: str) -> str:
    name = folder_name.split(" _ ")[0]
    name = name.encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", name).strip()


def slugify(folder_name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", _base(folder_name).lower()).strip("-")


def label_for(folder_name: str) -> str:
    return _base(folder_name).title()


def _encode(src: Path, dst: Path, crf: int) -> bool:
    cmd = [FFMPEG, "-y", "-loglevel", "error", "-i", str(src), "-t", str(MAX_SECONDS),
           "-vf", SCALE, "-c:v", "libx264", "-crf", str(crf), "-preset", "medium",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(dst)]
    return subprocess.run(cmd, capture_output=True).returncode == 0


def _poster(video: Path, dst: Path) -> bool:
    for ss in ("3", "1", "0"):
        cmd = [FFMPEG, "-y", "-loglevel", "error", "-ss", ss, "-i", str(video),
               "-frames:v", "1", "-q:v", "4", str(dst)]
        if subprocess.run(cmd, capture_output=True).returncode == 0 and dst.exists():
            return True
    return False


def _process(src: Path, tmp_mp4: Path) -> bool:
    if not _encode(src, tmp_mp4, 28):
        tmp_mp4.unlink(missing_ok=True)
        print(f"  skipped (ffmpeg failed): {src.name}")
        return False
    if tmp_mp4.stat().st_size > MAX_BYTES and not _encode(src, tmp_mp4, 33):
        tmp_mp4.unlink(missing_ok=True)
        print(f"  skipped (re-encode failed): {src.name}")
        return False
    if not _poster(tmp_mp4, tmp_mp4.with_suffix(".jpg")):
        tmp_mp4.unlink(missing_ok=True)
        print(f"  skipped (no poster): {src.name}")
        return False
    return True


def _sort_key(slug: str):
    return (ORDER.index(slug), "") if slug in ORDER else (len(ORDER), slug)


def build(src_dir: Path, out_dir: Path) -> list[dict]:
    src_dir, out_dir = Path(src_dir), Path(out_dir)
    media = out_dir / "media"
    if media.exists():
        shutil.rmtree(media)
    groups, labels = {}, {}  # keyed by slug, so folders with the same slug merge
    for i, folder in enumerate(sorted(p for p in src_dir.iterdir() if p.is_dir()), 1):
        videos = sorted(folder.glob("*.mp4"))
        if videos:
            slug = slugify(folder.name) or f"cat-{i}"
            groups.setdefault(slug, []).extend(videos)
            labels.setdefault(slug, label_for(folder.name) or "Decoration")

    jobs = []
    for slug, videos in groups.items():
        target = media / slug
        target.mkdir(parents=True, exist_ok=True)
        jobs += [(v, target / f"tmp-{i:02d}.mp4") for i, v in enumerate(videos, 1)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        ok = dict(zip([j[1] for j in jobs], pool.map(lambda j: _process(*j), jobs)))

    manifest = []
    for slug in groups:
        target = media / slug
        entries = []
        for tmp in sorted(target.glob("tmp-*.mp4")):
            if not ok.get(tmp):
                continue
            n = f"{len(entries) + 1:02d}"
            tmp.rename(target / f"{n}.mp4")
            tmp.with_suffix(".jpg").rename(target / f"{n}.jpg")
            entries.append({"src": f"media/{slug}/{n}.mp4", "poster": f"media/{slug}/{n}.jpg"})
        if entries:
            manifest.append({"slug": slug, "label": labels[slug], "videos": entries})
        else:
            shutil.rmtree(target)
    manifest.sort(key=lambda e: _sort_key(e["slug"]))
    (out_dir / "gallery.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    result = build(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f"{sum(len(e['videos']) for e in result)} videos in {len(result)} categories")
