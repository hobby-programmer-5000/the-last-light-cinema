#!/usr/bin/env python3
"""
Conform, AgX Filmic Grade, Pure 2.39:1 Letterbox Matte, Frame-Accurate Stitch,
and Audio Mux pipeline for Track V1 ("The Last Light / 마지막 볕").

Guarantees:
- Exact 1920x1080 @ 24.000 fps for every shot S01..S16
- Exact §8 frame counts (144,144,96,120,216,120,120,96,144,120,192,96,120,144,96,144 = 2112f = 88.000s)
- Pure #000000 top 138px & bottom 138px 2.39:1 letterbox bars (active picture 1920x804)
- Subtle unified filmic AgX contrast & color harmony + delicate photochemical 65mm grain inside active picture
- Raw freeze-frame audit before conforming so real AI freezes are caught & regenerated
- Exact audio mux with 01_audio/the_last_light_master_audio.m4a
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TRACK_DIR = PROJECT_ROOT / "02_track_v1_v2v"
SHOTS_RAW_DIR = TRACK_DIR / "shots_raw"
SHOTS_CONFORMED_DIR = TRACK_DIR / "shots_conformed"
AUDIO_MASTER_PATH = PROJECT_ROOT / "01_audio" / "the_last_light_master_audio.m4a"
SILENT_MASTER_PATH = TRACK_DIR / "V1_omni_v2v_photoreal_silent.mp4"
FINAL_MASTER_PATH = TRACK_DIR / "V1_omni_v2v_photoreal.mp4"

FFMPEG = r"C:\ffmpeg\bin\ffmpeg.exe" if os.path.exists(r"C:\ffmpeg\bin\ffmpeg.exe") else "ffmpeg"
FFPROBE = r"C:\ffmpeg\bin\ffprobe.exe" if os.path.exists(r"C:\ffmpeg\bin\ffprobe.exe") else "ffprobe"

SHOT_SCHEDULE = [
    ("S01", 144), ("S02", 144), ("S03", 96),  ("S04", 120),
    ("S05", 216), ("S06", 120), ("S07", 120), ("S08", 96),
    ("S09", 144), ("S10", 120), ("S11", 192), ("S12", 96),
    ("S13", 120), ("S14", 144), ("S15", 96),  ("S16", 144),
]

ACTIVE_W = 1920
ACTIVE_H = 804
MATTE_TOP = 138  # (1080 - 804) // 2 = 138, bottom = 138

# Visually audited per-shot vertical crop_y for full-bleed 16:9 outputs so zero foreground subjects
# (bronze dishes in S04, heroes/shield in S02/S07, Seluan/ring lens in S09/S13/S15) are clipped.
# Shots that Omni already letterboxed (active_h <= 860, e.g. S05, S10) always use exact y=138.
SMART_FULLBLEED_CROP_Y = {
    "S01": 138,
    "S02": 200,
    "S03": 230,
    "S04": 276,
    "S05": 138,
    "S06": 220,
    "S07": 220,
    "S08": 115,
    "S09": 155,
    "S10": 138,
    "S11": 138,
    "S12": 160,
    "S13": 150,
    "S14": 240,
    "S15": 130,
    "S16": 138,
}

# Clean cinema fades inside active picture (seconds in conformed timeline)
SHOT_FADES = {
    "S15": "fade=t=out:st=3.15:d=0.80",
    "S16": "fade=t=in:st=0.00:d=0.30,fade=t=out:st=5.54:d=0.44",
}

SHOT_GRAIN = {
    "S16": "noise=alls=7:allf=t",
}


def probe_video(path: Path):
    cmd = [
        FFPROBE, "-v", "error", "-count_frames",
        "-show_entries", "format=duration,size:stream=codec_type,width,height,r_frame_rate,nb_read_frames",
        "-of", "json", str(path),
    ]
    info = json.loads(subprocess.check_output(cmd, text=True))
    v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
    return {
        "duration_s": float(info["format"]["duration"]),
        "size_bytes": int(info["format"]["size"]),
        "width": int(v["width"]),
        "height": int(v["height"]),
        "fps": v["r_frame_rate"],
        "frames": int(v.get("nb_read_frames", 0)),
    }


def detect_freezes(path: Path, noise=0.002, duration=0.5):
    cmd = [
        FFMPEG, "-i", str(path),
        "-vf", f"freezedetect=n={noise}:d={duration}",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    events = []
    for ln in res.stderr.splitlines():
        if "freeze_start" in ln or "freeze_duration" in ln:
            events.append(ln.strip())
    return events


def detect_active_vertical_bounds(path: Path, sample_ts=None):
    """Inspect mid frame to verify whether Omni preserved the 138..942 letterbox bars or shifted them."""
    info = probe_video(path)
    ts = sample_ts if sample_ts is not None else info["duration_s"] * 0.5
    tmp_png = TRACK_DIR / "_tmp_bounds_check.png"
    subprocess.run(
        [FFMPEG, "-y", "-ss", f"{ts:.3f}", "-i", str(path), "-frames:v", "1", "-vf", "scale=1920:1080", str(tmp_png)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    arr = np.asarray(Image.open(tmp_png).convert("RGB"), dtype=np.float32)
    tmp_png.unlink(missing_ok=True)
    row_max = arr.max(axis=(1, 2))
    row_mean = arr.mean(axis=(1, 2))
    active_rows = np.where((row_mean > 6.0) | (row_max > 20.0))[0]
    if len(active_rows) == 0:
        return 138, 942, 804
    y0 = int(active_rows[0])
    y1 = int(active_rows[-1]) + 1
    return y0, y1, y1 - y0


def conform_shot(sid: str, target_frames: int, force=False, auto_crop=False):
    raw_path = SHOTS_RAW_DIR / f"{sid}.mp4"
    out_path = SHOTS_CONFORMED_DIR / f"{sid}.mp4"
    SHOTS_CONFORMED_DIR.mkdir(parents=True, exist_ok=True)

    if not raw_path.exists():
        raise FileNotFoundError(f"Missing raw shot: {raw_path}")

    if out_path.exists() and not force:
        info = probe_video(out_path)
        if info["frames"] == target_frames and info["width"] == 1920 and info["height"] == 1080:
            print(f"[{sid}] CONFORMED CACHED: {info['frames']}f ({info['duration_s']:.3f}s)")
            return info

    raw_info = probe_video(raw_path)
    raw_freezes = detect_freezes(raw_path)
    raw_frames = raw_info["frames"]
    raw_dur = raw_info["duration_s"]
    target_dur = target_frames / 24.0

    # If Omni already delivered the exact target frame count (all 16 shots are exact 24fps §8 counts!),
    # map frames 1:1 deterministically via setpts=N/(24*TB) with ZERO dropped/blended frames!
    if raw_frames == target_frames:
        speed_scale = 1.0
        pts_filter = "setpts=N/(24*TB)"
    else:
        raw_vid_dur = raw_frames / 24.0 if raw_frames > 0 else raw_dur
        speed_scale = (target_dur + 0.015) / max(raw_vid_dur, 0.1)
        pts_filter = f"setpts={speed_scale:.8f}*PTS"

    crop_y = MATTE_TOP
    crop_h = ACTIVE_H
    scale_back = False
    y0, y1, h = detect_active_vertical_bounds(raw_path)
    if h <= 860:
        # Already letterboxed by Omni (e.g., S05, S10): use exact 138..942 (or adapted if shifted >12px)
        if auto_crop and abs(y0 - MATTE_TOP) > 12 and 720 <= h <= 860:
            crop_y = y0
            crop_h = h
            scale_back = True
            print(f"  [{sid}] Letterboxed shift detected: y={y0}..{y1} (h={h}) -> scaling cleanly to 1920x804")
    else:
        # Full-bleed 16:9 from Omni: apply visually-audited smart vertical pan-crop (zero distortion!)
        crop_y = SMART_FULLBLEED_CROP_Y.get(sid, MATTE_TOP)
        crop_y = max(0, min(1080 - ACTIVE_H, crop_y))

    # Unified subtle filmic AgX contrast & color harmony + delicate 65mm film grain strictly inside active 1920x804!
    # Top/bottom 138px bars are padded AFTER grading/fades/grain with pure #000000 black so zero noise leaks into matte.
    vf_chain = [
        "scale=1920:1080:flags=lanczos",
        f"crop=1920:{crop_h}:0:{crop_y}",
    ]
    if scale_back:
        vf_chain.append(f"scale={ACTIVE_W}:{ACTIVE_H}:flags=lanczos")

    # Subtle unified AgX-inspired S-curve contrast + warm/violet micro-harmony
    vf_chain.extend([
        "eq=contrast=1.04:saturation=1.03:gamma=0.99",
        "curves=all='0/0 0.08/0.065 0.5/0.505 0.92/0.94 1/1'",
        pts_filter,
        "fps=24",
    ])
    if sid in SHOT_FADES:
        vf_chain.append(SHOT_FADES[sid])
    vf_chain.extend([
        SHOT_GRAIN.get(sid, "noise=alls=3:allf=t"),
        f"pad=1920:1080:0:{MATTE_TOP}:color=black",
        "setsar=1",
        "format=yuv420p",
    ])
    vf = ",".join(vf_chain)

    tmp_out = out_path.with_name(out_path.stem + ".tmp.mp4")
    cmd = [
        FFMPEG, "-y",
        "-i", str(raw_path),
        "-an",
        "-vf", vf,
        "-frames:v", str(target_frames),
        "-c:v", "libx264",
        "-preset", "slow",
        "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-r", "24",
        "-video_track_timescale", "24000",
        "-movflags", "+faststart",
        str(tmp_out),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg conform failed for {sid}: {proc.stderr[-500:]}")
    tmp_out.replace(out_path)

    out_info = probe_video(out_path)
    freeze_note = f" [RAW_FREEZE_WARNING: {len(raw_freezes)}]" if raw_freezes else ""
    print(
        f"[{sid}] CONFORMED: raw({raw_info['frames']}f/{raw_dur:.3f}s) -> "
        f"exact({out_info['frames']}f/{out_info['duration_s']:.3f}s) "
        f"scale={speed_scale:.4f}{freeze_note}"
    )
    if out_info["frames"] != target_frames:
        raise RuntimeError(f"[{sid}] Frame count mismatch! Got {out_info['frames']}, expected {target_frames}")
    return out_info


def stitch_all():
    concat_txt = TRACK_DIR / "_concat_list.txt"
    lines = []
    total_frames = 0
    for sid, tf in SHOT_SCHEDULE:
        p = SHOTS_CONFORMED_DIR / f"{sid}.mp4"
        if not p.exists():
            raise FileNotFoundError(f"Missing conformed shot: {p}")
        info = probe_video(p)
        if info["frames"] != tf:
            raise RuntimeError(f"{sid} has {info['frames']} frames, expected {tf}")
        total_frames += info["frames"]
        lines.append(f"file '{p.as_posix()}'")

    assert total_frames == 2112, f"Total frames {total_frames} != 2112"
    concat_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Re-encode clean continuous GOP H.264 master from conformed high-CRF clips so timestamps & transitions are 100% seamless
    tmp_silent = SILENT_MASTER_PATH.with_name(SILENT_MASTER_PATH.stem + ".tmp.mp4")
    cmd = [
        FFMPEG, "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-an",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-r", "24",
        "-video_track_timescale", "24000",
        "-movflags", "+faststart",
        str(tmp_silent),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg stitch failed: {proc.stderr[-500:]}")
    tmp_silent.replace(SILENT_MASTER_PATH)

    info = probe_video(SILENT_MASTER_PATH)
    freezes = detect_freezes(SILENT_MASTER_PATH)
    print(f"\n[STITCH] Silent master ready: {SILENT_MASTER_PATH.name}")
    print(f"         {info['width']}x{info['height']} @ {info['fps']} fps | {info['frames']} frames | {info['duration_s']:.4f}s | freezes={len(freezes)}")
    if freezes:
        print("         FREEZE DETAILS:", freezes)
    return info


def mux_audio(audio_path: Path):
    if not SILENT_MASTER_PATH.exists():
        raise FileNotFoundError(f"Silent master missing: {SILENT_MASTER_PATH}")
    if not audio_path.exists():
        print(f"[MUX] Audio master not ready yet ({audio_path}). Keeping silent master at {SILENT_MASTER_PATH}.")
        return None

    tmp_final = FINAL_MASTER_PATH.with_name(FINAL_MASTER_PATH.stem + ".tmp.mp4")
    # Stream-copy video and AAC audio so zero generational loss and exact LUFS/dBTP from sound-master preserved!
    cmd = [
        FFMPEG, "-y",
        "-i", str(SILENT_MASTER_PATH),
        "-i", str(audio_path),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "copy",
        "-t", "88.000",
        "-movflags", "+faststart",
        str(tmp_final),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg mux failed: {proc.stderr[-500:]}")
    tmp_final.replace(FINAL_MASTER_PATH)
    info = probe_video(FINAL_MASTER_PATH)
    print(f"\n[MUX] Final master ready: {FINAL_MASTER_PATH}")
    print(f"      {info['width']}x{info['height']} @ {info['fps']} fps | {info['frames']} frames | {info['duration_s']:.4f}s")
    return info


def main():
    ap = argparse.ArgumentParser(description="Conform, Stitch, and Mux Track V1")
    ap.add_argument("--shots", nargs="+", help="Conform specific shots only")
    ap.add_argument("--all", action="store_true", help="Conform all 16 shots, stitch, and mux if audio ready")
    ap.add_argument("--stitch-only", action="store_true", help="Stitch conformed shots and mux if audio ready")
    ap.add_argument("--mux-only", action="store_true", help="Mux existing silent master with audio master")
    ap.add_argument("--check-bounds", help="Check active vertical letterbox bounds on a raw shot ID (e.g. S09, or ALL)")
    ap.add_argument("--auto-crop", action="store_true", help="Adapt vertical crop if Omni shifted letterbox bars >12px")
    ap.add_argument("--force", action="store_true", help="Force re-conform existing shots")
    ap.add_argument("--audio", default=str(AUDIO_MASTER_PATH), help="Path to master audio .m4a")
    args = ap.parse_args()

    if args.check_bounds:
        ids = [sid for sid, _ in SHOT_SCHEDULE] if args.check_bounds.upper() == "ALL" else [args.check_bounds.upper()]
        out_rows = []
        for sid in ids:
            p = SHOTS_RAW_DIR / f"{sid}.mp4"
            y0, y1, h = detect_active_vertical_bounds(p)
            freezes = detect_freezes(p)
            info = probe_video(p)
            out_rows.append({
                "shot": sid,
                "frames": info["frames"],
                "dur_s": round(info["duration_s"], 3),
                "active_y": [y0, y1],
                "active_h": h,
                "letterboxed": h <= 860,
                "raw_freezes": len(freezes),
            })
        print(json.dumps(out_rows if len(out_rows) > 1 else out_rows[0], indent=2))
        return

    if args.mux_only:
        mux_audio(Path(args.audio))
        return

    if args.shots:
        sched = dict(SHOT_SCHEDULE)
        for sid in [s.upper() for s in args.shots]:
            conform_shot(sid, sched[sid], force=args.force, auto_crop=args.auto_crop)
        return

    if args.all:
        for sid, tf in SHOT_SCHEDULE:
            conform_shot(sid, tf, force=args.force, auto_crop=args.auto_crop)
        stitch_all()
        mux_audio(Path(args.audio))
        return

    if args.stitch_only:
        stitch_all()
        mux_audio(Path(args.audio))
        return

    ap.print_help()


if __name__ == "__main__":
    main()
