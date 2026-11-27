#!/usr/bin/env python3
"""
Final Finishing Editor & Zero-Crop 2x2 Synchronized Showdown Composer
for "The Last Light (마지막 볕)".
Owned by @qa-editor in 05_qa_master/.

Produces:
  1. Final polished delivery masters in 05_qa_master/:
     - FINAL_V0_opus_enhanced_sub.mp4
     - FINAL_V1_omni_v2v_photoreal_clean.mp4
     - FINAL_V1_omni_v2v_photoreal_sub.mp4
     - FINAL_V2_nano_omni_i2v_cinematic_clean.mp4
     - FINAL_V2_nano_omni_i2v_cinematic_sub.mp4
     - FINAL_V3_code_webgl_graphic_cinema.mp4
  2. Zero-Crop 2x2 Synchronized 4-Version Comparison Showdown (1920x1080 @ 24fps, 88.000s):
     - FINAL_SHOWDOWN_2x2_1080p.mp4
       Top-Left (960x540):     V0 · Opus Blender Draft + Cinema Audio
       Top-Right (960x540):    V1 · Gemini Omni 1.2 Flash (Live-Action V2V)
       Bottom-Left (960x540):  V2 · Nano Banana 2.1 + Omni 1.2 Flash (Live-Action I2V)
       Bottom-Right (960x540): V3 · Code-Rendered WebGL2/GLSL + World Clock
     Each quadrant pill badge sits strictly inside its 69px top letterbox matte bar
     (y_local 14..52, active picture begins at y_local 69) so ZERO picture pixels are covered.
"""
import argparse
import os
import shutil
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

FFMPEG = r"C:\ffmpeg\bin\ffmpeg.exe" if os.path.exists(r"C:\ffmpeg\bin\ffmpeg.exe") else "ffmpeg"

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE, "05_qa_master")
DEFAULT_AUDIO = os.path.join(BASE, "01_audio", "the_last_light_master_audio.m4a")
DEFAULT_ASS = os.path.join(BASE, "01_subtitles", "the_last_light_ko_en.ass")


def load_font(size: int, bold: bool = True):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\NotoSansKR-Bold.ttf" if bold else r"C:\Windows\Fonts\NotoSansKR-Medium.ttf",
        r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def escape_ffmpeg_filter_path(path: str) -> str:
    """Escape a Windows path for FFmpeg libass filter syntax: C:/foo/bar.ass -> C\\:/foo/bar.ass"""
    p = os.path.abspath(path).replace("\\", "/")
    p = p.replace(":", r"\:")
    p = p.replace("'", r"\'")
    return p


def remux_clean_master(src_video: str, audio_m4a: str, dst_mp4: str, exact_frames: int = 2112):
    """
    Create a faststart-optimized delivery master with shared master AAC audio stream-copied
    (zero audio re-encoding so LUFS/dBTP remain bit-identical).
    """
    os.makedirs(os.path.dirname(dst_mp4), exist_ok=True)
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "warning",
        "-i", src_video,
        "-i", audio_m4a,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "copy",
        "-movflags", "+faststart",
        dst_mp4,
    ]
    print(f"[REMUX] {os.path.basename(dst_mp4)}")
    subprocess.run(cmd, check=True)


def burn_subtitled_master(src_video: str, ass_path: str, audio_m4a: str, dst_mp4: str, crf: int = 15, active_grain: bool = False):
    """
    Burn bilingual ASS subtitles into the bottom 2.39:1 letterbox matte of a clean 1080p master,
    preserving exact 24fps, 2112 frames (88.000s), pure black top matte, and stream-copied audio.
    """
    os.makedirs(os.path.dirname(dst_mp4), exist_ok=True)
    ass_escaped = escape_ffmpeg_filter_path(ass_path)
    if active_grain:
        vf = (
            f"crop=1920:804:0:138,noise=alls=2:allf=t,pad=1920:1080:0:138:black,"
            f"ass='{ass_escaped}',fps=24,format=yuv420p"
        )
    else:
        vf = f"ass='{ass_escaped}',fps=24,format=yuv420p"
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "warning",
        "-i", src_video,
        "-i", audio_m4a,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-vf", vf,
        "-c:v", "libx264",
        "-crf", str(crf),
        "-preset", "medium",
        "-profile:v", "high",
        "-pix_fmt", "yuv420p",
        "-r", "24",
        "-frames:v", "2112",
        "-c:a", "copy",
        "-shortest",
        "-movflags", "+faststart",
        dst_mp4,
    ]
    print(f"[SUB-BURN] {os.path.basename(dst_mp4)}")
    subprocess.run(cmd, check=True)


