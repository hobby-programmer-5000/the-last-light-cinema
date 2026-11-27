#!/usr/bin/env python3
"""Frame-accurate slicer, keyframe extractor, letterbox/palette analyzer, and contact-sheet builder
for Opus's Blender v2 silent draft of 'The Last Light (마지막 볕)'.
"""
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

INPUT_VIDEO = Path(os.environ.get("OPUS_DRAFT_VIDEO", str(Path(__file__).resolve().parent.parent / "opus_draft_v2_silent.mp4")))
OUT_ROOT = Path(__file__).resolve().parent
CLIPS_DIR = OUT_ROOT / "clips"
FRAMES_DIR = OUT_ROOT / "frames"
ARTIFACT_DIR = Path(os.environ["ARTIFACT_DIR"]) if os.environ.get("ARTIFACT_DIR") else None

# Exact §8 shot table (1-indexed inclusive start_f, end_f)
SHOTS = [
    ("S01", "Ignition",       1,    144,  "Act I"),
    ("S02", "Empty Blade",    145,  288,  "Act I"),
    ("S03", "Spillover",      289,  384,  "Act II"),
    ("S04", "Concentration",  385,  504,  "Act II"),
    ("S05", "Collision",      505,  720,  "Act II"),
    ("S06", "Smoke & Flare",  721,  840,  "Act III"),
    ("S07", "First Proof",    841,  960,  "Act III"),
    ("S08", "Threshold",      961,  1056, "Act III"),
    ("S09", "Demon King",     1057, 1200, "Act IV"),
    ("S10", "The Fingers",    1201, 1320, "Act IV"),
    ("S11", "Stillness",      1321, 1512, "Act IV"),
    ("S12", "Reaction",       1513, 1608, "Act IV"),
    ("S13", "Half-Sunk Sun",  1609, 1728, "Act IV"),
    ("S14", "The Relay",      1729, 1872, "Act V"),
    ("S15", "Decision",       1873, 1968, "Act V"),
    ("S16", "4.6 Min Later",  1969, 2112, "Act V"),
]

# Extra notable event frames to also inspect (1-indexed)
EXTRA_FRAMES = {
    "S15_preclash_f1918": 1918,
    "S15_clash_f1921": 1921,
    "S14_whitegold_f1817": 1817,
    "S11_contact_f1512": 1512,
    "S07_beam_f915": 915,
    "S09_condense_f1190": 1190,
}


def slice_one_clip(shot_info):
    sid, title, start_f, end_f, act = shot_info
    start0 = start_f - 1
    end0_excl = end_f  # trim end_frame is exclusive
    expected_frames = end_f - start_f + 1
    out_mp4 = CLIPS_DIR / f"{sid}.mp4"

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(INPUT_VIDEO),
        "-vf", f"trim=start_frame={start0}:end_frame={end0_excl},setpts=PTS-STARTPTS",
        "-r", "24",
        "-c:v", "libx264", "-crf", "14", "-preset", "fast",
        "-pix_fmt", "yuv420p", "-an",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)

    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,nb_frames,duration",
        "-of", "json", str(out_mp4),
    ], text=True)
    st = json.loads(probe)["streams"][0]
    nb = int(st["nb_frames"])
    dur = float(st["duration"])
    assert nb == expected_frames, f"{sid}: got {nb} frames, expected {expected_frames}"
    assert st["width"] == 1920 and st["height"] == 1080, f"{sid}: bad dims {st}"
    assert st["r_frame_rate"] == "24/1", f"{sid}: bad fps {st['r_frame_rate']}"
    return {
        "shot_id": sid,
        "frames": nb,
        "duration_s": round(dur, 4),
        "r_frame_rate": st["r_frame_rate"],
        "bytes": out_mp4.stat().st_size,
    }


