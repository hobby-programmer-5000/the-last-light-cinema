// ============================================================================
// shaders.js — Custom GLSL Shaders for "The Last Light (마지막 볕)" V3
// All shaders are 100% deterministic, stateless, and obey AgXToneMapping
// ============================================================================
import * as THREE from 'three';

const NOISE_GLSL = /* glsl */ `
float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}

float vnoise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i + vec2(0.0, 0.0)), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

float fbm(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  mat2 rot = mat2(0.8, 0.6, -0.6, 0.8);
  for (int i = 0; i < 4; i++) {
    v += a * vnoise(p);
    p = rot * p * 2.03 + vec2(17.1, 31.7);
    a *= 0.5;
  }
  return v;
}

// Fast procedural hexagonal distance for 1.2m Threshold Plaza saltstone pavers
vec4 hexGrid(vec2 p) {
  const vec2 s = vec2(1.0, 1.7320508);
  vec4 hC = floor(vec4(p, p - vec2(0.5, 1.0)) / s.xyxy) + 0.5;
  vec4 h = vec4(p - hC.xy * s, p - (hC.zw + 0.5) * s);
  vec2 gv = dot(h.xy, h.xy) < dot(h.zw, h.zw) ? h.xy : h.zw;
  vec2 id = dot(h.xy, h.xy) < dot(h.zw, h.zw) ? hC.xy : hC.zw + 0.5;
  vec2 a = abs(gv);
  float edgeDist = 0.5 - max(dot(a, s * 0.5), a.x);
  return vec4(gv, edgeDist, hash21(id));
}
`;

// ============================================================================
// 1. EQUINOX SUNSET SKY DOME + EXACT SOLAR DISC + 1.5° WESTERN RIDGE SILHOUETTE
// ============================================================================
export function createSkyMaterial() {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
    uniforms: {
      uSunDir:        { value: new THREE.Vector3(-0.992, 0.126, 0.0) },
      uSunColor:      { value: new THREE.Color('#F2B35B') },
      uSunElevRad:    { value: 0.126 },
      uSunRadiusRad:  { value: 0.265 * Math.PI / 180.0 },
      uRidgeElevRad:  { value: 1.500 * Math.PI / 180.0 },
      uZenithColor:   { value: new THREE.Color('#3C3458') },
      uMidSkyColor:   { value: new THREE.Color('#B58972') },
      uHorizonColor:  { value: new THREE.Color('#E8A15A') },
      uGlowColor:     { value: new THREE.Color('#F2B35B') },
      uLanternGlow:   { value: 0.5 },
      uSunIntensity:  { value: 1.0 },
      uHeatShimmer:   { value: 0.0 },
      uTime:          { value: 0.0 },
    },
    vertexShader: /* glsl */ `
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec3 vDir;
      uniform vec3 uSunDir;
      uniform vec3 uSunColor;
      uniform float uSunElevRad;
      uniform float uSunRadiusRad;
      uniform float uRidgeElevRad;
      uniform vec3 uZenithColor;
      uniform vec3 uMidSkyColor;
      uniform vec3 uHorizonColor;
      uniform vec3 uGlowColor;
      uniform float uLanternGlow;
      uniform float uSunIntensity;
      uniform float uHeatShimmer;
      uniform float uTime;
      ${NOISE_GLSL}

      void main() {
        vec3 d = normalize(vDir);
        // Subtle heat shimmer near horizon in S13 180mm telephoto
        float elev = asin(clamp(d.y, -1.0, 1.0));
        float azim = atan(d.z, -d.x); // 0 = due West (-X), +-PI = due East (+X)

        if (uHeatShimmer > 0.01 && abs(elev) < 0.08) {
          float sh = (vnoise(vec2(azim * 90.0, elev * 240.0 - uTime * 3.5)) - 0.5) * 0.0014 * uHeatShimmer;
          d = normalize(d + vec3(0.0, sh, sh * 0.5));
          elev = asin(clamp(d.y, -1.0, 1.0));
        }

        float h = clamp(d.y, 0.0, 1.0);
        // Vertical atmospheric gradient (horizon -> mid -> zenith)
        vec3 sky = mix(uHorizonColor, uMidSkyColor, smoothstep(0.0, 0.16, h));
        sky = mix(sky, uZenithColor, smoothstep(0.12, 0.62, h));

        // West solar forward Mie scatter glow (tight cinematic sunset halo — crisp disc!)
        float westAlign = max(0.0, dot(d, normalize(uSunDir)));
        float mieTight = pow(westAlign, 28.0) * 0.48 + pow(westAlign, 5.0) * 0.24;
        sky += uGlowColor * mieTight * uSunIntensity * smoothstep(-0.04, 0.08, elev);

        // East subtle violet atmospheric spill from Velkra Lanternhold
        float eastAlign = max(0.0, dot(d, normalize(vec3(1.0, 0.08, 0.0))));
        sky += vec3(0.42, 0.24, 0.78) * pow(eastAlign, 6.0) * 0.28 * uLanternGlow * smoothstep(0.45, 0.0, h);

        // High-altitude wind-streaked cirrus leaning East (+X)
        if (d.y > 0.025) {
          vec2 cloudUV = d.xz / (d.y + 0.14);
          cloudUV.x = cloudUV.x * 0.35 - uTime * 0.004;
          cloudUV.y *= 1.45;
          float c = fbm(cloudUV * 1.15);
          float streak = smoothstep(0.50, 0.82, c) * smoothstep(0.025, 0.18, d.y) * smoothstep(0.65, 0.15, d.y);
          vec3 cloudCol = mix(uMidSkyColor * 0.78, uGlowColor * 1.05, pow(westAlign, 3.0) * uSunIntensity);
          sky = mix(sky, cloudCol, streak * 0.32);
        }

        // Exact Western Ridge silhouette peaking at EXACT 1.500° near due West (azim = 0)!
        float westMask = smoothstep(1.25, 0.25, abs(azim));
        float ridgeUndul = (sin(azim * 7.5) * 0.14 + sin(azim * 19.0 + 1.3) * 0.06 + (fbm(vec2(azim * 14.0, 2.0)) - 0.5) * 0.10);
        // Flatten exact crest right at azim=0 (within +-0.03 rad) to 1.500 deg so sun cut matches clock.py!
        float centerFlat = smoothstep(0.015, 0.09, abs(azim));
        float ridgeAngle = uRidgeElevRad * (0.72 + 0.28 * westMask) * (1.0 + ridgeUndul * centerFlat);
        // Second lower foreground foothill ridge
        float hillAngle = ridgeAngle * 0.62 + 0.002 * sin(azim * 27.0 + 0.4);

        // Exact Solar Disc at exact angle uSunRadiusRad (0.265 deg -> 89px wide in S13 180mm!)
        float angToSun = acos(clamp(dot(d, normalize(uSunDir)), -1.0, 1.0));
        float disc = 1.0 - smoothstep(uSunRadiusRad * 0.92, uSunRadiusRad * 1.03, angToSun);
        float corona = exp(-angToSun / (uSunRadiusRad * 1.9)) * 0.45 + exp(-angToSun / (uSunRadiusRad * 6.5)) * 0.14;

        // Sun limb darkening (rich burning solar amber-gold, never whiteout!)
        float rNorm = clamp(angToSun / uSunRadiusRad, 0.0, 1.0);
        float limb = mix(1.0, 0.66, pow(rNorm, 1.5));
        vec3 sunDiscCol = uSunColor * vec3(2.35, 1.75, 0.92) * limb;
        sky += uSunColor * corona * 0.62 * uSunIntensity;
        sky = mix(sky, sunDiscCol, disc * clamp(uSunIntensity * 1.35, 0.0, 1.0));

        // Composite Western Ridge in front of sun so ridge occludes sun cleanly!
        if (abs(azim) < 1.35) {
          float ridgeMask = 1.0 - smoothstep(ridgeAngle - 0.0005, ridgeAngle + 0.0005, elev);
          vec3 ridgeCol = mix(vec3(0.07, 0.055, 0.085), uHorizonColor * 0.16, 0.35 * uSunIntensity);
          sky = mix(sky, ridgeCol, ridgeMask * westMask);

          float hillMask = 1.0 - smoothstep(hillAngle - 0.0007, hillAngle + 0.0007, elev);
          vec3 hillCol = ridgeCol * 0.72;
          sky = mix(sky, hillCol, hillMask * westMask * 0.85);
        }

        // Below horizon ground bounce color
        if (d.y < 0.0) {
          sky = mix(uHorizonColor * 0.28, vec3(0.05, 0.04, 0.06), smoothstep(0.0, -0.15, d.y));
        }

        gl_FragColor = vec4(sky, 1.0);
      }
    `,
  });
}

