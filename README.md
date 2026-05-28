# ai-shorts-automation

Practical short-video automation workflow:

- text-to-video generation
- narration synthesis
- subtitle burn-in with adaptive contrast
- vertical output rendering
- JianYing editable draft import

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#quick-start)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-required-007808?logo=ffmpeg&logoColor=white)](#quick-start)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![cover](assets/demo/shot_06.jpg)

## Snapshot

- Output: `1080x1920` final video + JianYing editable draft
- Cost reference: about `CNY 18 ~ 30` depending on generation volume
- Typical runtime: about `20 ~ 40` minutes
- Requirements: Python + FFmpeg + MiniMax API key

## Quick Run

```powershell
python produce.py tts --force
python assemble.py
python import_to_jianying_draft.py
```

---

## Demo

### Preview Video

- `assets/demo/demo-preview.mp4` (15s preview)

### Screenshots

<p align="center">
  <img src="assets/demo/shot_01.jpg" width="24%" />
  <img src="assets/demo/shot_02.jpg" width="24%" />
  <img src="assets/demo/shot_03.jpg" width="24%" />
  <img src="assets/demo/shot_04.jpg" width="24%" />
</p>
<p align="center">
  <img src="assets/demo/shot_05.jpg" width="24%" />
  <img src="assets/demo/shot_06.jpg" width="24%" />
  <img src="assets/demo/shot_07.jpg" width="24%" />
  <img src="assets/demo/shot_08.jpg" width="24%" />
</p>
<p align="center">
  <img src="assets/demo/shot_09.jpg" width="24%" />
</p>

## Before vs After

### Subtitle Contrast

- Before: fixed light subtitle can be hard to read on bright backgrounds
- After: subtitle style switches automatically based on lower-frame brightness

<p align="center">
  <img src="assets/demo/compare/subtitle_after.jpg" width="42%" />
</p>

### Transition Timing

- Before: slower narration can introduce transition gaps
- After: timeline follows video slots; narration is slot-trimmed with fade-out

<p align="center">
  <img src="assets/demo/compare/timing_after.jpg" width="42%" />
</p>

## Highlights

- End-to-end scripting for generation, merge, and export
- Automatic vertical conversion to `1080x1920`
- Adaptive subtitle readability strategy
- Gap-free scene timing coordination
- JianYing draft import for final artistic edits

## Project Structure

```text
.
├─ assets/demo/                  # Preview video and screenshots
├─ scenes.json                   # Storyboard and narration text
├─ produce.py                    # TTS + generation submit/poll
├─ media_vertical.py             # Landscape to vertical conversion
├─ assemble.py                   # Merge, mix, subtitles, title card
├─ import_to_jianying_draft.py   # JianYing draft import
├─ WORKFLOW.md                   # Detailed workflow notes
└─ VectCutAPI/                   # Local dependency for draft import
```

## Quick Start

1. Set API key (PowerShell):

```powershell
$env:MINIMAX_API_KEY = "your_api_key"
```

2. Optional dependency for JianYing draft import:

```powershell
git clone https://github.com/20XIJI/VectCutAPI.git
```

3. Generate narration:

```powershell
python produce.py tts --force
```

4. Submit and download videos:

```powershell
python produce.py submit
python produce.py poll
```

5. Build final video:

```powershell
python assemble.py
```

6. Import editable JianYing draft:

```powershell
python import_to_jianying_draft.py
```

## Roadmap

- [ ] Subject-aware subtitle safe area
- [ ] Multi-language subtitle export
- [ ] BGM auto-selection and beat alignment
- [ ] Local web UI

## License

MIT (see `LICENSE`)
