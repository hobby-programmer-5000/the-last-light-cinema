#!/usr/bin/env python3
"""
Visual inspection contact sheets for Track V1 ("The Last Light / 마지막 볕"):
- --pilot S09: 4-frame side-by-side strip (Top row: Opus Blender draft; Bottom row: V1 Omni V2V raw output)
- --all: 4x4 16-shot contact sheet (v1_contact_sheet.png) + Critical Frames & Charge Audit sheet
"""

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SLICES_DIR = PROJECT_ROOT / "00_source_slices"
TRACK_DIR = PROJECT_ROOT / "02_track_v1_v2v"
SHOTS_RAW_DIR = TRACK_DIR / "shots_raw"
SHOTS_CONFORMED_DIR = TRACK_DIR / "shots_conformed"
BRAIN_DIR = Path(os.environ["ARTIFACT_DIR"]) if os.environ.get("ARTIFACT_DIR") else None

FFMPEG = r"C:\ffmpeg\bin\ffmpeg.exe" if os.path.exists(r"C:\ffmpeg\bin\ffmpeg.exe") else "ffmpeg"
FFPROBE = r"C:\ffmpeg\bin\ffprobe.exe" if os.path.exists(r"C:\ffmpeg\bin\ffprobe.exe") else "ffprobe"

SHOT_META = [
    ("S01", "Ignition (6s)",        0.78),
    ("S02", "Empty Blade (6s)",     0.45),
    ("S03", "Spill (4s)",           0.65),
    ("S04", "Concentration (5s)",   0.55),
    ("S05", "Clash (9s)",           0.50),
    ("S06", "Smoke & Flare (5s)",   0.62),
    ("S07", "First Proof (5s)",     0.60),
    ("S08", "Threshold (4s)",       0.80),
    ("S09", "Demon King (6s)",      0.88),
    ("S10", "Fingers (5s)",         0.60),
    ("S11", "Stillness/Touch (8s)", 0.99),
    ("S12", "Reaction (4s)",        0.55),
    ("S13", "Half Sun (5s)",        0.50),
    ("S14", "Relay Bloom (6s)",     0.65),
    ("S15", "Decision Clash (4s)",  0.50),
    ("S16", "Aftermath (6s)",       0.68),
]


def get_font(size=16):
    for p in (r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\segoeui.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def get_duration(path: Path):
    cmd = [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)]
    return float(subprocess.check_output(cmd, text=True).strip())


