# AOY Audiobook Augmentor

Turn your free [Autobiography of a Yogi](https://yssofindia.org/product/autobiography-of-a-yogi-audiobook) MP3 downloads from YSS India into a professional audiobook with chapters, cover art, and rich metadata.

## What It Does

```
52 separate MP3 files  →  1 professional .m4b audiobook
  (no metadata)              (chapters + cover art + metadata)
```

- **Chapter navigation** — jump to any of the 52 chapters
- **Cover art** — embedded book cover
- **Rich metadata** — album, artist, language, publisher, year
- **Multi-language** — extensible metadata for Tamil, Hindi, Telugu, and more

## Quick Start

```bash
# 1. Clone
git clone https://github.com/<your-username>/aoy.git && cd aoy

# 2. Download MP3s from YSS (free, ₹0) — see INSTRUCTIONS.md

# 3. Install ffmpeg
brew install ffmpeg        # macOS
# sudo apt install ffmpeg  # Linux

# 4. Build your audiobook
python3 scripts/augment.py --language tamil
```

Output: `output/aoy-tamil.m4b` — ready to import into Apple Books, BookPlayer, Smart AudioBook Player, etc.

## Available Languages

| Language | Metadata | Cover Art | Status |
|----------|----------|-----------|--------|
| Tamil    | ✅       | ✅        | Ready  |
| Hindi    | —        | —         | [Help wanted](#contributing) |
| Telugu   | —        | —         | [Help wanted](#contributing) |
| English  | —        | —         | [Help wanted](#contributing) |
| Bengali  | —        | —         | [Help wanted](#contributing) |

## Contributing

This is a **BYOM (Bring Your Own Media)** project. We provide the metadata and tooling; you download the audio yourself from YSS.

### Add a New Language

1. Download the audiobook in your language from [YSS](https://yssofindia.org/product/autobiography-of-a-yogi-audiobook)
2. Create `data/<language>/metadata.json` following the [Tamil example](data/tamil/metadata.json)
3. Add a cover image as `data/<language>/aoy_<language>_cover.png`
4. Test locally: `python3 scripts/augment.py --language <language>`
5. Submit a PR with your `data/<language>/` folder

### metadata.json Format

```json
{
  "album": "Album title (native script + English)",
  "artist": "Author name (native script + English)",
  "language": "Language",
  "publisher": "Yogoda Satsanga Society of India",
  "year": "2022",
  "chapters": [
    { "track": 1, "file": "exact_filename.mp3", "title": "Chapter title" }
  ]
}
```

## Usage

```bash
# Build M4B audiobook (default)
python3 scripts/augment.py --language tamil

# Tag MP3 files with metadata (keeps separate files)
python3 scripts/augment.py --language tamil --mp3-only

# Custom input/output
python3 scripts/augment.py --language tamil --input-dir ~/Downloads/mp3s --output ~/Books/aoy.m4b
```

See [INSTRUCTIONS.md](INSTRUCTIONS.md) for the full step-by-step guide.

## Requirements

- Python 3.9+
- [ffmpeg](https://ffmpeg.org/) (for M4B building)
- [mutagen](https://mutagen.readthedocs.io/) (optional, for MP3 tagging mode: `pip install mutagen`)

## Legal

- Audio content is © Yogoda Satsanga Society of India
- YSS provides these audiobooks as **free downloads** at [yssofindia.org](https://yssofindia.org/product/autobiography-of-a-yogi-audiobook)
- This project does **not** host or redistribute any audio files
- This is a personal utility shared for educational purposes under the spirit of making spiritual literature accessible

## License

MIT
