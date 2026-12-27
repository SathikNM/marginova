// Makes the .mp4 files in /videos. Only needed after changing videos.mjs or video-source.js.
// Needs ffmpeg and: npm install playwright-core. Run: CHROME=/path/to/chrome node _build/render-videos.mjs [stills] [id]
import { chromium } from 'playwright-core';
import { spawn } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { videos } from './videos.mjs';
const here = new URL('./', import.meta.url), at = f => fileURLToPath(new URL(f, here)), FPS = 25;
const stills = process.argv.includes('stills'), only = process.argv.slice(2).filter(a => a !== 'stills');
const browser = await chromium.launch({ executablePath: process.env.CHROME });
const font = readFileSync(at('../assets/fonts/outfit.woff2')).toString('base64');
await Promise.all(videos.filter(v => v.scenes && (!only.length || only.includes(v.id))).map(async v => {
  const page = await browser.newPage();
  await page.setContent(`<style>@font-face{font-family:Outfit;src:url(data:font/woff2;base64,${font});font-weight:100 900}</style><canvas width="1920" height="1080"></canvas>`);
  await page.evaluate(() => Promise.all([400, 500, 600].map(w => document.fonts.load(w + ' 50px Outfit'))));
  await page.addScriptTag({ path: at('video-source.js') });
  const shot = async t => Buffer.from((await page.evaluate(([v, t]) => { frame(v, t); return document.querySelector('canvas').toDataURL('image/jpeg', .94); }, [v, t])).split(',')[1], 'base64');
  const total = v.scenes.reduce((a, s) => a + s[0], 0);
  if (stills) { let t = 0; for (const [i, s] of v.scenes.entries()) { t += s[0]; writeFileSync(`${process.env.OUT || '.'}/${v.id}-${i}.jpg`, await shot(t - .1)); } return; }
  writeFileSync(at(`../videos/${v.file}.jpg`), await shot(3));
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', FPS, '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-vf', 'scale=in_range=pc:out_range=tv', '-movflags', '+faststart', at(`../videos/${v.file}.mp4`)], { stdio: ['pipe', 'inherit', 'inherit'] });
  const end = new Promise(r => ff.on('close', r));
  for (let i = 0; i < total * FPS; i++) if (!ff.stdin.write(await shot(i / FPS))) await new Promise(r => ff.stdin.once('drain', r));
  ff.stdin.end(); await end; console.log(v.id, total + ' s');
}));
await browser.close();
