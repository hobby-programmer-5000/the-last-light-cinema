# The Last Light (마지막 볕) · Multi-Track Cinema Remaster

<p>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT" /></a>
  <a href="https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/tag/v1.0.0"><img src="https://img.shields.io/badge/Release-v1.0.0%20(8%C3%97%201080p%20Masters)-10b981.svg" alt="Release v1.0.0" /></a>
  <img src="https://img.shields.io/badge/Format-1920%C3%971080%20%40%2024fps%20%C2%B7%2088.0s%20%C2%B7%202.39%3A1-334155.svg" alt="Format" />
  <a href="https://github.com/claude"><img src="https://img.shields.io/badge/Original%20Draft-Claude%20Opus-d97757.svg" alt="Claude Opus" /></a>
  <a href="https://github.com/antigravity-bot"><img src="https://img.shields.io/badge/Remaster%20%26%20QA-Google%20Antigravity-4285f4.svg" alt="Google Antigravity" /></a>
</p>

<p>
  <img src="https://github.com/hobby-programmer-5000.png?size=48" width="24" height="24" align="absmiddle" alt="hobby-programmer-5000" />
  <a href="https://github.com/hobby-programmer-5000"><code>@hobby-programmer-5000</code></a>
  &nbsp;×&nbsp;
  <img src="https://github.com/claude.png?size=48" width="24" height="24" align="absmiddle" alt="claude" />
  <a href="https://github.com/claude"><code>@claude</code></a> <sub>(Claude Opus — Original Draft)</sub>
  &nbsp;×&nbsp;
  <img src="https://github.com/antigravity-bot.png?size=48" width="24" height="24" align="absmiddle" alt="antigravity-bot" />
  <a href="https://github.com/antigravity-bot"><code>@antigravity-bot</code></a> <sub>(Google Antigravity — Multi-Track Remaster &amp; Audio/QA)</sub>
</p>

해가 서쪽 능선 뒤로 넘어가기 전 마지막 24분. 용사 **리아 탄(Ria Tann)**이 오늘의 마지막 햇살을 볕유리 검 **새벽날(Dawnedge)**에 모아 색을 먹는 등불의 심지가 된 마왕 **셀루안(Seluan)**에게 꽂아야 하는 88초 단편 영화 ***마지막 볕 (The Last Light)*** 의 멀티트랙 리마스터·사운드트랙·시네마 QA 벤치마크 저장소입니다.

이 프로젝트는 **Claude Opus와 함께 제작한 MIT 라이선스 Blender v2 무음 초안 및 `film/clock.py` 수학 설계서([`source_prompt_pack.md`](./00_constitution/source_prompt_pack.md), §1–§13)** 를 그대로 계승하면서, 동일한 88.0초(2,112프레임 · 16샷 · 2.39:1) 타임라인을 **세 가지 병렬 제작 패러다임**으로 고도화했습니다.

- **V1 · Live-Action V2V (`gemini-omni-1.2-flash`)** — 원작 16샷 클립과 4장 스타일-락 바이블을 결합한 1:1 블로킹 실사 리마스터
- **V2 · Live-Action I2V (`gemini-nano-banana-2.1` + `gemini-omni-1.2-flash`)** — 38장 2K 실사 키프레임 설계 후 2프레임 보간으로 완성한 65mm IMAX급 극장 마스터
- **V3 · Deterministic WebGL2/GLSL (`Three.js` + `clock.py` Math + World Clock HUD)** — API 비용 `$0.00`, `L2 MAE <= 0.0019`의 1픽셀 정밀 절차적 그래픽 시네마
- **Shared Broadcast Audio (`Lyria 3.5` + `Gemini 3.8 Flash TTS` + `SciPy` Foley)** — 무음이었던 원작에 프레임 동기화 스코어, 한국어 성우 대사 및 마왕 3중창 코러스, 88초 폴리, 한/영 `.ass` 자막을 새로 구축 (`-14.8 LUFS` / `-2.3 dBTP`)

> **전체 1080p MP4 마스터 8종 + 마스터 오디오 + 원작 무음 초안 다운로드:** [Release v1.0.0](https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/tag/v1.0.0)

---

## 3-Track Comparison + 24fps Live Telemetry 미리보기

