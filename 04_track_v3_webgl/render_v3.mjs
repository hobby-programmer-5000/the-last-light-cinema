// ============================================================================
// render_v3.mjs — High-Speed 2-Worker RTX 2070 Headless Chromium Renderer (V3)
// Eliminates Windows loopback POST stall via direct PNG image2pipe + --headless=new
//   --preview   : 16 shot stills + 3 critical frames + 4x4 sheet + L2 seek check
//   --final     : 2 parallel GPU tabs (S01-S08 f1..1056 & S09-S16 f1057..2112),
//                 exact keyframe cut seam -> lossless concat -> mux master M4A!
//   --mux-only  : Re-mux existing V3_video_only_1080p.mp4 with master M4A
// ============================================================================
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { chromium } from 'playwright-core';
import { SHOTS, TOTAL_FRAMES, FPS } from './clock.js';

const TRACK_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')));
const PROJECT_ROOT = path.resolve(TRACK_DIR, '..');
const AUDIO_PATH = path.join(PROJECT_ROOT, '01_audio', 'the_last_light_master_audio.m4a');
const BRAIN_DIR = process.env.ARTIFACT_DIR || '';

const IS_MUX_ONLY = process.argv.includes('--mux-only');
const IS_PREVIEW = process.argv.includes('--preview') && !process.argv.includes('--final');

const WIDTH = 1920;
const HEIGHT = 1080;

const SHOT_STILLS = SHOTS.map((s) => ({ id: s.id, frame: s.previewF }));
const CRITICAL_STILLS = [
  { id: 'CRIT_f1512_contact', frame: 1512 },
  { id: 'CRIT_f1817_whitegold', frame: 1817 },
  { id: 'CRIT_f1921_impact', frame: 1921 },
];

const CHROME_CANDIDATES = [
  process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
].filter(Boolean);
const executablePath = CHROME_CANDIDATES.find((p) => fs.existsSync(p));
if (!executablePath && !IS_MUX_ONLY) {
  throw new Error('No Chrome/Edge binary found. Set CHROME_PATH.');
}

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.png': 'image/png',
};

function startServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const urlPath = (req.url || '/').split('?')[0];
      const rel = urlPath === '/' ? 'index.html' : urlPath.replace(/^\/+/, '');
      const full = path.join(TRACK_DIR, rel);
      if (!fs.existsSync(full) || fs.statSync(full).isDirectory()) {
        res.writeHead(404);
        res.end(`Not found: ${rel}`);
        return;
      }
      const ext = path.extname(full).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      fs.createReadStream(full).pipe(res);
    });
    server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port }));
  });
}

function build4x4ContactSheet(stillPaths, outSheetPath) {
  const inputs = stillPaths.flatMap((p) => ['-i', p]);
  const filters = [];
  const layouts = [];
  for (let i = 0; i < 16; i++) {
    filters.push(`[${i}:v]scale=480:270:flags=lanczos[v${i}]`);
    layouts.push(`${(i % 4) * 480}_${Math.floor(i / 4) * 270}`);
  }
  const stackInputs = Array.from({ length: 16 }, (_, i) => `[v${i}]`).join('');
  filters.push(`${stackInputs}xstack=inputs=16:layout=${layouts.join('|')}[out]`);
  const res = spawnSync('ffmpeg', ['-y', ...inputs, '-filter_complex', filters.join(';'), '-map', '[out]', outSheetPath], { encoding: 'utf-8' });
  if (res.status !== 0) throw new Error(`FFmpeg 4x4 contact sheet failed: ${res.stderr?.slice(-500)}`);
}

function build1x3Strip(stillPaths, outStripPath) {
  const inputs = stillPaths.flatMap((p) => ['-i', p]);
  const filters = [
    `[0:v]scale=640:360:flags=lanczos[v0]`,
    `[1:v]scale=640:360:flags=lanczos[v1]`,
    `[2:v]scale=640:360:flags=lanczos[v2]`,
    `[v0][v1][v2]hstack=inputs=3[out]`,
  ];
  const res = spawnSync('ffmpeg', ['-y', ...inputs, '-filter_complex', filters.join(';'), '-map', '[out]', outStripPath], { encoding: 'utf-8' });
  if (res.status !== 0) throw new Error(`FFmpeg 1x3 strip failed: ${res.stderr?.slice(-500)}`);
}