def get_frame_count(path: Path):
    cmd = [FFPROBE, "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "default=noprint_wrappers=1:nokey=1", str(path)]
    return int(subprocess.check_output(cmd, text=True).strip())


def extract_frame_ts(video: Path, ts: float, out_w=480, out_h=270):
    tmp = TRACK_DIR / "_tmp_frame.png"
    tmp.unlink(missing_ok=True)
    subprocess.run(
        [FFMPEG, "-y", "-ss", f"{max(0.0, ts):.3f}", "-i", str(video), "-frames:v", "1", "-q:v", "2", str(tmp)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    if not tmp.exists():
        return extract_frame_idx(video, max(0, get_frame_count(video) - 1), out_w, out_h)
    im = Image.open(tmp).convert("RGB").resize((out_w, out_h), Image.LANCZOS)
    tmp.unlink(missing_ok=True)
    return im


def extract_frame_idx(video: Path, frame_0idx: int, out_w=480, out_h=270):
    tmp = TRACK_DIR / "_tmp_frame_idx.png"
    tmp.unlink(missing_ok=True)
    nf = get_frame_count(video)
    idx = max(0, min(nf - 1, frame_0idx))
    subprocess.run(
        [FFMPEG, "-y", "-i", str(video), "-vf", f"select=eq(n\\,{idx})", "-fps_mode", "vfr", "-frames:v", "1", str(tmp)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    im = Image.open(tmp).convert("RGB").resize((out_w, out_h), Image.LANCZOS)
    tmp.unlink(missing_ok=True)
    return im


def make_pilot_strip(sid: str):
    opus_clip = SLICES_DIR / "clips" / f"{sid}.mp4"
    v1_clip = SHOTS_RAW_DIR / f"{sid}.mp4"
    d_opus = get_duration(opus_clip)
    d_v1 = get_duration(v1_clip)

    fracs = [0.08, 0.38, 0.68, 0.95]
    w, h, hdr = 480, 270, 28
    sheet = Image.new("RGB", (4 * w, 2 * (h + hdr) + 34), (12, 14, 20))
    draw = ImageDraw.Draw(sheet)
    font = get_font(15)
    title_font = get_font(18)

    draw.rectangle([0, 0, 4 * w, 34], fill=(24, 28, 40))
    draw.text((12, 7), f"PILOT COMPARISON — {sid} | Top: Opus Blender Draft ({d_opus:.2f}s) vs Bottom: V1 Omni 1.2 Flash V2V ({d_v1:.2f}s)", fill=(242, 195, 110), font=title_font)

    for col, f in enumerate(fracs):
        x = col * w
        # Row 0: Opus
        y0 = 34
        im_opus = extract_frame_ts(opus_clip, min(d_opus - 0.05, d_opus * f), w, h)
        draw.rectangle([x, y0, x + w, y0 + hdr], fill=(32, 36, 48))
        draw.text((x + 8, y0 + 5), f"Opus Draft {sid} @ {f*100:.0f}% (t={d_opus*f:.2f}s)", fill=(210, 215, 225), font=font)
        sheet.paste(im_opus, (x, y0 + hdr))

        # Row 1: V1
        y1 = 34 + h + hdr
        im_v1 = extract_frame_ts(v1_clip, min(d_v1 - 0.05, d_v1 * f), w, h)
        draw.rectangle([x, y1, x + w, y1 + hdr], fill=(42, 28, 56))
        draw.text((x + 8, y1 + 5), f"V1 Omni V2V {sid} @ {f*100:.0f}% (t={d_v1*f:.2f}s)", fill=(255, 232, 180), font=font)
        sheet.paste(im_v1, (x, y1 + hdr))

    out_path = TRACK_DIR / f"pilot_{sid}_strip.png"
    sheet.save(out_path)
    print(f"Saved pilot strip: {out_path}")
    if BRAIN_DIR:
        shutil.copy2(out_path, BRAIN_DIR / f"v1_pilot_{sid}_strip.png")


def make_all_sheets(use_conformed=True):
    src_dir = SHOTS_CONFORMED_DIR if (use_conformed and SHOTS_CONFORMED_DIR.exists()) else SHOTS_RAW_DIR
    w, h, hdr = 480, 270, 26
    sheet = Image.new("RGB", (4 * w, 4 * (h + hdr) + 34), (10, 12, 18))
    draw = ImageDraw.Draw(sheet)
    font = get_font(15)
    title_font = get_font(18)

    draw.rectangle([0, 0, 4 * w, 34], fill=(22, 24, 34))
    draw.text((12, 7), "V1 · GEMINI OMNI 1.2 FLASH LIVE-ACTION V2V REMASTER — 16-SHOT CONTACT SHEET (S01–S16)", fill=(242, 195, 110), font=title_font)

    for idx, (sid, label, frac) in enumerate(SHOT_META):
        r, c = divmod(idx, 4)
        x, y = c * w, 34 + r * (h + hdr)
        vp = src_dir / f"{sid}.mp4"
        draw.rectangle([x, y, x + w, y + hdr], fill=(26, 30, 42))
        if vp.exists():
            dur = get_duration(vp)
            im = extract_frame_ts(vp, min(dur - 0.04, dur * frac), w, h)
            draw.text((x + 8, y + 4), f"{sid} · {label} (@{frac*100:.0f}%)", fill=(240, 240, 248), font=font)
            sheet.paste(im, (x, y + hdr))
        else:
            draw.text((x + 8, y + 4), f"{sid} · MISSING", fill=(255, 100, 100), font=font)

    out_sheet = TRACK_DIR / "v1_contact_sheet.png"
    sheet.save(out_sheet)
    print(f"Saved 16-shot contact sheet: {out_sheet}")
    if BRAIN_DIR:
        shutil.copy2(out_sheet, BRAIN_DIR / "v1_contact_sheet.png")

    # Critical frames audit sheet (f1512 contact, f1800 vs f1817 bloom, f1921 clash, plus S02/S06/S08/S13 charge progression)
    crit_items = [
        ("S02", 100, "S02 · Empty Blade (charge ~0.004)"),
        ("S06", 72,  "S06 · Smoke Halts Charge (0.44)"),
        ("S08", 72,  "S08 · Threshold Sun Returns (0.57)"),
        ("S13", 60,  "S13 · Half-Sunk Sun Silhouette (0.76)"),
        ("S11", 191, "S11 · f1512 FINAL FRAME CONTACT"),
        ("S14", 60,  "S14 · Pre-Bloom Charge (<f1817)"),
        ("S14", 88,  "S14 · f1817 PURE WHITE-GOLD BLOOM"),
        ("S15", 48,  "S15 · f1921 SUNSET CLASH & FLASH"),
    ]
    cs = Image.new("RGB", (4 * w, 2 * (h + hdr) + 34), (10, 12, 18))
    cd = ImageDraw.Draw(cs)
    cd.rectangle([0, 0, 4 * w, 34], fill=(34, 22, 46))
    cd.text((12, 7), "V1 CRITICAL BEATS & DAWNEDGE CHARGE AUDIT (f1512 Contact / f1817 Bloom / f1921 Sunset Clash)", fill=(255, 243, 214), font=title_font)

    for idx, (sid, fidx, lbl) in enumerate(crit_items):
        r, c = divmod(idx, 4)
        x, y = c * w, 34 + r * (h + hdr)
        vp = src_dir / f"{sid}.mp4"
        cd.rectangle([x, y, x + w, y + hdr], fill=(28, 32, 44))
        if vp.exists():
            im = extract_frame_idx(vp, fidx, w, h)
            cd.text((x + 8, y + 4), lbl, fill=(245, 245, 250), font=font)
            cs.paste(im, (x, y + hdr))
        else:
            cd.text((x + 8, y + 4), f"{sid} MISSING", fill=(255, 100, 100), font=font)

    out_crit = TRACK_DIR / "v1_critical_frames_audit.png"
    cs.save(out_crit)
    print(f"Saved critical frames audit: {out_crit}")
    if BRAIN_DIR:
        shutil.copy2(out_crit, BRAIN_DIR / "v1_critical_frames_audit.png")


def make_s16_6frame_strip(use_conformed=False):
    opus_clip = SLICES_DIR / "clips" / "S16.mp4"
    v1_clip = (SHOTS_CONFORMED_DIR if use_conformed else SHOTS_RAW_DIR) / "S16.mp4"
    tag = "CONFORMED 2.39:1" if use_conformed else "RAW 1080p"
    global_frames = [1980, 2010, 2045, 2070, 2095, 2110]
    w, h, hdr = 400, 225, 26
    sheet = Image.new("RGB", (len(global_frames) * w, 2 * (h + hdr) + 34), (10, 12, 18))
    draw = ImageDraw.Draw(sheet)
    font = get_font(14)
    title_font = get_font(17)

    draw.rectangle([0, 0, len(global_frames) * w, 34], fill=(24, 28, 42))
    draw.text(
        (12, 7),
        f"S16 SURGICAL POLISH 6-FRAME AUDIT ({tag}) | Top: Opus Draft vs Bottom: V1 Omni V2V | f1980, f2010, f2045, f2070, f2095, f2110",
        fill=(242, 195, 110),
        font=title_font,
    )

    for col, gf in enumerate(global_frames):
        local_idx = gf - 1969  # S16 starts at global 1-indexed frame 1969
        rel_s = local_idx / 24.0
        x = col * w

        y0 = 34
        im_opus = extract_frame_idx(opus_clip, local_idx, w, h)
        draw.rectangle([x, y0, x + w, y0 + hdr], fill=(30, 34, 46))
        draw.text((x + 8, y0 + 4), f"Opus S16 f{gf} (loc {local_idx}, {rel_s:.2f}s)", fill=(210, 215, 225), font=font)
        sheet.paste(im_opus, (x, y0 + hdr))

        y1 = 34 + h + hdr
        im_v1 = extract_frame_idx(v1_clip, local_idx, w, h)
        draw.rectangle([x, y1, x + w, y1 + hdr], fill=(42, 26, 56))
        draw.text((x + 8, y1 + 4), f"V1 S16 f{gf} (loc {local_idx}, {rel_s:.2f}s)", fill=(255, 236, 190), font=font)
        sheet.paste(im_v1, (x, y1 + hdr))

    out_path = TRACK_DIR / "s16_polish_6frame_strip.png"
    sheet.save(out_path)
    print(f"Saved S16 6-frame strip: {out_path}")
    if BRAIN_DIR:
        shutil.copy2(out_path, BRAIN_DIR / "v1_s16_polish_6frame_strip.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", help="Make pilot comparison strip for shot ID (e.g. S09)")
    ap.add_argument("--all", action="store_true", help="Make 16-shot contact sheet and critical frames audit")
    ap.add_argument("--s16-strip", action="store_true", help="Make S16 6-frame audit strip (f1980,f2010,f2045,f2070,f2095,f2110)")
    ap.add_argument("--raw", action="store_true", help="Use shots_raw instead of shots_conformed")
    args = ap.parse_args()

    if args.pilot:
        make_pilot_strip(args.pilot.upper())
    if args.all:
        make_all_sheets(use_conformed=not args.raw)
    if args.s16_strip:
        make_s16_6frame_strip(use_conformed=not args.raw)


if __name__ == "__main__":
    main()
