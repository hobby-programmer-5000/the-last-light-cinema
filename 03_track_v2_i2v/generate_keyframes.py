#!/usr/bin/env python3
"""
Stage A: Photoreal 65mm Live-Action Keyframe Re-imagining (gemini-nano-banana-2.1).
Feeds Opus's matching draft frame (cropped to active 1920x804 or full 16:9) +
00_constitution/refs/*.png Style-Lock Bible sheets into gemini-nano-banana-2.1
on api_version='v1beta', then normalizes every output to clean 1920x1080 true RGB PNG
with mathematically pure #000000 2.39:1 letterbox matte bars (y=0..137, y=942..1079).
"""

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor, as_completed
import io
import json
import os
import subprocess
import sys
import time
from PIL import Image, ImageDraw, ImageFont
from google import genai
from google.genai import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shot_specs import (
    ACTIVE_H,
    ACTIVE_W,
    BAR_TOP,
    CANVAS_H,
    CANVAS_W,
    LIVE_ACTION_STYLE_BLOCK,
    REFS_DIR,
    SHOTS,
    SHOTS_BY_ID,
    SLICES_DIR,
    TRACK_DIR,
)

MODEL_IMAGE = "gemini-nano-banana-2.1"
FFMPEG = r"C:\ffmpeg\bin\ffmpeg.exe" if os.path.exists(r"C:\ffmpeg\bin\ffmpeg.exe") else "ffmpeg"

RAW_DIR = os.path.join(TRACK_DIR, "keyframes_raw")
LIVE_DIR = os.path.join(TRACK_DIR, "keyframes_live")
SOURCE_OVERRIDE_DIR = os.path.join(TRACK_DIR, "source_overrides")
SHEETS_DIR = os.path.join(TRACK_DIR, "contact_sheets")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True)


def extract_local_frame(shot_id: str, local_frame: int, out_path: str) -> str:
    """Extracts a specific 0-based local frame from director's sliced clip (for S15/S16 fade overrides)."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    clip_path = os.path.join(SLICES_DIR, "clips", f"{shot_id}.mp4")
    if not os.path.exists(clip_path):
        raise FileNotFoundError(f"Missing sliced clip for override extraction: {clip_path}")
    cmd = [
        FFMPEG, "-y", "-i", clip_path,
        "-vf", f"select=eq(n\\,{local_frame})",
        "-frames:v", "1",
        out_path,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not os.path.exists(out_path):
        raise RuntimeError(f"Failed to extract local frame {local_frame} from {clip_path}")
    return out_path


def resolve_opus_frame(shot: dict, end_kind: str) -> str:
    """Returns path to Opus's draft frame (or crisp pre-fade override for S15_last / S16_first / S16_last)."""
    sid = shot["id"]
    override_key = f"{end_kind}_extract_local_frame"
    if override_key in shot:
        override_path = os.path.join(SOURCE_OVERRIDE_DIR, f"{sid}_{end_kind}_override.png")
        if not os.path.exists(override_path):
            extract_local_frame(sid, int(shot[override_key]), override_path)
        return override_path
    return os.path.join(SLICES_DIR, "frames", f"{sid}_{end_kind}.png")


def image_to_b64_png(im: Image.Image, max_width: int = 1600) -> str:
    """Resizes optionally and encodes PIL RGB image to base64 PNG."""
    rgb = im.convert("RGB")
    if rgb.width > max_width:
        nh = int(round(rgb.height * (max_width / rgb.width)))
        rgb = rgb.resize((max_width, nh), Image.LANCZOS)
    buf = io.BytesIO()
    rgb.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def crop_active_239(im: Image.Image) -> Image.Image:
    """Crops 1920x1080 letterboxed frame to active 1920x804 (y=138..942)."""
    rgb = im.convert("RGB")
    if rgb.size != (CANVAS_W, CANVAS_H):
        rgb = rgb.resize((CANVAS_W, CANVAS_H), Image.LANCZOS)
    return rgb.crop((0, BAR_TOP, ACTIVE_W, BAR_TOP + ACTIVE_H))


