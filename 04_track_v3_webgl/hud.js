// ============================================================================
// hud.js — 1-Pixel-Perfect Vector Solar World-Clock Telemetry HUD (Top Matte)
// + Crisp Korean / English Subtitles (Bottom Matte)
// Strictly confined to the pure #000000 2.39:1 letterbox mattes (Y=0..137, 942..1079)
// so ZERO pixels of the 1920x804 active cinema image are obscured!
// ============================================================================
import { CANVAS_W, CANVAS_H, MATTE_TOP, ACTIVE_H, TOTAL_FRAMES, FPS, clamp, lerp } from './clock.js';

function fmtTimecode(f) {
  const sec = (f - 1) / FPS;
  const mm = Math.floor(sec / 60);
  const ss = Math.floor(sec % 60);
  const cc = Math.floor((sec - Math.floor(sec)) * 100);
  return `${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}.${String(cc).padStart(2, '0')}`;
}

export function drawLetterboxHudAndSubtitles(ctx, st) {
  const f = st.f;
  // Fade HUD softly only during final S16 blackout (f2101..2112)
  const hudAlpha = f >= 2101 ? clamp(1.0 - (f - 2101) / 11.0, 0.0, 1.0) : 1.0;

  // 1. Pure #000000 Letterbox Matte Bars (top 0..138, bottom 942..1080)
  ctx.fillStyle = '#000000';
  ctx.fillRect(0, 0, CANVAS_W, MATTE_TOP);
  ctx.fillRect(0, MATTE_TOP + ACTIVE_H, CANVAS_W, CANVAS_H - (MATTE_TOP + ACTIVE_H));

  if (hudAlpha <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = hudAlpha;

  // Accent palette shifts organically with Two-Light dominance (Gold -> Violet -> Pure White-Gold at f1817!)
  const isPureWhite = st.whiteGoldBloom > 0.05;
  const goldAccent = isPureWhite ? '#FFF3D6' : '#F2B35B';
  const violetAccent = '#9B6BFF';
  const borderCol = st.goldVsVioletShare > 0.45 ? 'rgba(242, 179, 91, 0.30)' : 'rgba(155, 107, 255, 0.34)';

  // Crisp 1px architectural letterbox hairlines
  ctx.fillStyle = borderCol;
  ctx.fillRect(0, MATTE_TOP - 1, CANVAS_W, 1);
  ctx.fillRect(0, MATTE_TOP + ACTIVE_H, CANVAS_W, 1);

  // Subtle vertical section dividers in top matte
  ctx.fillStyle = 'rgba(237, 227, 207, 0.12)';
  for (const divX of [548, 1110, 1545]) {
    ctx.fillRect(divX, 24, 1, 90);
  }

  // ==========================================================================
  // TOP MATTE BLOCK 1 (X = 54..530): FILM TITLE, ACT/SHOT & TIMECODE
  // ==========================================================================
  ctx.textBaseline = 'alphabetic';
  ctx.textAlign = 'left';

  // Micro badge pill
  ctx.fillStyle = 'rgba(242, 179, 91, 0.14)';
  ctx.fillRect(54, 24, 92, 20);
  ctx.strokeStyle = 'rgba(242, 179, 91, 0.55)';
  ctx.lineWidth = 1;
  ctx.strokeRect(54.5, 24.5, 91, 19);
  ctx.fillStyle = goldAccent;
  ctx.font = '700 11px "Bahnschrift", "Segoe UI", sans-serif';
  ctx.fillText(`${st.shot.act} · ${st.shot.id}`, 64, 38);

  // Film title next to pill
  ctx.fillStyle = 'rgba(237, 227, 207, 0.60)';
  ctx.font = '600 12px "Bahnschrift", "Noto Sans KR", sans-serif';
  ctx.fillText('THE LAST LIGHT  //  마지막 볕', 158, 38);

  // Shot title (KR + EN)
  ctx.fillStyle = '#F2EBE0';
  ctx.font = '700 24px "Noto Sans KR", "Malgun Gothic", sans-serif';
  ctx.fillText(st.shot.titleKr, 54, 77);
  const krW = ctx.measureText(st.shot.titleKr).width;
  ctx.fillStyle = 'rgba(237, 227, 207, 0.50)';
  ctx.font = '600 15px "Bahnschrift", "Segoe UI", sans-serif';
  ctx.fillText(`  /  ${st.shot.titleEn}`, 54 + krW, 76);

  // Exact Timecode & Frame counter + mini 88s playhead bar
  ctx.fillStyle = '#EFE7D8';
  ctx.font = '600 13px "Consolas", monospace';
  ctx.fillText(`TC ${fmtTimecode(f)}   F${String(f).padStart(4, '0')}/${TOTAL_FRAMES}   24 FPS`, 54, 108);

  // Thin 88s master progress bar under Block 1
  ctx.fillStyle = 'rgba(255,255,255,0.10)';
  ctx.fillRect(54, 117, 466, 3);
  ctx.fillStyle = goldAccent;
  ctx.fillRect(54, 117, 466 * (f / TOTAL_FRAMES), 3);

  // ==========================================================================
  // TOP MATTE BLOCK 2 (X = 576..1086): SOLAR WORLD CLOCK + HORIZON GAUGE
  // ==========================================================================
  ctx.fillStyle = 'rgba(237, 227, 207, 0.52)';
  ctx.font = '700 11px "Bahnschrift", "Segoe UI", sans-serif';
  ctx.fillText('SOLAR WORLD CLOCK  ·  SUNSET COUNTDOWN', 576, 36);

  // Live countdown readout (m = 24.03 -> 0.00m or +4.6m TWILIGHT)
  const mStr = st.m >= 0 ? `T−${st.m.toFixed(2)} min` : `+${Math.abs(st.m).toFixed(2)} min`;
  ctx.fillStyle = st.m > 0.01 ? goldAccent : '#8DA4E0';
  ctx.font = '700 28px "Consolas", "Bahnschrift", monospace';
  ctx.fillText(mStr, 576, 74);

  // Solar Altitude, Kelvin & Ria Shadow Length exact telemetry!
  const altStr = st.m > 0 ? `${st.elevDeg.toFixed(2)}°` : 'BELOW RIDGE';
  const discPct = Math.round(st.discVis * 100);
  const shStr = st.m > 0 ? `${Math.min(99.9, st.riaShadowLen).toFixed(1)}m` : '—';
  ctx.fillStyle = '#DED5C6';
  ctx.font = '500 13px "Consolas", monospace';
  ctx.fillText(`ALT ${altStr}  ·  ${Math.round(st.kelvin)}K  ·  DISC ${discPct}%  ·  SHD ${shStr}`, 576, 106);

  // Miniature Architectural Horizon Sun-Altitude Gauge (X = 954..1084, Y = 26..108)
  const gx = 956, gy = 28, gw = 128, gh = 78;
  ctx.fillStyle = 'rgba(22, 18, 32, 0.85)';
  ctx.fillRect(gx, gy, gw, gh);
  ctx.strokeStyle = 'rgba(237, 227, 207, 0.22)';
  ctx.lineWidth = 1;
  ctx.strokeRect(gx + 0.5, gy + 0.5, gw - 1, gh - 1);

  // Ridge horizon line at 1.50 deg (y mapped from -0.5°..8.0°)
  const elevToY = (deg) => gy + gh - clamp((deg + 0.5) / 8.5, 0, 1) * gh;
  const ridgeY = elevToY(1.5);
  // Clip to gauge box to draw sun descending behind ridge!
  ctx.save();
  ctx.beginPath();
  ctx.rect(gx + 1, gy + 1, gw - 2, gh - 2);
  ctx.clip();

  // Sun disc in gauge
  const sunY = elevToY(st.elevDeg);
  const sunX = gx + gw * 0.5;
  const sunR = 10;
  if (st.m > -1.0) {
    const grad = ctx.createRadialGradient(sunX, sunY, 1, sunX, sunY, sunR * 2.4);
    grad.addColorStop(0, isPureWhite ? 'rgba(255,243,214,0.95)' : 'rgba(242,179,91,0.90)');
    grad.addColorStop(0.45, 'rgba(242,179,91,0.35)');
    grad.addColorStop(1, 'rgba(242,179,91,0.0)');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(sunX, sunY, sunR * 2.4, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#F5BC64';
    ctx.beginPath();
    ctx.arc(sunX, sunY, sunR, 0, Math.PI * 2);
    ctx.fill();
  }

  // Dark Western Ridge silhouette masking sun at exact 1.50°!
  ctx.fillStyle = '#181422';
  ctx.beginPath();
  ctx.moveTo(gx, gy + gh);
  ctx.lineTo(gx, ridgeY + 5);
  ctx.lineTo(gx + gw * 0.3, ridgeY + 2);
  ctx.lineTo(gx + gw * 0.5, ridgeY);
  ctx.lineTo(gx + gw * 0.72, ridgeY + 2);
  ctx.lineTo(gx + gw, ridgeY + 6);
  ctx.lineTo(gx + gw, gy + gh);
  ctx.closePath();
  ctx.fill();

  // 1.5° dashed reference line
  ctx.strokeStyle = 'rgba(242, 179, 91, 0.45)';
  ctx.setLineDash([3, 3]);
  ctx.beginPath();
  ctx.moveTo(gx, ridgeY);
  ctx.lineTo(gx + gw, ridgeY);
  ctx.stroke();
  ctx.setLineDash([]);
  ctx.restore();

  // ==========================================================================
  // TOP MATTE BLOCK 3 (X = 1136..1520): DAWNEDGE MONOTONIC CHARGE BAR
  // ==========================================================================
  ctx.fillStyle = 'rgba(237, 227, 207, 0.52)';
  ctx.font = '700 11px "Bahnschrift", "Segoe UI", sans-serif';
  ctx.fillText('DAWNEDGE SUNGLASS CHARGE', 1136, 36);

  const pct = (st.charge * 100).toFixed(1);
  ctx.fillStyle = isPureWhite ? '#FFF3D6' : (st.charge > 0.002 ? '#F2B35B' : '#8D8F94');
  ctx.font = '700 26px "Consolas", monospace';
  ctx.fillText(`${pct}%`, 1136, 72);

  // Status tag next to percentage
  let chargeStatus = 'UNCHARGED';
  let statusColor = '#8D8F94';
  if (st.shot.id === 'S16') {
    chargeStatus = 'DISCHARGED · CRACK RISING';
    statusColor = '#F2B35B';
  } else if (isPureWhite) {
    chargeStatus = 'MAX BLOOM · #FFF3D6';
    statusColor = '#FFF3D6';
  } else if (st.sunOcclusion > 0.6 && st.shot.id === 'S06') {
    chargeStatus = 'LOCKED · SUN OCCLUDED';
    statusColor = '#C87860';
  } else if (st.charge >= 0.75) {
    chargeStatus = 'OPTICAL RELAY SURGE';
    statusColor = '#FFD27A';
  } else if (st.charge > 0.001) {
    chargeStatus = 'ABSORBING SUNLIGHT';
    statusColor = '#E6B268';
  }
  ctx.fillStyle = statusColor;
  ctx.font = '700 11px "Bahnschrift", "Segoe UI", sans-serif';
  ctx.fillText(chargeStatus, 1236, 68);

  // Sleek tapered sword-blade progress meter (X = 1136..1516, Y = 88..104)
  const bx = 1136, by = 88, bw = 380, bh = 16;
  ctx.fillStyle = 'rgba(141, 143, 148, 0.22)';
  ctx.beginPath();
  ctx.moveTo(bx, by + 3);
  ctx.lineTo(bx + bw - 14, by + 3);
  ctx.lineTo(bx + bw, by + bh / 2);
  ctx.lineTo(bx + bw - 14, by + bh - 3);
  ctx.lineTo(bx, by + bh - 3);
  ctx.closePath();
  ctx.fill();

  // Fill from TIP (right) toward HILT (left) — matching Dawnedge physics (§4.4)!
  if (st.charge > 0.001) {
    const fillW = Math.max(4, bw * st.charge);
    const fillX = bx + bw - fillW;
    const bGrad = ctx.createLinearGradient(fillX, by, bx + bw, by);
    if (isPureWhite) {
      bGrad.addColorStop(0, '#FFD27A');
      bGrad.addColorStop(0.5, '#FFF3D6');
      bGrad.addColorStop(1, '#FFF3D6');
    } else {
      bGrad.addColorStop(0, '#C88435');
      bGrad.addColorStop(0.65, '#F2B35B');
      bGrad.addColorStop(1, '#FFD27A');
    }
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(bx, by + 3);
    ctx.lineTo(bx + bw - 14, by + 3);
    ctx.lineTo(bx + bw, by + bh / 2);
    ctx.lineTo(bx + bw - 14, by + bh - 3);
    ctx.lineTo(bx, by + bh - 3);
    ctx.closePath();
    ctx.clip();
    ctx.fillStyle = bGrad;
    ctx.fillRect(fillX, by, fillW, bh);
    ctx.restore();
  }
  ctx.strokeStyle = 'rgba(237, 227, 207, 0.28)';
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(bx + 0.5, by + 3.5);
  ctx.lineTo(bx + bw - 14, by + 3.5);
  ctx.lineTo(bx + bw, by + bh / 2);
  ctx.lineTo(bx + bw - 14, by + bh - 3.5);
  ctx.lineTo(bx + 0.5, by + bh - 3.5);
  ctx.closePath();
  ctx.stroke();

  // Milestone ticks on blade bar (44%, 57%, 71%, 76%)
  ctx.fillStyle = 'rgba(237, 227, 207, 0.35)';
  for (const mk of [0.44, 0.57, 0.71, 0.76]) {
    const mx = bx + bw * (1.0 - mk);
    ctx.fillRect(mx, by + bh + 2, 1, 5);
  }

  // ==========================================================================
  // TOP MATTE BLOCK 4 (X = 1572..1866): 0.8 Hz LANTERN PULSE + TWO-LIGHT RATIO
  // ==========================================================================
  ctx.fillStyle = 'rgba(237, 227, 207, 0.52)';
  ctx.font = '700 11px "Bahnschrift", "Segoe UI", sans-serif';
  ctx.fillText('0.8 HZ LANTERN BREATH · TWO-LIGHT', 1572, 36);

  // Pulsing violet heartbeat orb + mini waveform
  const pulseOn = f >= 40;
  const pVal = pulseOn ? st.lanternPulse : 0.0;
  const orbX = 1586, orbY = 66;
  if (pulseOn) {
    const pGrad = ctx.createRadialGradient(orbX, orbY, 1, orbX, orbY, 14 + pVal * 8);
    pGrad.addColorStop(0, 'rgba(230, 214, 255, 0.95)');
    pGrad.addColorStop(0.45, 'rgba(138, 92, 255, 0.55)');
    pGrad.addColorStop(1, 'rgba(138, 92, 255, 0.0)');
    ctx.fillStyle = pGrad;
    ctx.beginPath();
    ctx.arc(orbX, orbY, 14 + pVal * 8, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.fillStyle = pulseOn ? '#D8C2FF' : '#3C3648';
  ctx.beginPath();
  ctx.arc(orbX, orbY, 4.5 + pVal * 2.0, 0, Math.PI * 2);
  ctx.fill();

  // Live 0.8 Hz oscilloscope waveform (X = 1612..1864, Y = 50..82)
  ctx.strokeStyle = pulseOn ? violetAccent : 'rgba(155, 107, 255, 0.25)';
  ctx.lineWidth = 1.6;
  ctx.beginPath();
  const wx0 = 1612, ww = 252, wyMid = 66;
  for (let i = 0; i <= 48; i++) {
    const u = i / 48;
    const px = wx0 + u * ww;
    const phase = (st.t - (1 - u) * 3.0) * Math.PI * 2 * 0.8;
    const amp = pulseOn ? (f >= 1921 ? (Math.sin(phase * 3.7) * 11) : Math.sin(phase) * 11) : 0.5;
    const py = wyMid - amp;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.stroke();

  // Dual-Light Balance Bar (GOLD sunlight vs VIOLET firelight, exact 1:1 at m=2.6!)
  const ly = 96, lw = 292;
  const goldW = lw * clamp(st.goldVsVioletShare, 0.02, 0.98);
  ctx.fillStyle = '#E6A64E';
  ctx.fillRect(1572, ly, goldW, 6);
  ctx.fillStyle = '#8A5CFF';
  ctx.fillRect(1572 + goldW, ly, lw - goldW, 6);
  // Center 1:1 tick
  ctx.fillStyle = '#EDE3CF';
  ctx.fillRect(1572 + lw * 0.5, ly - 3, 1.5, 12);

  ctx.fillStyle = '#C9BFA8';
  ctx.font = '600 10px "Consolas", monospace';
  ctx.fillText(`GOLD ${Math.round(st.goldVsVioletShare * 100)}%`, 1572, 117);
  ctx.textAlign = 'right';
  ctx.fillText(`VIOLET ${100 - Math.round(st.goldVsVioletShare * 100)}%`, 1864, 117);

  // ==========================================================================
  // BOTTOM MATTE (Y = 942..1080): RAZOR-SHARP KOREAN + ENGLISH SUBTITLES (§10)
  // ==========================================================================
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  if (st.subtitle && st.subAlpha > 0.02) {
    ctx.save();
    ctx.globalAlpha = hudAlpha * st.subAlpha;
    const sub = st.subtitle;
    const isSeluan = sub.speakerEn === 'SELUAN';
    const speakerCol = isSeluan ? '#B48CFF' : '#F2B35B';

    // Speaker tag + Korean primary dialogue line
    const krLine = sub.kr;
    ctx.font = '700 32px "Noto Sans KR", "Malgun Gothic", sans-serif';
    const textW = ctx.measureText(krLine).width;

    // Subtle speaker accent tag to the left of Korean line
    ctx.font = '700 13px "Noto Sans KR", "Bahnschrift", sans-serif';
    const tagText = sub.speakerKr;
    const tagW = ctx.measureText(tagText).width + 18;
    const tagX = CANVAS_W * 0.5 - textW * 0.5 - tagW - 14;
    ctx.fillStyle = isSeluan ? 'rgba(138, 92, 255, 0.22)' : 'rgba(242, 179, 91, 0.18)';
    ctx.fillRect(tagX, 974, tagW, 24);
    ctx.strokeStyle = speakerCol;
    ctx.lineWidth = 1;
    ctx.strokeRect(tagX + 0.5, 974.5, tagW - 1, 23);
    ctx.fillStyle = speakerCol;
    ctx.fillText(tagText, tagX + tagW * 0.5, 986.5);

    // Crisp Korean line
    ctx.fillStyle = isSeluan ? '#EBE0FF' : '#FAF5EC';
    ctx.font = '700 32px "Noto Sans KR", "Malgun Gothic", sans-serif';
    ctx.fillText(krLine, CANVAS_W * 0.5, 988);

    // Crisp English translation line underneath
    ctx.fillStyle = isSeluan ? '#B8A8D8' : '#C9BFA8';
    ctx.font = '500 20px "Segoe UI", "Bahnschrift", sans-serif';
    ctx.fillText(sub.en, CANVAS_W * 0.5, 1034);
    ctx.restore();
  } else if (f === 1512) {
    // Iconic silent contact marker in bottom matte on EXACT f1512!
    ctx.fillStyle = 'rgba(242, 179, 91, 0.85)';
    ctx.font = '700 16px "Consolas", monospace';
    ctx.fillText('SHADOW CONTACT · X = 54.00 m · ALT 1.824° · M = 2.357 MIN', CANVAS_W * 0.5, 1010);
  } else if (f >= 1817 && f <= 1835) {
    ctx.fillStyle = 'rgba(255, 243, 214, 0.92)';
    ctx.font = '700 16px "Consolas", monospace';
    ctx.fillText('DAWNEDGE FULL CHARGE · 100.0% · PURE WHITE-GOLD BLOOM (#FFF3D6)', CANVAS_W * 0.5, 1010);
  } else if (f >= 1921 && f <= 1932) {
    ctx.fillStyle = 'rgba(255, 243, 214, 0.94)';
    ctx.font = '700 16px "Consolas", monospace';
    ctx.fillText('SUNSET · M = 0.00 MIN · IMPACT', CANVAS_W * 0.5, 1010);
  }

  // Subtle architectural track signature tucked safely inside bottom-right black matte
  ctx.textAlign = 'right';
  ctx.fillStyle = 'rgba(200, 190, 175, 0.36)';
  ctx.font = '600 11px "Consolas", monospace';
  ctx.fillText('V3 · WEBGL2 / GLSL PROCEDURAL CINEMA · 2.39:1', 1866, 1060);

  ctx.restore();
}
