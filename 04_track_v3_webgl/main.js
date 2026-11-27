// ============================================================================
// main.js — "The Last Light (마지막 볕)" V3 WebGL2/GLSL Procedural Cinema Engine
// Exact 16-shot deterministic camera & lighting director + EffectComposer AgX
// ============================================================================
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

import {
  FPS,
  TOTAL_FRAMES,
  CANVAS_W,
  CANVAS_H,
  ACTIVE_W,
  ACTIVE_H,
  MATTE_TOP,
  ACTIVE_ASPECT,
  B,
  focalLengthToVFov,
  clamp,
  lerp,
  smoothstep,
  computeWorldState,
} from './clock.js';
import { CinemaGradeShader } from './shaders.js';
import { createWorld } from './world.js';
import { createEntities } from './entities.js';
import { drawLetterboxHudAndSubtitles } from './hud.js';

const params = new URLSearchParams(window.location.search);
const FILM_MODE = params.get('film') === '1';

const uiEl = document.getElementById('interactiveUI');
if (FILM_MODE && uiEl) {
  uiEl.style.display = 'none';
}

// Output 1920x1080 2D composite canvas + dedicated 1920x804 (2.39:1) WebGL2 canvas
const outCanvas = document.getElementById('outputCanvas');
outCanvas.width = CANVAS_W;
outCanvas.height = CANVAS_H;
const outCtx = outCanvas.getContext('2d', { willReadFrequently: true });

const glCanvas = document.createElement('canvas');
glCanvas.width = ACTIVE_W;
glCanvas.height = ACTIVE_H;

const renderer = new THREE.WebGLRenderer({
  canvas: glCanvas,
  antialias: true,
  preserveDrawingBuffer: true,
  powerPreference: 'high-performance',
});
renderer.setSize(ACTIVE_W, ACTIVE_H, false);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
// Rule 7: Single persistent FogExp2 updated per frame — NEVER swap null <-> FogExp2!
const sceneFog = new THREE.FogExp2(0xc9a27e, 0.00018);
scene.fog = sceneFog;

const camera = new THREE.PerspectiveCamera(20, ACTIVE_ASPECT, 0.35, 32000);

// HalfFloat 4x MSAA EffectComposer -> RenderPass -> UnrealBloomPass -> CinemaGrade -> OutputPass
const rt = new THREE.WebGLRenderTarget(ACTIVE_W, ACTIVE_H, {
  type: THREE.HalfFloatType,
  samples: 4,
});
const composer = new EffectComposer(renderer, rt);
composer.setSize(ACTIVE_W, ACTIVE_H);

const renderPass = new RenderPass(scene, camera);
const bloomPass = new UnrealBloomPass(new THREE.Vector2(ACTIVE_W, ACTIVE_H), 0.52, 0.45, 0.82);
const gradePass = new ShaderPass(CinemaGradeShader);
const outputPass = new OutputPass();

composer.addPass(renderPass);
composer.addPass(bloomPass);
composer.addPass(gradePass);
composer.addPass(outputPass);

// ============================================================================
// DETERMINISTIC LIGHTING RIG (Sun West + Gate Violet Firelight + Ambient Fill)
// ============================================================================
const hemiLight = new THREE.HemisphereLight(0xd4a482, 0x261f2c, 0.55);
scene.add(hemiLight);

const sunLight = new THREE.DirectionalLight(0xf2b35b, 2.4);
sunLight.position.set(-1000, 120, 0);
scene.add(sunLight);

const fireLight = new THREE.PointLight(0x8a5cff, 420.0, 480.0, 1.35);
fireLight.position.copy(B(215, 0, 20));
scene.add(fireLight);

const rimLight = new THREE.DirectionalLight(0x9b6bff, 0.8);
rimLight.position.set(220, 40, 0);
scene.add(rimLight);

const flareLight = new THREE.PointLight(0xf4f1ff, 0.0, 120.0, 1.5);
flareLight.position.copy(B(-285, 8, 22));
scene.add(flareLight);

// ============================================================================
// BUILD WORLD & ENTITIES
// ============================================================================
const world = createWorld(scene);
const entities = createEntities(scene);