def generate_showdown_overlay_png(out_png: str, v3_badge_y: int = 555, v3_badge_align: str = "left"):
    """
    Generate a crisp 1920x1080 RGBA PNG overlay for the 2x2 Showdown:
      - Subtle 2px crosshair divider separating the 4 960x540 quadrants
      - 4 sleek semi-transparent dark rounded badge pills strictly inside each quadrant's
        top 69px letterbox bar (y_local 15..51, height 36px -> 18px clear above active picture at y=69).
    """
    W, H = 1920, 1080
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Hairline crosshair quadrant dividers
    div_color = (180, 165, 140, 72)
    draw.rectangle([959, 0, 960, H], fill=div_color)
    draw.rectangle([0, 539, W, 540], fill=div_color)

    font_tag = load_font(17, bold=True)
    font_desc = load_font(16, bold=False)
    font_v3_top = load_font(13, bold=True)
    font_v3_bot = load_font(12, bold=False)

    quadrants = [
        # (qx, qy, tag, label, dot_rgb, border_rgb, align)
        (0, 0, "V0", "Opus Blender Draft + Cinema Audio", (201, 162, 126), (201, 162, 126, 150), "left"),
        (960, 0, "V1", "Gemini Omni 1.2 Flash (Live-Action V2V)", (242, 179, 91), (242, 179, 91, 170), "left"),
        (0, 540, "V2", "Nano Banana 2.1 + Omni 1.2 Flash (Live-Action I2V)", (155, 107, 255), (155, 107, 255, 170), "left"),
        (960, 540, "V3", "Code-Rendered WebGL2/GLSL + World Clock", (255, 243, 214), (255, 243, 214, 175), v3_badge_align),
    ]

    pill_h = 36
    pad_l = 14
    pad_r = 16
    dot_r = 5

    for qx, qy, tag, desc, dot_rgb, border_rgba, align in quadrants:
        if tag == "V3":
            # Compact 2-line pill strictly x_local=12..268 (< 285) so V3's top-matte
            # Solar World Clock, Sun Disc, Dawnedge Charge, and 0.8Hz Lantern Breath
            # telemetry widgets remain 100% unobstructed, with zero active picture overlap!
            line1_tag = "V3 · "
            line1_rest = "Code-Rendered WebGL2/GLSL"
            line2 = "Procedural Graphic Cinema + World Clock"
            tb1t = draw.textbbox((0, 0), line1_tag, font=font_v3_top)
            tb1r = draw.textbbox((0, 0), line1_rest, font=font_v3_top)
            tb2 = draw.textbbox((0, 0), line2, font=font_v3_bot)
            w1 = (tb1t[2] - tb1t[0]) + (tb1r[2] - tb1r[0])
            w2 = tb2[2] - tb2[0]
            v3_dot_r = 4
            v3_pill_w = 12 + (v3_dot_r * 2 + 8) + max(w1, w2) + 14
            v3_pill_h = 44
            px = qx + 12
            py = (v3_badge_y - 4) if v3_badge_y is not None else (qy + 11)
            draw.rounded_rectangle(
                [px, py, px + v3_pill_w, py + v3_pill_h],
                radius=12,
                fill=(10, 12, 18, 242),
                outline=border_rgba,
                width=1,
            )
            cx = px + 12 + v3_dot_r
            cy = py + 14
            draw.ellipse([cx - v3_dot_r, cy - v3_dot_r, cx + v3_dot_r, cy + v3_dot_r], fill=(*dot_rgb, 255))
            tx = px + 12 + v3_dot_r * 2 + 8
            draw.text((tx, py + 5), line1_tag, fill=(*dot_rgb, 255), font=font_v3_top)
            draw.text((tx + (tb1t[2] - tb1t[0]), py + 5), line1_rest, fill=(238, 240, 246, 255), font=font_v3_top)
            draw.text((tx, py + 23), line2, fill=(190, 198, 214, 255), font=font_v3_bot)
            continue

        full_tag = f"{tag} · "
        tb_tag = draw.textbbox((0, 0), full_tag, font=font_tag)
        tb_desc = draw.textbbox((0, 0), desc, font=font_desc)
        w_tag = tb_tag[2] - tb_tag[0]
        w_desc = tb_desc[2] - tb_desc[0]
        pill_w = pad_l + (dot_r * 2 + 10) + w_tag + w_desc + pad_r

        if align == "right":
            px = qx + 960 - 14 - pill_w
        else:
            px = qx + 14
        py = qy + 15  # y_local 15..51 inside 0..68 top matte (zero picture overlap!)

        # Sleek obsidian pill with subtle border
        draw.rounded_rectangle(
            [px, py, px + pill_w, py + pill_h],
            radius=18,
            fill=(10, 12, 18, 224),
            outline=border_rgba,
            width=1,
        )
        # Colored indicator dot
        cx = px + pad_l + dot_r
        cy = py + pill_h // 2
        draw.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r], fill=(*dot_rgb, 255))

        tx = px + pad_l + dot_r * 2 + 10
        ty_tag = py + (pill_h - (tb_tag[3] - tb_tag[1])) // 2 - tb_tag[1] - 1
        ty_desc = py + (pill_h - (tb_desc[3] - tb_desc[1])) // 2 - tb_desc[1] - 1
        draw.text((tx, ty_tag), full_tag, fill=(*dot_rgb, 255), font=font_tag)
        draw.text((tx + w_tag, ty_desc), desc, fill=(238, 240, 246, 255), font=font_desc)

    img.save(out_png)
    print(f"[OVERLAY] Saved {out_png}")