def extract_all_frames_and_analyze():
    W, H = 1920, 1080
    frame_bytes = W * H * 3

    targets = {}  # 0-indexed frame -> list of (out_path, label)
    shot_frame_indices = {}
    for sid, title, start_f, end_f, act in SHOTS:
        start0 = start_f - 1
        end0 = end_f - 1
        count = end_f - start_f + 1
        mid0 = start0 + (count - 1) // 2
        shot_frame_indices[sid] = (start0, mid0, end0)
        for tag, idx0 in [("first", start0), ("mid", mid0), ("last", end0)]:
            targets.setdefault(idx0, []).append((FRAMES_DIR / f"{sid}_{tag}.png", f"{sid}_{tag}"))

    extra_dir = OUT_ROOT / "frames_extra"
    extra_dir.mkdir(parents=True, exist_ok=True)
    for name, f1 in EXTRA_FRAMES.items():
        targets.setdefault(f1 - 1, []).append((extra_dir / f"{name}.png", name))

    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-i", str(INPUT_VIDEO),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)

    # Track global non-black y-bounds across all extracted frames
    y_min_global = H
    y_max_global = -1
    shot_stats = {}
    idx = 0
    while True:
        buf = proc.stdout.read(frame_bytes)
        if not buf or len(buf) < frame_bytes:
            break
        if idx in targets:
            arr = np.frombuffer(buf, dtype=np.uint8).reshape((H, W, 3))
            im = Image.fromarray(arr, mode="RGB")
            for out_path, label in targets[idx]:
                im.save(out_path, format="PNG")
            # Analyze letterbox bounds and color stats
            row_max = arr.max(axis=(1, 2))
            active_rows = np.where(row_max > 4)[0]
            if len(active_rows) > 0:
                y0, y1 = int(active_rows[0]), int(active_rows[-1])
                y_min_global = min(y_min_global, y0)
                y_max_global = max(y_max_global, y1)
            else:
                y0, y1 = None, None
            # Stats inside expected 1920x804 active region (y=138..942)
            active_patch = arr[138:942, :, :]
            mean_rgb = active_patch.mean(axis=(0, 1)).round(1).tolist()
            p95_rgb = np.percentile(active_patch, 95, axis=(0, 1)).round(1).tolist()
            top_bar_max = int(arr[:138, :, :].max())
            bot_bar_max = int(arr[942:, :, :].max())
            for _, label in targets[idx]:
                shot_stats[label] = {
                    "frame_1idx": idx + 1,
                    "active_y_min": y0,
                    "active_y_max": y1,
                    "mean_rgb": mean_rgb,
                    "p95_rgb": p95_rgb,
                    "top_bar_max": top_bar_max,
                    "bot_bar_max": bot_bar_max,
                }
        idx += 1

    proc.stdout.close()
    ret = proc.wait()
    assert ret == 0, f"ffmpeg raw decode failed with {ret}"
    assert idx == 2112, f"Expected 2112 decoded frames, got {idx}"

    return {
        "total_decoded_frames": idx,
        "global_active_y_min": y_min_global,
        "global_active_y_max": y_max_global,
        "global_active_height": (y_max_global - y_min_global + 1) if y_max_global >= y_min_global else 0,
        "shot_frame_indices_0idx": shot_frame_indices,
        "frame_stats": shot_stats,
    }


