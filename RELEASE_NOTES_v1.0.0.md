# v1.0.0 - Moonlit Forest AI Pipeline

## 中文版

首个稳定版发布，提供一套可复现、低成本的竖屏 AI 短片生产流程：

- 文生视频（MiniMax Hailuo）
- 女声旁白合成（edge-tts）
- 自动拼接与字幕烧录（ffmpeg）
- 剪映草稿导入（VectCutAPI）

### 这版解决了什么

- **字幕可读性问题**：新增“按背景亮度自动切换明暗字幕”策略
- **scene 切换黑场问题**：时间轴按视频长度推进，旁白按槽位裁切+淡出
- **竖屏适配问题**：横屏素材自动中心裁切为 `1080x1920`

### 交付内容

- 核心脚本：`produce.py` / `media_vertical.py` / `assemble.py` / `import_to_jianying_draft.py`
- 展示素材：`assets/demo/demo-preview.mp4` + 9 张截图
- 文档模板：`README.md` / `WORKFLOW.md` / `CONTRIBUTING.md` / Issue & PR templates

### 快速体验

```powershell
python produce.py tts --force
python assemble.py
python import_to_jianying_draft.py
```

---

## English

First stable release of a reproducible, low-cost vertical AI short-video pipeline:

- Text-to-video generation (MiniMax Hailuo)
- Expressive female narration synthesis (edge-tts)
- Auto stitching and subtitle burn-in (ffmpeg)
- JianYing editable draft import (VectCutAPI)

### What this release fixes

- **Subtitle readability**: adaptive dark/light subtitle style based on scene brightness
- **Scene transition gaps**: timeline follows video slots; narration is slot-trimmed with fade-out
- **Vertical delivery**: automatic center-crop to `1080x1920`

### Included assets

- Core scripts: `produce.py`, `media_vertical.py`, `assemble.py`, `import_to_jianying_draft.py`
- Demo assets: `assets/demo/demo-preview.mp4` + 9 screenshots
- Repo standards: README, workflow docs, contributing guide, issue/PR templates

### Quick run

```powershell
python produce.py tts --force
python assemble.py
python import_to_jianying_draft.py
```