`FINAL_COMPARISON_3TRACK_1080p.mp4`는 **V1(좌상), V2(우상), V3(좌하)** 세 트랙을 크롭 없는 2.39:1 원본 비율 그대로 동시 재생하고, **우측 하단**에 `clock.py` 기반 24fps 라이브 텔레메트리 대시보드(남은 일몰 시각 `m`, 태양 원반 하강, 리아의 그림자 길이 `54.0 m`, 새벽날 충전 게이지, `0.80 Hz` 등불 호흡 오실로스코프, 한/영 자막, 비용/성능 매트릭스)를 동기화했습니다.

![3-Track Critical Frames Zoom (f1512 Contact, f1817 White-Gold Bloom, f1921 Sunset Clash, S16 Twilight)](./assets/comparison_3track_critical_zoom.jpg)

<details>
<summary>전체 16샷 + 핵심 4프레임(20업) 3-Track 비교 시트 보기</summary>

![3-Track 16-Shot + Critical Frames Contact Sheet](./assets/comparison_3track_16shots.jpg)

</details>

<details>
<summary>V0(원작 Blender+사운드) 포함 4-Way 2×2 쇼다운 20업 시트 보기</summary>

![4-Way 2x2 Showdown 16-Shot Contact Sheet](./assets/showdown_4way_16shots.jpg)

</details>

---

## Release v1.0.0 다운로드 마스터 (All QA-Passed)

모든 최종 마스터는 독립 QA 감사 스크립트([`05_qa_master/audit_track.py`](./05_qa_master/audit_track.py))로 `1920×1080 @ 24.000 fps`, 정확히 `2,112`프레임(`88.0000 s`), `0` 스턱 프레임, `-14.8 LUFS` / `-2.3 dBTP`, 순수 `#000000` 138px 상하 레터박스 매트를 검증했습니다.

| 파일 (Direct Download) | 역할 / 버전 | 용량 | 비트레이트 | QA 판정 (`05_qa_master/QA_REPORT.md`) |
|---|---|---:|---:|---|
| [`FINAL_COMPARISON_3TRACK_1080p.mp4`](https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/download/v1.0.0/FINAL_COMPARISON_3TRACK_1080p.mp4) | **3-Track 비교 (V1+V2+V3) + 24fps 라이브 텔레메트리 대시보드** | 116.88 MiB | 11.1 Mbps | **PASS** (`0` freeze) |
| [`FINAL_SHOWDOWN_2x2_1080p.mp4`](https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/download/v1.0.0/FINAL_SHOWDOWN_2x2_1080p.mp4) | **4-Way 2×2 쇼다운 (V0 + V1 + V2 + V3)** | 118.59 MiB | 11.3 Mbps | **PASS** (`0` freeze) |
| [`FINAL_V2_nano_omni_i2v_cinematic_sub.mp4`](https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/download/v1.0.0/FINAL_V2_nano_omni_i2v_cinematic_sub.mp4) | **V2 플래그십 극장 마스터 (Nano Banana 2.1 + Omni I2V, 자막판)** | 168.04 MiB | 16.0 Mbps | **PASS** (`9.8/10` · `0` freeze) |
| [`FINAL_V2_nano_omni_i2v_cinematic_clean.mp4`](https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/download/v1.0.0/FINAL_V2_nano_omni_i2v_cinematic_clean.mp4) | V2 플래그십 극장 마스터 (무자막 클린판) | 153.38 MiB | 14.6 Mbps | **PASS** (`9.8/10` · `0` freeze) |
| [`FINAL_V1_omni_v2v_photoreal_sub.mp4`](https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/download/v1.0.0/FINAL_V1_omni_v2v_photoreal_sub.mp4) | **V1 실사 V2V 리마스터 (Omni 1.2 Flash, 자막판)** | 107.40 MiB | 10.2 Mbps | **PASS** (`9.4/10` · `0` freeze) |
| [`FINAL_V1_omni_v2v_photoreal_clean.mp4`](https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/download/v1.0.0/FINAL_V1_omni_v2v_photoreal_clean.mp4) | V1 실사 V2V 리마스터 (무자막 클린판) | 112.06 MiB | 10.7 Mbps | **PASS** (`9.4/10` · `0` freeze) |
| [`FINAL_V3_code_webgl_graphic_cinema.mp4`](https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/download/v1.0.0/FINAL_V3_code_webgl_graphic_cinema.mp4) | **V3 코드 렌더 WebGL2/GLSL + World Clock HUD & 자막** | 371.58 MiB | 35.4 Mbps | **PASS** (`10.0/10` 수학 정합 · `0` stuck) |
| [`FINAL_V0_opus_enhanced_sub.mp4`](https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/download/v1.0.0/FINAL_V0_opus_enhanced_sub.mp4) | V0 원작 Claude Opus Blender v2 + 마스터 오디오 & 자막 | 136.59 MiB | 13.0 Mbps | **PASS** (`10.0/10` 기준선 · `0` stuck) |
| [`the_last_light_master_audio.m4a`](https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/download/v1.0.0/the_last_light_master_audio.m4a) | 공유 방송 규격 마스터 사운드트랙 (`48 kHz` AAC · `88.0000 s`) | 2.69 MiB | 256 kbps | **PASS** (`-14.8 LUFS` / `-2.3 dBTP`) |
| [`opus_draft_v2_silent.mp4`](https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/download/v1.0.0/opus_draft_v2_silent.mp4) | 원작 Claude Opus Blender v2 무음 초안 (원본 입력 기준선) | 17.06 MiB | — | **Reference Baseline** (`2,112f`) |