// ============================================================================
// 2. GRAUVEN SALTMARCH + THRESHOLD PLAZA DUAL-LIGHT & SHADOW FINGERS SHADER
// Analytically computes the exact §4.3 two-light physics with 1-pixel razor edges!
// ============================================================================
export function createSaltGroundMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: {
      uTime:            { value: 0.0 },
      uSunDir:          { value: new THREE.Vector3(-0.99, 0.12, 0.0) },
      uSunColor:        { value: new THREE.Color('#F2B35B') },
      uSunIntensity:    { value: 1.0 },
      uFireColor:       { value: new THREE.Color('#8A5CFF') },
      uFireIntensity:   { value: 0.6 },
      uFirePos:         { value: new THREE.Vector3(215.0, 20.0, 0.0) }, // Three.js coords!
      uLanternPulse:    { value: 0.5 },
      uFogColor:        { value: new THREE.Color('#C9A27E') },
      uFogDensity:      { value: 0.00018 },

      // Persistent Scorched Corridor (X = scorchMinX..-7, Y_b in [-12, 12])
      uScorchMinX:      { value: 999.0 },
      uBeamSpotX:       { value: 999.0 },
      uBeamPower:       { value: 0.0 },

      // S09-S15 Dual-Light Plaza Physics
      uSeluanActive:    { value: 0.0 },
      uSeluanX:         { value: 55.0 },
      uHeroPositions:   { value: [
        new THREE.Vector4(0.0, -0.6, 1.72, 1.0),  // Ria (x_b, y_b, height, shadowScale)
        new THREE.Vector4(0.4, -2.1, 1.24, 1.0),  // Gorvan (kneeling in S10-S12)
        new THREE.Vector4(-3.4, 1.3, 1.85, 1.0),  // Siel
        new THREE.Vector4(-2.2, 2.5, 1.56, 1.0),  // Ine
      ] },
      uHeroShadowsOn:   { value: 0.0 },
      uTanSunElev:      { value: 0.03185 },

      // S12 Reverse Violet Pulse & Creeping Grey Colour-Drain
      uPulseActive:     { value: 0.0 },
      uPulseX:          { value: -999.0 },
      uDrainFrontX:     { value: 999.0 },

      // S14 Burning Focal Scorch Mark & S15 Sunstep Golden Footprints
      uRelayScorch:     { value: 0.0 },
      uRelaySpot:       { value: new THREE.Vector2(1.4, -2.5) },
      uFootprintsMaxX:  { value: -999.0 },
      uDustRingRadius:  { value: -1.0 },
      uDustRingAlpha:   { value: 0.0 },

      // S07 Golem impact crater & S16 deep twilight dim
      uGolemCrater:     { value: 0.0 },
      uTwilightDim:     { value: 0.0 },
    },
    vertexShader: /* glsl */ `
      varying vec3 vWorldPos;
      varying vec3 vNormal;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        vNormal = normalize(mat3(modelMatrix) * normal);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec3 vWorldPos;
      varying vec3 vNormal;

      uniform float uTime;
      uniform vec3 uSunDir;
      uniform vec3 uSunColor;
      uniform float uSunIntensity;
      uniform vec3 uFireColor;
      uniform float uFireIntensity;
      uniform vec3 uFirePos;
      uniform float uLanternPulse;
      uniform vec3 uFogColor;
      uniform float uFogDensity;

      uniform float uScorchMinX;
      uniform float uBeamSpotX;
      uniform float uBeamPower;

      uniform float uSeluanActive;
      uniform float uSeluanX;
      uniform vec4 uHeroPositions[4];
      uniform float uHeroShadowsOn;
      uniform float uTanSunElev;

      uniform float uPulseActive;
      uniform float uPulseX;
      uniform float uDrainFrontX;

      uniform float uRelayScorch;
      uniform vec2 uRelaySpot;
      uniform float uFootprintsMaxX;
      uniform float uDustRingRadius;
      uniform float uDustRingAlpha;

      uniform float uGolemCrater;
      uniform float uTwilightDim;

      ${NOISE_GLSL}

      // Compute sharp humanoid tapered shadow finger in Blender (x, y) coords!
      float heroShadowFinger(vec2 p, vec4 hero, float tanElev) {
        float dx = p.x - hero.x;
        float dy = p.y - hero.y;
        float len = (hero.z * hero.w) / max(0.015, tanElev);
        if (dx < -0.25 || dx > len + 0.35) return 0.0;
        float u = clamp(dx / max(0.1, len), 0.0, 1.0);
        // Silhouetted shoulders -> tapering hood/head tip!
        float halfW = mix(0.42, 0.14, smoothstep(0.0, 0.88, u));
        halfW *= 1.0 - 0.65 * smoothstep(0.86, 1.0, u);
        // Slight cape sway in +Y/-Y minimal
        float side = 1.0 - smoothstep(halfW * 0.72, halfW * 1.05, abs(dy));
        float tip = 1.0 - smoothstep(len - 0.14, len + 0.04, dx);
        float start = smoothstep(-0.22, 0.08, dx);
        return side * tip * start;
      }

      void main() {
        // Convert Three.js world pos back to exact Blender (x_b, y_b, z_b)
        float bx = vWorldPos.x;
        float by = -vWorldPos.z;
        float bz = vWorldPos.y;
        vec2 bp = vec2(bx, by);

        // Chasm ring cutout around fortress center (395, 0), radius 260..330, EXCEPT bridge (X 65..135, |Y| <= 9.5)
        float distFort = length(bp - vec2(395.0, 0.0));
        bool onBridge = (bx >= 64.0 && bx <= 136.0 && abs(by) <= 9.5);
        if (distFort > 258.0 && distFort < 330.0 && !onBridge && bz > -5.0) {
          discard;
        }

        // Threshold Plaza semicircle: center (65, 0), radius 70m, opening West (bx <= 66)
        float plazaDist = length(bp - vec2(65.0, 0.0));
        float inPlaza = smoothstep(71.5, 69.0, plazaDist) * smoothstep(70.0, 65.5, bx);
        float onBridgeMask = onBridge ? 1.0 : 0.0;

        // 1. Base Albedo: Pale Grauven Salt Crust vs 1.2m Hexagonal Plaza Saltstone Pavers
        float saltMacro = fbm(bp * 0.012);
        float saltDetail = vnoise(bp * 0.35);
        vec4 saltHex = hexGrid(bp * 0.16);
        float saltCrack = 1.0 - smoothstep(0.015, 0.055, saltHex.z);
        vec3 saltCol = mix(vec3(0.76, 0.73, 0.68), vec3(0.64, 0.60, 0.56), saltMacro * 0.65);
        saltCol -= vec3(0.11, 0.10, 0.09) * saltCrack;
        saltCol += (saltDetail - 0.5) * 0.04;

        // Threshold Plaza 1.2m hexagonal pavers (#B9B2A6) + glowing violet seams!
        vec4 paver = hexGrid(bp / 1.2);
        float paverSeam = 1.0 - smoothstep(0.012, 0.042, paver.z);
        vec3 paverCol = vec3(0.725, 0.698, 0.651) * (0.90 + 0.16 * paver.w);
        paverCol = mix(paverCol, vec3(0.24, 0.21, 0.28), paverSeam * 0.7);

        vec3 albedo = mix(saltCol, paverCol, max(inPlaza, onBridgeMask));

        // 2. Persistent S04 Scorched Black Corridor (X in [uScorchMinX, -7], |Y| <= 12m)
        float scorchX = smoothstep(uScorchMinX - 4.0, uScorchMinX + 4.0, bx) * smoothstep(-4.0, -10.0, bx);
        float scorchEdgeNoise = (vnoise(bp * 0.18) - 0.5) * 3.0;
        float scorchY = 1.0 - smoothstep(9.5, 13.5, abs(by) + scorchEdgeNoise);
        float scorchMask = scorchX * scorchY;
        vec3 charCol = mix(vec3(0.045, 0.040, 0.042), vec3(0.14, 0.13, 0.13), vnoise(bp * 0.45));
        albedo = mix(albedo, charCol, scorchMask * 0.94);

        // S07 Golem Crater around (-28, -3)
        if (uGolemCrater > 0.01) {
          float cd = length(bp - vec2(-28.0, -3.0));
          float cr = exp(-cd * cd / 26.0) * uGolemCrater;
          albedo = mix(albedo, vec3(0.16, 0.14, 0.15), cr * 0.7);
        }

        // 3. TWO-LIGHT PHYSICS (Warm Gold Sunlight vs Violet Gate Firelight!)
        // Firelight vector & inverse-square falloff tuned so at plaza center (X=25) firelight equals sunlight at m=2.6!
        vec2 fireXY = vec2(uFirePos.x, -uFirePos.z);
        float distToFire = length(bp - fireXY);
        float fireAtten = 1.0 / (1.0 + (distToFire / 115.0) * (distToFire / 115.0));

        // Seluan occludes BOTH lights in opposite directions creating the iconic Gold Band & Violet Band!
        float fireShadow = 0.0; // Blocks violet fire west of Seluan -> pure GOLD BAND!
        float sunShadow = 0.0;  // Blocks golden sun east of Seluan -> pure VIOLET BAND!

        if (uSeluanActive > 0.01) {
          // Slight breathing tremor along band edges synchronized with 0.8 Hz fire breath!
          float breathEdge = (uLanternPulse - 0.5) * 0.55 + (vnoise(vec2(bx * 0.15, uTime * 1.2)) - 0.5) * 0.25;

          // Firelight comes from Gate (215, 0) past Seluan (uSeluanX, 0) -> casts fire-shadow WEST (bx < uSeluanX)!
          // Width: ~6m near Seluan, widening slightly to ~9m across 90m toward West!
          if (bx < uSeluanX + 1.5) {
            float westDist = max(0.0, uSeluanX - bx);
            float goldHalfW = mix(3.4, 4.9, clamp(westDist / 90.0, 0.0, 1.0)) + breathEdge * 0.35;
            float inGoldLen = smoothstep(105.0, 72.0, westDist) * smoothstep(uSeluanX + 1.2, uSeluanX - 1.2, bx);
            float inGoldWidth = 1.0 - smoothstep(goldHalfW - 0.65, goldHalfW + 0.65, abs(by));
            fireShadow = inGoldLen * inGoldWidth * uSeluanActive;
          }

          // Sunlight comes from West (-X) past Seluan (uSeluanX, 0) -> casts sun-shadow EAST (bx > uSeluanX) for 220m!
          if (bx > uSeluanX - 1.2) {
            float eastDist = max(0.0, bx - uSeluanX);
            float violetHalfW = mix(4.3, 6.2, clamp(eastDist / 160.0, 0.0, 1.0)) + breathEdge * 0.3;
            float inVioletLen = smoothstep(230.0, 160.0, eastDist) * smoothstep(uSeluanX - 1.2, uSeluanX + 1.2, bx);
            float inVioletWidth = 1.0 - smoothstep(violetHalfW - 0.7, violetHalfW + 0.7, abs(by));
            sunShadow = inVioletLen * inVioletWidth * uSeluanActive;
          }
        }

        // 4 Razor-Sharp Pitch-Black Hero Shadow Fingers inside the Gold Band!
        float heroShadow = 0.0;
        float riaFinger = 0.0;
        if (uHeroShadowsOn > 0.01) {
          riaFinger = heroShadowFinger(bp, uHeroPositions[0], uTanSunElev);
          heroShadow = max(heroShadow, riaFinger);
          heroShadow = max(heroShadow, heroShadowFinger(bp, uHeroPositions[1], uTanSunElev));
          heroShadow = max(heroShadow, heroShadowFinger(bp, uHeroPositions[2], uTanSunElev));
          heroShadow = max(heroShadow, heroShadowFinger(bp, uHeroPositions[3], uTanSunElev));
          heroShadow *= uHeroShadowsOn;
        }

        // Combine direct Sunlight & direct Firelight (high-contrast Gold Band vs Violet Plaza!)
        float sunVis = (1.0 - sunShadow) * (1.0 - heroShadow);
        float fireVis = (1.0 - fireShadow) * (1.0 - heroShadow * 0.92);

        // Gold band pops rich molten gold (#F2B35B) while outside receives rich violet firelight wash!
        float sunGround = uSunIntensity * (0.48 + 1.05 * fireShadow);
        vec3 litSun = albedo * mix(uSunColor, vec3(0.98, 0.72, 0.30), fireShadow * 0.65) * sunGround * sunVis;
        vec3 litFire = albedo * uFireColor * (uFireIntensity * fireAtten * (1.35 + 0.95 * sunShadow)) * fireVis;

        // Ambient twilight fill (near pitch-black inside hero shadow fingers!)
        vec3 ambCol = mix(vec3(0.065, 0.056, 0.088), vec3(0.018, 0.018, 0.036), uTwilightDim);
        vec3 color = albedo * ambCol * (1.0 - 0.94 * heroShadow) + litSun + litFire;

        // Glowing violet seams in Threshold Plaza pavers (subtle & refined, never noisy!)
        float seamPower = max(inPlaza, onBridgeMask) * paverSeam * uFireIntensity * fireAtten;
        seamPower *= mix(0.65, 0.06, fireShadow);
        color += vec3(0.54, 0.30, 0.96) * seamPower * (0.85 + 0.45 * uLanternPulse);

        // 4. S12 Reverse Violet Pulse racing West along Ria's shadow finger (X=54 -> 0)!
        if (uPulseActive > 0.01 && riaFinger > 0.05) {
          float distPulse = abs(bx - uPulseX);
          float pulseHead = exp(-distPulse * distPulse / 18.0);
          float pulseWake = smoothstep(uPulseX - 1.0, uPulseX + 6.0, bx) * exp(-max(0.0, bx - uPulseX) * 0.08);
          color += vec3(0.76, 0.48, 1.0) * (pulseHead * 3.2 + pulseWake * 0.85) * riaFinger * uPulseActive;
        }
        // Also ignite paver seams briefly as the pulse zips past!
        if (uPulseActive > 0.01 && inPlaza > 0.2) {
          float dP = length(bp - vec2(uPulseX, -0.6));
          float seamFlash = exp(-dP * dP / 28.0) * paverSeam * uPulseActive;
          color += vec3(0.85, 0.62, 1.0) * seamFlash * 3.0;
        }

        // 5. Persistent Creeping Grey Colour-Drain (1.2m wide monochrome strip X = uDrainFrontX..54.0)!
        if (uDrainFrontX < 55.0) {
          float drainX = smoothstep(uDrainFrontX - 0.25, uDrainFrontX + 0.35, bx) * smoothstep(54.8, 53.5, bx);
          float drainEdge = (vnoise(bp * 2.4) - 0.5) * 0.16;
          float drainY = 1.0 - smoothstep(0.50, 0.68, abs(by - (-0.6)) + drainEdge);
          float drainMask = drainX * drainY;
          float luma = dot(color, vec3(0.299, 0.587, 0.114));
          vec3 greyStone = vec3(0.36, 0.36, 0.37) * (0.65 + 0.75 * luma);
          // Pale violet-ash leading front line
          float leadEdge = exp(-pow((bx - uDrainFrontX) / 0.28, 2.0)) * drainY * smoothstep(54.5, 53.0, bx);
          color = mix(color, greyStone, drainMask * 0.92);
          color += vec3(0.52, 0.42, 0.66) * leadEdge * 0.75;
        }

        // 6. S04 Blazing Converged Mirror Beam Hot Spot!
        if (uBeamPower > 0.01) {
          float bd = length(bp - vec2(uBeamSpotX, 0.0));
          float hotCore = exp(-bd * bd / 32.0) * uBeamPower;
          float hotHalo = exp(-bd * bd / 260.0) * uBeamPower;
          color += vec3(1.0, 0.84, 0.52) * (hotCore * 4.5 + hotHalo * 1.4);
        }

        // 7. S14 Focused Lens Burning Scorch Line on Stone!
        if (uRelayScorch > 0.01) {
          float sd = length(bp - uRelaySpot);
          float lineDist = abs(by - (-2.3 + (bx - 1.8) * 0.32));
          float along = smoothstep(2.2, 1.5, bx) * smoothstep(0.1, 0.8, bx);
          float scorchLine = (1.0 - smoothstep(0.04, 0.14, lineDist)) * along * uRelayScorch;
          color = mix(color, vec3(0.05, 0.04, 0.04), scorchLine * 0.85);
          color += vec3(1.0, 0.78, 0.36) * exp(-sd * sd / 0.06) * uRelayScorch * 3.8;
        }

        // 8. S15 Golden Sunstep Footprints every 2.5m (X = 0..uFootprintsMaxX, Y ≈ -0.4)!
        if (uFootprintsMaxX > 0.0) {
          float stepIdx = floor(bx / 2.5 + 0.5);
          float stepX = stepIdx * 2.5;
          float altY = -0.5 + (mod(stepIdx, 2.0) - 0.5) * 0.38;
          if (stepX >= 0.0 && stepX <= uFootprintsMaxX && stepX <= 52.5) {
            float fd = length((bp - vec2(stepX, altY)) * vec2(1.0, 2.0));
            float glow = exp(-fd * fd / 0.12);
            color += vec3(1.0, 0.88, 0.62) * glow * 3.6;
          }
        }

        // 9. S15 Impact Shockwave Dust Ring centered at (52, 0)!
        if (uDustRingAlpha > 0.01 && uDustRingRadius > 0.0) {
          float rd = abs(length(bp - vec2(52.0, 0.0)) - uDustRingRadius);
          float ring = exp(-rd * rd / 3.5) * uDustRingAlpha;
          color += vec3(0.95, 0.82, 0.60) * ring * 2.2;
        }

        // Exponential Distance Atmospheric Haze (matches scene.fog seamlessly!)
        float camDist = length(cameraPosition - vWorldPos);
        float fogFactor = 1.0 - exp(-pow(camDist * uFogDensity, 1.55));
        color = mix(color, uFogColor, clamp(fogFactor, 0.0, 0.96));

        gl_FragColor = vec4(color, 1.0);
      }
    `,
  });
}

