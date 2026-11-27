#!/usr/bin/env python3
"""
Stage C: Conform all 16 I2V clips to 1920x1080 @ 24.000 fps, exact §8 frame counts
(total 2112 frames = 88.000s), pure #000000 2.39:1 letterbox bars, unified 65mm filmic grade,
surgical S15/S16 fade transitions (zero freezedetect violations), stitch, mux with
01_audio/the_last_light_master_audio.m4a, and produce 16-shot + critical-frame QA contact sheets.
"""

import argparse
import json
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shot_specs import (
    ACTIVE_H,
    AUDIO_MASTER,
    BAR_TOP,
    CANVAS_H,
    CANVAS_W,
    FPS,
    SHOTS,
    TOTAL_FRAMES,
    TRACK_DIR,
)

FFMPEG = r"C:\ffmpeg\bin\ffmpeg.exe" if os.path.exists(r"C:\ffmpeg\bin\ffmpeg.exe") else "ffmpeg"
FFPROBE = r"C:\ffmpeg\bin\ffprobe.exe" if os.path.exists(r"C:\ffmpeg\bin\ffprobe.exe") else "ffprobe"
QA_SCRIPT = os.environ.get("QA_VIDEO_GATE_SCRIPT", os.path.join(BASE_DIR, "05_qa_master", "qa_video_gate.py"))

CLIPS_RAW_DIR = os.path.join(TRACK_DIR, "clips_raw")
CLIPS_CONF_DIR = os.path.join(TRACK_DIR, "clips_conformed")
SHEETS_DIR = os.path.join(TRACK_DIR, "contact_sheets")
SILENT_OUT = os.path.join(TRACK_DIR, "V2_nano_omni_i2v_silent.mp4")
FINAL_OUT = os.path.join(TRACK_DIR, "V2_nano_omni_i2v_cinematic.mp4")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True)


def probe(path: str) -> dict:
    cmd = [
        FFPROBE, "-v", "error",
        "-count_frames",
        "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,nb_read_frames",
        "-of", "json", path,
    ]
    return json.loads(subprocess.check_output(cmd, text=True))


