#!/usr/bin/env python3
"""Generates the 4 live-action 65mm anamorphic photoreal Style-Lock Reference Sheets
using gemini-nano-banana-2.1 (v1beta Interactions API), grounded directly on Opus's
extracted Blender v2 draft frames so every silhouette and architectural proportion matches 1:1.
Normalizes all outputs to clean true RGB PNG and builds a 2x2 verification contact sheet.
"""
import argparse
import base64
import concurrent.futures
import io
import os
import shutil
import sys
import time
from pathlib import Path

from google import genai
from google.genai import types
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
FRAMES_DIR = BASE / "00_source_slices" / "frames"
REFS_DIR = BASE / "00_constitution" / "refs"
ARTIFACT_DIR = Path(os.environ["ARTIFACT_DIR"]) if os.environ.get("ARTIFACT_DIR") else None

MODEL = "gemini-nano-banana-2.1"

GLOBAL_PHOTO_STYLE = (
    "Live-action 65mm IMAX anamorphic film production still shot by Roger Deakins for a Denis Villeneuve Dune-scale "
    "theatrical epic. Tactile real-world practical cinematography, authentic aged materials, natural atmospheric perspective, "
    "subtle 65mm film grain, filmic AgX tone mapping, NO artificial horizontal lens-flare streaks, NO text, NO captions, "
    "NO UI labels, NO split-screen collage borders, NO black letterbox bars — full-bleed edge-to-edge 16:9 widescreen "
    "live-action photograph."
)

GLOBAL_NEGATIVES = (
    "STRICTLY FORBIDDEN: visible human faces, exposed facial features, visible eyes, visible hair, text, letters, logos, "
    "watermarks, character-sheet grid boxes, eye-shaped towers, single black spike tower, burning eye on a tower, Sauron, "
    "Barad-dur, gothic cathedral arches or spires, floating castle, crown spires, fairy-tale turrets, ray-burst sun emblems, "
    "Siren-Head creatures, knee-length gorilla arms, spiky Dark Souls armor bosses, glass windows, modern objects, "
    "blue daylight sky, rain, snow, cartoon or glossy plastic CG look."
)

