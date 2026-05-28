#!/usr/bin/env python3
"""Merge clips, narration, subtitles into final video."""
import json
import os
import re
import subprocess
import sys

ROOT = r"C:\Users\47990\Videos\ai-mcp-output"
CLIPS = os.path.join(ROOT, "clips")
AUDIO = os.path.join(ROOT, "audio")
SUBS = os.path.join(ROOT, "subs")
FINAL = os.path.join(ROOT, "final")
FFMPEG = r"C:\Users\47990\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
FFPROBE = r"C:\Users\47990\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffprobe.exe"
N_SCENES = 9
XFADE = 0.4


def probe_duration(path):
    out = subprocess.check_output(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        text=True,
    ).strip()
    return float(out)


def parse_srt_time(t):
    h, m, rest = t.split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def format_srt_time(sec):
    ms = int(round((sec - int(sec)) * 1000))
    sec = int(sec)
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def merge_srts(offsets):
    blocks = []
    idx = 1
    for i in range(1, N_SCENES + 1):
        sid = f"scene{i:02d}"
        path = os.path.join(SUBS, f"{sid}.srt")
        if not os.path.isfile(path):
            continue
        text = open(path, encoding="utf-8").read().strip()
        off = offsets[i - 1]
        for block in re.split(r"\n\n+", text):
            lines = block.strip().splitlines()
            if len(lines) < 3:
                continue
            times = lines[1]
            start_s, end_s = times.split(" --> ")
            start = parse_srt_time(start_s) + off
            end = parse_srt_time(end_s) + off
            body = "\n".join(lines[2:])
            blocks.append(f"{idx}\n{format_srt_time(start)} --> {format_srt_time(end)}\n{body}")
            idx += 1
    out = os.path.join(SUBS, "full.srt")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n\n".join(blocks) + "\n")
    return out


def read_srt_entries(path):
    text = open(path, encoding="utf-8").read().strip()
    entries = []
    for block in re.split(r"\n\n+", text):
        lines = block.strip().splitlines()
        if len(lines) < 3:
            continue
        start_s, end_s = lines[1].split(" --> ")
        body = "\\N".join(lines[2:]).replace("{", "\\{").replace("}", "\\}")
        entries.append(
            {
                "start": parse_srt_time(start_s),
                "end": parse_srt_time(end_s),
                "text": body,
            }
        )
    return entries


def ass_time(sec):
    cs = int(round(sec * 100))
    s = cs // 100
    c = cs % 100
    h = s // 3600
    m = (s % 3600) // 60
    s = s % 60
    return f"{h}:{m:02d}:{s:02d}.{c:02d}"