def normalize_to_letterbox_1080p(raw_im: Image.Image, aspect_mode: str = "21x9") -> Image.Image:
    """
    Normalizes generated live-action frame to 1920x1080 true RGB PNG with
    mathematically pure #000000 2.39:1 matte bars (top 138px, bottom 138px).
    """
    rgb = raw_im.convert("RGB")
    if aspect_mode == "21x9":
        # Raw image is full active frame (~21:9 = 2.333:1); center-crop slightly to exact 2.388:1 (1920x804)
        target_aspect = ACTIVE_W / ACTIVE_H
        cur_aspect = rgb.width / rgb.height
        if cur_aspect < target_aspect:
            # Slightly taller than 2.388:1 -> crop top & bottom symmetrically
            new_h = int(round(rgb.width / target_aspect))
            y0 = (rgb.height - new_h) // 2
            active = rgb.crop((0, y0, rgb.width, y0 + new_h))
        else:
            # Slightly wider -> crop left & right symmetrically
            new_w = int(round(rgb.height * target_aspect))
            x0 = (rgb.width - new_w) // 2
            active = rgb.crop((x0, 0, x0 + new_w, rgb.height))
        active = active.resize((ACTIVE_W, ACTIVE_H), Image.LANCZOS)
    else:
        # 16:9 mode: resize to 1920x1080 and strip any drifted non-black letterbox edges cleanly
        scaled = rgb.resize((CANVAS_W, CANVAS_H), Image.LANCZOS)
        active = scaled.crop((0, BAR_TOP, ACTIVE_W, BAR_TOP + ACTIVE_H))

    canvas = Image.new("RGB", (CANVAS_W, CANVAS_H), (0, 0, 0))
    canvas.paste(active, (0, BAR_TOP))
    return canvas


def extract_image_bytes(interaction) -> bytes:
    """Extracts generated image bytes cleanly from google-genai Interactions API response."""
    out_img = getattr(interaction, "output_image", None)
    if out_img is not None:
        data = getattr(out_img, "data", None)
        if data:
            return base64.b64decode(data) if isinstance(data, str) else bytes(data)

    # Fallback: scan steps / outputs
    steps = getattr(interaction, "steps", None) or getattr(interaction, "outputs", None) or []
    for step in reversed(steps):
        contents = getattr(step, "content", None)
        if contents is None:
            contents = [step]
        for item in reversed(contents):
            itype = getattr(item, "type", None) or (item.get("type") if isinstance(item, dict) else None)
            if itype == "image":
                data = getattr(item, "data", None) if not isinstance(item, dict) else item.get("data")
                if data:
                    return base64.b64decode(data) if isinstance(data, str) else bytes(data)
    raise RuntimeError(f"No image data returned by {MODEL_IMAGE} (status={getattr(interaction, 'status', '?')})")


LOCKED_CAMERA_SHOTS = {"S01", "S03", "S04", "S06", "S09", "S10", "S11", "S12", "S13", "S14", "S16"}


