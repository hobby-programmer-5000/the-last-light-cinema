// ============================================================================
// clock.js — Deterministic Solar World Clock, 16-Shot Manifest & Physics Math
// Direct mathematical port of "The Last Light (마지막 볕)" §3, §4, §8, §9.2, §10
// ============================================================================
import * as THREE from 'three';

export const FPS = 24;
export const TOTAL_FRAMES = 2112;
export const DURATION = TOTAL_FRAMES / FPS; // Exact 88.000s

export const CANVAS_W = 1920;
export const CANVAS_H = 1080;
export const ACTIVE_W = 1920;
export const ACTIVE_H = 804;
export const MATTE_TOP = 138;    // Y = 0..137 (138px pure #000000 matte)
export const MATTE_BOT = 138;    // Y = 942..1079 (138px pure #000000 matte)
export const ACTIVE_ASPECT = ACTIVE_W / ACTIVE_H; // 2.3880597 (~2.39:1)

export const SUN_RADIUS_DEG = 0.265;
export const RIDGE_ELEV_DEG = 1.500;
export const LANTERN_FREQ_HZ = 0.8;
export const CENSER_PERIOD_S = 3.475; // 2*pi*sqrt(3/9.81)

// Exact Blender Z-up (+X East, +Y North, +Z Up) -> Three.js Y-up (+X East, +Y Up, -Z North)
export function B(x, y, z, out = new THREE.Vector3()) {
  return out.set(x, z, -y);
}

export function BDir(dx, dy, dz, out = new THREE.Vector3()) {
  return out.set(dx, dz, -dy);
}

// Convert Blender 36mm horizontal-fit focal length (mm) to Three.js vertical FOV (deg) for 1920x804
export function focalLengthToVFov(focalMm, aspect = ACTIVE_ASPECT) {
  const hHalfTan = 18.0 / focalMm;
  const vHalfTan = hHalfTan / aspect;
  return (2.0 * Math.atan(vHalfTan) * 180.0) / Math.PI;
}

export function clamp(v, lo, hi) {
  return v < lo ? lo : v > hi ? hi : v;
}

export function lerp(a, b, t) {
  return a + (b - a) * t;
}

export function smoothstep(edge0, edge1, x) {
  const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
  return t * t * (3 - 2 * t);
}

export function smootherstep(edge0, edge1, x) {
  const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
  return t * t * t * (t * (t * 6 - 15) + 10);
}

// Deterministic PRNG (Mulberry32)
export function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function hash1(n) {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
  return s - Math.floor(s);
}