function muxAudioIfReady(videoOnlyPath, finalMp4Path) {
  if (fs.existsSync(AUDIO_PATH)) {
    const mux = spawnSync(
      'ffmpeg',
      [
        '-y',
        '-i', videoOnlyPath,
        '-i', AUDIO_PATH,
        '-c:v', 'copy',
        '-c:a', 'copy',
        '-map', '0:v:0',
        '-map', '1:a:0',
        '-movflags', '+faststart',
        '-shortest',
        finalMp4Path,
      ],
      { encoding: 'utf-8' }
    );
    if (mux.status !== 0) throw new Error(`FFmpeg audio mux failed: ${mux.stderr?.slice(-500)}`);
    console.log(`[V3 MUX] Muxed with master audio -> ${finalMp4Path}`);
    return true;
  }
  fs.copyFileSync(videoOnlyPath, finalMp4Path);
  console.log(`[V3 MUX] Master audio not yet present; copied video-only -> ${finalMp4Path}`);
  return false;
}

async function computeMeanAbsDiffRGB(page, b64A, b64B) {
  return page.evaluate(
    async ([a, b]) => {
      const loadImg = (src) =>
        new Promise((res, rej) => {
          const im = new Image();
          im.onload = () => res(im);
          im.onerror = rej;
          im.src = 'data:image/png;base64,' + src;
        });
      const [imA, imB] = await Promise.all([loadImg(a), loadImg(b)]);
      const cA = document.createElement('canvas'); cA.width = imA.width; cA.height = imA.height;
      const cB = document.createElement('canvas'); cB.width = imB.width; cB.height = imB.height;
      const ctxA = cA.getContext('2d'); ctxA.drawImage(imA, 0, 0);
      const ctxB = cB.getContext('2d'); ctxB.drawImage(imB, 0, 0);
      const dA = ctxA.getImageData(0, 0, imA.width, imA.height).data;
      const dB = ctxB.getImageData(0, 0, imB.width, imB.height).data;
      let sum = 0;
      const nPix = imA.width * imA.height;
      for (let i = 0; i < dA.length; i += 4) {
        sum += Math.abs(dA[i] - dB[i]) + Math.abs(dA[i + 1] - dB[i + 1]) + Math.abs(dA[i + 2] - dB[i + 2]);
      }
      return sum / (nPix * 3);
    },
    [b64A, b64B]
  );
}

