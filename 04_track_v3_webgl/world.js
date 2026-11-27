// ============================================================================
// world.js — Procedural Velkra Lanternhold (440m), Chasm, Bridge, Southspur,
// 12 Bronze Mirror Dishes, Persistent Saltplain, Smoke, Dust & Rubble
// ============================================================================
import * as THREE from 'three';
import { B, clamp, lerp, smoothstep, mulberry32 } from './clock.js';
import {
  createSkyMaterial,
  createSaltGroundMaterial,
  createFortressMaterial,
  createVioletFlameMaterial,
  createBeamMaterial,
  createVolumetricSmokeMaterial,
} from './shaders.js';

export function createWorld(scene) {
  const worldRoot = new THREE.Group();
  scene.add(worldRoot);

  // --------------------------------------------------------------------------
  // 1. SKY DOME (24km radius so 4.5km fortress & distant cameras fit inside!)
  // --------------------------------------------------------------------------
  const skyMat = createSkyMaterial();
  const skyDome = new THREE.Mesh(new THREE.SphereGeometry(24000, 64, 32), skyMat);
  skyDome.frustumCulled = false;
  worldRoot.add(skyDome);

  // --------------------------------------------------------------------------
  // 2. GRAUVEN SALTMARCH + THRESHOLD PLAZA GROUND PLANE
  // --------------------------------------------------------------------------
  const groundMat = createSaltGroundMaterial();
  const groundGeo = new THREE.PlaneGeometry(7600, 6000, 48, 48);
  groundGeo.rotateX(-Math.PI / 2);
  // Subtle micro-undulation (< 0.5m) strictly outside Threshold Plaza & bridge
  const gPos = groundGeo.attributes.position;
  for (let i = 0; i < gPos.count; i++) {
    const gx = gPos.getX(i);
    const gz = gPos.getZ(i);
    const distPlaza = Math.hypot(gx - 65, gz);
    const distScorch = Math.abs(gz);
    if (distPlaza > 100 && distScorch > 20) {
      const h = (Math.sin(gx * 0.006) * Math.cos(gz * 0.008) + Math.sin((gx + gz) * 0.015) * 0.4) * 0.32;
      gPos.setY(i, h);
    }
  }
  groundGeo.computeVertexNormals();
  const groundMesh = new THREE.Mesh(groundGeo, groundMat);
  groundMesh.position.set(-1000, 0, 0);
  worldRoot.add(groundMesh);

  // Dedicated high-resolution Threshold Plaza & Bridge surface mesh for crisp closeups (S09-S15)
  const plazaGeo = new THREE.CircleGeometry(72, 64, Math.PI * 0.5, Math.PI);
  plazaGeo.rotateX(-Math.PI / 2);
  const plazaMesh = new THREE.Mesh(plazaGeo, groundMat);
  plazaMesh.position.set(65, 0.03, 0);
  worldRoot.add(plazaMesh);

  // --------------------------------------------------------------------------
  // 3. CHASM RING (r = 260..330m around (395, 0), floor -180m) & STONE BRIDGE
  // --------------------------------------------------------------------------
  const chasmGroup = new THREE.Group();
  worldRoot.add(chasmGroup);

  const cliffMat = new THREE.MeshStandardMaterial({
    color: 0x221d26,
    roughness: 0.94,
    metalness: 0.06,
    flatShading: true,
  });

  // Inner cliff (r=258m) & Outer cliff (r=330m)
  const innerCliff = new THREE.Mesh(new THREE.CylinderGeometry(258, 265, 185, 64, 4, true), cliffMat);
  innerCliff.position.set(395, -92.5, 0);
  chasmGroup.add(innerCliff);

  const outerCliff = new THREE.Mesh(new THREE.CylinderGeometry(330, 322, 185, 64, 4, true), cliffMat);
  outerCliff.material = cliffMat.clone();
  outerCliff.material.side = THREE.BackSide;
  outerCliff.position.set(395, -92.5, 0);
  chasmGroup.add(outerCliff);

  // Deep chasm floor with subtle violet abyss glow
  const abyssMat = new THREE.MeshBasicMaterial({ color: 0x160d24 });
  const abyssFloor = new THREE.Mesh(new THREE.RingGeometry(240, 345, 64), abyssMat);
  abyssFloor.rotation.x = -Math.PI / 2;
  abyssFloor.position.set(395, -178, 0);
  chasmGroup.add(abyssFloor);

  // Glowing violet cave slits along chasm cliff walls
  const caveMat = new THREE.MeshBasicMaterial({ color: 0x8a5cff });
  const caveInst = new THREE.InstancedMesh(new THREE.BoxGeometry(5.5, 3.2, 2.0), caveMat, 48);
  const dummy = new THREE.Object3D();
  const rngWorld = mulberry32(44001);
  for (let i = 0; i < 48; i++) {
    const a = (i / 48) * Math.PI * 2 + (rngWorld() - 0.5) * 0.08;
    const r = i % 2 === 0 ? 259 : 329;
    const y = -28 - rngWorld() * 115;
    dummy.position.set(395 + Math.cos(a) * r, y, Math.sin(a) * r);
    dummy.rotation.set(0, -a, 0);
    dummy.scale.set(0.6 + rngWorld() * 1.4, 0.7 + rngWorld() * 1.2, 1);
    dummy.updateMatrix();
    caveInst.setMatrixAt(i, dummy.matrix);
  }
  caveInst.instanceMatrix.needsUpdate = true;
  chasmGroup.add(caveInst);

  // Single-Span Arched Stone Bridge (X = 65..135, width = 18m, parapets = 1.2m)
  const bridgeGroup = new THREE.Group();
  worldRoot.add(bridgeGroup);

  const bridgeDeck = new THREE.Mesh(new THREE.BoxGeometry(72, 1.4, 18.0), groundMat);
  bridgeDeck.position.set(100, -0.66, 0);
  bridgeGroup.add(bridgeDeck);

  const parapetMat = new THREE.MeshStandardMaterial({ color: 0x3a3442, roughness: 0.88, metalness: 0.1 });
  for (const sideZ of [-8.6, 8.6]) {
    const parapet = new THREE.Mesh(new THREE.BoxGeometry(72, 1.2, 0.85), parapetMat);
    parapet.position.set(100, 0.62, sideZ);
    bridgeGroup.add(parapet);
    // Masonry bollards every 10m
    for (let bx = 70; bx <= 130; bx += 10) {
      const post = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.75, 1.25), parapetMat);
      post.position.set(bx, 0.88, sideZ);
      bridgeGroup.add(post);
    }
  }
  // Underside masonry arch spanning the chasm
  const archCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(64, -22, 0),
    new THREE.Vector3(82, -5.5, 0),
    new THREE.Vector3(100, -1.6, 0),
    new THREE.Vector3(118, -5.5, 0),
    new THREE.Vector3(136, -22, 0),
  ]);
  const archGeo = new THREE.TubeGeometry(archCurve, 24, 3.8, 6, false);
  archGeo.scale(1, 1, 2.2);
  bridgeGroup.add(new THREE.Mesh(archGeo, parapetMat));

  // Glowing fire-channel strip down center of bridge (lights up as S09 Fire Ribbon crosses!)
  const bridgeSeamMat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    uniforms: {
      uFrontX: { value: 215.0 },
      uPower:  { value: 0.0 },
      uPulse:  { value: 0.5 },
    },
    vertexShader: `varying vec3 vWp; void main(){ vec4 w=modelMatrix*vec4(position,1.0); vWp=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `
      varying vec3 vWp;
      uniform float uFrontX;
      uniform float uPower;
      uniform float uPulse;
      void main(){
        float lit = smoothstep(uFrontX - 4.0, uFrontX + 8.0, vWp.x) * uPower;
        if(lit < 0.01) discard;
        vec3 col = vec3(0.62, 0.36, 1.0) * (1.4 + 0.8 * uPulse) * lit;
        gl_FragColor = vec4(col, lit);
      }
    `,
  });
  const bridgeSeam = new THREE.Mesh(new THREE.PlaneGeometry(72, 1.6), bridgeSeamMat);
  bridgeSeam.rotation.x = -Math.PI / 2;
  bridgeSeam.position.set(100, 0.08, 0);
  bridgeGroup.add(bridgeSeam);

  // --------------------------------------------------------------------------
  // 4. VELKRA LANTERNHOLD — Exact §3.1 440m Onion-Cage Basalt Fortress at (395, 0)
  // NO eye tower, NO burning eye, NO gothic spires!
  // --------------------------------------------------------------------------
  const fortressGroup = new THREE.Group();
  fortressGroup.position.set(395, 0, 0);
  worldRoot.add(fortressGroup);

  const basaltMat = createFortressMaterial({ isSeam: false });
  const ribSeamMat = createFortressMaterial({ isSeam: true });
  const patinaBronzeMat = new THREE.MeshStandardMaterial({
    color: 0x4f685c,
    roughness: 0.58,
    metalness: 0.65,
  });

  // 4A. Basalt Drum (r=180m base -> r=170.2m top at z=70m, 8 deg batter)
  const drumMesh = new THREE.Mesh(new THREE.CylinderGeometry(170.2, 180.0, 70, 48, 6), basaltMat);
  drumMesh.position.y = 35;
  fortressGroup.add(drumMesh);

  // Crown rim cornice on top of drum
  const drumCrown = new THREE.Mesh(new THREE.TorusGeometry(174, 4.2, 8, 48), basaltMat);
  drumCrown.rotation.x = Math.PI / 2;
  drumCrown.position.y = 70;
  fortressGroup.add(drumCrown);

  // 4B. 24 Radial Buttresses at 7.5° + 15°*i (leaves West 180° gate open!)
  const buttressGeo = new THREE.BoxGeometry(22, 72, 11);
  for (let i = 0; i < 24; i++) {
    const ang = ((7.5 + 15 * i) * Math.PI) / 180;
    const bMesh = new THREE.Mesh(buttressGeo, basaltMat);
    const r = 178;
    bMesh.position.set(Math.cos(ang) * r, 34, -Math.sin(ang) * r);
    bMesh.rotation.y = ang;
    bMesh.rotation.z = -0.14; // 8 deg inward batter
    fortressGroup.add(bMesh);
  }

  // 4C. 772 Instanced Window Slits (0.6m x 2.0m) glowing violet around drum!
  const slitMat = new THREE.MeshBasicMaterial({ color: 0x9b6bff });
  const slitInst = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.95, 2.5), slitMat, 772);
  let slitIdx = 0;
  const tiers = [14, 28, 42, 56];
  for (let t = 0; t < tiers.length && slitIdx < 772; t++) {
    const zH = tiers[t];
    const rDrum = lerp(180.4, 170.6, zH / 70.0);
    const count = 193;
    for (let k = 0; k < count && slitIdx < 772; k++) {
      const ang = (k / count) * Math.PI * 2;
      // Skip West Gate opening (angle ≈ PI, i.e., -X direction)
      const distWest = Math.abs(Math.atan2(Math.sin(ang - Math.PI), Math.cos(ang - Math.PI)));
      if (distWest < 0.14 && zH < 46) continue;
      dummy.position.set(Math.cos(ang) * rDrum, zH, -Math.sin(ang) * rDrum);
      dummy.rotation.set(0, ang + Math.PI * 0.5, 0);
      dummy.scale.set(1, 1, 1);
      dummy.updateMatrix();
      slitInst.setMatrixAt(slitIdx++, dummy.matrix);
    }
  }
  slitInst.count = slitIdx;
  slitInst.instanceMatrix.needsUpdate = true;
  fortressGroup.add(slitInst);

  // 4D. 24 Curving Onion-Cage Stone Ribs (r=186,z=70 -> bulge r=208,z=165 -> r=24,z=350) + Inner Glowing Violet Seams!
  const ribCurves = [];
  for (let i = 0; i < 24; i++) {
    const ang = ((7.5 + 15 * i) * Math.PI) / 180;
    const ca = Math.cos(ang);
    const sa = -Math.sin(ang);

    const pts = [];
    const seamPts = [];
    const segs = 16;
    for (let s = 0; s <= segs; s++) {
      const u = s / segs;
      const z = lerp(70, 350, u);
      // Graceful onion profile: starts r=186, bulges outward to ~206 around u=0.30, pinches smoothly to r=24 at top!
      const bulge = Math.sin(u * Math.PI) * 56.0 * (1.0 - 0.35 * u);
      const r = lerp(186, 24, Math.pow(u, 1.35)) + bulge;
      pts.push(new THREE.Vector3(ca * r, z, sa * r));
      seamPts.push(new THREE.Vector3(ca * (r - 5.2), z, sa * (r - 5.2)));
    }
    const curve = new THREE.CatmullRomCurve3(pts);
    ribCurves.push({ ang, curve });

    // Tapered rib TubeGeometry (14x10m base -> 5x4m top)
    const ribGeo = new THREE.TubeGeometry(curve, 24, 6.2, 6, false);
    const rp = ribGeo.attributes.position;
    for (let v = 0; v < rp.count; v++) {
      const vx = rp.getX(v);
      const vy = rp.getY(v);
      const vz = rp.getZ(v);
      const u = clamp((vy - 70) / 280, 0, 1);
      const cPt = curve.getPoint(u);
      const taper = lerp(1.18, 0.42, u);
      rp.setXYZ(v, cPt.x + (vx - cPt.x) * taper, cPt.y + (vy - cPt.y) * taper, cPt.z + (vz - cPt.z) * taper);
    }
    ribGeo.computeVertexNormals();
    fortressGroup.add(new THREE.Mesh(ribGeo, basaltMat));

    // Inner glowing violet seam running along every rib!
    const seamCurve = new THREE.CatmullRomCurve3(seamPts);
    const seamGeo = new THREE.TubeGeometry(seamCurve, 24, 1.65, 4, false);
    fortressGroup.add(new THREE.Mesh(seamGeo, ribSeamMat));
  }

  // Helper to evaluate rib radius at height z
  function ribRadiusAtZ(z) {
    const u = clamp((z - 70) / 280, 0, 1);
    const bulge = Math.sin(u * Math.PI) * 56.0 * (1.0 - 0.35 * u);
    return lerp(186, 24, Math.pow(u, 1.35)) + bulge;
  }

  // 4E. 3 Patina-Bronze Ring Bands (z=150, 240, 310) + 60 Faded Sentries (2.1m)
  const ringZs = [150, 240, 310];
  const sentryMat = new THREE.MeshStandardMaterial({ color: 0x1e1c22, emissive: 0x5c36a8, emissiveIntensity: 0.7, roughness: 0.9 });
  const sentryInst = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.35, 1.4, 4, 6), sentryMat, 60);
  let sentryIdx = 0;
  for (const rz of ringZs) {
    const rr = ribRadiusAtZ(rz) - 2.0;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(rr, 2.4, 8, 48), patinaBronzeMat);
    ring.rotation.x = Math.PI / 2;
    ring.position.y = rz;
    fortressGroup.add(ring);

    for (let k = 0; k < 20 && sentryIdx < 60; k++) {
      const a = (k / 20) * Math.PI * 2 + rz * 0.01;
      dummy.position.set(Math.cos(a) * (rr + 1.5), rz + 3.2, -Math.sin(a) * (rr + 1.5));
      dummy.rotation.set(0.18, a, 0);
      dummy.scale.set(1, 1, 1);
      dummy.updateMatrix();
      sentryInst.setMatrixAt(sentryIdx++, dummy.matrix);
    }
  }
  sentryInst.instanceMatrix.needsUpdate = true;
  fortressGroup.add(sentryInst);

  // 4F. 24 Catenary Hanging Chains between ribs (z=100..300)
  const chainMat = new THREE.MeshStandardMaterial({ color: 0x26222c, roughness: 0.6, metalness: 0.75 });
  for (let i = 0; i < 24; i++) {
    const zStart = 120 + (i % 4) * 48;
    const a1 = ((7.5 + 15 * i) * Math.PI) / 180;
    const a2 = ((7.5 + 15 * ((i + 1) % 24)) * Math.PI) / 180;
    const aMid = (a1 + a2) * 0.5;
    const r = ribRadiusAtZ(zStart) - 2.5;
    const cCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(Math.cos(a1) * r, zStart, -Math.sin(a1) * r),
      new THREE.Vector3(Math.cos(aMid) * (r - 2), zStart - 16, -Math.sin(aMid) * (r - 2)),
      new THREE.Vector3(Math.cos(a2) * r, zStart, -Math.sin(a2) * r),
    ]);
    fortressGroup.add(new THREE.Mesh(new THREE.TubeGeometry(cCurve, 10, 0.72, 4, false), chainMat));
  }

  // 4G. 7 Slender Needle Towers inside the Onion Cage (z = 120..260m) + Skybridges
  const towerSpecs = [
    { r: 85, a: 0.4,  h: 245, w: 8.5 },
    { r: 78, a: 1.35, h: 215, w: 7.5 },
    { r: 92, a: 2.35, h: 255, w: 9.0 },
    { r: 88, a: 3.75, h: 260, w: 9.2 },
    { r: 74, a: 4.55, h: 195, w: 7.0 },
    { r: 95, a: 5.45, h: 230, w: 8.0 },
    { r: 42, a: 2.95, h: 275, w: 9.5 },
  ];
  const towerPositions = [];
  for (const ts of towerSpecs) {
    const tx = Math.cos(ts.a) * ts.r;
    const tz = -Math.sin(ts.a) * ts.r;
    towerPositions.push(new THREE.Vector3(tx, ts.h * 0.55, tz));
    const bodyH = ts.h - 45;
    const body = new THREE.Mesh(new THREE.CylinderGeometry(ts.w * 0.55, ts.w, bodyH, 6), basaltMat);
    body.position.set(tx, bodyH * 0.5 + 30, tz);
    fortressGroup.add(body);
    const needle = new THREE.Mesh(new THREE.ConeGeometry(ts.w * 0.58, 48, 6), basaltMat);
    needle.position.set(tx, bodyH + 30 + 24, tz);
    fortressGroup.add(needle);
  }
  // Connect needle towers with slender skybridges
  for (let i = 0; i < towerPositions.length - 1; i++) {
    const p1 = towerPositions[i];
    const p2 = towerPositions[(i + 1) % towerPositions.length];
    const len = p1.distanceTo(p2);
    const bridge = new THREE.Mesh(new THREE.BoxGeometry(2.6, 2.2, len), basaltMat);
    bridge.position.copy(p1).add(p2).multiplyScalar(0.5);
    bridge.lookAt(p2.clone().add(fortressGroup.position));
    fortressGroup.add(bridge);
  }

  // 4H. Octagonal Spire (z=350..380) + Hexagonal Lantern Cage (z=380..420) + Piercing Needle to z=440m!
  const octSpire = new THREE.Mesh(new THREE.CylinderGeometry(20, 26, 30, 8), basaltMat);
  octSpire.position.y = 365;
  fortressGroup.add(octSpire);

  // Hexagonal Lantern Cage (6 vertical iron cage bars + bottom/top hex rings)
  const cageBaseRing = new THREE.Mesh(new THREE.TorusGeometry(21, 2.2, 6, 6), basaltMat);
  cageBaseRing.rotation.x = Math.PI / 2;
  cageBaseRing.position.y = 380;
  fortressGroup.add(cageBaseRing);

  const cageTopRing = new THREE.Mesh(new THREE.TorusGeometry(18, 2.0, 6, 6), basaltMat);
  cageTopRing.rotation.x = Math.PI / 2;
  cageTopRing.position.y = 420;
  fortressGroup.add(cageTopRing);

  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    const bar = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 2.1, 42, 6), basaltMat);
    bar.position.set(Math.cos(a) * 19.5, 400, -Math.sin(a) * 19.5);
    fortressGroup.add(bar);
  }

  // Piercing needle through cage up to EXACT z = 440m!
  const topNeedle = new THREE.Mesh(new THREE.ConeGeometry(4.5, 60, 6), basaltMat);
  topNeedle.position.y = 410; // spans 380 -> 440m!
  fortressGroup.add(topNeedle);

  // Top Lantern Violet Flame inside hexagonal cage (z = 380..422)
  const topFlameMat = createVioletFlameMaterial({ coreColor: '#EFE4FF', outerColor: '#9B6BFF', speed: 3.1 });
  const topFlameGroup = new THREE.Group();
  topFlameGroup.position.set(0, 400, 0);
  for (let i = 0; i < 6; i++) {
    const card = new THREE.Mesh(new THREE.PlaneGeometry(34, 46), topFlameMat);
    card.rotation.y = (i / 6) * Math.PI;
    topFlameGroup.add(card);
  }
  fortressGroup.add(topFlameGroup);

  // 4I. Western Hexagonal Gate at local (-180, 0, 0) = world (215, 0, 0), 40m tall x 24m wide!
  const gateGroup = new THREE.Group();
  gateGroup.position.set(-180, 0, 0);
  fortressGroup.add(gateGroup);

  // Sculpted hexagonal basalt portal frame
  const gatePillarGeo = new THREE.BoxGeometry(12, 26, 5.5);
  for (const s of [-1, 1]) {
    const p = new THREE.Mesh(gatePillarGeo, basaltMat);
    p.position.set(0, 13, s * 14);
    gateGroup.add(p);
    // Upper angled hexagonal arch segments meeting at peak z=42m
    const archArm = new THREE.Mesh(new THREE.BoxGeometry(12, 19, 5.5), basaltMat);
    archArm.position.set(0, 32.5, s * 7.8);
    archArm.rotation.x = s * 0.72;
    gateGroup.add(archArm);
  }
  const gateKeystone = new THREE.Mesh(new THREE.BoxGeometry(13, 6, 8), basaltMat);
  gateKeystone.position.set(0, 41.5, 0);
  gateGroup.add(gateKeystone);

  // Dark portal backing recessed behind flames
  const gateBack = new THREE.Mesh(new THREE.PlaneGeometry(24, 40), new THREE.MeshBasicMaterial({ color: 0x090512 }));
  gateBack.rotation.y = -Math.PI / 2;
  gateBack.position.set(4.5, 20, 0);
  gateGroup.add(gateBack);

  // 16 Billowing Violet Gate Flame Cards filling the 40m x 24m hexagonal arch!
  const gateFlameMat = createVioletFlameMaterial({ coreColor: '#E6D6FF', outerColor: '#8A5CFF', speed: 2.5 });
  const gateFlameGroup = new THREE.Group();
  for (let i = 0; i < 16; i++) {
    const u = i / 15;
    const fCard = new THREE.Mesh(new THREE.PlaneGeometry(22, 40), gateFlameMat);
    fCard.rotation.y = -Math.PI / 2 + (u - 0.5) * 0.75;
    fCard.position.set(-1.5 + (i % 4) * 1.4, 19.5, (u - 0.5) * 7.0);
    gateFlameGroup.add(fCard);
  }
  gateGroup.add(gateFlameGroup);

  // --------------------------------------------------------------------------
  // 5. SOUTHSPUR PLATEAU (-147, -300, Z=30) & 12 CONCAVE BRONZE MIRROR DISHES
  // --------------------------------------------------------------------------
  const southspurGroup = new THREE.Group();
  southspurGroup.position.copy(B(-147, -300, 0));
  worldRoot.add(southspurGroup);

  const mesaMat = new THREE.MeshStandardMaterial({ color: 0x2a2425, roughness: 0.94, metalness: 0.05, flatShading: true });
  const mesaBase = new THREE.Mesh(new THREE.CylinderGeometry(42, 54, 30, 8), mesaMat);
  mesaBase.scale.set(1.15, 1.0, 0.72);
  mesaBase.position.y = 15;
  southspurGroup.add(mesaBase);

  const mesaCap = new THREE.Mesh(new THREE.CylinderGeometry(41, 42, 1.2, 8), new THREE.MeshStandardMaterial({ color: 0x5c5550, roughness: 0.92 }));
  mesaCap.scale.set(1.15, 1.0, 0.72);
  mesaCap.position.y = 30.2;
  southspurGroup.add(mesaCap);

  // 12 Faceted Bronze Mirror Dishes (2 rows x 6 cols, diameter 10m, center Z = 35.5m)
  const bronzeDishMat = new THREE.MeshStandardMaterial({
    color: 0xdca052,
    emissive: 0x422608,
    emissiveIntensity: 0.35,
    roughness: 0.22,
    metalness: 0.88,
    flatShading: true,
    side: THREE.DoubleSide,
  });
  // Concave parabolic profile (diameter 10m -> radius 5m)
  const dishPts = [];
  for (let i = 0; i <= 8; i++) {
    const r = (i / 8) * 5.0;
    const depth = (r * r) / 14.0;
    dishPts.push(new THREE.Vector2(r, depth));
  }
  const dishGeo = new THREE.LatheGeometry(dishPts, 12); // 12 x 8 = 96 bronze facets!
  dishGeo.rotateX(Math.PI / 2); // Dish concavity faces +Z local so lookAt() aims reflector straight at target!
  const rimGeo = new THREE.TorusGeometry(5.05, 0.28, 6, 12);
  rimGeo.translate(0, 0, (25.0 / 14.0));
  const pedestalGeo = new THREE.CylinderGeometry(1.6, 2.3, 5.2, 6);

  const dishes = [];
  const dishPositionsWorld = [];
  for (let row = 0; row < 2; row++) {
    for (let col = 0; col < 6; col++) {
      const lx = (col - 2.5) * 13.5;
      const lz = (row - 0.5) * 16.0;
      const ped = new THREE.Mesh(pedestalGeo, patinaBronzeMat);
      ped.position.set(lx, 32.6, lz);
      southspurGroup.add(ped);

      const pivot = new THREE.Group();
      pivot.position.set(lx, 35.5, lz);
      const reflector = new THREE.Mesh(dishGeo, bronzeDishMat);
      const rim = new THREE.Mesh(rimGeo, patinaBronzeMat);
      const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.8, 1.4, 6), patinaBronzeMat);
      hub.rotation.x = Math.PI / 2;
      pivot.add(reflector, rim, hub);
      southspurGroup.add(pivot);
      dishes.push(pivot);

      dishPositionsWorld.push(new THREE.Vector3(-147 + lx, 35.5, 300 + lz));
    }
  }

  // --------------------------------------------------------------------------
  // 6. S04 CONVERGING SUNBEAMS (12 crisp golden beams from Southspur dishes -> sweeping focus!)
  // --------------------------------------------------------------------------
  const mirrorBeamMat = createBeamMaterial('#FFD285');
  const mirrorBeams = [];
  const unitCylGeo = new THREE.CylinderGeometry(0.18, 0.56, 1.0, 8, 1, true);
  unitCylGeo.translate(0, 0.5, 0); // Base at origin (dish), tip at +Y=1 (focal spot!)
  unitCylGeo.rotateX(Math.PI / 2); // Align along +Z for lookAt()!
  for (let i = 0; i < 12; i++) {
    const bMesh = new THREE.Mesh(unitCylGeo, mirrorBeamMat);
    bMesh.position.copy(dishPositionsWorld[i]);
    bMesh.visible = false;
    worldRoot.add(bMesh);
    mirrorBeams.push(bMesh);
  }

  // Sweeping blazing core sphere at S04 focal spot (golden-amber, never pure whiteout!)
  const focalCoreMat = new THREE.MeshBasicMaterial({ color: 0xffd68a, transparent: true, opacity: 0.0, blending: THREE.AdditiveBlending, depthWrite: false });
  const focalCore = new THREE.Mesh(new THREE.SphereGeometry(3.2, 16, 12), focalCoreMat);
  worldRoot.add(focalCore);

  // --------------------------------------------------------------------------
  // 7. S06 TOWERING VOLUMETRIC SMOKE COLUMN + COLD-WHITE 4-POINT FLARE STAR + BATTLE DUST
  // --------------------------------------------------------------------------
  const smokeGroup = new THREE.Group();
  worldRoot.add(smokeGroup);
  const smokeMat = createVolumetricSmokeMaterial({ baseColor: '#2E2118', rimColor: '#A06D44' });
  const smokeCards = [];
  const rngSmoke = mulberry32(6060);
  for (let i = 0; i < 8; i++) {
    const u = i / 7;
    const w = lerp(32, 68, u) * (0.9 + 0.2 * rngSmoke());
    const h = lerp(28, 56, u);
    const card = new THREE.Mesh(new THREE.PlaneGeometry(w, h), smokeMat);
    // Leaning East (+X) from west wind, towering behind heroes (-308..-268) blocking setting sun!
    card.position.copy(B(-308 + u * 40 + (rngSmoke() - 0.5) * 14, -1 + (rngSmoke() - 0.5) * 16, 12 + u * 52));
    card.rotation.y = Math.PI * 0.5 + (rngSmoke() - 0.5) * 0.35;
    card.userData.basePos = card.position.clone();
    card.userData.phase = rngSmoke() * Math.PI * 2;
    smokeGroup.add(card);
    smokeCards.push(card);
  }

  // S06 Cold-White 4-Point Flare Star bursting inside smoke column at f781!
  const flareGroup = new THREE.Group();
  flareGroup.position.copy(B(-278, 3.2, 13.5));
  const flareMat = new THREE.MeshBasicMaterial({
    color: 0xf4f1ff,
    transparent: true,
    opacity: 0.0,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const flareCore = new THREE.Mesh(new THREE.SphereGeometry(2.0, 14, 10), flareMat);
  const flareRayH = new THREE.Mesh(new THREE.ConeGeometry(0.55, 14, 4), flareMat);
  flareRayH.rotation.x = Math.PI / 2;
  const flareRayV = new THREE.Mesh(new THREE.ConeGeometry(0.55, 14, 4), flareMat);
  const flareRayD1 = new THREE.Mesh(new THREE.ConeGeometry(0.42, 10, 4), flareMat);
  flareRayD1.rotation.x = Math.PI / 4;
  const flareRayD2 = new THREE.Mesh(new THREE.ConeGeometry(0.42, 10, 4), flareMat);
  flareRayD2.rotation.x = -Math.PI / 4;
  flareGroup.add(flareCore, flareRayH, flareRayV, flareRayD1, flareRayD2);
  worldRoot.add(flareGroup);

  // S05 Battle Collision Dust Curtain along X = -347 (soft atmospheric haze puffs!)
  const dustMat = new THREE.MeshStandardMaterial({
    color: 0xa88b6e,
    roughness: 1.0,
    transparent: true,
    opacity: 0.19,
    depthWrite: false,
  });
  const battleDustInst = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1.0, 1), dustMat, 72);
  battleDustInst.frustumCulled = false;
  worldRoot.add(battleDustInst);

  // --------------------------------------------------------------------------
  // 8. S09 ROLLING VIOLET FIRE RIBBON CROSSING BRIDGE (X = 215 -> 55, f1081..1153)
  // --------------------------------------------------------------------------
  const ribbonMat = createVioletFlameMaterial({ coreColor: '#F0E4FF', outerColor: '#8A5CFF', speed: 4.5 });
  const fireRibbonGroup = new THREE.Group();
  for (let i = 0; i < 12; i++) {
    const seg = new THREE.Mesh(new THREE.PlaneGeometry(16, 6.2), ribbonMat);
    seg.position.set(i * 6.5, 2.8, ((i % 3) - 1) * 1.6);
    seg.rotation.y = ((i % 2) === 0 ? 0.2 : -0.2);
    fireRibbonGroup.add(seg);
  }
  fireRibbonGroup.visible = false;
  worldRoot.add(fireRibbonGroup);

  // --------------------------------------------------------------------------
  // 9. PERSISTENT RUBBLE MOUNDS (Visible after S07 f955 in S08 & S12!)
  // --------------------------------------------------------------------------
  const rubbleGroup = new THREE.Group();
  const rubbleMat = new THREE.MeshStandardMaterial({ color: 0x26232b, roughness: 0.92, flatShading: true });
  const rngRub = mulberry32(95501);
  // Two low basalt boulder piles near (-27, -2) and (-20, +6)
  for (let i = 0; i < 34; i++) {
    const pile = i < 22 ? B(-27, -2, 0) : B(-19, 6, 0);
    const r = (i < 22 ? 9.5 : 6.0) * Math.sqrt(rngRub());
    const a = rngRub() * Math.PI * 2;
    const sz = 0.7 + rngRub() * 1.9;
    const b = new THREE.Mesh(new THREE.DodecahedronGeometry(sz, 0), rubbleMat);
    b.position.set(pile.x + Math.cos(a) * r, sz * 0.42, pile.z + Math.sin(a) * r);
    b.rotation.set(rngRub() * 3, rngRub() * 3, rngRub() * 3);
    rubbleGroup.add(b);
  }
  rubbleGroup.visible = false;
  worldRoot.add(rubbleGroup);

  // ==========================================================================
  // DETERMINISTIC UPDATE METHOD (100% Stateless per frame!)
  // ==========================================================================
  const tmpTarget = new THREE.Vector3();

  function update(st, sunDir, fogColor, fogDensity) {
    const f = st.f;
    const t = st.t;

    // 1. Update Sky Dome
    skyMat.uniforms.uSunDir.value.copy(sunDir);
    skyMat.uniforms.uSunColor.value.copy(st.sunColor);
    skyMat.uniforms.uSunElevRad.value = (st.elevDeg * Math.PI) / 180.0;
    skyMat.uniforms.uLanternGlow.value = f >= 40 ? (0.4 + 0.6 * st.lanternPulse) : 0.08;
    skyMat.uniforms.uSunIntensity.value = clamp(st.discVis * (1.0 - st.sunOcclusion * 0.85), 0.0, 1.0);
    skyMat.uniforms.uHeatShimmer.value = st.shot.id === 'S13' ? 1.0 : 0.0;
    skyMat.uniforms.uTime.value = t;

    // Act-based sky color script (§4.5)
    if (st.shot.act === 'ACT I') {
      skyMat.uniforms.uZenithColor.value.set('#3E345D');
      skyMat.uniforms.uMidSkyColor.value.set('#B48674');
      skyMat.uniforms.uHorizonColor.value.set('#E8A15A');
      skyMat.uniforms.uGlowColor.value.set('#F5BA6B');
    } else if (st.shot.act === 'ACT II') {
      skyMat.uniforms.uZenithColor.value.set('#362C4A');
      skyMat.uniforms.uMidSkyColor.value.set('#9E7A66');
      skyMat.uniforms.uHorizonColor.value.set('#DC9350');
      skyMat.uniforms.uGlowColor.value.set('#F2AD58');
    } else if (st.shot.act === 'ACT III') {
      skyMat.uniforms.uZenithColor.value.set('#282236');
      skyMat.uniforms.uMidSkyColor.value.set('#6E5852');
      skyMat.uniforms.uHorizonColor.value.set('#B87646');
      skyMat.uniforms.uGlowColor.value.set('#E89A48');
    } else if (st.shot.act === 'ACT IV') {
      skyMat.uniforms.uZenithColor.value.set('#1C1730');
      skyMat.uniforms.uMidSkyColor.value.set('#5C4B68');
      skyMat.uniforms.uHorizonColor.value.set('#B86D4A');
      skyMat.uniforms.uGlowColor.value.set('#E88538');
    } else {
      // ACT V (S14 deep indigo dusk -> S15 sunset -> S16 dark twilight!)
      const tw = st.shot.id === 'S16' ? 1.0 : smoothstep(1873, 1930, f);
      skyMat.uniforms.uZenithColor.value.set('#100E1E').lerp(new THREE.Color('#0B0C1C'), tw);
      skyMat.uniforms.uMidSkyColor.value.set('#261E3B').lerp(new THREE.Color('#191D34'), tw);
      skyMat.uniforms.uHorizonColor.value.set('#6E3E38').lerp(new THREE.Color('#272B44'), tw);
      skyMat.uniforms.uGlowColor.value.set('#DF7632').lerp(new THREE.Color('#3A3F60'), tw);
    }

    // 2. Update Saltplain & Plaza Dual-Light Shader
    const gu = groundMat.uniforms;
    gu.uTime.value = t;
    gu.uSunDir.value.copy(sunDir);
    gu.uSunColor.value.copy(st.sunColor);
    gu.uSunIntensity.value = st.shot.id === 'S16' ? 0.0 : clamp(st.discVis * (1.0 - st.sunOcclusion * 0.85) * lerp(0.55, 1.35, clamp(st.m / 18.0, 0, 1)), 0.0, 1.45);
    // Boost gold readability in S10/S11/S12 graphic shots!
    if (st.shot.id === 'S10' || st.shot.id === 'S11' || st.shot.id === 'S12') {
      gu.uSunIntensity.value = Math.max(gu.uSunIntensity.value, 0.95);
    }
    gu.uFireIntensity.value = st.gateFlamePower * (st.shot.id === 'S10' || st.shot.id === 'S11' || st.shot.id === 'S12' ? 1.35 : 0.95);
    // Dynamic fire source moves across bridge during S09!
    if (st.fireRibbonActive) {
      gu.uFirePos.value.set(st.fireRibbonX, 4.0, 0.0);
      gu.uFireIntensity.value = 1.45;
    } else {
      gu.uFirePos.value.set(215.0, 20.0, 0.0);
    }
    gu.uLanternPulse.value = st.lanternPulse;
    gu.uFogColor.value.copy(fogColor);
    gu.uFogDensity.value = fogDensity;
    gu.uScorchMinX.value = st.scorchMinX;
    gu.uBeamSpotX.value = st.beamSweepX;
    gu.uBeamPower.value = st.beamPower;
    gu.uSeluanActive.value = st.seluanVisible ? st.seluanCondense : 0.0;
    gu.uSeluanX.value = 55.0;
    gu.uTanSunElev.value = Math.tan((Math.max(0.5, st.elevDeg) * Math.PI) / 180.0);
    gu.uPulseActive.value = st.reversePulseActive ? 1.0 : 0.0;
    gu.uPulseX.value = st.reversePulseX;
    gu.uDrainFrontX.value = st.drainFrontX;
    gu.uGolemCrater.value = f >= 875 ? 1.0 : 0.0;
    gu.uTwilightDim.value = st.shot.id === 'S16' ? 1.0 : (st.shot.act === 'ACT V' ? 0.55 : 0.0);

    // S14 Burning Focal Point Scorch Line (f1745..1769 sweeps along stone, remains permanently!)
    if (f >= 1745 && f <= 1968) {
      const su = clamp((f - 1745) / (1769 - 1745), 0, 1);
      gu.uRelayScorch.value = f <= 1775 ? smoothstep(1744, 1748, f) : 0.65;
      gu.uRelaySpot.value.set(lerp(1.9, 0.45, su), lerp(-2.7, -1.9, su));
    } else {
      gu.uRelayScorch.value = 0.0;
    }

    // S15 Golden Footprints (f1895..1968) & Impact Dust Ring (f1921..1950)
    if (f >= 1895 && f <= 1968) {
      const dashU = clamp((f - 1895) / (1919 - 1895), 0, 1);
      gu.uFootprintsMaxX.value = lerp(0.0, 52.0, dashU);
    } else {
      gu.uFootprintsMaxX.value = -999.0;
    }
    if (f >= 1921 && f <= 1960) {
      const dt = (f - 1921) / 24.0;
      gu.uDustRingRadius.value = 2.0 + dt * 120.0;
      gu.uDustRingAlpha.value = 1.0 - smoothstep(1922, 1945, f);
    } else {
      gu.uDustRingRadius.value = -1.0;
      gu.uDustRingAlpha.value = 0.0;
    }

    // 3. Update Fortress Basalt, Seams, Window Slits, Flames & S16 Golden Crack
    for (const fm of [basaltMat, ribSeamMat]) {
      fm.uniforms.uSunDir.value.copy(sunDir);
      fm.uniforms.uSunColor.value.copy(st.sunColor);
      fm.uniforms.uSunIntensity.value = clamp(st.discVis * (1.0 - st.sunOcclusion * 0.7), 0.0, 1.0);
      fm.uniforms.uLanternPulse.value = st.lanternPulse;
      fm.uniforms.uRibSeamMinZ.value = st.ribSeamMinZ;
      fm.uniforms.uFogColor.value.copy(fogColor);
      fm.uniforms.uFogDensity.value = fogDensity;
      fm.uniforms.uTwilightMode.value = st.shot.id === 'S16' ? 1.0 : 0.0;
      fm.uniforms.uCrackTopZ.value = st.crackTopZ;
    }
    const slitBright = f >= 120 ? (0.45 + 0.55 * st.lanternPulse) : smoothstep(95, 134, f) * 0.6;
    slitMat.color.setRGB(0.54 * slitBright, 0.30 * slitBright, 0.96 * slitBright);

    // Top Lantern Flame (ignites at f40, thrashes violently in S15 post-impact & S16 f2065+)
    const topOn = f >= 40 ? smoothstep(39, 44, f) : 0.0;
    topFlameGroup.visible = topOn > 0.01;
    topFlameMat.uniforms.uTime.value = t;
    topFlameMat.uniforms.uIntensity.value = topOn * (st.shot.id === 'S16' && f >= 2065 ? 1.85 : 1.25);
    topFlameMat.uniforms.uPulse.value = st.lanternPulse;
    topFlameMat.uniforms.uThrash.value = (f >= 1921 && f <= 1968) || f >= 2065 ? 1.0 : 0.0;

    // Gate Flame (ignites at f134, sucked in S09 f1069..1093, reignites f1177..1200)
    gateFlameGroup.visible = st.gateFlamePower > 0.02;
    gateFlameMat.uniforms.uTime.value = t;
    gateFlameMat.uniforms.uIntensity.value = st.gateFlamePower * 1.3;
    gateFlameMat.uniforms.uPulse.value = st.lanternPulse;
    gateFlameMat.uniforms.uThrash.value = (f >= 1921 && f <= 1968) ? 1.0 : 0.0;

    // S09 Traveling Fire Ribbon & Bridge Seam
    fireRibbonGroup.visible = st.fireRibbonActive;
    if (st.fireRibbonActive) {
      fireRibbonGroup.position.set(st.fireRibbonX, 0.2, 0);
      ribbonMat.uniforms.uTime.value = t;
      ribbonMat.uniforms.uIntensity.value = 1.45 * (1.0 - smoothstep(1152, 1168, f));
      ribbonMat.uniforms.uPulse.value = st.lanternPulse;
    }
    bridgeSeamMat.uniforms.uFrontX.value = st.fireRibbonActive ? st.fireRibbonX : (f >= 1153 ? 65.0 : 215.0);
    bridgeSeamMat.uniforms.uPower.value = f >= 1081 && f <= 1968 ? 0.9 : 0.0;
    bridgeSeamMat.uniforms.uPulse.value = st.lanternPulse;

    // 4. Update 12 Bronze Mirror Dishes & S04 Converging Sunbeams
    const aimU = f < 409 ? 0.0 : smoothstep(409, 415, f);
    const targetX = f < 409 ? lerp(25.0, -7.0, aimU) : st.beamSweepX;
    B(targetX, 0, 1.5, tmpTarget);
    for (let i = 0; i < 12; i++) {
      // Before f409 dishes rest angled slightly West toward sun; on f409 pivot in unison to target!
      if (f < 409) {
        dishes[i].rotation.set(-0.22, -0.85, 0);
      } else {
        dishes[i].lookAt(tmpTarget);
      }
      const bm = mirrorBeams[i];
      bm.visible = st.beamPower > 0.01;
      if (bm.visible) {
        const dist = dishPositionsWorld[i].distanceTo(tmpTarget);
        bm.scale.set(1.0, 1.0, dist);
        bm.lookAt(tmpTarget);
      }
    }
    mirrorBeamMat.uniforms.uOpacity.value = st.beamPower * 0.44;
    mirrorBeamMat.uniforms.uTime.value = t;
    focalCore.visible = st.beamPower > 0.01;
    focalCore.position.copy(tmpTarget);
    focalCoreMat.opacity = st.beamPower * 0.72;

    // 5. S06 Towering Volumetric Smoke Column & Cold-White Flare Burst (f721..960)
    smokeGroup.visible = f >= 721 && f <= 1056;
    if (smokeGroup.visible) {
      const smokeAlpha = f <= 840 ? 0.68 : (f <= 960 ? 0.34 : lerp(0.28, 0.05, smoothstep(961, 1020, f)));
      const flarePow = f >= 780 && f <= 804 ? Math.sin(clamp((f - 780) / 24, 0, 1) * Math.PI) : 0.0;
      smokeMat.uniforms.uTime.value = t;
      smokeMat.uniforms.uOpacity.value = smokeAlpha;
      smokeMat.uniforms.uFlareGlow.value = flarePow;
      for (let i = 0; i < smokeCards.length; i++) {
        const p = smokeCards[i];
        p.position.copy(p.userData.basePos);
        p.position.x += Math.sin(t * 0.6 + p.userData.phase) * 2.0 + (t - 30.0) * 1.2;
        p.position.y += Math.cos(t * 0.45 + p.userData.phase) * 1.2;
      }

      flareGroup.visible = flarePow > 0.01;
      if (flareGroup.visible) {
        flareMat.opacity = flarePow;
        const sc = 0.65 + flarePow * 1.1;
        flareGroup.scale.set(sc, sc, sc);
        flareGroup.rotation.x = t * 0.5;
      }
    } else {
      flareGroup.visible = false;
    }

    // 6. S05 Battle Collision Dust Curtain (f529..720)
    battleDustInst.visible = f >= 529 && f <= 840;
    if (battleDustInst.visible) {
      const elapsedColl = Math.max(0, (f - 529) / 24.0);
      const spreadY = Math.min(280, 14 + elapsedColl * 32.0);
      const rngD = mulberry32(5290);
      for (let i = 0; i < 72; i++) {
        const u = (i / 71) * 2 - 1; // -1..+1 along battle front
        const by = u * spreadY;
        const bx = -347 + (rngD() - 0.3) * 32 + elapsedColl * 4.5; // blows East (+X)!
        const bz = 3 + rngD() * 16 * smoothstep(1.0, 0.2, Math.abs(u));
        const sc = (5 + rngD() * 14) * smoothstep(0.0, 0.8, elapsedColl);
        dummy.position.copy(B(bx, by, bz));
        dummy.rotation.set(rngD() * 3, rngD() * 3, 0);
        dummy.scale.set(sc * 1.3, sc * 0.85, sc);
        dummy.updateMatrix();
        battleDustInst.setMatrixAt(i, dummy.matrix);
      }
      battleDustInst.instanceMatrix.needsUpdate = true;
    }

    // 7. Persistent Golem Rubble Mounds visible in S08 & S12 (after f955!)
    rubbleGroup.visible = f >= 961 && f <= 1608;
  }

  return {
    worldRoot,
    groundMat,
    skyMat,
    basaltMat,
    ribSeamMat,
    update,
  };
}