---

## 4-Version Benchmark Matrix (Post-Surgical Polish)

상세 측정 데이터와 전체 감사 리포트는 [`05_qa_master/QA_REPORT.md`](./05_qa_master/QA_REPORT.md) 및 `05_qa_master/audits/*/*_audit.json`에 보관되어 있습니다.

| 항목 | V0 · Opus Blender Draft + Audio | V1 · Omni 1.2 Flash (Live-Action V2V) | V2 · Nano Banana 2.1 + Omni (Live-Action I2V) | V3 · Code-Rendered WebGL2/GLSL |
|---|---|---|---|---|
| **파이프라인** | 원작 Blender EEVEE v2 + FFmpeg 필름 그레인·커브 + 공유 오디오·자막 | 원작 16샷 클립 + 스타일-락 레퍼런스 4장 → `gemini-omni-1.2-flash` 1080p V2V | Stage A: `gemini-nano-banana-2.1` 38장 2K 키프레임 → Stage B: `gemini-omni-1.2-flash` 17콜 2프레임 I2V | `Three.js + WebGL2 + GLSL` (`AgXToneMapping`, `UnrealBloomPass`, `clock.py` 수학, Canvas2D HUD) 헤드리스 Chromium 렌더 |
| **시각 완성도** | **7.4 / 10** — 강한 그래픽 실루엣, §12.4 CG 갑주·칼집 한계 유지 | **9.4 / 10** *(↑ from 9.2)* — 현무암·망치질 청동·연기 질감 + 절제된 S16 황혼 | **9.8 / 10** *(↑ from 9.7)* — **65mm IMAX 실사 최고점**, §12.4 약점 전면 해소 및 정면 S06 돌파·3잔상 햇발 | **8.9 / 10** — AI 플리커 0%, 1픽셀 정밀 타이포그래피와 실시간 솔라 월드클락 HUD |
| **§11.3 연속성** | **10.0 / 10** — 원작 `clock.py` 기준선 | **9.6 / 10** *(↑ from 9.1)* — 16샷 1:1 블로킹·`f1512` 접촉·`z=258m` S16 햇살 경계 | **9.9 / 10** *(↑ from 9.6)* — 전원 얼굴·머리 비노출, 정면 S06(`Gorvan→Ria→Siel→Ine`), `f1512`/`f1817`/`f1921` 정밀 정합 | **10.0 / 10** — 결정론적 `clock.py` 물리(`X=54.00m` 접촉, `m=0.00` 일몰, `L2 MAE <= 0.0019`) |
| **렌더 / 생성 시간** | **~1.5분** 로컬 후처리 *(원작 Blender v2: ~2.5–3시간)* | **1,491.3 s (`24.9분`)** 누적 클라우드 생성 (병렬 실행, 파일럿·폴리시 포함 22콜) | **~1,705 s** Stage A (38장 2K) + **~1,178 s** Stage B (17콜, S06 폴리시 포함, 병렬) | **376.26 s (`6.27분`)** 로컬 RTX 2070 (`5.61 fps`, 2워커 병렬) |
| **추정 API 비용** | **`$0.00`** 비디오 *(+ `~$0.37` 공유 오디오)* | **`~$9.15`** (1패스 88s @ `$0.104/s`) / **`~$12.9`** (파일럿·폴리시 포함) | **`~$11.0–$12.5`** (93s 생성 + 38장 2K 키프레임 + 공유 레퍼런스/오디오) | **`$0.00`** 비디오 (`0` API 호출, + `~$0.37` 공유 오디오) |

