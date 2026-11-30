#!/usr/bin/env node
// Baut aus videos.json + audio/*.json fertige Reels (1080x1920, 30 fps).
// Aufruf: node build.js [video-id ...]
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');

const ROOT = __dirname;
const TMP = process.env.REELS_TMP || path.join(ROOT, '.tmp');
const FPS = 30;
const AUDIO_DELAY = 0.08;   // Stimme setzt praktisch im ersten Bild ein
const TAIL = 0.85;          // Nachlauf nach dem letzten Wort
const OUTRO_GAP = 0.3;      // Pause zwischen Speichern-Aufruf und Abspann
const CROP = { w: 720, h: 414, x: 0, y: 428 };   // Platz-Ausschnitt im Quellvideo (720x1280)

const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'videos.json'), 'utf8'));
const only = process.argv.slice(2);
const ff = args => execFileSync('ffmpeg', ['-v', 'error', '-y', ...args], { stdio: ['ignore', 'inherit', 'inherit'] });

(async () => {
  const browser = await chromium.launch();
  for (const v of cfg.videos) {
    if (only.length && !only.includes(v.id)) continue;
    const audio = JSON.parse(fs.readFileSync(path.join(ROOT, 'audio', v.id + '.json'), 'utf8'));
    v.segments.forEach((s, i) => { s.start = i === 0 ? 0 : audio.segments[i].start + AUDIO_DELAY; });
    let total = audio.end + AUDIO_DELAY + TAIL;
    let outroAt = null;
    if (cfg.outro) {                      // gemeinsamer Abspann mit Website
      const o = JSON.parse(fs.readFileSync(path.join(ROOT, 'audio', 'outro.json'), 'utf8'));
      outroAt = audio.end + AUDIO_DELAY + OUTRO_GAP;
      v.outro = cfg.outro;
      v.segments.push({ outro: true, start: outroAt, src: v.segments[0].src });
      total = outroAt + o.end + TAIL;
    }
    v.segments.forEach((s, i) => { s.stop = i + 1 < v.segments.length ? v.segments[i + 1].start : total; });

    // 1) Quellbilder des Platzes
    const srcDir = path.join(TMP, v.id, 'src');
    const outDir = path.join(TMP, v.id, 'out');
    fs.rmSync(path.join(TMP, v.id), { recursive: true, force: true });
    fs.mkdirSync(srcDir, { recursive: true }); fs.mkdirSync(outDir, { recursive: true });
    const lo = Math.min(...v.segments.map(s => s.src[0])), hi = Math.max(...v.segments.map(s => s.src[1]));
    ff(['-ss', String(lo), '-t', String(hi - lo + 0.2), '-i', path.join(ROOT, v.source),
        '-vf', `fps=${FPS},crop=${CROP.w}:${CROP.h}:${CROP.x}:${CROP.y}`, '-q:v', '2', path.join(srcDir, 's_%05d.jpg')]);
    const have = fs.readdirSync(srcDir).length;

    // 2) Bild für Bild rendern
    const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
    await page.goto('file://' + path.join(ROOT, 'template.html'));
    await page.evaluate(x => window.setup(x), v);
    const frames = Math.round(total * FPS);
    for (let n = 0; n < frames; n++) {
      const t = n / FPS;
      const s = v.segments.find(x => t < x.stop) || v.segments[v.segments.length - 1];
      const srcT = s.src[0] + (t - s.start) / (s.stop - s.start) * (s.src[1] - s.src[0]);
      const idx = Math.min(have, Math.max(1, Math.round((srcT - lo) * FPS) + 1));
      const url = 'file://' + path.join(srcDir, 's_' + String(idx).padStart(5, '0') + '.jpg');
      await page.evaluate(([a, b]) => window.setTime(a, b), [t, url]);
      await page.screenshot({ path: path.join(outDir, 'f_' + String(n).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 95 });
    }
    await page.close();

    // 3) Video + Ton
    fs.mkdirSync(path.join(ROOT, 'out'), { recursive: true });
    const mp4 = path.join(ROOT, 'out', v.id + '.mp4');
    const inputs = ['-framerate', String(FPS), '-i', path.join(outDir, 'f_%05d.jpg'), '-i', path.join(ROOT, 'audio', v.id + '.mp3')];
    let mix = `[1:a]adelay=${Math.round(AUDIO_DELAY * 1000)}:all=1[m]`;
    if (outroAt !== null) {
      inputs.push('-i', path.join(ROOT, 'audio', 'outro.mp3'));
      mix = `[1:a]adelay=${Math.round(AUDIO_DELAY * 1000)}:all=1[a1];[2:a]adelay=${Math.round(outroAt * 1000)}:all=1[a2];[a1][a2]amix=inputs=2:normalize=0[m]`;
    }
    ff([...inputs,
        '-filter_complex', `${mix};[m]loudnorm=I=-15:TP=-1.5:LRA=11,apad[a]`,
        '-map', '0:v', '-map', '[a]', '-t', total.toFixed(3),
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', String(FPS),
        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', mp4]);
    ff(['-i', mp4, '-frames:v', '1', '-q:v', '2', path.join(ROOT, 'out', v.id + '_cover.jpg')]);
    console.log(v.id, total.toFixed(2) + ' s', frames + ' Bilder ->', path.relative(ROOT, mp4));
  }
  await browser.close();
})();