// Reusable scratch vectors (zero per-frame GC churn)
const camPos = new THREE.Vector3();
const camLook = new THREE.Vector3();
const camUp = new THREE.Vector3(0, 1, 0);
const sunDir = new THREE.Vector3();
const fogColor = new THREE.Color();

// ============================================================================
// EXACT 16-SHOT CAMERA CHOREOGRAPHY (§8 Coordinates & Focal Lengths)
// ============================================================================
function applyShotCamera(st) {
  const f = st.f;
  const u = st.shotU;
  const id = st.shot.id;

  // Reset camera up, near, far deterministically every frame (Rule 6!)
  camUp.set(0, 1, 0);
  camera.near = 0.4;
  camera.far = 32000;
  let focalMm = 35;

  if (id === 'S01') {
    // (-4100, -300, 40) -> (395, 0, 210), 135mm, slow 18m push-in & slight tilt-up
    B(lerp(-4100, -4082, u), lerp(-300, -298, u), lerp(40, 42, u), camPos);
    B(395, 0, lerp(202, 224, u), camLook);
    focalMm = 135;
    camera.near = 5.0;
  } else if (id === 'S02') {
    // Backlit 8.5m behind Ria facing West sun: heroes silhouetted in foreground, shield blocks behind!
    // From f216 cranes up smoothly to overlook glinting bronze shield blocks!
    const craneU = smoothstep(216, 288, f);
    B(lerp(-981.5, -975, craneU), lerp(-31.8, -40, craneU), lerp(1.35, 45.0, craneU), camPos);
    B(lerp(-1100, -1065, craneU), lerp(-29.5, -18.0, craneU), lerp(11.0, 2.5, craneU), camLook);
    focalMm = 28;
  } else if (id === 'S03') {
    // (-270, -840, 60) -> (105, -110, 22), 135mm locked + 0.05° subtle handheld drift
    const driftY = Math.sin(st.t * 1.9) * 0.45;
    const driftZ = Math.cos(st.t * 1.4) * 0.35;
    B(-270, -840, 60, camPos);
    B(105, -110 + driftY, 22 + driftZ, camLook);
    focalMm = 135;
    camera.near = 4.0;
  } else if (id === 'S04') {
    // Behind & above 12 dishes: (-158, -338, 52) framing curved concave bronze backs at bottom!
    const shake = f >= 409 && f <= 420 ? Math.sin(f * 2.7) * 0.22 * (1 - (f - 409) / 11) : 0;
    B(-158, -338, 52 + shake, camPos);
    B(lerp(-140, -210, smoothstep(409, 489, f)), 0, 2 + shake, camLook);
    focalMm = 35;
  } else if (id === 'S05') {
    // High aerial crane orbit around (-347, 0), r=240m, z=120m, azim -110° -> -74° (4°/s), look (-340, 120, 0), 35mm
    const azDeg = lerp(-110, -74, u);
    const azRad = (azDeg * Math.PI) / 180.0;
    const cx = -347 + Math.cos(azRad) * 240;
    const cy = Math.sin(azRad) * 240;
    B(cx, cy, 120, camPos);
    B(-340, 65, 0, camLook);
    focalMm = 35;
    camera.near = 2.0;
  } else if (id === 'S06') {
    // Backward tracking in front of sprinting party: (-252, 0.5, 1.6) -> (-222, 0.5, 1.6), look party center z=1.2, 40mm
    const rx = lerp(-260, -230, u);
    const camX = rx + 9.2;
    const bob = Math.sin(st.t * 12.0) * 0.05;
    B(camX, 0.4, 1.65 + bob, camPos);
    B(rx - 2.0, 0.0, 2.3, camLook);
    focalMm = 38;
  } else if (id === 'S07') {
    // Low wide angle (-55, -14, 0.8) looking at G1 left-center & Gorvan bottom-right, whips up f897..911!
    const whipU = smoothstep(897, 911, f);
    const impactShake = f >= 875 && f <= 884 ? Math.sin(f * 3.9) * 0.16 * (1 - (f - 875) / 9) : 0;
    B(-54, -15, 0.9 + impactShake, camPos);
    B(lerp(-28, -26, whipU), lerp(-3.0, -1.5, whipU), lerp(6.0, 11.5, whipU), camLook);
    focalMm = 26;
  } else if (id === 'S08') {
    // Side 3/4 walk (-36, -7.5, 1.7) then cranes up framing BOTH heroes on hex plaza + gate + colossal fortress! 20mm
    const walkU = clamp((f - 961) / 36, 0, 1);
    const craneU = smoothstep(997, 1056, f);
    B(lerp(-38, -32, walkU * 0.5 + craneU * 0.5), lerp(-9.5, -11.0, craneU), lerp(1.9, 13.0, craneU), camPos);
    B(lerp(-16, 260, craneU), lerp(-0.5, 0, craneU), lerp(2.2, 72, craneU), camLook);
    focalMm = 20;
  } else if (id === 'S09') {
    // Over heroes' shoulders (-23, -7, 1.8) -> (50.1, 2.5, 5.5), 35mm, slow 0.5m dolly in from local 60!
    const dolly = smoothstep(1117, 1200, f) * 1.5;
    B(-23 + dolly, -7.0 + dolly * 0.25, 2.1, camPos);
    B(lerp(135, 55, smoothstep(1090, 1175, f)), 1.5, lerp(14, 4.5, smoothstep(1090, 1175, f)), camLook);
    focalMm = 35;
  } else if (id === 'S10') {
    // ICONIC GRAPHIC TOP-DOWN: (40, 0, 165) looking straight down at (40, 0, 0), 50mm -> X -19..99, Y ±25m!
    // Up vector = +Y_b = (0, 0, -1) in Three.js -> Party on LEFT, Seluan on RIGHT!
    B(40, 0, 165, camPos);
    B(40, 0, 0, camLook);
    camUp.set(0, 0, -1);
    focalMm = 50;
    camera.near = 2.0;
  } else if (id === 'S11') {
    // High side view from South (-Y): (27, -44, 35) -> (27, 0, 2), 28mm locked! Party LEFT, Seluan RIGHT!
    B(27, -44, 35, camPos);
    B(27, 0, 2.5, camLook);
    focalMm = 28;
  } else if (id === 'S12') {
    // High reverse angle behind/above Seluan: (90, 8, 22) -> (17.6, 1.6, 0), 24mm, 1m push-in!
    B(lerp(90, 88.5, u), lerp(8, 7.6, u), lerp(22, 21.5, u), camPos);
    B(17.6, 1.6, 0.8, camLook);
    focalMm = 24;
  } else if (id === 'S13') {
    // Ground-level 180mm telephoto: (40, -1.2, 0.2) -> (0, -1.2, 1.15), locked!
    // Half-sunk orange sun (89px wide!) sits dead between Gorvan's shield & Ria's raised sword at chest height!
    B(40, -1.2, 0.25, camPos);
    B(0, -1.2, 1.18, camLook);
    focalMm = 180;
    camera.near = 1.0;
  } else if (id === 'S14') {
    // Medium-wide side view: (1.6, -20, 1.6) -> (1.6, 0, 2.05), 50mm locked, -0.8 EV!
    B(1.6, -18.5, 1.65, camPos);
    B(0.9, -2.0, 1.75, camLook);
    focalMm = 50;
  } else if (id === 'S15') {
    // Low wide angle beside gate: (20, -18, 0.6), panning (35, 0, 3) -> (55, 0, 4) by f1921, 24mm!
    const panU = smoothstep(1873, 1921, f);
    B(20, -18, 0.75, camPos);
    B(lerp(34, 54, panU), 0, lerp(3.2, 4.0, panU), camLook);
    focalMm = 24;
  } else if (id === 'S16') {
    // Distant twilight telephoto: (-2300, -300, 25) -> (395, 0, 200), 80mm locked, +1.0 EV!
    B(-2300, -300, 25, camPos);
    B(395, 0, 205, camLook);
    focalMm = 80;
    camera.near = 5.0;
  }

  camera.fov = focalLengthToVFov(focalMm, ACTIVE_ASPECT);
  camera.up.copy(camUp);
  camera.position.copy(camPos);
  camera.lookAt(camLook);
  camera.updateProjectionMatrix();
}

