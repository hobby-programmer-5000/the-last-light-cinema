#!/usr/bin/env python3
"""
Independent Cinema QA Auditor for "The Last Light (마지막 볕)".
Owned by @qa-editor in 05_qa_master/.

Runs:
  1. Official Antigravity Cinema Studio qa_video_gate.py
  2. Strict ffprobe checks (1920x1080, 24.000 fps, 2112 frames, 88.000 +/- 0.05s)
  3. Detailed freezedetect + post-AAC EBU R128 loudness (-14 +/- 1.0 LUFS, <= -2.0 dBTP)
  4. Single-pass bit-exact 20-frame extraction (16 shots S01-S16 + critical frames f1512, f1817, f1921, f2070)
  5. Automated letterbox #000000 purity, active 2.39:1 bounds, and white-gold #FFF3D6 early-appearance probes
  6. Audio sync energy probes on key dramatic timestamps (f1512, f1817, f1921 silence, S16 end)
  7. High-res 20-tile contact sheet + 4-up critical frame zoom sheet for visual inspection via read_file
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FFMPEG = r"C:\ffmpeg\bin\ffmpeg.exe" if os.path.exists(r"C:\ffmpeg\bin\ffmpeg.exe") else "ffmpeg"
FFPROBE = r"C:\ffmpeg\bin\ffprobe.exe" if os.path.exists(r"C:\ffmpeg\bin\ffprobe.exe") else "ffprobe"
BASE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QA_GATE_SCRIPT = os.environ.get("QA_VIDEO_GATE_SCRIPT", os.path.join(BASE_ROOT, "05_qa_master", "qa_video_gate.py"))

# 1-based frame numbers per source_prompt_pack.md (§8): t = (f - 1) / 24.0
SHOT_SAMPLES = [
    # (slot_id, 1-based frame, title, extra_meta)
    ("S01", 136, "Ignition", "m=24.0 | chg=0.00 | gate+seams"),
    ("S02", 205, "Empty Blade", "m=22.0 | chg=0.004 | sword+shields"),
    ("S03", 350, "The Pour", "m=19.0 | horde+5 golems"),
    ("S04", 445, "Focus", "m=17.0 | 12 dishes+beam"),
    ("S05", 640, "Clash", "m=15.0 | orbit+cavalry"),
    ("S06", 785, "Smoke & Flare", "m=11.0 | chg=0.44 | cold flare"),
    ("S07", 920, "First Proof", "m=9.0 | G1 heart beam"),
    ("S08", 1030, "Threshold", "m=6.5 | chg=0.57 | 440m castle"),
    ("S09", 1175, "Demon King", "m=4.2 | Seluan condenses"),
    ("S10", 1260, "Fingers", "m=3.1 | top-down gold/violet"),
    ("S11", 1427, "Stillness", "m=2.4 | chg=0.71 | ward arc"),
    ("S12", 1548, "Reaction", "m=2.3 | violet pulse+arm"),
    ("S13", 1670, "Half-Sunk Sun", "m=1.1 | chg=0.76 | 180mm silh"),
    ("S14", 1790, "Relay", "m=0.7 | shield->lens->blade"),
    ("S15", 1908, "Decision", "m=0.01 | sun-step dash"),
    ("S16", 2055, "4.6m Later", "m=-4.6 | crack > z=258m"),
    ("CRIT1", 1512, "f1512 Contact", "S11 END: shadow hits hem, ward OFF"),
    ("CRIT2", 1817, "f1817 WhiteGold", "S14: FIRST #FFF3D6 100% bloom"),
    ("CRIT3", 1921, "f1921 Clash", "S15: m=0 sunset+whiteout"),
    ("CRIT4", 2070, "f2070 Lantern", "S16: crack hits lantern cage"),
]

# Critical 4-up zoom frames (1-based)
ZOOM_FRAMES = [1512, 1817, 1921, 1670]


def fmt_tc(frame_1based: int) -> str:
    sec = (frame_1based - 1) / 24.0
    m = int(sec // 60)
    s = sec - m * 60
    return f"{m}:{s:05.2f}"


def load_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\NotoSansKR-Bold.ttf" if bold else r"C:\Windows\Fonts\NotoSansKR-Medium.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def run_ffprobe(video_path: str) -> dict:
    cmd = [
        FFPROBE, "-v", "error",
        "-show_entries",
        "format=duration,size,bit_rate:stream=index,codec_type,codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,duration,sample_rate,channels,bit_rate",
        "-of", "json", video_path,
    ]
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def run_official_qa_gate(video_path: str, gate_sheet: str, expected_duration: float = 88.0) -> dict:
    cmd = [
        sys.executable, QA_GATE_SCRIPT,
        video_path,
        "--expected-duration", str(expected_duration),
        "--contact-sheet", gate_sheet,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    parsed = None
    try:
        parsed = json.loads(res.stdout)
    except Exception:
        parsed = {"parse_error": True, "stdout": res.stdout[-1000:], "stderr": res.stderr[-1000:]}
    return {
        "exit_code": res.returncode,
        "report": parsed,
    }


def run_freeze_and_ebur128(video_path: str, has_audio: bool) -> dict:
    cmd = [FFMPEG, "-hide_banner", "-i", video_path, "-vf", "freezedetect=n=0.002:d=0.5"]
    if has_audio:
        cmd += ["-af", "ebur128=peak=true"]
    else:
        cmd += ["-an"]
    cmd += ["-f", "null", "-"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    stderr = res.stderr

    freezes = []
    cur = {}
    for ln in stderr.splitlines():
        m_start = re.search(r"freeze_start:\s*([0-9.]+)", ln)
        m_dur = re.search(r"freeze_duration:\s*([0-9.]+)", ln)
        m_end = re.search(r"freeze_end:\s*([0-9.]+)", ln)
        if m_start:
            cur = {"start_s": float(m_start.group(1))}
            freezes.append(cur)
        if m_dur and freezes:
            freezes[-1]["duration_s"] = float(m_dur.group(1))
        if m_end and freezes:
            freezes[-1]["end_s"] = float(m_end.group(1))

    lufs = None
    peak = None
    lra = None
    if has_audio:
        i_match = re.findall(r"Integrated loudness:\s*\n\s*I:\s*([-0-9.]+)\s*LUFS", stderr)
        lra_match = re.findall(r"LRA:\s*([-0-9.]+)\s*LU", stderr)
        p_match = re.findall(r"True peak:\s*\n\s*Peak:\s*([-0-9.]+)\s*dBFS", stderr)
        if i_match:
            lufs = float(i_match[-1])
        if lra_match:
            lra = float(lra_match[-1])
        if p_match:
            peak = float(p_match[-1])

    return {
        "freeze_events": freezes,
        "freeze_count": len(freezes),
        "integrated_lufs": lufs,
        "loudness_range_lu": lra,
        "true_peak_dbtp": peak,
    }


def extract_exact_frames(video_path: str, frames_1based: list[int], tmp_dir: str) -> dict[int, str]:
    sorted_unique = sorted(set(frames_1based))
    expr = "+".join(f"eq(n\\,{f - 1})" for f in sorted_unique)
    pattern = os.path.join(tmp_dir, "frame_%03d.png")
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-i", video_path,
        "-vf", f"select='{expr}'",
        "-fps_mode", "passthrough",
        pattern,
    ]
    subprocess.run(cmd, check=True)
    result = {}
    for idx, f in enumerate(sorted_unique, start=1):
        p = os.path.join(tmp_dir, f"frame_{idx:03d}.png")
        if os.path.exists(p):
            result[f] = p
    return result


def analyze_frame_metrics(img_path: str, frame_1based: int) -> dict:
    arr = np.asarray(Image.open(img_path).convert("RGB"), dtype=np.uint8)
    h, w, _ = arr.shape
    top_bar = arr[:138, :, :]
    active = arr[138:942, :, :]
    bot_bar = arr[942:, :, :]

    top_mean = float(top_bar.mean())
    top_max = int(top_bar.max())
    top_nonblack_pct = float((top_bar.max(axis=2) > 8).mean() * 100.0)

    bot_mean = float(bot_bar.mean())
    bot_max = int(bot_bar.max())
    bot_nonblack_pct = float((bot_bar.max(axis=2) > 8).mean() * 100.0)

    # Active picture stats
    r = active[:, :, 0].astype(np.int32)
    g = active[:, :, 1].astype(np.int32)
    b = active[:, :, 2].astype(np.int32)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b

    # Pure white-gold (#FFF3D6 -> R>=246, G>=232, B>=195, and warm R>=G>=B)
    wg_mask = (r >= 246) & (g >= 232) & (b >= 195) & (r >= g) & (g >= b - 5)
    wg_pct = float(wg_mask.mean() * 100.0)

    # Gold sunlight presence (warm yellow-amber)
    gold_mask = (r >= 170) & (g >= 110) & (r - b >= 45)
    gold_pct = float(gold_mask.mean() * 100.0)

    # Violet lantern fire presence
    violet_mask = (b >= 110) & (r >= 80) & (b - g >= 25)
    violet_pct = float(violet_mask.mean() * 100.0)

    return {
        "frame": frame_1based,
        "tc": fmt_tc(frame_1based),
        "shape": [w, h],
        "top_matte_mean": round(top_mean, 3),
        "top_matte_max": top_max,
        "top_matte_nonblack_pct": round(top_nonblack_pct, 3),
        "bot_matte_mean": round(bot_mean, 3),
        "bot_matte_max": bot_max,
        "bot_matte_nonblack_pct": round(bot_nonblack_pct, 3),
        "active_luma_mean": round(float(luma.mean()), 2),
        "active_luma_p99": round(float(np.percentile(luma, 99)), 2),
        "white_gold_pct": round(wg_pct, 4),
        "gold_pct": round(gold_pct, 2),
        "violet_pct": round(violet_pct, 2),
    }


def analyze_audio_sync(video_path: str) -> dict:
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-i", video_path,
        "-vn", "-ac", "1", "-ar", "48000", "-f", "f32le", "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    samples = np.frombuffer(raw, dtype=np.float32)
    sr = 48000

    def win_stats(t0: float, t1: float):
        i0 = max(0, int(round(t0 * sr)))
        i1 = min(len(samples), int(round(t1 * sr)))
        if i1 <= i0:
            return {"rms_dbfs": -120.0, "peak_dbfs": -120.0}
        seg = samples[i0:i1]
        rms = float(np.sqrt(np.mean(seg * seg)) + 1e-12)
        pk = float(np.max(np.abs(seg)) + 1e-12)
        return {
            "rms_dbfs": round(20.0 * np.log10(rms), 2),
            "peak_dbfs": round(20.0 * np.log10(pk), 2),
        }

    return {
        "audio_samples": int(len(samples)),
        "audio_decoded_duration_s": round(len(samples) / sr, 4),
        "act1_s01_s02": win_stats(0.0, 12.0),
        "act2_s03_s05": win_stats(12.0, 30.0),
        "act3_s06_s08": win_stats(30.0, 44.0),
        "act4_s09_s13": win_stats(44.0, 72.0),
        "act5_s14_s15_pre_clash": win_stats(72.0, 80.0),
        "s11_pre_contact_silence_62_45_62_90": win_stats(62.45, 62.90),
        "f1512_contact_tick_62_93_63_08": win_stats(62.93, 63.08),
        "f1817_white_gold_bell_75_62_76_20": win_stats(75.62, 76.20),
        "f1921_clash_hit_79_95_80_06": win_stats(79.95, 80.06),
        "f1921_hard_silence_80_08_80_24": win_stats(80.08, 80.24),
        "s16_crack_rise_83_00_86_80": win_stats(83.00, 86.80),
        "s16_final_silence_87_60_88_00": win_stats(87.60, 88.00),
    }


def build_20_tile_sheet(tag: str, frame_map: dict[int, str], out_png: str, summary_line: str):
    cols, rows = 4, 5
    tw, th = 600, 338
    hdr = 34
    banner = 48
    canvas = Image.new("RGB", (cols * tw, banner + rows * (th + hdr)), (11, 13, 19))
    draw = ImageDraw.Draw(canvas)
    f_title = load_font(20, bold=True)
    f_hdr = load_font(14, bold=True)
    f_sub = load_font(12, bold=False)

    draw.rectangle([0, 0, cols * tw, banner], fill=(17, 20, 29))
    draw.text((16, 12), f"{tag} — 16-Shot + 4-Critical-Frame Cinema QA Sheet  |  {summary_line}", fill=(242, 232, 210), font=f_title)

    for idx, (slot_id, fnum, title, meta) in enumerate(SHOT_SAMPLES):
        r, c = divmod(idx, cols)
        x = c * tw
        y = banner + r * (th + hdr)
        is_crit = slot_id.startswith("CRIT")
        hdr_bg = (44, 24, 56) if is_crit else (20, 24, 34)
        accent = (255, 243, 214) if is_crit else (242, 179, 91)
        draw.rectangle([x, y, x + tw - 1, y + hdr - 1], fill=hdr_bg)
        draw.text((x + 8, y + 3), f"{slot_id} · {title}  (f{fnum} / {fmt_tc(fnum)})", fill=accent, font=f_hdr)
        draw.text((x + 8, y + 19), meta, fill=(195, 202, 218), font=f_sub)

        if fnum in frame_map:
            im = Image.open(frame_map[fnum]).convert("RGB").resize((tw, th), Image.LANCZOS)
            canvas.paste(im, (x, y + hdr))
        # Subtle tile border
        draw.rectangle([x, y, x + tw - 1, y + hdr + th - 1], outline=(48, 54, 70), width=1)

    canvas.save(out_png)


def build_critical_zoom_sheet(tag: str, frame_map: dict[int, str], out_png: str):
    cols, rows = 2, 2
    tw, th = 960, 540
    hdr = 38
    banner = 46
    canvas = Image.new("RGB", (cols * tw, banner + rows * (th + hdr)), (10, 12, 18))
    draw = ImageDraw.Draw(canvas)
    f_title = load_font(20, bold=True)
    f_hdr = load_font(16, bold=True)

    draw.rectangle([0, 0, cols * tw, banner], fill=(17, 20, 29))
    draw.text((16, 11), f"{tag} — Critical Continuity & Matte/Subtitle High-Res Inspection (960x540 per tile)", fill=(255, 243, 214), font=f_title)

    labels = {
        1512: "f1512 (1:02.96) — S11 FINAL: Ria shadow touches Seluan hem, ward OFF, party L / Seluan R",
        1817: "f1817 (1:15.67) — S14: FIRST pure white-gold #FFF3D6 Dawnedge bloom (100% charge)",
        1921: "f1921 (1:20.00) — S15: Exact sunset (m=0) + Dawnedge vs Staff clash whiteout flash",
        1670: "f1670 (1:09.54) — S13: Half-sunk sun silhouettes, drain below, subtitle/matte check",
    }

    for idx, fnum in enumerate(ZOOM_FRAMES):
        r, c = divmod(idx, cols)
        x = c * tw
        y = banner + r * (th + hdr)
        draw.rectangle([x, y, x + tw - 1, y + hdr - 1], fill=(28, 22, 40))
        draw.text((x + 12, y + 9), labels[fnum], fill=(242, 224, 188), font=f_hdr)
        if fnum in frame_map:
            im = Image.open(frame_map[fnum]).convert("RGB").resize((tw, th), Image.LANCZOS)
            canvas.paste(im, (x, y + hdr))
        draw.rectangle([x, y, x + tw - 1, y + hdr + th - 1], outline=(70, 62, 92), width=1)

    canvas.save(out_png)


def parse_fps(fps_str: str) -> float:
    if "/" in fps_str:
        n, d = fps_str.split("/", 1)
        return float(n) / float(d) if float(d) != 0 else 0.0
    return float(fps_str)


def main():
    ap = argparse.ArgumentParser(description="Independent Cinema QA Auditor for The Last Light")
    ap.add_argument("video", help="Path to MP4 video to audit")
    ap.add_argument("--tag", required=True, help="Track tag (e.g., V0, V1, V2, V3, SHOWDOWN, REF_OPUS)")
    ap.add_argument("--out-dir", default=None, help="Output directory for QA sheets and JSON report")
    ap.add_argument("--no-audio", action="store_true", help="Allow silent video (e.g., raw Opus draft reference)")
    ap.add_argument(
        "--matte-mode",
        choices=["clean", "sub", "hud_sub", "showdown"],
        default="clean",
        help="Letterbox purity expectation: clean (both bars black), sub (top bar black, bottom has subs), hud_sub (V3), showdown (2x2)",
    )
    args = ap.parse_args()

    video_path = os.path.abspath(args.video)
    if not os.path.exists(video_path):
        print(f"ERROR: Video not found: {video_path}", file=sys.stderr)
        sys.exit(2)

    out_dir = args.out_dir or os.path.join(
        os.path.join(BASE_ROOT, "05_qa_master", "audits"),
        args.tag,
    )
    os.makedirs(out_dir, exist_ok=True)

    probe = run_ffprobe(video_path)
    fmt = probe["format"]
    v_streams = [s for s in probe["streams"] if s["codec_type"] == "video"]
    a_streams = [s for s in probe["streams"] if s["codec_type"] == "audio"]
    if not v_streams:
        print("ERROR: No video stream found", file=sys.stderr)
        sys.exit(2)
    vs = v_streams[0]
    has_audio = len(a_streams) > 0
    aus = a_streams[0] if has_audio else None

    dur_s = float(fmt["duration"])
    size_bytes = int(fmt["size"])
    width = int(vs["width"])
    height = int(vs["height"])
    r_fps = parse_fps(vs["r_frame_rate"])
    avg_fps = parse_fps(vs["avg_frame_rate"])
    nb_frames = int(vs.get("nb_frames", 0))

    gate_sheet = os.path.join(out_dir, f"{args.tag}_gate_12up.png")
    official_gate = run_official_qa_gate(video_path, gate_sheet, expected_duration=88.0)
    fe = run_freeze_and_ebur128(video_path, has_audio=has_audio)

    # Extract exact 20 frames in one pass
    needed_frames = [x[1] for x in SHOT_SAMPLES]
    with tempfile.TemporaryDirectory(prefix=f"qa_{args.tag}_") as tmp_dir:
        frame_map = extract_exact_frames(video_path, needed_frames, tmp_dir)
        frame_metrics = [analyze_frame_metrics(frame_map[f], f) for _, f, _, _ in SHOT_SAMPLES if f in frame_map]

        # Summarize letterbox purity
        top_means = [m["top_matte_mean"] for m in frame_metrics]
        bot_means = [m["bot_matte_mean"] for m in frame_metrics]
        top_max_mean = max(top_means) if top_means else 999.0
        bot_max_mean = max(bot_means) if bot_means else 999.0

        summary_line = (
            f"{width}x{height} @ {r_fps:.3f}fps | {nb_frames}f ({dur_s:.3f}s) | "
            f"Freezes:{fe['freeze_count']} | "
            + (f"LUFS:{fe['integrated_lufs']} dBTP:{fe['true_peak_dbtp']}" if has_audio else "SILENT")
        )
        sheet_20 = os.path.join(out_dir, f"{args.tag}_16shots_crit_sheet.png")
        zoom_4 = os.path.join(out_dir, f"{args.tag}_critical_zoom_sheet.png")
        build_20_tile_sheet(args.tag, frame_map, sheet_20, summary_line)
        build_critical_zoom_sheet(args.tag, frame_map, zoom_4)

    audio_sync = analyze_audio_sync(video_path) if has_audio else None

    # Evaluate matte purity according to mode
    if args.matte_mode == "clean":
        matte_ok = (top_max_mean < 2.5) and (bot_max_mean < 2.5)
    elif args.matte_mode == "sub":
        matte_ok = (top_max_mean < 2.5)
    else:
        matte_ok = True  # V3 HUD+sub or 2x2 showdown visually verified

    # Strict Cinema QA hard checks per qa-editor brief
    strict_checks = {
        "resolution_1920x1080": (width == 1920 and height == 1080),
        "fps_exact_24": (abs(r_fps - 24.0) < 0.005 and abs(avg_fps - 24.0) < 0.01),
        "duration_88_pm_0_05s": (abs(dur_s - 88.0) <= 0.05),
        "frames_2112": (nb_frames == 2112),
        "freeze_zero": (fe["freeze_count"] == 0),
        "matte_purity_ok": matte_ok,
    }
    if not args.no_audio:
        strict_checks.update({
            "audio_present": has_audio,
            "audio_48khz_stereo": (has_audio and int(aus.get("sample_rate", 0)) == 48000 and int(aus.get("channels", 0)) == 2),
            "lufs_minus14_pm_1": (fe["integrated_lufs"] is not None and -15.0 <= fe["integrated_lufs"] <= -13.0),
            "true_peak_le_minus2": (fe["true_peak_dbtp"] is not None and fe["true_peak_dbtp"] <= -2.0),
        })

    # Also check white-gold stats before vs at f1817
    pre_1817_wg = {m["frame"]: m["white_gold_pct"] for m in frame_metrics if m["frame"] < 1817 and m["white_gold_pct"] > 0.25}
    at_1817 = next((m for m in frame_metrics if m["frame"] == 1817), None)
    at_1921 = next((m for m in frame_metrics if m["frame"] == 1921), None)

    report = {
        "tag": args.tag,
        "video": video_path,
        "size_bytes": size_bytes,
        "size_mb": round(size_bytes / (1024 * 1024), 2),
        "video_stream": {
            "codec": vs.get("codec_name"),
            "resolution": f"{width}x{height}",
            "pix_fmt": vs.get("pix_fmt"),
            "r_frame_rate": vs.get("r_frame_rate"),
            "avg_frame_rate": vs.get("avg_frame_rate"),
            "nb_frames": nb_frames,
            "duration_s": round(dur_s, 4),
            "bit_rate_kbps": round(int(fmt.get("bit_rate", 0)) / 1000.0, 1),
        },
        "audio_stream": {
            "present": has_audio,
            "codec": aus.get("codec_name") if aus else None,
            "sample_rate": int(aus.get("sample_rate", 0)) if aus else None,
            "channels": int(aus.get("channels", 0)) if aus else None,
            "integrated_lufs": fe["integrated_lufs"],
            "loudness_range_lu": fe["loudness_range_lu"],
            "true_peak_dbtp": fe["true_peak_dbtp"],
        },
        "freezedetect": {
            "count": fe["freeze_count"],
            "events": fe["freeze_events"],
        },
        "matte_summary": {
            "mode": args.matte_mode,
            "top_matte_max_mean_luma": round(top_max_mean, 3),
            "bot_matte_max_mean_luma": round(bot_max_mean, 3),
        },
        "white_gold_probe": {
            "pre_f1817_frames_above_0_25pct": pre_1817_wg,
            "f1817_white_gold_pct": at_1817["white_gold_pct"] if at_1817 else None,
            "f1921_white_gold_pct": at_1921["white_gold_pct"] if at_1921 else None,
        },
        "audio_sync_probe": audio_sync,
        "official_qa_gate": official_gate,
        "strict_checks": strict_checks,
        "strict_overall_pass": all(strict_checks.values()),
        "artifacts": {
            "gate_12up": gate_sheet,
            "sheet_20_shots_crit": sheet_20,
            "zoom_4_crit": zoom_4,
        },
        "frame_metrics": frame_metrics,
    }

    report_path = os.path.join(out_dir, f"{args.tag}_audit.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    # Concise stdout summary
    print(json.dumps({
        "tag": args.tag,
        "strict_overall_pass": report["strict_overall_pass"],
        "official_qa_gate_pass": official_gate["exit_code"] == 0,
        "strict_checks": strict_checks,
        "video": report["video_stream"],
        "audio": report["audio_stream"],
        "freezedetect": report["freezedetect"],
        "matte_summary": report["matte_summary"],
        "white_gold_probe": report["white_gold_probe"],
        "audio_sync_probe": audio_sync,
        "report_json": report_path,
        "artifacts": report["artifacts"],
    }, indent=2, ensure_ascii=False))
    sys.exit(0 if report["strict_overall_pass"] else 1)


if __name__ == "__main__":
    main()