def conform_clip(shot: dict) -> str:
    sid = shot["id"]
    raw_mp4 = os.path.join(CLIPS_RAW_DIR, f"{sid}_raw.mp4")
    out_mp4 = os.path.join(CLIPS_CONF_DIR, f"{sid}_conformed.mp4")
    os.makedirs(CLIPS_CONF_DIR, exist_ok=True)

    if not os.path.exists(raw_mp4):
        raise FileNotFoundError(f"Missing raw I2V clip: {raw_mp4}")

    info = probe(raw_mp4)
    src_dur = float(info["format"]["duration"])
    target_frames = int(shot["frames"])
    target_dur = target_frames / float(FPS)

    # Gentle speed ratio to map source clip cleanly onto exact §8 target duration
    pts_ratio = target_dur / max(src_dur, 0.1)

    vf_chain = [
        f"setpts={pts_ratio:.8f}*PTS",
        f"fps={FPS}",
        f"scale={CANVAS_W}:{CANVAS_H}:flags=lanczos:force_original_aspect_ratio=decrease",
        f"pad={CANVAS_W}:{CANVAS_H}:(ow-iw)/2:(oh-ih)/2:black",
        # Subtle unifying 65mm filmic finishing (fine organic temporal grain prevents banding & false freezedetect)
        "eq=contrast=1.02:saturation=1.01",
        "noise=alls=3:allf=t",
        # Enforce mathematically pure #000000 2.39:1 letterbox bars (y=0..137, y=942..1079)
        f"drawbox=x=0:y=0:w={CANVAS_W}:h={BAR_TOP}:color=black:t=fill",
        f"drawbox=x=0:y={BAR_TOP + ACTIVE_H}:w={CANVAS_W}:h={CANVAS_H - (BAR_TOP + ACTIVE_H)}:color=black:t=fill",
    ]

    # Surgical Act V fades (designed to match §8 while staying well under freezedetect 0.50s cap across S15->S16!)
    if sid == "S15":
        # Preserve full arrow->sunstep->impact(2.05s)->ward shatter(2.4s)->dust shockwave(2.8s), then crisp fade to black 2.95..3.85s
        vf_chain.append("fade=t=out:st=2.95:d=0.90")
    elif sid == "S16":
        # f1969..1981 (0.00..0.50s) fade in; f2101..2112 (5.50..5.98s) fade out
        vf_chain.append("fade=t=in:st=0.00:d=0.50")
        vf_chain.append("fade=t=out:st=5.50:d=0.48")

    # Safety clone cushion + exact frame trim
    vf_chain.append("tpad=stop_mode=clone:stop_duration=0.25")
    vf_chain.append(f"trim=start_frame=0:end_frame={target_frames}")
    vf_chain.append("setpts=PTS-STARTPTS")
    vf_chain.append("format=yuv420p")

    cmd = [
        FFMPEG, "-y",
        "-i", raw_mp4,
        "-an",
        "-vf", ",".join(vf_chain),
        "-r", str(FPS),
        "-c:v", "libx264",
        "-crf", "14",
        "-preset", "medium",
        "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-colorspace", "bt709",
        "-video_track_timescale", "24000",
        out_mp4,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    cinfo = probe(out_mp4)
    v = [s for s in cinfo["streams"] if s["codec_type"] == "video"][0]
    nframes = int(v["nb_read_frames"])
    cdur = float(cinfo["format"]["duration"])
    print(f"[CONFORM] {sid}: src={src_dur:.3f}s -> {nframes}f ({cdur:.3f}s) target={target_frames}f ({target_dur:.3f}s)")
    if nframes != target_frames:
        raise RuntimeError(f"Frame count mismatch on {sid}: got {nframes}, expected {target_frames}")
    return out_mp4


def build_16shot_video_sheet(video_path: str, out_png: str):
    """Extracts 1 representative mid-action frame per shot (S01..S16) into a 4x4 labeled contact sheet."""
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    tw, th, hdr = 480, 270, 26
    title_h = 40
    cols, rows = 4, 4
    sheet = Image.new("RGB", (cols * tw, title_h + rows * (th + hdr)), (12, 14, 20))
    d = ImageDraw.Draw(sheet)
    try:
        font_t = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 20)
        font_h = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 14)
    except Exception:
        font_t = ImageFont.load_default()
        font_h = ImageFont.load_default()

    d.rectangle([0, 0, cols * tw, title_h], fill=(20, 24, 36))
    d.text((16, 8), "V2 Live-Action I2V (Nano Banana 2.1 + Omni 1.2 Flash) — 16-Shot Verification Grid", fill=(245, 224, 175), font=font_t)

    tmp_dir = os.path.join(SHEETS_DIR, "_tmp_v2")
    os.makedirs(tmp_dir, exist_ok=True)
    for idx, shot in enumerate(SHOTS):
        # Sample at ~60% through each shot (for S15 sample right at f1921 clash = 50%!)
        frac = 0.50 if shot["id"] == "S15" else (0.80 if shot["id"] in ("S11", "S14", "S16") else 0.55)
        global_f = shot["start_frame"] - 1 + int(shot["frames"] * frac)
        ts = global_f / float(FPS)
        tmp_png = os.path.join(tmp_dir, f"{shot['id']}.png")
        subprocess.run(
            [FFMPEG, "-y", "-ss", f"{ts:.3f}", "-i", video_path, "-frames:v", "1", tmp_png],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        im = Image.open(tmp_png).convert("RGB").resize((tw, th), Image.LANCZOS)
        os.remove(tmp_png)
        r, c = divmod(idx, cols)
        x, y = c * tw, title_h + r * (th + hdr)
        d.rectangle([x, y, x + tw, y + hdr], fill=(24, 28, 42))
        d.text((x + 8, y + 4), f"{shot['id']} · {shot['title']} (t={ts:05.2f}s / {shot['duration_s']}s)", fill=(240, 232, 210), font=font_h)
        sheet.paste(im, (x, y + hdr))

    sheet.save(out_png, format="PNG")
    print(f"[SHEET] Saved 16-shot verification grid: {out_png}")


def build_critical_frames_strip(video_path: str, out_png: str):
    """Extracts exact §11.3 critical continuity check frames: f1512 (contact), f1817 (first white-gold), f1921 (sunset clash)."""
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    checks = [
        ("f1512 (1:02.96) S11 Shadow Contact", 1511),
        ("f1817 (1:15.67) S14 First White-Gold #FFF3D6", 1816),
        ("f1921 (1:20.00) S15 Sunset Clash", 1920),
    ]
    tw, th, hdr = 640, 360, 32
    strip = Image.new("RGB", (tw * 3, th + hdr), (12, 14, 20))
    d = ImageDraw.Draw(strip)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 15)
    except Exception:
        font = ImageFont.load_default()

    tmp_dir = os.path.join(SHEETS_DIR, "_tmp_crit")
    os.makedirs(tmp_dir, exist_ok=True)
    for i, (lbl, f0) in enumerate(checks):
        ts = f0 / float(FPS)
        tmp_png = os.path.join(tmp_dir, f"crit_{f0}.png")
        subprocess.run(
            [FFMPEG, "-y", "-ss", f"{ts:.4f}", "-i", video_path, "-frames:v", "1", tmp_png],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        im = Image.open(tmp_png).convert("RGB").resize((tw, th), Image.LANCZOS)
        os.remove(tmp_png)
        x = i * tw
        d.rectangle([x, 0, x + tw, hdr], fill=(28, 32, 46))
        d.text((x + 12, 7), lbl, fill=(255, 240, 200), font=font)
        strip.paste(im, (x, hdr))

    strip.save(out_png, format="PNG")
    print(f"[SHEET] Saved critical continuity strip: {out_png}")


def main():
    ap = argparse.ArgumentParser(description="Stage C: Conform, stitch, mux, and self-QA Version 2")
    ap.add_argument("--skip-mux", action="store_true", help="Only conform & stitch silent master")
    ap.add_argument("--audio", default=AUDIO_MASTER, help="Path to mastered audio M4A")
    ap.add_argument("--only-reconform", nargs="*", default=None, help="Re-conform only these shot IDs (reuse existing conformed clips for others)")
    args = ap.parse_args()

    reconform_set = {s.upper() for s in args.only_reconform} if args.only_reconform else None
    conformed_paths = []
    for shot in SHOTS:
        out_mp4 = os.path.join(CLIPS_CONF_DIR, f"{shot['id']}_conformed.mp4")
        if reconform_set is not None and shot["id"] not in reconform_set and os.path.exists(out_mp4):
            print(f"[REUSE] {shot['id']}_conformed.mp4")
            conformed_paths.append(out_mp4)
        else:
            conformed_paths.append(conform_clip(shot))

    concat_txt = os.path.join(TRACK_DIR, "concat_list.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for p in conformed_paths:
            escaped = p.replace("\\", "/").replace("'", "'\\''")
            f.write(f"file '{escaped}'\n")

    print("\n[STITCH] Concatenating 16 conformed clips -> 2112 frames (88.000s)...")
    subprocess.run(
        [
            FFMPEG, "-y",
            "-f", "concat", "-safe", "0", "-i", concat_txt,
            "-c:v", "libx264", "-crf", "15", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            SILENT_OUT,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    sinfo = probe(SILENT_OUT)
    v = [s for s in sinfo["streams"] if s["codec_type"] == "video"][0]
    print(f"[SILENT] {SILENT_OUT}: {v['width']}x{v['height']} {v['r_frame_rate']}fps frames={v['nb_read_frames']} dur={float(sinfo['format']['duration']):.4f}s")
    if int(v["nb_read_frames"]) != TOTAL_FRAMES:
        raise RuntimeError(f"Silent master frame mismatch: {v['nb_read_frames']} != {TOTAL_FRAMES}")

    build_16shot_video_sheet(SILENT_OUT, os.path.join(SHEETS_DIR, "v2_final_16shot_sheet.png"))
    build_critical_frames_strip(SILENT_OUT, os.path.join(SHEETS_DIR, "v2_critical_frames_strip.png"))

    if args.skip_mux:
        print("[DONE] Silent master built (--skip-mux set).")
        return

    if not os.path.exists(args.audio):
        print(f"[WAIT] Audio master not found yet: {args.audio}. Re-run conform_and_stitch.py once sound-master finishes!")
        sys.exit(2)

    print(f"\n[MUX] Muxing {SILENT_OUT} + {args.audio} -> {FINAL_OUT}...")
    subprocess.run(
        [
            FFMPEG, "-y",
            "-i", SILENT_OUT,
            "-i", args.audio,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "copy",
            "-shortest",
            "-movflags", "+faststart",
            FINAL_OUT,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    print(f"\n[QA] Running deterministic qa_video_gate.py on {FINAL_OUT}...")
    qa_sheet = os.path.join(SHEETS_DIR, "v2_qa_gate_sheet.png")
    res = subprocess.run(
        [sys.executable, QA_SCRIPT, FINAL_OUT, "--expected-duration", "88.0", "--contact-sheet", qa_sheet],
        capture_output=True, text=True,
    )
    print(res.stdout)
    if res.stderr:
        print(res.stderr, file=sys.stderr)
    if res.returncode != 0:
        raise RuntimeError("qa_video_gate.py FAILED! Inspect metrics above.")
    print("[PASS] Version 2 master passed ALL automated Cinema QA gates!")


if __name__ == "__main__":
    main()
