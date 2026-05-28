# Make Viral AI Shorts in One Pipeline

> 从 0 到 1：文生视频 + 情绪旁白 + 自适应字幕 + 竖屏成片 + 剪映二创  
> **目标：低成本、可复现、可展示、可开源冲 Star**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#quick-start)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-required-007808?logo=ffmpeg&logoColor=white)](#quick-start)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![cover](assets/demo/shot_06.jpg)

**你能一眼得到什么**

- **最终输出**：`1080x1920` 竖屏成片 + 剪映可编辑草稿
- **制作成本**：约 `¥18 ~ ¥30`（取决于视频生成批次）
- **制作时长**：通常 `20~40` 分钟（含生成与拼接）
- **上手门槛**：会跑 Python 脚本即可

**3 步快速跑通**

```powershell
python produce.py tts --force
python assemble.py
python import_to_jianying_draft.py
```

---

## Demo

### Preview Video

- `assets/demo/demo-preview.mp4`（15 秒高能预览）

### Eye-catching Shots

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

## Before vs After (Key Fixes)

### 1) Subtitle Auto-Contrast

- **Before**: 固定浅色字幕在亮背景上容易“发白看不清”
- **After**: 按字幕所在时刻底部背景亮度自动切换深/浅样式

<p align="center">
  <img src="assets/demo/compare/subtitle_after.jpg" width="42%" />
</p>

### 2) Scene Transition Gap Fix

- **Before**: 慢速旁白导致时间轴拉长，scene 切换处可能出现黑场/停顿
- **After**: 以视频时长推进时间轴，旁白按槽位裁切并淡出，切换更连贯

<p align="center">
  <img src="assets/demo/compare/timing_after.jpg" width="42%" />
</p>

## Highlights

- 一键流程：批量生成旁白、拉取视频任务、自动拼接出成片
- 竖屏适配：横屏素材自动裁切为 `1080x1920`
- 字幕增强：按每条字幕对应背景亮度自适应明/暗字幕样式
- 转场与旁白协同：避免跨 scene 的拖尾和黑场间隙
- 支持剪映草稿导入：快速二创（加 BGM、动效、调色）

## Project Structure

```text
.
├─ assets/demo/                  # 预览视频与截图（用于 README 展示）
├─ scenes.json                   # 分镜与旁白文案
├─ produce.py                    # TTS + MiniMax 提交/轮询下载
├─ media_vertical.py             # 横屏转竖屏（居中裁切）
├─ assemble.py                   # 拼接、混音、烧录字幕、标题卡
├─ import_to_jianying_draft.py   # 导入剪映草稿
├─ WORKFLOW.md                   # 详细工作流与踩坑记录
└─ VectCutAPI/                   # 剪映草稿 API（本地依赖）
```

## Quick Start

> 环境：Windows + Python 3.10+ + FFmpeg + MiniMax API Key

1. 设置 API Key（PowerShell）：

```powershell
$env:MINIMAX_API_KEY = "your_api_key"
```

2. 准备剪映草稿依赖（可选，只有导入剪映时需要）：

```powershell
git clone https://github.com/20XIJI/VectCutAPI.git
```

3. 生成旁白：

```powershell
python produce.py tts --force
```

4. 提交并下载视频：

```powershell
python produce.py submit
python produce.py poll
```

5. 竖屏化 + 拼接成片：

```powershell
python assemble.py
```

6. 导入剪映草稿：

```powershell
python import_to_jianying_draft.py
```

## Standard Workflow

- 详细步骤与参数建议见 `WORKFLOW.md`
- 推荐节奏：
  - 文案定稿（`scenes.json`）
  - 批量生成素材
  - 自动成片验证
  - 导入剪映做最终美术微调

## Tips for Better Viral Demo

- README 首屏放 10~20 秒高能预览（已提供 `assets/demo/demo-preview.mp4`）
- 保持截图风格统一（封面、主角、高潮镜头）
- 在 Releases 附上成片 MP4
- 增加 “成本/耗时/成功率” 小节提升可复现可信度

## Roadmap

- [ ] 自动人脸/主体区域检测，字幕避让
- [ ] 多语言字幕导出（中英双语）
- [ ] 背景音乐自动选曲与节奏对齐
- [ ] Web UI（本地配置 + 一键运行）

## License

MIT（见 `LICENSE`）
