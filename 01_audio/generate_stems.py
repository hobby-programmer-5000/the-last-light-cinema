#!/usr/bin/env python3
"""
Generate cached cinematic score stems for 'The Last Light (마지막 볕)'
using Google Lyria 3.5 via Interactions API (api_version='v1beta').

Follows §9.4 Music Cues from source_prompt_pack.md:
- M1 (S01-S02, 0:00-0:12): Low string drone + glass harmonics (Sun tone), dark tension, frame drum opening
- M2 (S03-S05, 0:12-0:30): 96 BPM war drums & dark low strings, STRICTLY NO BRASS
- M3 (S06-S08, 0:30-0:44): Breathless urgent string ostinato + vast deep fortress low pad
- M5 (S14-S15, 1:12-1:20): Ethereal glass harmonics + wordless choir crescendo to radiant climax
"""
import base64
import json
import os
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from google import genai
from google.genai import types

STEMS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stems")
os.makedirs(STEMS_DIR, exist_ok=True)

STEM_SPECS = [
    {
        "id": "m1_sun_drone",
        "filename": "m1_sun_drone.mp3",
        "prompt": (
            "Dark atmospheric fantasy film score opening in D minor at 48 BPM. "
            "Pure instrumental, NO vocals, NO lyrics, NO brass, NO pop drums. "
            "Begins with a vast desolate low contrabass and cello string drone paired with "
            "shimmering high crystalline glass harmonica overtones and delicate high bowed violin harmonics "
            "representing dying golden sunset light. Subtle ominous sub-bass rumble enters underneath, "
            "swelling majestically with a single deep resonant orchestral frame drum pulse and wide "
            "cinematic string chords like Denis Villeneuve Dune and Arrival. "
            "Clean studio theatrical mix, duration around 45 seconds."
        ),
    },
    {
        "id": "m2_war_drums_96bpm",
        "filename": "m2_war_drums_96bpm.mp3",
        "prompt": (
            "Relentless dark fantasy battle film score at exactly 96 BPM in D minor. "
            "STRICTLY NO BRASS, NO trumpets, NO French horns, NO trombones, NO vocals, NO lyrics. "
            "Only thunderous acoustic war drums, massive taiko drums, deep frame drums, and aggressive "
            "sawing low cellos, violas, and contrabasses playing a tight rhythmic war ostinato. "
            "Intensity drives steadily upward with massive percussive impacts and surging dark orchestral strings "
            "reaching two overwhelming climactic peaks. Pure acoustic orchestral strings and heavy war percussion only, "
            "theatrical IMAX mix, duration around 45 seconds."
        ),
    },
    {
        "id": "m3_chase_ostinato",
        "filename": "m3_chase_ostinato.mp3",
        "prompt": (
            "Breathless urgent dark fantasy film score in D minor at 120 BPM. "
            "Pure instrumental, STRICTLY NO BRASS, NO vocals, NO lyrics. "
            "Starts immediately with tense driving staccato cello and viola ostinato with urgent bowed string "
            "momentum through smoke and danger, sharp nervous violin harmonics flickering above, "
            "then resolves in the final third into an immense awe-inspiring deep sub-bass and contrabass "
            "fortress reveal pad with dark suspended string chords. Theatrical film score mix, duration around 45 seconds."
        ),
    },
    {
        "id": "m5_crescendo_choir",
        "filename": "m5_crescendo_choir.mp3",
        "prompt": (
            "Transcendent emotional climax for a dark fantasy cinema score, moving from D minor into "
            "radiant luminous D major at 96 BPM. NO lyrics, NO spoken words, NO rock drums, NO harsh brass. "
            "Built from shimmering crystalline glass harmonica harmonics, soaring high bowed strings, "
            "and a breathtaking ethereal wordless mixed choir singing pure open vowel swells (ah and oh) "
            "rising together in an unstoppable majestic crescendo toward a blindingly bright pure white-gold "
            "harmonic peak of sacrifice and triumph. Theatrical cinema acoustics, duration around 45 seconds."
        ),
    },
]


def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        text=True,
    ).strip()
    return float(out)


def generate_one(spec: dict) -> dict:
    out_path = os.path.join(STEMS_DIR, spec["filename"])
    meta_path = os.path.join(STEMS_DIR, f"{spec['id']}_meta.json")
    if os.path.exists(out_path) and os.path.getsize(out_path) > 10_000:
        dur = probe_duration(out_path)
        print(f"[CACHE] {spec['id']}: {out_path} ({dur:.2f}s)")
        return {"id": spec["id"], "path": out_path, "duration_s": dur, "cached": True}

    t0 = time.time()
    client = genai.Client(http_options=types.HttpOptions(api_version="v1beta", timeout=900_000))
    print(f"[GEN] Requesting Lyria 3.5 stem: {spec['id']} ...")
    interaction = client.interactions.create(
        model="lyria-3.5",
        input=spec["prompt"],
    )

    audio_bytes = None
    mime_type = None
    text_blocks = []

    if getattr(interaction, "output_audio", None) and interaction.output_audio.data:
        audio_bytes = base64.b64decode(interaction.output_audio.data)
        mime_type = getattr(interaction.output_audio, "mime_type", None)

    if getattr(interaction, "output_text", None):
        text_blocks.append(interaction.output_text)

    if audio_bytes is None and getattr(interaction, "steps", None):
        for step in interaction.steps:
            if getattr(step, "type", None) == "model_output":
                for block in getattr(step, "content", []) or []:
                    btype = getattr(block, "type", None)
                    if btype == "audio" and getattr(block, "data", None):
                        audio_bytes = base64.b64decode(block.data)
                        mime_type = getattr(block, "mime_type", None)
                    elif btype == "text" and getattr(block, "text", None):
                        text_blocks.append(block.text)

    if not audio_bytes:
        raise RuntimeError(f"Lyria 3.5 returned no audio for {spec['id']}: {interaction}")

    with open(out_path, "wb") as f:
        f.write(audio_bytes)

    dur = probe_duration(out_path)
    elapsed = time.time() - t0
    meta = {
        "id": spec["id"],
        "path": out_path,
        "mime_type": mime_type,
        "bytes": len(audio_bytes),
        "duration_s": round(dur, 3),
        "elapsed_s": round(elapsed, 2),
        "text": "\n".join(text_blocks),
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"[OK] {spec['id']}: {dur:.2f}s ({len(audio_bytes)} bytes, mime={mime_type}) in {elapsed:.1f}s")
    return meta


def main():
    results = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(generate_one, spec): spec["id"] for spec in STEM_SPECS}
        for fut in as_completed(futs):
            sid = futs[fut]
            try:
                results.append(fut.result())
            except Exception as e:
                print(f"[ERR] {sid}: {e}")
                raise
    summary_path = os.path.join(STEMS_DIR, "stems_manifest.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("ALL STEMS READY:", summary_path)


if __name__ == "__main__":
    main()
