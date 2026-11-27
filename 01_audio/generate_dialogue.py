#!/usr/bin/env python3
"""
Generate cached Korean voice acting lines for 'The Last Light (마지막 볕)'
using Gemini 3.8 Flash TTS (gemini-3.8-flash-tts, api_version='v1beta').

Follows §10 Dialogue Script (exact frame timestamps t=(f-1)/24) including the
extended direction for Demon King Seluan: 3 distinct Seoul-Korean voices
(ancient solemn male + young hometown woman + eerie low whisper) staggered
in the mix as a haunting chorus of absorbed voices.
"""
import base64
import json
import os
import subprocess
import time
import wave
from concurrent.futures import ThreadPoolExecutor, as_completed
from google import genai
from google.genai import types

DLG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dialogue")
os.makedirs(DLG_DIR, exist_ok=True)

# Verified native Seoul-Korean voices from Gemini Extended Voice Library (ko-KR)
VOICES = {
    "ria": "ko-kr-storyteller-6",          # 25yo female, textured, resonant, restrained Seoul Korean
    "gorvan": "ko-kr-techagent-11",        # 43yo male, low pitch, dramatic film context, Seoul Korean
    "siel": "ko-kr-training-10",           # 31yo neutral, dramatic film context, Seoul Korean
    "ine": "ko-kr-csagent-1",              # young female, high pitch, crisp dramatic film, Seoul Korean
    "seluan_male": "ko-kr-storyteller-1",  # 59yo male, deep low pitch narrator, Seoul Korean
    "seluan_woman": "ko-kr-csagent-10",    # 26yo female, light airy precise (Ria's lost village neighbor)
    "seluan_whisper": "ko-kr-storyteller-12",  # 49yo male, low pitch airy precise ghost undertone
}