// 16-Shot Exact Manifest (§4.1 & §8)
// Frame numbers are 1-indexed (1..2112) matching source_prompt_pack.md
export const SHOTS = [
  { id: 'S01', act: 'ACT I',   actKr: '제1막 · 규모', titleEn: 'IGNITION',        titleKr: '점화',          startF: 1,    endF: 144,  mStart: 24.03,   peaks: [19, 49, 79, 109, 139],               previewF: 138 },
  { id: 'S02', act: 'ACT I',   actKr: '제1막 · 규모', titleEn: 'EMPTY BLADE',     titleKr: '빈 칼',         startF: 145,  endF: 288,  mStart: 22.00,   peaks: [169, 199, 229, 259],                 previewF: 208 },
  { id: 'S03', act: 'ACT II',  actKr: '제2막 · 격돌', titleEn: 'SPILLOVER',       titleKr: '쏟아짐',        startF: 289,  endF: 384,  mStart: 19.00,   peaks: [305, 335, 365],                      previewF: 356 },
  { id: 'S04', act: 'ACT II',  actKr: '제2막 · 격돌', titleEn: 'CONVERGENCE',     titleKr: '집광',          startF: 385,  endF: 504,  mStart: 17.00,   peaks: [405, 435, 465, 495],                 previewF: 446 },
  { id: 'S05', act: 'ACT II',  actKr: '제2막 · 격돌', titleEn: 'COLLISION',       titleKr: '격돌',          startF: 505,  endF: 720,  mStart: 15.00,   peaks: [525, 555, 585, 615, 645, 675, 705],  previewF: 642 },
  { id: 'S06', act: 'ACT III', actKr: '제3막 · 돌파', titleEn: 'SMOKE & FLARE',   titleKr: '연기와 섬광',   startF: 721,  endF: 840,  mStart: 11.00,   peaks: [740, 770, 800, 830],                 previewF: 784 },
  { id: 'S07', act: 'ACT III', actKr: '제3막 · 돌파', titleEn: 'FIRST PROOF',     titleKr: '첫 증명',       startF: 841,  endF: 960,  mStart: 8.50,    peaks: [860, 890, 920, 950],                 previewF: 912 },
  { id: 'S08', act: 'ACT III', actKr: '제3막 · 돌파', titleEn: 'THRESHOLD',       titleKr: '문턱',          startF: 961,  endF: 1056, mStart: 6.20,    peaks: [980, 1010, 1040],                    previewF: 1036 },
  { id: 'S09', act: 'ACT IV',  actKr: '제4막 · 대치', titleEn: 'DEMON KING',      titleKr: '마왕',          startF: 1057, endF: 1200, mStart: 4.20,    peaks: [1082, 1113, 1143, 1172],             previewF: 1184 },
  { id: 'S10', act: 'ACT IV',  actKr: '제4막 · 대치', titleEn: 'SHADOW FINGERS',  titleKr: '손가락',        startF: 1201, endF: 1320, mStart: 3.00,    peaks: [1221, 1250, 1280, 1311],             previewF: 1272 },
  { id: 'S11', act: 'ACT IV',  actKr: '제4막 · 대치', titleEn: 'STILLNESS & TOUCH', titleKr: '정적과 접촉', startF: 1321, endF: 1512, mStart: 2.49004, peaks: [1344, 1374, 1404, 1434, 1464, 1494], previewF: 1512 },
  { id: 'S12', act: 'ACT IV',  actKr: '제4막 · 대치', titleEn: 'REACTION',        titleKr: '반응',          startF: 1513, endF: 1608, mStart: 2.35670, peaks: [1524, 1554, 1584],                   previewF: 1546 },
  { id: 'S13', act: 'ACT IV',  actKr: '제4막 · 대치', titleEn: 'HALF-SUNK SUN',   titleKr: '반쯤 잠긴 해',  startF: 1609, endF: 1728, mStart: 1.115,   peaks: [1611, 1641, 1670, 1701],             previewF: 1668 },
  { id: 'S14', act: 'ACT V',   actKr: '제5막 · 결단', titleEn: 'THE RELAY',       titleKr: '릴레이',        startF: 1729, endF: 1872, mStart: 0.715,   peaks: [1754, 1785, 1815, 1844],             previewF: 1824 },
  { id: 'S15', act: 'ACT V',   actKr: '제5막 · 결단', titleEn: 'DECISION',        titleKr: '결단',          startF: 1873, endF: 1968, mStart: 0.033333,peaks: [1898],                               previewF: 1916 },
  { id: 'S16', act: 'ACT V',   actKr: '제5막 · 결단', titleEn: '4.6 MIN LATER',   titleKr: '4.6분 뒤',      startF: 1969, endF: 2112, mStart: -4.60,   peaks: [1995, 2025, 2055, 2085],             previewF: 2054 },
];

// Ward Arc pulse center frames (§9.2)
export const WARD_PULSE_FRAMES = [1223, 1265, 1306, 1344, 1386, 1427, 1469, 1553, 1594, 1632, 1673, 1715];

