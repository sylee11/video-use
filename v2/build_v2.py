"""
v2/build_v2.py — Render, Stitch, Mux Synchronized Audio & Verify V2.0 Video.

Usage:
  ./.manim-env/bin/python -m v2.build_v2 preview
  ./.manim-env/bin/python -m v2.build_v2 final
"""

import os
import subprocess
import sys

from v2.audio import render_audio_track
from v2.scenes import AUDIO_EVENTS_V2

SCENES = [
    "V2_Opening",
    "V2_Rally",
    "V2_Smash",
    "V2_DefensiveSave",
    "V2_Ending",
]


def run(cmd: list[str]):
    print(">>", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def build(mode: str):
    os.makedirs("output", exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"

    if mode == "preview":
        res = "360,640"
        fps = "15"
        folder = "640p15"
        out_mp4 = "output/preview_v2.mp4"
        review_jpg = "output/preview_v2_review.jpg"
    elif mode == "final":
        res = "1080,1920"
        fps = "30"
        folder = "1920p30"
        out_mp4 = "output/final_v2.mp4"
        review_jpg = "output/final_v2_review.jpg"
    else:
        raise ValueError(f"Unknown mode: {mode}")

    # 1. Render all 5 V2 scenes
    run([manim_bin, "-r", res, "--fps", fps, "v2/scenes.py", *SCENES])

    # 2. Stitch silent video
    concat_file = f"concat_v2_{mode}.txt"
    with open(concat_file, "w") as f:
        for sc in SCENES:
            f.write(f"file 'media/videos/scenes/{folder}/{sc}.mp4'\n")

    silent_mp4 = f"output/_silent_v2_{mode}.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", silent_mp4, "-loglevel", "error"])

    # 3. Probe exact video duration & synthesize synchronized audio track
    dur_str = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip()
    total_dur = float(dur_str)
    wav_path = "output/audio_v2.wav"
    render_audio_track(AUDIO_EVENTS_V2, total_dur, wav_path)

    # 4. Mux H.264 video + AAC 192k stereo audio
    run([
        "ffmpeg", "-y",
        "-i", silent_mp4,
        "-i", wav_path,
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        out_mp4,
        "-loglevel", "error",
    ])
    os.remove(silent_mp4)

    # 5. Extract review contact sheet (24 evenly spaced frames across full video)
    fps_sample = 24.0 / max(1.0, total_dur)
    run([
        "ffmpeg", "-y", "-i", out_mp4,
        "-vf", f"fps={fps_sample:.4f},scale=216:384,drawtext=text='%{{pts\\:flt}}s':x=8:y=8:fontsize=20:fontcolor=red:box=1:boxcolor=white@0.8,tile=6x4",
        "-frames:v", "1",
        review_jpg,
        "-loglevel", "error",
    ])

    # 6. Print final stream verification
    info = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration,size", "-of", "default=noprint_wrappers=1", out_mp4],
        text=True,
    )
    print(f"\n=== BUILT {out_mp4} ===\n{info}")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "preview")
