# How to Build Your Audiobook

## Prerequisites

- **Python 3.9+** — check with `python3 --version`
- **ffmpeg** — for audio processing
- **mutagen** — for MP3 tagging (optional, only for `--mp3-only` mode)

## Step 1: Clone This Repository

```bash
git clone https://github.com/<your-username>/aoy.git
cd aoy
```

## Step 2: Download the Audio Files

1. Visit the [YSS of India Store](https://yssofindia.org/product/autobiography-of-a-yogi-audiobook)
2. Select your language (e.g., Tamil)
3. Add the Audiobook to your cart — it's **free** (₹0)
4. Complete checkout to receive 5 ZIP download links
5. Download all 5 ZIP files
6. Extract all MP3s into a single folder:

```bash
# Option A: Extract each ZIP in the project root (recommended)
# Each ZIP creates its own aoy-tamil-N/ folder — the script auto-detects these
unzip aoy-tamil-1.zip
unzip aoy-tamil-2.zip
unzip aoy-tamil-3.zip
unzip aoy-tamil-4.zip
unzip aoy-tamil-5.zip

# Option B: Extract all into a single flat folder
mkdir -p raw_audio
for z in aoy-tamil-*.zip; do unzip -j "$z" -d raw_audio/; done
```

You should have 52 MP3 files total.

## Step 3: Install Dependencies

```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Optional: for --mp3-only tagging mode
pip install mutagen
```

## Step 4: Build the Audiobook

### Option A: Build a single .m4b audiobook (recommended)

```bash
python3 scripts/augment.py --language tamil
```

This will:
- Read chapter metadata from `data/tamil/metadata.json`
- Locate all 52 MP3 files
- Probe each file for timing
- Concatenate into a single audio stream
- Encode as AAC with chapter markers and cover art
- Output to `output/aoy-tamil.m4b`

### Want a smaller file?

The default (`high`) produces ~640 MB for 23 hours. Use `--quality` to reduce:

```bash
# Good balance (25% smaller)
python3 scripts/augment.py --language tamil --quality medium

# Great for phones (50% smaller, still clear speech)
python3 scripts/augment.py --language tamil --quality low

# Smallest possible (62% smaller)
python3 scripts/augment.py --language tamil --quality tiny
```

| Preset | Est. Size | Quality |
|--------|-----------|----------|
| `high` | ~640 MB | Best |
| `medium` | ~480 MB | Good |
| `low` | ~320 MB | Clear speech |
| `tiny` | ~240 MB | Acceptable |

### Option B: Tag individual MP3 files

If you prefer keeping separate MP3 files with proper metadata:

```bash
python3 scripts/augment.py --language tamil --mp3-only
```

### Advanced Options

```bash
# Custom input directory
python3 scripts/augment.py --language tamil --input-dir /path/to/my/mp3s

# Custom output path
python3 scripts/augment.py --language tamil --output ~/Audiobooks/aoy-tamil.m4b
```

## Step 5: Import into Your Player

| Player | Platform | How to Import |
|--------|----------|---------------|
| **Apple Books** | macOS/iOS | Drag `.m4b` into Books app, or AirDrop to iPhone |
| **BookPlayer** | iOS | Share `.m4b` → Open in BookPlayer |
| **Smart AudioBook Player** | Android | Copy `.m4b` to phone storage, app auto-detects |
| **Audiobookshelf** | Self-hosted | Upload via web UI |
| **VLC** | All | File → Open |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ffmpeg not found` | Install ffmpeg: `brew install ffmpeg` (macOS) or `sudo apt install ffmpeg` (Linux) |
| `MP3 file(s) not found` | Ensure all 52 files are in `raw_audio/` or `aoy-tamil-*/` folders |
| `metadata not found` | Check that `data/tamil/metadata.json` exists |
| `mutagen not installed` | Run `pip install mutagen` (only needed for `--mp3-only` mode) |
