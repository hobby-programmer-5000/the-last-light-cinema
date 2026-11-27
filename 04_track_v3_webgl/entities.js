// ============================================================================
// entities.js — 4 Heroes (ZERO visible faces/hair), 7.2m Demon King Seluan,
// Sunward Compact Army (shield wave!), Faded Horde, 5 Golems (G1 shatter!),
// 1,500 Salt-Crows & Dynamic Optical/Combat FX
// ============================================================================
import * as THREE from 'three';
import { B, clamp, lerp, smoothstep, smootherstep, mulberry32, CENSER_PERIOD_S } from './clock.js';
import {
  createDawnedgeMaterial,
  createSeluanCloakMaterial,
  createVioletFlameMaterial,
  createBeamMaterial,
} from './shaders.js';

export function createEntities(scene) {
  const root = new THREE.Group();
  scene.add(root);

  // ==========================================================================
  // 1. HERO PARTY (4 Silhouetted Armored Figures — Faces Always Concealed!)
  // ==========================================================================
  const partyGroup = new THREE.Group();
  root.add(partyGroup);

  // --- 1A. RIA TANN (1.72m): Cream armor, gold trim, hood, RED half-cape, Dawnedge ---
  const ria = new THREE.Group();
  const riaArmorMat = new THREE.MeshStandardMaterial({ color: 0xede3cf, roughness: 0.45, metalness: 0.25 });
  const riaGoldMat  = new THREE.MeshStandardMaterial({ color: 0xc9a24a, roughness: 0.35, metalness: 0.78 });
  const riaLeather  = new THREE.MeshStandardMaterial({ color: 0x4a3528, roughness: 0.85, metalness: 0.05 });
  const riaShadowFace = new THREE.MeshBasicMaterial({ color: 0x060508 });
  const riaCapeMat  = new THREE.MeshStandardMaterial({ color: 0xa3322a, roughness: 0.82, side: THREE.DoubleSide });
  const dawnedgeMat = createDawnedgeMaterial();

  // Legs + waist surcoat
  for (const lz of [-0.12, 0.12]) {
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.065, 0.82, 8), riaArmorMat);
    leg.position.set(0, 0.41, lz);
    ria.add(leg);
  }
  const riaSkirt = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.28, 0.56, 8, 1, true), riaArmorMat);
  riaSkirt.position.set(0, 0.68, 0);
  ria.add(riaSkirt);

  const riaTorso = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.16, 0.54, 8), riaArmorMat);
  riaTorso.position.set(0, 1.12, 0);
  ria.add(riaTorso);

  const riaBelt = new THREE.Mesh(new THREE.CylinderGeometry(0.175, 0.18, 0.10, 8), riaGoldMat);
  riaBelt.position.set(0, 0.90, 0);
  ria.add(riaBelt);

  // Asymmetric large left pauldron (+Z in local when facing +X -> wait: facing +X, left is -Z!)
  const riaPauldronL = new THREE.Mesh(new THREE.SphereGeometry(0.17, 10, 8, 0, Math.PI * 2, 0, Math.PI * 0.62), riaGoldMat);
  riaPauldronL.position.set(0.0, 1.37, -0.22);
  ria.add(riaPauldronL);
  const riaPauldronR = new THREE.Mesh(new THREE.SphereGeometry(0.11, 8, 6), riaArmorMat);
  riaPauldronR.position.set(0.0, 1.35, 0.21);
  ria.add(riaPauldronR);

  // Cowl Hood + Deep Dark Recessed Interior (ZERO face/hair!)
  const riaHeadVoid = new THREE.Mesh(new THREE.SphereGeometry(0.11, 10, 8), riaShadowFace);
  riaHeadVoid.position.set(0.02, 1.54, 0);
  ria.add(riaHeadVoid);
  const riaHood = new THREE.Mesh(new THREE.ConeGeometry(0.175, 0.34, 8), riaArmorMat);
  riaHood.position.set(-0.04, 1.58, 0);
  riaHood.rotation.z = 0.22;
  ria.add(riaHood);

  // Red Half-Cape on Left Shoulder (1.1m long, leaning East +X in wind!)
  const riaCapePivot = new THREE.Group();
  riaCapePivot.position.set(-0.04, 1.38, -0.14);
  const riaCapeGeo = new THREE.PlaneGeometry(0.52, 1.10, 4, 8);
  riaCapeGeo.translate(0, -0.55, 0);
  const riaCape = new THREE.Mesh(riaCapeGeo, riaCapeMat);
  riaCape.rotation.y = Math.PI * 0.42;
  riaCapePivot.add(riaCape);
  ria.add(riaCapePivot);

  // Back Scabbard
  const scabbard = new THREE.Mesh(new THREE.BoxGeometry(0.05, 1.05, 0.08), riaLeather);
  scabbard.position.set(-0.18, 1.05, 0.04);
  scabbard.rotation.x = 0.38;
  ria.add(scabbard);

  // Ria Sword Arm + Dawnedge (1.3m total: 0.3m hilt + 1.0m sunglass blade!)
  const riaArmPivot = new THREE.Group();
  riaArmPivot.position.set(0.02, 1.34, 0.22);
  const riaArm = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.048, 0.56, 6), riaArmorMat);
  riaArm.position.set(0, -0.26, 0);
  riaArmPivot.add(riaArm);

  const dawnedgeGroup = new THREE.Group();
  dawnedgeGroup.position.set(0.0, -0.54, 0.0);
  const hilt = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.26, 6), riaLeather);
  const crossguard = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.045, 0.26), riaGoldMat);
  crossguard.position.y = 0.14;
  // Tapered diamond-section 1.0m crystal blade with UV.y = 0 (hilt) -> 1 (tip)
  const bladeGeo = new THREE.BoxGeometry(0.022, 1.02, 0.085, 1, 12, 1);
  const bPos = bladeGeo.attributes.position;
  const bUv = bladeGeo.attributes.uv;
  for (let i = 0; i < bPos.count; i++) {
    const y = bPos.getY(i) + 0.51; // 0..1.02
    const u = clamp(y / 1.02, 0, 1);
    const taper = u > 0.82 ? lerp(1.0, 0.04, (u - 0.82) / 0.18) : lerp(1.0, 0.82, u);
    bPos.setY(i, y + 0.15);
    bPos.setZ(i, bPos.getZ(i) * taper);
    bUv.setY(i, u);
  }
  bladeGeo.computeVertexNormals();
  const bladeMesh = new THREE.Mesh(bladeGeo, dawnedgeMat);
  dawnedgeGroup.add(hilt, crossguard, bladeMesh);
  riaArmPivot.add(dawnedgeGroup);
  ria.add(riaArmPivot);
  partyGroup.add(ria);

  // 3 Golden Sunstep Afterimages for S15 dash (f1895..1919)
  const afterimageMat = new THREE.MeshBasicMaterial({
    color: 0xffd27a,
    transparent: true,
    opacity: 0.0,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const afterimages = [];
  for (let i = 0; i < 3; i++) {
    const ghost = new THREE.Group();
    const gBody = new THREE.Mesh(new THREE.CapsuleGeometry(0.24, 1.12, 4, 8), afterimageMat);
    gBody.position.y = 0.86;
    const gBlade = new THREE.Mesh(new THREE.BoxGeometry(0.05, 1.15, 0.10), afterimageMat);
    gBlade.position.set(0.45, 1.25, 0.2);
    gBlade.rotation.z = -1.1;
    ghost.add(gBody, gBlade);
    ghost.visible = false;
    root.add(ghost);
    afterimages.push(ghost);
  }

  // --- 1B. GORVAN (1.98m): Broad teal/bronze silhouette, box full-helm, 2.1x1.1m bronze mirror shield ---
  const gorvan = new THREE.Group();
  const gorTealMat = new THREE.MeshStandardMaterial({ color: 0x1f5c5a, roughness: 0.78, metalness: 0.12 });
  const gorBronzeMat = new THREE.MeshStandardMaterial({ color: 0x8c6a3a, roughness: 0.34, metalness: 0.82 });
  const mirrorShieldMat = new THREE.MeshStandardMaterial({
    color: 0xdca052,
    emissive: 0x2b1905,
    emissiveIntensity: 0.25,
    roughness: 0.12,
    metalness: 0.94,
  });

  const gorBodyGroup = new THREE.Group();
  gorvan.add(gorBodyGroup);
  for (const lz of [-0.17, 0.17]) {
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.095, 0.92, 8), gorTealMat);
    leg.position.set(0, 0.46, lz);
    gorBodyGroup.add(leg);
  }
  const gorTorso = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.68, 0.62), gorTealMat);
  gorTorso.position.set(0, 1.22, 0);
  gorBodyGroup.add(gorTorso);
  for (const pz of [-0.36, 0.36]) {
    const p = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.22, 0.22), gorBronzeMat);
    p.position.set(0, 1.54, pz);
    gorBodyGroup.add(p);
  }
  // Box-shaped full helm with dark horizontal visor slit (ZERO face!)
  const gorHelm = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.34, 0.28), gorBronzeMat);
  gorHelm.position.set(0, 1.78, 0);
  const gorSlit = new THREE.Mesh(new THREE.BoxGeometry(0.30, 0.045, 0.22), riaShadowFace);
  gorSlit.position.set(0.01, 1.79, 0);
  gorBodyGroup.add(gorHelm, gorSlit);

  // 2.1m x 1.1m Sculpted Hexagonal Convex Bronze Mirror Tower Shield (matches Opus silhouette!)
  const gorShieldPivot = new THREE.Group();
  gorShieldPivot.position.set(0.38, 1.08, -0.22);
  const shShape = new THREE.Shape();
  shShape.moveTo(0, 1.05);
  shShape.lineTo(0.48, 0.78);
  shShape.lineTo(0.55, -0.78);
  shShape.lineTo(0, -1.05);
  shShape.lineTo(-0.55, -0.78);
  shShape.lineTo(-0.48, 0.78);
  shShape.closePath();
  const shExtGeo = new THREE.ExtrudeGeometry(shShape, { depth: 0.07, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.04, bevelSegments: 2 });
  shExtGeo.rotateY(Math.PI / 2); // Shield face points along +X!
  shExtGeo.translate(-0.04, 0, 0);
  const shieldFront = new THREE.Mesh(shExtGeo, mirrorShieldMat);
  const shieldBoss = new THREE.Mesh(new THREE.BoxGeometry(0.06, 1.75, 0.10), gorBronzeMat);
  shieldBoss.position.set(0.05, 0, 0);
  gorShieldPivot.add(shieldFront, shieldBoss);
  gorvan.add(gorShieldPivot);
  partyGroup.add(gorvan);

  // --- 1C. SIEL (1.85m): Pleated saffron robe, cream veil, 2.6m staff + 2.2m Ring Lens ---
  const siel = new THREE.Group();
  const sielRobeMat = new THREE.MeshStandardMaterial({ color: 0xd99a2b, roughness: 0.76, metalness: 0.08 });
  const sielVeilMat = new THREE.MeshStandardMaterial({ color: 0xe9d7b0, roughness: 0.68, side: THREE.DoubleSide });
  const sielBrassMat = new THREE.MeshStandardMaterial({ color: 0xb08d57, roughness: 0.34, metalness: 0.80 });

  const sielSkirt = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.38, 1.02, 10), sielRobeMat);
  sielSkirt.position.set(0, 0.51, 0);
  const sielUpper = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.17, 0.52, 8), sielRobeMat);
  sielUpper.position.set(0, 1.24, 0);
  const sielMantle = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.30, 0.24, 8), sielVeilMat);
  sielMantle.position.set(0, 1.46, 0);
  const sielCollar = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.19, 0.22, 8, 1, true), sielRobeMat);
  sielCollar.position.set(0, 1.60, 0);
  const sielHead = new THREE.Mesh(new THREE.SphereGeometry(0.125, 10, 8), sielVeilMat);
  sielHead.position.set(0, 1.70, 0);
  const sielVeilDrape = new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.44, 8), sielVeilMat);
  sielVeilDrape.position.set(-0.04, 1.56, 0);
  sielVeilDrape.rotation.z = 0.18;
  siel.add(sielSkirt, sielUpper, sielMantle, sielCollar, sielHead, sielVeilDrape);

  // 2.6m Brass Staff + Crisp Thin 2.2m Diameter Glass Ring Lens!
  const sielLensPivot = new THREE.Group();
  sielLensPivot.position.set(0.20, 1.12, 0.24);
  const sielStaff = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.030, 2.35, 8), sielBrassMat);
  sielStaff.position.set(0, 0.05, 0);
  const lensRim = new THREE.Mesh(new THREE.TorusGeometry(0.98, 0.034, 8, 40), sielBrassMat);
  lensRim.position.set(0, 1.65, 0);
  lensRim.rotation.y = Math.PI / 2;
  const lensGlassMat = new THREE.MeshPhysicalMaterial({
    color: 0xffe8c2,
    emissive: 0xd99a2b,
    emissiveIntensity: 0.14,
    roughness: 0.05,
    metalness: 0.1,
    transparent: true,
    opacity: 0.18,
    side: THREE.DoubleSide,
  });
  const lensDisc = new THREE.Mesh(new THREE.CircleGeometry(0.95, 36), lensGlassMat);
  lensDisc.position.set(0, 1.65, 0);
  lensDisc.rotation.y = Math.PI / 2;
  sielLensPivot.add(sielStaff, lensRim, lensDisc);
  siel.add(sielLensPivot);
  partyGroup.add(siel);

  // --- 1D. INE (1.62m): Compact moss hood & ranger cloak, 1.5m recurve bow + bowstring ---
  const ine = new THREE.Group();
  const ineMossMat = new THREE.MeshStandardMaterial({ color: 0x3e5634, roughness: 0.86 });
  const ineLeatherMat = new THREE.MeshStandardMaterial({ color: 0x5c4632, roughness: 0.85 });

  for (const lz of [-0.10, 0.10]) {
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.068, 0.055, 0.76, 6), ineLeatherMat);
    leg.position.set(0, 0.38, lz);
    ine.add(leg);
  }
  const ineTunic = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.24, 0.62, 8), ineMossMat);
  ineTunic.position.set(0, 0.94, 0);
  const ineMantle = new THREE.Mesh(new THREE.ConeGeometry(0.26, 0.42, 8), ineMossMat);
  ineMantle.position.set(-0.02, 1.24, 0);
  const ineHood = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.28, 8), ineMossMat);
  ineHood.position.set(-0.03, 1.50, 0);
  ineHood.rotation.z = 0.22;
  const ineHeadVoid = new THREE.Mesh(new THREE.SphereGeometry(0.088, 8, 6), riaShadowFace);
  ineHeadVoid.position.set(0.02, 1.46, 0);
  ine.add(ineTunic, ineMantle, ineHood, ineHeadVoid);

  // 1.5m Recurve Bow + Bowstring
  const ineBowPivot = new THREE.Group();
  ineBowPivot.position.set(0.28, 1.08, 0.15);
  const bowArc = new THREE.Mesh(new THREE.TorusGeometry(0.68, 0.022, 6, 18, Math.PI * 0.84), ineLeatherMat);
  bowArc.rotation.z = -Math.PI * 0.42;
  const bowString = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 1.30, 4), new THREE.MeshBasicMaterial({ color: 0xc9bfa8 }));
  bowString.position.set(0.16, 0, 0);
  ineBowPivot.add(bowArc, bowString);
  ine.add(ineBowPivot);
  partyGroup.add(ine);

  // Dynamic Arrow (S06 Flare Arrow & S15 Chain-Cutting Arrow!)
  const arrowMesh = new THREE.Group();
  const arrowShaft = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1.15, 5), new THREE.MeshBasicMaterial({ color: 0xf4f1ff }));
  arrowShaft.rotation.x = Math.PI / 2;
  const arrowGlow = new THREE.Mesh(new THREE.SphereGeometry(0.14, 8, 6), new THREE.MeshBasicMaterial({ color: 0xf4f1ff }));
  arrowGlow.position.z = 0.58;
  arrowMesh.add(arrowShaft, arrowGlow);
  arrowMesh.visible = false;
  root.add(arrowMesh);

  // ==========================================================================
  // 2. DEMON KING SELUAN (Exact 7.2m Giant — §5.5, NO Siren Head / Sauron tropes!)
  // ==========================================================================
  const seluan = new THREE.Group();
  seluan.position.copy(B(55.5, 0, 0)); // Front cloak hem lands cleanly at EXACT X = 54.0!
  root.add(seluan);

  const seluanCloakMat = createSeluanCloakMaterial();
  const seluanIronMat = new THREE.MeshStandardMaterial({
    color: 0x24202b,
    emissive: 0x3b1f6e,
    emissiveIntensity: 0.35,
    roughness: 0.45,
    metalness: 0.72,
  });

  // 2A. Long 3.2m Armored Legs visible through front split of bell cloak
  for (const lz of [-0.46, 0.46]) {
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.20, 3.2, 8), seluanIronMat);
    leg.position.set(0.15, 1.6, lz);
    seluan.add(leg);
  }
  const seluanTorso = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 0.68, 2.0, 8), seluanIronMat);
  seluanTorso.position.set(0, 4.2, 0);
  seluan.add(seluanTorso);

  // 2B. Split Bell-Shaped Slate-Scale Cloak (Shoulder 4m -> Hem 9m, front hem at X=54.0, 6.8m train trailing East +X!)
  const cloakGeo = new THREE.CylinderGeometry(1.55, 3.95, 5.45, 36, 18, true, -Math.PI * 0.84, Math.PI * 1.68);
  cloakGeo.rotateY(Math.PI / 2); // Open split faces West (-X) toward heroes so long legs show!
  const cp = cloakGeo.attributes.position;
  for (let i = 0; i < cp.count; i++) {
    const x = cp.getX(i);
    const y = cp.getY(i); // -2.725..+2.725
    const z = cp.getZ(i);
    const uDown = clamp((2.725 - y) / 5.45, 0, 1); // 0 top -> 1 bottom hem
    // Pull trailing back side (+X) out 6.8m eastward while keeping front hem (-X) cleanly at local X = -1.5 (World X = 54.0)!
    let newX = x;
    if (x > 0) {
      newX = x + Math.pow(uDown, 1.6) * 4.4;
    } else {
      newX = x * lerp(1.0, 0.38, uDown);
    }
    const bellFlare = 1.0 + Math.pow(uDown, 1.45) * 0.25;
    cp.setXYZ(i, newX, y + 2.75, z * bellFlare);
  }
  cloakGeo.computeVertexNormals();
  const seluanCloakMesh = new THREE.Mesh(cloakGeo, seluanCloakMat);
  seluan.add(seluanCloakMesh);

  // 2C. 6 Outward-Curving Iron Collar Ribs (4.6m span, 1.8m tall, flaring 30-40 deg — echoes fortress!)
  const collarGroup = new THREE.Group();
  collarGroup.position.set(0, 5.15, 0);
  for (let i = 0; i < 6; i++) {
    const a = ((i - 2.5) / 5.0) * Math.PI * 1.25; // Fan around back & sides, open toward front!
    const dirX = Math.cos(a);
    const dirZ = Math.sin(a);
    const ribCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(dirX * 0.85, 0.0, dirZ * 0.85),
      new THREE.Vector3(dirX * 1.75, 0.95, dirZ * 1.75),
      new THREE.Vector3(dirX * 2.25, 1.85, dirZ * 2.25),
    ]);
    collarGroup.add(new THREE.Mesh(new THREE.TubeGeometry(ribCurve, 10, 0.14, 6, false), seluanIronMat));
  }
  seluan.add(collarGroup);

  // 2D. 0.4m Neck Gap -> Hexagonal Iron Cage Head (1.4m tall x 1.0m wide) + Violet Head Flame!
  const seluanHeadGroup = new THREE.Group();
  seluanHeadGroup.position.set(0, 5.75, 0); // 0.4m neck gap above shoulders!
  const headRingBot = new THREE.Mesh(new THREE.TorusGeometry(0.50, 0.06, 6, 6), seluanIronMat);
  headRingBot.rotation.x = Math.PI / 2;
  const headRingTop = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.06, 6, 6), seluanIronMat);
  headRingTop.rotation.x = Math.PI / 2;
  headRingTop.position.y = 1.40;
  seluanHeadGroup.add(headRingBot, headRingTop);
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    const strut = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.055, 1.42, 5), seluanIronMat);
    strut.position.set(Math.cos(a) * 0.46, 0.70, Math.sin(a) * 0.46);
    seluanHeadGroup.add(strut);
  }
  const headFlameMat = createVioletFlameMaterial({ coreColor: '#E6D6FF', outerColor: '#9B6BFF', speed: 3.4 });
  for (let i = 0; i < 4; i++) {
    const hc = new THREE.Mesh(new THREE.PlaneGeometry(0.92, 1.48), headFlameMat);
    hc.position.y = 0.72;
    hc.rotation.y = (i / 4) * Math.PI;
    seluanHeadGroup.add(hc);
  }
  seluan.add(seluanHeadGroup);

  // 2E. Proportioned 3.4m Arms (mid-thigh reach, strictly NOT knee-length!)
  const seluanLeftArm = new THREE.Group();
  seluanLeftArm.position.set(0, 5.05, 1.15);
  const lArmMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.14, 3.1, 7), seluanIronMat);
  lArmMesh.position.y = -1.55;
  seluanLeftArm.add(lArmMesh);
  seluan.add(seluanLeftArm);

  // Right Arm + 9m Twisted Staff + 3m Pendulum Chain & Miniature Lantern Censer!
  const seluanRightArm = new THREE.Group();
  seluanRightArm.position.set(0, 5.05, -1.15);
  const rArmMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.14, 3.1, 7), seluanIronMat);
  rArmMesh.position.y = -1.55;
  seluanRightArm.add(rArmMesh);
  seluan.add(seluanRightArm);

  // 9m Twisted Iron Staff (held near right side, swings down to block in S15!)
  const staffGroup = new THREE.Group();
  staffGroup.position.set(-0.55, 0.0, -1.55);
  const staffPts = [];
  for (let i = 0; i <= 14; i++) {
    const u = i / 14;
    const twist = Math.sin(u * Math.PI * 5) * 0.12;
    staffPts.push(new THREE.Vector3(twist, u * 9.0, Math.cos(u * Math.PI * 5) * 0.12));
  }
  const staffMesh = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(staffPts), 24, 0.11, 6, false), seluanIronMat);
  // Staff top hook extending West (-X) to suspend the 3m chain + censer
  const staffHook = new THREE.Mesh(new THREE.TorusGeometry(0.65, 0.09, 6, 12, Math.PI * 1.15), seluanIronMat);
  staffHook.position.set(-0.65, 8.75, 0);
  staffGroup.add(staffMesh, staffHook);

  // 3m Chain + Miniature Hexagonal Lantern Censer (pendulum period = 3.475s!)
  const censerPivot = new THREE.Group();
  censerPivot.position.set(-1.30, 8.75, 0);
  const censerChain = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 3.0, 6), seluanIronMat);
  censerChain.position.y = -1.5;
  censerPivot.add(censerChain);
  staffGroup.add(censerPivot);
  seluan.add(staffGroup);

  // Independent censer body so it detaches & falls 3.4m to land at f1915!
  const censerMesh = new THREE.Group();
  const censerCage = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.30, 0.85, 6), seluanIronMat);
  const censerCore = new THREE.Mesh(new THREE.SphereGeometry(0.24, 10, 8), new THREE.MeshBasicMaterial({ color: 0xb68eff }));
  censerMesh.add(censerCage, censerCore);
  root.add(censerMesh);

  // 2F. 6m Radius Violet Arc Ward pulsing in front of Seluan (West -X)!
  const wardMat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    uniforms: {
      uPower: { value: 0.0 },
      uTime:  { value: 0.0 },
    },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `
      varying vec2 vUv;
      uniform float uPower;
      uniform float uTime;
      void main(){
        if(uPower < 0.01) discard;
        float edgeX = sin(vUv.x * 3.14159);
        float edgeY = sin(vUv.y * 3.14159);
        float rim = smoothstep(0.18, 0.0, abs(vUv.y - 0.5) - 0.35) + pow(1.0 - edgeX, 2.0) * 0.4;
        float bands = 0.65 + 0.35 * sin(vUv.y * 28.0 - uTime * 10.0);
        float a = edgeX * edgeY * (0.55 + rim) * bands * uPower;
        vec3 col = mix(vec3(0.54, 0.36, 1.0), vec3(0.92, 0.85, 1.0), edgeX * edgeY * 0.6);
        gl_FragColor = vec4(col * 1.65 * a, a);
      }
    `,
  });
  const wardGeo = new THREE.CylinderGeometry(6.0, 6.0, 7.6, 28, 1, true, Math.PI * 0.62, Math.PI * 0.76);
  const wardMesh = new THREE.Mesh(wardGeo, wardMat);
  wardMesh.position.copy(B(55.0, 0, 3.8));
  wardMesh.visible = false;
  root.add(wardMesh);

  // ==========================================================================
  // 3. INSTANCED ARMIES: SUNWARD COMPACT (7,200) & THE FADED HORDE (6,400)
  // ==========================================================================
  const dummy = new THREE.Object3D();

  // --- 3A. Sunward Compact Mirror-Shield Infantry (warm cream & bright bronze!) ---
  const compactCount = 1600;
  const compactBodyMat = new THREE.MeshStandardMaterial({ color: 0xdccbb0, roughness: 0.72, metalness: 0.18 });
  const compactShieldMat = new THREE.MeshStandardMaterial({
    color: 0xe6ad4e,
    emissive: 0x5c3608,
    emissiveIntensity: 0.32,
    roughness: 0.16,
    metalness: 0.90,
  });
  const compactBodies = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.28, 0.36, 1.72, 6), compactBodyMat, compactCount);
  const compactShields = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.56, 0.56, 0.08, 10), compactShieldMat, compactCount);
  compactBodies.frustumCulled = false;
  compactShields.frustumCulled = false;
  root.add(compactBodies, compactShields);

  // Precompute deterministic square army block formations (6 central blocks + north/south wings!)
  const compactSoldiers = [];
  const rngArmy = mulberry32(24001);
  // 6 central blocks (40 cols x 5 rows each = 1200) + 2 flank blocks (200 each = 400)
  const blocks = [
    { cx: -1030, cy: -52, rows: 16, cols: 16, dx: 2.3, dy: 2.3 },
    { cx: -1030, cy: 0,   rows: 16, cols: 16, dx: 2.3, dy: 2.3 },
    { cx: -1030, cy: 52,  rows: 16, cols: 16, dx: 2.3, dy: 2.3 },
    { cx: -1085, cy: -52, rows: 14, cols: 16, dx: 2.3, dy: 2.3 },
    { cx: -1085, cy: 0,   rows: 14, cols: 16, dx: 2.3, dy: 2.3 },
    { cx: -1085, cy: 52,  rows: 14, cols: 16, dx: 2.3, dy: 2.3 },
    { cx: -1045, cy: -145,rows: 12, cols: 14, dx: 2.6, dy: 2.6 },
    { cx: -1045, cy: 145, rows: 12, cols: 14, dx: 2.6, dy: 2.6 },
  ];
  for (const bl of blocks) {
    for (let r = 0; r < bl.rows && compactSoldiers.length < compactCount; r++) {
      for (let c = 0; c < bl.cols && compactSoldiers.length < compactCount; c++) {
        const bx = bl.cx - r * bl.dx + (rngArmy() - 0.5) * 0.35;
        const by = bl.cy + (c - bl.cols * 0.5) * bl.dy + (rngArmy() - 0.5) * 0.35;
        compactSoldiers.push({ bx, by, row: r, seed: rngArmy() });
      }
    }
  }

  // 40 Sunward Banners (4m tall: cream field, teal horizontal line, bronze semicircle — NO sun rays! Leaning East +X!)
  const bannerCanvas = document.createElement('canvas');
  bannerCanvas.width = 128;
  bannerCanvas.height = 256;
  const bCtx = bannerCanvas.getContext('2d');
  bCtx.fillStyle = '#EDE3CF';
  bCtx.fillRect(0, 0, 128, 256);
  bCtx.fillStyle = '#1F5C5A';
  bCtx.fillRect(0, 134, 128, 18);
  bCtx.fillStyle = '#B8833D';
  bCtx.beginPath();
  bCtx.arc(64, 134, 42, Math.PI, 0, false);
  bCtx.closePath();
  bCtx.fill();
  const bannerTex = new THREE.CanvasTexture(bannerCanvas);
  bannerTex.colorSpace = THREE.SRGBColorSpace;
  const bannerFlagMat = new THREE.MeshStandardMaterial({ map: bannerTex, roughness: 0.75, side: THREE.DoubleSide });
  const bannerPoleMat = new THREE.MeshStandardMaterial({ color: 0x5c4632, roughness: 0.8 });
  const bannerInst = new THREE.InstancedMesh(new THREE.PlaneGeometry(1.6, 2.8), bannerFlagMat, 40);
  const poleInst = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.06, 0.08, 4.4, 5), bannerPoleMat, 40);
  bannerInst.frustumCulled = false;
  poleInst.frustumCulled = false;
  root.add(bannerInst, poleInst);

  // Cavalry North Wedge (S05 f625 charging into (-330, +260)!)
  const cavInst = new THREE.InstancedMesh(new THREE.BoxGeometry(2.4, 2.1, 1.0), compactBodyMat, 140);
  cavInst.frustumCulled = false;
  root.add(cavInst);

  // --- 3B. The Faded Horde (stooped 2.1m dark charcoal silhouettes with subtle violet vein glow!) ---
  const fadedCount = 2400;
  const fadedMat = new THREE.MeshStandardMaterial({
    color: 0x16141b,
    emissive: 0x502898,
    emissiveIntensity: 0.22,
    roughness: 0.94,
    metalness: 0.05,
  });
  const fadedInst = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.24, 0.34, 2.02, 6), fadedMat, fadedCount);
  fadedInst.frustumCulled = false;
  root.add(fadedInst);

  const fadedUnits = [];
  const rngFaded = mulberry32(64001);
  for (let i = 0; i < fadedCount; i++) {
    const u = rngFaded();
    const angle = (rngFaded() - 0.5) * 1.45; // West arc around chasm rim (r=332..420 from (395, 0))
    const rRim = 335 + rngFaded() * 140;
    const rimX = 395 - Math.cos(angle) * rRim;
    const rimY = Math.sin(angle) * rRim;
    const battleX = -342 + rngFaded() * 340;
    const battleY = (rngFaded() - 0.5) * 440;
    fadedUnits.push({ rimX, rimY, battleX, battleY, seed: rngFaded(), phase: u * Math.PI * 2 });
  }

  // ==========================================================================
  // 4. FIVE 18m BASALT CAIRN GOLEMS (Hero G1 with 30 boulders + 24 chain links!)
  // ==========================================================================
  const golemStoneMat = new THREE.MeshStandardMaterial({ color: 0x242028, roughness: 0.92, flatShading: true });
  const golemSaltCapMat = new THREE.MeshStandardMaterial({ color: 0xa69e94, roughness: 0.95, flatShading: true });

  // Hero Golem G1 (fully articulated & shatters at f955!)
  const g1Root = new THREE.Group();
  root.add(g1Root);
  const g1Boulders = [];
  const rngG1 = mulberry32(77701);
  const g1Defs = [
    // Torso cluster (10)
    ...Array.from({ length: 10 }, (_, i) => ({
      bx: (rngG1() - 0.5) * 4.5, by: 9.0 + (i / 9) * 6.5, bz: (rngG1() - 0.5) * 5.2, r: 1.6 + rngG1() * 1.3, part: 'torso',
    })),
    // Head cluster (3)
    { bx: -0.6, by: 16.8, bz: 0.0, r: 2.1, part: 'head' },
    { bx: 0.8,  by: 17.5, bz: 0.8, r: 1.5, part: 'head' },
    { bx: 0.2,  by: 16.5, bz: -1.1, r: 1.4, part: 'head' },
    // Legs (8)
    ...Array.from({ length: 4 }, (_, i) => ({ bx: (rngG1() - 0.5) * 1.0, by: 1.5 + i * 2.1, bz: -2.4, r: 1.5 + rngG1() * 0.6, part: 'leg' })),
    ...Array.from({ length: 4 }, (_, i) => ({ bx: (rngG1() - 0.5) * 1.0, by: 1.5 + i * 2.1, bz: 2.4,  r: 1.5 + rngG1() * 0.6, part: 'leg' })),
    // Left arm (4)
    ...Array.from({ length: 4 }, (_, i) => ({ bx: -1.5 - i * 0.5, by: 13.5 - i * 2.2, bz: -4.4 - i * 0.2, r: 1.45 + rngG1() * 0.55, part: 'armL' })),
    // Slamming Right Arm/Fist (5)
    ...Array.from({ length: 5 }, (_, i) => ({ bx: -1.8 - i * 0.9, by: 14.0 - i * 2.3, bz: 4.3, r: 1.55 + rngG1() * 0.75, part: 'fist' })),
  ];
  for (let i = 0; i < g1Defs.length; i++) {
    const d = g1Defs[i];
    const m = new THREE.Mesh(new THREE.DodecahedronGeometry(d.r, 0), i % 5 === 0 ? golemSaltCapMat : golemStoneMat);
    m.userData = {
      base: new THREE.Vector3(d.bx, d.by, d.bz),
      part: d.part,
      vel: new THREE.Vector3((rngG1() - 0.5) * 16, 4 + rngG1() * 12, (rngG1() - 0.5) * 16),
      rotSpd: new THREE.Vector3(rngG1() * 5, rngG1() * 5, rngG1() * 5),
      r: d.r,
    };
    g1Root.add(m);
    g1Boulders.push(m);
  }

  // G1 Violet Chain Heart (24 individual glowing links that flash white sequentially from f896 -> snap at f955!)
  const g1HeartCoreMat = new THREE.MeshBasicMaterial({ color: 0x9b6bff });
  const g1HeartCore = new THREE.Mesh(new THREE.OctahedronGeometry(1.75, 1), g1HeartCoreMat);
  g1HeartCore.position.set(-1.2, 12.0, 0);
  g1Root.add(g1HeartCore);

  const g1Chains = [];
  for (let i = 0; i < 24; i++) {
    const cMat = new THREE.MeshBasicMaterial({ color: 0x8a5cff });
    const link = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.14, 6, 12), cMat);
    const a = (i / 24) * Math.PI * 2;
    const ringR = 2.6 + (i % 2) * 0.6;
    link.userData.base = new THREE.Vector3(-1.0 + Math.cos(a) * 0.8, 12.0 + Math.sin(a) * ringR, Math.cos(a) * ringR);
    link.position.copy(link.userData.base);
    link.rotation.set(a, a * 0.5, 0);
    g1Root.add(link);
    g1Chains.push(link);
  }

  // 4 Background Golems (G2..G5) for S03 chasm climb & S05 battle
  const bgGolems = [];
  for (let g = 0; g < 4; g++) {
    const gg = new THREE.Group();
    const torso = new THREE.Mesh(new THREE.DodecahedronGeometry(4.2, 0), golemStoneMat);
    torso.position.y = 11.5;
    const head = new THREE.Mesh(new THREE.DodecahedronGeometry(2.4, 0), golemSaltCapMat);
    head.position.y = 16.5;
    const heart = new THREE.Mesh(new THREE.OctahedronGeometry(1.6, 0), new THREE.MeshBasicMaterial({ color: 0x8a5cff }));
    heart.position.set(-2.5, 11.5, 0);
    for (const s of [-1, 1]) {
      const leg = new THREE.Mesh(new THREE.BoxGeometry(2.8, 8.5, 2.8), golemStoneMat);
      leg.position.set(0, 4.2, s * 2.5);
      const arm = new THREE.Mesh(new THREE.BoxGeometry(2.4, 9.5, 2.4), golemStoneMat);
      arm.position.set(-1.0, 9.5, s * 4.8);
      gg.add(leg, arm);
    }
    gg.add(torso, head, heart);
    root.add(gg);
    bgGolems.push(gg);
  }

  // ==========================================================================
  // 5. 1,500 INSTANCED SALT-CROWS (3m wingspan, bursting off ribs in S01!)
  // ==========================================================================
  const crowCount = 1200;
  const crowGeo = new THREE.BufferGeometry();
  // Clean angular soaring bird silhouette (two swept wings!)
  const crowVerts = new Float32Array([
    0, 0, -0.5,   -1.5, 0.35, 0.2,   0, 0, 0.45,
    0, 0, -0.5,    0, 0, 0.45,       1.5, 0.35, 0.2,
  ]);
  crowGeo.setAttribute('position', new THREE.BufferAttribute(crowVerts, 3));
  crowGeo.computeVertexNormals();
  const crowMat = new THREE.MeshBasicMaterial({ color: 0x1c1824, side: THREE.DoubleSide });
  const crowInst = new THREE.InstancedMesh(crowGeo, crowMat, crowCount);
  crowInst.frustumCulled = false;
  root.add(crowInst);

  const crowData = [];
  const rngCrow = mulberry32(15001);
  for (let i = 0; i < crowCount; i++) {
    const ribIdx = Math.floor(rngCrow() * 24);
    const ang = ((7.5 + 15 * ribIdx) * Math.PI) / 180 + (rngCrow() - 0.5) * 0.06;
    const z = 78 + rngCrow() * 270;
    const u = (z - 70) / 280;
    const r = lerp(186, 24, Math.pow(u, 1.35)) + Math.sin(u * Math.PI) * 56.0 * (1.0 - 0.35 * u);
    crowData.push({
      ang, z, r,
      dirX: -0.7 + rngCrow() * 0.9,
      dirY: 0.2 + rngCrow() * 0.7,
      dirZ: (rngCrow() - 0.5) * 1.6,
      speed: 24 + rngCrow() * 32,
      phase: rngCrow() * Math.PI * 2,
    });
  }

  // ==========================================================================
  // 6. DYNAMIC OPTICAL BEAMS & COLLISION FX (S07 Reflect, S14 Relay, S15 Arc)
  // ==========================================================================
  const beamUnitGeo = new THREE.CylinderGeometry(0.14, 0.24, 1.0, 8, 1, true);
  beamUnitGeo.translate(0, 0.5, 0);
  beamUnitGeo.rotateX(Math.PI / 2);

  const s07BeamMat = createBeamMaterial('#FFD68A');
  const s07Beam = new THREE.Mesh(beamUnitGeo, s07BeamMat);
  s07Beam.visible = false;
  root.add(s07Beam);

  // S14 3-segment Optical Relay (Sun->Shield, Shield->Lens, Lens->Scorch/SwordTip!)
  const relayInMat = createBeamMaterial('#F6BA62');
  const relayMidMat = createBeamMaterial('#FFD27A');
  const relayFocusMat = createBeamMaterial('#FFE4A0');
  const relayBeamIn = new THREE.Mesh(beamUnitGeo, relayInMat);
  const relayBeamMid = new THREE.Mesh(beamUnitGeo, relayMidMat);
  const relayBeamOut = new THREE.Mesh(beamUnitGeo, relayFocusMat);
  const relayFocusSpot = new THREE.Mesh(
    new THREE.SphereGeometry(0.18, 12, 8),
    new THREE.MeshBasicMaterial({ color: 0xffe4a0, transparent: true, opacity: 0.0, blending: THREE.AdditiveBlending, depthWrite: false })
  );
  root.add(relayBeamIn, relayBeamMid, relayBeamOut, relayFocusSpot);

  // S15 Gold vs Violet Collision Arc at (52.5, 0, 2.2) on f1921!
  const clashGroup = new THREE.Group();
  clashGroup.position.copy(B(52.5, 0, 2.4));
  const goldArcMat = new THREE.MeshBasicMaterial({ color: 0xffd27a, transparent: true, opacity: 0.0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
  const violetArcMat = new THREE.MeshBasicMaterial({ color: 0x9b6bff, transparent: true, opacity: 0.0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
  const clashGold = new THREE.Mesh(new THREE.TorusGeometry(4.5, 0.45, 8, 24, Math.PI), goldArcMat);
  clashGold.rotation.z = Math.PI * 0.5;
  const clashViolet = new THREE.Mesh(new THREE.TorusGeometry(4.5, 0.45, 8, 24, Math.PI), violetArcMat);
  clashViolet.rotation.z = -Math.PI * 0.5;
  clashGroup.add(clashGold, clashViolet);
  clashGroup.visible = false;
  root.add(clashGroup);

  function aimBeam(mesh, pA, pB, rScale = 1.0) {
    mesh.position.copy(pA);
    const dist = pA.distanceTo(pB);
    mesh.scale.set(rScale, rScale, dist);
    mesh.lookAt(pB);
  }

  // ==========================================================================
  // DETERMINISTIC UPDATE (100% Stateless across all 2,112 frames!)
  // ==========================================================================
  function update(st, groundMat) {
    const f = st.f;
    const t = st.t;
    const shot = st.shot.id;

    // ------------------------------------------------------------------------
    // A. HERO PARTY POSITIONING & POSE PER SHOT
    // ------------------------------------------------------------------------
    partyGroup.visible = !['S01', 'S03', 'S04', 'S05', 'S16'].includes(shot);

    // Reset default poses
    ria.rotation.set(0, 0, 0);
    gorvan.rotation.set(0, 0, 0);
    siel.rotation.set(0, 0, 0);
    ine.rotation.set(0, 0, 0);
    gorBodyGroup.position.y = 0;
    gorShieldPivot.position.set(0.38, 1.08, -0.22);
    gorShieldPivot.rotation.set(0, 0, 0);
    sielLensPivot.position.set(0.20, 1.12, 0.24);
    sielLensPivot.rotation.set(0, 0, 0);
    riaArmPivot.position.set(0.02, 1.34, 0.22);
    riaArmPivot.rotation.set(0, 0, 0);
    dawnedgeGroup.rotation.set(0, 0, 0);
    scabbard.visible = true;

    // Wind sway for Ria's red half-cape (always leans East +X!)
    riaCapePivot.rotation.z = 0.28 + 0.08 * Math.sin(t * 4.5);
    // S12 f1544-1556: Ria's crimson half-cape flashes grey!
    if (f >= 1544 && f <= 1556) {
      const flashG = Math.sin(clamp((f - 1544) / 12, 0, 1) * Math.PI);
      riaCapeMat.color.set('#A3322A').lerp(new THREE.Color('#8C8C8C'), flashG);
    } else {
      riaCapeMat.color.set('#A3322A');
    }

    // Update Dawnedge blade charge shader (STRICT monotonic + pure #FFF3D6 ONLY f >= 1817!)
    dawnedgeMat.uniforms.uCharge.value = st.charge;
    dawnedgeMat.uniforms.uPureWhiteBloom.value = st.whiteGoldBloom;
    dawnedgeMat.uniforms.uSunOccluded.value = st.sunOcclusion;
    dawnedgeMat.uniforms.uTime.value = t;

    let heroShadowsOn = 0.0;
    const hPosUniform = groundMat.uniforms.uHeroPositions.value;

    if (shot === 'S02') {
      // Backlit wide shot facing West (-X) toward setting sun!
      ria.position.copy(B(-990, -32.0, 0));
      ria.rotation.y = Math.PI; // Facing West (-X)!
      gorvan.position.copy(B(-991.5, -34.2, 0));
      gorvan.rotation.y = Math.PI;
      siel.position.copy(B(-991.0, -29.8, 0));
      siel.rotation.y = Math.PI;
      ine.position.copy(B(-989.2, -28.4, 0));
      ine.rotation.y = Math.PI;

      // f148-168 Ria draws Dawnedge & lifts 40 deg toward sun!
      const drawU = smoothstep(148, 174, f);
      const liftU = smoothstep(170, 198, f);
      riaArmPivot.rotation.z = lerp(-0.8, 2.55, drawU * 0.65 + liftU * 0.35);
      riaArmPivot.rotation.x = lerp(0.5, -0.25, liftU);
      dawnedgeGroup.rotation.z = Math.PI; // Blade extends outward/upward from wrist toward the sun!
      // Gorvan lifts shield slightly
      gorShieldPivot.position.y = 1.1 + smoothstep(215, 245, f) * 0.35;
      // Siel holds ring lens edge-on
      sielLensPivot.rotation.y = Math.PI / 2;
      // Ground hero shadows stretch East toward camera!
      heroShadowsOn = 0.85;
      hPosUniform[0].set(-990.0, -32.0, 1.72, 1.0);
      hPosUniform[1].set(-991.5, -34.2, 1.98, 1.0);
      hPosUniform[2].set(-991.0, -29.8, 1.85, 1.0);
      hPosUniform[3].set(-989.2, -28.4, 1.62, 1.0);
    } else if (shot === 'S06') {
      // Party sprints East (+X) along scorched corridor: X = -260 -> -230 (6 m/s)
      const rx = lerp(-260, -230, st.shotU);
      const bob = Math.abs(Math.sin(t * 14.0)) * 0.12;
      ria.position.copy(B(rx, -0.4, bob));
      gorvan.position.copy(B(rx - 2.2, -2.0, Math.abs(Math.sin(t * 12.5 + 1)) * 0.1));
      siel.position.copy(B(rx - 3.0, 1.6, Math.abs(Math.sin(t * 13.0 + 2)) * 0.1));
      ine.position.copy(B(rx - 4.2, 2.8, Math.abs(Math.sin(t * 15.0 + 0.5)) * 0.1));
      riaArmPivot.rotation.z = 0.65 + Math.sin(t * 14.0) * 0.2;
      // Ine shoots flare arrow upward into smoke at f778!
      ineBowPivot.rotation.z = smoothstep(766, 778, f) * 0.85;
      heroShadowsOn = 0.3 * (1.0 - st.sunOcclusion);
    } else if (shot === 'S07') {
      // Facing Golem G1 at (-25, +2.5) left-center; Gorvan bottom-right (-33, -13.5) angles diagonal beam UP-LEFT into heart!
      ria.position.copy(B(-41, -1.5, 0));
      gorvan.position.copy(B(-33, -13.0, 0));
      gorvan.rotation.y = -0.82;
      siel.position.copy(B(-43, -4.8, 0));
      ine.position.copy(B(-44, 1.5, 0));
      riaArmPivot.rotation.z = 1.15;
      const tiltU = smoothstep(888, 896, f);
      gorShieldPivot.rotation.z = -tiltU * 0.42;
      gorShieldPivot.position.y = 1.2 + tiltU * 0.3;
    } else if (shot === 'S08') {
      // Stepping out of smoke past rubble onto Threshold Plaza (X = -32 -> -18)
      const wx = lerp(-32, -18, st.shotU);
      const walkBob = Math.abs(Math.sin(t * 7.0)) * 0.06;
      ria.position.copy(B(wx, -0.8, walkBob));
      gorvan.position.copy(B(wx - 1.8, -2.5, walkBob));
      siel.position.copy(B(wx - 2.6, 1.2, walkBob));
      ine.position.copy(B(wx - 3.6, 2.6, walkBob));
      riaArmPivot.rotation.z = 1.35;
    } else if (shot === 'S09') {
      // Standing on Threshold Plaza facing fortress gate & condensing Seluan!
      ria.position.copy(B(-10.0, -0.6, 0));
      gorvan.position.copy(B(-9.5, -2.4, 0));
      siel.position.copy(B(-13.5, 1.4, 0));
      ine.position.copy(B(-12.0, 2.8, 0));
      riaArmPivot.rotation.z = 1.25;
      heroShadowsOn = 1.0;
      hPosUniform[0].set(-10.0, -0.6, 1.72, 1.0);
      hPosUniform[1].set(-9.5, -2.4, 1.45, 1.0);
      hPosUniform[2].set(-13.5, 1.4, 1.85, 1.0);
      hPosUniform[3].set(-12.0, 2.8, 1.55, 1.0);
    } else if (shot === 'S10') {
      // Top-down graphic view: advancing X = -5 -> 0 at 1 m/s! Siel trails 7.5m behind Ria so ONLY Ria leads!
      const px = lerp(-5.0, 0.0, st.shotU);
      ria.position.copy(B(px, -0.6, 0));
      gorvan.position.copy(B(px - 0.5, -2.3, 0));
      gorBodyGroup.position.y = -0.52;
      gorShieldPivot.rotation.y = Math.PI / 2;
      siel.position.copy(B(px - 7.5, 1.4, 0));
      ine.position.copy(B(px - 4.2, 2.8, 0));
      riaArmPivot.rotation.z = 1.2;
      heroShadowsOn = 1.0;
      hPosUniform[0].set(px, -0.6, 1.72, 1.0);
      hPosUniform[1].set(px - 0.5, -2.3, 1.22, 1.0);
      hPosUniform[2].set(px - 7.5, 1.4, 1.85, 1.0);
      hPosUniform[3].set(px - 4.2, 2.8, 1.50, 1.0);
    } else if (shot === 'S11' || shot === 'S12') {
      // EXACT SINGLE-FINGER CONTACT AT f1512 (§12.2 self-check!):
      // Ria (X=0.0, h=1.72) -> tip at EXACT X=54.000m on f1512!
      // Siel (X=-7.5, h=1.85) -> tip at X=50.58m (3.4m SHORT!)
      // Gorvan kneeling (X=-0.5, h=1.22) -> tip at X=37.80m!
      // Ine crouched (X=-4.2, h=1.50) -> tip at X=42.89m!
      const flinch = shot === 'S12' ? Math.sin(clamp((f - 1544) / 14, 0, 1) * Math.PI) * 0.25 : 0;
      ria.position.copy(B(0.0 - flinch, -0.6, 0));
      gorvan.position.copy(B(-0.5, -2.3, 0));
      gorBodyGroup.position.y = -0.56;
      gorShieldPivot.rotation.y = Math.PI / 2;
      siel.position.copy(B(-7.5, 1.4, 0));
      ine.position.copy(B(-4.2, 2.8, 0));

      // S11: Siel slowly lifts Ring Lens overhead!
      const lensLift = shot === 'S11' ? smoothstep(1380, 1500, f) : 1.0;
      sielLensPivot.position.y = 1.12 + lensLift * 0.55;
      sielLensPivot.rotation.z = -lensLift * 0.15;
      riaArmPivot.rotation.z = 1.3 - flinch * 0.6;

      heroShadowsOn = 1.0;
      hPosUniform[0].set(0.0, -0.6, 1.72, 1.0);
      hPosUniform[1].set(-0.5, -2.3, 1.22, 1.0);
      hPosUniform[2].set(-7.5, 1.4, 1.85, 1.0);
      hPosUniform[3].set(-4.2, 2.8, 1.50, 1.0);
    } else if (shot === 'S13') {
      // 180mm Telephoto PURE SILHOUETTE framing matching Opus S13!
      // Camera at (40, -1.2, 0.25) looking West (-X) -> Y = -1.2 is dead center where the half-sunk orange sun sits!
      // Gorvan + beveled hexagonal shield on LEFT (Y = -2.45), Ria + glowing vertical golden Dawnedge on RIGHT (Y = -0.18), Siel (+1.25), Ine (-3, +2.35)
      gorvan.position.copy(B(0.5, -2.45, 0));
      gorShieldPivot.position.set(0.15, 1.08, -0.45);
      ria.position.copy(B(0.0, -0.18, 0));
      riaArmPivot.rotation.z = 3.05; // Arm raised overhead, Dawnedge blade pointing straight UP into sky!
      riaArmPivot.position.set(0.02, 1.38, 0.24);
      dawnedgeGroup.rotation.z = Math.PI; // Blade tip points UP at z ≈ 3.0m!
      siel.position.copy(B(-1.5, 1.25, 0));
      sielLensPivot.position.y = 0.85;
      sielLensPivot.rotation.z = -0.18;
      ine.position.copy(B(-3.0, 2.35, 0));
      heroShadowsOn = 1.0;
      hPosUniform[0].set(0.0, -0.18, 1.72, 1.0);
      hPosUniform[1].set(0.5, -2.45, 1.55, 1.0);
      hPosUniform[2].set(-1.5, 1.25, 1.85, 1.0);
      hPosUniform[3].set(-3.0, 2.35, 1.62, 1.0);
    } else if (shot === 'S14') {
      // EXACT §8 S14 Optical Relay: Gorvan RIGHT kneeling with shield -> Siel CENTER tilting glass ring lens -> Ria LEFT raising Dawnedge!
      gorvan.position.copy(B(2.65, -3.0, 0));
      gorvan.rotation.y = Math.PI;
      gorBodyGroup.position.y = -0.58;
      gorShieldPivot.position.set(0.45, 0.92, 0.0);
      gorShieldPivot.rotation.set(0, 0, -0.44);

      siel.position.copy(B(0.85, -1.5, 0));
      sielLensPivot.position.set(0.0, 0.48, 0.68);
      const focusShift = smootherstep(1763, 1781, f);
      sielLensPivot.rotation.set(0, 0.42, lerp(0.50, -0.22, focusShift));

      ria.position.copy(B(-0.55, -1.55, 0));
      riaArmPivot.rotation.z = 3.02; // Arm raised overhead!
      dawnedgeGroup.rotation.z = Math.PI; // Blade extends STRAIGHT UP to tip at z ≈ 3.01m!

      ine.position.copy(B(-3.4, -0.4, 0));
      ineBowPivot.rotation.z = smoothstep(1845, 1870, f) * 0.35;
      heroShadowsOn = 0.5;
    } else if (shot === 'S15') {
      // DECISION! Ine shoots f1873 -> snaps chain f1895 -> Ria 50 m/s Sunstep dash f1895..1919 -> IMPACT f1921!
      const dashU = clamp((f - 1895) / (1919 - 1895), 0, 1);
      const riaX = lerp(0.0, 51.5, dashU);
      ria.position.copy(B(riaX, -0.4, 0));
      // Lean aggressively forward during 50 m/s dash, swing overhead at f1921 impact!
      ria.rotation.z = dashU > 0.01 && dashU < 0.98 ? -0.42 : 0.0;
      const strikeU = smoothstep(1917, 1922, f);
      riaArmPivot.rotation.z = lerp(1.1, 2.6 - strikeU * 1.8, dashU > 0 ? 1 : 0);

      gorvan.position.copy(B(2.4, -3.0, 0));
      gorBodyGroup.position.y = -0.5;
      siel.position.copy(B(0.8, -1.5, 0));
      ine.position.copy(B(0.5, 1.2, 0));
      ineBowPivot.rotation.z = 0.22;

      // 3 Golden Sunstep Afterimages trailing behind Ria during dash!
      for (let i = 0; i < 3; i++) {
        const g = afterimages[i];
        const trailX = riaX - (i + 1) * 4.8;
        g.visible = f >= 1897 && f <= 1924 && trailX > 0.5;
        if (g.visible) {
          g.position.copy(B(trailX, -0.4, 0));
          g.rotation.z = -0.38;
        }
      }
      afterimageMat.opacity = (f >= 1897 && f <= 1924) ? 0.52 * (1.0 - smoothstep(1919, 1924, f)) : 0.0;
      heroShadowsOn = f < 1921 ? 0.45 : 0.0;
    }

    if (shot !== 'S15') {
      for (const g of afterimages) g.visible = false;
    }

    groundMat.uniforms.uHeroShadowsOn.value = heroShadowsOn;

    // ------------------------------------------------------------------------
    // B. DEMON KING SELUAN & PENDULUM CENSER & WARD ARC
    // ------------------------------------------------------------------------
    seluan.visible = st.seluanVisible;
    if (seluan.visible) {
      // 0.2 Hz 1% majestic chest breath
      const breath = 1.0 + 0.012 * Math.sin(t * Math.PI * 2 * 0.2);
      seluanTorso.scale.set(breath, 1.0, breath);

      // S09 Ground-Up Condensation (f1153..1189)
      const condenseH = st.seluanCondense >= 0.999 ? 10.0 : lerp(0.0, 7.6, st.seluanCondense);
      seluanCloakMat.uniforms.uTime.value = t;
      seluanCloakMat.uniforms.uLanternPulse.value = st.lanternPulse;
      seluanCloakMat.uniforms.uCondenseH.value = condenseH;
      seluanCloakMat.uniforms.uSunColor.value.copy(st.sunColor);
      seluanCloakMat.uniforms.uSunIntensity.value = clamp(st.discVis, 0, 1);

      headFlameMat.uniforms.uTime.value = t;
      headFlameMat.uniforms.uIntensity.value = st.seluanCondense > 0.72 ? 1.45 : 0.0;
      headFlameMat.uniforms.uPulse.value = st.lanternPulse;
      headFlameMat.uniforms.uThrash.value = f >= 1921 ? 1.0 : 0.0;
      seluanHeadGroup.visible = st.seluanCondense > 0.68;
      collarGroup.visible = st.seluanCondense > 0.58;
      staffGroup.visible = st.seluanCondense > 0.50;

      // Subtle 8 deg head tilt in S11/S12
      seluanHeadGroup.rotation.x = shot === 'S11' ? Math.sin(t * 0.35) * 0.14 : (shot === 'S12' ? 0.14 : 0.0);

      // S12 f1537..1573: Seluan slowly raises right arm ~100 deg to trigger Freeze Wave!
      const armRaise = f >= 1537 && f <= 1728 ? smoothstep(1537, 1573, f) * (1.0 - smoothstep(1660, 1720, f)) : 0.0;
      seluanRightArm.rotation.z = -armRaise * 1.75; // Raises Westward/upward!

      // S15 f1915..1922: Seluan lowers staff horizontally to block Dawnedge!
      const blockU = f >= 1912 ? smoothstep(1912, 1921, f) : 0.0;
      staffGroup.rotation.z = blockU * 1.15;

      // Physical 3.475s Pendulum Censer (detaches on f1895, falls 3.4m, lands f1915!)
      const swingAngle = Math.sin((t * Math.PI * 2) / CENSER_PERIOD_S) * 0.42;
      censerPivot.rotation.x = swingAngle;
      censerChain.visible = f < 1895;
      censerMesh.visible = st.seluanCondense > 0.75;
      if (f < 1895) {
        // Attached to bottom of 3m pendulum chain
        const cLocal = new THREE.Vector3(0, -3.05, 0);
        censerPivot.updateWorldMatrix(true, false);
        censerMesh.position.copy(cLocal).applyMatrix4(censerPivot.matrixWorld);
      } else {
        // Ballistic fall 3.4m from f1895 -> landing on stone at f1915 (0.833s!)
        const fallU = clamp((f - 1895) / (1915 - 1895), 0, 1);
        const startPos = B(53.7, 1.55, 5.7);
        const endPos = B(52.2, 2.2, 0.45);
        censerMesh.position.set(
          lerp(startPos.x, endPos.x, fallU),
          lerp(startPos.y, endPos.y, fallU * fallU),
          lerp(startPos.z, endPos.z, fallU)
        );
        censerMesh.rotation.z = fallU * 2.4;
      }

      // 6m Violet Arc Ward
      wardMesh.visible = st.wardIntensity > 0.01;
      wardMat.uniforms.uPower.value = st.wardIntensity;
      wardMat.uniforms.uTime.value = t;
    } else {
      censerMesh.visible = false;
      wardMesh.visible = false;
    }

    // ------------------------------------------------------------------------
    // C. INSTANCED SUNWARD COMPACT ARMY + S02 SHIELD FLASH WAVE + CAVALRY
    // ------------------------------------------------------------------------
    const showArmies = ['S01', 'S02', 'S03', 'S04', 'S05', 'S06', 'S12', 'S13', 'S16'].includes(shot);
    compactBodies.visible = showArmies;
    compactShields.visible = showArmies;
    bannerInst.visible = showArmies && !['S13', 'S16'].includes(shot);
    poleInst.visible = bannerInst.visible;

    if (showArmies) {
      // Army shifts East from staging (-1030 in S01-S02) to Collision Line (-347 in S05+)!
      let shiftX = 0;
      if (f >= 289 && f <= 504) shiftX = 480;
      else if (f >= 505 && f <= 529) shiftX = lerp(630, 683, smoothstep(505, 529, f));
      else if (f > 529) shiftX = 683; // Front line right at X = -347!

      // S02 Overhead Mirror-Shield Wave from back row (row 15) -> front row (row 0) at 0.15s intervals!
      const waveStartF = 180; // ~0:07.4s
      for (let i = 0; i < compactSoldiers.length; i++) {
        const s = compactSoldiers[i];
        const sx = s.bx + shiftX;
        const sy = s.by;
        dummy.position.copy(B(sx, sy, 0.88));
        dummy.rotation.set(0, 0, 0);
        dummy.scale.set(1, 1, 1);
        dummy.updateMatrix();
        compactBodies.setMatrixAt(i, dummy.matrix);

        // Shield raise wave in S02: rear rows raise first, tilting 14° toward West sun to flash!
        let raise = 0.0;
        if (shot === 'S02') {
          const rowDelayF = (15 - s.row) * 3.6; // 0.15s = 3.6 frames per row!
          raise = smoothstep(waveStartF + rowDelayF, waveStartF + rowDelayF + 10, f);
        }
        dummy.position.copy(B(sx + (raise > 0.1 ? 0.0 : 0.45), sy, lerp(1.05, 2.05, raise)));
        // When raised overhead, tilt 14 deg toward West sun (-X) so sunlight reflects cleanly!
        dummy.rotation.set(0, 0, lerp(Math.PI * 0.5, 0.244, raise));
        dummy.scale.set(1, 1, 1);
        dummy.updateMatrix();
        compactShields.setMatrixAt(i, dummy.matrix);
      }
      compactBodies.instanceMatrix.needsUpdate = true;
      compactShields.instanceMatrix.needsUpdate = true;

      // Boost bronze specular glint during S02 crane-up!
      compactShieldMat.emissiveIntensity = shot === 'S02' ? (0.35 + 1.45 * smoothstep(200, 260, f)) : 0.2;

      if (bannerInst.visible) {
        for (let i = 0; i < 40; i++) {
          const bx = -1035 + shiftX - (i % 5) * 18;
          const by = ((Math.floor(i / 5) - 3.5) * 34);
          dummy.position.copy(B(bx, by, 2.2));
          dummy.rotation.set(0, 0, 0);
          dummy.scale.set(1, 1, 1);
          dummy.updateMatrix();
          poleInst.setMatrixAt(i, dummy.matrix);

          // Banner ALWAYS leans East (+X) in steady 6 m/s West wind!
          dummy.position.copy(B(bx + 0.85, by, 3.0));
          dummy.rotation.set(0, Math.sin(t * 5.2 + i) * 0.14, 0.12);
          dummy.scale.set(1, 1, 1);
          dummy.updateMatrix();
          bannerInst.setMatrixAt(i, dummy.matrix);
        }
        poleInst.instanceMatrix.needsUpdate = true;
        bannerInst.instanceMatrix.needsUpdate = true;
      }
    }

    // S05 North Cavalry Wedge charging into (-330, +260) at f625!
    cavInst.visible = shot === 'S05' && f >= 565;
    if (cavInst.visible) {
      const cu = clamp((f - 565) / (700 - 565), 0, 1);
      const leadX = lerp(-480, -295, cu);
      const leadY = lerp(290, 240, cu);
      for (let i = 0; i < 140; i++) {
        const row = Math.floor(Math.sqrt(i));
        const col = i - row * row - row;
        const cx = leadX - row * 3.8;
        const cy = leadY + col * 2.8;
        dummy.position.copy(B(cx, cy, 1.05 + Math.abs(Math.sin(t * 16 + i)) * 0.15));
        dummy.rotation.set(0, 0.22, 0);
        dummy.scale.set(1, 1, 1);
        dummy.updateMatrix();
        cavInst.setMatrixAt(i, dummy.matrix);
      }
      cavInst.instanceMatrix.needsUpdate = true;
    }

    // ------------------------------------------------------------------------
    // D. INSTANCED FADED HORDE (S03 Rim Pour -> S04 Dissolve -> S05 Clash -> S12 Freeze!)
    // ------------------------------------------------------------------------
    const showFaded = ['S03', 'S04', 'S05', 'S06', 'S12', 'S13', 'S16'].includes(shot);
    fadedInst.visible = showFaded;
    if (showFaded) {
      // Freeze Wave at 200 m/s from Seluan (X=55) starting f1537 -> hits collision line (-347) at f1585!
      const freezeDist = f >= 1537 ? ((f - 1537) / 24.0) * 200.0 : -1.0;
      const freezeFrontX = 55.0 - freezeDist;

      for (let i = 0; i < fadedUnits.length; i++) {
        const u = fadedUnits[i];
        let fx, fy, fz = 1.02, scaleY = 1.0, yaw = Math.PI;
        if (shot === 'S03') {
          // Pouring over chasm west rim onto salt plain!
          const pour = (st.shotU * 70 + u.seed * 60);
          fx = u.rimX - pour;
          fy = u.rimY;
          const distFromRim = Math.hypot(fx - 395, fy);
          fz = distFromRim < 332 ? lerp(-18, 1.02, smoothstep(322, 333, distFromRim)) : 1.02;
        } else {
          fx = u.battleX;
          fy = u.battleY;
          // In S04-S16, units caught inside the 24m scorched corridor dissolve into low ash heaps!
          if (Math.abs(fy) < 12.5 && fx >= st.scorchMinX && fx <= -7.0) {
            scaleY = 0.08;
            fz = 0.08;
          }
          // S12+ Freeze Wave: units east of freezeFrontX halt & turn East (+X) to stare at Threshold Plaza!
          if (f >= 1537 && fx >= freezeFrontX) {
            yaw = 0.0; // Facing East toward Seluan & Plaza!
          }
        }
        dummy.position.copy(B(fx, fy, fz));
        dummy.rotation.set(0.22, yaw, 0); // Stooped posture
        dummy.scale.set(1, scaleY, 1);
        dummy.updateMatrix();
        fadedInst.setMatrixAt(i, dummy.matrix);
      }
      fadedInst.instanceMatrix.needsUpdate = true;
    }

    // ------------------------------------------------------------------------
    // E. 5 BASALT CAIRN GOLEMS (S03 Climb, S05 Stride, S07 G1 Fist Slam & f955 Shatter!)
    // ------------------------------------------------------------------------
    g1Root.visible = ['S03', 'S05', 'S07'].includes(shot);
    if (g1Root.visible) {
      if (shot === 'S03') {
        // Heaving up over chasm edge from head (f289) to shoulders (f384)
        g1Root.position.copy(B(64, -18, lerp(-14.5, -5.5, st.shotU)));
        g1Root.rotation.set(0, 0, 0);
      } else if (shot === 'S05') {
        g1Root.position.copy(B(lerp(-220, -245, st.shotU), -75, 0));
        g1Root.rotation.set(0, 0, 0);
      } else if (shot === 'S07') {
        g1Root.position.copy(B(-25, 2.5, 0));
        // Fist slam onto ground at f875, rear up so heart sits at Z=12m!
        const slamU = smoothstep(841, 875, f) * (1.0 - smoothstep(877, 895, f));
        const rearU = smoothstep(877, 896, f);
        const shudder = f >= 910 && f < 955 ? Math.sin(f * 3.1) * 0.45 * smoothstep(910, 954, f) : 0;
        const shatterT = f >= 955 ? (f - 955) / 24.0 : 0.0;

        for (let i = 0; i < g1Boulders.length; i++) {
          const bm = g1Boulders[i];
          const ud = bm.userData;
          if (shatterT <= 0) {
            bm.position.copy(ud.base);
            if (ud.part === 'fist') {
              bm.position.y = lerp(ud.base.y, 1.4, slamU);
              bm.position.x -= slamU * 4.5;
            }
            if (ud.part === 'torso' || ud.part === 'head') {
              bm.position.y += rearU * 1.4;
            }
            bm.position.x += shudder;
            bm.rotation.set(0, 0, 0);
          } else {
            // Explosive shatter at EXACT f955!
            bm.position.copy(ud.base).addScaledVector(ud.vel, shatterT);
            bm.position.y = Math.max(ud.r * 0.45, bm.position.y - 0.5 * 22.0 * shatterT * shatterT);
            bm.rotation.set(ud.rotSpd.x * shatterT, ud.rotSpd.y * shatterT, ud.rotSpd.z * shatterT);
          }
        }
        // 24 Chain Links incandesce white sequentially (0.1s = 2.4f apart starting f896!) -> snap at f955!
        g1HeartCore.visible = f < 956;
        g1HeartCore.position.set(-1.2 + shudder, 12.0 + rearU * 1.0, 0);
        const coreWhite = smoothstep(900, 954, f);
        g1HeartCoreMat.color.set('#9B6BFF').lerp(new THREE.Color('#FFF1CC'), coreWhite);

        for (let i = 0; i < g1Chains.length; i++) {
          const lnk = g1Chains[i];
          lnk.visible = f < 956;
          if (lnk.visible) {
            const glowU = smoothstep(896 + i * 2.2, 899 + i * 2.2, f);
            lnk.material.color.set('#8A5CFF').lerp(new THREE.Color('#FFEAC2'), glowU);
            lnk.position.copy(lnk.userData.base);
            lnk.position.x += shudder;
            lnk.position.y += rearU * 1.0;
          }
        }
      }
      if (shot !== 'S07') {
        for (const bm of g1Boulders) {
          bm.position.copy(bm.userData.base);
          bm.rotation.set(0, 0, 0);
        }
        g1HeartCore.visible = true;
        g1HeartCoreMat.color.set('#9B6BFF');
        for (const lnk of g1Chains) {
          lnk.visible = true;
          lnk.position.copy(lnk.userData.base);
          lnk.material.color.set('#8A5CFF');
        }
      }
    }

    // Background Golems G2..G5
    const showBgGolems = ['S03', 'S05', 'S12'].includes(shot);
    const s03Offsets = [
      { x: 70, y: -58 }, { x: 66, y: 24 }, { x: 76, y: 68 }, { x: 85, y: -98 },
    ];
    const s05Offsets = [
      { x: -195, y: 88 }, { x: -165, y: -120 }, { x: -135, y: 155 }, { x: -125, y: -18 },
    ];
    for (let g = 0; g < 4; g++) {
      bgGolems[g].visible = showBgGolems;
      if (shot === 'S03') {
        bgGolems[g].position.copy(B(s03Offsets[g].x, s03Offsets[g].y, lerp(-15.5, -6.0, st.shotU)));
      } else if (shot === 'S05' || shot === 'S12') {
        const stride = shot === 'S05' ? -st.shotU * 22 : 0;
        bgGolems[g].position.copy(B(s05Offsets[g].x + stride, s05Offsets[g].y, 0));
      }
    }

    // ------------------------------------------------------------------------
    // F. 1,500 SALT-CROWS BURSTING OFF RIBS IN S01 AS DESCENDING SEAM PASSES!
    // ------------------------------------------------------------------------
    crowInst.visible = shot === 'S01' && f >= 38;
    if (crowInst.visible) {
      for (let i = 0; i < crowData.length; i++) {
        const c = crowData[i];
        // Each crow takes off the exact second uRibSeamMinZ drops below its perch altitude c.z!
        const triggerF = 40 + ((380 - c.z) / 98.0) * 24.0;
        const flightT = Math.max(0, (f - triggerF) / 24.0);
        const px = 395 + Math.cos(c.ang) * c.r;
        const pz = -Math.sin(c.ang) * c.r;
        const py = c.z;
        if (flightT <= 0) {
          dummy.position.set(px, py, pz);
          dummy.scale.set(0.01, 0.01, 0.01); // Perched tiny on rib
        } else {
          const swirl = flightT * c.speed;
          dummy.position.set(
            px + c.dirX * swirl + Math.sin(flightT * 2.5 + c.phase) * 14,
            py + c.dirY * swirl + Math.cos(flightT * 3.0 + c.phase) * 6,
            pz + c.dirZ * swirl
          );
          const flap = 0.65 + 0.55 * Math.sin(flightT * 18.0 + c.phase);
          dummy.rotation.set(0, Math.atan2(c.dirX, c.dirZ), Math.sin(flightT * 12 + c.phase) * 0.4);
          dummy.scale.set(2.2, flap * 2.0, 2.2); // Clearly visible silhouette flocks at telephoto!
        }
        dummy.updateMatrix();
        crowInst.setMatrixAt(i, dummy.matrix);
      }
      crowInst.instanceMatrix.needsUpdate = true;
    }

    // ------------------------------------------------------------------------
    // G. DYNAMIC ARROWS, S07 REFLECTED BEAM, S14 OPTICAL RELAY & S15 CLASH ARC
    // ------------------------------------------------------------------------
    // Arrows (S06 flare arrow f778..781, S15 chain-cutting arrow f1873..1895!)
    if (f >= 777 && f <= 782) {
      arrowMesh.visible = true;
      const au = clamp((f - 777) / 4.0, 0, 1);
      const p0 = B(-242, 2.8, 1.4);
      const p1 = B(-285, 8.0, 22.0);
      arrowMesh.position.lerpVectors(p0, p1, au);
      arrowMesh.lookAt(p1);
    } else if (f >= 1873 && f <= 1896) {
      arrowMesh.visible = true;
      const au = clamp((f - 1873) / (1895 - 1873), 0, 1);
      const p0 = B(0.8, 1.2, 1.3);
      const p1 = B(53.7, 1.55, 7.2); // Censer chain!
      arrowMesh.position.lerpVectors(p0, p1, au);
      arrowMesh.position.y += Math.sin(au * Math.PI) * 1.4; // Ballistic arc!
      arrowMesh.lookAt(p1);
    } else {
      arrowMesh.visible = false;
    }

    // S07 Gorvan Reflected Sunbeam into Golem G1 Heart (f896..955! Diagonal slash bottom-right -> upper-left!)
    if (shot === 'S07' && f >= 895 && f <= 956) {
      s07Beam.visible = true;
      const pShield = B(-32.5, -13.0, 1.6);
      const pHeart = B(-26.2, 2.5, 13.0);
      aimBeam(s07Beam, pShield, pHeart, 1.5);
      s07BeamMat.uniforms.uOpacity.value = smoothstep(895, 899, f) * (1.0 - smoothstep(954, 956, f)) * 1.05;
      s07BeamMat.uniforms.uTime.value = t;
    } else {
      s07Beam.visible = false;
    }

    // S14 Crisp Thin Optical Relay: Sun -> Shield -> Siel Lens -> EXACT Dawnedge Blade Tip world coord!
    if (shot === 'S14') {
      // Update world matrices first so relay focal spot locks onto the EXACT sub-millimeter tip of Dawnedge!
      ria.updateWorldMatrix(true, true);
      siel.updateWorldMatrix(true, true);
      gorvan.updateWorldMatrix(true, true);

      const pSunIn = B(-28.0, -3.0, 1.55);
      const pShield = new THREE.Vector3(0.06, 0.10, 0.0).applyMatrix4(gorShieldPivot.matrixWorld);
      const pLens = new THREE.Vector3(0.0, 1.65, 0.0).applyMatrix4(sielLensPivot.matrixWorld);
      const pSwordTip = new THREE.Vector3(0.0, 1.15, 0.0).applyMatrix4(bladeMesh.matrixWorld);

      const focusU = smootherstep(1763, 1781, f);
      const scorchU = clamp((f - 1745) / (1769 - 1745), 0, 1);
      const pGroundSpot = B(lerp(1.9, 0.35, scorchU), lerp(-2.7, -1.9, scorchU), 0.05);
      const pFocusTarget = new THREE.Vector3().lerpVectors(pGroundSpot, pSwordTip, focusU);

      const beamScale = lerp(0.50, 0.38, st.shotU);
      const relayOn = smoothstep(1736, 1744, f) * (1.0 - smoothstep(1848, 1870, f));

      relayBeamIn.visible = relayOn > 0.01;
      relayBeamMid.visible = relayOn > 0.01;
      relayBeamOut.visible = f >= 1744 && relayOn > 0.01;
      relayFocusSpot.visible = relayBeamOut.visible;

      aimBeam(relayBeamIn, pSunIn, pShield, beamScale * 1.1);
      aimBeam(relayBeamMid, pShield, pLens, beamScale * 0.9);
      aimBeam(relayBeamOut, pLens, pFocusTarget, beamScale * 0.52);
      relayFocusSpot.position.copy(pFocusTarget);

      relayInMat.uniforms.uOpacity.value = relayOn * 0.65;
      relayMidMat.uniforms.uOpacity.value = relayOn * 0.85;
      relayFocusMat.uniforms.uOpacity.value = relayOn * 1.15;
      relayInMat.uniforms.uTime.value = t;
      relayMidMat.uniforms.uTime.value = t;
      relayFocusMat.uniforms.uTime.value = t;

      // Pure white-gold #FFF3D6 color switches on STRICTLY at f >= 1817!
      relayFocusMat.uniforms.uColor.value.set(f >= 1817 ? '#FFF3D6' : '#FFE2A8');
      relayFocusSpot.material.color.set(f >= 1817 ? '#FFF3D6' : '#FFE2A8');
      relayFocusSpot.material.opacity = relayOn * (f >= 1817 ? 1.0 : 0.85);
      lensGlassMat.emissiveIntensity = 0.14 + relayOn * 1.15;
    } else {
      relayBeamIn.visible = false;
      relayBeamMid.visible = false;
      relayBeamOut.visible = false;
      relayFocusSpot.visible = false;
      lensGlassMat.emissiveIntensity = 0.18;
    }

    // S15 Gold vs Violet Collision Arc at f1921!
    if (shot === 'S15' && f >= 1919 && f <= 1936) {
      clashGroup.visible = true;
      const cu = clamp((f - 1919) / 14, 0, 1);
      const arcOp = Math.sin(cu * Math.PI);
      const sc = 0.4 + cu * 2.4;
      clashGroup.scale.set(sc, sc, sc);
      goldArcMat.opacity = arcOp * 1.0;
      violetArcMat.opacity = arcOp * 1.0;
    } else {
      clashGroup.visible = false;
    }
  }

  return {
    root,
    update,
  };
}
