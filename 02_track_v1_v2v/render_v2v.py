#!/usr/bin/env python3
"""
Track V1: Live-Action Photoreal Video-to-Video Remaster of "The Last Light (마지막 볕)"
Uses Gemini Omni 1.2 Flash (gemini-omni-1.2-flash) + Nano Banana 2.1 Style-Lock Refs
via official google-genai SDK (v1beta Interactions API + Files API).

Battle-tested from S09 Pilots #1 & #2:
- Source video goes FIRST in input_parts, followed by Style-Lock refs strictly for textures.
- Concise V2V restyle prompt ("Restyle the uploaded video... Keep everything else the same.")
  referencing existing figures in the video WITHOUT re-enumerating hero inventories (which prevents
  extra-character hallucination while achieving 1:1 blocking, distance, and timing lock).
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import logging
import mimetypes
import os
import random
import re
import subprocess
import sys
import threading
import time
import urllib.parse
from pathlib import Path
from google import genai
from google.genai import types, errors

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONSTITUTION_DIR = PROJECT_ROOT / "00_constitution"
SLICES_DIR = PROJECT_ROOT / "00_source_slices"
TRACK_DIR = PROJECT_ROOT / "02_track_v1_v2v"
SHOTS_RAW_DIR = TRACK_DIR / "shots_raw"
LOGS_DIR = TRACK_DIR / "logs"
UPLOAD_CACHE_PATH = TRACK_DIR / "upload_cache.json"

DEFAULT_MODEL = "gemini-omni-1.2-flash"
FFPROBE = r"C:\ffmpeg\bin\ffprobe.exe" if os.path.exists(r"C:\ffmpeg\bin\ffprobe.exe") else "ffprobe"

# Canonical §8 schedule (exact 2112 frames = 88.000s @ 24fps)
CANONICAL_SHOTS = [
    {"id": "S01", "name": "Ignition",         "start_f": 1,    "end_f": 144,  "frames": 144, "duration_s": 6},
    {"id": "S02", "name": "Empty_Blade",      "start_f": 145,  "end_f": 288,  "frames": 144, "duration_s": 6},
    {"id": "S03", "name": "Spill",            "start_f": 289,  "end_f": 384,  "frames": 96,  "duration_s": 4},
    {"id": "S04", "name": "Concentration",    "start_f": 385,  "end_f": 504,  "frames": 120, "duration_s": 5},
    {"id": "S05", "name": "Clash",            "start_f": 505,  "end_f": 720,  "frames": 216, "duration_s": 9},
    {"id": "S06", "name": "Smoke_Flare",      "start_f": 721,  "end_f": 840,  "frames": 120, "duration_s": 5},
    {"id": "S07", "name": "First_Proof",      "start_f": 841,  "end_f": 960,  "frames": 120, "duration_s": 5},
    {"id": "S08", "name": "Threshold",        "start_f": 961,  "end_f": 1056, "frames": 96,  "duration_s": 4},
    {"id": "S09", "name": "Demon_King",       "start_f": 1057, "end_f": 1200, "frames": 144, "duration_s": 6},
    {"id": "S10", "name": "Fingers",          "start_f": 1201, "end_f": 1320, "frames": 120, "duration_s": 5},
    {"id": "S11", "name": "Stillness_Touch",  "start_f": 1321, "end_f": 1512, "frames": 192, "duration_s": 8},
    {"id": "S12", "name": "Reaction",         "start_f": 1513, "end_f": 1608, "frames": 96,  "duration_s": 4},
    {"id": "S13", "name": "Half_Sun",         "start_f": 1609, "end_f": 1728, "frames": 120, "duration_s": 5},
    {"id": "S14", "name": "Relay",            "start_f": 1729, "end_f": 1872, "frames": 144, "duration_s": 6},
    {"id": "S15", "name": "Decision",         "start_f": 1873, "end_f": 1968, "frames": 96,  "duration_s": 4},
    {"id": "S16", "name": "Aftermath",        "start_f": 1969, "end_f": 2112, "frames": 144, "duration_s": 6},
]

REF_CATALOG = {
    "fortress": ("ref_velkra_lanternhold.png", "dark basalt 24-rib onion fortress masonry and salt-plain dusk textures"),
    "heroes":   ("ref_heroes_party.png",       "weathered linen, worn wool cloaks, cream/gold plate, hammered bronze shield, and glass lens textures"),
    "seluan":   ("ref_demon_king_seluan.png",  "slate-scale bell cloak, six iron collar ribs, hexagonal violet flame-cage head, and twisted staff textures"),
    "army":     ("ref_golem_faded_army.png",   "angular dark basalt golem boulders, glowing violet chain heart, and charcoal violet-cracked horde textures"),
}

# Concise, strict V2V restyle notes (never re-enumerate characters so exact count & blocking lock 1:1)
SHOT_SPECS = {
    "S01": {
        "refs": ["fortress"],
        "focus": (
            "Upgrade the distant 24-rib onion basalt fortress, pale cracked salt plain, atmospheric lavender-peach dusk sky, "
            "descending violet rib seams, bursting dark salt-crows, hexagonal violet gate fire at the end, and tiny distant army blocks into real 65mm telephoto cinema footage. "
            "No burning eye, no single black spike, no gothic cathedral spires."
        ),
    },
    "S02": {
        "refs": ["heroes"],
        "focus": (
            "Upgrade the four existing backlit hooded/helmed figures, matte-grey crystal sword (tiny faint gold glint at tip only, NO pure white-gold), "
            "cracked salt plain, rising rows of hammered bronze convex mirror shields flashing warm gold, and east-leaning banners into real 65mm dusk cinematography during the exact upward crane move."
        ),
    },
    "S03": {
        "refs": ["army", "fortress"],
        "focus": (
            "Upgrade the curving canyon rim, flooding charcoal-skinned horde with violet cracks, five rising 18m angular basalt-boulder golems with glowing violet chain hearts, "
            "dusty amber dusk haze, and colossal dark basalt fortress drum on the right into real 65mm telephoto live-action footage."
        ),
    },
    "S04": {
        "refs": ["army"],
        "focus": (
            "Upgrade the twelve foreground concave hammered-bronze mirror dishes on the rocky cliff, the twelve converging golden sunbeams sweeping right-to-left across the dark horde, "
            "white salt-powder bursts, straight black scorched corridor, and east-leaning brown smoke into real 65mm live-action footage."
        ),
    },
    "S05": {
        "refs": ["army"],
        "focus": (
            "Upgrade this high aerial crane orbit over the salt-plain battlefield into real 65mm cinematography: cream-and-bronze infantry blocks on the left, "
            "dark violet-cracked horde on the right split by the black scorched corridor, translucent dust erupting where lines collide, "
            "northern cavalry flank charge, and two striding 18m basalt golems casting long eastern shadows."
        ),
    },
    "S06": {
        "refs": [],
        "focus": (
            "Upgrade this backward-tracking shot of ONLY the exact four existing running hooded/helmed heroes along the charred black corridor into real 65mm live-action footage. "
            "CRITICAL: EVERY hero's head and face MUST remain 100% concealed inside dark-shadowed deep cowl hoods, square bronze full-helm, or opaque veil—ZERO visible faces, ZERO eyes, ZERO skin, ZERO beards, ZERO hair anywhere! "
            "Weathered cream/gold armour with red half-cape blowing east, bronze box-helm and convex mirror shield, saffron robe/veil with vertical glass ring lens, moss hood with bow; "
            "sword glows warm gold along less than half its length (never white-gold); towering dark brown smoke column swallows the low sun behind them, "
            "and the archer's flare bursting inside the brown smoke MUST be a crisp COLD WHITE star-shaped flare (#F4F1FF) illuminating the dark smoke from within (NOT an orange fireball)."
        ),
    },
    "S07": {
        "refs": ["army", "heroes", "fortress"],
        "focus": (
            "Upgrade this low ground-level clash into real 65mm live-action footage: the colossal 18m angular basalt-boulder golem with violet chain heart slamming its fist and rearing up, "
            "the lower-right shield bearer reflecting a dazzling golden sunbeam across frame into its chained heart, links superheating white-hot and snapping as heavy basalt boulders burst outward, "
            "with the colossal ribbed basalt fortress behind during the exact whip tilt-up."
        ),
    },
    "S08": {
        "refs": ["fortress"],
        "focus": (
            "Upgrade this 18mm tracking shot and upward crane reveal into real 65mm live-action footage: keep ONLY the exact four walking hooded/helmed figures from the input video "
            "(strictly 4 figures total, ONLY ONE circular glass ring lens—NEVER add a fifth figure or second ring lens!). "
            "Upgrade drifting brown smoke, scattered dark basalt golem rubble, pale hexagonal-paved plaza, warm golden sunset returning on the sword (partial gold only, never white-gold), "
            "and the colossal 440m 24-rib onion basalt fortress with interior needle towers and hexagonal top lantern cage. No gothic spires, no burning eye, no dark bar ghosts."
        ),
    },
    "S09": {
        "refs": ["fortress", "seluan"],
        "focus": (
            "Upgrade this over-the-shoulder plaza shot into real 65mm live-action footage: keep ONLY the exact four existing foreground figures standing in their exact positions and original costume colours throughout the entire shot "
            "(NEVER add a fifth figure and NEVER erase or replace any foreground hero!). "
            "Preserve the violet gate flame sucking inward, the rolling violet fire surging across the distant stone bridge, condensing into the dark 7.2m slate-scaled giant Seluan far away at the bridge entrance right where he appears in the input video, and the hexagonal gate reigniting violet behind him."
        ),
    },
    "S10": {
        "refs": ["seluan"],
        "focus": (
            "Upgrade this strictly locked top-down aerial shot of the pale hexagonal-paved salt-stone plaza into real photographic 65mm footage: "
            "preserve the exact stark two-tone lighting—horizontal warm golden sunlight band on the left with four razor-sharp pitch-black shadow fingers creeping rightward toward the dark bell-cloaked giant on the right (leaving a clear gap, NOT touching yet), "
            "and the violet firelit band running east across the stone bridge. Keep camera 100% locked top-down."
        ),
    },
    "S11": {
        "refs": ["seluan", "fortress"],
        "focus": (
            "Upgrade this completely locked high side-angle standoff into real 65mm live-action footage: the four tiny heroes on the far LEFT, colossal 7.2m bell-cloaked giant Seluan with hexagonal violet flame-cage head on the far RIGHT, "
            "horizontal warm golden sunlight band across the weathered hexagonal plaza with four razor-black shadow fingers slowly creeping right. "
            "Preserve the utter stillness, subtle synchronized violet flame breathing, intermittent violet arc ward flicker, slow rising ring lens, and the EXACT final-frame shadow-tip contact with the cloak hem."
        ),
    },
    "S12": {
        "refs": ["seluan"],
        "focus": (
            "Upgrade this high reverse angle from behind Seluan's hexagonal iron-cage flaming head and slate-scaled shoulders looking west down the hexagonal plaza into real 65mm live-action footage: "
            "preserve the crisp violet pulse racing back along the black shadow fingers to the four tiny distant heroes, the red half-cape flashing grey, Seluan slowly lifting his right arm, "
            "the grey desaturated stone strip starting along the flagstones, and the distant scorched plain and armies freezing."
        ),
    },
    "S13": {
        "refs": ["heroes"],
        "focus": (
            "Upgrade this locked 180mm ground-level telephoto shot into real 65mm cinema footage: keep ONLY the exact four pure-black backlit silhouettes standing against the huge half-sunk glowing orange sun disc sitting between the tall tower shield on the left and the raised sword "
            "(blade glowing warm gold along ~75% of its length, matte-grey hilt, NO pure white-gold yet), realistic desert heat shimmer across distant frozen armies, and the grey desaturated strip creeping along the bottom flagstones."
        ),
    },
    "S14": {
        "refs": [],
        "focus": (
            "Upgrade this medium-wide dusk relay shot on the deep indigo-violet hexagonal plaza into real 65mm live-action footage. "
            "CRITICAL: keep ONLY the exact FOUR existing figures from the input video in their exact left-to-right positions and poses (NEVER add extra figures and NEVER swap weapons!): "
            "far left small hooded archer standing, center-left hooded swordswoman raising her crystal sword upward, center tall veiled saffron figure tilting the large circular glass ring lens, right kneeling bronze box-helmed knight planting his convex bronze mirror shield in the stone. "
            "Preserve the golden shaft of last sunlight bouncing from the planted shield into the tilted ring lens, scorching a smoking line across the flagstones, climbing along the swordswoman's raised blade, "
            "and blooming into radiant pure white-gold (#FFF3D6) ONLY at the exact climax moment from the input video. ZERO visible faces or hair."
        ),
    },
    "S15": {
        "refs": ["seluan", "fortress"],
        "focus": (
            "Upgrade this explosive low wide shot beside the colossal basalt fortress gate into real 65mm live-action footage: preserve exact positions and split-second timing—arrow cutting the hanging lantern censer chain, "
            "censer dropping and shattering the violet ward, hooded swordswoman dashing across leaving glowing golden footprints and three golden afterimages, striking the giant's staff with her pure white-gold blade right at sunset in a blinding white-gold vs violet flash and dust shockwave, "
            "guttering violet flames, and exact fade to black."
        ),
    },
    "S16": {
        "refs": ["fortress"],
        "focus": (
            "Quiet, solemn, restrained 80mm telephoto post-sunset twilight shot (4.6 minutes after sunset) fading up smoothly from black onto the completely intact 440m 24-rib dark basalt onion fortress standing over the darkened salt plain with two vast silent frozen armies and the straight black scorched corridor facing the threshold. "
            "Strictly preserve the sharp horizontal sunlight cutoff at z=258m from the input video: the lower two-thirds of the basalt fortress sit in deep cold indigo dusk shadow, while ONLY the uppermost curving stone ribs catch pale last golden sunlight. "
            "A narrow, crisp luminous golden light crack races cleanly upward along the stone from the dark western gate, flares three times brighter strictly as a thin radiant golden line as it crosses into the pale-gold sunlit upper band, and reaches the hexagonal lantern cage at the summit. "
            "CRITICAL: ONLY the violet flame contained inside the small hexagonal summit lantern cage flickers and thrashes erratically—STRICTLY NO explosion, NO fireball, NO mushroom plume, NO smoke cloud, NO erupting debris, NO collapsing stone! "
            "The fortress remains utterly intact, quiet, and ambiguous as the image fades cleanly to #000000 black at the end before revealing whether the flame goes out. No burning eye, no gothic spires."
        ),
    },
}

MANDATORY_PRESERVATION = (
    "Keep everything else the same: strictly preserve the exact figure count, positions, scale, distances, costumes, silhouettes, blocking, camera movement, lighting timing, shadow directions, and 2.39:1 widescreen framing from the input video—never add, remove, or swap any figure. "
    "No visible faces, no hair, no subtitles, no text overlays, no artificial lens-flare streaks, single continuous shot with no extra scene cuts."
)

_cache_lock = threading.Lock()


def get_client(timeout_s=900):
    return genai.Client(
        http_options=types.HttpOptions(
            api_version="v1beta",
            timeout=timeout_s * 1000,
            retry_options=types.HttpRetryOptions(attempts=1),
        )
    )


def strip_query_params(url):
    if not url:
        return ""
    parsed = urllib.parse.urlparse(url)
    return urllib.parse.urlunparse(parsed._replace(query=""))


def normalize_file_uri(uri):
    if not uri:
        return None
    m = re.search(r"files/([a-zA-Z0-9]+)", uri)
    if m:
        return f"https://generativelanguage.googleapis.com/files/{m.group(1)}"
    return strip_query_params(uri)


def sanitize_error(err):
    s = str(err)
    key = os.environ.get("GEMINI_API_KEY", "")
    if key and len(key) >= 8:
        s = s.replace(key, "[REDACTED_KEY]")
    s = re.sub(r"AIza[0-9A-Za-z_\-]{30,}", "[REDACTED_KEY]", s)
    s = re.sub(r"([?&](?:key|api_key|access_token)=)[^&\s\"'<>()]+", r"\1[REDACTED]", s)
    return s[:600]


def load_upload_cache():
    if UPLOAD_CACHE_PATH.exists():
        try:
            return json.loads(UPLOAD_CACHE_PATH.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_upload_cache(cache):
    UPLOAD_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = UPLOAD_CACHE_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(cache, indent=2), encoding="utf-8")
    tmp.replace(UPLOAD_CACHE_PATH)


def detect_mime(path: Path):
    ext = path.suffix.lower()
    mapping = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".mp4": "video/mp4"}
    if ext in mapping:
        return mapping[ext]
    mt, _ = mimetypes.guess_type(str(path))
    return mt or "application/octet-stream"


def upload_and_wait_active(path: Path, client: genai.Client):
    """Thread-safe cached Files API upload + ACTIVE poll."""
    path = Path(path).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Missing input asset: {path}")

    stat = path.stat()
    cache_key = f"{str(path)}::{stat.st_size}::{int(stat.st_mtime)}"

    with _cache_lock:
        cache = load_upload_cache()
        entry = cache.get(cache_key)

    if entry:
        try:
            fobj = client.files.get(name=entry["name"])
            state = fobj.state.name if hasattr(fobj.state, "name") else str(fobj.state)
            if state == "ACTIVE":
                return entry["uri"], entry["mime_type"]
        except Exception:
            pass

    with _cache_lock:
        cache = load_upload_cache()
        entry = cache.get(cache_key)
        if entry:
            try:
                fobj = client.files.get(name=entry["name"])
                state = fobj.state.name if hasattr(fobj.state, "name") else str(fobj.state)
                if state == "ACTIVE":
                    return entry["uri"], entry["mime_type"]
            except Exception:
                pass

        mime = detect_mime(path)
        print(f"  [Upload] {path.name} ({stat.st_size / 1024:.1f} KB, {mime})...")
        fobj = None
        for up_attempt in range(1, 9):
            try:
                fobj = client.files.upload(
                    file=str(path),
                    config=types.UploadFileConfig(display_name=path.name, mime_type=mime),
                )
                break
            except Exception as ue:
                uclean = sanitize_error(ue)
                is_429 = ("429" in uclean or "RESOURCE_EXHAUSTED" in uclean or "503" in uclean or "500" in uclean)
                if is_429 and up_attempt < 8:
                    wait_s = min(45 * up_attempt + random.uniform(5, 15), 180)
                    print(f"  [Upload] Rate-limit/transient error on {path.name} (attempt {up_attempt}/8): {uclean[:180]}. Waiting {wait_s:.1f}s...")
                    time.sleep(wait_s)
                    continue
                raise
        fname = fobj.name

        interval = 2.0
        t0 = time.time()
        while True:
            cur = client.files.get(name=fname)
            state = cur.state.name if hasattr(cur.state, "name") else str(cur.state)
            if state == "ACTIVE":
                uri = normalize_file_uri(cur.uri)
                ret_mime = cur.mime_type or mime
                cache[cache_key] = {"name": fname, "uri": uri, "mime_type": ret_mime, "ts": time.time()}
                save_upload_cache(cache)
                print(f"  [Upload] ACTIVE: {path.name} -> {uri}")
                return uri, ret_mime
            if state == "FAILED":
                raise RuntimeError(f"Files API FAILED for {path.name}: {getattr(cur, 'error', None)}")
            if time.time() - t0 > 300:
                raise TimeoutError(f"Timeout waiting for ACTIVE on {path.name}")
            time.sleep(interval)
            interval = min(interval * 1.25, 10.0)


def probe_video(path: Path):
    cmd = [
        FFPROBE, "-v", "error", "-count_frames",
        "-show_entries", "format=duration,size:stream=codec_type,width,height,r_frame_rate,nb_read_frames",
        "-of", "json", str(path),
    ]
    out = subprocess.check_output(cmd, text=True)
    info = json.loads(out)
    v = [s for s in info.get("streams", []) if s.get("codec_type") == "video"][0]
    return {
        "duration_s": round(float(info["format"]["duration"]), 4),
        "size_bytes": int(info["format"]["size"]),
        "width": int(v["width"]),
        "height": int(v["height"]),
        "fps": v["r_frame_rate"],
        "frames": int(v.get("nb_read_frames", 0)),
    }


def load_manifest_overrides():
    manifest_path = CONSTITUTION_DIR / "shots_manifest.json"
    overrides = {}
    if not manifest_path.exists():
        return overrides
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        shots_list = data if isinstance(data, list) else data.get("shots", [])
        for item in shots_list:
            sid = item.get("id") or item.get("shot_id")
            if sid:
                overrides[sid] = item
    except Exception as e:
        print(f"Warning: could not parse shots_manifest.json ({e}), using canonical defaults.")
    return overrides


def build_prompt_and_inputs(shot, mode, client, manifest_item=None):
    sid = shot["id"]
    spec = SHOT_SPECS[sid]
    refs_dir = CONSTITUTION_DIR / "refs"
    ref_keys = spec["refs"]

    input_parts = []
    ordinals = ["first", "second", "third", "fourth"]

    if mode == "v2v":
        clip_path = None
        if manifest_item:
            for k in ("source_clip_path", "clip_path", "source_clip", "clip"):
                val = manifest_item.get(k)
                if val and Path(val).exists():
                    clip_path = Path(val)
                    break
        if clip_path is None:
            clip_path = SLICES_DIR / "clips" / f"{sid}.mp4"

        vid_uri, vid_mime = upload_and_wait_active(clip_path, client)
        input_parts.append({"type": "video", "uri": vid_uri, "mime_type": vid_mime})

        ref_clauses = []
        for idx, rk in enumerate(ref_keys):
            fname, desc = REF_CATALOG[rk]
            rpath = refs_dir / fname
            if not rpath.exists():
                raise FileNotFoundError(f"Missing Style-Lock ref: {rpath}")
            uri, mime = upload_and_wait_active(rpath, client)
            input_parts.append({"type": "image", "uri": uri, "mime_type": mime})
            if len(ref_keys) == 1:
                ref_clauses.append(f"the uploaded reference image strictly for {desc}")
            else:
                ref_clauses.append(f"the {ordinals[idx]} reference image strictly for {desc}")

        if len(ref_keys) == 0:
            ref_binding = ""
        elif len(ref_keys) == 1:
            ref_binding = f"Use {ref_clauses[0]} only—never copy the reference image's camera framing, character count, or subject size."
        else:
            ref_binding = (
                "Use " + ", ".join(ref_clauses[:-1]) + ", and " + ref_clauses[-1]
                + " only—never copy any reference image's framing, character count, or subject size."
            )

        prompt = (
            f"Restyle the uploaded video into theatrical 65mm anamorphic live-action photorealism (Denis Villeneuve Dune and Roger Deakins dusk cinematography), "
            f"turning the CG surfaces into tangible weathered basalt rock, hammered bronze, worn wool and linen, cracked salt flats, volumetric dust/smoke, and real firelight with subtle 65mm grain. "
            f"{ref_binding} "
            f"{spec['focus']} "
            f"{MANDATORY_PRESERVATION}"
        )
        input_parts.append({"type": "text", "text": prompt})
        return input_parts, prompt

    elif mode == "i2v_direct":
        frames_dir = SLICES_DIR / "frames"
        first_p = frames_dir / f"{sid}_first.png"
        last_p = frames_dir / f"{sid}_last.png"
        f1_uri, f1_mime = upload_and_wait_active(first_p, client)
        f2_uri, f2_mime = upload_and_wait_active(last_p, client)
        input_parts.append({"type": "image", "uri": f1_uri, "mime_type": f1_mime})
        input_parts.append({"type": "image", "uri": f2_uri, "mime_type": f2_mime})

        ref_clauses = []
        for idx, rk in enumerate(ref_keys):
            fname, desc = REF_CATALOG[rk]
            rpath = refs_dir / fname
            uri, mime = upload_and_wait_active(rpath, client)
            input_parts.append({"type": "image", "uri": uri, "mime_type": mime})
            ref_clauses.append(f"image #{idx + 3} strictly for {desc}")

        prompt = (
            f"Generate theatrical 65mm anamorphic live-action photorealistic footage smoothly transitioning from the first image (starting frame) to the second image (final frame), "
            f"elevating the CG draft into Denis Villeneuve Dune / Roger Deakins live-action realism. "
            f"Use {', '.join(ref_clauses)}. {spec['focus']} "
            f"Use the first image as the starting frame and the second image as the final frame. "
            f"{MANDATORY_PRESERVATION}"
        )
        input_parts.append({"type": "text", "text": prompt})
        return input_parts, prompt

    else:
        raise ValueError(f"Unsupported mode: {mode}")


def render_single_shot(shot, mode="v2v", resolution="1080p", force=False, max_retries=8, timeout_s=900, manifest_item=None):
    sid = shot["id"]
    duration_s = shot["duration_s"]
    out_path = SHOTS_RAW_DIR / f"{sid}.mp4"
    meta_path = LOGS_DIR / f"{sid}_meta.json"
    SHOTS_RAW_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    if out_path.exists() and out_path.stat().st_size > 100_000 and not force:
        info = probe_video(out_path)
        print(f"[{sid}] CACHED: {out_path.name} ({info['width']}x{info['height']}, {info['duration_s']}s, {info['frames']}f)")
        return {"id": sid, "status": "CACHED", "path": str(out_path), "probe": info}

    client = get_client(timeout_s=timeout_s)
    t_start = time.time()
    print(f"\n[{sid}] Starting {mode.upper()} render ({duration_s}s @ {resolution})...")

    try:
        input_parts, prompt_text = build_prompt_and_inputs(shot, mode, client, manifest_item)
    except Exception as e:
        clean = sanitize_error(e)
        print(f"[{sid}] FAILED during input upload: {clean}", file=sys.stderr)
        return {"id": sid, "status": "FAILED", "error": clean}

    response_format = {
        "type": "video",
        "delivery": "uri",
        "aspect_ratio": "16:9",
        "duration": f"{duration_s}s",
        "resolution": resolution,
    }

    last_err = None
    for attempt in range(1, max_retries + 1):
        try:
            t_req = time.time()
            print(f"[{sid}] Calling Omni 1.2 Flash (attempt {attempt}/{max_retries}, inputs={len(input_parts)}, timeout={timeout_s}s)...", flush=True)
            interaction = client.interactions.create(
                model=DEFAULT_MODEL,
                input=input_parts,
                response_format=response_format,
                api_version="v1beta",
                timeout=float(timeout_s),
            )
            gen_elapsed = round(time.time() - t_req, 2)

            usage_dict = None
            if getattr(interaction, "usage", None) is not None:
                try:
                    usage_dict = json.loads(interaction.usage.model_dump_json())
                except Exception:
                    usage_dict = str(interaction.usage)

            output_video = getattr(interaction, "output_video", None)
            if not output_video or not getattr(output_video, "uri", None):
                diag = {
                    "id": sid,
                    "mode": mode,
                    "interaction_id": getattr(interaction, "id", None),
                    "status": getattr(interaction, "status", None),
                    "usage": usage_dict,
                    "gen_elapsed_s": gen_elapsed,
                    "steps_count": len(getattr(interaction, "steps", []) or []),
                    "regional_block_suspected": (mode == "v2v"),
                }
                meta_path.write_text(json.dumps(diag, indent=2), encoding="utf-8")
                err_msg = (
                    f"[REGIONAL_BLOCK_OR_EMPTY_OUTPUT] {sid}: No output_video returned "
                    f"(elapsed={gen_elapsed}s, interaction={diag['interaction_id']}, usage={usage_dict})"
                )
                print(err_msg, file=sys.stderr)
                return {"id": sid, "status": "EMPTY_OUTPUT", "error": err_msg, "diag": diag}

            video_uri = output_video.uri
            print(f"[{sid}] Generated in {gen_elapsed}s (id={interaction.id}). Downloading...")

            dl_bytes = client.files.download(file=video_uri)
            tmp_path = out_path.with_suffix(".mp4.tmp")
            tmp_path.write_bytes(dl_bytes)
            tmp_path.replace(out_path)

            probe_info = probe_video(out_path)
            total_elapsed = round(time.time() - t_start, 2)
            meta = {
                "id": sid,
                "mode": mode,
                "model": DEFAULT_MODEL,
                "target_duration_s": duration_s,
                "target_frames": shot["frames"],
                "resolution_req": resolution,
                "interaction_id": interaction.id,
                "gen_elapsed_s": gen_elapsed,
                "total_elapsed_s": total_elapsed,
                "usage": usage_dict,
                "prompt": prompt_text,
                "probe": probe_info,
            }
            meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            print(
                f"[{sid}] SUCCESS: {out_path.name} "
                f"({probe_info['width']}x{probe_info['height']}, {probe_info['duration_s']}s, {probe_info['frames']}f, {total_elapsed}s)"
            )
            return {"id": sid, "status": "SUCCESS", "path": str(out_path), "probe": probe_info, "elapsed_s": total_elapsed}

        except errors.APIError as e:
            code = getattr(e, "code", None)
            clean = sanitize_error(e)
            last_err = clean
            is_rate = (code == 429) or ("429" in clean or "RESOURCE_EXHAUSTED" in clean)
            retryable = is_rate or (code in (500, 502, 503, 504)) or ("503" in clean or "500" in clean)
            if retryable and attempt < max_retries:
                wait_s = min((60 * attempt if is_rate else 15 * (2 ** (attempt - 1))) + random.uniform(3, 12), 210)
                print(f"[{sid}] Transient API error (attempt {attempt}/{max_retries}, code={code}): {clean[:200]}. Retrying in {wait_s:.1f}s...")
                time.sleep(wait_s)
                continue
            print(f"[{sid}] FAILED APIError (attempt {attempt}): {clean}", file=sys.stderr)
            return {"id": sid, "status": "FAILED", "error": clean}

        except Exception as e:
            clean = sanitize_error(e)
            last_err = clean
            if "requests per day" in clean.lower() or "monthly spending cap" in clean.lower():
                print(f"[{sid}] HARD_QUOTA_OR_SPEND_CAP: {clean}", file=sys.stderr)
                return {"id": sid, "status": "FAILED", "error": clean}
            if attempt < max_retries:
                wait_s = min(10 * (2 ** (attempt - 1)) + random.uniform(1, 4), 90)
                print(f"[{sid}] Transient error (attempt {attempt}/{max_retries}): {clean}. Retrying in {wait_s:.1f}s...")
                time.sleep(wait_s)
                continue
            print(f"[{sid}] FAILED Exception: {clean}", file=sys.stderr)
            return {"id": sid, "status": "FAILED", "error": clean}

    return {"id": sid, "status": "FAILED", "error": last_err}


def main():
    ap = argparse.ArgumentParser(description="Render V1 Live-Action Photoreal V2V Remaster of The Last Light")
    ap.add_argument("--pilot", action="store_true", help="Run mandatory 1-shot pilot test on S09")
    ap.add_argument("--all", action="store_true", help="Render all 16 shots S01..S16")
    ap.add_argument("--shots", nargs="+", help="Specific shot IDs to render (e.g., S01 S09)")
    ap.add_argument("--mode", choices=["v2v", "i2v_direct"], default="v2v", help="v2v (primary) or i2v_direct (regional contingency)")
    ap.add_argument("--resolution", default="1080p", choices=["360p", "720p", "1080p", "4k"])
    ap.add_argument("--concurrency", type=int, default=3, help="Parallel worker threads (default: 3)")
    ap.add_argument("--force", action="store_true", help="Force re-render even if cached raw clip exists")
    ap.add_argument("--timeout", type=int, default=900, help="Per-request HTTP timeout in seconds")
    args = ap.parse_args()

    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set.", file=sys.stderr)
        sys.exit(1)

    if args.pilot:
        target_ids = ["S09"]
    elif args.shots:
        target_ids = [s.upper() for s in args.shots]
    elif args.all:
        target_ids = [s["id"] for s in CANONICAL_SHOTS]
    else:
        ap.print_help()
        sys.exit(1)

    shot_map = {s["id"]: s for s in CANONICAL_SHOTS}
    selected = [shot_map[sid] for sid in target_ids if sid in shot_map]
    if not selected:
        print(f"Error: no valid shots in {target_ids}", file=sys.stderr)
        sys.exit(1)

    manifest_overrides = load_manifest_overrides()

    print(f"=== Track V1 ({args.mode.upper()}) | Shots: {[s['id'] for s in selected]} | Res: {args.resolution} | Concurrency: {args.concurrency} ===")
    client = get_client(timeout_s=args.timeout)
    needed_ref_keys = sorted({rk for s in selected for rk in SHOT_SPECS[s["id"]]["refs"]})
    refs_dir = CONSTITUTION_DIR / "refs"
    for rk in needed_ref_keys:
        fname, _ = REF_CATALOG[rk]
        rpath = refs_dir / fname
        upload_and_wait_active(rpath, client)

    results = []
    if len(selected) == 1 or args.concurrency <= 1:
        for s in selected:
            results.append(
                render_single_shot(
                    s, mode=args.mode, resolution=args.resolution,
                    force=args.force, timeout_s=args.timeout,
                    manifest_item=manifest_overrides.get(s["id"]),
                )
            )
    else:
        with ThreadPoolExecutor(max_workers=args.concurrency) as ex:
            futs = {
                ex.submit(
                    render_single_shot,
                    s, args.mode, args.resolution, args.force, 8, args.timeout,
                    manifest_overrides.get(s["id"]),
                ): s["id"]
                for s in selected
            }
            for fut in as_completed(futs):
                results.append(fut.result())

    results.sort(key=lambda r: r["id"])
    print("\n================ RENDER SUMMARY ================")
    ok = sum(1 for r in results if r["status"] in ("SUCCESS", "CACHED"))
    empty = sum(1 for r in results if r["status"] == "EMPTY_OUTPUT")
    fail = sum(1 for r in results if r["status"] == "FAILED")
    for r in results:
        extra = f" -> {r['probe']['duration_s']}s / {r['probe']['frames']}f" if "probe" in r else f" -> {r.get('error', '')}"
        print(f"  {r['id']}: {r['status']}{extra}")
    print(f"Total: {len(results)} | OK: {ok} | EmptyOutput: {empty} | Failed: {fail}")
    print("================================================")

    if empty > 0:
        sys.exit(2)
    if fail > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