SPECS = {
    "ref_velkra_lanternhold": {
        "title": "Velkra Lanternhold (440m 24-Rib Basalt Onion Fortress)",
        "source_frames": ["S01_last.png", "S08_last.png", "S16_mid.png"],
        "prompt": (
            f"{GLOBAL_PHOTO_STYLE}\n\n"
            "Transform the exact fortress architecture shown in these three draft reference stills into a breathtaking "
            "65mm live-action photographic establishing shot across the pale cracked Grauven salt plain at twilight dusk.\n"
            "ARCHITECTURE (preserve the EXACT silhouette and 24-rib onion-dome geometry from the reference images 1:1):\n"
            "- Centered colossal 440-meter-tall fortress: a massive battered dark volcanic basalt circular drum base (180m radius, "
            "70m tall) pierced by hundreds of tiny narrow vertical violet-lit window slits and 24 massive stone buttresses.\n"
            "- Rising directly from the drum rim: 24 colossal curving carved dark-basalt stone ribs bulging slightly outward and "
            "converging at the crown to form a monumental open ONION-SHAPED STONE RIB CAGE (with visible weathered stone block "
            "voussoir joints, 3 oxidized verdigris bronze horizontal ring bands, draped heavy iron chains between ribs, and faint "
            "inner liquid-violet glowing seams #8A5CFF running down the inside grooves of every rib).\n"
            "- Inside the open stone rib cage: 7 slender dark stone needle towers linked by delicate stone skybridges.\n"
            "- Summit (440m): an octagonal basalt cap supporting a stark hexagonal open-barred lantern cage glowing internally with "
            "violet fire (#9B6BFF), pierced straight through by a thin basalt needle spire.\n"
            "- Base center: a colossal 40m-tall doorless hexagonal-arched western gate completely filled with living violet flame "
            "(#8A5CFF).\n"
            "- Tiny flocks of dark salt-crows lifting off the stone ribs into dusty lavender-to-warm-peach dusk haze (#C9A27E / #E8A15A). "
            "Low western sunset light from behind the camera rakes warm gold along the weathered basalt stone edges.\n"
            f"{GLOBAL_NEGATIVES}"
        ),
    },
    "ref_heroes_party": {
        "title": "The Four Heroes (Ria, Gorvan, Siel, Ine — Zero Faces/Hair)",
        "source_frames": ["S09_first.png", "S06_first.png", "S14_mid.png", "S02_first.png"],
        "prompt": (
            f"{GLOBAL_PHOTO_STYLE}\n\n"
            "Using the exact character costumes, heights, colors, and weapons shown across these four draft reference stills, "
            "create ONE unified 65mm live-action wide-medium production photograph of all four armored heroes standing together "
            "in clear full-body 3/4 view on the pale hexagonal salt-stone Threshold Plaza at golden-hour dusk. Low golden sunset "
            "light (#F2B35B) rakes from the left (west), blowing cloaks to the right (east), with cool subtle violet twilight "
            "bounce (#8A5CFF) on their right-hand edges.\n"
            "EXACT FOUR CHARACTERS FROM LEFT TO RIGHT (preserve exact silhouettes & materials; ZERO visible faces or hair!):\n"
            "1. INE (far left, smallest, 1.62m): weathered moss-green heavy wool cloak and deep fitted hood (#3E5634) over worn "
            "brown leather (#5C4632), face completely shrouded in deep shadow inside hood; holding a practical 1.5m recurve bow "
            "and a quiver of mirror-shard arrows.\n"
            "2. SIEL (center-left, tall and slender, 1.85m): heavy vertically pleated saffron woven linen robe (#D99A2B), high "
            "structured collar, completely opaque pale cream-linen veil (#E9D7B0) covering the entire face with ZERO eyes or "
            "facial features visible, aged brass clasps (#B08D57); holding upright a 2.6m tarnished brass staff topped by a huge "
            "2.2m diameter thin polished-glass circular ring lens catching natural golden dusk refraction.\n"
            "3. RIA TANN (center-right, slender lead warrior, 1.72m): weathered cream-ivory lacquered plate armor (#EDE3CF) with "
            "muted burnished gold trim (#C9A24A) and dark oiled leather (#4A3528); deep cowl hood completely hiding her entire face "
            "in total shadow (NO face, NO hair); enlarged asymmetric left shoulder pauldron draped with a 1.1m deep crimson woven "
            "wool half-cape (#A3322A) blowing to the right; holding the 1.3m crystal-sunglass longsword DAWNEDGE angled up toward "
            "the light, blade mostly matte cool grey (#8D8F94) warming to a subtle golden glow (#F2B35B) ONLY near the tip "
            "(NOT pure white).\n"
            "4. GORVAN (far right, tallest and broadest blocky silhouette, 1.98m): dark teal quilted gambeson (#1F5C5A) with chainmail, "
            "heavy hammered antique bronze pauldrons (#8C6A3A) and a stark SQUARE BOX-STYLE FULL BRONZE HELM with only a narrow "
            "pitch-black horizontal eye slit; holding a massive 2.1m x 1.1m convex hammered-bronze mirror tower shield with beveled "
            "hexagonal rim and subtle verdigris patina.\n"
            "CRITICAL: Every hero's face is 100% hidden (deep hood shadow, opaque veil, or solid bronze box-helm). ZERO visible skin, "
            "eyes, mouths, or loose hair. Real practical movie wardrobe photography.\n"
            f"{GLOBAL_NEGATIVES}"
        ),
    },
    "ref_demon_king_seluan": {
        "title": "Demon King Seluan (7.2m Giant, 6-Rib Collar, Hex Cage Head, Bell Cloak)",
        "source_frames": ["S11_mid.png", "S12_mid.png", "S09_last.png"],
        "prompt": (
            f"{GLOBAL_PHOTO_STYLE}\n\n"
            "Transform the exact giant silhouette of Demon King Seluan shown in these three draft reference stills into an "
            "awe-inspiring 65mm live-action theatrical film still on the pale hexagonal salt-stone Threshold Plaza at twilight dusk. "
            "Camera sits low to convey monumental 7.2-meter scale (4x human height), framing Seluan full-body in commanding 3/4 "
            "front-left stance facing screen-left, with the colossal dark basalt fortress drum and glowing hexagonal violet gate "
            "far behind on the right. Low golden sunset light (#F2B35B) catches his front-left silhouette edge while deep violet "
            "gate firelight (#8A5CFF) illuminates the plaza stones behind him.\n"
            "EXACT DESIGN (match the reference silhouettes 1:1 — monumental architectural craftsmanship, NOT a horror monster):\n"
            "- Proportions: towering 7.2m giant with long 3.2m legs, 2.0m broad armored torso, normal human-proportioned 3.4m arms "
            "whose iron-gauntleted hands end cleanly at mid-thigh (NEVER gorilla/knee-length arms).\n"
            "- Cloak: an immense sweeping bell-shaped mantle widening from 4m shoulders to a 9m trailing hem on the stone pavers, "
            "split vertically down the front below the chest revealing his long armored legs; covered in thousands of small "
            "overlapping dark matte charcoal-slate scales (#2C2A33) whose beveled edges catch faint violet firelight (#7A4BD1).\n"
            "- Collar Cage: six heavy forged dark-iron ribs curving outward at 35 degrees above his shoulders (echoing the fortress's "
            "stone ribs), framing a distinct 0.4m open neck gap.\n"
            "- Head: a stark geometric HEXAGONAL FORGED-IRON LANTERN CAGE (1.4m tall x 1.0m wide) with six dark iron vertical bars "
            "containing a churning, fiercely luminous violet flame (#9B6BFF with bright lavender-white core #E6D6FF) — NO skull, "
            "NO face, NO eyes, NO sirens.\n"
            "- Weapon: right hand gripping a colossal 9-meter twisted dark forged-iron staff planted on the stone; hanging from a "
            "3-meter iron chain near its curved top is a miniature ornate hexagonal iron lantern censer glowing faintly violet.\n"
            f"{GLOBAL_NEGATIVES}"
        ),
    },
    "ref_golem_faded_army": {
        "title": "18m Basalt Cairn Golem & The Faded Horde on Salt Flats",
        "source_frames": ["S07_first.png", "S07_mid.png", "S03_last.png"],
        "prompt": (
            f"{GLOBAL_PHOTO_STYLE}\n\n"
            "Transform the 18-meter basalt boulder golem and the Faded army shown in these three draft reference stills into a "
            "monumental 65mm live-action epic film still on the pale cracked Grauven salt flats at dusty amber-violet dusk.\n"
            "EXACT SUBJECTS (preserve the reference silhouettes and materials 1:1):\n"
            "- CENTER-LEFT (18m Cairn Golem): a towering 18-meter-tall colossus formed from roughly thirty huge, jagged, fractured "
            "dark volcanic basalt boulders (weathered rough rock faces with pale white salt-crust dust resting on its upper "
            "shoulder slabs), bound loosely together around a hollow chest cavity by heavy dark forged-iron chains wrapped tightly "
            "around a blazing VIOLET-FLAME HEART (#8A5CFF with bright lavender-white core #E6D6FF) whose violet light spills out "
            "between the dark floating stone crevices.\n"
            "- FOREGROUND & MIDGROUND (The Faded Horde): ranks of stooped, gaunt 2.1-meter-tall charcoal-skinned humanoids "
            "(#1E1C22 dry ash-charcoal skin with fine glowing violet veins/cracks #7A4BD1 across their shoulders, backs, and limbs, "
            "clad in ragged dark desaturated tatters, faces bowed in shadow with NO detailed human faces, arms ending at mid-thigh) "
            "advancing relentlessly leftward across the pale cracked polygonal salt crust.\n"
            "- LIGHTING & BACKGROUND: low western amber-gold sunset (#F2B35B) raking from the left through heavy warm battlefield "
            "dust haze (#A88B6E), casting very long dark shadows to the right; the vast dark curved wall of the basalt fortress drum "
            "with vertical violet seams looms faintly through dusk haze in the distant right background.\n"
            f"{GLOBAL_NEGATIVES}"
        ),
    },
}