LINES = [
    # --- Act I ---
    {
        "id": "f0196_ria",
        "frame": 196,
        "character": "ria",
        "voice": VOICES["ria"],
        "text": "마지막 볕이야. <short pause> 전부 마셔.",
        "display_ko": "마지막 볕이야. 전부 마셔.",
        "display_en": "Last light. Drink all of it.",
        "style": "soft intimate whisper inside a hood, calm and determined, quiet breathy focus, natural Korean cinema acting",
        "pan": -0.10,
        "gain_db": 0.0,
    },
    {
        "id": "f0229_gorvan",
        "frame": 229,
        "character": "gorvan",
        "voice": VOICES["gorvan"],
        "text": "방패, 들어라.",
        "display_ko": "방패, 들어라.",
        "display_en": "Shields. Up.",
        "style": "deep grave battlefield commander order, low pitch, crisp and brief, restrained authority without screaming",
        "pan": -0.25,
        "gain_db": 1.5,
    },
    # --- Act III ---
    {
        "id": "f0751_siel",
        "frame": 751,
        "character": "siel",
        "voice": VOICES["siel"],
        "text": "<breath> 볕이 끊겼어.",
        "display_ko": "볕이 끊겼어.",
        "display_en": "The light's cut.",
        "style": "slightly out of breath while running, calm yet urgent low voice, understated",
        "pan": -0.20,
        "gain_db": 1.0,
    },
    {
        "id": "f0771_ine",
        "frame": 771,
        "character": "ine",
        "voice": VOICES["ine"],
        "text": "눈 감아요!",
        "display_ko": "눈 감아요!",
        "display_en": "Eyes shut!",
        "style": "urgent fast young warning call while drawing a bow, crisp and immediate, realistic cinema acting",
        "pan": 0.25,
        "gain_db": 1.5,
    },
    {
        "id": "f0891_gorvan",
        "frame": 891,
        "character": "gorvan",
        "voice": VOICES["gorvan"],
        "text": "심장… <short pause> 보인다.",
        "display_ko": "심장… 보인다.",
        "display_en": "The heart… I see it.",
        "style": "low gritty strained voice through clenched teeth, physical effort, controlled",
        "pan": -0.30,
        "gain_db": 1.5,
    },
    {
        "id": "f0997_ria",
        "frame": 997,
        "character": "ria",
        "voice": VOICES["ria"],
        "text": "다시 차오른다.",
        "display_ko": "다시 차오른다.",
        "display_en": "It's filling again.",
        "style": "very quiet hushed murmur almost to herself, calm quiet awe, understated",
        "pan": -0.15,
        "gain_db": 0.5,
    },
    # --- Act IV: Seluan Line 1 (3-voice absorbed chorus!) ---
    {
        "id": "f1194_seluan_male",
        "frame": 1194,
        "character": "seluan_male",
        "voice": VOICES["seluan_male"],
        "text": "빛을… 가져왔구나.",
        "display_ko": "…빛을 가져왔구나.",
        "display_en": "…You brought me light.",
        "style": "extremely slow, grave solemn ancient low voice, hollow calm dread, resonant",
        "pan": 0.05,
        "stagger_s": 0.00,
        "gain_db": 0.5,
    },
    {
        "id": "f1194_seluan_woman",
        "frame": 1194,
        "character": "seluan_woman",
        "voice": VOICES["seluan_woman"],
        "text": "빛을… 가져왔구나.",
        "display_ko": "…빛을 가져왔구나.",
        "display_en": "…You brought me light.",
        "style": "extremely slow, hollow sorrowful ghostly soft whisper, haunting calm",
        "pan": 0.30,
        "stagger_s": 0.32,
        "gain_db": -3.5,
    },
    {
        "id": "f1194_seluan_whisper",
        "frame": 1194,
        "character": "seluan_whisper",
        "voice": VOICES["seluan_whisper"],
        "text": "빛을… 가져왔구나.",
        "display_ko": "…빛을 가져왔구나.",
        "display_en": "…You brought me light.",
        "style": "extremely slow eerie raspy whisper, hollow ghostly undertone",
        "pan": -0.30,
        "stagger_s": 0.58,
        "gain_db": -6.0,
    },
    # --- Act IV Standoff Whispers ---
    {
        "id": "f1405_gorvan",
        "frame": 1405,
        "character": "gorvan",
        "voice": VOICES["gorvan"],
        "text": "움직이지 마.",
        "display_ko": "움직이지 마.",
        "display_en": "Don't move.",
        "style": "barely audible low whisper quieter than breath, dead still tension",
        "pan": -0.35,
        "gain_db": -1.0,
    },
    {
        "id": "f1460_siel",
        "frame": 1460,
        "character": "siel",
        "voice": VOICES["siel"],
        "text": "한 뼘.",
        "display_ko": "한 뼘.",
        "display_en": "One hand's breadth.",
        "style": "barely audible serene whisper, ultra-quiet calm precision",
        "pan": -0.25,
        "gain_db": -1.5,
    },
    # --- S12 Reaction ---
    {
        "id": "f1544_ria_gasp",
        "frame": 1544,
        "character": "ria",
        "voice": VOICES["ria"],
        "text": "<gasp>",
        "display_ko": "(들숨)",
        "display_en": "(a sharp breath)",
        "style": "brief sharp startled quiet inhale, restrained, under half a second",
        "pan": -0.30,
        "gain_db": 0.0,
        "max_dur_s": 0.48,
    },
    # --- Act IV: Seluan Line 2 (3-voice absorbed chorus!) ---
    {
        "id": "f1556_seluan_male",
        "frame": 1556,
        "character": "seluan_male",
        "voice": VOICES["seluan_male"],
        "text": "닿았다. <short pause> 이제 그 색도 내 것이다.",
        "display_ko": "닿았다. 이제 그 색도 내 것이다.",
        "display_en": "It touched. Now its colour is mine.",
        "style": "very slow, deep solemn ancient low monotone, cold inevitable gravity",
        "pan": 0.00,
        "stagger_s": 0.00,
        "gain_db": 0.5,
    },
    {
        "id": "f1556_seluan_woman",
        "frame": 1556,
        "character": "seluan_woman",
        "voice": VOICES["seluan_woman"],
        "text": "닿았다. <short pause> 이제 그 색도 내 것이다.",
        "display_ko": "닿았다. 이제 그 색도 내 것이다.",
        "display_en": "It touched. Now its colour is mine.",
        "style": "very slow, hollow mournful spectral whisper-speech, haunting quietness",
        "pan": 0.32,
        "stagger_s": 0.32,
        "gain_db": -3.5,
    },
    {
        "id": "f1556_seluan_whisper",
        "frame": 1556,
        "character": "seluan_whisper",
        "voice": VOICES["seluan_whisper"],
        "text": "닿았다. <short pause> 이제 그 색도 내 것이다.",
        "display_ko": "닿았다. 이제 그 색도 내 것이다.",
        "display_en": "It touched. Now its colour is mine.",
        "style": "very slow eerie hollow whisper, ghostly overlapping echo",
        "pan": -0.32,
        "stagger_s": 0.58,
        "gain_db": -6.0,
    },
    # --- S13 & Act V ---
    {
        "id": "f1669_ria",
        "frame": 1669,
        "character": "ria",
        "voice": VOICES["ria"],
        "text": "반 남았어. <short pause> 충분해.",
        "display_ko": "반 남았어. 충분해.",
        "display_en": "Half a sun. It's enough.",
        "style": "quiet unwavering resolve, steady low calm voice, zero tremor",
        "pan": -0.15,
        "gain_db": 0.5,
    },
    {
        "id": "f1731_gorvan",
        "frame": 1731,
        "character": "gorvan",
        "voice": VOICES["gorvan"],
        "text": "받아!",
        "display_ko": "받아!",
        "display_en": "Take it!",
        "style": "short forceful low battlefield shout while planting a heavy shield, grounded and gritty",
        "pan": -0.30,
        "gain_db": 2.0,
    },
    {
        "id": "f1770_siel",
        "frame": 1770,
        "character": "siel",
        "voice": VOICES["siel"],
        "text": "칼끝에 맞춘다.",
        "display_ko": "칼끝에 맞춘다.",
        "display_en": "Onto the tip.",
        "style": "calm focused intense quiet voice, steady precision",
        "pan": -0.10,
        "gain_db": 1.0,
    },
    {
        "id": "f1861_ria",
        "frame": 1861,
        "character": "ria",
        "voice": VOICES["ria"],
        "text": "이네.",
        "display_ko": "이네.",
        "display_en": "Ine.",
        "style": "short crisp quiet signal, calm firm voice",
        "pan": -0.15,
        "gain_db": 1.0,
    },
    {
        "id": "f1895_ria_grunt",
        "frame": 1895,
        "character": "ria",
        "voice": VOICES["ria"],
        "text": "<grunt> 하!",
        "display_ko": "하—",
        "display_en": "Ha—",
        "style": "brief intense athletic breath-exhale burst while sprinting forward, sharp and short",
        "pan": -0.50,
        "gain_db": 1.5,
        "max_dur_s": 0.65,
    },
]