def generate_one_keyframe(
    shot_id: str,
    end_kind: str,
    aspect_mode: str = "21x9",
    image_size: str = "2K",
    overwrite: bool = False,
    retries: int = 3,
    extra_note: str = "",
) -> dict:
    shot = SHOTS_BY_ID[shot_id]
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(LIVE_DIR, exist_ok=True)

    out_live = os.path.join(LIVE_DIR, f"{shot_id}_{end_kind}_live.png")
    out_raw = os.path.join(RAW_DIR, f"{shot_id}_{end_kind}_raw.png")

    if os.path.exists(out_live) and not overwrite:
        print(f"[SKIP] {shot_id}_{end_kind}_live.png already exists.")
        return {"target": f"{shot_id}_{end_kind}", "status": "SKIPPED", "path": out_live}

    opus_path = resolve_opus_frame(shot, end_kind)
    if not os.path.exists(opus_path):
        raise FileNotFoundError(f"Missing Opus source frame: {opus_path}")

    opus_im = Image.open(opus_path).convert("RGB")
    if aspect_mode == "21x9":
        draft_for_api = crop_active_239(opus_im)
        api_aspect = "21:9"
        framing_hint = (
            "Output a full-bleed widescreen 2.39:1 cinema frame with NO black letterbox bars inside the generated image "
            "(fill the entire frame edge-to-edge with the scene matching the blueprint input image's exact composition)."
        )
    else:
        draft_for_api = opus_im
        api_aspect = "16:9"
        framing_hint = (
            "Preserve the exact 2.39:1 horizontal widescreen framing centered between clean pure-black top and bottom cinema letterbox bars "
            "exactly matching the blueprint input image."
        )

    # Start-anchored temporal continuity: for `last` keyframes, feed our ALREADY-GENERATED `first_live.png`
    # so camera geometry, film stock, lighting, stone/metal textures, and wardrobe lock 100% seamlessly!
    first_live_path = os.path.join(LIVE_DIR, f"{shot_id}_first_live.png")
    use_first_anchor = (end_kind == "last") and os.path.exists(first_live_path) and (shot_id != "S02")
    is_locked = shot_id in LOCKED_CAMERA_SHOTS

    input_parts = []
    if use_first_anchor and is_locked:
        # Locked/near-locked camera: Image 1 = our live-action START frame (pixel-lock anchor), Image 2 = Opus END blueprint!
        first_live_im = Image.open(first_live_path).convert("RGB")
        first_live_for_api = crop_active_239(first_live_im) if aspect_mode == "21x9" else first_live_im
        input_parts.append({
            "type": "image",
            "data": image_to_b64_png(first_live_for_api, max_width=1600),
            "mime_type": "image/png",
        })
        input_parts.append({
            "type": "image",
            "data": image_to_b64_png(draft_for_api, max_width=1600),
            "mime_type": "image/png",
        })
    else:
        # First frame OR big camera move: Image 1 = Opus blueprint, optional Image 2 = live-action START frame for look/palette continuity
        input_parts.append({
            "type": "image",
            "data": image_to_b64_png(draft_for_api, max_width=1600),
            "mime_type": "image/png",
        })
        if use_first_anchor:
            first_live_im = Image.open(first_live_path).convert("RGB")
            first_live_for_api = crop_active_239(first_live_im) if aspect_mode == "21x9" else first_live_im
            input_parts.append({
                "type": "image",
                "data": image_to_b64_png(first_live_for_api, max_width=1400),
                "mime_type": "image/png",
            })

    ref_names_used = []
    for ref_fn in shot["refs"]:
        ref_path = os.path.join(REFS_DIR, ref_fn)
        if os.path.exists(ref_path):
            ref_im = Image.open(ref_path).convert("RGB")
            input_parts.append(
                {
                    "type": "image",
                    "data": image_to_b64_png(ref_im, max_width=1400),
                    "mime_type": "image/png",
                }
            )
            ref_names_used.append(ref_fn)
        else:
            print(f"[WARN] Missing ref image: {ref_path}")

    specific_prompt = shot[f"{end_kind}_kf_prompt"]
    if use_first_anchor and is_locked:
        ref_binding = (
            f"TEMPORAL LOCK DIRECTIVE: The FIRST image is the already-approved 65mm live-action START frame of Shot {shot_id}. "
            f"You MUST preserve its EXACT locked camera angle, lens perspective, color grading, film grain, environment layout, and character costumes! "
            f"The SECOND image is the 3D draft END frame showing the exact progression/changes that occur by the end of Shot {shot_id}. "
            f"Edit the FIRST image minimally and seamlessly to achieve the exact end-state geometry and events shown in the SECOND image"
            + (f", keeping exact character/architecture textures from the remaining {len(ref_names_used)} style-lock reference image(s) ({', '.join(ref_names_used)})." if ref_names_used else ".")
        )
    elif use_first_anchor:
        ref_binding = (
            f"The FIRST image is the exact camera angle, blocking, silhouette layout, and framing blueprint for the END of Shot {shot_id} that you MUST preserve 1:1. "
            f"The SECOND image is the live-action 65mm START frame of this exact same continuous shot — match its exact film stock, lighting palette, atmospheric haze, stone/metal materials, and hero wardrobe seamlessly! "
            + (f"The remaining {len(ref_names_used)} image(s) ({', '.join(ref_names_used)}) provide close-up live-action texture & design references." if ref_names_used else "")
        )
    else:
        ref_binding = (
            f"The first image is the exact camera blocking, silhouette layout, horizon line, lighting direction, and geometric framing blueprint you MUST preserve 1:1. "
            f"The following {len(ref_names_used)} image(s) ({', '.join(ref_names_used)}) are the live-action 65mm production design and texture style-lock references — "
            f"adopt their exact live-action costumes, hammered bronze/cream/saffron materials, basalt fortress onion-rib architecture, and Seluan's iron-cage/slate-scale design (ONLY for subjects actually present in the first image — NEVER add background objects not in the first image!)."
            if ref_names_used
            else "The first image is the exact camera blocking, silhouette layout, horizon line, and framing blueprint you MUST preserve 1:1."
        )

    full_prompt = (
        f"{ref_binding}\n\n"
        f"{LIVE_ACTION_STYLE_BLOCK}\n\n"
        f"SHOT {shot_id} ({shot['title']}, Act {shot['act']}, {end_kind.upper()} KEYFRAME):\n"
        f"{specific_prompt}\n\n"
        f"COLOR & CONTINUITY LOCK: {shot['color_note']}\n"
        f"FRAMING: {framing_hint}"
    )
    if extra_note:
        full_prompt += f"\n\nDIRECTOR FIX DIRECTIVE: {extra_note}"

    input_parts.append({"type": "text", "text": full_prompt})

    client = genai.Client(http_options=types.HttpOptions(api_version="v1beta", timeout=300_000))
    t0 = time.time()
    last_err = None

    for attempt in range(1, retries + 1):
        try:
            print(f"[GEN] {shot_id}_{end_kind} (attempt {attempt}/{retries}, aspect={api_aspect}, size={image_size}, refs={len(ref_names_used)})...")
            interaction = client.interactions.create(
                model=MODEL_IMAGE,
                api_version="v1beta",
                input=input_parts,
                response_format={
                    "type": "image",
                    "mime_type": "image/jpeg",
                    "aspect_ratio": api_aspect,
                    "image_size": image_size,
                },
            )
            img_bytes = extract_image_bytes(interaction)
            raw_im = Image.open(io.BytesIO(img_bytes)).convert("RGB")
            raw_im.save(out_raw, format="PNG")
            norm_im = normalize_to_letterbox_1080p(raw_im, aspect_mode=aspect_mode)
            norm_im.save(out_live, format="PNG")
            dt = time.time() - t0
            print(f"[OK] {shot_id}_{end_kind} -> {raw_im.size} normalized to {norm_im.size} RGB PNG in {dt:.1f}s")
            return {
                "target": f"{shot_id}_{end_kind}",
                "status": "SUCCESS",
                "raw_size": list(raw_im.size),
                "path": out_live,
                "elapsed_s": round(dt, 2),
                "interaction_id": getattr(interaction, "id", None),
            }
        except Exception as e:
            last_err = str(e)
            print(f"[ERR] {shot_id}_{end_kind} attempt {attempt}: {last_err[:300]}", file=sys.stderr)
            if attempt < retries:
                time.sleep(4 * attempt)

    return {"target": f"{shot_id}_{end_kind}", "status": "FAILED", "error": last_err}