---

## 제작 배경 · 스타일 바이블 · 정밀 폴리시 기록

### 1. 원작 초안 계승 (`00_constitution/` · `00_source_slices/`)
원작 Claude Opus Blender v2 초안(`opus_draft_v2_silent.mp4`)을 16개 샷 클립과 첫/중간/끝 프레임으로 분해([`slice_opus_draft.py`](./00_source_slices/slice_opus_draft.py))하고, 태양 고도 `e(m) = 1.235° + 0.25°·m`, 그림자 접촉(`f1512`, `X = 54.0 m`), 순백금 개방(`f1817`, `#FFF3D6`), 일몰 정면 충돌(`f1921`, `m = 0.00`)을 전 트랙 공통 헌법([`world_bible.md`](./00_constitution/world_bible.md), [`spatial_contract.json`](./00_constitution/spatial_contract.json), [`shots_manifest.json`](./00_constitution/shots_manifest.json))으로 고정했습니다.

<details>
<summary>원작 Claude Opus Blender v2 초안 16샷 컨택트 시트 보기</summary>

![Original Claude Opus Blender v2 Draft Contact Sheet](./assets/opus_draft_contact_sheet.jpg)

</details>

### 2. 4장 스타일-락 바이블 (`gemini-nano-banana-2.1`)
V1(V2V)과 V2(I2V)가 동일한 65mm 아나모픽 실사 질감(풍화된 현무암 등롱성, 후드·박스투구로 얼굴을 완전히 가린 용사 파티 4인, 7.2 m 비늘망토 마왕 셀루안, 18 m 현무암 골렘)을 공유하도록 4장의 2K 스타일-락 바이블을 먼저 고정했습니다([`generate_style_refs.py`](./00_constitution/generate_style_refs.py)).

![Style-Lock Bible — Velkra Lanternhold, Heroes Party, Demon King Seluan, Cairn Golem & Faded Army](./assets/style_refs_bible.jpg)

### 3. QA 후 정밀 폴리시 패스 (Surgical Polish)
독립 QA 검토에서 발견된 두 샷의 연출 편차를 집중 수정해 4개 버전 전체의 1:1 정합을 맞췄습니다.

- **V2 · S06 정면 돌파 재설계:** 원작과 동일한 카메라 정면 후진 트래킹과 대열 순서(`Gorvan → Ria → Siel → Ine`), 100% 얼굴 비노출, `f751` 연기 일식, `f778` 활시위, `f785` 차가운 흰색 4갈래 섬광(`#F4F1FF`), `44%` 새벽날 충전을 키프레임부터 I2V까지 재렌더링했습니다.

![V2 S06 Surgical Polish 6-Frame Strip](./assets/polish_v2_s06_6frame.jpg)

- **V1 · S16 절제된 황혼 에필로그:** 과도한 폭발성 광원을 제거하고, 깊은 청남색 황혼, 정확한 `z = 258 m` 수평 햇살 경계, 3배 금빛 균열, 육각 등롱 우리 안에서만 격렬하게 요동치는 보라 불꽃, `f2101–2112` 완전 암전으로 교정했습니다.

![V1 S16 Surgical Polish 6-Frame Strip](./assets/polish_v1_s16_6frame.jpg)

---

## 공유 사운드트랙 & 프레임 동기화 검증 (`01_audio/` · `01_subtitles/`)

원작 무음 영상에 §9 사운드 큐 시트와 §10 한국어 대본을 프레임 단위로 신규 제작해 얹었습니다.
- **Music Stems (`Lyria 3.5`, [`generate_stems.py`](./01_audio/generate_stems.py)):** 4개 악장 스템(태양 드론, 96 BPM 전쟁북, 추격 오스티나토, 클라이맥스 합창)
- **Korean Dialogue & Seluan 3-Voice Chorus (`Gemini 3.8 Flash TTS`, [`generate_dialogue.py`](./01_audio/generate_dialogue.py)):** 용사 파티 4인 한국어 대사와 마왕 셀루안의 시차 3중창 코러스(`f1194`, `f1556`)
- **Procedural Foley (`SciPy`, [`generate_foley.py`](./01_audio/generate_foley.py)):** `0.80 Hz` 등불 숨소리, 칼집 금속음, 거울 방패 진동, `f1512` 건조한 유리 틱, `f1817` 수정 종소리, `f1921` 일몰 충격과 하드 컷