async function openRenderPage(browser, port, errs) {
  const page = await browser.newPage({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
  page.on('console', (m) => {
    if (m.type() === 'error') {
      errs.consoleErrors.push(m.text());
      console.error('[CONSOLE ERROR]', m.text());
    }
  });
  page.on('pageerror', (e) => {
    errs.pageErrors.push(String(e));
    console.error('[PAGE ERROR]', e);
  });
  page.on('requestfailed', (r) => {
    errs.failedRequests.push(`${r.url()} -> ${r.failure()?.errorText}`);
    console.error('[REQ FAILED]', r.url(), r.failure()?.errorText);
  });
  await page.goto(`http://127.0.0.1:${port}/index.html?film=1`, { waitUntil: 'load' });
  await page.waitForFunction(() => typeof window.renderAtFrame === 'function', null, { timeout: 25000 });
  await page.evaluate(() => document.fonts.ready);
  return page;
}

async function renderRangeToMp4({ page, label, startF, endF, outMp4Path, stillsDir, shotPreviewSet, critSet, orderedShotPaths, orderedCritPaths, savedB64 }) {
  const t0 = Date.now();
  const count = endF - startF + 1;
  const ff = spawn(
    'ffmpeg',
    [
      '-y',
      '-f', 'image2pipe',
      '-vcodec', 'png',
      '-framerate', String(FPS),
      '-i', '-',
      '-c:v', 'libx264',
      '-profile:v', 'high',
      '-pix_fmt', 'yuv420p',
      '-crf', '15',
      '-preset', 'fast',
      '-g', '24',
      '-keyint_min', '24',
      '-sc_threshold', '0',
      '-r', String(FPS),
      '-video_track_timescale', '24000',
      outMp4Path,
    ],
    { stdio: ['pipe', 'ignore', 'pipe'] }
  );
  let ffErr = '';
  ff.stderr.on('data', (d) => { ffErr += d.toString(); });

  for (let f = startF; f <= endF; f++) {
    const b64 = await page.evaluate((fr) => {
      window.renderAtFrame(fr);
      return document.getElementById('outputCanvas').toDataURL('image/png').slice(22);
    }, f);
    const pngBuf = Buffer.from(b64, 'base64');

    if (shotPreviewSet.has(f)) {
      const info = shotPreviewSet.get(f);
      const fp = path.join(stillsDir, `${info.id}_f${String(f).padStart(4, '0')}.png`);
      fs.writeFileSync(fp, pngBuf);
      orderedShotPaths[info.idx] = fp;
      savedB64.set(f, b64);
    }
    if (critSet.has(f)) {
      const info = critSet.get(f);
      const fp = path.join(stillsDir, `${info.id}.png`);
      fs.writeFileSync(fp, pngBuf);
      orderedCritPaths[info.idx] = fp;
      savedB64.set(f, b64);
    }

    if (!ff.stdin.write(pngBuf)) {
      await new Promise((r) => ff.stdin.once('drain', r));
    }

    const done = f - startF + 1;
    if (done % 120 === 0 || f === endF) {
      const el = ((Date.now() - t0) / 1000).toFixed(1);
      const fps = (done / Math.max(0.1, (Date.now() - t0) / 1000)).toFixed(2);
      console.log(`  [${label}] ${done}/${count} (f${f}) | elapsed=${el}s | ${fps} fps`);
    }
  }

  ff.stdin.end();
  await new Promise((resolve, reject) => {
    ff.on('close', (code) => (code === 0 ? resolve() : reject(new Error(`ffmpeg ${label} exited ${code}: ${ffErr.slice(-500)}`))));
  });
}

async function run() {
  const videoOnlyPath = path.join(TRACK_DIR, 'V3_video_only_1080p.mp4');
  const finalMp4Path = path.join(TRACK_DIR, 'V3_code_webgl_graphic_cinema.mp4');

  if (IS_MUX_ONLY) {
    if (!fs.existsSync(videoOnlyPath)) throw new Error(`Missing ${videoOnlyPath}`);
    const ok = muxAudioIfReady(videoOnlyPath, finalMp4Path);
    if (!ok) process.exitCode = 2;
    return;
  }

  const { server, port } = await startServer();
  const mode = IS_PREVIEW ? 'preview' : 'final';

  const stillsDir = path.join(TRACK_DIR, `stills_${mode}`);
  fs.rmSync(stillsDir, { recursive: true, force: true });
  fs.mkdirSync(stillsDir, { recursive: true });

  const browser = await chromium.launch({
    executablePath,
    headless: true,
    args: [
      '--headless=new',
      '--use-gl=angle',
      '--use-angle=d3d11',
      '--enable-webgl',
      '--enable-gpu-rasterization',
      '--ignore-gpu-blocklist',
      '--no-sandbox',
    ],
  });

  const errs = { consoleErrors: [], pageErrors: [], failedRequests: [] };
  const t0 = Date.now();
  const savedB64 = new Map();

  if (IS_PREVIEW) {
    const page = await openRenderPage(browser, port, errs);
    console.log(`[V3 PREVIEW] Rendering 16 shot stills + 3 critical frames at ${WIDTH}x${HEIGHT}...`);
    const shotPaths = [];
    const telemetry = [];

    for (const s of SHOT_STILLS) {
      const tel = await page.evaluate((fr) => window.renderAtFrame(fr), s.frame);
      const b64 = await page.evaluate(() => document.getElementById('outputCanvas').toDataURL('image/png').slice(22));
      const fp = path.join(stillsDir, `${s.id}_f${String(s.frame).padStart(4, '0')}.png`);
      fs.writeFileSync(fp, Buffer.from(b64, 'base64'));
      shotPaths.push(fp);
      savedB64.set(s.frame, b64);
      telemetry.push(tel);
      console.log(`  [${s.id}] f${s.frame} | m=${tel.m} | alt=${tel.elevDeg}° | chg=${(tel.charge * 100).toFixed(1)}% | shd=${tel.riaShadowLen}m`);
    }

    const critPaths = [];
    for (const c of CRITICAL_STILLS) {
      const tel = await page.evaluate((fr) => window.renderAtFrame(fr), c.frame);
      const b64 = await page.evaluate(() => document.getElementById('outputCanvas').toDataURL('image/png').slice(22));
      const fp = path.join(stillsDir, `${c.id}.png`);
      fs.writeFileSync(fp, Buffer.from(b64, 'base64'));
      critPaths.push(fp);
      savedB64.set(c.frame, b64);
      console.log(`  [${c.id}] f${c.frame} | m=${tel.m} | alt=${tel.elevDeg}° | chg=${(tel.charge * 100).toFixed(1)}% | bloom=${tel.whiteGoldBloom}`);
    }

    const seekChecks = [];
    for (const fr of [2054, 1512, 446, 1817, 138]) {
      await page.evaluate((n) => window.renderAtFrame(n), fr);
      const b64 = await page.evaluate(() => document.getElementById('outputCanvas').toDataURL('image/png').slice(22));
      const mae = await computeMeanAbsDiffRGB(page, savedB64.get(fr), b64);
      seekChecks.push({ frame: fr, mae: Number(mae.toFixed(6)), pass: mae < 0.01 });
    }

    const sheetPath = path.join(TRACK_DIR, 'preview_contact_sheet_4x4.png');
    const critStripPath = path.join(TRACK_DIR, 'preview_critical_1x3.png');
    build4x4ContactSheet(shotPaths, sheetPath);
    build1x3Strip(critPaths, critStripPath);
    if (BRAIN_DIR && fs.existsSync(BRAIN_DIR)) {
      fs.copyFileSync(sheetPath, path.join(BRAIN_DIR, 'v3_preview_contact_sheet_4x4.png'));
      fs.copyFileSync(critStripPath, path.join(BRAIN_DIR, 'v3_preview_critical_1x3.png'));
    }

    const elapsed = Number(((Date.now() - t0) / 1000).toFixed(2));
    const report = { mode: 'preview', elapsedSec: elapsed, contactSheet: sheetPath, criticalStrip: critStripPath, runtime: errs, seekDeterminism: seekChecks, telemetry };
    fs.writeFileSync(path.join(TRACK_DIR, 'preview_report.json'), JSON.stringify(report, null, 2), 'utf-8');
    console.log(`[V3 PREVIEW DONE] ${elapsed}s | Errors=${errs.consoleErrors.length + errs.pageErrors.length + errs.failedRequests.length} | SeekAllPass=${seekChecks.every((x) => x.pass)}`);
  } else {
    // 2-WORKER PARALLEL FULL 2,112-FRAME FINAL RENDER (Exact S08/S09 Cut Split: 1..1056 & 1057..2112!)
    const [pageA, pageB] = await Promise.all([
      openRenderPage(browser, port, errs),
      openRenderPage(browser, port, errs),
    ]);

    const shotPreviewSet = new Map(SHOT_STILLS.map((s, idx) => [s.frame, { ...s, idx }]));
    const critSet = new Map(CRITICAL_STILLS.map((c, idx) => [c.frame, { ...c, idx }]));
    const orderedShotPaths = new Array(16);
    const orderedCritPaths = new Array(3);

    const partAPath = path.join(TRACK_DIR, 'v3_partA_S01_S08.mp4');
    const partBPath = path.join(TRACK_DIR, 'v3_partB_S09_S16.mp4');

    console.log(`[V3 FINAL] Launching 2 parallel RTX 2070 PNG-pipe workers (PartA: f1..1056, PartB: f1057..2112)...`);
    await Promise.all([
      renderRangeToMp4({ page: pageA, label: 'PartA S01-S08', startF: 1, endF: 1056, outMp4Path: partAPath, stillsDir, shotPreviewSet, critSet, orderedShotPaths, orderedCritPaths, savedB64 }),
      renderRangeToMp4({ page: pageB, label: 'PartB S09-S16', startF: 1057, endF: 2112, outMp4Path: partBPath, stillsDir, shotPreviewSet, critSet, orderedShotPaths, orderedCritPaths, savedB64 }),
    ]);

    // Lossless bitstream concatenation on exact keyframe cut boundary (1056 + 1056 = 2112f = 88.000s!)
    const concatListPath = path.join(TRACK_DIR, 'v3_concat.txt');
    fs.writeFileSync(concatListPath, `file '${partAPath.replace(/\\/g, '/')}'\nfile '${partBPath.replace(/\\/g, '/')}'\n`, 'utf-8');
    const cat = spawnSync(
      'ffmpeg',
      ['-y', '-f', 'concat', '-safe', '0', '-i', concatListPath, '-c', 'copy', '-movflags', '+faststart', videoOnlyPath],
      { encoding: 'utf-8' }
    );
    if (cat.status !== 0) throw new Error(`FFmpeg concat failed: ${cat.stderr?.slice(-500)}`);

    // L2 Out-of-Order Seek Determinism Verification on final render state
    const seekChecks = [];
    for (const fr of [2054, 1512, 446]) {
      const origB64 = savedB64.get(fr);
      await pageA.evaluate((n) => window.renderAtFrame(n), fr);
      const b64 = await pageA.evaluate(() => document.getElementById('outputCanvas').toDataURL('image/png').slice(22));
      const mae = await computeMeanAbsDiffRGB(pageA, origB64, b64);
      seekChecks.push({ frame: fr, mae: Number(mae.toFixed(6)), pass: mae < 0.01 });
    }

    const audioMuxed = muxAudioIfReady(videoOnlyPath, finalMp4Path);

    const sheetPath = path.join(TRACK_DIR, 'final_contact_sheet_4x4.png');
    const critStripPath = path.join(TRACK_DIR, 'final_critical_1x3.png');
    build4x4ContactSheet(orderedShotPaths, sheetPath);
    build1x3Strip(orderedCritPaths, critStripPath);
    if (BRAIN_DIR && fs.existsSync(BRAIN_DIR)) {
      fs.copyFileSync(sheetPath, path.join(BRAIN_DIR, 'v3_final_contact_sheet_4x4.png'));
      fs.copyFileSync(critStripPath, path.join(BRAIN_DIR, 'v3_final_critical_1x3.png'));
    }

    // Clean intermediate part files once videoOnlyPath & finalMp4Path exist cleanly
    fs.rmSync(partAPath, { force: true });
    fs.rmSync(partBPath, { force: true });
    fs.rmSync(concatListPath, { force: true });

    const elapsed = Number(((Date.now() - t0) / 1000).toFixed(2));
    const report = {
      mode: 'final',
      elapsedSec: elapsed,
      effectiveFps: Number((TOTAL_FRAMES / Math.max(0.1, elapsed)).toFixed(2)),
      totalFrames: TOTAL_FRAMES,
      fps: FPS,
      durationSec: TOTAL_FRAMES / FPS,
      outputMp4: finalMp4Path,
      videoOnlyMp4: videoOnlyPath,
      audioMuxed,
      contactSheet: sheetPath,
      criticalStrip: critStripPath,
      runtime: errs,
      seekDeterminism: seekChecks,
    };
    fs.writeFileSync(path.join(TRACK_DIR, 'final_report.json'), JSON.stringify(report, null, 2), 'utf-8');
    console.log(`[V3 FINAL DONE] ${elapsed}s (${report.effectiveFps} fps) | AudioMuxed=${audioMuxed} | Errors=${errs.consoleErrors.length + errs.pageErrors.length + errs.failedRequests.length} | SeekAllPass=${seekChecks.every((x) => x.pass)}`);
  }

  await browser.close();
  server.close();

  if (errs.consoleErrors.length + errs.pageErrors.length + errs.failedRequests.length > 0) {
    process.exitCode = 1;
  }
}

run().catch((err) => {
  console.error('[V3 FATAL]', err);
  process.exit(1);
});