def build_contact_sheet(shot_ids: list, out_png: str, title: str):
    """
    Builds a crisp comparison contact sheet:
    Each row = 1 shot, 4 columns: [Opus First | V2 Live First | Opus Last | V2 Live Last].
    """
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    tw, th = 480, 270
    hdr = 28
    title_h = 40
    cols = 4
    rows = len(shot_ids)

    sheet = Image.new("RGB", (cols * tw, title_h + rows * (th + hdr)), (12, 14, 20))
    d = ImageDraw.Draw(sheet)
    try:
        font_t = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 20)
        font_h = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 14)
    except Exception:
        font_t = ImageFont.load_default()
        font_h = ImageFont.load_default()

    d.rectangle([0, 0, cols * tw, title_h], fill=(20, 24, 36))
    d.text((16, 8), title, fill=(245, 224, 175), font=font_t)

    for r, sid in enumerate(shot_ids):
        shot = SHOTS_BY_ID[sid]
        entries = [
            (f"{sid} Opus FIRST (ref)", resolve_opus_frame(shot, "first")),
            (f"{sid} V2 LIVE FIRST ({shot['title']})", os.path.join(LIVE_DIR, f"{sid}_first_live.png")),
            (f"{sid} Opus LAST (ref)", resolve_opus_frame(shot, "last")),
            (f"{sid} V2 LIVE LAST ({shot['duration_s']}s)", os.path.join(LIVE_DIR, f"{sid}_last_live.png")),
        ]
        y_base = title_h + r * (th + hdr)
        for c, (lbl, path) in enumerate(entries):
            x = c * tw
            bg = (28, 34, 48) if c in (1, 3) else (20, 22, 30)
            fg = (255, 232, 170) if c in (1, 3) else (180, 190, 210)
            d.rectangle([x, y_base, x + tw, y_base + hdr], fill=bg)
            d.text((x + 8, y_base + 5), lbl, fill=fg, font=font_h)
            if os.path.exists(path):
                im = Image.open(path).convert("RGB").resize((tw, th), Image.LANCZOS)
                sheet.paste(im, (x, y_base + hdr))
            else:
                d.rectangle([x, y_base + hdr, x + tw, y_base + hdr + th], fill=(40, 18, 22))
                d.text((x + 14, y_base + hdr + 120), "MISSING", fill=(255, 110, 110), font=font_t)

    sheet.save(out_png, format="PNG")
    print(f"[SHEET] Saved {out_png} ({sheet.size[0]}x{sheet.size[1]})")