| 검증 구간 | §9 / §10 목표 규격 | 실측치 (`audit_track.py` / `ebur128`) | 판정 |
|---|---|---|---|
| Integrated Loudness (post-AAC) | `-14.0 ± 1.0 LUFS` | **`-14.8 LUFS`** (LRA `9.3 LU`) | **PASS** |
| True Peak (post-AAC) | `<= -2.0 dBTP` | **`-2.3 dBTP`** | **PASS** |
| 길이 / 샘플 수 (`48 kHz` stereo) | `88.0000 s` / `4,224,000` samples | **`88.0000 s` / `4,224,000` samples** | **PASS** |
| 접촉 직전 정적 (`62.45–62.90 s`, `f1512` 전) | `0.5 s` 완전 정적 | **`-143.25 dBFS` RMS** | **PASS** |
| 그림자 접촉 틱 (`62.93–63.08 s`, `f1512`) | 정확한 접촉 프레임 단일 유리 틱 | **`-18.03 dBFS` RMS** (peak `-2.49 dBFS`) | **PASS** |
| 순백금 개방 (`75.62–76.20 s`, `f1817`) | 영화에서 가장 밝은 수정 종 화음 | **`-14.57 dBFS` RMS** (peak `-2.89 dBFS`) | **PASS** |
| 일몰 충돌 (`79.95–80.06 s`, `f1921`) | 단일 프레임 초대형 충격 | **`-11.50 dBFS` RMS** | **PASS** |
| 화이트아웃 하드 컷 (`80.08–80.24 s`, `f1922–1926`) | 즉각 완전 무음 | **`-240.00 dBFS` RMS** | **PASS** |
| S16 엔딩 정적 (`87.60–88.00 s`, `f2101–2112`) | 페이드아웃과 함께 완전 무음 | **`-240.00 dBFS` RMS** | **PASS** |

---

## 저장소 구조

```text
the-last-light-cinema/
├── LICENSE                         # MIT License (Copyright (c) 2026 hobby-programmer-5000)
├── README.md                       # 프로젝트 개요, 비교 벤치마크 및 Release v1.0.0 안내
├── CONTRIBUTORS.md                 # 3자 공동 기여 역할 상세 문서
├── assets/                         # GitHub 전시용 고화질 JPEG 시트 7종
├── 00_constitution/                # 원작 Claude Opus 프롬프트 팩, World Bible, 공간·샷·타이밍 계약, 스타일-락 생성기
├── 00_source_slices/               # 원작 Blender v2 16샷 분해 스크립트 및 검증 리포트
├── 01_audio/                       # Lyria 3.5 스템, Gemini 3.8 TTS 대사, SciPy 폴리, EBU R128 마스터링, V0 빌더
├── 01_subtitles/                   # 한/영 SRT 및 레터박스 매트 전용 ASS 자막 생성기
├── 02_track_v1_v2v/                # Track V1: Gemini Omni 1.2 Flash 16샷 V2V 렌더러·정합 스티처·메타 로그
├── 03_track_v2_i2v/                # Track V2: Nano Banana 2.1 키프레임 + Omni 1.2 Flash I2V 렌더러·스티처
├── 04_track_v3_webgl/              # Track V3: Three.js + WebGL2/GLSL 엔진, clock.js, World Clock HUD, Chromium 렌더러
└── 05_qa_master/                   # 독립 QA 감사 스크립트, QA_REPORT.md, 감사 JSON, 3-Track / 4-Way 비교 합성기
```

---

## 로컬 실행 방법

### 공통 준비