def compose_showdown(v0: str, v1: str, v2: str, v3: str, audio_m4a: str, out_mp4: str,
                     crf: int = 16, v3_badge_align: str = "left", v3_badge_y: int = 555):
    """
    Compose Zero-Crop 2x2 Synchronized 4-Version Comparison Showdown (1920x1080 @ 24fps, 88.000s).
    """
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    overlay_png = os.path.join(os.path.dirname(out_mp4), "_showdown_badges_1080p.png")
    generate_showdown_overlay_png(overlay_png, v3_badge_y=v3_badge_y, v3_badge_align=v3_badge_align)

    fc = (
        "[0:v]fps=24,scale=960:540:flags=lanczos,setsar=1,setpts=PTS-STARTPTS[q0];"
        "[1:v]fps=24,scale=960:540:flags=lanczos,setsar=1,setpts=PTS-STARTPTS[q1];"
        "[2:v]fps=24,scale=960:540:flags=lanczos,setsar=1,setpts=PTS-STARTPTS[q2];"
        "[3:v]fps=24,scale=960:540:flags=lanczos,setsar=1,setpts=PTS-STARTPTS[q3];"
        "[q0][q1][q2][q3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0[grid];"
        "[grid][4:v]overlay=0:0:format=auto,format=yuv420p[vout]"
    )

    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "warning",
        "-i", v0,
        "-i", v1,
        "-i", v2,
        "-i", v3,
        "-i", overlay_png,
        "-i", audio_m4a,
        "-filter_complex", fc,
        "-map", "[vout]",
        "-map", "5:a:0",
        "-c:v", "libx264",
        "-crf", str(crf),
        "-preset", "medium",
        "-profile:v", "high",
        "-pix_fmt", "yuv420p",
        "-r", "24",
        "-frames:v", "2112",
        "-c:a", "copy",
        "-shortest",
        "-movflags", "+faststart",
        out_mp4,
    ]
    print(f"[SHOWDOWN] Composing {out_mp4} ...")
    subprocess.run(cmd, check=True)
    print(f"[SHOWDOWN] Done: {out_mp4}")


