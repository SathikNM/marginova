// The sample report packs in the visitor's browser, part 1. Made by _build/packs/web.py from runtime.js and lib.py. Do not edit the copy in assets.
// This part works out the formulas of a pack and writes its pages as HTML. It sends nothing anywhere.
(function (root) {
"use strict";
// ---------- the Python that the packs use ----------
var changed = false, MK = "\u2061", OK = "\u2062";
const $l = o => o == null ? [] : Array.isArray(o) ? o : typeof o === "string" ? [...o] : o instanceof Dict ? [...o.m.values()].map(q => q[0]) : [...o];
class Dict { constructor(a) { this.m = new Map(); for (const [k, v] of a) this.m.set(JSON.stringify(k), [k, v]); } get(k, d) { const q = this.m.get(JSON.stringify(k)); return q ? q[1] : d === undefined ? null : d; } }
const $d = a => new Dict(a), $get = (o, k, d) => o.get(k, d), $set = (o, k, v) => { if (o instanceof Dict) o.m.set(JSON.stringify(k), [k, v]); else o[k < 0 ? o.length + k : k] = v; }, $items = o => [...o.m.values()];
const $b = v => v != null && v !== false && v !== 0 && v !== "" && !(Array.isArray(v) && !v.length);
const $or = (a, f) => $b(a) ? a : f(), $and = (a, f) => $b(a) ? f() : a;
const $a = (x, y) => Array.isArray(x) ? x.concat(y) : x + y;
const rep = (x, k) => { const o = []; for (let i = 0; i < k; i++) o.push(...x); return o; };
const $m = (x, y) => Array.isArray(x) ? rep(x, y) : Array.isArray(y) ? rep(y, x) : typeof x === "string" ? x.repeat(y) : typeof y === "string" ? y.repeat(x) : x * y;
const $mod = (a, b) => ((a % b) + b) % b;
const $in = (x, c) => c instanceof Dict ? c.m.has(JSON.stringify(x)) : typeof c === "string" ? c.includes(x) : $l(c).includes(x);
const $i = (o, k) => typeof k === "boolean" ? o[+k] : o == null ? undefined : o instanceof Dict ? o.get(k) : o instanceof Book ? o.val(k) : typeof k === "number" ? o[k < 0 ? o.length + k : k] : o[k];
const $s = (o, a, b, st) => { let q = (typeof o === "string" ? [...o] : o).slice(a == null ? undefined : a, b == null ? undefined : b); if (st === -1) q = q.reverse(); else if (st) q = q.filter((_, i) => i % st === 0); return typeof o === "string" ? q.join("") : q; };
const num = v => typeof v === "number" && !isNaN(v);
const best = (a, sgn, key, dflt) => { let o, k0; for (const q of a) { const k = key ? key(q) : q; if (k == null || k !== k) continue; if (o === undefined || (sgn > 0 ? cmp(k, k0) > 0 : cmp(k, k0) < 0)) { o = q; k0 = k; } } return o === undefined ? dflt === undefined ? a.length ? a[0] : 0 : dflt : o; };
const cmp = (a, b) => { if (Array.isArray(a)) { for (let i = 0; i < a.length; i++) { const c = cmp(a[i], b[i]); if (c) return c; } return 0; } if (a !== a) a = -Infinity; if (b !== b) b = -Infinity; return a < b ? -1 : a > b ? 1 : 0; };
const arr = a => a.length === 1 ? $l(a[0]) : a;
const $min = (...a) => best(arr(a), -1), $max = (...a) => best(arr(a), 1), $min_ = (o, ...a) => best(arr(a), -1, o.key, o.default), $max_ = (o, ...a) => best(arr(a), 1, o.key, o.default);
const $sorted = a => $sorted_({}, a), $sorted_ = (o, a) => { const k = o.key || (q => q), s = o.reverse ? -1 : 1; return [...$l(a)].sort((x, y) => s * cmp(k(x), k(y))); }, $sort = a => a.sort(cmp);
const $sum = (a, s) => $l(a).reduce((t, v) => t + (v === true ? 1 : v === false ? 0 : v), s || 0), $next = (a, d) => { a = $l(a); return a.length ? a[0] : d === undefined ? 0 : d; };
const $any = a => $l(a).some($b), $all = a => $l(a).every($b), $len = o => o instanceof Dict ? o.m.size : o.length, $abs = Math.abs, $list = a => [...$l(a)], $tuple = $list;
const $zip = (...a) => { a = a.map($l); return Array.from({ length: Math.min(...a.map(q => q.length)) }, (_, i) => a.map(q => q[i])); }, $enumerate = (a, s) => $l(a).map((q, i) => [i + (s || 0), q]), $reversed = a => [...$l(a)].reverse();
const $range = (a, b, st) => { if (b === undefined) { b = a; a = 0; } st = st || 1; const o = []; for (let i = a; st > 0 ? i < b : i > b; i += st) o.push(i); return o; };
const $isn = v => typeof v === "number", $int = v => Math.trunc(v) || 0, $float = Number;
const tie = (v, d) => Number.isInteger(v * 2 ** (d + 1)) && Math.abs(v * 10 ** d * 2 % 2) === 1;
const fix = (v, d) => { let s = Math.abs(v).toFixed(d); if (tie(v, d)) { const y = Math.floor(Math.abs(v) * 10 ** d); s = ((y % 2 ? y + 1 : y) / 10 ** d).toFixed(d); } return (v < 0 || Object.is(v, -0) ? "-" : "") + s; };
const $round = (v, d) => d < 0 ? $round(v * 10 ** d) * 10 ** -d : d ? Number(fix(v, d)) : tie(v, 0) ? 2 * Math.round(v / 2) : Math.round(v);
const $f = (v, s) => { if (typeof v !== "number") return $t(v); const m = /^(,?)\.?(\d*)([fd%]?)$/.exec(s), d = m[2] === "" ? 0 : +m[2]; if (!isFinite(v)) return "0"; let o = fix(m[3] === "%" ? v * 100 : v, d); if (m[1]) o = o.replace(/\B(?=(\d{3})+(?!\d))(?<!\.\d*)/g, ","); return o + (m[3] === "%" ? "%" : ""); };
const $t = v => v == null ? "" : typeof v === "string" ? v : typeof v === "number" ? isFinite(v) ? String(v) : "–" : v === true ? "True" : v === false ? "False" : String(v), $str = $t;
const $join = (s, a) => $l(a).map($t).join(s), $index = (o, x) => Math.max(0, $l(o).indexOf(x)), $count = (o, x) => typeof o === "string" ? o.split(x).length - 1 : o.filter(q => q === x).length;
const $replace = (s, a, b, k) => { s = $t(s); if (k === 1) { const i = s.indexOf(a); return i < 0 ? s : s.slice(0, i) + b + s.slice(i + a.length); } return s.split(a).join(b); }, $lstrip = (s, c) => { s = $t(s); while (s && (c ? c.includes(s[0]) : /\s/.test(s[0]))) s = s.slice(1); return s; };
const $starts = (s, a) => $t(s).startsWith(a), $lower = s => $t(s).toLowerCase(), $split = (s, c) => $t(s).split(c === undefined ? /\s+/ : c), $push = (a, v) => { a.push(v); };
const $tp = a => { a.tup = true; return a; };   // (first value, formula for the rest)
const str = v => $t(v), chr = k => String.fromCharCode(k);
// words: see tojs.py
const title = (s, o) => changed ? o : s, live = s => changed ? OK + s : s, $own = (v, o) => changed ? o : v, note_ = s => changed ? `<s class=smp>${s}</s>` : s, own = (v, o) => changed ? o === undefined ? "" : o : v;
const esc = s => $t(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
const tw = (s, fs) => $t(s).replace(/<[^>]+>|&[a-z]+;/g, "x").replace(/[\u2061\u2062]/g, "").length * fs * .56;

// ---------- formulas ----------
class Err { constructor(t) { this.t = t; } }
const DIV = new Err("#DIV/0!"), VAL = new Err("#VALUE!"), NUMB = new Err("#NUM!"), NA = new Err("#N/A");
const cache = new Map();
function parse(src) {
  if (cache.has(src)) return cache.get(src);
  const re = /\s*(?:("(?:[^"]|"")*")|((?:'[^']+'|[A-Za-z_][\w.]*)!)?(\$?[A-Z]{1,2}\$?\d+)(?::(\$?[A-Z]{1,2}\$?\d+))?(?![\w(])|([A-Z][A-Z0-9.]*)\(|(\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+)|(TRUE|FALSE)|(<=|>=|<>|[-+*\/^&=<>%(),]))/y, tk = []; let m; re.lastIndex = 1;
  while (re.lastIndex < src.length && (m = re.exec(src))) tk.push(m[1] ? ["s", m[1].slice(1, -1).replace(/""/g, '"')] : m[3] ? ["r", m[2] ? m[2].slice(0, -1).replace(/^'|'$/g, "") : null, m[3].replace(/\$/g, ""), m[4] ? m[4].replace(/\$/g, "") : null] : m[5] ? ["f", m[5]] : m[6] ? ["n", +m[6]] : m[7] ? ["b", m[7] === "TRUE"] : ["o", m[8]]);
  let i = 0; const op = c => tk[i] && tk[i][0] === "o" && tk[i][1] === c, eat = c => { if (!op(c)) throw Error("formula " + src + " at " + i); i++; };
  const bin = (next, ops) => () => { let a = next(); while (tk[i] && tk[i][0] === "o" && ops.includes(tk[i][1])) { const o = tk[i++][1]; a = ["2", o, a, next()]; } return a; };
  const atom = () => { const t = tk[i++]; if (!t) throw Error("formula " + src); if (t[0] === "f") { const a = []; if (!op(")")) for (;;) { a.push(op(",") || op(")") ? ["n", 0] : top()); if (op(",")) i++; else break; } eat(")"); return ["f", t[1], a]; } if (t[0] === "o") { if (t[1] === "(") { const a = top(); eat(")"); return a; } throw Error("formula " + src); } return t; };
  const post = () => { let a = atom(); while (op("%")) { i++; a = ["2", "/", a, ["n", 100]]; } return a; }, un = () => { if (op("-")) { i++; return ["2", "*", ["n", -1], un()]; } if (op("+")) { i++; return un(); } return post(); };
  const top = bin(bin(bin(bin(bin(un, ["^"]), ["*", "/"]), ["+", "-"]), ["&"]), ["=", "<", ">", "<=", ">=", "<>"]), r = top(); if (i < tk.length) throw Error("formula " + src); cache.set(src, r); return r;
}
const col = a => { let t = 0; for (const c of a.replace(/\d/g, "")) t = t * 26 + c.charCodeAt(0) - 64; return t; }, L = k => { let s = ""; while (k) { s = String.fromCharCode(65 + (k - 1) % 26) + s; k = Math.floor((k - 1) / 26); } return s; };
const toN = v => v instanceof Err ? v : v == null || v === "" ? v === "" ? VAL : 0 : v === true ? 1 : v === false ? 0 : typeof v === "string" ? isNaN(+v) ? VAL : +v : v;
function two_(o, a, b) {
  if (Array.isArray(a) || Array.isArray(b)) { const k = Array.isArray(a) ? a.length : b.length; return Array.from({ length: k }, (_, i) => two_(o, Array.isArray(a) ? a[i] : a, Array.isArray(b) ? b[i] : b)); }
  if (a instanceof Err) return a; if (b instanceof Err) return b;
  if (o === "&") return (a == null ? "" : String(a)) + (b == null ? "" : String(b));
  if ("=<>".includes(o[0])) { if (a == null) a = typeof b === "string" ? "" : 0; if (b == null) b = typeof a === "string" ? "" : 0; const k = z => typeof z === "number" ? 0 : typeof z === "string" ? 1 : 2, c = k(a) !== k(b) ? k(a) - k(b) : typeof a === "string" ? (a = a.toLowerCase(), b = b.toLowerCase(), a < b ? -1 : a > b ? 1 : 0) : Math.abs(a - b) < 1e-15 * Math.abs(a) ? 0 : a - b; return o === "=" ? c === 0 : o === "<>" ? c !== 0 : o === "<" ? c < 0 : o === ">" ? c > 0 : o === "<=" ? c <= 0 : c >= 0; }
  a = toN(a); b = toN(b); if (a instanceof Err) return a; if (b instanceof Err) return b;
  const r = o === "+" ? a + b : o === "-" ? a - b : o === "*" ? a * b : o === "/" ? b === 0 ? DIV : a / b : a ** b; return r instanceof Err ? r : isFinite(r) ? (o === "+" || o === "-") && Math.abs(r) < 1e-15 * Math.max(Math.abs(a), Math.abs(b)) * 8 ? 0 : r : NUMB;
}
const crit = c => { const m = typeof c === "string" && /^(<=|>=|<>|=|<|>)(.*)$/.exec(c), o = m ? m[1] : "=", w = m ? m[2] !== "" && !isNaN(+m[2]) ? +m[2] : m[2] : c; const f = v => typeof w === "number" ? typeof v === "number" && two_(o, v, w) : two_(o, v == null ? "" : v, w);  return v => f(v) === true; };
class Stop extends Error { constructor(e) { super("x"); this.e = e; } }
const need = v => { if (v instanceof Err) throw new Stop(v); return v; }, N1 = v => need(toN(Array.isArray(v) ? v[0] : v));
// the numbers of all arguments: text and empty cells inside ranges do not count
const nums = a => { const o = []; for (const q of a) if (Array.isArray(q)) { for (const z of q) { need(z); if (typeof z === "number") o.push(z); } } else o.push(N1(q)); return o; };
const pv = (r, n, p, f) => r === 0 ? -(f + p * n) : -(f + p * ((1 + r) ** n - 1) / r) / (1 + r) ** n;
const FN = {
  SUM: a => nums(a).reduce((x, y) => x + y, 0), MAX: a => { const q = nums(a); return q.length ? Math.max(...q) : 0; }, MIN: a => { const q = nums(a); return q.length ? Math.min(...q) : 0; }, N: a => { const v = need(a[0]); return typeof v === "number" ? v : v === true ? 1 : 0; }, ABS: a => Array.isArray(a[0]) ? a[0].map(v => Math.abs(N1(v))) : Math.abs(N1(a[0])), EXP: a => Math.exp(N1(a[0])),
  SUMPRODUCT: a => { let t = 0; const k = Math.max(...a.map(q => Array.isArray(q) ? q.length : 1)); for (let i = 0; i < k; i++) { let p = 1; for (const q of a) { const v = need(Array.isArray(q) ? q[i] : q); p *= typeof v === "number" ? v : 0; } t += p; } return t; },
  COUNTIF: a => { const f = crit(a[1]); return a[0].filter(f).length; }, ROWS: a => a[0].length, SUMIF: a => { const f = crit(need(a[1])), s = a[2] || a[0]; let t = 0; a[0].forEach((v, i) => { if (f(v)) { need(s[i]); if (typeof s[i] === "number") t += s[i]; } }); return t; },
  AVERAGE: a => { const q = nums(a); if (!q.length) throw new Stop(DIV); return q.reduce((x, y) => x + y, 0) / q.length; }, COUNT: a => a.flat().filter(num).length, MEDIAN: a => { const q = nums(a).sort((x, y) => x - y), k = q.length; if (!k) throw new Stop(NUMB); return k % 2 ? q[(k - 1) / 2] : (q[k / 2 - 1] + q[k / 2]) / 2; },
  AND: a => a.flat().every(v => v == null || N1(v) !== 0), OR: a => a.flat().some(v => v != null && N1(v) !== 0), NOT: a => N1(a[0]) === 0, ROUND: a => { const d = N1(a[1]), v = N1(a[0]), q = 10 ** d; return Math.sign(v) * Math.floor(Math.abs(v) * q + .5 + 1e-9) / q; }, INDEX: a => { const i = N1(a[1]); if (i < 1 || i > a[0].length) throw new Stop(VAL); return a[0][i - 1]; },
  RANK: a => { const v = N1(a[0]), q = a[1].filter(num); return 1 + q.filter(z => a[2] ? z < v : z > v).length; }, PV: a => pv(N1(a[0]), N1(a[1]), N1(a[2]), a[3] == null ? 0 : N1(a[3])), PMT: a => { const r = N1(a[0]), k = N1(a[1]), p = N1(a[2]); return r === 0 ? -p / k : -p * r / (1 - (1 + r) ** -k); }, NPV: a => { const r = N1(a[0]); return nums(a.slice(1)).reduce((t, v, i) => t + v / (1 + r) ** (i + 1), 0); }, SQRT: a => Math.sqrt(N1(a[0])), INT: a => Math.floor(N1(a[0])),
  IRR: a => { const q = nums([a[0]]), f = r => q.reduce((t, v, i) => t + v / (1 + r) ** i, 0); let lo = -.99, hi = 10; if (f(lo) * f(hi) > 0) throw new Stop(NUMB); for (let i = 0; i < 200; i++) { const m = (lo + hi) / 2; if (f(lo) * f(m) <= 0) hi = m; else lo = m; } return (lo + hi) / 2; }
};

// ---------- the workbook ----------
class Vec { constructor(sheet, r, c, cnt, across, label, fmt, style, cats) { Object.assign(this, { sheet, r, c, cnt, across, label, fmt, style, cats }); }
  nm(i) { return this.across ? "$B$" + this.r : "$B$" + (this.r + i); }
  at(i, ab) { i = Math.max(0, Math.min(this.cnt - 1, i)); const r = this.across ? this.r : this.r + i, c = this.across ? this.c + i : this.c; return ab ? `$${L(c)}$${r}` : L(c) + r; } }
const fill5 = (row, d, k) => row.concat(d.slice(row.length - 3)).slice(0, k), isF = v => typeof v === "string" && v[0] === "=";
class Sheet {
  constructor(b, name, note) { this.b = b; this.name = name; this.r = 4; this.blocks = []; this.note = note; b.cells[name] = {}; }
  put(r, c, v, fmt, i) {
    const a = L(c) + r, f = isF(v), id = this.name + "!" + a; let q = { fmt: fmt || "n" };
    if (f) q.f = this.b.resolve(v, this.name, i); else { q.v = v === undefined ? null : v; q.inp = v !== ""; q.s = q.v; if (q.inp && id in this.b.user.v) q.v = this.b.user.v[id]; }
    this.b.cells[this.name][a] = q; return a;
  }
  // a name the visitor can change. Later copies follow the first one
  named(r, c, v, kind) {
    const B = this.b, k = JSON.stringify(kind), a = L(c) + r, at = B.names.get(k), id = this.name + "!" + a; if (at) { B.cells[this.name][a] = { f: "=" + (at.sheet === this.name ? "" : `'${at.sheet}'!`) + `$${L(c === 2 && at.c === 2 ? 2 : at.c)}$${at.r}`, fmt: "t", nm: 1 }; return at; }
    const q = { sheet: this.name, r, c, s: v, a }; B.names.set(k, q); let w = B.user.n[id]; if (w != null && w !== v) { let m = MK; while (B.orig.has(m + esc(w))) m += MK; q.w = m + esc(w); B.orig.set(q.w, v); } (B.byName[v] = B.byName[v] || []).push(q); B.cells[this.name][a] = { v: w != null ? w : v, s: v, nm: 2, fmt: "t" }; return q;
  }
  lab(r, v) { this.b.cells[this.name]["B" + r] = { v, lab: 1 }; }
  title(s) { this.b.cells[this.name]["B" + this.r] = { v: s, fix: 1 }; this.r++; }
  inputs(title, rows, free) {
    const bl = { k: "inputs", title, rows: [] }; this.title(title);
    for (const row of rows) { const [key, label, v, fmt, note] = fill5(row, ["n", ""], 5); this.b.reg[key] = new Vec(this.name, this.r, 3, 1, true, label, fmt, "", null); this.b.cells[this.name]["B" + this.r] = { v: label, fix: 1 }; const R = { label, a: this.put(this.r, 3, v, fmt), note }; if (free) { const z = this.named(this.r, 2, label, ["row", label]); R.nm = { a: "B" + this.r }; if (z.w) this.b.reg[key].label = z.w; } bl.rows.push(R); this.r++; }
    this.r++; this.blocks.push(bl);
  }
  across(title, heads, rows, tot) {
    tot = tot || "Total"; this.title(title); const h = this.r, cnt = heads.length, hast = rows.some(r => r.length > 5 && $b(r[5])), B = this.b, H0 = heads.map(q => B.sample(q)), bl = { k: "across", title, heads: [], rows: [], tot: hast ? tot : null };
    H0.forEach((q, i) => { const z = this.named(h, 3 + i, q, ["head", H0, i]); if (z.w) heads[i] = z.w; bl.heads.push({ a: L(3 + i) + h, s: q }); });
    rows.forEach((row, j) => { this._reg(row, h + 1 + j, 3, cnt, true, heads); });
    rows.forEach((row, j) => {
      const [key, label, spec, fmt, style, t] = fill5(row, ["n", "", null], 6), r = h + 1 + j, typed = (Array.isArray(spec) ? spec : [spec]).some(z => !isF(z)), R = { label, a: [], style, fmt }; this.lab(r, label);
      if (typed || B.names.has(JSON.stringify(["row", label]))) { const z = this.named(r, 2, label, ["row", label]); R.nm = { a: "B" + r }; if (z.w) B.reg[key].label = z.w; }
      for (let i = 0; i < cnt; i++) R.a.push(this.put(r, 3 + i, this._spec(spec, i), fmt, i)); if ($b(t)) R.t = this.put(r, 3 + cnt, t === true ? `=SUM([${key}:])` : t, fmt, null); bl.rows.push(R);
    });
    this.r = h + rows.length + 2; this.blocks.push(bl);
  }
  down(title, headlabel, labels, cols, tot) {
    tot = tot || "Total"; this.title(title); const h = this.r, cnt = labels.length, hast = cols.some(c => c.length > 4 && $b(c[4])), B = this.b, L0 = labels.map(q => B.sample(q)), bl = { k: "down", title, head: headlabel, cols: cols.map(c => ({ h: c[1], fmt: c[3] || "n" })), rows: [] };
    const nm = L0.map((q, i) => { this.lab(h + 1 + i, q); const z = this.named(h + 1 + i, 2, q, ["item", L0, i]); if (z.w) labels[i] = z.w; return z; });
    cols.forEach((c, j) => { const fmt = c.length > 3 ? c[3] : "n"; B.cells[this.name][L(3 + j) + h] = { v: c[1], fix: 1 }; B.reg[c[0]] = new Vec(this.name, h + 1, 3 + j, cnt, false, c[1], fmt, "", labels); if (c.length > 4 && $b(c[4])) B.reg[c[0] + "_t"] = new Vec(this.name, h + 1 + cnt, 3 + j, 1, true, c[1], fmt, "s", null); });
    labels.forEach((l, i) => bl.rows.push({ label: L0[i], nm: { a: "B" + (h + 1 + i) }, a: cols.map((c, j) => this.put(h + 1 + i, 3 + j, this._spec(c[2], i), c.length > 3 ? c[3] : "n", i)) }));
    if (hast) { const r = h + 1 + cnt; this.lab(r, tot); bl.rows.push({ label: tot, sum: 1, a: cols.map((c, j) => c.length > 4 && $b(c[4]) ? this.put(r, 3 + j, c[4] === true ? `=SUM([${c[0]}:])` : c[4], c[3], null) : null) }); }
    this.r = h + cnt + (hast ? 3 : 2); this.blocks.push(bl);
  }
  _reg(row, r, c, cnt, across, cats) { const [key, label] = row, fmt = row.length > 3 ? row[3] : "n", style = row.length > 4 ? row[4] : ""; this.b.reg[key] = new Vec(this.name, r, c, cnt, across, label, fmt, style, cats); if (row.length > 5 && $b(row[5])) this.b.reg[key + "_t"] = new Vec(this.name, r, c + cnt, 1, true, label, fmt, style, null); }
  _spec(s, i) { return Array.isArray(s) ? s.tup ? i === 0 ? s[0] : s[1] : s[i] : s; }
  chart() { this.r += 19; }
}
const HTMLNUM = v => v instanceof Err ? NaN : v == null ? 0 : v;
class Book {
  constructor(meta, user) { this.meta = meta; this.user = user; this.cells = {}; this.reg = {}; this.sheets = []; this.checks = []; this.pages = []; this.names = new Map(); this.orig = new Map(); this.byName = {}; this.tab = ""; this.use = ""; this.memo = new Map(); }
  sample(s) { return this.orig.has(s) ? this.orig.get(s) : s; }
  sheet(name, note) { const s = new Sheet(this, name, note); this.sheets.push(s); return s; }
  resolve(f, here, i) {
    return f.replace(/\[([^\]]+)\]/g, (m0, m) => {
      const [, key, op, arg] = /^(\w+)(?:([@#:!])(.*))?$/.exec(m), v = this.reg[key]; if (!v) throw Error("no " + key); const pre = v.sheet === here ? "" : `'${v.sheet}'!`;
      if (op === ":") { let A, B; if (arg === "") { A = v.at(0, true); B = v.at(v.cnt - 1, true); } else if (arg === "..") { A = v.at(0, true); B = v.at(i); } else if (arg.endsWith("..")) { A = v.at(i + parseInt(arg)); B = v.at(i); } else if (arg.startsWith("..")) { A = v.at(i); B = v.at(i + parseInt(arg.slice(2))); } else { const [q, w] = arg.split(","); A = v.at(+q, true); B = v.at(+w, true); } return pre + A + ":" + B; }
      if (op === "!") return pre + v.nm(arg ? +arg : i); if (op === "#") return pre + v.at(+arg, true); if (v.cnt === 1) return pre + v.at(0, true); return pre + v.at(i + (+arg || 0));
    });
  }
  check(label, f) { this.checks.push([label, f]); }
  get(sheet, a) {
    const c = (this.cells[sheet] || {})[a]; if (!c) return null; if (c.f === undefined) return c.v === "" ? "" : c.v; const id = sheet + "!" + a; if (this.memo.has(id)) return this.memo.get(id); this.memo.set(id, NUMB);
    let v; try { v = this.ev(parse(c.f), sheet); if (Array.isArray(v)) v = v[0]; if (v == null) v = 0; } catch (e) { if (!(e instanceof Stop)) throw e; v = e.e; } this.memo.set(id, v); return v;
  }
  ev(t, sh) {
    switch (t[0]) {
      case "n": case "s": case "b": return t[1];
      case "r": { const s = t[1] || sh; if (!t[3]) return this.get(s, t[2]); const o = [], r0 = +t[2].replace(/\D/g, ""), r1 = +t[3].replace(/\D/g, ""), c0 = col(t[2]), c1 = col(t[3]); for (let r = Math.min(r0, r1); r <= Math.max(r0, r1); r++) for (let c = Math.min(c0, c1); c <= Math.max(c0, c1); c++) o.push(this.get(s, L(c) + r)); return o; }
      case "2": return two_(t[1], this.ev(t[2], sh), this.ev(t[3], sh));
      case "f": { const a = t[2], f = t[1]; if (f === "IF") { const c = need(this.ev(a[0], sh)); return N1(c) !== 0 ? a[1] ? this.ev(a[1], sh) : true : a[2] ? this.ev(a[2], sh) : false; } if (f === "IFERROR") { try { const v = this.ev(a[0], sh); if (!(v instanceof Err)) return v; } catch (e) { if (!(e instanceof Stop)) throw e; } return this.ev(a[1], sh); } if (f === "CHOOSE") { const i = Math.trunc(N1(this.ev(a[0], sh))); if (!(i >= 1 && i < a.length)) throw new Stop(VAL); return this.ev(a[i], sh); } if (!FN[f]) throw Error("no function " + f); return FN[f](a.map(q => this.ev(q, sh))); }
    }
  }
  val(k) { const v = this.reg[k]; if (!v) throw Error("no " + k); const o = []; for (let i = 0; i < v.cnt; i++) o.push(HTMLNUM(this.get(v.sheet, v.at(i)))); return v.cnt === 1 ? o[0] : o; }
  ts(keys, c, every, tot, heads, label, last) {
    c = c || ""; const v0 = this.reg[keys[0]], idx = every != null ? every : $range(v0.cnt); heads = heads || idx.map(i => v0.cats[i]); const T = tot !== false && keys.some(k => this.reg[k + "_t"]);
    const rows = keys.map(k => { const v = this.reg[k], d = this.val(k), s = v.style, sty = (s.includes("s") ? "sum " : "") + (s.includes("k") ? "key2 " : "") + (s.includes("m") ? "mutr " : "") + (s.includes("i") ? "sub" : ""); return tr(v.label, idx.map(i => cell(d[i], v.fmt)).concat(T ? [`<td><b>${this.reg[k + "_t"] ? show(this.val(k + "_t"), v.fmt) : ""}</b></td>`] : []), sty); });
    return table([label || ""].concat(heads.map($t), T ? ["Total"] : []), rows, c);
  }
  dt(keys, label, c, rows, heads, tot, totname, widths) {
    const v0 = this.reg[keys[0]], idx = (rows != null ? rows : $range(v0.cnt)).filter(i => !/^\u2061+$/.test(v0.cats[i])), D = keys.map(k => this.val(k)), o = idx.map(i => tr(v0.cats[i], keys.map((k, j) => cell(D[j][i], this.reg[k].fmt))));
    if (tot !== false && keys.some(k => this.reg[k + "_t"])) o.push(tr(totname || "Total", keys.map(k => this.reg[k + "_t"] ? cell(this.val(k + "_t"), this.reg[k + "_t"].fmt) : "<td></td>"), "sum"));
    return table([label || ""].concat((heads || keys.map(k => this.reg[k].label)).map((h, j) => (this.reg[keys[j]].fmt === "t" ? "~" : "") + h)), o, c || "", widths);
  }
  page(part, title, body, note, c) { this.pages.push([part, title || part, body, note || "", c || ""]); }
}
/*LIB*/
// ---------- charts stay drawable when a number is missing ----------
const clean = (v, z) => typeof v === "number" ? isFinite(v) ? v : z : Array.isArray(v) ? v.map(q => clean(q, z)) : v;
const safe = (f, z) => (...a) => f(...a.map(q => clean(q, z)));
waterfall = safe(waterfall, 0); line = safe(line, null); cols = safe(cols, 0); bars = safe(bars, 0); tornado = safe(tornado, 0); scatter = safe(scatter, 0); seg = safe(seg, 0); funnel = safe(funnel, 0); dumb = safe(dumb, 0); meter = safe(meter, 0); spark = safe(spark, 0); riskmap = safe(riskmap, 0);

/** user: {v: {"Sheet!C5": value}, n: {"Sheet!B5": name}, m: {company, sector, period, unit}}. Gives the workbook and the pages as HTML. */
function build(slug, user, A) {
  const d = root.PackDefs[slug], m0 = d.meta; user = { v: user.v || {}, n: user.n || {}, m: user.m || {} };
  const meta = {}; for (const k in m0) meta[k] = user.m[k] != null ? esc(user.m[k]) || (k === "company" ? "My company" : "") : m0[k]; const b = new Book(meta, user); MON = $split("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec");
  const g = d.fn(b); changed = false; g.next(); changed = Object.keys(b.cells).some(s => Object.values(b.cells[s]).some(c => c.inp && c.v !== c.s)) || ["company", "period", "unit", "sector"].some(k => meta[k] !== m0[k]) || b.orig.size > 0; b.changed = changed; b.own = meta.company !== m0.company;
  const last = b.sheets[b.sheets.length - 1]; b.result = b.checks.map(([t, f]) => { let v; try { v = b.ev(parse("=" + b.resolve(f, "Checks", null)), "Checks"); } catch (e) { if (!(e instanceof Stop)) throw e; v = false; } return [t, v === true || typeof v === "number" && v !== 0]; });
  b.fail = null; try { g.next(); } catch (e) { if (!changed) throw e; b.fail = e; }
  let h = ""; try { h = cover(meta, b, A); } catch (e) { if (!changed) throw e; h = `<section class="cover"><img src="${A}img/logo-slogan-on-blue.svg" alt=""><div class="tx"><h1>${meta.name}</h1><p class="co">${meta.company}</p></div></section>`; } h += sections(meta, b, A);
  // names in charts and tables that were typed twice in the pack
  const map = {}; for (const k in b.byName) { const w = b.byName[k].map(q => q.w); if (w[0] && w.every(q => q === w[0])) map[esc(k)] = w[0]; }
  if (Object.keys(map).length) h = h.replace(/>([^<>]+)</g, (q, s) => s in map ? ">" + map[s] + "<" : q);
  b.cur = money(m0.unit, meta.unit); if (b.cur) h = h.replace(/>([^<>]+)</g, (q, s) => ">" + b.cur(s) + "<");
  b.html = h.replace(/\u2061/g, ""); return b;
}
// "£ thousands" to "AED thousands": the sign in front of every amount follows
function money(a, z) {
  const u0 = a.split(" ")[0], all = u0 === "US$" ? /US\$|\$/ : u0 === "INR" ? /INR|₹/ : null, u1 = z.trim().split(" ")[0]; if (u0 === u1 || /^[A-Za-z]{4,}$/.test(u0)) return null; const sign = !u1 || /^[a-z]{4,}$/i.test(u1) ? "" : u1, gap = /[A-Za-z]$/.test(sign) ? sign + "\u00a0" : sign, word = /^[A-Za-z]/.test(u0);
  return s => (all ? !all.test(s) : word ? !new RegExp("\\b" + u0 + "\\b").test(s) : !s.includes(u0)) ? s : s.split(z).join("\u2063").split(all || u0).map((q, i) => i ? (/^[\d.,−-]/.test(q) ? gap : sign) + q : q).join("").split("\u2063").join(z);
}
root.Packs = { money, build, read: k => changed, Err, col, L, isF, esc };
root.PackDefs = root.PackDefs || {};
root.PackKit = () => ({ /*KIT*/ });
})(typeof window === "undefined" ? globalThis : window);