def load_cropped_png_b64(frame_name: str) -> str:
    """Crop the active 1920x804 region (y=138..942) from Opus's draft frame so Nano Banana
    focuses purely on composition/silhouette without copying black letterbox bars."""
    im = Image.open(FRAMES_DIR / frame_name).convert("RGB")
    active = im.crop((0, 138, 1920, 942))
    buf = io.BytesIO()
    active.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def generate_one(key: str, force: bool = False):
    spec = SPECS[key]
    out_path = REFS_DIR / f"{key}.png"
    if out_path.exists() and not force and out_path.stat().st_size > 200_000:
        print(f"[Skip] {out_path.name} already exists ({out_path.stat().st_size:,} bytes)", flush=True)
        return key, str(out_path)

    client = genai.Client(http_options=types.HttpOptions(api_version="v1beta", timeout=300_000))
    input_parts = [{"type": "text", "text": spec["prompt"]}]
    for fn in spec["source_frames"]:
        input_parts.append({
            "type": "image",
            "data": load_cropped_png_b64(fn),
            "mime_type": "image/png",
        })

    t0 = time.time()
    print(f"[Gen] {key} using {MODEL} grounded on {spec['source_frames']}...", flush=True)
    last_err = None
    for attempt in range(1, 4):
        try:
            interaction = client.interactions.create(
                model=MODEL,
                api_version="v1beta",
                input=input_parts,
                response_format={
                    "type": "image",
                    "mime_type": "image/jpeg",
                    "aspect_ratio": "16:9",
                    "image_size": "2K",
                },
            )
            out_img = getattr(interaction, "output_image", None)
            if not out_img or not getattr(out_img, "data", None):
                raise RuntimeError(f"Empty output_image for {key}: status={getattr(interaction, 'status', None)}")
            raw = base64.b64decode(out_img.data)
            # Normalize to clean true RGB PNG immediately (Rule #2)
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            REFS_DIR.mkdir(parents=True, exist_ok=True)
            im.save(out_path, format="PNG")
            dt = time.time() - t0
            print(f"[OK] {out_path.name}: {im.size[0]}x{im.size[1]} true RGB PNG ({out_path.stat().st_size:,} B) in {dt:.1f}s", flush=True)
            return key, str(out_path)
        except Exception as e:
            last_err = e
            print(f"[Warn] {key} attempt {attempt} failed: {e}", flush=True)
            time.sleep(3 * attempt)
    raise RuntimeError(f"Failed generating {key}: {last_err}")


