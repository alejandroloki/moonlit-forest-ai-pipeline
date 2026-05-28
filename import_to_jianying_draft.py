#!/usr/bin/env python3
"""Import moonlit forest project into JianYing (CapCut CN) as an editable draft."""
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = r"C:\Users\47990\Videos\ai-mcp-output"
VECTCUT = os.path.join(ROOT, "VectCutAPI")
CLIPS = os.path.join(ROOT, "clips")
AUDIO = os.path.join(ROOT, "audio")
SUBS_DRAFT = os.path.join(ROOT, "subs", "draft_timeline.srt")
DRAFT_FOLDER = os.path.join(
    os.environ["LOCALAPPDATA"],
    "JianyingPro",
    "User Data",
    "Projects",
    "com.lveditor.draft",
)
FFPROBE = r"C:\Users\47990\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffprobe.exe"
N_SCENES = 9
WIDTH, HEIGHT = 1080, 1920


def parse_srt_time(t: str) -> float:
    h, m, rest = t.split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def format_srt_time(sec: float) -> str:
    ms = int(round((sec - int(sec)) * 1000))
    sec = int(sec)
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_draft_srt(offsets: list[float], slots: list[float], out_path: str) -> str:
    """Merge per-scene SRT with non-overlapping timeline offsets."""
    blocks = []
    idx = 1
    for i in range(1, N_SCENES + 1):
        path = os.path.join(ROOT, "subs", f"scene{i:02d}.srt")
        if not os.path.isfile(path):
            continue
        text = open(path, encoding="utf-8").read().strip()
        off = offsets[i - 1]
        slot = slots[i - 1]
        scene_end = off + max(0.2, slot) - 0.02
        for block in re.split(r"\n\n+", text):
            lines = block.strip().splitlines()
            if len(lines) < 3:
                continue
            start_s, end_s = lines[1].split(" --> ")
            start = parse_srt_time(start_s) + off
            end = parse_srt_time(end_s) + off
            if start >= scene_end:
                continue
            end = min(end, scene_end)
            if end - start < 0.05:
                end = min(scene_end, start + 0.05)
            body = "\n".join(lines[2:])
            blocks.append(f"{idx}\n{format_srt_time(start)} --> {format_srt_time(end)}\n{body}")
            idx += 1
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n\n".join(blocks) + "\n")
    return out_path


def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        [
            FFPROBE,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",
            path,
        ],
        text=True,
    ).strip()
    return float(out)


def main() -> int:
    if not os.path.isdir(DRAFT_FOLDER):
        print(f"JianYing draft folder not found: {DRAFT_FOLDER}")
        return 1

    os.chdir(VECTCUT)
    sys.path.insert(0, VECTCUT)
    ffmpeg_bin = os.path.dirname(FFPROBE)
    os.environ["PATH"] = ffmpeg_bin + os.pathsep + os.environ.get("PATH", "")

    from create_draft import create_draft
    from add_video_track import add_video_track
    from add_audio_track import add_audio_track
    from add_subtitle_impl import add_subtitle_impl
    from save_draft_impl import save_draft_impl

    script, draft_id = create_draft(width=WIDTH, height=HEIGHT)
    print(f"Created draft: {draft_id}")

    timeline = 0.0
    offsets: list[float] = []
    slots: list[float] = []
    for i in range(1, N_SCENES + 1):
        sid = f"scene{i:02d}"
        video_path = os.path.join(CLIPS, f"{sid}.mp4")
        audio_path = os.path.join(AUDIO, f"{sid}.mp3")
        if not os.path.isfile(video_path) or not os.path.isfile(audio_path):
            print(f"Skip missing assets for {sid}")
            continue

        vdur = probe_duration(video_path)
        adur = probe_duration(audio_path)
        seg_dur = vdur
        offsets.append(timeline)
        slots.append(seg_dur)

        add_video_track(
            video_url=video_path,
            draft_id=draft_id,
            draft_folder=DRAFT_FOLDER,
            width=WIDTH,
            height=HEIGHT,
            start=0,
            end=vdur,
            target_start=timeline,
            volume=0.0,
            track_name="main",
        )
        add_audio_track(
            audio_url=audio_path,
            draft_id=draft_id,
            draft_folder=DRAFT_FOLDER,
            width=WIDTH,
            height=HEIGHT,
            start=0,
            end=min(adur, seg_dur),
            target_start=timeline,
            volume=1.0,
            track_name="narration",
        )
        print(f"  {sid}: t={timeline:.2f}s video={vdur:.2f}s audio={adur:.2f}s")
        timeline += seg_dur

    draft_srt = build_draft_srt(offsets, slots, SUBS_DRAFT)
    add_subtitle_impl(
        srt_path=draft_srt,
        draft_id=draft_id,
        width=WIDTH,
        height=HEIGHT,
        font="思源中宋",
        vertical=False,
        font_size=5.0,
        transform_y=-0.82,
        border_width=0.8,
    )
    print(f"Subtitles added (~{timeline:.1f}s timeline)")

    result = save_draft_impl(draft_id, DRAFT_FOLDER)
    print("save_draft:", json.dumps(result, ensure_ascii=False, indent=2))

    if not result.get("success"):
        return 1

    source_folder = os.path.join(VECTCUT, draft_id)
    destination_folder = os.path.join(DRAFT_FOLDER, draft_id)
    if os.path.isdir(source_folder):
        if os.path.isdir(destination_folder):
            shutil.rmtree(destination_folder)
        shutil.move(source_folder, destination_folder)
        print(f"Moved draft -> {destination_folder}")
    else:
        print(f"Warning: temp folder not found: {source_folder}")
        destination_folder = os.path.join(DRAFT_FOLDER, draft_id)

    meta = {
        "draft_id": draft_id,
        "draft_path": destination_folder if os.path.isdir(destination_folder) else None,
        "timeline_sec": round(timeline, 2),
    }
    meta_path = os.path.join(ROOT, "jianying_draft.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"\n请在剪映「本地草稿」中打开: {draft_id}")
    print(f"元数据: {meta_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
