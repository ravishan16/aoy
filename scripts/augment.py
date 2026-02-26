#!/usr/bin/env python3
"""
AOY Audiobook Augmentor
=======================
Merges individual MP3 chapter files into a single .m4b audiobook with:
  - Embedded chapter markers for player navigation
  - Cover art
  - Rich metadata (album, artist, language, etc.)

Usage:
    python scripts/augment.py --language tamil
    python scripts/augment.py --language tamil --quality low     # ~160 MB (vs ~640 MB default)
    python scripts/augment.py --language tamil --input-dir raw_audio
    python scripts/augment.py --language tamil --mp3-only        # tag MP3s in-place instead

Requirements:
    - ffmpeg & ffprobe on PATH
    - pip install mutagen
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Quality presets — estimated sizes for ~23 hours of speech audio
# ---------------------------------------------------------------------------

QUALITY_PRESETS = {
    "high": {
        "bitrate": "64k",
        "sample_rate": "44100",
        "description": "Best quality (mono AAC 64k/44.1kHz)",
        "est_size": "~640 MB",
    },
    "medium": {
        "bitrate": "48k",
        "sample_rate": "44100",
        "description": "Good quality, 25% smaller (mono AAC 48k/44.1kHz)",
        "est_size": "~480 MB",
    },
    "low": {
        "bitrate": "32k",
        "sample_rate": "22050",
        "description": "Smaller file, still clear speech (mono AAC 32k/22kHz)",
        "est_size": "~320 MB",
    },
    "tiny": {
        "bitrate": "24k",
        "sample_rate": "22050",
        "description": "Smallest file, acceptable for speech (mono AAC 24k/22kHz)",
        "est_size": "~240 MB",
    },
}


def _run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    """Run a subprocess, printing the command for transparency."""
    print(f"  → {' '.join(cmd[:6])}{'…' if len(cmd) > 6 else ''}")
    return subprocess.run(cmd, check=True, **kwargs)


def _probe_duration_ms(filepath: str | Path) -> int:
    """Return the duration of an audio file in milliseconds using ffprobe."""
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            str(filepath),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(result.stdout)
    seconds = float(info["format"]["duration"])
    return int(seconds * 1000)


def _find_mp3(filename: str, search_dirs: list[Path]) -> Path | None:
    """Locate an MP3 file across multiple directories."""
    for d in search_dirs:
        candidate = d / filename
        if candidate.exists():
            return candidate
    return None


# ---------------------------------------------------------------------------
# Core pipeline
# ---------------------------------------------------------------------------

def load_metadata(language: str) -> dict:
    """Load and validate data/<language>/metadata.json."""
    meta_path = ROOT_DIR / "data" / language / "metadata.json"
    if not meta_path.exists():
        sys.exit(f"ERROR: metadata not found at {meta_path}")
    with open(meta_path, encoding="utf-8") as f:
        meta = json.load(f)

    required_keys = {"album", "artist", "language", "chapters"}
    missing = required_keys - set(meta.keys())
    if missing:
        sys.exit(f"ERROR: metadata.json missing keys: {missing}")
    if not meta["chapters"]:
        sys.exit("ERROR: metadata.json has no chapters")

    return meta


def resolve_input_dirs(language: str, explicit_dir: str | None) -> list[Path]:
    """
    Build a list of directories to search for MP3 files.
    Priority: --input-dir flag > raw_audio/ > aoy-<lang>-* folders.
    """
    dirs: list[Path] = []

    if explicit_dir:
        p = Path(explicit_dir)
        if not p.is_absolute():
            p = ROOT_DIR / p
        if p.is_dir():
            dirs.append(p)
        else:
            sys.exit(f"ERROR: supplied --input-dir '{explicit_dir}' does not exist")
        return dirs

    # Convention: raw_audio/ flat folder
    raw = ROOT_DIR / "raw_audio"
    if raw.is_dir():
        dirs.append(raw)

    # Convention: aoy-<language>-N/ folders from ZIP extraction
    for folder in sorted(ROOT_DIR.glob(f"aoy-{language}-*")):
        if folder.is_dir():
            dirs.append(folder)

    if not dirs:
        sys.exit(
            f"ERROR: No audio directories found. "
            f"Place MP3s in raw_audio/ or aoy-{language}-*/ folders."
        )
    return dirs


def resolve_files(chapters: list[dict], search_dirs: list[Path]) -> list[Path]:
    """Map each chapter entry to an actual file on disk."""
    resolved: list[Path] = []
    missing: list[str] = []
    for ch in chapters:
        path = _find_mp3(ch["file"], search_dirs)
        if path is None:
            missing.append(ch["file"])
        else:
            resolved.append(path)
    if missing:
        sys.exit(
            f"ERROR: {len(missing)} MP3 file(s) not found:\n"
            + "\n".join(f"  - {m}" for m in missing)
        )
    return resolved


def build_m4b(
    meta: dict,
    files: list[Path],
    language: str,
    output_path: Path,
    quality: str = "high",
    bitrate_override: str | None = None,
) -> None:
    """Concatenate MP3s → single AAC M4B with chapters & cover art."""

    cover_path = ROOT_DIR / "data" / language / f"aoy_{language}_cover.png"
    has_cover = cover_path.exists()

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # --- 1. Build concat list -------------------------------------------
        concat_file = tmp / "concat.txt"
        with open(concat_file, "w", encoding="utf-8") as f:
            for p in files:
                escaped = str(p).replace("'", "'\\''")
                f.write(f"file '{escaped}'\n")

        # --- 2. Probe durations for chapter marks ---------------------------
        print("\n[1/4] Probing chapter durations …")
        durations_ms: list[int] = []
        for i, p in enumerate(files):
            dur = _probe_duration_ms(p)
            durations_ms.append(dur)
            title = meta["chapters"][i]["title"]
            mins, secs = divmod(dur // 1000, 60)
            hrs, mins = divmod(mins, 60)
            print(f"  Track {i+1:02d}  {hrs:02d}:{mins:02d}:{secs:02d}  {title}")

        total_ms = sum(durations_ms)
        total_secs = total_ms // 1000
        hrs, rem = divmod(total_secs, 60 * 60)
        mins, secs = divmod(rem, 60)
        print(f"\n  Total duration: {hrs:02d}:{mins:02d}:{secs:02d}")

        # --- 3. Write FFMETADATA -------------------------------------------
        print("\n[2/4] Generating chapter metadata …")
        ffmeta_file = tmp / "FFMETADATAFILE"
        with open(ffmeta_file, "w", encoding="utf-8") as f:
            f.write(";FFMETADATA1\n")
            f.write(f"title={meta['album']}\n")
            f.write(f"artist={meta['artist']}\n")
            f.write(f"album={meta['album']}\n")
            if meta.get("year"):
                f.write(f"date={meta['year']}\n")
            if meta.get("publisher"):
                f.write(f"publisher={meta['publisher']}\n")
            f.write(f"genre=Audiobook\n")
            f.write("\n")

            start = 0
            for i, ch in enumerate(meta["chapters"]):
                end = start + durations_ms[i]
                f.write("[CHAPTER]\n")
                f.write("TIMEBASE=1/1000\n")
                f.write(f"START={start}\n")
                f.write(f"END={end}\n")
                f.write(f"title={ch['title']}\n")
                f.write("\n")
                start = end

        # --- 4. Concatenate + encode to M4B --------------------------------
        print("\n[3/4] Encoding audiobook (this may take several minutes) …")

        # First: concat MP3s into a single intermediate file
        intermediate = tmp / "combined.mp3"
        _run([
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(concat_file),
            "-c", "copy",
            str(intermediate),
        ])

        # Second: encode to AAC M4B with chapters (and optional cover art)
        #
        # For cover art in M4B (ipod muxer), we must use MJPEG — not PNG/H264.
        # Convert the cover to JPEG first if it's a PNG.
        cover_jpg = None
        if has_cover:
            cover_jpg = tmp / "cover.jpg"
            _run([
                "ffmpeg", "-y",
                "-i", str(cover_path),
                str(cover_jpg),
            ])

        ffmpeg_cmd = [
            "ffmpeg", "-y",
            "-i", str(intermediate),
            "-i", str(ffmeta_file),
        ]

        if cover_jpg and cover_jpg.exists():
            ffmpeg_cmd += ["-i", str(cover_jpg)]

        ffmpeg_cmd += ["-map_metadata", "1"]

        if cover_jpg and cover_jpg.exists():
            # Map audio from input 0, cover from input 2
            ffmpeg_cmd += [
                "-map", "0:a",
                "-map", "2:v",
                "-c:v", "copy",
                "-disposition:v:0", "attached_pic",
            ]
        else:
            ffmpeg_cmd += ["-map", "0:a"]

        preset = QUALITY_PRESETS[quality]
        actual_bitrate = bitrate_override if bitrate_override else preset["bitrate"]
        actual_sample_rate = preset["sample_rate"]

        ffmpeg_cmd += [
            "-c:a", "aac",
            "-b:a", actual_bitrate,
            "-ar", actual_sample_rate,
            "-ac", "1",          # mono for speech
            "-movflags", "+faststart",
            str(output_path),
        ]

        _run(ffmpeg_cmd)

    print(f"\n[4/4] Done! Audiobook saved to:\n  {output_path}")
    size_mb = output_path.stat().st_size / (1024 * 1024)
    print(f"  Size: {size_mb:.1f} MB")


def tag_mp3s(meta: dict, files: list[Path]) -> None:
    """Tag individual MP3 files with proper metadata using mutagen."""
    try:
        from mutagen.mp3 import MP3
        from mutagen.id3 import (
            ID3, TIT2, TPE1, TALB, TRCK, TCON, TDRC, TPUB, TLAN, APIC,
        )
    except ImportError:
        sys.exit("ERROR: mutagen not installed. Run: pip install mutagen")

    language = meta["language"]
    cover_path = ROOT_DIR / "data" / language.lower() / f"aoy_{language.lower()}_cover.png"
    cover_data = None
    if cover_path.exists():
        cover_data = cover_path.read_bytes()

    print(f"\nTagging {len(files)} MP3 files …")
    for i, filepath in enumerate(files):
        ch = meta["chapters"][i]
        audio = MP3(str(filepath))

        # Clear existing tags, start fresh
        audio.clear()
        audio.save()

        audio = MP3(str(filepath))
        if audio.tags is None:
            audio.add_tags()

        audio.tags.add(TIT2(encoding=3, text=[ch["title"]]))
        audio.tags.add(TPE1(encoding=3, text=[meta["artist"]]))
        audio.tags.add(TALB(encoding=3, text=[meta["album"]]))
        audio.tags.add(TRCK(encoding=3, text=[f"{ch['track']}/{len(meta['chapters'])}"]))
        audio.tags.add(TCON(encoding=3, text=["Audiobook"]))
        if meta.get("year"):
            audio.tags.add(TDRC(encoding=3, text=[meta["year"]]))
        if meta.get("publisher"):
            audio.tags.add(TPUB(encoding=3, text=[meta["publisher"]]))
        audio.tags.add(TLAN(encoding=3, text=[language]))

        if cover_data:
            audio.tags.add(APIC(
                encoding=3,
                mime="image/png",
                type=3,  # front cover
                desc="Cover",
                data=cover_data,
            ))

        audio.save()
        print(f"  ✓ Track {ch['track']:02d}: {ch['title']}")

    print("\nAll MP3 files tagged successfully.")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="AOY Audiobook Augmentor — Build a professional .m4b audiobook",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Build M4B audiobook (default: high quality, ~640 MB)
  python scripts/augment.py --language tamil

  # Smaller file — great for phones with limited storage
  python scripts/augment.py --language tamil --quality low    # ~320 MB
  python scripts/augment.py --language tamil --quality tiny   # ~240 MB

  # Specify a custom input directory
  python scripts/augment.py --language tamil --input-dir /path/to/mp3s

  # Tag MP3 files with metadata instead of building M4B
  python scripts/augment.py --language tamil --mp3-only

  # Custom output path
  python scripts/augment.py --language tamil --output ~/Audiobooks/aoy-tamil.m4b

Quality presets (estimated for ~23 hours of speech):
  high   — 64k AAC / 44.1kHz — ~640 MB (best quality)
  medium — 48k AAC / 44.1kHz — ~480 MB
  low    — 32k AAC / 22kHz   — ~320 MB (recommended for mobile)
  tiny   — 24k AAC / 22kHz   — ~240 MB (smallest, still clear)
        """,
    )
    parser.add_argument(
        "--language", "-l",
        default="tamil",
        help="Language code matching data/<language>/metadata.json (default: tamil)",
    )
    parser.add_argument(
        "--input-dir", "-i",
        default=None,
        help="Directory containing the MP3 files (default: auto-detect raw_audio/ or aoy-<lang>-*/)",
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Output path for the .m4b file (default: output/aoy-<language>.m4b)",
    )
    parser.add_argument(
        "--mp3-only",
        action="store_true",
        help="Tag individual MP3 files with metadata instead of building M4B",
    )
    parser.add_argument(
        "--quality", "-q",
        default="high",
        choices=list(QUALITY_PRESETS.keys()),
        help="Quality preset: high (~640MB), medium (~480MB), low (~320MB), tiny (~240MB). Default: high",
    )
    parser.add_argument(
        "--bitrate", "-b",
        default=None,
        help="Override AAC bitrate (e.g. 48k, 32k). Overrides --quality bitrate.",
    )

    args = parser.parse_args()

    # --- Load metadata ---
    preset = QUALITY_PRESETS[args.quality]
    print(f"═══════════════════════════════════════════════════")
    print(f"  AOY Audiobook Augmentor")
    print(f"  Language: {args.language}")
    print(f"  Quality : {args.quality} — {preset['description']}")
    print(f"  Est size: {preset['est_size']} for ~23h of audio")
    print(f"═══════════════════════════════════════════════════")

    meta = load_metadata(args.language)
    print(f"\n  Album : {meta['album']}")
    print(f"  Artist: {meta['artist']}")
    print(f"  Tracks: {len(meta['chapters'])}")

    # --- Resolve files ---
    search_dirs = resolve_input_dirs(args.language, args.input_dir)
    print(f"\n  Searching for MP3s in:")
    for d in search_dirs:
        print(f"    {d}")

    files = resolve_files(meta["chapters"], search_dirs)
    print(f"\n  ✓ All {len(files)} MP3 files located.")

    if args.mp3_only:
        tag_mp3s(meta, files)
    else:
        # Check ffmpeg
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            sys.exit("ERROR: ffmpeg/ffprobe not found. Install via: brew install ffmpeg")

        output_path = Path(
            args.output
            if args.output
            else ROOT_DIR / "output" / f"aoy-{args.language}.m4b"
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)

        build_m4b(
            meta, files, args.language, output_path,
            quality=args.quality,
            bitrate_override=args.bitrate,
        )

        print(f"\n  Import this file into Apple Books, BookPlayer, or any M4B-compatible player.")
        print(f"  Enjoy your audiobook! 🎧\n")


if __name__ == "__main__":
    main()