def build_refs_contact_sheet():
    cw, ch, hh = 800, 450, 36
    sheet = Image.new("RGB", (2 * cw, 2 * (ch + hh) + 50), (12, 13, 18))
    d = ImageDraw.Draw(sheet)
    try:
        f_title = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 22)
        f_lbl = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 16)
    except Exception:
        f_title = f_lbl = ImageFont.load_default()

    d.rectangle([0, 0, sheet.width, 50], fill=(20, 22, 32))
    d.text((18, 13), "THE LAST LIGHT — 4 Photoreal 65mm Style-Lock Reference Sheets (Nano Banana 2.1)", fill=(242, 179, 91), font=f_title)

    order = ["ref_velkra_lanternhold", "ref_heroes_party", "ref_demon_king_seluan", "ref_golem_faded_army"]
    for i, key in enumerate(order):
        r, c = divmod(i, 2)
        x0 = c * cw
        y0 = 50 + r * (ch + hh)
        p = REFS_DIR / f"{key}.png"
        im = Image.open(p).convert("RGB").resize((cw, ch), Image.LANCZOS)
        d.rectangle([x0, y0, x0 + cw - 1, y0 + hh], fill=(26, 28, 40))
        d.text((x0 + 10, y0 + 9), f"{key}.png — {SPECS[key]['title']}", fill=(235, 240, 250), font=f_lbl)
        sheet.paste(im, (x0, y0 + hh))
        d.rectangle([x0, y0, x0 + cw - 1, y0 + hh + ch - 1], outline=(60, 64, 88), width=1)

    out = REFS_DIR / "style_refs_contact_sheet.png"
    sheet.save(out, format="PNG")
    if ARTIFACT_DIR:
        ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out, ARTIFACT_DIR / "style_refs_contact_sheet.png")
    print(f"[ContactSheet] Saved {out}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None, help="Specific ref keys to regenerate")
    ap.add_argument("--force", action="store_true", help="Overwrite existing refs")
    args = ap.parse_args()

    keys = args.only if args.only else list(SPECS.keys())
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(generate_one, k, args.force) for k in keys]
        for fut in concurrent.futures.as_completed(futs):
            fut.result()

    if all((REFS_DIR / f"{k}.png").exists() for k in SPECS):
        build_refs_contact_sheet()


if __name__ == "__main__":
    main()
