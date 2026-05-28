#!/usr/bin/env python3
"""Batch TTS + MiniMax video submit/poll + track tasks."""
import json
import os
import subprocess
import sys
import time
import urllib.request
import urllib.error

ROOT = r"C:\Users\47990\Videos\ai-mcp-output"
CLIPS = os.path.join(ROOT, "clips")
AUDIO = os.path.join(ROOT, "audio")
SUBS = os.path.join(ROOT, "subs")
FINAL = os.path.join(ROOT, "final")
TASKS_FILE = os.path.join(ROOT, "tasks.json")
SCENES_FILE = os.path.join(ROOT, "scenes.json")
API_HOST = "https://api.minimaxi.com"
STYLE_SUFFIX = (
    "dreamy fantasy, ethereal, cinematic, moonlit forest, glowing butterflies, "
    "magical particles, soft mist, silver-blue and violet palette, subtle golden glow, "
    "elegant poetic emotional mood, high detail, soft focus, vertical 9:16 portrait, "
    "slow cinematic movement, no oversaturated colors"
)
# 柔和、偏慢、有呼吸感的女声（Edge TTS）
VOICE = "zh-CN-XiaoyiNeural"
TTS_RATE = "-22%"
TTS_PITCH = "-3Hz"
TTS_VOLUME = "+0%"
UVX = r"C:\Users\47990\AppData\Local\Microsoft\WinGet\Packages\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe\uvx.exe"
FFMPEG = r"C:\Users\47990\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"


def load_scenes():
    with open(SCENES_FILE, encoding="utf-8") as f:
        return json.load(f)["scenes"]


def api_request(path, body):
    key = os.environ.get("MINIMAX_API_KEY", "")
    if not key:
        raise RuntimeError("MINIMAX_API_KEY not set")
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        f"{API_HOST}{path}",
        data=data,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def api_get(path):
    key = os.environ.get("MINIMAX_API_KEY", "")
    req = urllib.request.Request(
        f"{API_HOST}{path}",
        headers={"Authorization": f"Bearer {key}"},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def rhythmic_vo(text: str) -> str:
    """在标点处略作停顿，便于朗诵感（不改变原文含义）。"""
    for ch in "，。；？！":
        text = text.replace(ch, ch + " ")
    return " ".join(text.split())


def run_tts(scenes, force: bool = False):
    for s in scenes:
        sid = f"scene{s['id']:02d}"
        mp3 = os.path.join(AUDIO, f"{sid}.mp3")
        srt = os.path.join(SUBS, f"{sid}.srt")
        if not force and os.path.isfile(mp3) and os.path.getsize(mp3) > 1000:
            print(f"[tts] skip {sid} (exists)")
            continue
        print(f"[tts] {sid} voice={VOICE} rate={TTS_RATE} ...")
        cmd = [
            UVX, "--from", "edge-tts", "edge-tts",
            "-t", rhythmic_vo(s["vo"]),
            "--voice", VOICE,
            f"--rate={TTS_RATE}",
            f"--pitch={TTS_PITCH}",
            f"--volume={TTS_VOLUME}",
            "--write-media", mp3,
            "--write-subtitles", srt,
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            print(f"[tts] FAIL {sid}: {r.stderr[:500]}")
            sys.exit(1)
        print(f"[tts] ok {sid}")


def submit_video(scene):
    prompt = f"{scene['prompt']}, {STYLE_SUFFIX}"
    body = {
        "model": "MiniMax-Hailuo-02",
        "prompt": prompt,
        "duration": 6,
        "resolution": "768P",
    }
    return api_request("/v1/video_generation", body)


def query_task(task_id):
    return api_get(f"/v1/query/video_generation?task_id={task_id}")


def download_file(url, dest):
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=300) as resp:
        data = resp.read()
    with open(dest, "wb") as f:
        f.write(data)


def submit_batch(scenes, start_idx=0, count=3):
    tasks = {}
    if os.path.isfile(TASKS_FILE):
        with open(TASKS_FILE, encoding="utf-8") as f:
            tasks = json.load(f)
    batch = scenes[start_idx : start_idx + count]
    for s in batch:
        sid = f"scene{s['id']:02d}"
        dest = os.path.join(CLIPS, f"{sid}.mp4")
        if os.path.isfile(dest) and os.path.getsize(dest) > 10000:
            print(f"[video] skip {sid} (exists)")
            tasks[sid] = {"status": "Success", "file": dest}
            continue
        if sid in tasks and tasks[sid].get("status") in ("Processing", "Queueing", "Preparing"):
            print(f"[video] skip {sid} (already queued)")
            continue
        print(f"[video] submit {sid} ...")
        try:
            res = submit_video(s)
        except Exception as e:
            print(f"[video] submit error {sid}: {e}")
            tasks[sid] = {"status": "Failed", "error": str(e)}
            continue
        task_id = res.get("task_id") or res.get("data", {}).get("task_id")
        print(f"[video] {sid} task_id={task_id} resp={json.dumps(res)[:300]}")
        tasks[sid] = {
            "task_id": task_id,
            "status": "Processing",
            "scene_id": s["id"],
            "file": dest,
            "raw_submit": res,
        }
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)
    return tasks