// Exact §10 Dialogue Subtitles (Korean + English, frame-synced)
export const SUBTITLES = [
  { startF: 196,  endF: 226,  speakerKr: '리아',   speakerEn: 'RIA',    kr: '마지막 볕이야. 전부 마셔.',           en: 'Last light. Drink all of it.' },
  { startF: 229,  endF: 274,  speakerKr: '고르반', speakerEn: 'GORVAN', kr: '방패, 들어라.',                       en: 'Shields. Up.' },
  { startF: 751,  endF: 770,  speakerKr: '시엘',   speakerEn: 'SIEL',   kr: '볕이 끊겼어.',                        en: "The light's cut." },
  { startF: 771,  endF: 814,  speakerKr: '이네',   speakerEn: 'INE',    kr: '눈 감아요!',                          en: 'Eyes shut!' },
  { startF: 891,  endF: 944,  speakerKr: '고르반', speakerEn: 'GORVAN', kr: '심장… 보인다.',                       en: 'The heart… I see it.' },
  { startF: 997,  endF: 1048, speakerKr: '리아',   speakerEn: 'RIA',    kr: '다시 차오른다.',                      en: "It's filling again." },
  { startF: 1194, endF: 1248, speakerKr: '셀루안', speakerEn: 'SELUAN', kr: '…빛을 가져왔구나.',                   en: '…You brought me light.' },
  { startF: 1405, endF: 1450, speakerKr: '고르반', speakerEn: 'GORVAN', kr: '움직이지 마.',                        en: "Don't move." },
  { startF: 1460, endF: 1496, speakerKr: '시엘',   speakerEn: 'SIEL',   kr: '한 뼘.',                              en: "One hand's breadth." },
  { startF: 1542, endF: 1555, speakerKr: '리아',   speakerEn: 'RIA',    kr: '(들숨)',                              en: '(a sharp breath)' },
  { startF: 1556, endF: 1606, speakerKr: '셀루안', speakerEn: 'SELUAN', kr: '닿았다. 이제 그 색도 내 것이다.',     en: 'It touched. Now its colour is mine.' },
  { startF: 1669, endF: 1722, speakerKr: '리아',   speakerEn: 'RIA',    kr: '반 남았어. 충분해.',                  en: "Half a sun. It's enough." },
  { startF: 1731, endF: 1766, speakerKr: '고르반', speakerEn: 'GORVAN', kr: '받아!',                               en: 'Take it!' },
  { startF: 1770, endF: 1814, speakerKr: '시엘',   speakerEn: 'SIEL',   kr: '칼끝에 맞춘다.',                      en: 'Onto the tip.' },
  { startF: 1858, endF: 1874, speakerKr: '리아',   speakerEn: 'RIA',    kr: '이네.',                               en: 'Ine.' },
  { startF: 1894, endF: 1916, speakerKr: '리아',   speakerEn: 'RIA',    kr: '하—',                                 en: 'Ha—' },
];

export function getShotForFrame(fRaw) {
  const f = clamp(Math.round(fRaw), 1, TOTAL_FRAMES);
  for (let i = 0; i < SHOTS.length; i++) {
    if (f >= SHOTS[i].startF && f <= SHOTS[i].endF) {
      return { shot: SHOTS[i], index: i };
    }
  }
  return { shot: SHOTS[0], index: 0 };
}

// World Clock m(f): minutes until upper solar limb drops behind 1.5 deg western ridge
// Guarantees exact f1512 -> m = 2.35740 (Ria shadow 1.72 / tan(1.82435°) = 54.000m!)
// Guarantees exact f1921 -> m = 0.00000 (upper rim = 1.235 + 0.265 = 1.500° sunset!)
export function computeWorldMinutes(f) {
  const { shot } = getShotForFrame(f);
  const localFrames = f - shot.startF;
  const elapsedMin = localFrames / (FPS * 60.0);
  if (shot.id === 'S11') {
    // Exact anchor: at f=1512 (local=191), m = 2.35740 -> e = 1.82435° -> shadow = 54.000m!
    return 2.35740 + (1512 - f) / (FPS * 60.0);
  }
  if (shot.id === 'S15') {
    // Exact anchor: at f=1921 (local=48), m = 0.00000!
    return (1921 - f) / (FPS * 60.0);
  }
  return shot.mStart - elapsedMin;
}

export function solarElevationDeg(m) {
  return 1.235 + 0.25 * m;
}

// Exact circular segment fraction of solar disc above 1.500° ridge
export function visibleDiscFraction(m) {
  const e = solarElevationDeg(m);
  const d = (RIDGE_ELEV_DEG - e) / SUN_RADIUS_DEG; // normalized ridge height relative to disc center (-1..+1)
  if (d <= -1.0) return 1.0;
  if (d >= 1.0) return 0.0;
  // Area of circle above y = d: (acos(d) - d*sqrt(1 - d^2)) / pi
  return (Math.acos(d) - d * Math.sqrt(Math.max(0, 1 - d * d))) / Math.PI;
}

export function solarKelvin(m) {
  return clamp(2100 + 54.17 * Math.max(0, m), 2100, 3400);
}

// Smooth warm-gold Planckian approximation matching §4.5 hex palette
export function kelvinToColor(kelvin, out = new THREE.Color()) {
  const t = clamp((kelvin - 2100) / (3400 - 2100), 0, 1);
  // 2100K: deep burning amber-orange (#EA7A2E) -> 3400K: rich golden dusk (#F6C67D)
  const r = lerp(0.95, 0.98, t);
  const g = lerp(0.46, 0.78, t);
  const b = lerp(0.18, 0.48, t);
  return out.setRGB(r, g, b);
}

