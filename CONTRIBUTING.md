# Contributing to AOY Audiobook Augmentor

Thank you for your interest in contributing! This project thrives on community contributions — especially adding metadata for new languages so more people can enjoy this audiobook.

## Ways to Contribute

### 1. Add a New Language (Most Wanted!)

This is the highest-impact contribution. If you speak Hindi, Telugu, Bengali, English, or any other language that YSS offers the audiobook in:

1. **Download** the audiobook in your language from [YSS](https://yssofindia.org/product/autobiography-of-a-yogi-audiobook)
2. **Create** `data/<language>/metadata.json` following the schema below
3. **Add** a cover image as `data/<language>/aoy_<language>_cover.png` (636x636px recommended)
4. **Test** locally: `python3 scripts/augment.py --language <language>`
5. **Submit** a Pull Request with your `data/<language>/` folder

#### metadata.json Schema

```json
{
  "album": "Album title (native script + English)",
  "artist": "Author name (native script + English)",
  "language": "Language",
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

**Important:**
- The `file` field must match the **exact filename** from the YSS download
- Chapter `title` should be in the native script, optionally with an English translation in parentheses
- Include Introduction, Preface, and Afterword — not just the 49 numbered chapters

#### Finding Chapter Titles

- YSS often publishes the audiobooks on YouTube as playlists — great source for native-script titles
- The printed book's table of contents in your language
- The YSS website product description

### 2. Improve the Script

- Bug fixes
- New output formats (e.g., Opus for smaller files)
- Better error messages
- Performance improvements

### 3. Improve Documentation

- Fix typos or unclear instructions
- Add player-specific import guides
- Translate the README

### 4. Report Issues

- Broken metadata (wrong filenames, typos in titles)
- Script errors on your platform
- Feature requests

## Development Setup

```bash
# Clone
git clone https://github.com/<your-username>/aoy.git
cd aoy

# Install dependencies
brew install ffmpeg          # macOS
pip install mutagen          # optional, for --mp3-only mode

# Download your test audio from YSS
# Extract into raw_audio/ or aoy-<language>-*/ folders

# Run
python3 scripts/augment.py --language tamil
```

## Pull Request Guidelines

1. **One language per PR** — keeps reviews focused
2. **Test locally** before submitting — make sure the script builds a valid .m4b with your metadata
3. **Do NOT include audio files** — only `data/<language>/` contents (metadata.json + cover art)
4. **Use descriptive commit messages** — e.g., "Add Hindi metadata (52 chapters)"
5. **Follow the existing metadata.json format** — consistency matters for the script

## Code Style

- Python: Follow PEP 8
- JSON: 2-space indentation, UTF-8 encoding
- Markdown: One sentence per line in docs

## Questions?

Open a [Discussion](../../discussions) or [Issue](../../issues) — we're happy to help!
