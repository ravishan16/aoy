# PRD: AOY Audiobook Augmentor

## 1. Vision
To provide a seamless, high-quality audiobook experience for "Autobiography of a Yogi" by Paramahansa Yogananda, utilizing the free MP3 resources provided by YSS of India while ensuring rich metadata and chapter navigation.

## 2. Problem Statement
The official YSS download provides 52 separate MP3 files across 5 ZIP folders. These files lack embedded high-quality metadata, proper cover art, and are difficult to navigate as a single "book" in modern mobile players.

## 3. Scope
- **Input:** 52 MP3 files downloaded from YSS of India (free, ₹0).
- **Output:** A single `.m4b` audiobook file with chapters, or individually tagged MP3s.
- **BYOM (Bring Your Own Media):** This project does **NOT** host or distribute copyrighted audio files. Users must download their own copy from YSS.

## 4. Functional Requirements

| ID  | Requirement | Description |
|-----|-------------|-------------|
| FR1 | Metadata Mapping | Cross-reference YSS filenames with Tamil/English chapter titles via `data/<lang>/metadata.json` |
| FR2 | Audio Concatenation | Merge 52 MP3 files into a single audio stream using `ffmpeg` |
| FR3 | M4B Encoding | Encode the merged audio into AAC (.m4b) container with chapter bookmarks |
| FR4 | Chapter Injection | Generate FFMETADATA with precise timestamps from probed durations |
| FR5 | Cover Art Embedding | Embed language-specific cover art as attached picture |
| FR6 | MP3 Tagging Mode | Optionally tag individual MP3 files with rich ID3 metadata using `mutagen` |
| FR7 | Multi-language Support | Extensible `data/<lang>/` structure — community can add Hindi, Telugu, English, etc. |
| FR8 | Quality Presets | Configurable output quality: `high` (64k/44kHz, ~640MB), `medium` (48k/44kHz, ~480MB), `low` (32k/22kHz, ~320MB), `tiny` (24k/22kHz, ~240MB) |

## 5. Technical Stack
- **Language:** Python 3.9+
- **Audio Processing:** `ffmpeg` + `ffprobe`
- **Metadata Tagging:** `mutagen`
- **CLI Framework:** `argparse` (stdlib)

## 6. Project Structure

```
.
├── README.md                  # Open-source project overview
├── PRD.md                     # This document
├── INSTRUCTIONS.md            # Step-by-step user guide
├── .gitignore                 # Excludes raw audio & output
├── data/
│   └── tamil/
│       ├── metadata.json      # Chapter metadata (Tamil)
│       └── aoy_tamil_cover.png
├── scripts/
│   └── augment.py             # Core audiobook builder
├── raw_audio/                 # (git-ignored) user's MP3 files
└── output/                    # (git-ignored) generated .m4b files
```

## 7. Contributing a New Language

To add support for a new language (e.g., Hindi):

1. Create `data/hindi/metadata.json` following the Tamil schema
2. Add cover art as `data/hindi/aoy_hindi_cover.png`
3. Download the Hindi MP3s from YSS and test locally
4. Submit a Pull Request with only the `data/hindi/` files

### metadata.json Schema

```json
{
  "album": "Album title (native script + English)",
  "artist": "Author name (native script + English)",
  "language": "Language name",
  "publisher": "Yogoda Satsanga Society of India",
  "year": "2022",
  "chapters": [
    {
      "track": 1,
      "file": "exact_ysss_filename.mp3",
      "title": "Chapter title in native script"
    }
  ]
}
```

## 8. Supported Players

The `.m4b` output is compatible with:
- **Apple Books** (macOS/iOS) — native chapter support
- **BookPlayer** (iOS) — free, excellent chapter navigation
- **Smart AudioBook Player** (Android) — best Android audiobook player
- **VLC** — cross-platform
- **Audiobookshelf** — self-hosted server
- **Plex** — media server with audiobook support

> **Note:** Audible uses a proprietary format (.aax) and does not support importing .m4b files. Use the players above instead.

## 9. Legal Notice
- The audio content is copyright © Yogoda Satsanga Society of India
- YSS provides these audiobooks for free download at [yssofindia.org](https://yssofindia.org/product/autobiography-of-a-yogi-audiobook)
- This tool only processes locally-downloaded files — no audio is hosted or redistributed
- This project is a personal utility shared for educational purposes
