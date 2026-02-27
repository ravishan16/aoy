<p align="center">
  <img src="data/tamil/aoy_tamil_cover.png" alt="Autobiography of a Yogi" width="200">
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="screenshots/bookplayer_ss_tamil.png" alt="BookPlayer on iPhone" width="200">
</p>

<h1 align="center">AOY Audiobook Augmentor</h1>

<p align="center">
  <em>Turn free YSS audiobook MP3s into a professional M4B audiobook with chapters, cover art &amp; metadata</em>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.9+-blue.svg" alt="Python 3.9+"></a>
  <a href="https://ffmpeg.org/"><img src="https://img.shields.io/badge/ffmpeg-required-orange.svg" alt="FFmpeg"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs Welcome"></a>
  <a href="CODE_OF_CONDUCT.md"><img src="https://img.shields.io/badge/Contributor%20Covenant-2.1-4baaaa.svg" alt="Code of Conduct"></a>
  <a href="https://yssofindia.org/product/autobiography-of-a-yogi-audiobook"><img src="https://img.shields.io/badge/audio-BYOM_(from_YSS)-yellow.svg" alt="BYOM"></a>
</p>

---

## What It Does

```
52 separate MP3 files  →  1 professional .m4b audiobook
  (no metadata)              (chapters + cover art + metadata)
```

- **Chapter navigation** — jump to any of the 52 chapters in your player
- **Cover art** — embedded book cover image
- **Rich metadata** — album, artist, language, publisher, year, genre
- **Multi-language** — extensible metadata for Tamil, Hindi, Telugu, and more
- **Two modes** — single M4B file or tagged individual MP3s

> **BYOM (Bring Your Own Media):** This repo contains **zero audio files**. You download your own copy from YSS and this tool does the rest.
>
> **Pricing:** Indian-language audiobooks (Tamil, Hindi, Telugu, Bengali, etc.) are **free (₹0)** from YSS. The English version costs **₹50**.

## Quick Start

```bash
# 1. Clone
git clone https://github.com/<your-username>/aoy.git && cd aoy

# 2. Download MP3s from YSS — see INSTRUCTIONS.md
#    (Indian languages: free ₹0 | English: ₹50)

# 3. Install ffmpeg
brew install ffmpeg        # macOS
# sudo apt install ffmpeg  # Linux

# 4. Build your audiobook
python3 scripts/augment.py --language tamil
```

Output: `output/aoy-tamil.m4b` — ready to import into Apple Books, BookPlayer, Smart AudioBook Player, etc.

See [INSTRUCTIONS.md](INSTRUCTIONS.md) for the full step-by-step guide.

## Available Languages