def poll_all(max_rounds=120, interval=15):
    if not os.path.isfile(TASKS_FILE):
        print("[poll] no tasks.json")
        return
    with open(TASKS_FILE, encoding="utf-8") as f:
        tasks = json.load(f)
    for rnd in range(max_rounds):
        pending = [k for k, v in tasks.items() if v.get("status") not in ("Success", "Failed", "Downloaded")]
        if not pending:
            print("[poll] all done")
            break
        print(f"[poll] round {rnd+1} pending={pending}")
        for sid in pending:
            t = tasks[sid]
            task_id = t.get("task_id")
            if not task_id:
                continue
            try:
                res = query_task(task_id)
            except Exception as e:
                print(f"[poll] query error {sid}: {e}")
                continue
            status = res.get("status") or res.get("data", {}).get("status") or "Unknown"
            t["last_query"] = res
            print(f"[poll] {sid} -> {status}")
            if status in ("Success", "Finished", "success"):
                file_id = res.get("file_id") or res.get("data", {}).get("file_id")
                file_info = res.get("file") or res.get("data", {}).get("file")
                if isinstance(file_info, dict):
                    file_id = file_id or file_info.get("file_id")
                video_url = res.get("video_url") or res.get("data", {}).get("video_url")
                if file_id and not video_url:
                    try:
                        dl = api_get(f"/v1/files/retrieve?file_id={file_id}")
                        video_url = (
                            dl.get("file", {}).get("download_url")
                            or dl.get("download_url")
                        )
                    except Exception as e:
                        print(f"[poll] retrieve error {sid}: {e}")
                if video_url:
                    dest = t["file"]
                    print(f"[poll] download {sid} -> {dest}")
                    download_file(video_url, dest)
                    t["status"] = "Downloaded"
                else:
                    t["status"] = "Success"
                    print(f"[poll] no url for {sid}: {json.dumps(res)[:400]}")
            elif status in ("Failed", "Fail", "failed"):
                t["status"] = "Failed"
            else:
                t["status"] = status
        with open(TASKS_FILE, "w", encoding="utf-8") as f:
            json.dump(tasks, f, ensure_ascii=False, indent=2)
        pending = [k for k, v in tasks.items() if v.get("status") not in ("Success", "Failed", "Downloaded")]
        if pending:
            time.sleep(interval)
    return tasks


def main():
    os.makedirs(CLIPS, exist_ok=True)
    os.makedirs(AUDIO, exist_ok=True)
    os.makedirs(SUBS, exist_ok=True)
    os.makedirs(FINAL, exist_ok=True)
    scenes = load_scenes()
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    force = "--force" in sys.argv[1:]
    mode = args[0] if args else "all"
    if mode in ("vertical", "all"):
        from media_vertical import verticalize_all

        verticalize_all(force=force)
    if mode in ("tts", "all"):
        run_tts(scenes, force=force)
    if mode in ("submit", "all"):
        for i in range(0, len(scenes), 3):
            submit_batch(scenes, i, 3)
            time.sleep(2)
    if mode in ("poll", "all"):
        poll_all()
    print("done", mode)


if __name__ == "__main__":
    main()