// ============================================================================
// ACT LIGHTING, FOG, BLOOM & GRADE PARAMETERS (§4.5 Color Script)
// ============================================================================
function applyActAtmosphere(st) {
  const act = st.shot.act;
  const id = st.shot.id;

  // Direction toward due-West setting sun
  const eRad = (st.elevDeg * Math.PI) / 180.0;
  sunDir.set(-Math.cos(eRad), Math.sin(eRad), 0).normalize();

  // Persistent FogExp2 parameters per Act (§4.5)
  let fogDensity = 0.00014;
  if (act === 'ACT I') {
    fogColor.set('#C9A27E');
    fogDensity = id === 'S01' ? 0.000075 : 0.00018;
  } else if (act === 'ACT II') {
    fogColor.set('#A88B6E');
    fogDensity = id === 'S03' ? 0.00024 : 0.00020;
  } else if (act === 'ACT III') {
    fogColor.set('#5A4A40');
    fogDensity = id === 'S06' ? 0.00095 : (id === 'S08' ? lerp(0.00060, 0.00018, st.shotU) : 0.00048);
  } else if (act === 'ACT IV') {
    fogColor.set('#756172');
    fogDensity = id === 'S13' ? 0.00025 : (id === 'S10' ? 0.00006 : 0.00018);
  } else {
    // ACT V
    fogColor.set('#14121F');
    fogDensity = id === 'S16' ? 0.00009 : 0.00024;
  }

  sceneFog.color.copy(fogColor);
  sceneFog.density = fogDensity;

  // Sun Directional Light
  sunLight.position.copy(sunDir).multiplyScalar(1400);
  sunLight.color.copy(st.sunColor);
  sunLight.intensity = id === 'S16' ? 0.0 : clamp(st.discVis * (1.0 - st.sunOcclusion * 0.85) * 2.7, 0.0, 2.8);

  // Gate Violet Firelight (ZERO front fill in S13 & S02 so silhouettes stay razor-pure!)
  if (id === 'S13' || id === 'S02') {
    fireLight.intensity = 0.0;
  } else if (st.fireRibbonActive) {
    fireLight.position.copy(B(st.fireRibbonX, 0, 5.0));
    fireLight.intensity = 680.0;
  } else {
    fireLight.position.copy(B(215, 0, 20));
    fireLight.intensity = st.gateFlamePower * 520.0;
  }

  // Rim light & Hemi balance (pure black backlit silhouettes in S13 & S02!)
  rimLight.intensity = (id === 'S13' || id === 'S02') ? 0.0 : st.gateFlamePower * 0.95;
  hemiLight.color.copy(fogColor);
  hemiLight.groundColor.set(act === 'ACT V' ? '#0e0c18' : '#261e20');
  hemiLight.intensity = id === 'S13' ? 0.04 : (id === 'S02' ? 0.36 : (id === 'S14' ? 0.14 : (act === 'ACT V' ? 0.22 : 0.54)));

  // S06 Ine's Cold-White 400W Flare PointLight!
  const flarePow = st.f >= 780 && st.f <= 804 ? Math.sin(clamp((st.f - 780) / 24, 0, 1) * Math.PI) : 0.0;
  flareLight.intensity = flarePow * 800.0;

  // Selective Bloom tuned per shot (bright pure white-gold bloom ONLY from f1817!)
  bloomPass.strength = st.whiteGoldBloom > 0.05 ? 0.72 : (id === 'S16' ? 0.68 : 0.44);
  bloomPass.radius = 0.48;
  bloomPass.threshold = st.whiteGoldBloom > 0.05 ? 0.72 : 0.84;

  // Post-Process Cinema Grade + Deterministic Grain + Exposure + Whiteout + Fades
  const g = gradePass.uniforms;
  g.uFrameSeed.value = st.f;
  // Exact §8 exposure offsets: S14 -0.8 EV (2^-0.8 ≈ 0.574 -> boosted slightly for legibility 0.78), S16 +1.0 EV (1.42)
  g.uExposureMult.value = id === 'S14' ? 0.78 : (id === 'S16' ? 1.45 : (id === 'S13' ? 0.92 : 1.05));
  g.uVignette.value = id === 'S10' ? 0.12 : 0.26;
  g.uGrainAmt.value = 0.018;
  g.uChromaAmt.value = id === 'S13' || id === 'S01' ? 0.0011 : 0.0007;
  g.uWhiteout.value = st.whiteoutFlash;
  g.uFadeBlack.value = st.fadeToBlack;

  return { fogColor, fogDensity };
}