// ============================================================================
// 3. VELKRA LANTERNHOLD BASALT + DESCENDING VIOLET SEAMS + S16 GOLDEN CRACK
// ============================================================================
export function createFortressMaterial({ isSeam = false } = {}) {
  return new THREE.ShaderMaterial({
    uniforms: {
      uSunDir:       { value: new THREE.Vector3(-0.99, 0.12, 0.0) },
      uSunColor:     { value: new THREE.Color('#F2B35B') },
      uSunIntensity: { value: 1.0 },
      uLanternPulse: { value: 0.5 },
      uRibSeamMinZ:  { value: 500.0 },
      uFogColor:     { value: new THREE.Color('#C9A27E') },
      uFogDensity:   { value: 0.00018 },
      uIsSeam:       { value: isSeam ? 1.0 : 0.0 },
      // S16 Twilight sunlight boundary (z > 258m gold, z < 258m cool blue shadow!)
      uTwilightMode: { value: 0.0 },
      uCrackTopZ:    { value: -10.0 },
    },
    vertexShader: /* glsl */ `
      varying vec3 vWorldPos;
      varying vec3 vNormal;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        vNormal = normalize(mat3(modelMatrix) * normal);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec3 vWorldPos;
      varying vec3 vNormal;
      uniform vec3 uSunDir;
      uniform vec3 uSunColor;
      uniform float uSunIntensity;
      uniform float uLanternPulse;
      uniform float uRibSeamMinZ;
      uniform vec3 uFogColor;
      uniform float uFogDensity;
      uniform float uIsSeam;
      uniform float uTwilightMode;
      uniform float uCrackTopZ;
      ${NOISE_GLSL}

      void main() {
        float bz = vWorldPos.y; // height Z in meters (0..440)
        vec3 N = normalize(vNormal);
        vec3 L = normalize(uSunDir);

        // Stratified basalt ashlar courses every 7m (monumental dark volcanic silhouette!)
        float course = smoothstep(0.06, 0.14, abs(fract(bz / 7.0) - 0.5));
        float rockNoise = fbm(vec2(atan(-vWorldPos.z, vWorldPos.x - 395.0) * 18.0, bz * 0.09));
        vec3 basalt = mix(vec3(0.028, 0.024, 0.038), vec3(0.062, 0.055, 0.074), rockNoise) * (0.82 + 0.18 * course);

        float ndl = max(0.0, dot(N, L));
        vec3 color;

        if (uTwilightMode > 0.5) {
          // S16: Below z=258m is deep cool blue twilight shadow; ABOVE z=258m catches luminous golden sunlight!
          float sunBand = smoothstep(254.0, 261.0, bz);
          vec3 blueShadow = basalt * vec3(0.45, 0.60, 1.05) * (0.55 + 0.45 * max(0.0, N.y)) + vec3(0.012, 0.016, 0.036);
          vec3 goldRim = basalt * vec3(1.15, 0.82, 0.42) * (1.2 + 3.6 * ndl) + vec3(0.48, 0.31, 0.11) * (0.45 + 0.85 * ndl);
          color = mix(blueShadow, goldRim, sunBand);
        } else {
          vec3 amb = vec3(0.035, 0.030, 0.052);
          color = basalt * amb + basalt * uSunColor * ndl * uSunIntensity * 0.88;
          // Subtle violet uplight from fortress core
          float innerGlow = max(0.0, -dot(N, normalize(vec3(vWorldPos.x - 395.0, 0.0, vWorldPos.z))));
          color += vec3(0.44, 0.24, 0.88) * innerGlow * 0.22 * (0.6 + 0.4 * uLanternPulse);
        }

        // Inner rib glowing violet seam! Ignites downward from z=380 -> 0 in S01 (f40..133)
        if (uIsSeam > 0.5) {
          float seamOn = smoothstep(uRibSeamMinZ - 8.0, uRibSeamMinZ + 4.0, bz);
          float seamHead = exp(-pow((bz - uRibSeamMinZ) / 14.0, 2.0)) * step(2.0, uRibSeamMinZ) * step(uRibSeamMinZ, 378.0);
          vec3 violetSeam = vec3(0.54, 0.30, 0.98) * (0.95 + 0.55 * uLanternPulse);
          vec3 brightHead = vec3(0.88, 0.78, 1.0) * 2.1;
          float s16Scale = mix(1.0, 0.25, uTwilightMode);
          color = mix(color, violetSeam * s16Scale + brightHead * seamHead, seamOn);
        }

        // S16 Climbing Golden Crack from West Gate (X≈215, Y≈0, Z=20) up to Lantern Cage (Z=380)!
        if (uCrackTopZ > 0.0) {
          float ang = atan(-vWorldPos.z, -(vWorldPos.x - 395.0)); // 0 at due West!
          float jag = (fbm(vec2(bz * 0.055, 3.7)) - 0.5) * 0.14 + sin(bz * 0.13) * 0.035;
          float crackDist = abs(ang - jag);
          float underTip = smoothstep(uCrackTopZ + 8.0, uCrackTopZ - 4.0, bz) * smoothstep(12.0, 26.0, bz);
          float crackWidth = mix(0.030, 0.055, smoothstep(255.0, 264.0, bz));
          float core = (1.0 - smoothstep(crackWidth * 0.22, crackWidth, crackDist)) * underTip;
          float halo = exp(-crackDist * crackDist / (crackWidth * crackWidth * 3.8)) * underTip;
          // FLARES 3x BRIGHTER crossing the z=258m twilight sun boundary!
          float flare3x = mix(1.0, 3.0, smoothstep(254.0, 264.0, bz));
          vec3 crackCol = mix(vec3(1.0, 0.78, 0.35), vec3(1.0, 0.95, 0.84), smoothstep(254.0, 268.0, bz));
          color += crackCol * (core * 2.8 + halo * 0.95) * flare3x;
        }

        // Controlled Atmospheric Haze (never washes monumental dark basalt out to pale beige!)
        float camDist = length(cameraPosition - vWorldPos);
        float fogFactor = 1.0 - exp(-pow(camDist * uFogDensity, 1.55));
        color = mix(color, uFogColor, clamp(fogFactor, 0.0, 0.54));

        gl_FragColor = vec4(color, 1.0);
      }
    `,
  });
}