def main():
    ap = argparse.ArgumentParser(description="Stage A: Generate 32 photoreal 65mm keyframes with Nano Banana 2.1")
    ap.add_argument("--shots", nargs="*", default=None, help="Shot IDs (e.g. S02 S11) — generates both first & last")
    ap.add_argument("--targets", nargs="*", default=None, help="Specific targets (e.g. S02_first S11_last)")
    ap.add_argument("--aspect-mode", choices=["21x9", "16x9"], default="21x9", help="21x9 crops active 2.39:1 then adds pure #000000 matte")
    ap.add_argument("--image-size", choices=["1K", "2K", "4K"], default="2K", help="Nano Banana 2.1 resolution (default: 2K)")
    ap.add_argument("--concurrency", type=int, default=4, help="Parallel worker count")
    ap.add_argument("--overwrite", action="store_true", help="Regenerate existing keyframes")
    ap.add_argument("--extra-note", default="", help="Optional director fix directive appended to prompt")
    ap.add_argument("--sheets-only", action="store_true", help="Only rebuild contact sheets without calling API")
    ap.add_argument("--pilot-sheet", default=None, help="Optional custom contact sheet path for --shots")
    args = ap.parse_args()

    if args.sheets_only:
        build_contact_sheet([f"S{i:02d}" for i in range(1, 9)], os.path.join(SHEETS_DIR, "kf_sheet_S01_S08.png"), "V2 Photoreal Keyframes Audit — S01 to S08 (Opus vs Nano Banana 2.1)")
        build_contact_sheet([f"S{i:02d}" for i in range(9, 17)], os.path.join(SHEETS_DIR, "kf_sheet_S09_S16.png"), "V2 Photoreal Keyframes Audit — S09 to S16 (Opus vs Nano Banana 2.1)")
        return

    jobs = []
    if args.targets:
        for t in args.targets:
            sid, kind = t.split("_", 1)
            jobs.append((sid.upper(), kind.lower()))
    else:
        sids = [s.upper() for s in args.shots] if args.shots else [s["id"] for s in SHOTS]
        for sid in sids:
            jobs.append((sid, "first"))
            jobs.append((sid, "last"))

    first_jobs = [j for j in jobs if j[1] == "first"]
    last_jobs = [j for j in jobs if j[1] != "first"]

    results = []
    for pass_name, pass_jobs in [("PASS 1 (FIRST KEYFRAMES)", first_jobs), ("PASS 2 (START-ANCHORED LAST KEYFRAMES)", last_jobs)]:
        if not pass_jobs:
            continue
        print(f"\n--- {pass_name}: {len(pass_jobs)} job(s), concurrency={args.concurrency}, aspect_mode={args.aspect_mode}, size={args.image_size} ---")
        with ThreadPoolExecutor(max_workers=args.concurrency) as ex:
            futs = {
                ex.submit(
                    generate_one_keyframe,
                    sid,
                    kind,
                    args.aspect_mode,
                    args.image_size,
                    args.overwrite,
                    3,
                    args.extra_note,
                ): (sid, kind)
                for sid, kind in pass_jobs
            }
            for fut in as_completed(futs):
                results.append(fut.result())

    ok = sum(1 for r in results if r["status"] in ("SUCCESS", "SKIPPED"))
    fail = sum(1 for r in results if r["status"] == "FAILED")
    print(f"\n=== STAGE A SUMMARY: {ok}/{len(results)} OK, {fail} FAILED ===")

    log_path = os.path.join(TRACK_DIR, "keyframes_log.json")
    prev = []
    if os.path.exists(log_path):
        try:
            with open(log_path, "r", encoding="utf-8") as f:
                prev = json.load(f)
        except Exception:
            prev = []
    prev.extend(results)
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(prev, f, indent=2)

    if args.pilot_sheet and args.shots:
        build_contact_sheet([s.upper() for s in args.shots], args.pilot_sheet, f"V2 Pilot Keyframes Audit — {', '.join(args.shots)}")
    elif not args.shots and not args.targets:
        build_contact_sheet([f"S{i:02d}" for i in range(1, 9)], os.path.join(SHEETS_DIR, "kf_sheet_S01_S08.png"), "V2 Photoreal Keyframes Audit — S01 to S08 (Opus vs Nano Banana 2.1)")
        build_contact_sheet([f"S{i:02d}" for i in range(9, 17)], os.path.join(SHEETS_DIR, "kf_sheet_S09_S16.png"), "V2 Photoreal Keyframes Audit — S09 to S16 (Opus vs Nano Banana 2.1)")

    if fail > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