def main():
    ap = argparse.ArgumentParser(description="Final Delivery Master & 2x2 Showdown Composer")
    ap.add_argument("--v0-clean", default=os.path.join(BASE, "01_audio", "V0_opus_enhanced_master.mp4"))
    ap.add_argument("--v0-sub", default=os.path.join(BASE, "01_audio", "V0_opus_enhanced_subtitled.mp4"))
    ap.add_argument("--v1-clean", default=os.path.join(BASE, "02_track_v1_v2v", "V1_omni_v2v_photoreal.mp4"))
    ap.add_argument("--v2-clean", default=os.path.join(BASE, "03_track_v2_i2v", "V2_nano_omni_i2v_cinematic.mp4"))
    ap.add_argument("--v3-final", default=os.path.join(BASE, "04_track_v3_webgl", "V3_code_webgl_graphic_cinema.mp4"))
    ap.add_argument("--audio", default=DEFAULT_AUDIO)
    ap.add_argument("--ass", default=DEFAULT_ASS)
    ap.add_argument("--out-dir", default=OUT_DIR)
    ap.add_argument("--mode", choices=["deliverables", "showdown", "all"], default="all")
    ap.add_argument("--showdown-v0", choices=["clean", "sub"], default="sub", help="Which V0 variant to put in 2x2 top-left")
    ap.add_argument("--showdown-v1", choices=["clean", "sub"], default="clean")
    ap.add_argument("--showdown-v2", choices=["clean", "sub"], default="clean")
    ap.add_argument("--v3-badge-align", choices=["left", "right"], default="left")
    ap.add_argument("--v3-badge-y", type=int, default=555)
    ap.add_argument("--crf", type=int, default=16)
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)

    f_v0_sub = os.path.join(args.out_dir, "FINAL_V0_opus_enhanced_sub.mp4")
    f_v1_clean = os.path.join(args.out_dir, "FINAL_V1_omni_v2v_photoreal_clean.mp4")
    f_v1_sub = os.path.join(args.out_dir, "FINAL_V1_omni_v2v_photoreal_sub.mp4")
    f_v2_clean = os.path.join(args.out_dir, "FINAL_V2_nano_omni_i2v_cinematic_clean.mp4")
    f_v2_sub = os.path.join(args.out_dir, "FINAL_V2_nano_omni_i2v_cinematic_sub.mp4")
    f_v3 = os.path.join(args.out_dir, "FINAL_V3_code_webgl_graphic_cinema.mp4")
    f_showdown = os.path.join(args.out_dir, "FINAL_SHOWDOWN_2x2_1080p.mp4")

    if args.mode in ("deliverables", "all"):
        for req_p in [args.v0_sub, args.v1_clean, args.v2_clean, args.v3_final, args.audio, args.ass]:
            if not os.path.exists(req_p):
                print(f"ERROR: Missing required input: {req_p}", file=sys.stderr)
                sys.exit(2)

        remux_clean_master(args.v0_sub, args.audio, f_v0_sub)
        remux_clean_master(args.v1_clean, args.audio, f_v1_clean)
        burn_subtitled_master(args.v1_clean, args.ass, args.audio, f_v1_sub, crf=args.crf)
        remux_clean_master(args.v2_clean, args.audio, f_v2_clean)
        burn_subtitled_master(args.v2_clean, args.ass, args.audio, f_v2_sub, crf=15, active_grain=True)
        remux_clean_master(args.v3_final, args.audio, f_v3)

    if args.mode in ("showdown", "all"):
        v0_in = args.v0_clean if (args.showdown_v0 == "clean" and os.path.exists(args.v0_clean)) else f_v0_sub
        v1_in = f_v1_sub if (args.showdown_v1 == "sub" and os.path.exists(f_v1_sub)) else (f_v1_clean if os.path.exists(f_v1_clean) else args.v1_clean)
        v2_in = f_v2_sub if (args.showdown_v2 == "sub" and os.path.exists(f_v2_sub)) else (f_v2_clean if os.path.exists(f_v2_clean) else args.v2_clean)
        v3_in = f_v3 if os.path.exists(f_v3) else args.v3_final

        for req_p in [v0_in, v1_in, v2_in, v3_in, args.audio]:
            if not os.path.exists(req_p):
                print(f"ERROR: Missing showdown input: {req_p}", file=sys.stderr)
                sys.exit(2)

        compose_showdown(
            v0=v0_in, v1=v1_in, v2=v2_in, v3=v3_in,
            audio_m4a=args.audio, out_mp4=f_showdown,
            crf=args.crf, v3_badge_align=args.v3_badge_align, v3_badge_y=args.v3_badge_y,
        )


if __name__ == "__main__":
    main()