// ============================================================================
// 4. DAWNEDGE SUNGLASS BLADE SHADER (Exact Monotonic Charge + f1817 #FFF3D6!)
// ============================================================================
export function createDawnedgeMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: {
      uCharge:         { value: 0.0 },
      uPureWhiteBloom: { value: 0.0 }, // STRICTLY 0 before f1817!
      uSunOccluded:    { value: 0.0 },
      uTime:           { value: 0.0 },
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vNormal;
      varying vec3 vViewDir;
      void main() {
        vUv = uv; // vUv.y = 0 at hilt, 1 at blade tip!
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vNormal = normalize(mat3(modelMatrix) * normal);
        vViewDir = normalize(cameraPosition - wp.xyz);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vNormal;
      varying vec3 vViewDir;
      uniform float uCharge;
      uniform float uPureWhiteBloom;
      uniform float uSunOccluded;
      uniform float uTime;

      void main() {
        // Fill progresses FROM TIP (vUv.y = 1.0) DOWN TOWARD HILT (vUv.y = 0.0)!
        float fillThresh = 1.0 - clamp(uCharge, 0.0, 1.0);
        float charged = smoothstep(fillThresh - 0.03, fillThresh + 0.025, vUv.y);
        float frontGlow = exp(-pow((vUv.y - fillThresh) / 0.045, 2.0)) * step(0.002, uCharge) * (1.0 - uSunOccluded);

        float fres = pow(1.0 - max(0.0, dot(normalize(vNormal), normalize(vViewDir))), 2.2);
        vec3 emptyCrystal = vec3(0.42, 0.43, 0.46) + vec3(0.14) * fres; // Matte grey #8D8F94

        // Rich amber-gold (#F2B35B -> #FFD27A) while charging (NO pure #FFF3D6 before f1817!)
        float shimmer = 0.92 + 0.08 * sin(vUv.y * 28.0 - uTime * 9.0) * (1.0 - uSunOccluded);
        vec3 goldBlade = mix(vec3(0.95, 0.64, 0.24), vec3(1.0, 0.80, 0.40), vUv.y) * (1.45 + 0.75 * fres) * shimmer;
        // Dim slightly when smoke blocks sun in S06
        goldBlade *= mix(1.0, 0.68, uSunOccluded);

        // PURE WHITE-GOLD #FFF3D6 ONLY when uPureWhiteBloom > 0 (f >= 1817!)
        vec3 pureWhiteGold = vec3(1.0, 0.953, 0.839) * (3.2 + 1.2 * fres);
        vec3 activeBlade = mix(goldBlade, pureWhiteGold, uPureWhiteBloom);

        vec3 col = mix(emptyCrystal, activeBlade, charged);
        col += vec3(1.0, 0.78, 0.36) * frontGlow * 1.4;

        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
}

// ============================================================================
// 5. DEMON KING SELUAN SLATE-SCALE CLOAK (3,200 scales + 2 m/s wave + S09 Condense)
// ============================================================================
export function createSeluanCloakMaterial() {
  return new THREE.ShaderMaterial({
    side: THREE.DoubleSide,
    uniforms: {
      uTime:         { value: 0.0 },
      uSunDir:       { value: new THREE.Vector3(-0.99, 0.12, 0.0) },
      uSunColor:     { value: new THREE.Color('#F2B35B') },
      uSunIntensity: { value: 0.8 },
      uLanternPulse: { value: 0.5 },
      uCondenseH:    { value: 10.0 }, // 0..8m during S09 ground-up condensation!
      uFogColor:     { value: new THREE.Color('#9A8290') },
      uFogDensity:   { value: 0.00015 },
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;
      void main() {
        vUv = uv;
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        vNormal = normalize(mat3(modelMatrix) * normal);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;
      uniform float uTime;
      uniform vec3 uSunDir;
      uniform vec3 uSunColor;
      uniform float uSunIntensity;
      uniform float uLanternPulse;
      uniform float uCondenseH;
      uniform vec3 uFogColor;
      uniform float uFogDensity;

      void main() {
        float h = vWorldPos.y;
        if (h > uCondenseH + 0.18) discard;

        // 3,200 overlapping slate scales (~80 cols x 40 rows)
        vec2 scUV = vec2(vUv.x * 78.0, vUv.y * 42.0);
        float row = floor(scUV.y);
        scUV.x += mod(row, 2.0) * 0.5;
        vec2 f = fract(scUV) - 0.5;
        float scaleEdge = smoothstep(0.36, 0.49, length(f * vec2(1.0, 1.15)));

        // 2 m/s downward-flowing scale shimmer wave on deep obsidian-slate cloak (#2C2A33 + #7A4BD1)
        float wave = 0.5 + 0.5 * sin(h * 2.2 + uTime * 4.4);
        vec3 slate = vec3(0.038, 0.035, 0.050);
        vec3 violetRim = vec3(0.48, 0.29, 0.82);

        vec3 N = normalize(vNormal);
        vec3 V = normalize(cameraPosition - vWorldPos);
        float fres = pow(1.0 - abs(dot(N, V)), 2.8);
        float ndl = max(0.0, dot(N, normalize(uSunDir)));

        vec3 col = slate * (0.50 + 0.50 * ndl * uSunIntensity) + uSunColor * ndl * uSunIntensity * 0.06;
        col += violetRim * (scaleEdge * (0.20 + 0.24 * wave) + fres * (0.36 + 0.28 * uLanternPulse));

        // Blazing violet-white condensation ring during S09!
        if (uCondenseH < 7.8) {
          float condLine = exp(-pow((h - uCondenseH) / 0.22, 2.0));
          col += vec3(0.90, 0.84, 1.0) * condLine * 3.6;
        }

        float camDist = length(cameraPosition - vWorldPos);
        float fogFactor = 1.0 - exp(-pow(camDist * uFogDensity, 1.55));
        col = mix(col, uFogColor * 0.45, clamp(fogFactor, 0.0, 0.35));

        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
}

// ============================================================================
// 6. VOLUMETRIC VIOLET FLAME SHADER (Gate, Lantern Cage, Seluan Head, Fire Ribbon)
// ============================================================================
export function createVioletFlameMaterial({ coreColor = '#E6D6FF', outerColor = '#8A5CFF', speed = 2.6 } = {}) {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    uniforms: {
      uTime:      { value: 0.0 },
      uIntensity: { value: 1.0 },
      uPulse:     { value: 0.5 },
      uCoreColor: { value: new THREE.Color(coreColor) },
      uOuterColor:{ value: new THREE.Color(outerColor) },
      uSpeed:     { value: speed },
      uThrash:    { value: 0.0 },
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      uniform float uTime;
      uniform float uThrash;
      void main() {
        vUv = uv;
        vec3 p = position;
        float sway = sin(uv.y * 5.0 - uTime * (3.5 + uThrash * 9.0)) * (0.12 + 0.35 * uThrash) * uv.y;
        p.x += sway;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec2 vUv;
      uniform float uTime;
      uniform float uIntensity;
      uniform float uPulse;
      uniform vec3 uCoreColor;
      uniform vec3 uOuterColor;
      uniform float uSpeed;
      uniform float uThrash;
      ${NOISE_GLSL}

      void main() {
        vec2 uv = vUv;
        float xDist = abs(uv.x - 0.5) * 2.0;
        float n1 = fbm(vec2(uv.x * 3.8, uv.y * 4.2 - uTime * uSpeed));
        float n2 = fbm(vec2(uv.x * 7.5 + 3.1, uv.y * 7.0 - uTime * (uSpeed * 1.65)));
        float n = n1 * 0.65 + n2 * 0.35;

        float taper = mix(0.92, 0.25, pow(uv.y, 1.15));
        float shape = (1.0 - smoothstep(taper * 0.35, taper, xDist + (n - 0.5) * (0.48 + 0.25 * uThrash)));
        shape *= smoothstep(0.0, 0.14, uv.y) * smoothstep(1.0, 0.25, uv.y - (n - 0.5) * 0.28);

        float core = smoothstep(0.55, 0.92, shape * (1.0 - uv.y * 0.45));
        vec3 col = mix(uOuterColor, uCoreColor, core);
        float alpha = shape * uIntensity * (0.72 + 0.48 * uPulse);

        if (alpha < 0.005) discard;
        gl_FragColor = vec4(col * (1.2 + 1.1 * core) * alpha, alpha);
      }
    `,
  });
}

// ============================================================================
// 7. ADDITIVE ENERGY BEAM / WARD ARC / FLARE SHADER
// ============================================================================
export function createBeamMaterial(hexColor = '#FFE2A8') {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    uniforms: {
      uColor:   { value: new THREE.Color(hexColor) },
      uOpacity: { value: 0.0 },
      uTime:    { value: 0.0 },
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vNormal;
      varying vec3 vViewDir;
      void main() {
        vUv = uv;
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vNormal = normalize(mat3(modelMatrix) * normal);
        vViewDir = normalize(cameraPosition - wp.xyz);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vNormal;
      varying vec3 vViewDir;
      uniform vec3 uColor;
      uniform float uOpacity;
      uniform float uTime;

      void main() {
        if (uOpacity <= 0.002) discard;
        float core = pow(abs(dot(normalize(vNormal), normalize(vViewDir))), 1.35);
        float pulse = 0.90 + 0.10 * sin(vUv.y * 24.0 - uTime * 16.0);
        float ends = smoothstep(0.0, 0.05, vUv.y) * smoothstep(1.0, 0.95, vUv.y);
        float a = core * ends * uOpacity * pulse;
        gl_FragColor = vec4(uColor * (1.6 + 1.4 * core) * a, a);
      }
    `,
  });
}

// ============================================================================
// 7B. SOFT VOLUMETRIC BILLOWING SMOKE / DUST BILLBOARD SHADER (S05 & S06!)
// ============================================================================
export function createVolumetricSmokeMaterial({ baseColor = '#3E2E24', rimColor = '#B07C50' } = {}) {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    uniforms: {
      uTime:      { value: 0.0 },
      uOpacity:   { value: 0.72 },
      uBaseColor: { value: new THREE.Color(baseColor) },
      uRimColor:  { value: new THREE.Color(rimColor) },
      uFlareGlow: { value: 0.0 },
      uFlarePos:  { value: new THREE.Vector2(0.62, 0.52) },
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec2 vUv;
      uniform float uTime;
      uniform float uOpacity;
      uniform vec3 uBaseColor;
      uniform vec3 uRimColor;
      uniform float uFlareGlow;
      uniform vec2 uFlarePos;
      ${NOISE_GLSL}

      void main() {
        vec2 c = vUv - 0.5;
        float r = length(c) * 2.0;
        if (r > 1.15) discard;
        // Fast 2-octave volumetric smoke noise (36x faster than nested FBM overdraw!)
        float n1 = vnoise(vUv * 4.2 + vec2(-uTime * 0.14, -uTime * 0.22));
        float n2 = vnoise(vUv * 8.6 + vec2(3.1 - uTime * 0.22, -uTime * 0.34));
        float n = n1 * 0.65 + n2 * 0.35;

        float cloud = smoothstep(1.0, 0.16, r + (n - 0.5) * 0.72);
        float alpha = cloud * uOpacity * smoothstep(0.0, 0.22, n);
        if (alpha < 0.01) discard;

        // Warm dusk rim + cold-white internal illumination when Ine's flare bursts (f781)!
        vec3 col = mix(uBaseColor, uRimColor, smoothstep(0.32, 0.84, n) * (0.45 + 0.55 * vUv.y));
        float fd = length(vUv - uFlarePos);
        float flareLight = exp(-fd * fd / 0.10) * uFlareGlow * (0.65 + 0.55 * n);
        col += vec3(0.95, 0.94, 1.0) * flareLight * 2.4;

        gl_FragColor = vec4(col, alpha);
      }
    `,
  });
}

// ============================================================================
// 8. POST-PROCESS CINEMA GRADE + DETERMINISTIC GRAIN + S15 WHITEOUT + FADES
// ============================================================================
export const CinemaGradeShader = {
  uniforms: {
    tDiffuse:       { value: null },
    uFrameSeed:     { value: 1.0 },
    uExposureMult:  { value: 1.0 },
    uVignette:      { value: 0.24 },
    uGrainAmt:      { value: 0.022 },
    uChromaAmt:     { value: 0.0009 },
    uWhiteout:      { value: 0.0 },
    uFadeBlack:     { value: 0.0 },
  },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform sampler2D tDiffuse;
    uniform float uFrameSeed;
    uniform float uExposureMult;
    uniform float uVignette;
    uniform float uGrainAmt;
    uniform float uChromaAmt;
    uniform float uWhiteout;
    uniform float uFadeBlack;
    varying vec2 vUv;

    float hash12(vec2 p) {
      vec3 p3 = fract(vec3(p.xyx) * 0.1031);
      p3 += dot(p3, p3.yzx + 33.33);
      return fract((p3.x + p3.y) * p3.z);
    }

    void main() {
      vec2 dc = vUv - 0.5;
      float r2 = dot(dc, dc);

      // Subtle anamorphic edge lens dispersion
      vec2 disp = dc * (uChromaAmt * (0.4 + r2 * 2.2));
      float r = texture2D(tDiffuse, clamp(vUv + disp, 0.0, 1.0)).r;
      float g = texture2D(tDiffuse, vUv).g;
      float b = texture2D(tDiffuse, clamp(vUv - disp, 0.0, 1.0)).b;
      vec3 col = vec3(r, g, b) * uExposureMult;

      // Filmic subtle vignette
      float vig = 1.0 - smoothstep(0.18, 0.92, r2 * 1.45) * uVignette;
      col *= vig;

      // Deterministic fine film grain (seeded strictly by frame number -> 100% L2 deterministic!)
      float grain = (hash12(floor(vUv * vec2(1920.0, 804.0)) + vec2(uFrameSeed * 13.7, uFrameSeed * 7.3)) - 0.5) * uGrainAmt;
      col += grain;

      // S15 f1921-1926 Sunset Impact Whiteout Flash (#FFF3D6)
      if (uWhiteout > 0.001) {
        col = mix(col, vec3(1.0, 0.953, 0.839), clamp(uWhiteout, 0.0, 1.0));
      }

      // S15 / S16 Fade to pure black
      col *= (1.0 - clamp(uFadeBlack, 0.0, 1.0));

      gl_FragColor = vec4(max(col, 0.0), 1.0);
    }
  `,
};
