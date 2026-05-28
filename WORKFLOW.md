# AI 短片通用工作流 · 制作状态

## 卡点与修复（2026-05-26）

| 问题 | 处理 |
|------|------|
| MCP `CallMcpTool` 长时间无响应 | 改用本地脚本 `produce.py` / `assemble.py`，带超时 |
| `tasks.json` 一直 Processing | API 已成功；修复 `poll` 用 GET `files/retrieve?file_id=` 下载 |
| edge-tts 参数错误 | 改为 `-t "旁白文本"` |
| ffmpeg MCP PyPI 超时 | 已用 `uv tool install` + 直连 exe |
| 字幕白色在亮背景不清晰 | `assemble.py` 增加“按字幕时刻取底部亮度 -> 自动选明/暗字幕样式”的自适应对比 ASS |
| 慢速旁白导致切镜黑场/断层 | 工作流改为“时间轴始终按视频时长推进 + 旁白按场景槽位自动裁切并短淡出” |

## 成片

**路径：** `C:\Users\47990\Videos\ai-mcp-output\final\The_Lost_Messenger_of_the_Moonlit_Forest.mp4`

- 9 段海螺 Hailuo-02 · 768P · 6s（约 ¥18）
- 旁白 + 烧录字幕：edge-tts 免费
- 转场：0.4s fade（xfade）
- 片尾英文标题卡 4s
- 字幕：横排底部 + 自动对比（明暗自适应）
- 旁白：每镜头按槽位裁切并淡出，避免跨镜头拖尾/黑场感

## 待你本地完成

- **BGM**：在剪映导入成片，加空灵钢琴/弦乐（音量压低，不盖旁白）
- **竖屏 9:16**：已在 `media_vertical.py` 中自动居中裁切为 `1080x1920`
- **字幕可读性**：`assemble.py` 会按底部背景亮度自动选择明/暗字幕样式（`subs/full_adaptive.ass`）
- **黑场规避**：时间轴按视频长度推进，旁白按镜头槽位裁切并淡出，避免 scene 间空隙

## 命令（断点续跑）

```powershell
cd C:\Users\47990\Videos\ai-mcp-output
$env:MINIMAX_API_KEY = [Environment]::GetEnvironmentVariable("MINIMAX_API_KEY","User")
python produce.py tts      # 仅旁白
python produce.py poll     # 仅下载视频
python assemble.py         # 拼接成片
python import_to_jianying_draft.py  # 导入剪映草稿（无黑场推进）
```
