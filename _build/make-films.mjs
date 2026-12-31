// Puts the title on the three moving cards and saves the web versions.
// Needs ffmpeg and Chrome: CHROME=/path/to/chrome node _build/make-films.mjs
// The wordless masters are in _build/films. Draw them again with _build/scene-source/films2.py.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, rmSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { titled } from './thumbs.mjs';
const at = p => fileURLToPath(new URL(p, import.meta.url)), ff = a => execFileSync('ffmpeg', ['-v', 'error', '-y', ...a]);
mkdirSync(at('../assets/films'), { recursive: true });
const web = ['-c:v', 'libx264', '-preset', 'veryslow', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an'];
execFileSync('node', [at('make-thumbs.mjs'), '--words', 'offer-analyst', 'offer-project', 'offer-courses'], { stdio: 'inherit' });
for (const id of ['offer-analyst', 'offer-project', 'offer-courses']) {
  const scene = titled[id][0], words = at(`films/${id}.png`);
  if (!existsSync(at(`films/${scene}.mp4`))) { rmSync(words); continue; }
  ff(['-i', at(`films/${scene}.mp4`), '-i', words, '-filter_complex', '[1]scale=1280:720:flags=lanczos[w];[0][w]overlay', ...web, at(`../assets/films/${id}.mp4`)]);
  if (scene !== 'student') ff(['-i', at(`films/${scene}.mp4`), ...web, at(`../assets/films/${scene}.mp4`)]);
  rmSync(words);
}
