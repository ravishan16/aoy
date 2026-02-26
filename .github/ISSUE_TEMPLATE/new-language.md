---
name: "\U0001F30D Add New Language"
about: Contribute metadata for a new language audiobook
title: "[Language] Add <LANGUAGE> metadata"
labels: ["new-language", "good first issue"]
assignees: ''

---

## Language
<!-- e.g., Hindi, Telugu, Bengali, English -->


## Checklist

- [ ] Downloaded the audiobook from [YSS](https://yssofindia.org/product/autobiography-of-a-yogi-audiobook)
- [ ] Created `data/<language>/metadata.json` with all 52 chapters
- [ ] Verified filenames in metadata match actual YSS download filenames exactly
- [ ] Added cover art as `data/<language>/aoy_<language>_cover.png`
- [ ] Tested locally with `python3 scripts/augment.py --language <language>`
- [ ] M4B builds successfully with correct chapters

## Source for Chapter Titles
<!-- Where did you get the native-script titles? YouTube playlist, printed book, etc. -->


## YouTube Playlist (if available)
<!-- Link to the YSS YouTube playlist for this language, useful for others to verify titles -->