// ============================================================================
// STATELESS DETERMINISTIC RENDER ENTRY POINTS (L2 Verified!)
// ============================================================================
export function renderAtFrame(frameNumber) {
  const f = clamp(Math.round(frameNumber), 1, TOTAL_FRAMES);
  const st = computeWorldState(f);

  // 1. Update Camera & Atmosphere deterministically
  applyShotCamera(st);
  const { fogColor: fc, fogDensity: fd } = applyActAtmosphere(st);

  // 2. Update World & Entities deterministically
  world.update(st, sunDir, fc, fd);
  entities.update(st, world.groundMat);

  // 3. Render 1920x804 (2.39:1) WebGL2 frame via AgX EffectComposer
  composer.render();

  // 4. Rule 9: Clear 2D composite canvas EVERY frame, blit 1920x804 at Y=138, draw matte HUD + Subtitles!
  outCtx.clearRect(0, 0, CANVAS_W, CANVAS_H);
  outCtx.drawImage(glCanvas, 0, MATTE_TOP, ACTIVE_W, ACTIVE_H);
  drawLetterboxHudAndSubtitles(outCtx, st);

  return {
    f: st.f,
    t: Number(st.t.toFixed(4)),
    shot: st.shot.id,
    act: st.shot.act,
    m: Number(st.m.toFixed(4)),
    elevDeg: Number(st.elevDeg.toFixed(4)),
    discVis: Number(st.discVis.toFixed(4)),
    charge: Number(st.charge.toFixed(4)),
    whiteGoldBloom: Number(st.whiteGoldBloom.toFixed(3)),
    riaShadowLen: Number(st.riaShadowLen.toFixed(3)),
  };
}