- Python 3.11+, FFmpeg / FFprobe, Node.js 20+ (V3 렌더링 시 Chrome/Edge + Playwright)
- 원작 기준선 영상(`opus_draft_v2_silent.mp4`)과 마스터 음원(`the_last_light_master_audio.m4a`)은 [Release v1.0.0](https://github.com/hobby-programmer-5000/the-last-light-cinema/releases/tag/v1.0.0)에서 받아 각각 저장소 루트와 `01_audio/`에 배치할 수 있습니다.

### 1. Track V3 (WebGL2/GLSL + World Clock HUD · API 비용 `$0.00`)

```bash
cd 04_track_v3_webgl
npm install playwright three
# 16샷 + 핵심 3프레임 빠른 미리보기
npm run preview
# 전체 2,112프레임 1080p @ 24fps 렌더링 및 오디오 머징
npm run final
```

### 2. 공유 오디오 · 자막 · V0 베이스라인 재생성

```bash
pip install google-genai numpy scipy pillow
export GEMINI_API_KEY="your-api-key"

python 01_audio/generate_stems.py
python 01_audio/generate_dialogue.py
python 01_audio/generate_foley.py
python 01_audio/mix_and_master.py
python 01_subtitles/generate_subtitles.py
python 01_audio/build_v0_baselines.py
```

### 3. 스타일-락 바이블 · Track V1 (V2V) · Track V2 (I2V) · 비교 합성

```bash
python 00_source_slices/slice_opus_draft.py
python 00_constitution/generate_style_refs.py
python 00_constitution/build_shots_manifest.py

# Track V1 (Omni 1.2 Flash V2V)
python 02_track_v1_v2v/render_v2v.py
python 02_track_v1_v2v/conform_and_stitch.py

# Track V2 (Nano Banana 2.1 + Omni 1.2 Flash I2V)
python 03_track_v2_i2v/generate_keyframes.py
python 03_track_v2_i2v/render_i2v.py
python 03_track_v2_i2v/conform_and_stitch.py

# 3-Track + Live Telemetry 비교 영상 및 2×2 4-Way 쇼다운 합성
python 05_qa_master/compose_3track_comparison.py
python 05_qa_master/compose_showdown.py
```

---

## Contributors & Roles

세 기여자의 상세 역할은 [`CONTRIBUTORS.md`](./CONTRIBUTORS.md)에도 정리되어 있습니다.

| Contributor | Role | Scope |
|---|---|---|
| <img src="https://github.com/hobby-programmer-5000.png?size=64" width="28" height="28" align="absmiddle" alt="hobby-programmer-5000" /> [`@hobby-programmer-5000`](https://github.com/hobby-programmer-5000) | **Executive Producer & Human Director** | 작품 기획·연출 방향, 원작 초안 제공, 멀티트랙 비교 설계, S06/S16 정밀 폴리시 큐레이션 및 최종 MIT 배포 승인 |
| <img src="https://github.com/claude.png?size=64" width="28" height="28" align="absmiddle" alt="claude" /> [`@claude`](https://github.com/claude) *(Claude Opus)* | **Original Draft Architect** | 하일른(Hailn) / 벨크라 등롱성 세계관, 16샷 `film/clock.py` 수학 스크립트, Blender v2 무음 초안 및 전체 프롬프트 팩(§1–§13) |
| <img src="https://github.com/antigravity-bot.png?size=64" width="28" height="28" align="absmiddle" alt="antigravity-bot" /> [`@antigravity-bot`](https://github.com/antigravity-bot) *(Google Antigravity · Gemini 4 Neon + Media Stack)* | **Multi-Track Remaster, Audio & QA Engine** | 멀티에이전트 시네마 스웜 오케스트레이션, 스타일-락 바이블(`Nano Banana 2.1`), V1 V2V / V2 I2V 실사 리마스터(`Omni 1.2 Flash`), V3 WebGL2/GLSL 엔진, 공유 사운드트랙(`Lyria 3.5` + `Gemini 3.8 TTS` + SciPy Foley), 독립 시네마 QA 및 3-Track / 4-Way 비교 합성 |

---

## License

This project is released under the [MIT License](./LICENSE). Copyright (c) 2026 `hobby-programmer-5000`.

---

## References

- Google AI Studio — Gemini Omni Flash video generation (`gemini-omni-1.2-flash`): https://aistudio.google.com/docs/omni.md
- Google AI Studio — Gemini API pricing (`gemini-nano-banana-2.1`, `gemini-omni-1.2-flash`, `lyria-3.5`, `gemini-3.8-flash-tts`): https://aistudio.google.com/docs/pricing
- Google GenAI Python SDK (`google-genai`): https://github.com/googleapis/python-genai
- Three.js & WebGL2 Post-Processing (`AgXToneMapping`, `UnrealBloomPass`): https://threejs.org/
- FFmpeg filtergraph, ASS subtitles & EBU R128 loudness (`ebur128`): https://ffmpeg.org/documentation.html
- Playwright headless Chromium rendering: https://playwright.dev/
