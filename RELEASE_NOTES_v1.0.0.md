# v1.0.0 - ai-shorts-automation

## Overview

First stable release of a reproducible, low-cost vertical short-video automation workflow.

- Text-to-video generation (MiniMax Hailuo)
- Narration synthesis (edge-tts)
- Auto stitching and subtitle burn-in (ffmpeg)
- JianYing editable draft import (VectCutAPI)

## Improvements

- Subtitle readability: adaptive dark/light subtitle style based on scene brightness
- Transition continuity: timeline follows video slots; narration is slot-trimmed with fade-out
- Vertical delivery: automatic center-crop to `1080x1920`

## Included assets

- Core scripts: `produce.py`, `media_vertical.py`, `assemble.py`, `import_to_jianying_draft.py`
- Demo assets: `assets/demo/demo-preview.mp4` + screenshots
- Repo standards: README, workflow docs, contributing guide, issue/PR templates

## Quick run

```powershell
python produce.py tts --force
python assemble.py
python import_to_jianying_draft.py
```
