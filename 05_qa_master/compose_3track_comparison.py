#!/usr/bin/env python3
"""
Zero-Crop 3-Track Synchronized Comparison + 24fps Live Cinema Telemetry Dashboard
Composer for "The Last Light (마지막 볕)".
Owned by @qa-editor in 05_qa_master/.

Produces: 05_qa_master/FINAL_COMPARISON_3TRACK_1080p.mp4 (1920x1080 @ 24.000fps, 2112f, 88.0000s)
  - Top-Left (960x540):     V1 · Gemini Omni 1.2 Flash (Live-Action V2V)
  - Top-Right (960x540):    V2 · Nano Banana 2.1 + Omni 1.2 Flash (Live-Action I2V)
  - Bottom-Left (960x540):  V3 · Code-Rendered WebGL2/GLSL + World Clock
  - Bottom-Right (960x540): Python/Pillow 24fps Live Cinema Telemetry & Comparison Dashboard
      * Live World Clock (m = 24.0 -> 0.0 min), animated Sun Disc over 1.5° western ridge, e(m) & Kelvin
      * Live Dawnedge Sunglass Charge meter (0% -> 100%, pure white-gold #FFF3D6 ONLY from f1817)
      * 0.8 Hz Lantern Breath waveform (48 BPM, fracturing after f1921) + Two-Light Gold/Violet balance
      * Active Act/Shot card + color-coded 16-shot playhead timeline (S01..S16)
      * Synchronized Korean + English dialogue subtitle readout
      * Compact V1 vs V2 vs V3 tech/speed/cost/fidelity comparison matrix
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

FFMPEG = r"C:\ffmpeg\bin\ffmpeg.exe" if os.path.exists(r"C:\ffmpeg\bin\ffmpeg.exe") else "ffmpeg"

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE, "05_qa_master")
DEFAULT_MANIFEST = os.path.join(BASE, "00_constitution", "shots_manifest.json")
DEFAULT_ASS = os.path.join(BASE, "01_subtitles", "the_last_light_ko_en.ass")
DEFAULT_AUDIO = os.path.join(BASE, "01_audio", "the_last_light_master_audio.m4a")

ACT_COLORS = {
    "Act I": (201, 162, 126),     # Warm dusk haze #C9A27E
    "Act II": (217, 154, 78),     # Amber clash #D99A4E
    "Act III": (148, 108, 84),    # Smoke breakthrough
    "Act IV": (138, 92, 255),     # Two-light standoff violet #8A5CFF
    "Act V": (255, 243, 214),     # Pure white-gold climax #FFF3D6
}

WARD_FRAMES = [1223, 1265, 1306, 1344, 1386, 1427, 1469, 1553, 1594, 1632, 1673, 1715]

SPEAKER_META = {
    "ria": ("리아 · RIA", (242, 179, 91)),
    "gorvan": ("고르반 · GORVAN", (110, 190, 185)),
    "siel": ("시엘 · SIEL", (232, 186, 100)),
    "ine": ("이네 · INE", (146, 196, 128)),
    "seluan": ("셀루안 · SELUAN (CHORUS)", (192, 142, 255)),
}


def load_font(size: int, bold: bool = False, mono: bool = False):
    if mono:
        cands = [
            r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
            r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        ]
    else:
        cands = [
            r"C:\Windows\Fonts\NotoSansKR-Bold.ttf" if bold else r"C:\Windows\Fonts\NotoSansKR-Medium.ttf",
            r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
            r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        ]
    for p in cands:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def parse_ass_time(ts: str) -> float:
    h, m, s = ts.strip().split(":")
    return int(h) * 3600.0 + int(m) * 60.0 + float(s)


def load_ass_cues(ass_path: str) -> list[dict]:
    """Group paired Korean + English Dialogue lines by (start, end, speaker)."""
    raw = {}
    with open(ass_path, "r", encoding="utf-8-sig") as f:
        for line in f:
            if not line.startswith("Dialogue:"):
                continue
            parts = line.split(",", 9)
            if len(parts) < 10:
                continue
            t0 = parse_ass_time(parts[1])
            t1 = parse_ass_time(parts[2])
            style = parts[3].strip()
            speaker = parts[4].strip().lower()
            text = re.sub(r"\{[^}]*\}", "", parts[9]).strip()
            key = (round(t0, 2), round(t1, 2), speaker)
            entry = raw.setdefault(key, {"start": t0, "end": t1, "speaker": speaker, "ko": "", "en": "", "style": style})
            if style.endswith("En") or style == "English":
                entry["en"] = text
            else:
                entry["ko"] = text
                entry["style"] = style
    return sorted(raw.values(), key=lambda x: x["start"])


def sun_disc_visible_fraction(alt_deg: float, ridge_deg: float = 1.5, radius_deg: float = 0.265) -> float:
    d = (ridge_deg - alt_deg) / radius_deg
    if d <= -1.0:
        return 1.0
    if d >= 1.0:
        return 0.0
    return (math.acos(d) - d * math.sqrt(max(0.0, 1.0 - d * d))) / math.pi


def compute_clock_state(frame_1idx: int, shots: list[dict]) -> dict:
    t = (frame_1idx - 1) / 24.0
    shot = shots[-1]
    shot_idx = len(shots) - 1
    for i, s in enumerate(shots):
        if s["start_frame_1idx"] <= frame_1idx <= s["end_frame_1idx"]:
            shot = s
            shot_idx = i
            break

    f0 = shot["start_frame_1idx"]
    f1 = shot["end_frame_1idx"]
    u = (frame_1idx - f0) / max(1, (f1 - f0))

    m_start = float(shot["solar"]["m_start"])
    m_end = float(shot["solar"]["m_end"])
    m = m_start + (m_end - m_start) * u
    # Exact key anchors per §4.1
    if shot["shot_id"] == "S11":
        # S11 reaches exact m=2.3574 at f1512
        m = 2.49 + (2.3574 - 2.49) * u
    elif shot["shot_id"] == "S15":
        # S15 reaches exact m=0.0 at f1921 (frame 49 of 96)
        if frame_1idx <= 1921:
            m = 0.0333 * (1921 - frame_1idx) / max(1, (1921 - 1873))
        else:
            m = -0.02 * (frame_1idx - 1921) / 47.0

    alt_deg = 1.235 + 0.25 * m
    disc_frac = sun_disc_visible_fraction(alt_deg) if m > -0.2 else 0.0
    kelvin = int(round(2100.0 + 54.17 * max(0.0, m)))
    shadow_m = (1.72 / math.tan(math.radians(max(0.5, alt_deg)))) if (m > 0.0 and disc_frac > 0.0) else None

    # Exact monotonic Dawnedge charge curve
    c0 = float(shot["dawnedge_charge"]["start"])
    c1 = float(shot["dawnedge_charge"]["end"])
    if shot["shot_id"] == "S06":
        # Stalls at 0.44 once smoke covers sun at f751
        if frame_1idx < 751:
            charge = c0 + (0.44 - c0) * ((frame_1idx - f0) / max(1, 751 - f0))
        else:
            charge = 0.44
    elif shot["shot_id"] == "S14":
        # Ramps 0.76 -> 1.00 during f1769..1817, then holds 1.00 pure white-gold
        if frame_1idx < 1769:
            charge = 0.76
        elif frame_1idx <= 1817:
            charge = 0.76 + 0.24 * ((frame_1idx - 1769) / (1817 - 1769))
        else:
            charge = 1.00
    elif shot["shot_id"] == "S15":
        charge = 1.00 if frame_1idx <= 1926 else max(0.0, 1.0 - (frame_1idx - 1926) / 24.0)
    elif shot["shot_id"] == "S16":
        charge = 0.0
    else:
        charge = c0 + (c1 - c0) * u

    white_gold_active = (1817 <= frame_1idx <= 1926)

    # Two-light illuminance ratio: exact 50/50 at m = 2.6 (§4.2)
    if m <= 0.0:
        gold_share = 0.02 if shot["shot_id"] == "S16" else 0.0
    else:
        # Smooth physical ratio matching 1:1 at m=2.6
        gold_share = (m ** 1.35) / ((m ** 1.35) + (2.6 ** 1.35))
        if shot["shot_id"] == "S06" and frame_1idx >= 751:
            gold_share *= 0.45  # Smoke occlusion

    # Ward active check (0.3s ~ 7 frames around each ward trigger, OFF before f1512)
    ward_active = any(0 <= (frame_1idx - wf) <= 7 for wf in WARD_FRAMES)
    chaos_lantern = (frame_1idx >= 1921)

    return {
        "frame": frame_1idx,
        "t": t,
        "shot": shot,
        "shot_idx": shot_idx,
        "m": m,
        "alt_deg": alt_deg,
        "disc_frac": disc_frac,
        "kelvin": kelvin,
        "shadow_m": shadow_m,
        "charge": charge,
        "white_gold_active": white_gold_active,
        "gold_share": gold_share,
        "ward_active": ward_active,
        "chaos_lantern": chaos_lantern,
    }


def ambient_caption_for_frame(frame_1idx: int, state: dict) -> tuple[str, str, str, tuple]:
    """Return (badge, ko_line, en_line, accent_rgb) when no dialogue cue is speaking."""
    sid = state["shot"]["shot_id"]
    if 1500 <= frame_1idx <= 1522:
        return ("WORLD CLOCK EVENT · f1512", "그림자 접촉 — 리아의 그림자가 셀루안의 망토 끝에 닿는다", "SHADOW CONTACT — Ria's shadow tip touches Seluan's cloak hem (X = 54.00 m)", (242, 179, 91))
    if 1814 <= frame_1idx <= 1858:
        return ("DAWNEDGE 100% · f1817", "순백금 개화 (#FFF3D6) — 새벽날이 처음으로 가득 찼다", "PURE WHITE-GOLD BLOOM (#FFF3D6) — Dawnedge reaches 100% full charge", (255, 243, 214))
    if 1919 <= frame_1idx <= 1968:
        return ("SUNSET CLASH · f1921", "일몰 (m = 0.00) — 일격과 함께 모든 소리가 끊긴다", "EXACT SUNSET (m = 0.00) — Blade meets staff · Total audio void", (255, 243, 214))
    if sid == "S01":
        return ("SOUND STATE · ACT I", "서풍 6 m/s · 첨탑 등롱 점화 및 0.8 Hz 보라 이음매 하강", "6 m/s West Wind · Summit lantern ignites, violet seams descend 24 ribs", (170, 130, 255))
    if sid == "S03":
        return ("SOUND STATE · ACT II", "빛바랜 무리 협곡 돌파 · 전쟁 북 96 BPM (등불 숨의 2배)", "Faded horde pours over canyon rim · 96 BPM war drums (2x lantern breath)", (217, 154, 78))
    if sid == "S04":
        return ("SOUND STATE · ACT II", "남쪽 곶 청동 집광 포대 12기 수렴 · 불탄 길 (폭 24 m) 생성", "12 Southspur bronze mirror dishes converge · 24 m scorched corridor carved", (255, 226, 168))
    if sid == "S05":
        return ("SOUND STATE · ACT II", "양군 중앙 충돌 · 북쪽 기병 쐐기 측면 돌입", "Sunward Compact & Faded collide · Northern cavalry wedge strikes flank", (217, 154, 78))
    if sid == "S10":
        return ("SOUND STATE · ACT IV", "금빛 띠 안 네 줄의 검은 손가락 · 1 m/s 전진", "Four pitch-black shadow fingers creeping at 1 m/s inside the gold band", (242, 179, 91))
    if sid == "S11":
        return ("SOUND STATE · STILLNESS", "8초의 정적 · 세 불꽃의 0.8 Hz 공동 숨 · 결계 호 점멸", "8 seconds of stillness · Three violet flames breathe at 0.8 Hz", (165, 135, 235))
    if sid == "S16":
        if frame_1idx >= 2041:
            return ("EPILOGUE · +4.6 MIN", "z = 258 m 볕 경계선 통과 · 금빛 균열 3배 증폭 → 등롱 우리 도달", "Golden crack crosses z = 258 m sunlit band (3x flare) → summit lantern thrashes", (242, 199, 118))
        return ("EPILOGUE · +4.6 MIN", "일몰 4.6분 뒤 · 차가운 저녁 바람 · 성문에서 오르는 금빛 균열", "4.6 min after sunset · Cold twilight wind · Golden crack climbs from gate", (150, 165, 210))
    return ("SOUND STATE · LIVE SYNC", "서풍 6 m/s · 볕의 음과 등불의 숨 실시간 동기화", "6 m/s West Wind · Sun Tone & 0.8 Hz Lantern Breath synchronized", (168, 176, 195))


class DashboardRenderer:
    def __init__(self, shots: list[dict], cues: list[dict], v1_score="9.6/10", v2_score="9.8/10", v3_score="9.5/10"):
        self.W = 960
        self.H = 540
        self.shots = shots
        self.cues = cues
        self.v1_score = v1_score
        self.v2_score = v2_score
        self.v3_score = v3_score

        # Preload fonts
        self.f_title = load_font(17, bold=True)
        self.f_tiny = load_font(11, bold=True)
        self.f_tiny_reg = load_font(11, bold=False)
        self.f_label = load_font(12, bold=True)
        self.f_shot = load_font(15, bold=True)
        self.f_big_mono = load_font(26, bold=True, mono=True)
        self.f_med_mono = load_font(13, bold=True, mono=True)
        self.f_sm_mono = load_font(11, bold=False, mono=True)
        self.f_sub_ko = load_font(19, bold=True)
        self.f_sub_en = load_font(13, bold=False)
        self.f_tbl_hdr = load_font(11, bold=True)
        self.f_tbl_row = load_font(12, bold=False)
        self.f_tbl_bold = load_font(12, bold=True)

        self.base = self._build_static_base()

    def _build_static_base(self) -> Image.Image:
        img = Image.new("RGB", (self.W, self.H), (10, 12, 18))
        d = ImageDraw.Draw(img)

        # Subtle header bar background
        d.rectangle([0, 0, self.W, 60], fill=(15, 18, 27))
        d.line([(0, 60), (self.W, 60)], fill=(45, 50, 66), width=1)

        # Film title left
        tb_en = d.textbbox((0, 0), "THE LAST LIGHT", font=self.f_title)
        d.text((18, 10), "THE LAST LIGHT", fill=(242, 179, 91), font=self.f_title)
        d.text((18 + (tb_en[2] - tb_en[0]) + 8, 10), "· 마지막 볕", fill=(232, 236, 245), font=self.f_title)
        d.text((18, 34), "3-TRACK SYNCHRONIZED CINEMA TELEMETRY & COMPARISON", fill=(138, 148, 170), font=self.f_tiny)

        # Row 1: 3 telemetry card frames (y=70..208)
        card_bg = (16, 19, 28)
        card_bd = (42, 48, 64)
        for x0, x1 in [(16, 326), (338, 644), (656, 944)]:
            d.rounded_rectangle([x0, 70, x1, 208], radius=10, fill=card_bg, outline=card_bd, width=1)

        d.text((28, 78), "SOLAR WORLD CLOCK · EQUINOX", fill=(214, 176, 118), font=self.f_tiny)
        d.text((350, 78), "DAWNEDGE SUNGLASS CHARGE", fill=(214, 176, 118), font=self.f_tiny)
        d.text((668, 78), "0.8 HZ LANTERN BREATH · TWO-LIGHT", fill=(178, 144, 255), font=self.f_tiny)

        # Row 2: 16-shot timeline card (y=218..288)
        d.rounded_rectangle([16, 218, 944, 288], radius=10, fill=card_bg, outline=card_bd, width=1)
        d.text((28, 224), "16-SHOT TIMELINE  (S01–S16 · 88.000s · 2,112 FRAMES @ 24 FPS)", fill=(156, 166, 188), font=self.f_tiny)

        # Draw static 16-shot proportional bar
        bar_x0, bar_x1 = 28, 932
        bar_y0, bar_y1 = 244, 268
        total_f = 2112.0
        for s in self.shots:
            sx0 = bar_x0 + int(round((s["start_frame_1idx"] - 1) / total_f * (bar_x1 - bar_x0)))
            sx1 = bar_x0 + int(round(s["end_frame_1idx"] / total_f * (bar_x1 - bar_x0)))
            col = ACT_COLORS.get(s["act"], (130, 140, 160))
            dim_col = (int(col[0] * 0.42), int(col[1] * 0.42), int(col[2] * 0.42))
            d.rectangle([sx0 + 1, bar_y0, sx1 - 1, bar_y1], fill=dim_col, outline=(28, 32, 44), width=1)
            lbl = s["shot_id"][1:]  # "01".."16"
            if sx1 - sx0 >= 24:
                d.text((sx0 + 4, bar_y0 + 5), lbl, fill=(215, 220, 232), font=self.f_tiny_reg)

        # Milestone ticks under timeline
        for mf, mtxt, mcol in [
            (1512, "f1512 Contact", (242, 179, 91)),
            (1817, "f1817 #FFF3D6", (255, 243, 214)),
            (1921, "f1921 Sunset", (192, 148, 255)),
        ]:
            mx = bar_x0 + int(round((mf - 1) / total_f * (bar_x1 - bar_x0)))
            d.line([(mx, bar_y0 - 2), (mx, bar_y1 + 3)], fill=mcol, width=2)
            # Offset label cleanly so f1817 and f1921 don't collide
            lx = mx - 32 if mf == 1512 else (mx - 62 if mf == 1817 else mx + 4)
            lx = min(lx, 865)
            d.text((lx, 271), mtxt, fill=mcol, font=self.f_tiny_reg)

        # Act legend right side of timeline header
        act_leg = [("ACT I", ACT_COLORS["Act I"]), ("II", ACT_COLORS["Act II"]), ("III", ACT_COLORS["Act III"]), ("IV", ACT_COLORS["Act IV"]), ("V", ACT_COLORS["Act V"])]
        lx = 698
        for al, ac in act_leg:
            d.rectangle([lx, 227, lx + 8, 235], fill=ac)
            d.text((lx + 11, 224), al, fill=(170, 178, 196), font=self.f_tiny_reg)
            lx += 48 if al == "ACT I" else 42

        # Row 3: Dialogue subtitle readout frame (y=298..382)
        d.rounded_rectangle([16, 298, 944, 382], radius=10, fill=(13, 15, 23), outline=(56, 52, 76), width=1)

        # Row 4: Compact V1 vs V2 vs V3 Comparison Matrix (y=392..526)
        d.rounded_rectangle([16, 392, 944, 526], radius=10, fill=card_bg, outline=card_bd, width=1)
        d.rectangle([17, 393, 943, 417], fill=(22, 26, 39))
        d.line([(16, 417), (944, 417)], fill=(45, 52, 70), width=1)

        cols = [
            (28, "TRACK / ENGINE"),
            (282, "CORE ARCHITECTURE"),
            (500, "RENDER / GEN"),
            (618, "EST. API COST"),
            (726, "QA VERDICT & ROLE"),
        ]
        for cx, ch in cols:
            d.text((cx, 399), ch, fill=(168, 178, 200), font=self.f_tbl_hdr)

        rows = [
            ((242, 179, 91), "V1 · Omni 1.2 Flash V2V", "1:1 Opus Video Restyle + Style Refs", "~25m cloud", "~$10–13", f"PASS (0 Freeze) · 1:1 Blocking"),
            ((155, 107, 255), "V2 · Nano 2.1 + Omni I2V", "2K Live Keyframes -> 2-Frame I2V", "~45m cloud", "~$11–12", f"PASS (0 Freeze) · Flagship 65mm"),
            ((255, 243, 214), "V3 · WebGL2 / GLSL Code", "Deterministic clock.py + Vector HUD", "6.3m RTX2070", "$0.00 API", f"PASS (L2 Exact) · 1px Precision"),
        ]
        for i, (dot, name, arch, spd, cost, verdict) in enumerate(rows):
            ry = 423 + i * 27
            if i > 0:
                d.line([(24, ry - 3), (936, ry - 3)], fill=(30, 35, 48), width=1)
            d.ellipse([28, ry + 5, 36, ry + 13], fill=dot)
            d.text((42, ry + 1), name, fill=(238, 242, 250), font=self.f_tbl_bold)
            d.text((282, ry + 1), arch, fill=(192, 200, 216), font=self.f_tbl_row)
            d.text((500, ry + 1), spd, fill=(182, 192, 212), font=self.f_sm_mono)
            d.text((618, ry + 1), cost, fill=(232, 210, 155) if cost != "$0.00 API" else (142, 224, 168), font=self.f_sm_mono)
            d.text((726, ry + 1), verdict, fill=dot, font=self.f_tbl_bold)

        # Footer strip inside matrix card
        d.line([(24, 504), (936, 504)], fill=(38, 44, 58), width=1)
        d.text(
            (28, 507),
            "SHARED BROADCAST AUDIO: Lyria 3.5 Score + Gemini 3.8 Korean Chorus TTS + 48kHz SciPy Foley  |  -14.8 LUFS · -2.3 dBTP · ~$0.37",
            fill=(146, 156, 178),
            font=self.f_tiny_reg,
        )

        return img

    def render_frame(self, frame_1idx: int) -> Image.Image:
        st = compute_clock_state(frame_1idx, self.shots)
        img = self.base.copy()
        d = ImageDraw.Draw(img)

        shot = st["shot"]
        act = shot["act"]
        act_col = ACT_COLORS.get(act, (242, 179, 91))

        # --- HEADER RIGHT: Active Act/Shot + Timecode ---
        badge_txt = f"{act.upper()} · {shot['shot_id']}"
        d.rounded_rectangle([476, 12, 574, 34], radius=6, fill=(int(act_col[0] * 0.25), int(act_col[1] * 0.25), int(act_col[2] * 0.25)), outline=act_col, width=1)
        d.text((486, 16), badge_txt, fill=act_col, font=self.f_tiny)
        d.text((584, 12), f"{shot['title_ko']} / {shot['title_en']}", fill=(242, 244, 250), font=self.f_shot)
        tc_min = int(st["t"] // 60)
        tc_sec = st["t"] - tc_min * 60.0
        d.text((584, 36), f"TC {tc_min:02d}:{tc_sec:05.2f}   |   FRAME {frame_1idx:04d} / 2112   |   24.000 FPS", fill=(162, 172, 194), font=self.f_sm_mono)

        # --- CARD 1 (Left): Solar World Clock + Animated Sun Disc over 1.5° Western Ridge ---
        m = st["m"]
        m_str = f"T-{m:05.2f}m" if m >= 0 else f"T+{abs(m):04.2f}m"
        m_col = (255, 243, 214) if abs(m) < 0.05 else ((242, 179, 91) if m > 0 else (155, 165, 225))
        d.text((28, 97), m_str, fill=m_col, font=self.f_big_mono)

        # Mini horizon viewport (x=194..316, y=96..166)
        vx0, vy0, vx1, vy1 = 194, 96, 316, 166
        # Sky tint shifts with m
        sky_u = max(0.0, min(1.0, m / 24.0))
        sky_top = (int(18 + 52 * sky_u), int(16 + 40 * sky_u), int(38 + 44 * sky_u))
        sky_bot = (int(28 + 165 * sky_u), int(24 + 98 * sky_u), int(48 + 42 * sky_u))
        for yy in range(vy0, vy1):
            frac = (yy - vy0) / max(1, (vy1 - vy0))
            rc = int(sky_top[0] + (sky_bot[0] - sky_top[0]) * frac)
            gc = int(sky_top[1] + (sky_bot[1] - sky_top[1]) * frac)
            bc = int(sky_top[2] + (sky_bot[2] - sky_top[2]) * frac)
            d.line([(vx0, yy), (vx1, yy)], fill=(rc, gc, bc))

        # Ridge sits at y_ridge = vy1 - 18 (represents 1.5° elevation)
        y_ridge = vy1 - 18
        # Map altitude 1.5°..7.5° -> y_ridge..vy0+12
        sun_cx = (vx0 + vx1) // 2
        deg_to_px = 7.2  # pixels per degree
        sun_r = max(6, int(round(0.265 * deg_to_px * 3.8)))  # visually legible 7-8px sun disc
        # When alt == 1.5° -> sun center sits right on y_ridge; when alt == 1.235° -> top limb hits y_ridge!
        # Scale so radius = 0.265° maps exactly to sun_r pixels near horizon, compressed smoothly above 2.5°
        if st["alt_deg"] <= 2.2:
            sun_cy = y_ridge - int(round((st["alt_deg"] - 1.5) / 0.265 * sun_r))
        else:
            sun_cy = y_ridge - int(round((2.2 - 1.5) / 0.265 * sun_r + (st["alt_deg"] - 2.2) * 4.4))
        sun_cy = max(vy0 + sun_r + 2, min(vy1 + sun_r + 6, sun_cy))

        if st["disc_frac"] > 0.001:
            # Soft halo + sun disc
            halo_col = (242, 179, 91) if m > 1.0 else (238, 128, 62)
            d.ellipse([sun_cx - sun_r - 5, sun_cy - sun_r - 5, sun_cx + sun_r + 5, sun_cy + sun_r + 5], fill=(int(halo_col[0] * 0.55), int(halo_col[1] * 0.45), int(halo_col[2] * 0.3)))
            disc_col = (255, 240, 198) if m > 1.5 else (255, 196, 112)
            d.ellipse([sun_cx - sun_r, sun_cy - sun_r, sun_cx + sun_r, sun_cy + sun_r], fill=disc_col)

        # Western ridge silhouette (#2A2630) occluding sun below 1.5°!
        ridge_pts = [
            (vx0, vy1), (vx0, y_ridge + 3), (vx0 + 28, y_ridge + 1),
            (sun_cx - 18, y_ridge), (sun_cx + 18, y_ridge),
            (vx1 - 22, y_ridge + 2), (vx1, y_ridge + 4), (vx1, vy1),
        ]
        d.polygon(ridge_pts, fill=(32, 28, 40))
        d.line([(vx0, y_ridge), (vx1, y_ridge)], fill=(96, 84, 108), width=1)
        d.rectangle([vx0, vy0, vx1, vy1], outline=(70, 76, 98), width=1)

        # Solar telemetry readout lines
        shd_txt = f"{st['shadow_m']:4.1f}m" if st["shadow_m"] is not None else "NIGHT"
        d.text((28, 134), f"ALT  {st['alt_deg']:+5.2f}°", fill=(224, 228, 238), font=self.f_med_mono)
        d.text((28, 153), f"TEMP {st['kelvin']} K", fill=(238, 188, 122), font=self.f_med_mono)
        d.text((28, 176), f"DISC {int(round(st['disc_frac'] * 100)):3d}%   |   RIA SHD {shd_txt}   |   RIDGE 1.50°", fill=(168, 178, 200), font=self.f_sm_mono)

        # --- CARD 2 (Center): Dawnedge Sunglass Charge Meter ---
        chg = st["charge"]
        chg_pct = chg * 100.0
        wg = st["white_gold_active"]
        chg_col = (255, 243, 214) if wg else ((255, 210, 122) if chg >= 0.70 else ((242, 179, 91) if chg > 0.01 else (141, 143, 148)))
        d.text((350, 97), f"{chg_pct:5.1f}%", fill=chg_col, font=self.f_big_mono)

        if wg:
            d.rounded_rectangle([490, 102, 632, 124], radius=5, fill=(92, 82, 54), outline=(255, 243, 214), width=1)
            d.text((499, 106), "PURE #FFF3D6 BLOOM", fill=(255, 243, 214), font=self.f_tiny)
        elif shot["shot_id"] == "S06" and frame_1idx >= 751:
            d.rounded_rectangle([490, 102, 632, 124], radius=5, fill=(58, 42, 36), outline=(210, 140, 100), width=1)
            d.text((505, 106), "SMOKE OCCLUDED", fill=(235, 175, 130), font=self.f_tiny)
        elif shot["shot_id"] == "S16":
            d.rounded_rectangle([490, 102, 632, 124], radius=5, fill=(32, 34, 52), outline=(140, 150, 195), width=1)
            d.text((505, 106), "DISCHARGED (+4.6m)", fill=(180, 190, 228), font=self.f_tiny)
        else:
            status_lbl = "OPTICAL RELAY" if shot["shot_id"] == "S14" else ("ABSORBING SUN" if chg > 0.001 else "UNCHARGED BLADE")
            d.text((496, 108), status_lbl, fill=(166, 174, 194), font=self.f_tiny)

        # Progress bar (x=350..632, y=136..158)
        bx0, by0, bx1, by1 = 350, 136, 632, 158
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=5, fill=(26, 30, 42), outline=(66, 72, 92), width=1)
        fill_w = int(round((bx1 - bx0 - 4) * chg))
        if fill_w > 0:
            # Horizontal ramp from #8D8F94 -> #F2B35B -> #FFD27A -> #FFF3D6 (only if wg)
            for dx in range(fill_w):
                frac = dx / max(1, (bx1 - bx0 - 4))
                if wg:
                    c = (255, 243, 214)
                elif frac < 0.45:
                    c = (224, 162, 78)
                else:
                    c = (255, 210, 122)
                d.line([(bx0 + 2 + dx, by0 + 2), (bx0 + 2 + dx, by1 - 2)], fill=c)

        # Milestone notch marks on charge bar (44%, 57%, 71%, 76%)
        for notch in [0.44, 0.57, 0.71, 0.76]:
            nx = bx0 + 2 + int(round((bx1 - bx0 - 4) * notch))
            d.line([(nx, by0), (nx, by1)], fill=(12, 14, 20), width=1)
        d.text((350, 166), "0%   44%(S06)   57%   71%   76%   100%(f1817)", fill=(145, 154, 175), font=self.f_tiny_reg)
        # Key physics status line
        if frame_1idx == 1512 or (1508 <= frame_1idx <= 1524):
            ev_txt, ev_col = "★ f1512 CONTACT: X=54.00m (WARD OFF)", (242, 179, 91)
        elif 1817 <= frame_1idx <= 1872:
            ev_txt, ev_col = "★ f1817 FIRST PURE WHITE-GOLD #FFF3D6", (255, 243, 214)
        elif 1921 <= frame_1idx <= 1957:
            ev_txt, ev_col = "★ f1921 SUNSET CLASH (m=0.00 · VOID)", (255, 243, 214)
        elif frame_1idx >= 2041:
            ev_txt, ev_col = "★ S16 CRACK > z=258m (3x SUN FLARE)", (242, 199, 118)
        else:
            ev_txt, ev_col = "MONOTONIC: NO #FFF3D6 BEFORE f1817", (152, 162, 184)
        d.text((350, 184), ev_txt, fill=ev_col, font=self.f_tiny)

        # --- CARD 3 (Right): 0.8 Hz Lantern Breath Oscilloscope + Two-Light Ratio ---
        ox0, oy0, ox1, oy1 = 668, 98, 932, 154
        d.rounded_rectangle([ox0, oy0, ox1, oy1], radius=6, fill=(14, 13, 24), outline=(64, 52, 96), width=1)
        mid_y = (oy0 + oy1) // 2
        d.line([(ox0 + 4, mid_y), (ox1 - 4, mid_y)], fill=(40, 36, 62), width=1)

        pts = []
        t_ref = 1343 / 24.0  # Exact peak at f1344 (§9.2)
        for ix in range(ox0 + 6, ox1 - 6, 3):
            dt = ((ix - (ox1 - 6)) / float(ox1 - ox0 - 12)) * 2.5  # 2.5s history window
            ts = st["t"] + dt
            if st["chaos_lantern"]:
                val = 0.72 * math.sin(2.0 * math.pi * 4.3 * ts) * math.cos(2.0 * math.pi * 1.9 * ts) + 0.25 * math.sin(2.0 * math.pi * 11.0 * ts)
            else:
                val = math.cos(2.0 * math.pi * 0.8 * (ts - t_ref))
            py = int(round(mid_y - val * 19.0))
            pts.append((ix, py))
        wave_col = (255, 224, 160) if st["chaos_lantern"] else ((218, 176, 255) if st["ward_active"] else (155, 107, 255))
        if len(pts) >= 2:
            d.line(pts, fill=wave_col, width=2)

        # Live pulse dot at right end
        if pts:
            lx, ly = pts[-1]
            d.ellipse([lx - 4, ly - 4, lx + 4, ly + 4], fill=(230, 214, 255))

        pulse_txt = "CHAOS (LOCK BROKEN)" if st["chaos_lantern"] else ("WARD ARC ACTIVE" if st["ward_active"] else "0.80 HZ LOCKED (48 BPM)")
        d.text((668, 159), pulse_txt, fill=wave_col, font=self.f_tiny)

        # Two-light Gold vs Violet ratio bar (labels cleanly above/below bar for 100% contrast at any %)
        gx0, gy0, gx1, gy1 = 668, 178, 932, 189
        split_x = gx0 + int(round((gx1 - gx0) * st["gold_share"]))
        if split_x > gx0:
            d.rectangle([gx0, gy0, split_x, gy1], fill=(242, 179, 91))
        if split_x < gx1:
            d.rectangle([split_x, gy0, gx1, gy1], fill=(138, 92, 255))
        d.line([(gx0 + (gx1 - gx0) // 2, gy0 - 2), (gx0 + (gx1 - gx0) // 2, gy1 + 2)], fill=(255, 255, 255), width=1)
        g_pct = int(round(st["gold_share"] * 100))
        d.text((gx0, gy1 + 3), f"SUN {g_pct}%", fill=(242, 192, 112), font=self.f_tiny)
        v_txt = f"VIOLET {100 - g_pct}%"
        vb = d.textbbox((0, 0), v_txt, font=self.f_tiny)
        d.text((gx1 - (vb[2] - vb[0]), gy1 + 3), v_txt, fill=(192, 158, 255), font=self.f_tiny)

        # --- ROW 2: Highlight Active Shot & Playhead on 16-Shot Timeline ---
        bar_x0, bar_x1 = 28, 932
        bar_y0, bar_y1 = 244, 268
        sx0 = bar_x0 + int(round((shot["start_frame_1idx"] - 1) / 2112.0 * (bar_x1 - bar_x0)))
        sx1 = bar_x0 + int(round(shot["end_frame_1idx"] / 2112.0 * (bar_x1 - bar_x0)))
        d.rectangle([sx0 + 1, bar_y0, sx1 - 1, bar_y1], fill=act_col, outline=(255, 255, 255), width=1)
        if sx1 - sx0 >= 24:
            d.text((sx0 + 4, bar_y0 + 5), shot["shot_id"][1:], fill=(14, 16, 22), font=self.f_tiny)

        px = bar_x0 + int(round((frame_1idx - 1) / 2111.0 * (bar_x1 - bar_x0)))
        d.line([(px, bar_y0 - 4), (px, bar_y1 + 4)], fill=(255, 255, 255), width=2)
        d.polygon([(px - 4, bar_y0 - 6), (px + 4, bar_y0 - 6), (px, bar_y0 - 1)], fill=(255, 243, 214))

        # --- ROW 3: Synchronized Korean + English Dialogue Subtitle Readout ---
        active_cue = None
        for cue in self.cues:
            if cue["start"] <= st["t"] <= cue["end"]:
                active_cue = cue
                break

        if active_cue is not None:
            spk_label, spk_col = SPEAKER_META.get(active_cue["speaker"], (active_cue["speaker"].upper(), (220, 226, 240)))
            d.rounded_rectangle([28, 307, 28 + 165, 326], radius=4, fill=(int(spk_col[0] * 0.2), int(spk_col[1] * 0.2), int(spk_col[2] * 0.2)), outline=spk_col, width=1)
            d.text((36, 309), spk_label, fill=spk_col, font=self.f_tiny)
            ko_col = (244, 220, 248) if active_cue["speaker"] == "seluan" else (246, 248, 252)
            en_col = (206, 184, 218) if active_cue["speaker"] == "seluan" else (182, 192, 210)
            # Center Korean + English cleanly
            kb = d.textbbox((0, 0), active_cue["ko"], font=self.f_sub_ko)
            eb = d.textbbox((0, 0), active_cue["en"], font=self.f_sub_en)
            kx = (self.W - (kb[2] - kb[0])) // 2
            ex = (self.W - (eb[2] - eb[0])) // 2
            d.text((kx, 325), active_cue["ko"], fill=ko_col, font=self.f_sub_ko)
            d.text((ex, 355), active_cue["en"], fill=en_col, font=self.f_sub_en)
        else:
            badge, ko_line, en_line, acol = ambient_caption_for_frame(frame_1idx, st)
            d.text((30, 308), badge, fill=acol, font=self.f_tiny)
            kb = d.textbbox((0, 0), ko_line, font=self.f_shot)
            eb = d.textbbox((0, 0), en_line, font=self.f_sub_en)
            kx = (self.W - (kb[2] - kb[0])) // 2
            ex = (self.W - (eb[2] - eb[0])) // 2
            d.text((kx, 328), ko_line, fill=(212, 218, 232), font=self.f_shot)
            d.text((ex, 354), en_line, fill=(144, 154, 174), font=self.f_sub_en)

        return img


def generate_3track_overlay_png(out_png: str):
    """
    Generate 1920x1080 RGBA PNG overlay for FINAL_COMPARISON_3TRACK_1080p.mp4:
      - Hairline crosshair quadrant dividers
      - Top-Left (V1) & Top-Right (V2) sleek pills strictly inside top 69px matte (y=15..51)
      - Bottom-Left (V3) compact 2-line pill strictly x=12..268 inside top 69px matte (keeping V3 HUD 100% clear)
      - Bottom-Right (Dashboard) needs NO badge overlay (it renders its own live header)
    """
    W, H = 1920, 1080
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    div_color = (180, 165, 140, 78)
    draw.rectangle([959, 0, 960, H], fill=div_color)
    draw.rectangle([0, 539, W, 540], fill=div_color)

    font_tag = load_font(17, bold=True)
    font_desc = load_font(16, bold=False)
    font_v3_top = load_font(13, bold=True)
    font_v3_bot = load_font(12, bold=False)

    # Top-Left: V1, Top-Right: V2
    top_pills = [
        (0, 0, "V1", "Gemini Omni 1.2 Flash (Live-Action V2V)", (242, 179, 91), (242, 179, 91, 175)),
        (960, 0, "V2", "Nano Banana 2.1 + Omni 1.2 Flash (Live-Action I2V)", (155, 107, 255), (155, 107, 255, 175)),
    ]
    pill_h, pad_l, pad_r, dot_r = 36, 14, 16, 5
    for qx, qy, tag, desc, dot_rgb, border_rgba in top_pills:
        full_tag = f"{tag} · "
        tb_tag = draw.textbbox((0, 0), full_tag, font=font_tag)
        tb_desc = draw.textbbox((0, 0), desc, font=font_desc)
        w_tag = tb_tag[2] - tb_tag[0]
        w_desc = tb_desc[2] - tb_desc[0]
        pill_w = pad_l + (dot_r * 2 + 10) + w_tag + w_desc + pad_r
        px, py = qx + 14, qy + 15
        draw.rounded_rectangle([px, py, px + pill_w, py + pill_h], radius=18, fill=(10, 12, 18, 228), outline=border_rgba, width=1)
        cx, cy = px + pad_l + dot_r, py + pill_h // 2
        draw.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r], fill=(*dot_rgb, 255))
        tx = px + pad_l + dot_r * 2 + 10
        ty_tag = py + (pill_h - (tb_tag[3] - tb_tag[1])) // 2 - tb_tag[1] - 1
        ty_desc = py + (pill_h - (tb_desc[3] - tb_desc[1])) // 2 - tb_desc[1] - 1
        draw.text((tx, ty_tag), full_tag, fill=(*dot_rgb, 255), font=font_tag)
        draw.text((tx + w_tag, ty_desc), desc, fill=(238, 240, 246, 255), font=font_desc)

    # Bottom-Left: V3 compact 2-line pill strictly x=12..268 (< 285)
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
    px, py = 12, 551
    dot_rgb = (255, 243, 214)
    draw.rounded_rectangle([px, py, px + v3_pill_w, py + v3_pill_h], radius=12, fill=(10, 12, 18, 242), outline=(255, 243, 214, 175), width=1)
    cx, cy = px + 12 + v3_dot_r, py + 14
    draw.ellipse([cx - v3_dot_r, cy - v3_dot_r, cx + v3_dot_r, cy + v3_dot_r], fill=(*dot_rgb, 255))
    tx = px + 12 + v3_dot_r * 2 + 8
    draw.text((tx, py + 5), line1_tag, fill=(*dot_rgb, 255), font=font_v3_top)
    draw.text((tx + (tb1t[2] - tb1t[0]), py + 5), line1_rest, fill=(238, 240, 246, 255), font=font_v3_top)
    draw.text((tx, py + 23), line2, fill=(190, 198, 214, 255), font=font_v3_bot)

    img.save(out_png)
    print(f"[3TRACK-OVERLAY] Saved {out_png}")


def render_dashboard_video(renderer: DashboardRenderer, out_mp4: str, total_frames: int = 2112):
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "warning",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", "960x540", "-pix_fmt", "rgb24", "-r", "24",
        "-i", "pipe:0",
        "-c:v", "libx264", "-crf", "14", "-preset", "fast",
        "-pix_fmt", "yuv420p", "-r", "24", "-frames:v", str(total_frames),
        out_mp4,
    ]
    print(f"[DASHBOARD] Piping {total_frames} frames (960x540 @ 24fps) to {out_mp4} ...")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for f in range(1, total_frames + 1):
            im = renderer.render_frame(f)
            proc.stdin.write(im.tobytes())
            if f % 400 == 0 or f == total_frames:
                print(f"  [DASHBOARD] {f}/{total_frames} frames piped")
    finally:
        proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Dashboard FFmpeg encode failed with code {rc}")
    print(f"[DASHBOARD] Done: {out_mp4}")


def render_preview_sheet(renderer: DashboardRenderer, out_png: str):
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    sample_frames = [205, 1512, 1817, 1921]
    sheet = Image.new("RGB", (1920, 1080), (6, 8, 12))
    for idx, fnum in enumerate(sample_frames):
        r, c = divmod(idx, 2)
        im = renderer.render_frame(fnum)
        sheet.paste(im, (c * 960, r * 540))
    sheet.save(out_png)
    print(f"[PREVIEW] Saved 4-up dashboard preview: {out_png}")


def compose_3track(v1: str, v2: str, v3: str, dash_mp4: str, audio_m4a: str, out_mp4: str, crf: int = 15):
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    overlay_png = os.path.join(os.path.dirname(out_mp4), "_3track_badges_1080p.png")
    generate_3track_overlay_png(overlay_png)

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
        "-i", v1,
        "-i", v2,
        "-i", v3,
        "-i", dash_mp4,
        "-i", overlay_png,
        "-i", audio_m4a,
        "-filter_complex", fc,
        "-map", "[vout]",
        "-map", "5:a:0",
        "-c:v", "libx264", "-crf", str(crf), "-preset", "medium",
        "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-r", "24", "-frames:v", "2112",
        "-c:a", "copy", "-shortest", "-movflags", "+faststart",
        out_mp4,
    ]
    print(f"[3TRACK-COMP] Composing {out_mp4} ...")
    subprocess.run(cmd, check=True)
    print(f"[3TRACK-COMP] Done: {out_mp4}")


def main():
    ap = argparse.ArgumentParser(description="Zero-Crop 3-Track Comparison + Live Telemetry Dashboard Composer")
    ap.add_argument("--v1", default=os.path.join(BASE, "02_track_v1_v2v", "V1_omni_v2v_photoreal.mp4"))
    ap.add_argument("--v2", default=os.path.join(BASE, "03_track_v2_i2v", "V2_nano_omni_i2v_cinematic.mp4"))
    ap.add_argument("--v3", default=os.path.join(BASE, "04_track_v3_webgl", "V3_code_webgl_graphic_cinema.mp4"))
    ap.add_argument("--audio", default=DEFAULT_AUDIO)
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    ap.add_argument("--ass", default=DEFAULT_ASS)
    ap.add_argument("--out", default=os.path.join(OUT_DIR, "FINAL_COMPARISON_3TRACK_1080p.mp4"))
    ap.add_argument("--preview-only", action="store_true", help="Render only 4-up dashboard preview PNG")
    ap.add_argument("--dashboard-only", action="store_true", help="Render only _dashboard_960x540.mp4")
    ap.add_argument("--reuse-dashboard", action="store_true", help="Reuse existing _dashboard_960x540.mp4")
    ap.add_argument("--crf", type=int, default=15)
    args = ap.parse_args()

    manifest = json.load(open(args.manifest, "r", encoding="utf-8"))
    shots = manifest["shots"]
    cues = load_ass_cues(args.ass)
    renderer = DashboardRenderer(shots, cues)

    if args.preview_only:
        preview_png = os.path.join(OUT_DIR, "audits", "3track_dashboard_preview_4up.png")
        render_preview_sheet(renderer, preview_png)
        return

    dash_mp4 = os.path.join(os.path.dirname(args.out), "_dashboard_960x540.mp4")
    if not (args.reuse_dashboard and os.path.exists(dash_mp4)):
        render_dashboard_video(renderer, dash_mp4, total_frames=2112)

    if args.dashboard_only:
        return

    for p in [args.v1, args.v2, args.v3, dash_mp4, args.audio]:
        if not os.path.exists(p):
            print(f"ERROR: Missing input: {p}", file=sys.stderr)
            sys.exit(2)

    compose_3track(args.v1, args.v2, args.v3, dash_mp4, args.audio, args.out, crf=args.crf)


if __name__ == "__main__":
    main()