def wav_duration(path: str) -> float:
    with wave.open(path, "rb") as w:
        return w.getnframes() / float(w.getframerate())


def synth_one(item: dict) -> dict:
    out_wav = os.path.join(DLG_DIR, f"{item['id']}.wav")
    if os.path.exists(out_wav) and os.path.getsize(out_wav) > 1000:
        dur = wav_duration(out_wav)
        print(f"[CACHE] {item['id']}: {dur:.3f}s")
        return {**item, "path": out_wav, "duration_s": round(dur, 4), "cached": True}

    t0 = time.time()
    client = genai.Client(http_options=types.HttpOptions(api_version="v1beta", timeout=180_000))
    interaction = client.interactions.create(
        model="gemini-3.8-flash-tts",
        input=[
            {
                "type": "user_input",
                "content": [
                    {
                        "type": "text",
                        "text": item["text"],
                        "annotations": [
                            {
                                "type": "speech_metadata",
                                "style": item["style"],
                            }
                        ],
                    }
                ],
            }
        ],
        response_format={"type": "audio"},
        generation_config={
            "speech_config": [
                {"voice": item["voice"]},
            ]
        },
    )

    audio_bytes = None
    if getattr(interaction, "output_audio", None) and interaction.output_audio.data:
        audio_bytes = base64.b64decode(interaction.output_audio.data)
    elif getattr(interaction, "steps", None):
        for step in interaction.steps:
            if getattr(step, "type", None) == "model_output":
                for block in getattr(step, "content", []) or []:
                    if getattr(block, "type", None) == "audio" and getattr(block, "data", None):
                        audio_bytes = base64.b64decode(block.data)

    if not audio_bytes:
        raise RuntimeError(f"No TTS audio returned for {item['id']}: {interaction}")

    with open(out_wav, "wb") as f:
        f.write(audio_bytes)

    dur = wav_duration(out_wav)
    elapsed = time.time() - t0
    print(f"[OK] {item['id']:22s} ({item['voice']}) -> {dur:.3f}s ({len(audio_bytes)} B) in {elapsed:.1f}s")
    return {**item, "path": out_wav, "duration_s": round(dur, 4), "cached": False}


def main():
    results = []
    # Run 5 concurrent TTS calls to respect API rate limits cleanly while staying fast
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = {ex.submit(synth_one, item): item["id"] for item in LINES}
        for fut in as_completed(futs):
            lid = futs[fut]
            try:
                results.append(fut.result())
            except Exception as e:
                print(f"[ERR] {lid}: {e}")
                raise

    # Sort back into chronological frame order
    results.sort(key=lambda r: (r["frame"], r.get("stagger_s", 0.0), r["id"]))
    manifest_path = os.path.join(DLG_DIR, "dialogue_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"ALL {len(results)} TTS CLIPS READY -> {manifest_path}")


if __name__ == "__main__":
    main()
