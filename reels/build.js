#!/usr/bin/env node
// Baut aus videos.json + audio/*.json fertige Reels (1080x1920, 30 fps).
// Aufbau: Übung mit Schritten -> Pinsel-Transition -> Karte "Mehr auf der Seite" -> Logo-Outro.
// Aufruf: node build.js [video-id ...]
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');

const ROOT = __dirname;
const TMP = process.env.REELS_TMP || path.join(ROOT, '.tmp');
const FPS = 30;
const AUDIO_DELAY = 0.08;   // Stimme setzt praktisch im ersten Bild ein
const TAIL = 0.85;          // Nachlauf, wenn kein Outro folgt
const CROP = { w: 720, h: 414, x: 0, y: 428 };   // Platz-Ausschnitt im Quellvideo (720x1280)

const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'videos.json'), 'utf8'));
const only = process.argv.slice(2);
const ff = args => execFileSync('ffmpeg', ['-v', 'error', '-y', ...args], { stdio: ['ignore', 'inherit', 'inherit'] });
const readJson = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
const pad = n => String(n).padStart(5, '0');
const fileUrl = f => 'file://' + f;

(async () => {
  const browser = await chromium.launch();

  // Gemeinsame Bausteine: Pinsel-Transition und Logo-Outro
  const ink = cfg.transition ? fs.readdirSync(path.join(ROOT, cfg.transition)).filter(f => f.endsWith('.png')).sort().map(f => path.join(ROOT, cfg.transition, f)) : [];
  let outroDur = 0, outroDir = null;
  if (cfg.outro_clip) {
    outroDir = path.join(TMP, '_outro');
    fs.rmSync(outroDir, { recursive: true, force: true }); fs.mkdirSync(outroDir, { recursive: true });
    ff(['-i', path.join(ROOT, cfg.outro_clip), '-vf', `fps=${FPS},scale=1080:1920:flags=lanczos`, '-q:v', '2', path.join(outroDir, 'o_%05d.jpg')]);
    outroDur = fs.readdirSync(outroDir).length / FPS;
  }

  for (const v of cfg.videos) {
    if (only.length && !only.includes(v.id)) continue;
    const audio = readJson(`audio/${v.id}.json`);
    const keep = v.segments.map((s, i) => i).filter(i => cfg.save_prompt !== false || !v.segments[i].cta);
    v.segments = keep.map(i => ({ ...v.segments[i], start: i === 0 ? 0 : audio.segments[i].start + AUDIO_DELAY }));
    const voiceEnd = audio.segments[keep[keep.length - 1]].end;      // letztes gesprochenes Wort der Übung
    let end = voiceEnd + AUDIO_DELAY + TAIL;
    let teaserVoiceAt = null, teaserCut = null, outroAt = null;

    if (cfg.teaser) {
      const tv = readJson('audio/teaser.json');
      const at = voiceEnd + AUDIO_DELAY + 0.4;                       // hier deckt der Pinsel ganz
      teaserVoiceAt = at + 0.12;
      const timeOf = word => teaserVoiceAt + tv.char_starts[Math.max(0, tv.text.indexOf(word))];
      v.teaser = { ...cfg.teaser, at,
        bullets: cfg.teaser.bullets.map(b => ({ ...b, time: timeOf(b.at) })),
        footerTime: timeOf('alles auf') };
      teaserCut = (tv.voice_end || tv.end) + 0.05;                // dahinter kommt nur noch Atmen
      end = teaserVoiceAt + teaserCut + 0.3;
    }
    if (outroDir) { outroAt = end; end += outroDur; }
    const total = end;
    const mainEnd = v.teaser ? v.teaser.at : total;
    v.segments.forEach((s, i) => { s.stop = i + 1 < v.segments.length ? v.segments[i + 1].start : mainEnd; });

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
    await page.goto(fileUrl(path.join(ROOT, 'template.html')));
    await page.evaluate(x => window.setup(x), v);
    const frames = Math.round(total * FPS);
    const flipAt = v.teaser ? Math.round(v.teaser.at * FPS) : -1;    // Bild, ab dem der Pinsel wieder aufgeht
    for (let n = 0; n < frames; n++) {
      const t = n / FPS;
      const urls = { pitch: null, ink: null, flip: false, full: null };
      if (outroAt !== null && t >= outroAt - 1e-6) {
        const k = Math.min(Math.round(outroDur * FPS), Math.round((t - outroAt) * FPS) + 1);
        urls.full = fileUrl(path.join(outroDir, 'o_' + pad(k) + '.jpg'));
      } else {
        const s = v.segments.find(x => t < x.stop) || v.segments[v.segments.length - 1];
        const srcT = s.src[0] + (Math.min(t, s.stop) - s.start) / (s.stop - s.start) * (s.src[1] - s.src[0]);
        const idx = Math.min(have, Math.max(1, Math.round((srcT - lo) * FPS) + 1));
        urls.pitch = fileUrl(path.join(srcDir, 's_' + pad(idx) + '.jpg'));
        if (ink.length && flipAt >= 0) {
          const d = n - flipAt;                                       // <0: deckt zu, >=0: geht gespiegelt wieder auf
          if (d < 0 && d >= -ink.length) urls.ink = fileUrl(ink[ink.length + d]);
          else if (d >= 0 && d < ink.length) { urls.ink = fileUrl(ink[ink.length - 1 - d]); urls.flip = true; }
        }
      }
      await page.evaluate(([a, b]) => window.setTime(a, b), [t, urls]);
      await page.screenshot({ path: path.join(outDir, 'f_' + pad(n) + '.jpg'), type: 'jpeg', quality: 95 });
    }
    await page.close();

    // 3) Video + Ton (Übung, Karte, Outro)
    fs.mkdirSync(path.join(ROOT, 'out'), { recursive: true });
    const mp4 = path.join(ROOT, 'out', v.id + '.mp4');
    const ms = x => Math.round(x * 1000);
    const inputs = ['-framerate', String(FPS), '-i', path.join(outDir, 'f_%05d.jpg'), '-i', path.join(ROOT, 'audio', v.id + '.mp3')];
    const cut = voiceEnd + 0.12;
    const chains = [`[1:a]atrim=0:${cut.toFixed(3)},afade=t=out:st=${(cut - 0.08).toFixed(3)}:d=0.08,adelay=${ms(AUDIO_DELAY)}:all=1,loudnorm=I=-15:TP=-1.5:LRA=11[v1]`];
    const mixIn = ['[v1]'];
    if (teaserVoiceAt !== null) {
      inputs.push('-i', path.join(ROOT, 'audio', 'teaser.mp3'));
      chains.push(`[${inputs.filter(x => x === '-i').length - 1}:a]atrim=0:${teaserCut.toFixed(3)},afade=t=out:st=${(teaserCut - 0.07).toFixed(3)}:d=0.07,loudnorm=I=-15:TP=-1.5:LRA=11,adelay=${ms(teaserVoiceAt)}:all=1[v2]`);
      mixIn.push('[v2]');
    }
    if (outroAt !== null) {
      inputs.push('-i', path.join(ROOT, cfg.outro_clip));
      chains.push(`[${inputs.filter(x => x === '-i').length - 1}:a]adelay=${ms(outroAt)}:all=1[v3]`);
      mixIn.push('[v3]');
    }
    let voices = `${mixIn.join('')}amix=inputs=${mixIn.length}:normalize=0`;
    if (cfg.music) {                                               // Musikbett, weicht der Stimme aus
      inputs.push('-stream_loop', '-1', '-i', path.join(ROOT, cfg.music.file));
      const mi = inputs.filter(x => x === '-i').length - 1;
      chains.push(`${voices},asplit=2[vox][key]`);
      chains.push(`[${mi}:a]atrim=0:${total.toFixed(3)},volume=${cfg.music.volume},afade=t=in:d=0.15,afade=t=out:st=${(total - 0.7).toFixed(3)}:d=0.7[m0]`);
      chains.push(`[m0][key]sidechaincompress=threshold=0.04:ratio=3.5:attack=20:release=400[md]`);
      voices = `[vox][md]amix=inputs=2:normalize=0`;
    }
    chains.push(`${voices},alimiter=limit=0.84:level=0,apad[a]`);
    ff([...inputs, '-filter_complex', chains.join(';'),
        '-map', '0:v', '-map', '[a]', '-t', total.toFixed(3),
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', String(FPS),
        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', mp4]);
    ff(['-i', mp4, '-frames:v', '1', '-q:v', '2', path.join(ROOT, 'out', v.id + '_cover.jpg')]);
    console.log(v.id, total.toFixed(2) + ' s', frames + ' Bilder,', 'Karte ab', v.teaser ? v.teaser.at.toFixed(2) : '-', 'Outro ab', outroAt === null ? '-' : outroAt.toFixed(2), '->', path.relative(ROOT, mp4));
  }
  await browser.close();
})();
