#!/usr/bin/env python3
"""
Generate theatrical bilingual ASS subtitles and Korean/English SRT files for
'The Last Light (마지막 볕)' synced to exact §10 frames and measured TTS durations.

Positions bilingual text cleanly inside the bottom 2.39:1 black letterbox matte
(Y=946..1074 on 1920x1080, active picture strictly Y=138..941) with ZERO picture overlap.
"""
import json
import os
import wave
import numpy as np

BASE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DLG_MANIFEST = os.path.join(BASE_ROOT, "01_audio", "dialogue", "dialogue_manifest.json")
MIX_REPORT = os.path.join(BASE_ROOT, "01_audio", "mix_report.json")
SUB_DIR = os.path.join(BASE_ROOT, "01_subtitles")
os.makedirs(SUB_DIR, exist_ok=True)


def f2t(frame: float) -> float:
    return (frame - 1.0) / 24.0


def active_speech_duration(wav_path: str, max_dur: float | None = None) -> float:
    """Measure trimmed active speech duration from WAV."""
    with wave.open(wav_path, "rb") as w:
        sr = w.getframerate()
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    if len(raw) == 0:
        return 0.6
    # RMS envelope in 10ms windows
    win = max(1, int(sr * 0.01))
    n_w = len(raw) // win
    rms = np.sqrt(np.mean(raw[: n_w * win].reshape(n_w, win) ** 2, axis=1))
    nz = np.where(rms > 0.008)[0]
    if len(nz) == 0:
        dur = len(raw) / sr
    else:
        dur = (nz[-1] - nz[0] + 1) * 0.01
    if max_dur is not None:
        dur = min(dur, max_dur)
    return max(0.35, float(dur))