export function shadowLengthM(heightM, m) {
  const eRad = (Math.max(0.4, solarElevationDeg(m)) * Math.PI) / 180.0;
  return heightM / Math.tan(eRad);
}

// Exact Monotonic Dawnedge Charge (§11.3):
// S02 0 -> f196..236 0.004 -> S06 0.44 (frozen f751..840) -> S08 0.57 -> S11 0.71 -> S13 0.76 -> S14 f1769..1817 0.76 -> 1.00
export function computeDawnedgeCharge(f) {
  if (f < 196) return 0.0;
  if (f <= 236) return lerp(0.0, 0.004, smoothstep(196, 236, f));
  if (f <= 288) return lerp(0.004, 0.012, (f - 236) / (288 - 236));
  if (f <= 384) return lerp(0.06, 0.12, (f - 289) / 95);
  if (f <= 504) return lerp(0.16, 0.24, (f - 385) / 119);
  if (f <= 720) return lerp(0.28, 0.40, (f - 505) / 215);
  if (f < 751)  return lerp(0.42, 0.44, (f - 721) / 30);
  if (f <= 840) return 0.44; // Frozen while smoke occludes sun!
  if (f <= 960) return lerp(0.44, 0.50, smoothstep(896, 960, f));
  if (f <= 1056) return lerp(0.50, 0.57, smoothstep(985, 1056, f));
  if (f <= 1200) return lerp(0.60, 0.65, (f - 1057) / 143);
  if (f <= 1320) return lerp(0.66, 0.688, (f - 1201) / 119);
  if (f <= 1512) return lerp(0.692, 0.710, (f - 1321) / 191);
  if (f <= 1608) return lerp(0.710, 0.718, (f - 1513) / 95);
  if (f <= 1728) return lerp(0.720, 0.758, (f - 1609) / 119);
  if (f < 1769) return 0.760;
  if (f <= 1817) return lerp(0.760, 1.000, smootherstep(1769, 1817, f));
  if (f <= 1921) return 1.000;
  if (f <= 1957) return lerp(1.000, 0.0, smoothstep(1921, 1938, f));
  return 0.0;
}

// Pure white-gold #FFF3D6 bloom ramp — STRICTLY 0 before f1817, blooms immediately ON f1817!
export function computePureWhiteGoldBloom(f) {
  if (f < 1817) return 0.0;
  if (f <= 1820) return lerp(0.45, 1.0, (f - 1817) / 3.0);
  if (f <= 1926) return 1.0;
  return 0.0;
}

// 0.8 Hz Lantern Breath Pulse synced to §9.2 exact peak frames (period = 30 frames = 1.25s)
export function computeLanternPulse(f) {
  if (f < 40) return 0.0;
  // After impact f1921, common rhythm breaks and gutters chaotically
  if (f >= 1921 && f <= 1968) {
    const dt = f - 1921;
    return clamp(0.45 + 0.55 * Math.sin(dt * 1.9) * Math.cos(dt * 0.73), 0.05, 1.0) * (1 - smoothstep(1933, 1957, f));
  }
  if (f >= 2065) {
    // S16 thrashing violently as golden crack reaches cage!
    const dt = f - 2065;
    return clamp(0.5 + 0.5 * Math.sin(dt * 2.45) * Math.sin(dt * 1.13 + 0.5), 0.1, 1.0);
  }
  const { shot } = getShotForFrame(f);
  // Find nearest peak frame in shot's §9.2 list
  let bestDist = 9999;
  for (const p of shot.peaks) {
    const d = Math.abs(f - p);
    if (d < bestDist) bestDist = d;
  }
  // Cosine wave with period 30 frames (0.8 Hz) peaking at exact §9.2 peak frames!
  return 0.5 + 0.5 * Math.cos((bestDist / 30.0) * Math.PI * 2.0);
}

// Ward arc intensity (0..1) around exact §9.2 frames; strictly OFF during f1498..1516 and after f1915!
export function computeWardIntensity(f) {
  if (f < 1201 || f >= 1915) return 0.0;
  if (f >= 1498 && f <= 1516) return 0.0; // Off right before f1512 contact!
  let peak = 0.0;
  for (const wf of WARD_PULSE_FRAMES) {
    const d = Math.abs(f - wf);
    if (d <= 4.5) {
      peak = Math.max(peak, Math.cos((d / 4.5) * Math.PI * 0.5));
    }
  }
  return peak;
}