def sample_sub_region_luma(video, t):
    """Sample lower subtitle region luma at time t, return 0-255."""
    probe_t = max(0.0, t)
    cmd = [
        FFMPEG,
        "-ss",
        f"{probe_t:.3f}",
        "-i",
        video,
        "-vframes",
        "1",
        "-vf",
        "crop=iw*0.82:ih*0.26:iw*0.09:ih*0.70,signalstats,metadata=print:file=-",
        "-f",
        "null",
        "-",
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    out = (r.stderr or "") + "\n" + (r.stdout or "")
    m = re.findall(r"lavfi\\.signalstats\\.YAVG=([0-9.]+)", out)
    if not m:
        return 128.0
    return float(m[-1])


def make_adaptive_ass(video, srt_path, out_path):
    """Generate ASS with per-line auto contrast styles."""
    entries = read_srt_entries(srt_path)
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Bright,Microsoft YaHei,16,&H00F7E7CC,&H00F7E7CC,&H80000000,&H6A000000,0,0,0,0,100,100,0,0,3,1.2,0,2,80,80,120,1
Style: Dark,Microsoft YaHei,16,&H001A1A1A,&H001A1A1A,&H80FFFFFF,&H66FFFFFF,0,0,0,0,100,100,0,0,3,1.2,0,2,80,80,120,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    lines = [header]
    for e in entries:
        mid = (e["start"] + e["end"]) / 2.0
        yavg = sample_sub_region_luma(video, mid)
        style = "Dark" if yavg > 140 else "Bright"
        lines.append(
            f"Dialogue: 0,{ass_time(e['start'])},{ass_time(e['end'])},{style},,0,0,0,,{e['text']}"
        )
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return out_path


def run(cmd, timeout=600):
    print("[cmd]", " ".join(cmd[:8]), "...")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        print(r.stderr[-2000:])
        raise RuntimeError(f"ffmpeg failed: {r.returncode}")
    return r


def concat_video_xfade(paths, out_path):
    """Concat with short crossfade between clips."""
    if len(paths) == 1:
        run([FFMPEG, "-y", "-i", paths[0], "-c", "copy", out_path])
        return probe_duration(out_path)

    durs = [probe_duration(p) for p in paths]
    inputs = []
    for p in paths:
        inputs.extend(["-i", p])

    # Chain xfade: [0][1]xfade->[v01]; [v01][2]xfade->...
    parts = []
    offset = durs[0] - XFADE
    prev = "[0:v]"
    for i in range(1, len(paths)):
        nxt = f"[{i}:v]"
        out = f"[vx{i}]" if i < len(paths) - 1 else "[vout]"
        parts.append(
            f"{prev}{nxt}xfade=transition=fade:duration={XFADE}:offset={offset:.3f}{out}"
        )
        prev = out
        if i < len(paths) - 1:
            offset += durs[i] - XFADE

    fc = ";".join(parts)
    cmd = [
        FFMPEG, "-y", *inputs, "-filter_complex", fc, "-map", "[vout]", "-an",
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "20", "-movflags", "+faststart",
        out_path,
    ]
    run(cmd, timeout=900)
    return probe_duration(out_path)


def build_narration(paths, offsets, total_dur, out_path):
    """Mix narration tracks at scene start times on a silent bed."""
    inputs = ["-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo:d={total_dur:.3f}"]
    for ap in paths:
        inputs.extend(["-i", ap])
    parts = ["[0:a]asetpts=PTS-STARTPTS[base]"]
    mix_ins = ["[base]"]
    for i, off in enumerate(offsets):
        delay_ms = int(off * 1000)
        tag = f"d{i}"
        slot = (offsets[i + 1] - off) if i < len(offsets) - 1 else max(0.2, total_dur - off)
        fade_start = max(0.0, slot - 0.18)
        parts.append(
            f"[{i + 1}:a]atrim=0:{slot:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=out:st={fade_start:.3f}:d=0.18,"
            f"adelay={delay_ms}|{delay_ms}[{tag}]"
        )
        mix_ins.append(f"[{tag}]")
    n = len(mix_ins)
    parts.append(f"{''.join(mix_ins)}amix=inputs={n}:duration=first:dropout_transition=0[aout]")
    fc = ";".join(parts)
    cmd = [FFMPEG, "-y", *inputs, "-filter_complex", fc, "-map", "[aout]", "-c:a", "aac", "-b:a", "192k", out_path]
    run(cmd, timeout=300)
    return out_path


def mux_and_subtitle(video, audio, srt, out_path):
    # Convert SRT -> adaptive ASS, then burn subtitles.
    ass_path = os.path.join(SUBS, "full_adaptive.ass")
    make_adaptive_ass(video, srt, ass_path)
    ass_esc = ass_path.replace("\\", "/").replace(":", "\\:")
    vf = f"subtitles='{ass_esc}'"
    cmd = [
        FFMPEG, "-y", "-i", video, "-i", audio,
        "-filter_complex", f"[0:v]{vf}[v];[1:a]volume=1.0[a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        out_path,
    ]
    run(cmd, timeout=900)


def add_title(video_in, out_path, title="The Lost Messenger of the Moonlit Forest"):
    dur = probe_duration(video_in)
    title_esc = title.replace(":", "\\:").replace("'", "\\'")
    vf = (
        f"tpad=stop_mode=clone:stop_duration=4,"
        f"drawtext=text='{title_esc}':fontcolor=white@0.9:fontsize=28:"
        f"x=(w-text_w)/2:y=h*0.45:enable='between(t,{dur:.2f},{dur+4:.2f})',"
        f"fade=t=out:st={dur+3.5}:d=0.5"
    )
    cmd = [
        FFMPEG, "-y", "-i", video_in,
        "-vf", vf,
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart", out_path,
    ]
    run(cmd, timeout=600)


def main():
    os.makedirs(FINAL, exist_ok=True)
    force_v = "--force" in sys.argv
    from media_vertical import verticalize_all

    print("[merge] ensure vertical 1080x1920 clips ...")
    verticalize_all(force=force_v)
    vpaths = [os.path.join(CLIPS, f"scene{i:02d}.mp4") for i in range(1, N_SCENES + 1)]
    apaths = [os.path.join(AUDIO, f"scene{i:02d}.mp3") for i in range(1, N_SCENES + 1)]
    for p in vpaths + apaths:
        if not os.path.isfile(p):
            sys.exit(f"Missing: {p}")

    durs = [probe_duration(p) for p in vpaths]
    # Timeline after xfades
    offsets = [0.0]
    total = durs[0]
    for i in range(1, N_SCENES):
        offsets.append(total - XFADE)
        total += durs[i] - XFADE

    print("[merge] srt ...")
    srt = merge_srts(offsets)

    merged_v = os.path.join(FINAL, "merged_video.mp4")
    print("[merge] video xfade ...")
    concat_video_xfade(vpaths, merged_v)

    total_v = probe_duration(merged_v)
    narr = os.path.join(FINAL, "narration.m4a")
    print("[merge] narration ...")
    build_narration(apaths, offsets, total_v + 4, narr)

    with_subs = os.path.join(FINAL, "moonlit_forest_with_subs.mp4")
    print("[merge] mux + subtitles ...")
    mux_and_subtitle(merged_v, narr, srt, with_subs)

    final = os.path.join(FINAL, "The_Lost_Messenger_of_the_Moonlit_Forest.mp4")
    print("[merge] title card ...")
    add_title(with_subs, final)

    meta = {
        "final": final,
        "duration_sec": probe_duration(final),
        "clips": vpaths,
        "offsets": offsets,
    }
    with open(os.path.join(ROOT, "production_status.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print("[done]", final, f"duration={meta['duration_sec']:.1f}s")


if __name__ == "__main__":
    main()
