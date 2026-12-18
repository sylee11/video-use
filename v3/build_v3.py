"""
v3/build_v3.py — Render, Stitch, Auto-Sync Audio & Extract Review Strips for V3.0.

Usage:
  ./.manim-env/bin/python -m v3.build_v3 preview   # 11.4s focused Rally->Smash->Dive preview
  ./.manim-env/bin/python -m v3.build_v3 final     # ~37.5s full 1080x1920 30fps production MP4
"""

import os
import subprocess
import sys

from v2.audio import render_audio_track
from v3.scenes import build_full_match_controller, build_preview_controller


def run(cmd: list[str]):
    print(">>", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def build_preview():
    os.makedirs("output", exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"

    # 1. Render V3_Preview at draft 540x960 30fps (crisp enough to inspect racket/strings/shuttle!)
    run([manim_bin, "-r", "540,960", "--fps", "30", "v3/scenes.py", "V3_Preview"])
    silent_mp4 = "media/videos/scenes/960p30/V3_Preview.mp4"

    # 2. Auto-generate synchronized audio directly from MatchController
    ctrl, _ = build_preview_controller()
    events = ctrl.audio_events_real(scene_real_offset=0.0)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())
    wav = "output/audio_v3_preview.wav"
    render_audio_track(events, dur, wav)

    out_mp4 = "output/preview_v3.mp4"
    run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
        out_mp4, "-loglevel", "error",
    ])

    # 3. Extract 16-frame contact sheet across the 11.4s preview for Phase 5 self-review
    fps_sample = 16.0 / max(1.0, dur)
    run([
        "ffmpeg", "-y", "-i", out_mp4,
        "-vf", f"fps={fps_sample:.4f},scale=270:480,drawtext=text='%{{pts\\:flt}}s':x=8:y=8:fontsize=22:fontcolor=red:box=1:boxcolor=white@0.85,tile=4x4",
        "-frames:v", "1", "output/preview_v3_review.jpg", "-loglevel", "error",
    ])

    info = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration,size", "-of", "default=noprint_wrappers=1", out_mp4],
        text=True,
    )
    print(f"\n=== BUILT {out_mp4} ===\n{info}")


def build_final():
    os.makedirs("output", exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    scenes = ["V3_Opening", "V3_FullMatch", "V3_Ending"]

    # 1. Render all 3 unified scenes at full 1080x1920 30 FPS
    run([manim_bin, "-r", "1080,1920", "--fps", "30", "v3/scenes.py", *scenes])

    # 2. Stitch silent video
    concat_file = "concat_v3_final.txt"
    with open(concat_file, "w") as f:
        for sc in scenes:
            f.write(f"file 'media/videos/scenes/1920p30/{sc}.mp4'\n")

    silent_mp4 = "output/_silent_v3_final.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", silent_mp4, "-loglevel", "error"])

    # 3. Auto-generate synchronized audio from MatchController (Opening = 2.0s offset, Ending victory at +31.7s)
    ctrl, _ = build_full_match_controller()
    events = ctrl.audio_events_real(scene_real_offset=2.0)
    events.append((2.0 + ctrl.time_warp.real_duration + 0.25, "victory", 0.0))

    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())
    wav = "output/audio_v3_final.wav"
    render_audio_track(events, dur, wav)

    out_mp4 = "output/final_v3.mp4"
    run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
        out_mp4, "-loglevel", "error",
    ])
    os.remove(silent_mp4)

    # 4. Extract 24-frame review contact sheet across full video
    fps_sample = 24.0 / max(1.0, dur)
    run([
        "ffmpeg", "-y", "-i", out_mp4,
        "-vf", f"fps={fps_sample:.4f},scale=216:384,drawtext=text='%{{pts\\:flt}}s':x=8:y=8:fontsize=20:fontcolor=red:box=1:boxcolor=white@0.85,tile=6x4",
        "-frames:v", "1", "output/final_v3_review.jpg", "-loglevel", "error",
    ])

    info = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration,size", "-of", "default=noprint_wrappers=1", out_mp4],
        text=True,
    )
    print(f"\n=== BUILT {out_mp4} ===\n{info}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    if mode == "preview":
        build_preview()
    elif mode == "final":
        build_final()
    else:
        raise ValueError(f"Unknown mode: {mode}")