// Compute complete deterministic world state for 1-indexed frame f (1..2112)
export function computeWorldState(fRaw) {
  const f = clamp(Math.round(fRaw), 1, TOTAL_FRAMES);
  const t = (f - 1) / FPS;
  const { shot, index: shotIdx } = getShotForFrame(f);
  const localF = f - shot.startF;
  const shotLen = shot.endF - shot.startF;
  const shotU = shotLen > 0 ? localF / shotLen : 0;

  const m = computeWorldMinutes(f);
  const elevDeg = solarElevationDeg(m);
  const discVis = visibleDiscFraction(m);
  const kelvin = solarKelvin(m);
  const sunColor = kelvinToColor(kelvin);
  const charge = computeDawnedgeCharge(f);
  const whiteGoldBloom = computePureWhiteGoldBloom(f);
  const lanternPulse = computeLanternPulse(f);
  const wardIntensity = computeWardIntensity(f);
  const riaShadowLen = shadowLengthM(1.72, m);

  // Smoke occlusion in S06 (f751..840) and clearing in S08 (f961..997)
  let sunOcclusion = 0.0;
  if (f >= 746 && f <= 840) {
    sunOcclusion = smoothstep(746, 754, f) * 0.92;
  } else if (f >= 841 && f <= 960) {
    sunOcclusion = lerp(0.55, 0.25, shotU);
  } else if (f >= 961 && f <= 1056) {
    sunOcclusion = lerp(0.35, 0.0, smoothstep(965, 1002, f));
  }

  // Sun-to-Fire balance ratio (exact 1.0 at m = 2.6!)
  const sunStrength = Math.max(0.0, discVis * (1.0 - sunOcclusion) * clamp(elevDeg / 2.6, 0.0, 2.5));
  const fireStrength = f >= 134 ? (0.85 + 0.35 * lanternPulse) : (f >= 40 ? 0.35 * smoothstep(40, 134, f) : 0.0);
  // Normalize ratio so at m=2.6 (elev=1.885°), sun vs fire = 1:1
  const sunBalanceNorm = clamp((Math.max(0, m) / 2.6) * discVis * (1 - sunOcclusion), 0, 2.5);
  const goldVsVioletShare = fireStrength > 0.01 ? sunBalanceNorm / (sunBalanceNorm + 1.0) : 1.0;

  // S04 sweeping sunbeam progress (f409..489) & persistent scorched path
  let beamSweepX = -7.0;
  let beamPower = 0.0;
  if (f >= 409 && f <= 489) {
    const bu = clamp((f - 409) / (479 - 409), 0, 1);
    beamSweepX = lerp(-7.0, -347.0, bu);
    beamPower = f <= 479 ? smoothstep(409, 413, f) : 1.0 - smoothstep(479, 489, f);
  }
  // Scorch corridor minimum X burned so far (-7 -> -347, permanent from S04 onward!)
  let scorchMinX = 999.0; // > -7 means not burned yet
  if (f >= 409 && f <= 479) {
    scorchMinX = beamSweepX;
  } else if (f > 479) {
    scorchMinX = -347.0;
  }

  // S09 Gate flame suction, traveling fire ribbon, Seluan condensation
  let gateFlamePower = f >= 134 ? (0.82 + 0.32 * lanternPulse) : 0.0;
  let fireRibbonActive = false;
  let fireRibbonX = 215.0;
  let seluanVisible = f >= 1153 && f <= 1968;
  let seluanCondense = f >= 1189 ? 1.0 : 0.0;

  if (f >= 1069 && f <= 1200) {
    if (f <= 1093) {
      gateFlamePower *= 1.0 - smoothstep(1069, 1093, f);
    } else if (f < 1177) {
      gateFlamePower = 0.04;
    } else {
      gateFlamePower *= smoothstep(1177, 1200, f);
    }
  }
  if (f >= 1081 && f <= 1168) {
    fireRibbonActive = true;
    const ru = clamp((f - 1081) / (1153 - 1081), 0, 1);
    fireRibbonX = lerp(215.0, 55.0, ru);
  }
  if (f >= 1153 && f < 1189) {
    seluanCondense = smoothstep(1153, 1189, f);
  }
  if (f >= 1969) {
    // S16: gate flame dim/smoldering as crack rises
    gateFlamePower = 0.35 + 0.25 * lanternPulse;
  }

  // S12 Reverse Violet Pulse (f1513..1544: X = 54.0 -> 0.0) & Grey Colour Drain (f1513..1921: X = 54.0 -> 0.29)
  let reversePulseX = -999.0;
  let reversePulseActive = false;
  if (f >= 1513 && f <= 1554) {
    reversePulseActive = true;
    const pu = clamp((f - 1513) / (1544 - 1513), 0, 1);
    reversePulseX = lerp(54.0, 0.0, pu);
  }

  // Grey drain front X (crawls 0.38 m/s across real World Clock minutes, matching §4.3 & §8 S13: X 25.4 -> 23.5, S15 f1921: X 0.29)
  let drainFrontX = 999.0;
  if (f >= 1513 && f <= 1968) {
    if (f <= 1608) {
      // S12: starts at 54.0, crawls at 0.38 m/s (4s = 1.52m) -> ~52.5
      drainFrontX = 54.0 - ((f - 1513) / FPS) * 0.38;
    } else if (f <= 1728) {
      // S13: exact §8 specification X 25.4 -> 23.5
      drainFrontX = lerp(25.4, 23.5, (f - 1609) / 119);
    } else if (f <= 1872) {
      // S14: ~16.5 -> 14.2
      drainFrontX = lerp(16.5, 14.2, (f - 1729) / 143);
    } else {
      // S15: arrives at X = 0.29 on exact f1921!
      drainFrontX = Math.max(0.29, 0.29 + Math.max(0, 1921 - f) / FPS * 0.38);
    }
  }

  // S15 Sunset Impact Whiteout Flash (f1921..1926) & Fade-to-Black / Fade-In
  let whiteoutFlash = 0.0;
  if (f >= 1921 && f <= 1928) {
    if (f === 1921) whiteoutFlash = 0.42; // Show epic clash bursting into whiteout at exact f1921!
    else if (f <= 1924) whiteoutFlash = lerp(0.85, 0.98, (f - 1922) / 2.0);
    else whiteoutFlash = 1.0 - smoothstep(1924, 1928.5, f);
  }
  let fadeToBlack = 0.0;
  if (f >= 1933 && f <= 1968) {
    fadeToBlack = smoothstep(1933, 1957, f);
  } else if (f >= 1969 && f <= 1981) {
    fadeToBlack = 1.0 - smoothstep(1969, 1981, f);
  } else if (f >= 2101 && f <= 2112) {
    fadeToBlack = smoothstep(2101, 2112, f);
  }

  // S16 Climbing Golden Crack (f1993: z=20 -> 120 m/s -> f2041: z=260 -> f2065: z=380!)
  let crackTopZ = -10.0;
  if (f >= 1993) {
    crackTopZ = clamp(20.0 + ((f - 1993) / FPS) * 120.0, 20.0, 418.0);
  }

  // S01 Descending Violet Rib Seam (f40: z=380 -> 98 m/s -> f133: z=0)
  let ribSeamMinZ = 500.0;
  if (f >= 40 && f <= 134) {
    ribSeamMinZ = clamp(380.0 - ((f - 40) / FPS) * 98.0, 0.0, 380.0);
  } else if (f > 134) {
    ribSeamMinZ = 0.0;
  }

  // Active subtitle lookup
  let subtitle = null;
  let subAlpha = 0.0;
  for (const s of SUBTITLES) {
    if (f >= s.startF && f <= s.endF) {
      subtitle = s;
      const fadeIn = smoothstep(s.startF - 1, s.startF + 3, f);
      const fadeOut = 1.0 - smoothstep(s.endF - 4, s.endF + 1, f);
      subAlpha = clamp(fadeIn * fadeOut, 0, 1);
      break;
    }
  }

  return {
    f,
    t,
    shot,
    shotIdx,
    localF,
    shotU,
    m,
    elevDeg,
    discVis,
    kelvin,
    sunColor,
    charge,
    whiteGoldBloom,
    lanternPulse,
    wardIntensity,
    riaShadowLen,
    sunOcclusion,
    sunStrength,
    fireStrength,
    goldVsVioletShare,
    beamSweepX,
    beamPower,
    scorchMinX,
    gateFlamePower,
    fireRibbonActive,
    fireRibbonX,
    seluanVisible,
    seluanCondense,
    reversePulseActive,
    reversePulseX,
    drainFrontX,
    whiteoutFlash,
    fadeToBlack,
    crackTopZ,
    ribSeamMinZ,
    subtitle,
    subAlpha,
  };
}
