#!/usr/bin/env python3
"""
Stage B: Two-Frame Live-Action I2V Rendering (gemini-omni-1.2-flash, v1beta, 1080p).
Uploads normalized 1920x1080 RGB PNG Start/End keyframes via Files API (with URI cache),
calls client.interactions.create(..., api_version='v1beta', timeout=900_000) with
natural-language media binding (no deprecated tags) and exact §8 shot durations (4s-9s),
downloads clips, and immediately creates 4-frame QA inspection strips for visual review.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
from PIL import Image, ImageDraw, ImageFont
from google import genai
from google.genai import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shot_specs import OMNI_GUARDRAIL, SHOTS, SHOTS_BY_ID, TRACK_DIR

MODEL_VIDEO = "gemini-omni-1.2-flash"
FFMPEG = r"C:\ffmpeg\bin\ffmpeg.exe" if os.path.exists(r"C:\ffmpeg\bin\ffmpeg.exe") else "ffmpeg"
FFPROBE = r"C:\ffmpeg\bin\ffprobe.exe" if os.path.exists(r"C:\ffmpeg\bin\ffprobe.exe") else "ffprobe"

LIVE_DIR = os.path.join(TRACK_DIR, "keyframes_live")
CLIPS_RAW_DIR = os.path.join(TRACK_DIR, "clips_raw")
STRIPS_DIR = os.path.join(TRACK_DIR, "strips")
UPLOAD_CACHE_PATH = os.path.join(TRACK_DIR, "upload_cache.json")

_cache_lock = threading.Lock()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True)


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def normalize_file_uri(uri: str) -> str:
    m = re.search(r"files/([a-zA-Z0-9]+)", uri or "")
    if m:
        return f"https://generativelanguage.googleapis.com/files/{m.group(1)}"
    return uri


def load_cache() -> dict:
    if os.path.exists(UPLOAD_CACHE_PATH):
        try:
            with open(UPLOAD_CACHE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_cache(cache: dict):
    with open(UPLOAD_CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2)


def upload_and_wait_png(client: genai.Client, path: str, max_upload_retries: int = 6) -> tuple[str, str]:
    """Uploads local PNG via Files API with SHA256 deduplication cache, 429 backoff, and ACTIVE poll."""
    sha = file_sha256(path)
    now = time.time()
    with _cache_lock:
        cache = load_cache()
        entry = cache.get(sha)
        if entry and (now - entry.get("ts", 0)) < 18 * 3600:
            return entry["uri"], entry["mime_type"]

    cfg = types.UploadFileConfig(display_name=os.path.basename(path), mime_type="image/png")
    fobj = None
    for u_attempt in range(1, max_upload_retries + 1):
        try:
            print(f"[UPLOAD] {os.path.basename(path)} (attempt {u_attempt}/{max_upload_retries})...")
            fobj = client.files.upload(file=path, config=cfg)
            break
        except Exception as e:
            emsg = str(e)
            wait_s = 25 * u_attempt if ("429" in emsg or "RESOURCE_EXHAUSTED" in emsg) else 8 * u_attempt
            print(f"[UPLOAD-RETRY] {os.path.basename(path)}: {emsg[:200]} -> sleeping {wait_s}s", file=sys.stderr)
            if u_attempt == max_upload_retries:
                raise
            time.sleep(wait_s)
    fname = fobj.name

    for _ in range(40):
        cur = client.files.get(name=fname)
        st = cur.state.name if hasattr(cur.state, "name") else str(cur.state)
        if st == "ACTIVE":
            uri = normalize_file_uri(cur.uri)
            mime = cur.mime_type or "image/png"
            with _cache_lock:
                cache = load_cache()
                cache[sha] = {"uri": uri, "mime_type": mime, "name": fname, "path": path, "ts": time.time()}
                save_cache(cache)
            return uri, mime
        if st == "FAILED":
            raise RuntimeError(f"Files API failed processing {path}")
        time.sleep(2)
    raise TimeoutError(f"Timed out waiting for ACTIVE file state on {path}")


def probe_video(path: str) -> dict:
    cmd = [
        FFPROBE, "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_type,width,height,r_frame_rate,nb_frames",
        "-of", "json", path,
    ]
    return json.loads(subprocess.check_output(cmd, text=True))


def make_4frame_strip(video_path: str, out_png: str, label: str):
    """Creates a 4-frame temporal inspection strip (5%, 35%, 65%, 95%) for quick visual QA."""
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    info = probe_video(video_path)
    dur = float(info["format"]["duration"])
    fracs = [0.04, 0.35, 0.65, 0.96]
    tw, th, hdr = 480, 270, 28
    strip = Image.new("RGB", (tw * 4, th + hdr), (14, 16, 22))
    d = ImageDraw.Draw(strip)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 14)
    except Exception:
        font = ImageFont.load_default()

    tmp_dir = os.path.join(STRIPS_DIR, "_tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    for i, fr in enumerate(fracs):
        ts = max(0.0, min(dur - 0.05, dur * fr))
        tmp_png = os.path.join(tmp_dir, f"{os.path.basename(video_path)}_{i}.png")
        subprocess.run(
            [FFMPEG, "-y", "-ss", f"{ts:.3f}", "-i", video_path, "-frames:v", "1", tmp_png],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        im = Image.open(tmp_png).convert("RGB").resize((tw, th), Image.LANCZOS)
        os.remove(tmp_png)
        x = i * tw
        d.rectangle([x, 0, x + tw, hdr], fill=(24, 28, 40))
        d.text((x + 8, 5), f"{label} | t={ts:.2f}s / {dur:.2f}s", fill=(245, 226, 178), font=font)
        strip.paste(im, (x, hdr))

    strip.save(out_png, format="PNG")
    print(f"[STRIP] Saved {out_png}")


def render_one_shot(
    shot_id: str,
    resolution: str = "1080p",
    overwrite: bool = False,
    retries: int = 2,
    extra_note: str = "",
) -> dict:
    shot = SHOTS_BY_ID[shot_id]
    os.makedirs(CLIPS_RAW_DIR, exist_ok=True)
    os.makedirs(STRIPS_DIR, exist_ok=True)

    first_png = os.path.join(LIVE_DIR, f"{shot_id}_first_live.png")
    last_png = os.path.join(LIVE_DIR, f"{shot_id}_last_live.png")
    out_mp4 = os.path.join(CLIPS_RAW_DIR, f"{shot_id}_raw.mp4")
    strip_png = os.path.join(STRIPS_DIR, f"{shot_id}_strip.png")

    if not os.path.exists(first_png) or not os.path.exists(last_png):
        raise FileNotFoundError(f"Missing live keyframes for {shot_id}: {first_png} / {last_png}")

    if os.path.exists(out_mp4) and not overwrite:
        print(f"[SKIP] {shot_id}_raw.mp4 already exists.")
        if not os.path.exists(strip_png):
            make_4frame_strip(out_mp4, strip_png, f"{shot_id} ({shot['title']})")
        return {"shot": shot_id, "status": "SKIPPED", "output": out_mp4}

    client = genai.Client(http_options=types.HttpOptions(api_version="v1beta", timeout=900_000))
    f1_uri, f1_mime = upload_and_wait_png(client, first_png)
    f2_uri, f2_mime = upload_and_wait_png(client, last_png)

    prompt_text = f"{shot['i2v_prompt']}\n\n{OMNI_GUARDRAIL}"
    if extra_note:
        prompt_text += f"\n\nADDITIONAL DIRECTION: {extra_note}"

    input_parts = [
        {"type": "image", "uri": f1_uri, "mime_type": f1_mime},
        {"type": "image", "uri": f2_uri, "mime_type": f2_mime},
        {"type": "text", "text": prompt_text},
    ]

    video_config = {
        "type": "video",
        "delivery": "uri",
        "aspect_ratio": "16:9",
        "duration": f"{shot['duration_s']}s",
        "resolution": resolution,
    }

    t0 = time.time()
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            print(f"[I2V] Rendering {shot_id} ({shot['title']}, {shot['duration_s']}s @ {resolution}, attempt {attempt}/{retries})...")
            interaction = client.interactions.create(
                model=MODEL_VIDEO,
                api_version="v1beta",
                input=input_parts,
                response_format=video_config,
            )
            out_vid = getattr(interaction, "output_video", None)
            if not out_vid or not getattr(out_vid, "uri", None):
                raise RuntimeError(f"No output_video returned for {shot_id} (status={getattr(interaction, 'status', '?')})")

            video_bytes = client.files.download(file=out_vid.uri)
            with open(out_mp4, "wb") as f:
                f.write(video_bytes)

            info = probe_video(out_mp4)
            vstream = [s for s in info["streams"] if s["codec_type"] == "video"][0]
            dur = float(info["format"]["duration"])
            dt = time.time() - t0
            print(
                f"[OK] {shot_id} rendered in {dt:.1f}s -> {vstream['width']}x{vstream['height']} "
                f"{vstream['r_frame_rate']}fps dur={dur:.3f}s ({os.path.getsize(out_mp4)//1024} KB)"
            )
            make_4frame_strip(out_mp4, strip_png, f"{shot_id} ({shot['title']})")
            return {
                "shot": shot_id,
                "status": "SUCCESS",
                "output": out_mp4,
                "strip": strip_png,
                "interaction_id": getattr(interaction, "id", None),
                "duration_s": round(dur, 3),
                "resolution": f"{vstream['width']}x{vstream['height']}",
                "fps": vstream["r_frame_rate"],
                "elapsed_s": round(dt, 1),
            }
        except Exception as e:
            last_err = str(e)
            wait_s = 30 * attempt if ("429" in last_err or "RESOURCE_EXHAUSTED" in last_err) else 10 * attempt
            print(f"[ERR] {shot_id} attempt {attempt}: {last_err[:350]} -> waiting {wait_s}s", file=sys.stderr)
            if attempt < retries:
                time.sleep(wait_s)

    return {"shot": shot_id, "status": "FAILED", "error": last_err}


def main():
    ap = argparse.ArgumentParser(description="Stage B: Two-Frame Live-Action I2V via Gemini Omni 1.2 Flash")
    ap.add_argument("--shots", nargs="*", default=None, help="Shot IDs to render (default: all S01..S16)")
    ap.add_argument("--resolution", default="1080p", choices=["720p", "1080p", "4k"])
    ap.add_argument("--concurrency", type=int, default=3, help="Concurrent API jobs (3-4 recommended)")
    ap.add_argument("--overwrite", action="store_true", help="Re-render existing clips")
    ap.add_argument("--extra-note", default="", help="Optional extra direction for re-renders")
    args = ap.parse_args()

    sids = [s.upper() for s in args.shots] if args.shots else [s["id"] for s in SHOTS]
    print(f"Dispatching {len(sids)} I2V shot(s) with concurrency={args.concurrency}, resolution={args.resolution}...")

    results = []
    with ThreadPoolExecutor(max_workers=args.concurrency) as ex:
        futs = {
            ex.submit(render_one_shot, sid, args.resolution, args.overwrite, 5, args.extra_note): sid
            for sid in sids
        }
        for fut in as_completed(futs):
            results.append(fut.result())

    results.sort(key=lambda r: r["shot"])
    ok = sum(1 for r in results if r["status"] in ("SUCCESS", "SKIPPED"))
    fail = sum(1 for r in results if r["status"] == "FAILED")
    print(f"\n=== STAGE B SUMMARY: {ok}/{len(results)} OK, {fail} FAILED ===")

    log_path = os.path.join(TRACK_DIR, "i2v_render_log.json")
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

    if fail > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
