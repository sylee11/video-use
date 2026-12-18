"""
v4/cli.py — Reusable CLI for Stickman Badminton V4 Pipeline.

Subcommands:
  analyze <input_video> [--name <slug>]
      Inspects metadata, creates output/<slug>/, extracts source contact sheets
      so you/the agent can annotate the real rally faithfully.

  render [--name <slug>] [--mode preview|final|thumb|all] [--format impossible_saves|epic_smash|crazy_rally]
      Renders V4 short-form video (Frame-0 Action Hook, full-court 2.5D height + shadow,
      4-layer Stylized Realistic Audio <= -1.0 dBTP) into output/<slug>/.

  titles <slug> [--format impossible_saves|epic_smash|crazy_rally]
      Generates bilingual (EN + VI) TikTok / Shorts / Reels titles & hashtags in output/<slug>/tiktok_titles.md.
"""

import argparse
import os
import re
import subprocess
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)


def _slug_from_path(path: str) -> str:
    base = os.path.splitext(os.path.basename(path))[0]
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", base).strip("_") or "match"


def _run(cmd: list[str]):
    print(">>", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def cmd_analyze(args):
    src = args.input_video
    if not os.path.exists(src):
        print(f"ERROR: Source video not found: {src}", file=sys.stderr)
        sys.exit(1)

    slug = args.name or _slug_from_path(src)
    out_dir = os.path.join("output", slug)
    os.makedirs(out_dir, exist_ok=True)

    # 1. Probe metadata
    info = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate,duration,nb_frames",
            "-of", "default=noprint_wrappers=1", src,
        ],
        text=True,
    )
    print(f"=== SOURCE VIDEO: {src} -> {out_dir}/ ===\n{info}")

    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", src],
        text=True,
    ).strip())

    # 2. Extract overview 24-frame contact sheet across full video
    fps_ov = 24.0 / max(1.0, dur)
    ov_jpg = os.path.join(out_dir, "source_overview.jpg")
    _run([
        "ffmpeg", "-y", "-i", src,
        "-vf", f"fps={fps_ov:.4f},scale=216:384,drawtext=text='%{{pts\\:flt}}s':x=8:y=8:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.75,tile=6x4",
        "-frames:v", "1", ov_jpg, "-loglevel", "error",
    ])
    print(f"Saved contact sheet: {ov_jpg}")
    print(f"Next step: inspect {ov_jpg}, map the real shots, then run `./stickman-v4 render --name {slug} --mode all`")


def cmd_titles(args):
    out_dir = os.path.join("output", args.name)
    os.makedirs(out_dir, exist_ok=True)
    fmt = args.format

    templates = {
        "impossible_saves": (
            "NO WAY he saved that smash?! 😱🏸 Watch till the end for the insane comeback! Would you save this? 👇",
            "KHÔNG THỂ TIN NỔI pha cứu cầu này!! 😱🏸 Xem đến cuối pha lội ngược dòng cực gắt! Bạn có cứu nổi quả này không? 👇",
        ),
        "epic_smash": (
            "WHAT A SMASH!! 💥🏸 Pure stickman badminton speed & physics! Rate this shot 1–10 👇",
            "QUẢ ĐẬP CẦU QUÁ CHÁY!! 💥🏸 Hoạt hình cầu lông người que chuẩn vật lý! Chấm pha này mấy điểm? 👇",
        ),
        "crazy_rally": (
            "THIS RALLY NEVER ENDS!! 🔥🏸 From tight net drops to back-court jump smashes — who won? 👇",
            "PHA CẦU ĐÔI CÔNG KHÔNG HỒI KẾT!! 🔥🏸 Từ bỏ nhỏ sát lưới đến bật đập cuối sân — đội nào thắng? 👇",
        ),
    }
    en_title, vi_title = templates.get(fmt, templates["impossible_saves"])

    md = f"""# TikTok / Shorts / Reels Titles — `{args.name}` (`{fmt}`)

## 🇬🇧 English
**Caption:**
> {en_title}
>
> `#badminton #stickman #stickmanbadminton #badmintonlovers #bwf #sportsanimation #shorts #fyp`

## 🇻🇳 Tiếng Việt
**Caption:**
> {vi_title}
>
> `#caulong #stickman #stickmanbadminton #caulongvietnam #hoathinhnguoique #smash #xuhuong #fyp`
"""
    out_md = os.path.join(out_dir, "tiktok_titles.md")
    with open(out_md, "w") as f:
        f.write(md)
    print(f"Saved bilingual TikTok titles: {out_md}")


def cmd_render(args):
    import v4.story_engine as se

    se.ACTIVE_FORMAT = se.FORMATS[args.format]
    se.OUT_DIR = os.path.join("output", args.name)
    os.makedirs(se.OUT_DIR, exist_ok=True)

    if args.mode in ("preview", "all"):
        se.build_preview()
    if args.mode in ("final", "all"):
        se.build_final()
    if args.mode in ("thumb", "all"):
        se.build_thumb()


def main():
    p = argparse.ArgumentParser(prog="stickman-v4", description="Stickman Badminton V4 Production CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    pa = sub.add_parser("analyze", help="Inspect source video and extract overview contact sheet")
    pa.add_argument("input_video", help="Path to source badminton MP4")
    pa.add_argument("--name", help="Output folder slug inside output/ (default: filename)")
    pa.set_defaults(func=cmd_analyze)

    pr = sub.add_parser("render", help="Render V4 preview, final MP4, and/or thumbnail")
    pr.add_argument("--name", default="v4", help="Output folder slug inside output/ (default: v4)")
    pr.add_argument("--mode", choices=["preview", "final", "thumb", "all"], default="all")
    pr.add_argument("--format", choices=["impossible_saves", "epic_smash", "crazy_rally"], default="impossible_saves")
    pr.set_defaults(func=cmd_render)

    pt = sub.add_parser("titles", help="Generate bilingual EN + VI TikTok titles")
    pt.add_argument("name", help="Output folder slug inside output/")
    pt.add_argument("--format", choices=["impossible_saves", "epic_smash", "crazy_rally"], default="impossible_saves")
    pt.set_defaults(func=cmd_titles)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
