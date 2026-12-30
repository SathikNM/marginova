/* The Marginova robot on the home page: a live 3D scene drawn with three.js.
   It takes the gold piece of the logo and puts it in place, which finishes the profit bridge: 480 - 173 + 273 = 580.
   Build: see README, "The robot". */
import { AmbientLight, CanvasTexture, CapsuleGeometry, CylinderGeometry, DirectionalLight, ExtrudeGeometry, Group, LatheGeometry, Mesh, MeshBasicMaterial, MeshPhysicalMaterial, NeutralToneMapping, PCFShadowMap, PerspectiveCamera, PlaneGeometry, PMREMGenerator, PointLight, Scene, ShadowMaterial, Shape, SphereGeometry, SRGBColorSpace, TorusGeometry, Vector2, Vector3, WebGLRenderer } from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

const box = document.getElementById('robot'), say = document.getElementById('robot-say');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, saver = navigator.connection && navigator.connection.saveData;
const shoot = /[?&]poster/.test(location.search);
if (box && (shoot || !calm && !saver)) { const go = () => { try { start(); } catch (e) { box.classList.remove('live'); } }; document.fonts.load('600 88px Outfit').then(go, go); }

function start() {
  const canvas = document.createElement('canvas');
  const gl = new WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: shoot });
  gl.toneMapping = NeutralToneMapping; gl.toneMappingExposure = 0.86; gl.outputColorSpace = SRGBColorSpace;
  gl.shadowMap.enabled = true; gl.shadowMap.type = PCFShadowMap; gl.setClearColor(0, 0);
  const scene = new Scene(), cam = new PerspectiveCamera(26, 1, 1, 60);
  const pm = new PMREMGenerator(gl); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.42;
  scene.add(new AmbientLight(0xdfe8ff, 0.75));
  const sun = new DirectionalLight(0xffffff, 2.5); sun.position.set(-2.6, 8.5, 7); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); sun.shadow.radius = 7; sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03;
  Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -2, near: 1, far: 24 }); scene.add(sun);
  const rim = new DirectionalLight(0x8fb0ff, 1.4); rim.position.set(6, 4, -4); scene.add(rim);

  const paint = (color, o) => new MeshPhysicalMaterial({ color, roughness: 0.32, clearcoat: 0.7, clearcoatRoughness: 0.22, ...o });
  const WHITE = paint(0xf6f8ff), BLUE = paint(0x1b50d6), SKY = paint(0x5b8af0), NIGHT = paint(0x101b3f, { roughness: 0.18 }), GOLD = paint(0xf7b30c, { metalness: 0.25, roughness: 0.28 });
  const mesh = (g, m, p, to) => { const x = new Mesh(g, m); if (p) x.position.set(...p); x.castShadow = x.receiveShadow = true; if (to) to.add(x); return x; };
  const block = (w, h, d, r) => new RoundedBoxGeometry(w, h, d, 6, r);

  /* ---------- the logo as a profit bridge ---------- */
  const bridge = new Group(); bridge.position.set(-1.3, 0, -1.25); scene.add(bridge);
  const slab = (pts, m) => { const s = new Shape(); pts.forEach(([x, y], i) => s[i ? 'lineTo' : 'moveTo']((x - 100) / 38, (180 - y) / 38)); return mesh(new ExtrudeGeometry(s, { depth: 0.62, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.045, bevelOffset: -0.045, bevelSegments: 4 }), m, null, bridge); };
  const label = (text, x, y, color, to, size = 0.86) => {
    const c = document.createElement('canvas'); c.width = 256; c.height = 128; const g = c.getContext('2d'); g.font = '600 88px Outfit, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = color; g.fillText(text, 128, 68);
    const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; t.anisotropy = 4; const m = new Mesh(new PlaneGeometry(size, size / 2), new MeshBasicMaterial({ map: t, transparent: true, toneMapped: false, depthWrite: false })); m.position.set(x, y, 0.685); to.add(m); return m;
  };
  slab([[10, 36], [48, 36], [48, 180], [10, 180]], BLUE); label('480', -1.87, 3.42, '#fff', bridge);
  slab([[54, 36], [97, 88], [97, 146], [54, 94]], SKY); label('\u2212173', -0.62, 2.28, '#0E1B3D', bridge, 0.8);
  const gold = new Group(); bridge.add(gold); const goldMat = paint(0xf7b30c, { emissive: 0xf7b30c, emissiveIntensity: 0, metalness: 0.15, roughness: 0.3 });
  const gm = slab([[103, 88], [146, 6], [146, 82], [103, 146]], goldMat); gold.position.set(0.64, 2.63, 0.3); gm.position.set(-0.64, -2.63, -0.3); gold.add(gm); const gl1 = label('+273', 0.02, -0.02, '#0E1B3D', gold, 0.86); gl1.position.z = 0.385;
  const HOME = gold.position.clone(), rise = new Group(); bridge.add(rise);
  const last = slab([[152, 6], [190, 6], [190, 180], [152, 180]], BLUE); rise.add(last); const end = label('580', 1.87, 4.2, '#fff', bridge);
  const LOW = 307 / 580; /* what is left before the gold piece is in: 480 - 173 */
  const lowLabel = label('307', 1.87, 4.2, '#fff', bridge); lowLabel.material.opacity = 0;
  const glow = new PointLight(0xffc04a, 0, 7, 1.6); glow.position.set(-1, 2.6, 0.6); scene.add(glow);

  /* ---------- the robot ---------- */
  const bot = new Group(); bot.position.set(2.08, 0, 0.75); bot.rotation.y = -0.22; bot.scale.setScalar(1.13); scene.add(bot);
  const hips = new Group(); bot.add(hips);
  [-1, 1].forEach(s => { mesh(new CapsuleGeometry(0.15, 0.34, 6, 18), SKY, [s * 0.32, 0.5, 0], bot); mesh(block(0.44, 0.27, 0.66, 0.13), BLUE, [s * 0.33, 0.135, 0.09], bot); });
  const prof = [[0, 0], [0.3, 0.01], [0.52, 0.1], [0.66, 0.32], [0.7, 0.6], [0.64, 0.92], [0.5, 1.16], [0.3, 1.28], [0, 1.31]].map(p => new Vector2(...p));
  const torso = mesh(new LatheGeometry(smooth(prof), 48), WHITE, [0, 0.66, 0], hips); torso.scale.z = 0.86;
  mesh(new TorusGeometry(0.695, 0.05, 14, 60), BLUE, [0, 1.12, 0], hips).rotation.x = Math.PI / 2; hips.children[1].scale.y = 0.86;
  { /* the logo on the chest */
    const badge = new Group(); badge.position.set(0, 1.44, 0.565); badge.rotation.x = -0.24; hips.add(badge);
    [[[10, 36], [48, 36], [48, 180], [10, 180]], [[152, 6], [190, 6], [190, 180], [152, 180]], [[54, 36], [97, 88], [97, 146], [54, 94]], [[103, 88], [146, 6], [146, 82], [103, 146]]].forEach((pts, i) => { const s = new Shape(); pts.forEach(([x, y], k) => s[k ? 'lineTo' : 'moveTo']((x - 100) / 440, (93 - y) / 440)); const m = new Mesh(new ExtrudeGeometry(s, { depth: 0.05, bevelEnabled: false }), [BLUE, BLUE, SKY, GOLD][i]); badge.add(m); });
  }
  mesh(new CylinderGeometry(0.2, 0.24, 0.2, 28), SKY, [0, 1.99, 0], hips);
  const head = new Group(); head.position.set(0, 2.06, 0); hips.add(head);
  mesh(block(1.9, 1.42, 1.24, 0.44), WHITE, [0, 0.72, 0], head);
  mesh(block(1.52, 0.98, 0.2, 0.3), NIGHT, [0, 0.72, 0.56], head).geometry.scale(1, 1, 1);
  [-1, 1].forEach(s => { const e = mesh(new CylinderGeometry(0.29, 0.29, 0.18, 36), BLUE, [s * 1.0, 0.72, 0], head); e.rotation.z = Math.PI / 2; const r = mesh(new TorusGeometry(0.2, 0.045, 12, 36), GOLD, [s * 1.09, 0.72, 0], head); r.rotation.y = Math.PI / 2; });
  mesh(new CylinderGeometry(0.045, 0.06, 0.34, 14), SKY, [0, 1.56, 0], head);
  const bulbMat = paint(0xf0a412, { emissive: 0xffb400, emissiveIntensity: 0.25 }); mesh(new SphereGeometry(0.15, 28, 20), bulbMat, [0, 1.8, 0], head);
  /* the face: eyes that look, blink and smile, and turn into a chart while it works */
  const fc = document.createElement('canvas'); fc.width = 512; fc.height = 330; const fg = fc.getContext('2d'), ft = new CanvasTexture(fc); ft.colorSpace = SRGBColorSpace;
  const face = new Mesh(new PlaneGeometry(1.4, 0.9), new MeshBasicMaterial({ map: ft, transparent: true, toneMapped: false })); face.position.set(0, 0.72, 0.668); head.add(face);
  const pill = (x, y, w, h, r) => { fg.beginPath(); fg.roundRect(x - w / 2, y - h / 2, w, h, r); fg.fill(); };
  const drawFace = (mood, lx, ly, shut, work) => {
    fg.clearRect(0, 0, 512, 330); const cx = 256 + lx * 34, cy = 150 - ly * 22;
    if (work > 0) { const b = [0.42, 0.62, 0.5, 0.78, 1]; b.forEach((v, i) => { const k = Math.max(0, Math.min(1, work * 2.2 - i * 0.22)), h = 26 + 150 * v * k; fg.fillStyle = i === 4 ? '#FFC445' : '#9DBBFF'; pill(116 + i * 70, 246 - h / 2, 44, h, 12); }); }
    else {
      fg.fillStyle = fg.strokeStyle = '#8FD0FF'; fg.lineWidth = 24; fg.lineCap = 'round';
      [-1, 1].forEach(s => { if (mood === 'happy') { fg.beginPath(); fg.arc(cx + s * 98, cy + 24, 40, Math.PI * 1.08, Math.PI * 1.92); fg.stroke(); } else pill(cx + s * 98, cy, 62, Math.max(12, 92 * (1 - shut)), 31); });
      fg.lineWidth = 15; fg.beginPath(); fg.arc(cx, mood === 'happy' ? cy + 52 : cy + 58, mood === 'happy' ? 42 : 28, Math.PI * 0.14, Math.PI * 0.86); fg.stroke();
    }
    ft.needsUpdate = true;
  };
  const arm = s => {
    const sh = new Group(); sh.position.set(s * 0.66, 1.62, 0); hips.add(sh); mesh(new SphereGeometry(0.21, 28, 20), BLUE, [0, 0, 0], sh);
    mesh(new CapsuleGeometry(0.115, 0.42, 6, 18), WHITE, [0, -0.34, 0], sh); const el = new Group(); el.position.y = -0.66; sh.add(el); mesh(new SphereGeometry(0.135, 22, 16), SKY, [0, 0, 0], el);
    mesh(new CapsuleGeometry(0.115, 0.34, 6, 18), WHITE, [0, -0.3, 0], el); const hand = new Group(); hand.position.y = -0.66; el.add(hand); mesh(new SphereGeometry(0.2, 28, 20), BLUE, [0, 0, 0], hand).scale.set(1, 1.08, 0.8); mesh(new CapsuleGeometry(0.06, 0.12, 5, 12), BLUE, [-s * 0.16, 0.02, 0.09], hand).rotation.z = -s * 0.7;
    return { sh, el, hand };
  };
  const L = arm(-1), R = arm(1); /* L is on the viewer's left, next to the bridge */
  const floor = new Mesh(new PlaneGeometry(30, 30), new ShadowMaterial({ color: 0x1a3f99, opacity: 0.2 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  /* coins */
  const coins = new Group(); coins.position.set(3.42, 0, 0.1); scene.add(coins);
  const pile = [0, 1, 2, 3, 4].map(i => { const c = new Group(); mesh(new CylinderGeometry(0.33, 0.33, 0.13, 44), GOLD, [0, 0, 0], c); const r = mesh(new TorusGeometry(0.29, 0.035, 10, 44), GOLD, [0, 0.06, 0], c); r.rotation.x = Math.PI / 2; c.position.set(Math.sin(i * 2.1) * 0.04, 0.07 + i * 0.14, Math.cos(i * 1.7) * 0.04); coins.add(c); return c; });

  /* ---------- what happens, in 13 seconds ---------- */
  const LINES = ['Hi! I am your finance robot.', 'Costs took 173 of the profit.', 'This piece wins back 273.', 'Now the profit is 580.'];
  const T = 13, ease = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }, span = (t, a, b) => ease((t - a) / (b - a)), mix = (a, b, k) => a + (b - a) * k;
  let line = -1, look = new Vector2(), aim = new Vector2(), told = 0, hop = -9; const hold = new Vector3(), v = new Vector3();
  const speak = i => { if (i === line || !say) return; line = i; say.classList.remove('pop'); void say.offsetWidth; say.textContent = LINES[i]; say.classList.add('pop'); };
  const pose = (t, now) => {
    const wave = span(t, 0.2, 0.8) * (1 - span(t, 2.6, 3.1)), lift = span(t, 4.8, 5.6) * (1 - span(t, 8.1, 8.9)), put = span(t, 6.6, 7.6) * (1 - span(t, 12.2, 13)), joy = span(t, 7.7, 8.1) * (1 - span(t, 11.4, 11.9)), point = span(t, 3, 3.5) * (1 - span(t, 4.6, 5.0));
    const near = 1 - span(t, 7.7, 8.6), breathe = Math.sin(now * 2.1) * 0.018, jump = Math.max(0, Math.sin((now - hop) * 5.5)) * (now - hop < 1.142 ? 0.32 : 0) + joy * Math.abs(Math.sin((t - 7.7) * 4.2)) * 0.09 * (1 - span(t, 9.4, 10));
    bot.position.y = jump; hips.position.y = breathe; hips.rotation.z = Math.sin(now * 1.3) * 0.012 + joy * Math.sin(t * 4.2) * 0.03;
    aim.lerp(look, 0.07); const watch = Math.max(point, lift) * 0.75;
    head.rotation.y = mix(aim.x * 0.5, -0.62, watch); head.rotation.x = mix(-aim.y * 0.26, lift > point ? -0.2 : -0.04, watch); head.rotation.z = joy * Math.sin(t * 4.2) * 0.07 + wave * 0.08;
    /* arm by the bridge */
    L.sh.rotation.z = mix(mix(-0.2, -1.5, point), -2.45, lift); L.sh.rotation.x = mix(0.05, -0.25, lift); L.el.rotation.z = mix(mix(-0.18, -0.1, point), 0.25, lift) + joy * (1 - lift) * -0.2;
    /* waving arm */
    const up = Math.max(wave, joy * 0.95); R.sh.rotation.z = mix(0.2, 2.35, up); R.el.rotation.z = mix(0.18, 0.82 + Math.sin(t * 8.4) * 0.32, up); R.sh.rotation.x = -0.12 * up; R.sh.rotation.y = -1.15 * Math.sin(Math.PI * up); /* swings up in front, so the hand stays in the picture */
    /* the gold piece: floats by the raised hand, then goes home */
    L.hand.getWorldPosition(hold); bridge.worldToLocal(hold); v.set(HOME.x + 0.42, HOME.y + 0.42, HOME.z + 1.0); v.y += Math.sin(now * 1.7) * 0.07; v.lerp(hold.add(new Vector3(-0.3, 0.62, 0.1)), lift * 0.35 * (1 - put));
    gold.position.lerpVectors(v, HOME, put); gold.rotation.set(0, mix(Math.sin(now * 0.9) * 0.3 - 0.25, 0, put), mix(-0.3, 0, put)); gold.scale.setScalar(mix(0.82, 1, put));
    const flash = Math.exp(-Math.pow((t - 7.75) * 1.5, 2)); goldMat.emissiveIntensity = 0.06 + flash * 0.75 + joy * 0.16; glow.intensity = flash * 26 + joy * 6; bulbMat.emissiveIntensity = 0.25 + joy * 0.9 + Math.max(0, Math.sin(now * 3)) * 0.2;
    const full = put * span(t, 7.3, 8.3) * (1 - span(t, 12, 12.9)); rise.scale.y = mix(LOW, 1, full); end.position.y = lowLabel.position.y = 4.579 * mix(LOW, 1, full) - 0.38; end.material.opacity = full > 0.55 ? 1 : 0; lowLabel.material.opacity = full > 0.55 ? 0 : 1;
    pile.forEach((c, i) => { const k = i < 2 ? 1 : span(t, 8 + i * 0.22, 8.4 + i * 0.22) * (1 - span(t, 12.2, 12.7)); c.visible = k > 0.01; c.position.y = 0.07 + i * 0.14 + (1 - k) * 1.6; c.scale.setScalar(Math.min(1, k * 3)); });
    const b = now % 3.7, shut = b < 0.16 ? Math.sin(b / 0.16 * Math.PI) : 0; drawFace(joy > 0.3 || wave > 0.6 ? 'happy' : 'calm', mix(aim.x, -0.8, watch), aim.y, shut, point > 0.1 || lift < 0.1 && t > 3 && t < 4.9 ? span(t, 3.1, 4.6) : 0);
    speak(t < 3 ? 0 : t < 5.4 ? 1 : t < 7.7 ? 2 : 3);
  };

  /* ---------- camera, size, input, loop ---------- */
  const view = (now) => { cam.position.set(1.42 + aim.x * 0.25, 3.1 + aim.y * 0.2, 14.7); cam.lookAt(0.3, 2.56, 0); };
  const size = () => { const w = box.clientWidth, h = box.clientHeight; if (!w) return; gl.setPixelRatio(Math.min(shoot ? 2 : innerWidth < 760 ? 1.75 : 2, devicePixelRatio || 1)); gl.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); };
  let raf = 0, seen = true, rest = false, prev = 0, clock = 0, off = 0;
  const frame = ms => { raf = 0; if (!seen || rest || document.hidden) { prev = 0; return; } const s = ms / 1000; clock += prev ? Math.min(0.05, s - prev) : 0; prev = s; pose((clock + off) % T, clock); view(clock); gl.render(scene, cam); raf = requestAnimationFrame(frame); };
  const wake = () => { if (!raf) raf = requestAnimationFrame(frame); };
  const begin = () => {
    size(); if (shoot) { const at = +new URLSearchParams(location.search).get('poster') || 9.2; for (let i = 0; i < 2; i++) pose(at, 1); view(); gl.render(scene, cam); box.prepend(canvas); box.classList.add('live'); window.robotReady = true;
      window.robotAt = (t, now, c) => { pose(t, now); view(); if (c) { cam.position.set(c[0], c[1], c[2]); cam.lookAt(c[3], c[4], 0); } gl.render(scene, cam); }; window.robotSize = size; return; } /* for stills and films */
    pose(0, 0); view(); gl.render(scene, cam); box.prepend(canvas); requestAnimationFrame(() => box.classList.add('live')); wake();
    addEventListener('resize', size); document.addEventListener('visibilitychange', wake); new IntersectionObserver(e => { seen = e[0].isIntersecting; if (seen) wake(); }).observe(box);
    addEventListener('pointermove', e => { if (e.pointerType === 'touch') return; const r = box.getBoundingClientRect(); look.set(Math.max(-1, Math.min(1, (e.clientX - r.left - r.width * 0.68) / 520)), Math.max(-1, Math.min(1, (r.top + r.height * 0.42 - e.clientY) / 380))); }, { passive: true });
    box.addEventListener('click', () => { hop = clock; const t = (clock + off) % T; off += (t < 4.8 ? 4.8 : t < 7.7 ? 7.7 : 13) - t; });
    document.querySelectorAll('[data-films]').forEach(b => b.addEventListener('click', () => setTimeout(() => { rest = b.getAttribute('aria-pressed') === 'true'; wake(); })));
    canvas.addEventListener('webglcontextlost', () => box.classList.remove('live'));
  };
  begin();
}
function smooth(p) { const out = []; for (let i = 0; i < p.length - 1; i++) { const a = p[Math.max(0, i - 1)], b = p[i], c = p[i + 1], d = p[Math.min(p.length - 1, i + 2)]; for (let k = 0; k < 8; k++) { const t = k / 8, t2 = t * t, t3 = t2 * t, f = q => Math.max(0, 0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t2 + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t3)); out.push(new Vector2(f('x'), f('y'))); } } out.push(p[p.length - 1]); return out; }