def fmt_ass_time(sec: float) -> str:
    cs_total = int(round(max(0.0, sec) * 100.0))
    h = cs_total // 360000
    m = (cs_total % 360000) // 6000
    s = (cs_total % 6000) // 100
    cs = cs_total % 100
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def fmt_srt_time(sec: float) -> str:
    ms_total = int(round(max(0.0, sec) * 1000.0))
    h = ms_total // 3600000
    m = (ms_total % 3600000) // 60000
    s = (ms_total % 60000) // 1000
    ms = ms_total % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    with open(DLG_MANIFEST, "r", encoding="utf-8") as f:
        items = json.load(f)

    placed_map = {}
    if os.path.exists(MIX_REPORT):
        with open(MIX_REPORT, "r", encoding="utf-8") as f:
            mr = json.load(f)
        for p in mr.get("dialogue_placed", []):
            placed_map[p["id"]] = p

    # Group multi-layer Seluan cues into single subtitle events using exact mixed spoken span
    by_frame = {}
    for it in items:
        fr = it["frame"]
        t_base = f2t(fr)
        if it["id"] in placed_map:
            pm = placed_map[it["id"]]
            end_rel = (pm["start_s"] - t_base) + pm["dry_dur_s"]
        else:
            dur = active_speech_duration(it["path"], it.get("max_dur_s"))
            end_rel = it.get("stagger_s", 0.0) + dur
        if fr not in by_frame:
            by_frame[fr] = {
                "frame": fr,
                "character": it["character"].split("_")[0],
                "ko": it["display_ko"],
                "en": it["display_en"],
                "span_s": end_rel,
                "id": it["id"],
            }
        else:
            by_frame[fr]["span_s"] = max(by_frame[fr]["span_s"], end_rel)

    cues = [by_frame[k] for k in sorted(by_frame.keys())]

    # Architectural cut & silence boundaries where subtitles MUST clear cleanly:
    # - 40.00s (S07->S08 cut after golem collapse)
    # - 62.458s (0.50s pre-f1512 silence)
    # - 75.667s (f1817 pure white-gold bell chord: "대사 없이 종소리만")
    # - 80.000s (f1921 impact -> hard silence)
    HARD_STOPS = [40.00, f2t(1512) - 0.50, f2t(1817), f2t(1921) - 0.04, 87.50]

    timed = []
    for idx, c in enumerate(cues):
        t0 = f2t(c["frame"])
        is_breath = c["id"] in ("f1544_ria_gasp", "f1895_ria_grunt")
        min_read = 0.44 if is_breath else 1.25
        pad = 0.05 if is_breath else 0.35
        t1 = t0 + max(c["span_s"] + pad, min_read)

        # Never overlap the next dialogue cue
        if idx + 1 < len(cues):
            next_t0 = f2t(cues[idx + 1]["frame"])
            t1 = min(t1, next_t0 - 0.06)

        # Never bleed across architectural silence walls
        for stop in HARD_STOPS:
            if t0 < stop < t1:
                t1 = stop - 0.04

        t1 = max(t0 + 0.35, t1)
        timed.append({**c, "start": round(t0, 3), "end": round(t1, 3)})

    # Build ASS (1920x1080, bottom black matte Y=942..1079, safe band Y=946..1074)
    # Primary Korean centered at Y=984 (44px font -> ~Y=960..1008)
    # Secondary English centered at Y=1038 (28px font -> ~Y=1024..1052)
    ass_header = """[Script Info]
Title: The Last Light (마지막 볕) — Bilingual Cinema Subtitles
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Korean,Noto Sans KR,44,&H00EDF3F8,&H000000FF,&H50000000,&H00000000,0,0,0,0,100,100,1.2,0,1,1.6,0,5,80,80,0,1
Style: English,Segoe UI,28,&H00B2BAC4,&H000000FF,&H50000000,&H00000000,0,0,0,0,100,100,0.8,0,1,1.2,0,5,80,80,0,1
Style: SeluanKo,Noto Sans KR,44,&H00F4DCF2,&H000000FF,&H601A0826,&H00000000,0,0,0,0,100,100,2.2,0,1,1.8,0,5,80,80,0,1
Style: SeluanEn,Segoe UI,28,&H00D4BED6,&H000000FF,&H601A0826,&H00000000,0,-1,0,0,100,100,1.0,0,1,1.2,0,5,80,80,0,1
Style: WhisperKo,Noto Sans KR,38,&H00CFD8E0,&H000000FF,&H50000000,&H00000000,0,-1,0,0,100,100,1.0,0,1,1.4,0,5,80,80,0,1
Style: WhisperEn,Segoe UI,25,&H009AA4B0,&H000000FF,&H50000000,&H00000000,0,-1,0,0,100,100,0.6,0,1,1.0,0,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    WHISPER_FRAMES = {1405, 1460, 1544}
    ass_lines = [ass_header]
    ko_srt = []
    en_srt = []

    for i, c in enumerate(timed, start=1):
        st_ass = fmt_ass_time(c["start"])
        en_ass = fmt_ass_time(c["end"])
        if c["character"] == "seluan":
            sko, sen, fade = "SeluanKo", "SeluanEn", r"\fad(180,260)"
        elif c["frame"] in WHISPER_FRAMES:
            sko, sen, fade = "WhisperKo", "WhisperEn", r"\fad(100,140)"
        else:
            sko, sen, fade = "Korean", "English", r"\fad(90,130)"

        # Exact pixel-locked placement inside bottom black matte (Y=946..1074)
        ass_lines.append(
            f"Dialogue: 0,{st_ass},{en_ass},{sko},{c['character']},0,0,0,,{{{fade}\\an5\\pos(960,984)}}{c['ko']}\n"
        )
        ass_lines.append(
            f"Dialogue: 0,{st_ass},{en_ass},{sen},{c['character']},0,0,0,,{{{fade}\\an5\\pos(960,1038)}}{c['en']}\n"
        )

        st_srt = fmt_srt_time(c["start"])
        end_srt = fmt_srt_time(c["end"])
        ko_srt.append(f"{i}\n{st_srt} --> {end_srt}\n{c['ko']}\n\n")
        en_srt.append(f"{i}\n{st_srt} --> {end_srt}\n{c['en']}\n\n")

    ass_path = os.path.join(SUB_DIR, "the_last_light_ko_en.ass")
    ko_path = os.path.join(SUB_DIR, "the_last_light_ko.srt")
    en_path = os.path.join(SUB_DIR, "the_last_light_en.srt")

    with open(ass_path, "w", encoding="utf-8-sig") as f:
        f.writelines(ass_lines)
    with open(ko_path, "w", encoding="utf-8") as f:
        f.writelines(ko_srt)
    with open(en_path, "w", encoding="utf-8") as f:
        f.writelines(en_srt)

    print(f"[OK] Wrote {len(timed)} bilingual cues:")
    for c in timed:
        print(f"  f{c['frame']:04d} [{c['start']:6.2f}s -> {c['end']:6.2f}s] {c['character']:7s} | {c['ko']} // {c['en']}")
    print("Files:", ass_path, ko_path, en_path)


if __name__ == "__main__":
    main()
