#!/usr/bin/env python3
"""Convert landscape clips to 1080x1920 vertical via center crop (no blur letterbox)."""
import os
import shutil
import subprocess

ROOT = r"C:\Users\47990\Videos\ai-mcp-output"
CLIPS = os.path.join(ROOT, "clips")
BACKUP = os.path.join(ROOT, "clips_landscape")
FFMPEG = r"C:\Users\47990\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
OUT_W, OUT_H = 1080, 1920

# 横屏 → 竖屏：等比放大后居中裁切，画面铺满 9:16，无模糊铺底
VERTICAL_VF = f"scale={OUT_W}:{OUT_H}:force_original_aspect_ratio=increase,crop={OUT_W}:{OUT_H}"


def verticalize_one(src: str, dst: str) -> None:
    cmd = [
        FFMPEG,
        "-y",
        "-i",
        src,
        "-vf",
        VERTICAL_VF,
        "-an",
        "-c:v",
        "libx264",
        "-profile:v",
        "high",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-movflags",
        "+faststart",
        dst,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-1500:])


def landscape_source(sid: str, clip_path: str, backup: bool) -> str:
    """Prefer original landscape backup as conversion source."""
    bak = os.path.join(BACKUP, f"{sid}.mp4")
    if os.path.isfile(bak):
        return bak
    if backup and os.path.isfile(clip_path):
        os.makedirs(BACKUP, exist_ok=True)
        shutil.copy2(clip_path, bak)
        print(f"[vertical] backed up {sid} -> clips_landscape/")
        return bak
    return clip_path


def verticalize_all(n_scenes: int = 9, backup: bool = True, force: bool = False) -> None:
    os.makedirs(CLIPS, exist_ok=True)

    for i in range(1, n_scenes + 1):
        sid = f"scene{i:02d}"
        path = os.path.join(CLIPS, f"{sid}.mp4")
        if not os.path.isfile(path) and not os.path.isfile(os.path.join(BACKUP, f"{sid}.mp4")):
            print(f"[vertical] skip missing {sid}")
            continue

        marker = os.path.join(CLIPS, f".{sid}.vertical")
        if os.path.isfile(marker) and not force:
            with open(marker, encoding="utf-8") as f:
                if f.read().strip() == "crop_1080x1920":
                    print(f"[vertical] skip {sid} (done)")
                    continue

        src = landscape_source(sid, path, backup)
        tmp = path + ".vertical.tmp.mp4"
        print(f"[vertical] {sid} center-crop -> {OUT_W}x{OUT_H} (from landscape) ...")
        verticalize_one(src, tmp)
        os.replace(tmp, path)
        with open(marker, "w", encoding="utf-8") as f:
            f.write("crop_1080x1920\n")
        print(f"[vertical] ok {sid}")


if __name__ == "__main__":
    import sys

    force = "--force" in sys.argv
    verticalize_all(force=force)