def load_font(size):
    for fp in [
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
    ]:
        if os.path.exists(fp):
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def build_contact_sheets():
    # 4x4 labeled contact sheet using representative mid frames (and S15 uses preclash f1918 inset/or mid)
    cell_w, cell_h, hdr_h = 480, 270, 32
    cols, rows = 4, 4
    sheet = Image.new("RGB", (cols * cell_w, rows * (cell_h + hdr_h) + 48), (12, 13, 18))
    draw = ImageDraw.Draw(sheet)
    font_title = load_font(22)
    font_lbl = load_font(15)

    draw.rectangle([0, 0, sheet.width, 48], fill=(20, 22, 32))
    draw.text(
        (18, 12),
        "THE LAST LIGHT (Opus Blender v2 Draft) — 16-Shot 4x4 Contact Sheet (Mid Frames, 1920x1080 / 2.39:1)",
        fill=(242, 179, 91),
        font=font_title,
    )

    for i, (sid, title, start_f, end_f, act) in enumerate(SHOTS):
        r, c = divmod(i, cols)
        x0 = c * cell_w
        y0 = 48 + r * (cell_h + hdr_h)
        mid_f = start_f + (end_f - start_f) // 2
        dur_s = (end_f - start_f + 1) / 24.0
        img_path = FRAMES_DIR / f"{sid}_mid.png"
        im = Image.open(img_path).convert("RGB").resize((cell_w, cell_h), Image.LANCZOS)

        draw.rectangle([x0, y0, x0 + cell_w - 1, y0 + hdr_h], fill=(26, 28, 40))
        lbl = f"{sid} {title} | {act} | f{start_f}-{end_f} ({dur_s:.0f}s) mid=f{mid_f}"
        draw.text((x0 + 8, y0 + 7), lbl, fill=(235, 238, 245), font=font_lbl)
        sheet.paste(im, (x0, y0 + hdr_h))
        draw.rectangle([x0, y0, x0 + cell_w - 1, y0 + hdr_h + cell_h - 1], outline=(55, 58, 78), width=1)

    out_sheet = OUT_ROOT / "opus_draft_contact_sheet.png"
    sheet.save(out_sheet, format="PNG")
    if ARTIFACT_DIR:
        ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out_sheet, ARTIFACT_DIR / "opus_draft_contact_sheet.png")

    # Also build two 8x3 first/mid/last inspection sheets (S01-S08 and S09-S16) for thorough visual audit
    for half_idx, subset in enumerate([SHOTS[:8], SHOTS[8:]], start=1):
        cw, ch, hh = 360, 202, 24
        grid = Image.new("RGB", (3 * cw, 8 * (ch + hh) + 40), (12, 13, 18))
        d = ImageDraw.Draw(grid)
        d.rectangle([0, 0, grid.width, 40], fill=(20, 22, 32))
        d.text(
            (14, 10),
            f"Opus Draft First / Mid / Last Audit — Part {half_idx} ({subset[0][0]}..{subset[-1][0]})",
            fill=(242, 179, 91),
            font=load_font(18),
        )
        for row_i, (sid, title, start_f, end_f, act) in enumerate(subset):
            y0 = 40 + row_i * (ch + hh)
            for col_i, tag in enumerate(["first", "mid", "last"]):
                x0 = col_i * cw
                p = FRAMES_DIR / f"{sid}_{tag}.png"
                thumb = Image.open(p).convert("RGB").resize((cw, ch), Image.LANCZOS)
                d.rectangle([x0, y0, x0 + cw - 1, y0 + hh], fill=(28, 30, 42))
                d.text((x0 + 6, y0 + 4), f"{sid}_{tag} ({title})", fill=(230, 235, 245), font=load_font(13))
                grid.paste(thumb, (x0, y0 + hh))
        p_out = OUT_ROOT / f"opus_draft_fml_part{half_idx}.png"
        grid.save(p_out, format="PNG")

    print(f"[ContactSheet] Saved {out_sheet}")


def main():
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/3] Extracting all 48 first/mid/last frames + extra key frames & analyzing letterbox...")
    analysis = extract_all_frames_and_analyze()
    print(
        f"  Decoded {analysis['total_decoded_frames']} frames. "
        f"Active Y bounds: {analysis['global_active_y_min']}..{analysis['global_active_y_max']} "
        f"(height={analysis['global_active_height']})"
    )

    print("[2/3] Slicing 16 frame-accurate 24fps MP4 clips...")
    clip_results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(slice_one_clip, s) for s in SHOTS]
        for fut in futs:
            clip_results.append(fut.result())

    total_frames = sum(r["frames"] for r in clip_results)
    total_dur = sum(r["duration_s"] for r in clip_results)
    print(f"  All 16 clips verified: total_frames={total_frames}, total_dur={total_dur:.3f}s")
    assert total_frames == 2112, f"Total frames mismatch: {total_frames}"

    print("[3/3] Building 4x4 contact sheet and first/mid/last audit sheets...")
    build_contact_sheets()

    report_path = OUT_ROOT / "slice_verification_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "input_video": str(INPUT_VIDEO),
                "total_frames": total_frames,
                "total_duration_s": round(total_dur, 4),
                "clips": clip_results,
                "analysis": analysis,
            },
            f,
            indent=2,
        )
    print(f"[Done] Report written to {report_path}")


if __name__ == "__main__":
    main()
