#!/usr/bin/env python3
"""
Produce V0 Control Baselines for 'The Last Light (마지막 볕)':
1. 01_audio/V0_opus_enhanced_master.mp4     (gently film-enhanced Opus draft + master audio)
2. 01_audio/V0_opus_enhanced_subtitled.mp4  (same + burned bilingual ASS subtitles in bottom matte)

Applies subtle theatrical enhancement (highlight lift, micro-detail unsharp, fine 35mm grain)
STRICTLY inside the 2.39:1 active picture (1920x804 at Y=138..941), then re-pads exact #000000
letterbox bars (Y=0..137, Y=942..1079) so matte bars stay pure black with zero grain bleed.

Also renders a labeled 4x4 subtitle verification contact sheet + zoomed matte strip for visual QA.
"""
import os
import subprocess
import tempfile
from PIL import Image, ImageDraw, ImageFont

BASE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPUS_VID = os.environ.get("OPUS_DRAFT_VIDEO", os.path.join(BASE_ROOT, "opus_draft_v2_silent.mp4"))
MASTER_M4A = os.path.join(BASE_ROOT, "01_audio", "the_last_light_master_audio.m4a")
SUB_ASS = os.path.join(BASE_ROOT, "01_subtitles", "the_last_light_ko_en.ass")
OUT_CLEAN = os.path.join(BASE_ROOT, "01_audio", "V0_opus_enhanced_master.mp4")
OUT_SUB = os.path.join(BASE_ROOT, "01_audio", "V0_opus_enhanced_subtitled.mp4")
SHEET_LOCAL = os.path.join(BASE_ROOT, "01_audio", "v0_subtitle_verify_sheet.png")
SHEET_BRAIN = os.environ.get("SHEET_COPY_PATH", "")


def ffmpeg_escape_path(p: str) -> str:
    """Escape Windows path for FFmpeg libass filter."""
    return p.replace("\\", "/").replace(":", "\\:")


def render_v0(sub_only: bool = False):
    # Crop active 1920x804 (y=138..941), apply subtle film highlight lift + unsharp + fine 35mm grain,
    # then re-pad exact pure black #000000 letterbox to 1920x1080!
    vf_clean = (
        "crop=1920:804:0:138,"
        "curves=master='0/0 0.14/0.135 0.50/0.525 0.84/0.91 1/1',"
        "eq=contrast=1.04:saturation=1.06:gamma=1.02,"
        "unsharp=5:5:0.42:3:3:0.0,"
        "noise=alls=4:allf=t+u,"
        "pad=1920:1080:0:138:color=black,"
        "format=yuv420p"
    )

    if not sub_only:
        print("[V0-1] Rendering V0_opus_enhanced_master.mp4 ...")
        cmd_clean = [
            "ffmpeg", "-y",
            "-i", OPUS_VID,
            "-i", MASTER_M4A,
            "-vf", vf_clean,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-crf", "16", "-preset", "medium",
            "-r", "24", "-g", "48", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-c:a", "copy",
            "-t", "88.000",
            "-movflags", "+faststart",
            OUT_CLEAN,
        ]
        subprocess.run(cmd_clean, check=True)
        print(f"[OK] {OUT_CLEAN}")

    print("[V0-2] Rendering V0_opus_enhanced_subtitled.mp4 ...")
    ass_esc = ffmpeg_escape_path(SUB_ASS)
    vf_sub = f"{vf_clean},ass='{ass_esc}'"
    cmd_sub = [
        "ffmpeg", "-y",
        "-i", OPUS_VID,
        "-i", MASTER_M4A,
        "-vf", vf_sub,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "16", "-preset", "fast",
        "-r", "24", "-g", "48", "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "copy",
        "-t", "88.000",
        "-movflags", "+faststart",
        OUT_SUB,
    ]
    subprocess.run(cmd_sub, check=True)
    print(f"[OK] {OUT_SUB}")


def build_subtitle_contact_sheet():
    """Extract 12 key dialogue & silence frames to visually verify matte placement & Korean font clarity."""
    checks = [
        ("f196 Ria (S02)", 8.45),
        ("f229 Gorvan (S02)", 9.85),
        ("f751 Siel (S06)", 31.50),
        ("f771 Ine (S06)", 32.35),
        ("f891 Gorvan (S07)", 37.45),
        ("f997 Ria (S08)", 41.85),
        ("f1194 Seluan (S09)", 50.30),
        ("f1405 Gorvan Whisper (S11)", 58.85),
        ("f1460 Siel Whisper (S11)", 61.10),
        ("f1556 Seluan Chorus (S12)", 65.50),
        ("f1669 Ria (S13)", 69.90),
        ("f1770 Siel / f1817 Gold", 74.10),
    ]
    tmp = tempfile.mkdtemp()
    thumbs = []
    full_samples = []
    for label, ts in checks:
        fp = os.path.join(tmp, f"sub_{ts:.2f}.png")
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{ts:.3f}", "-i", OUT_SUB, "-frames:v", "1", fp],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
        )
        im = Image.open(fp).convert("RGB")
        if label in ("f196 Ria (S02)", "f1194 Seluan (S09)", "f1556 Seluan Chorus (S12)"):
            full_samples.append((label, im.copy()))
        thumbs.append((label, ts, im.resize((480, 270), Image.LANCZOS)))
        os.remove(fp)
    try:
        os.rmdir(tmp)
    except OSError:
        pass

    cols, rows = 4, 3
    w, h, hdr = 480, 270, 26
    strip_h = 170  # 1:1 crop of bottom letterbox bar (Y=910..1080) for 3 samples
    total_h = rows * (h + hdr) + len(full_samples) * (strip_h + hdr)
    sheet = Image.new("RGB", (cols * w, total_h), (12, 14, 20))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 14)
    except Exception:
        font = ImageFont.load_default()

    for idx, (label, ts, im) in enumerate(thumbs):
        r, c = divmod(idx, cols)
        x, y = c * w, r * (h + hdr)
        d.rectangle([x, y, x + w, y + hdr], fill=(22, 26, 36))
        d.text((x + 8, y + 4), f"{label} @ {ts:.2f}s", fill=(235, 240, 248), font=font)
        sheet.paste(im, (x, y + hdr))

    # Append 1:1 native-resolution crops of bottom border (Y=910..1080) with red guide line at Y=942
    y_cur = rows * (h + hdr)
    for label, im in full_samples:
        d.rectangle([0, y_cur, cols * w, y_cur + hdr], fill=(32, 24, 38))
        d.text((12, y_cur + 4), f"1:1 PIXEL-ACCURATE MATTE CROP (Y=910..1080, cyan line=Y942 active border): {label}", fill=(255, 225, 175), font=font)
        crop = im.crop((0, 910, 1920, 1080))
        dc = ImageDraw.Draw(crop)
        dc.line([(0, 32), (1919, 32)], fill=(0, 220, 255), width=1)  # Y=942 boundary
        dc.line([(0, 36), (1919, 36)], fill=(255, 190, 80), width=1)  # Y=946 safe top
        dc.line([(0, 164), (1919, 164)], fill=(255, 190, 80), width=1)  # Y=1074 safe bottom
        sheet.paste(crop, (0, y_cur + hdr))
        y_cur += hdr + strip_h

    sheet.save(SHEET_LOCAL)
    if SHEET_BRAIN:
        sheet.save(SHEET_BRAIN)
    print(f"[OK] Saved subtitle verification sheet: {SHEET_LOCAL}")


if __name__ == "__main__":
    import sys
    render_v0(sub_only=("--sub-only" in sys.argv))
    build_subtitle_contact_sheet()