| Language | Metadata | Cover Art | Cost | YouTube Playlist | Status |
|----------|:--------:|:---------:|:----:|------------------|--------|
| English  | ✅       | ✅        | ₹50  | — | **Ready** |
| Tamil    | ✅       | ✅        | Free | [▶ Watch](https://www.youtube.com/watch?v=S6SYLchhyxY&list=PLn10v4yggZ_I9GbqgoPysF6EO5hH3y36q) | **Ready** |
| Hindi    | —        | —         | Free | — | [Help wanted](#-add-a-new-language) |
| Telugu   | —        | —         | Free | — | [Help wanted](#-add-a-new-language) |
| Bengali  | —        | —         | Free | — | [Help wanted](#-add-a-new-language) |

> **Know another language?** [Open an issue](../../issues/new?template=new-language.md) or submit a PR! See [CONTRIBUTING.md](CONTRIBUTING.md).

## Usage

```bash
# Build M4B audiobook (default: high quality)
python3 scripts/augment.py --language tamil

# Smaller file for mobile — still clear speech
python3 scripts/augment.py --language tamil --quality low    # ~320 MB
python3 scripts/augment.py --language tamil --quality tiny   # ~240 MB

# Tag MP3 files with metadata (keeps separate files)
python3 scripts/augment.py --language tamil --mp3-only

# Custom input/output
python3 scripts/augment.py --language tamil --input-dir ~/Downloads/mp3s --output ~/Books/aoy.m4b
```

### Quality Presets

| Preset | Bitrate | Sample Rate | Est. Size (23h) | Use Case |
|--------|---------|-------------|-----------------|----------|
| `high` | 64k AAC | 44.1 kHz | ~640 MB | Best quality, home listening |
| `medium` | 48k AAC | 44.1 kHz | ~480 MB | Good balance |
| `low` | 32k AAC | 22 kHz | ~320 MB | Mobile / limited storage |
| `tiny` | 24k AAC | 22 kHz | ~240 MB | Smallest, still clear speech |

## Compatible Players

| Player | Platform | Chapter Support |
|--------|----------|:---------:|
| [Apple Books](https://www.apple.com/apple-books/) | macOS / iOS | ✅ |
| [BookPlayer](https://bookplayer.app/) | iOS | ✅ |
| [Smart AudioBook Player](https://play.google.com/store/apps/details?id=ak.alizandro.smartaudiobookplayer) | Android | ✅ |
| [Audiobookshelf](https://www.audiobookshelf.org/) | Self-hosted | ✅ |
| [VLC](https://www.videolan.org/) | All | ✅ |
| [Plex](https://www.plex.tv/) | All | ✅ |

> **Recommended: [BookPlayer](https://bookplayer.app/)** — A beautiful, [open-source](https://github.com/TortugaPower/BookPlayer) audiobook player for iOS. Just AirDrop the `.m4b` file from your Mac to your iPhone and it opens directly in BookPlayer — no cables, no iTunes sync needed. It supports chapter navigation, playback speed control, sleep timer, and keeps track of your listening progress across all your books.

<p align="center">
  <img src="screenshots/bookplayer_ss_tamil.png" alt="BookPlayer playing AOY Tamil on iPhone" width="280">
  <br>
  <em>AOY Tamil audiobook playing in BookPlayer on iPhone — chapter navigation, cover art & metadata all working</em>
</p>

## Requirements

- **Python 3.9+**
- **[ffmpeg](https://ffmpeg.org/)** — for audio processing and M4B encoding
- **[mutagen](https://mutagen.readthedocs.io/)** — optional, only for `--mp3-only` tagging mode (`pip install mutagen`)

## Contributing

We'd love your help — especially adding metadata for new languages! See [CONTRIBUTING.md](CONTRIBUTING.md) for the full guide.

### 🌍 Add a New Language

1. Download the audiobook in your language from [YSS](https://yssofindia.org/product/autobiography-of-a-yogi-audiobook)
2. Create `data/<language>/metadata.json` following the [Tamil example](data/tamil/metadata.json)
3. Add a cover image as `data/<language>/aoy_<language>_cover.png`
4. Test locally: `python3 scripts/augment.py --language <language>`
5. Submit a PR with your `data/<language>/` folder

**Tip:** YSS often publishes audiobooks as YouTube playlists — great source for native-script chapter titles!

<details>
<summary><strong>metadata.json schema</strong></summary>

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

</details>

## Resources

| Resource | Link |
|----------|------|
| 📖 Book (free PDF) | [yssofindia.org](https://yssofindia.org/) |
| 🎧 Audiobook (free MP3s) | [YSS Store](https://yssofindia.org/product/autobiography-of-a-yogi-audiobook) |
| ▶️ Tamil YouTube Playlist | [YouTube](https://www.youtube.com/watch?v=S6SYLchhyxY&list=PLn10v4yggZ_I9GbqgoPysF6EO5hH3y36q) |
| 🏛️ YSS of India | [yssofindia.org](https://yssofindia.org/) |
| 🙏 SRF (International) | [yogananda.org](https://yogananda.org/) |

## Legal

- Audio content is © [Yogoda Satsanga Society of India](https://yssofindia.org/)
- YSS provides these audiobooks as **free downloads** at [yssofindia.org](https://yssofindia.org/product/autobiography-of-a-yogi-audiobook)
- This project does **not** host or redistribute any audio files
- This is a personal utility shared for educational purposes under the spirit of making spiritual literature accessible
- See [LICENSE](LICENSE) for software license (MIT)

## Star History

If this project helped you enjoy the audiobook, consider giving it a ⭐ — it helps others find it!

---

<p align="center">
  <em>"The season of failure is the best time for sowing the seeds of success."</em><br>
  — Paramahansa Yogananda
</p>