export function renderAt(sec) {
  const f = clamp(Math.round(sec * FPS) + 1, 1, TOTAL_FRAMES);
  return renderAtFrame(f);
}

window.renderAtFrame = renderAtFrame;
window.renderAt = renderAt;

// ============================================================================
// INTERACTIVE SCRUBBING LOOP (Disabled automatically in headless ?film=1 mode)
// ============================================================================
if (!FILM_MODE) {
  let playing = true;
  let curFrame = 1;
  let lastTs = performance.now();
  const scrubber = document.getElementById('scrubber');
  const timeLabel = document.getElementById('timeLabel');
  const playBtn = document.getElementById('playBtn');

  function showFrame(f) {
    curFrame = clamp(Math.round(f), 1, TOTAL_FRAMES);
    const tel = renderAtFrame(curFrame);
    if (scrubber) scrubber.value = String(curFrame);
    if (timeLabel) timeLabel.textContent = `${tel.shot} · F${String(curFrame).padStart(4, '0')}/${TOTAL_FRAMES}`;
  }

  playBtn?.addEventListener('click', () => {
    playing = !playing;
    playBtn.textContent = playing ? 'Pause' : 'Play';
  });
  scrubber?.addEventListener('input', () => {
    playing = false;
    if (playBtn) playBtn.textContent = 'Play';
    showFrame(Number(scrubber.value));
  });
  document.querySelectorAll('#interactiveUI button[data-jump]').forEach((btn) => {
    btn.addEventListener('click', () => {
      playing = false;
      if (playBtn) playBtn.textContent = 'Play';
      showFrame(Number(btn.dataset.jump));
    });
  });

  function loop(now) {
    if (playing) {
      const dt = (now - lastTs) / 1000;
      if (dt >= 1 / FPS) {
        lastTs = now;
        curFrame = (curFrame % TOTAL_FRAMES) + 1;
        showFrame(curFrame);
      }
    } else {
      lastTs = now;
    }
    requestAnimationFrame(loop);
  }
  showFrame(1);
  requestAnimationFrame(loop);
} else {
  // Film mode: render frame 1 initially so canvas is warm & shaders are precompiled!
  renderAtFrame(1);
}
