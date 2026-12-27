/* The chat inside every agent. It works out answers in the visitor's browser from the agent's result,
   the visitor's figures, chat-know.js and the site's own pages. It does not call an AI service.
   MNV_CHAT.make(...) has no page code in it, so it can be tested on its own. */
(function () {
  "use strict";
  var A = window.MNV_AGENTS, STOP = " a an the is are am be been do does did how what when where which who whose can could should would will shall i we you me my our your us it its they them their of to in on for with and or if at from this that these those so as by was were have has had get got gets there not no any some about please tell explain mean means meaning define definition give show much many need want know think let just also than then vs versus difference between compare simple simply easy word words ";
  var SAME = [["sale", "revenue", "turnover", "income"], ["price", "pricing", "charge"], ["customer", "client", "buyer"], ["supplier", "vendor"], ["overdue", "late", "unpaid"], ["stock", "inventory"], ["cost", "expense", "spend"], ["overhead", "opex"], ["salary", "payroll", "wage", "staff"], ["loan", "debt", "borrow"], ["churn", "cancel", "lost", "lose"], ["profit", "earning"], ["unit", "volume", "quantity", "qty"], ["bill", "invoice"], ["rate", "interest"], ["month", "monthly"], ["year", "yearly", "annual", "annually"], ["receivable", "dso"], ["hire", "employee"]];
  var stem = function (w) { if (w.length < 4) return w; var x = w.replace(/ies$/, "y").replace(/(ing|ed|es|s)$/, function (m) { return w.length - m.length > 3 ? "" : m === "s" && !/ss$/.test(w) ? "" : m; }); return x.length > 3 ? x.replace(/e$/, "") : x; };
  var canon = {}; SAME.forEach(function (g) { g.forEach(function (w) { canon[stem(w)] = stem(g[0]); }); });
  var norm = function (w) { var s = stem(w); return canon[s] || s; };
  var toks = function (t) { return String(t).toLowerCase().replace(/[\u2019']/g, "").replace(/p&l/g, "pnl").replace(/fp&a/g, "fpa").replace(/\b(ifrs|ias|asc)\s?(\d+)/g, function (m, a, b) { return a + "n" + b.replace(/\d/g, function (d) { return "abcdefghij"[d]; }); }).replace(/\d[\d,.]*\s?[%km]?\b/g, " ").split(/[^a-z0-9]+/).filter(function (w) { return w && STOP.indexOf(" " + w + " ") < 0; }).map(norm); };
  var uniq = function (a) { return a.filter(function (x, i) { return a.indexOf(x) === i; }); };
  var num = A.num, clean = function (c) { return c.replace(/#$/, "").replace(/ \(yes\/no\)$/, ""); };
  var low1 = function (s) { return /^[A-Z][a-z ,]/.test(s) ? s.charAt(0).toLowerCase() + s.slice(1) : s; };
  var F = function (n) { n = Math.round(n * 100) / 100; var a = Math.abs(n), d = a % 1 ? 2 : 0, s = a.toLocaleString("en-US", { minimumFractionDigits: a < 100 || !d ? 0 : d, maximumFractionDigits: d }); return (n < 0 && s !== "0" ? "\u2212" : "") + s; };
  var isNum = function (s) { return /\d/.test(s) && /^[+\u2212-]?[\d,.]+\s?(%|x|h)?$/.test(String(s).trim()); };
  var end = function (s) { return /[.?!]$/.test(s) ? s : s + "."; };
  var copyOf = function (v) { return JSON.parse(JSON.stringify(v)); };

  /* ---------- small safe calculator: numbers, + - * / ^ ( ) and % ---------- */
  var calc = function (s) {
    var t = s.replace(/,(?=\d{3})/g, "").replace(/[x\u00d7]/gi, "*").replace(/\u00f7/g, "/").replace(/\u2212/g, "-").replace(/\s+/g, ""), i = 0;
    var atom = function () { var v; if (t[i] === "-") { i++; return -pow(); } if (t[i] === "(") { i++; v = add(); if (t[i++] !== ")") throw 0; } else { var m = /^\d*\.?\d+/.exec(t.slice(i)); if (!m) throw 0; i += m[0].length; v = Number(m[0]); } while (t[i] === "%") { i++; v /= 100; } return v; };
    var pow = function () { var v = atom(); if (t[i] === "^") { i++; return Math.pow(v, pow()); } return v; };
    var mul = function () { var v = pow(); while (t[i] === "*" || t[i] === "/") { var o = t[i++], w = pow(); v = o === "*" ? v * w : v / w; } return v; };
    var add = function () { var v = mul(); while (t[i] === "+" || t[i] === "-") { var o = t[i++], a = i, w = mul(), pct = /^\d*\.?\d+%$/.test(t.slice(a, i)); if (pct) w *= v; v = o === "+" ? v + w : v - w; } return v; };
    var r = add(); if (i < t.length || !isFinite(r)) throw 0; return r;
  };
  var amounts = function (q) {
    var out = [], re = /([-\u2212+])?\s?(\d[\d,]*\.?\d*|\.\d+)\s*(%|percent|per cent|points?|k\b|thousand|m\b|mn\b|million|bn\b|billion)?/gi, m;
    while ((m = re.exec(q))) { var at = m.index + m[0].search(/[\d.]/); if (/[a-z-]/i.test(q.charAt(at - 1)) && !m[1]) continue; var u = (m[3] || "").toLowerCase(), n = Number(m[2].replace(/,/g, "").replace(/\.$/, "")); if (isNaN(n)) continue; if (/^(k|thou)/.test(u)) n *= 1e3; else if (/^(m|mn|mill)/.test(u)) n *= 1e6; else if (/^b/.test(u)) n *= 1e9; out.push({ n: n, pct: /^(%|per)/.test(u), pts: /^point/.test(u), neg: m[1] === "-" || m[1] === "\u2212", at: m[1] ? m.index : at, end: re.lastIndex }); }
    return out;
  };

  /* ---------- finds answers in chat-know.js and the site's pages ---------- */
  var lib = null, VS = /\b(vs|versus|difference|compare|or|same as)\b/i;
  var library = function () {
    if (lib) return lib; lib = [];
    (window.MNV_KNOW || []).forEach(function (k) { lib.push({ kind: "k", title: k[0].split("|")[0], ways: k[0].split("|").map(function (w) { var t = uniq(toks(w)); t.vs = VS.test(w); return t; }), body: uniq(toks(k[1])), text: k[1] }); });
    (window.MNV_INDEX || []).forEach(function (r) { var names = [r[1]], m = /\((.+)\)/.exec(r[1]); if (m) names.push(m[1], r[1].replace(m[0], "")); lib.push({ kind: r[0], title: r[1], ways: names.map(function (n) { return uniq(toks(n)); }), body: uniq(toks(r[2])), text: r[2], url: r[3] }); });
    var df = {}; lib.forEach(function (d) { uniq(d.body.concat.apply(d.body, d.ways)).forEach(function (w) { df[w] = (df[w] || 0) + 1; }); }); lib.df = df; return lib;
  };
  var look = function (q, only) {
    var L = library(), t = uniq(toks(q)); if (!t.length) return []; var idf = function (w) { return Math.log(1 + L.length / (L.df[w] || 0.6)); };
    var sum = function (a) { return a.reduce(function (s, w) { return s + idf(w); }, 0); }, all = sum(t), vs = VS.test(q), odd = t.some(function (w) { return !L.df[w]; }), ours = /\b(you|your|yours|marginova|fees?)\b/i.test(q);
    return L.filter(function (d) { return !only || only(d); }).map(function (d) {
      var best = 0, cover = 0; if (/^(Pricing|Contact)$/.test(d.kind) && !ours) return { d: d, s: 0 }; d.ways.forEach(function (w) { if (!w.length) return; var hit = w.filter(function (x) { return t.indexOf(x) > -1; }); if (!hit.length) return; var h = sum(hit), z = (0.55 * h / all + 0.45 * h / sum(w)) * (w.vs && !vs ? 0.6 : 1) + (hit.length === w.length && w.length === t.length && !(w.vs && !vs) ? 0.12 : 0); if (z > best) { best = z; cover = h / sum(w); } });
      var b = sum(t.filter(function (x) { return d.body.indexOf(x) > -1; })) / all, bonus = d.kind === "k" ? 0.08 : d.kind === "Glossary" ? 0.05 : d.kind === "Answer" ? 0.04 : 0;
      return { d: d, s: best * 0.85 + b * 0.25 + bonus * (best > 0), title: best, cover: cover };
    }).filter(function (x) { return x.s > 0.2 && (!odd || x.title > 0.72 || x.cover > 0.99 && x.title > 0.55); }).sort(function (a, b) { return b.s - a.s; });
  };

  var near1 = function (a, b) { /* one or two typing slips apart */
    var n = a.length, m = b.length, lim = n > 8 ? 2 : 1, i, j; if (Math.abs(n - m) > 1 || a[0] !== b[0]) return 9; var d = [];
    for (i = 0; i <= n; i++) { d[i] = [i]; for (j = 1; j <= m; j++) d[i][j] = i ? Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1), i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1] ? d[i - 2][j - 2] + 1 : 99) : j; } return d[n][m] <= lim ? d[n][m] : 9;
  };
  var CORE = "what how why which where when should could would there their these those number numbers result results answer question highest lowest biggest largest smallest average total increase decrease reduce improve double change falls rises lower higher email message summary draft write check calculate calculated matters explain mean means difference between tell about more hello thanks weather today tomorrow people world country".split(" ");
  var speller = function (texts) {
    var book = {}, list; CORE.concat(texts.join(" ").toLowerCase().split(/[^a-z]+/)).forEach(function (w) { if (w.length > 3) book[w] = (book[w] || 0) + 1; }); list = Object.keys(book);
    return function (q) { return q.replace(/[A-Za-z]{5,}/g, function (w) { var l = w.toLowerCase(); if (book[l] || list.some(function (b) { return stem(b) === stem(l); })) return w; var best = null, bd = 9; list.forEach(function (b) { if (b.length < 4) return; var x = near1(l, b); if (x < bd || x === bd && x < 9 && book[b] > book[best]) { bd = x; best = b; } }); return bd < 9 ? best : w; }); };
  };

  var make = function (cur, vals, res) {
    var spell = null, fix = function (q) { if (!spell) { var L = library(); spell = speller(L.map(function (d) { return d.title + " " + d.text; }).concat((window.MNV_KNOW || []).map(function (k) { return k[0]; }), cur.inputs.map(function (i) { return i.label + " " + (i.cols || []).join(" ") + " " + (i.type === "g" ? vals[i.k].map(function (r) { return r.join(" "); }).join(" ") : ""); }), JSON.stringify(res))); } return spell(q); };
    var ctx = { targets: null, topic: null, said: 0 }, scal = cur.inputs.filter(function (i) { return i.type === "n"; }), grids = cur.inputs.filter(function (i) { return i.type === "g"; });
    var tryRun = function (v) { try { var r = cur.run(v); return /NaN|Infinity|undefined|not available/.test(JSON.stringify(r)) ? null : r; } catch (e) { return e.friendly ? { err: e.message } : null; } };
    var share = function (label, t) { var l = uniq(toks(label)); if (!l.length) return 0; var h = l.filter(function (w) { return t.indexOf(w) > -1; }).length; return h ? h / l.length + h * 0.2 : 0; };
    var named = function (name, part) { /* 0 to 2: how well a row name fits the words used */
      var n = String(name).toLowerCase().trim(), p = part.toLowerCase(), at = n.length > 1 ? p.indexOf(n) : -1; if (at > -1 && !/[a-z0-9]/.test(p.charAt(at - 1)) && !/[a-z0-9]/.test(p.charAt(at + n.length))) return 2; return /\d/.test(n) ? 0 : share(name, uniq(toks(part)));
    };
    var rowNames = function () { var a = []; tables(res).forEach(function (t) { t.rows.forEach(function (r) { a.push(r[0]); if (r[1] && !isNum(r[1])) a.push(r[1]); }); }); return uniq(a).filter(function (x) { return /\d/.test(x) && /[a-z]/i.test(x); }).sort(function (a, b) { return b.length - a.length; }); };
    var mask = function (q) { var l = q.toLowerCase(); rowNames().forEach(function (n) { var i = l.indexOf(n.toLowerCase()); if (i > -1) { q = q.slice(0, i) + n.replace(/\d/g, "#") + q.slice(i + n.length); l = q.toLowerCase(); } }); return q; };
    var isPct = function (label) { return /%|percent|points/.test(label); };

    /* every table the visitor can see, results first */
    var tables = function (r) { return (r.t || []).map(function (t) { return { cap: t.cap, cols: t.cols, rows: t.rows, res: true }; }).concat(grids.map(function (g) { return { cap: g.label, cols: g.cols.map(clean), rows: (vals[g.k] || []).map(function (x) { return x.map(function (c) { return typeof c === "number" ? F(c) : String(c); }); }) }; })); };
    var numCols = function (t) { return t.cols.map(function (c, i) { return i; }).filter(function (i) { return i && t.rows.some(function (r) { return isNum(r[i] || ""); }) && t.rows.every(function (r) { return !r[i] || isNum(r[i]); }); }); };

    var WEAK = {}; toks("month year day week quarter now today amount used one number people person").forEach(function (w) { WEAK[w] = 1; });
    /* ---------- which figure is the visitor talking about? ---------- */
    var nameOf = function (x) { return x.g && x.row != null ? x.label : low1(x.label); };
    var find = function (part) {
      var t = uniq(toks(part)), c = [];
      scal.forEach(function (i) { var s = share(i.label, t), lt = toks(i.label), st = lt.filter(function (w) { return !WEAK[w]; }); if (st.length && !st.some(function (w) { return t.indexOf(w) > -1; })) s = 0; if (s) c.push({ s: s, k: i.k, label: i.label, inp: i }); });
      grids.forEach(function (g) {
        var nc = g.cols.map(function (x, i) { return i; }).filter(function (i) { return /#$/.test(g.cols[i]); }), cs = nc.map(function (i) { return share(clean(g.cols[i]), t); }), top = Math.max.apply(0, cs.concat(0)), many = cs.filter(function (x) { return x === top; }).length;
        (vals[g.k] || []).forEach(function (r, ri) { var s = named(r[0], part); if (s < 0.45) return; var paid = /\b(pays?|paid|owes?)\b/i.test(part) && !/\bdays?\b/i.test(part), usual = nc.filter(function (i) { return /^(actual|amount|this month|this year|now)/i.test(g.cols[i]) || /\bnow\b/i.test(g.cols[i]); }), col = nc.length === 1 ? nc[0] : !paid && top && many === 1 ? nc[cs.indexOf(top)] : usual.length === 1 ? usual[0] : null; c.push({ s: s + (top ? top * 0.5 : 0) + 0.15, k: g.k, row: ri, col: col, g: g, cols: nc, label: col == null ? r[0] : nc.length === 1 ? r[0] : r[0] + ", " + low1(clean(g.cols[col])), pctLabel: col == null ? "" : clean(g.cols[col]) }); });
        if (top && many === 1) { var j = nc[cs.indexOf(top)]; c.push({ s: top - 0.1 + (/\b(all|every|each|everyone)\b/.test(part) ? 0.4 : 0), k: g.k, row: null, col: j, g: g, label: "every " + low1(clean(g.cols[j])), pctLabel: clean(g.cols[j]) }); }
      });
      return c.sort(function (a, b) { return b.s - a.s; })[0] || null;
    };
    var read = function (v, x) { return x.g ? v[x.k][x.row == null ? 0 : x.row][x.col] : v[x.k]; };
    var write = function (v, x, fn0) { var fn = function (o) { return Math.round(fn0(o) * 1e4) / 1e4; }; if (x.g) v[x.k].forEach(function (r, i) { if (x.row == null || x.row === i) r[x.col] = fn(r[x.col]); }); else { var y = fn(v[x.k]); v[x.k] = x.inp.step === 1 ? Math.round(y) : y; } };

    var bare = function (l) { return l.replace(/, %.*$|,? percent$/, ""); }, pc = function (l) { return isPct(l) && !/points/.test(l) ? "%" : ""; };
    var low2 = function (l) { return scal.some(function (i) { return i.label === l; }) ? low1(l) : l; };
    /* ---------- "what if" ---------- */
    var DOWN = /\b(fall|falls|fell|drop|drops|dropped|cut|cuts|less|lower|decrease|decreases|decreased|reduce|reduces|reduced|down|lose|loses|lost|minus|shrink|shrinks|cheaper|fewer|slip|slips|decline|declines)\b/, UP = /\b(rise|rises|rose|raise|raised|raises|grow|grows|grew|increase|increases|increased|more|higher|up|add|adds|plus|extra|gain|gains|climb|climbs|jump|jumps)\b/;
    var change = function (part) { part = mask(part);
      var a = amounts(part)[0], p = part.toLowerCase();
      if (/\b(double|doubles|doubled|twice)\b/.test(p)) return { mul: 2, say: "doubles" }; if (/\b(halve|halves|halved|half)\b/.test(p)) return { mul: 0.5, say: "halves" }; if (/\b(triple|triples|tripled)\b/.test(p)) return { mul: 3, say: "triples" };
      if (!a) return /\b(stop|remove|without|zero|disappear|leaves?|gone|nothing)\b/.test(p) ? { set: 0, say: "goes to 0" } : null;
      var before = p.slice(0, a.at), down = DOWN.test(p) || a.neg, up = UP.test(p) || /\+\s?$/.test(before), to = /\b(to|at|is|was|were|be|of|becomes?|equals?|=)\s*(only|just|about)?\s*$/.test(before) && !/\bby\s*$/.test(before) && !((up || down) && /\b(rise|fall|drop|increase|decrease|cut|rises|falls|raise|reduction|growth) of\s*$/.test(before));
      if (a.neg && to) return { set: -a.n };
      if (/\b(pays?|paid)\b/.test(p) && !to && !up && !down) return { by: -a.n, pct: a.pct, pay: a.n };
      if (to || !(up || down)) return { set: a.n, pct: a.pct, bare: !to };
      return { by: (down ? -1 : 1) * a.n, pct: a.pct, pts: a.pts };
    };
    var apply = function (v, x, c) {
      var label = x.g ? x.pctLabel : x.label, from = read(v, x);
      if (from == null) from = 0;
      write(v, x, function (o) { o = o || 0; if (c.mul != null) return o * c.mul; if (c.set != null) return c.pct && !isPct(label) ? o * c.set / 100 : o < 0 && c.set > 0 ? -c.set : c.set; if (c.pts || isPct(label)) return o + c.by; return c.pct ? o * (1 + c.by / 100) : o + c.by; });
      var u = isPct(label) ? "%" : ""; return x.row === null && x.g ? { l: x.label, a: "", b: c.mul ? "\u00d7 " + c.mul : c.set != null ? F(c.set) : (c.by > 0 ? "+" : "\u2212") + F(Math.abs(c.by)) + (c.pct ? "%" : "") } : { l: x.label, a: F(from) + u, b: F(read(v, x) || 0) + u };
    };
    var limits = function (v) { var bad = null; scal.forEach(function (i) { var x = v[i.k]; if (x == null || bad) return; if (i.min != null && x < i.min) bad = i.label + " can't go below " + F(i.min) + "."; if (i.max != null && x > i.max) bad = i.label + " can't go above " + F(i.max) + "."; }); return bad; };
    var diff = function (a, b) {
      var rows = []; (b.t || []).forEach(function (t, ti) { var o = (a.t || []).filter(function (x) { return x.cap === t.cap; })[0] || (a.t || [])[ti]; if (!o || o.cols.length !== t.cols.length || uniq(t.rows.map(function (r) { return r[0]; })).length < t.rows.length) return; var seen = {};
        t.rows.forEach(function (r) { var m = o.rows.filter(function (x) { return x[0] === r[0]; }), n = seen[r[0]] = (seen[r[0]] || 0) + 1; m = m[n - 1]; if (!m) return; r.forEach(function (c, i) { if (i && c !== m[i] && (isNum(c) || t.rows.length < 12)) rows.push([r[0] + (r.length > 2 ? ", " + low1(t.cols[i]) : ""), m[i] || "none", c || "none"]); }); }); });
      return rows;
    };
    var whatIf = function (q, follow) {
      var parts = q.split(/\s+(?:and|while|but|with|over|at)\s+|[;,]\s+/i), jobs = [], lost = []; if (parts.length > 1 && !parts.every(change)) { parts = q.split(/\s+(?:and|while|but)\s+|;\s*/i); if (!parts.every(change)) parts = [q]; }
      if (parts.length > 1 && !follow && !find(parts[0]) && find(q) && amounts(q).length < 2) parts = [q];
      for (var i = 0; i < parts.length; i++) { var c = change(parts[i]), x = find(parts[i]); if (!x && follow && ctx.targets && c) x = ctx.targets[0]; if (c && c.pay && !(x && x.g && x.row != null)) c = { set: c.pay, pct: c.pct }; if (!c) return null; if (!x) { lost.push(parts[i]); continue; } if (follow && c.bare && ctx.op && ctx.op.by) c = { by: (ctx.op.by < 0 ? -1 : 1) * c.set, pct: c.pct || ctx.op.pct, pts: ctx.op.pts }; ctx.op = c; jobs.push([x, c]); }
      if (!jobs.length) { if (follow || !/what if|what happens|suppose|imagine|\btry\b/i.test(q)) return null; ctx.topic = "whatif"; var ls = scal.map(function (i) { return low1(i.label); }).concat(grids.map(function (g) { return "any row in \u201c" + g.label + "\u201d"; })); return { p: ["This agent does not use a figure by that name. You can change:"], list: ls.slice(0, 9), chips: (ctx.start || []).slice(1, 2) }; }
      var open = jobs.filter(function (j) { return j[0].g && j[0].col == null; })[0];
      if (open) { var nm = vals[open[0].k][open[0].row][0]; return { p: ["Which figure for " + nm + " do you want to change?"], chips: open[0].cols.slice(0, 4).map(function (i) { var w = clean(open[0].g.cols[i]); return q.replace(/\?*$/, "") + " (" + low1(w) + ")"; }) }; }
      var v = copyOf(vals), done = jobs.map(function (j) { return apply(v, j[0], j[1]); }); ctx.targets = jobs.map(function (j) { return j[0]; }); ctx.topic = "whatif";
      var bad = limits(v), r = bad ? null : tryRun(v); if (bad || !r) return { p: [bad || "Those figures do not give an answer. One of them may be too small or too large."] }; if (r.err) return { p: [r.err] };
      var d = diff(res, r), what = done.map(function (x) { return x.a ? bare(low2(x.l)) + " from " + x.a + " to " + x.b : low2(x.l) + (x.b.charAt(0) === "+" || x.b.charAt(0) === "\u2212" ? " by " : " to ") + x.b; }), same = r.h === res.h;
      return { p: (lost.length ? ["I could not match \u201c" + lost[0].replace(/^what if /i, "").trim() + "\u201d to a figure here, so I left that part out."] : []).concat(["I changed " + what.join(" and ") + ", kept everything else the same and ran the agent again.", same && !d.length ? "The result does not move. It still says: " + end(res.h) : same ? "The headline stays the same: " + end(res.h) + " These figures move." : "The result becomes: " + end(r.h) + " Before, it was: " + end(res.h)]),
        t: d.length ? { cols: ["Figure", "Now", "Then"], rows: d.slice(0, 7), more: d.length - 7 } : null, use: v, chips: ["What matters most here?"] };
    };

    /* ---------- "what price gives a profit of 50,000?" ---------- */
    var metric = function (q, r, first) {
      var t = uniq(toks(q)), best = null; (r.t || []).forEach(function (tb, ti) { var nc = numCols(tb); if (!nc.length) nc = tb.cols.map(function (c, i) { return i; }).filter(function (i) { return i && isNum((tb.rows[0] || [])[i] || ""); });
        tb.rows.forEach(function (x, ri) { var s = share(x[0], t), i = nc.filter(function (j) { return isNum(x[j] || ""); }).pop(); if (!i || first && t.indexOf(toks(x[0])[0]) < 0) return; if (nc.length > 1) s += nc.reduce(function (m, j) { return Math.max(m, share(tb.cols[j], t)); }, 0) * 0.2; if (s && t.indexOf(toks(x[0])[0]) > -1) s += 0.35; if (s >= 0.5 && (!best || s > best.s)) best = { s: s, ti: ti, name: x[0], col: i, colName: tb.cols[i], n: ri }; }); });
      return best;
    };
    var value = function (r, m) { if (!r || r.err || !r.t || !r.t[m.ti]) return null; var x = r.t[m.ti].rows.filter(function (y) { return y[0] === m.name; })[0]; return x && isNum(x[m.col] || "") ? num(x[m.col]) : null; };
    var solve = function (x, m, goal) {
      var b = vals[x.k]; if (b == null) return null; var f = function (y) { var v = copyOf(vals); v[x.k] = x.step === 1 ? Math.round(y) : y; if (limits(v)) return null; return value(tryRun(v), m); };
      var span = b ? Math.abs(b) : 10, pts = [], i; for (i = 0; i <= 80; i++) pts.push(span * i / 20); if (isPct(x.label)) for (i = 0; i <= 50; i++) pts.push(i * 2); pts.push(b); pts = uniq(pts).sort(function (p, q) { return p - q; });
      var got = null, prev = null; pts.forEach(function (y) { var z = f(y); if (z == null) { prev = null; return; } if (prev && (prev[1] - goal) * (z - goal) <= 0 && prev[1] !== z) { var mid = Math.abs((prev[0] + y) / 2 - b); if (!got || mid < got.d) got = { a: prev[0], za: prev[1], b: y, d: mid }; } prev = [y, z]; });
      if (!got) return null; var a = got.a, c = got.b, up = got.za < goal; for (i = 0; i < 40; i++) { var h = (a + c) / 2, z = f(h); if (z == null) return null; if ((z < goal) === up) a = h; else c = h; }
      var ans = x.step === 1 ? Math.ceil(a) : c, dp = Math.abs(ans) >= 1000 ? 0 : 2, k = Math.pow(10, dp); ans = (up === (got.b > got.a) ? Math.ceil(ans * k - 1e-6) : Math.round(ans * k)) / k; return { x: ans, z: f(ans) };
    };
    var goalNames = function () { var a = []; (res.t || []).forEach(function (t) { if (numCols(t).length) t.rows.forEach(function (r) { if (r.some(function (c, i) { return i && isNum(c); })) a.push(low1(r[0])); }); }); return uniq(a).slice(0, 8); };
    var goalSeek = function (q) {
      var am = amounts(q), be = !am.length && /\b(breaks? even|zero|nothing)\b/i.test(q); if (!am.length && !be || !scal.length) return null; var m = be ? metric("net present value", res) || metric("profit", res) : metric(q, res, true); if (m && !be && toks(q).indexOf(toks(m.name)[0]) < 0) m = null; if (!m || value(res, m) == null) { var gn = goalNames(); if (be || !gn.length || !/\b(need|needs|reach|achieve|hit|gives?|to get|to make|to earn)\b/i.test(q)) return null; return { p: ["I can work backwards, but only to a figure that is in this result. You can aim for:"], list: gn, chips: ["What matters most here?"] }; } var goal = be ? { n: 0 } : am[am.length - 1]; goal = goal.neg ? -goal.n : goal.n;
      var mt = toks(m.name), named = scal.map(function (i) { return { i: i, s: share(i.label, uniq(toks(q)).filter(function (w) { return mt.indexOf(w) < 0; })) }; }).filter(function (x) { return x.s >= 0.4; }).sort(function (a, b) { return b.s - a.s; }), list = named.length ? [named[0].i] : scal, now = value(res, m), rows = [];
      list.forEach(function (i) { var s = solve(i, m, goal); if (s && s.x !== vals[i.k]) rows.push([i.label, F(vals[i.k]), F(s.x), F(s.z), i.k, s.x]); }); ctx.topic = "goal";
      var nm = "\u201c" + low1(m.name) + "\u201d" + (/^(result|amount|balance|value)$/i.test(m.colName) ? "" : " (" + low1(m.colName) + ")");
      if (!rows.length) return { p: ["I could not reach " + F(goal) + " for " + nm + " by changing " + (named.length ? low1(named[0].i.label) : "one figure") + " alone. It is " + F(now) + " today. Try a smaller step, or change two figures together, such as \u201cwhat if price rises 5% and volume falls 2%?\u201d"] };
      if (named.length) { var v = copyOf(vals); v[rows[0][4]] = rows[0][5]; return { p: ["\u201c" + bare(rows[0][0]) + "\u201d has to be about " + rows[0][2] + pc(rows[0][0]) + ". It is " + rows[0][1] + pc(rows[0][0]) + " today. That takes " + nm + " from " + F(now) + " to " + rows[0][3] + ", if nothing else changes."], use: v, chips: ["What matters most here?"] }; }
      return { p: ["To take " + nm + " from " + F(now) + " to about " + F(goal) + ", any one of these would do it. Each row changes only that figure."], t: { cols: ["Figure", "Now", "Needed"], rows: rows.map(function (r) { return r.slice(0, 3); }).slice(0, 8), more: rows.length - 8 } };
    };

    /* ---------- "what matters most?" ---------- */
    var shape = function (h) { return h.replace(/[\u2212+]?[\d,.]*\d/g, "#"); }, lead = function (h) { var m = /[\u2212+]?[\d,.]*\d/.exec(h); return m ? num(m[0]) : null; };
    var drivers = function (q) {
      var m = metric(q, res) || null, named = !!m, base = m ? value(res, m) : null, rows = [];
      if (!m) { (res.t || []).forEach(function (tb, ti) { tb.rows.forEach(function (x) { if (m && !/profit|cash|value|total|price|quote|cost|margin/i.test(x[0])) return; if (tb.cols.length > 3 && res.t.length > 1) return; var i = tb.cols.map(function (c, j) { return j; }).filter(function (j) { return j && isNum(x[j] || ""); }).pop(); if (i && /profit|cash|value|total|quote|left/i.test(x[0])) m = { ti: ti, name: x[0], col: i, colName: tb.cols[i] }; }); }); if (m) base = value(res, m); }
      var useHead = !named && lead(res.h) != null || !m || base == null; if (useHead) base = lead(res.h);
      if (base == null) return null;
      var items = scal.map(function (i) { return { x: { k: i.k, label: i.label, inp: i }, l: i.label }; }); grids.forEach(function (g) { g.cols.forEach(function (c, j) { if (/#$/.test(c)) items.push({ x: { k: g.k, g: g, row: null, col: j, label: clean(c), pctLabel: clean(c) }, l: "Every " + low1(clean(c)) }); }); });
      items.forEach(function (it) { var v = copyOf(vals); write(v, it.x, function (o) { return (o || 0) * 1.1; }); if (limits(v)) return; var r = tryRun(v); if (!r || r.err) return; var z = useHead ? shape(r.h) === shape(res.h) ? lead(r.h) : null : value(r, m); if (z == null) return; rows.push([it.l, F(base), F(z), Math.abs(z - base)]); });
      rows = rows.filter(function (r) { return r[3] > 0; }).sort(function (a, b) { return b[3] - a[3]; }); if (!rows.length) return null; ctx.topic = "drivers";
      return { p: [(rows[1] && rows[0][3] === rows[1][3] ? bare(rows[0][0]) + " and " + low1(bare(rows[1][0])) + " matter most here." : bare(rows[0][0]) + " matters most.") + " I raised each figure by 10%, one at a time, and watched " + (useHead ? "the first number in the headline" : low1(m.name)) + "."], t: { cols: ["Raise this by 10%", "Now", "Becomes"], rows: rows.slice(0, 6).map(function (r) { return r.slice(0, 3); }), more: rows.length - 6 }, chips: ["Try " + low1(bare(rows[0][0])) + " 10% lower"] };
    };

    /* ---------- questions about the tables ---------- */
    var pickTable = function (q, min, want) {
      var t = uniq(toks(q)), best = null, W = want === "sum" ? function (tb, i) { return /%|price|rate|share|margin|days|late|before|chance/i.test(tb.cols[i]) || tb.rows.some(function (r) { return /[%x]$/.test(r[i] || ""); }) ? -2 : /amount|total|value|cost|sales|actual/i.test(tb.cols[i]) ? 0.1 : 0; } : want === "sign" ? function (tb, i) { return tb.rows.some(function (r) { return /^\u2212/.test(r[i] || ""); }) ? 0.5 : 0; } : function () { return 0; }; tables(res).forEach(function (tb, k) { var nc = numCols(tb); if (!nc.length || tb.rows.length < min) return; nc.forEach(function (i, z) { var s = share(tb.cols[i], t) * 1.2 + share(tb.cap, t) * 0.6 + share(tb.cols[0], t) * 0.6 + (tb.res ? 0.12 : 0) - k * 0.02 - z * 0.01 + W(tb, i); if (!best || s > best.s) best = { s: s, tb: tb, col: i }; }); }); return best;
    };
    var ranked = function (q, small, n) {
      var b = pickTable(q, 2, /\b(worst|best|weakest)\b/i.test(q) ? "sign" : ""); if (!b) return null; var t0 = toks(q), src = b.tb.rows, only = null; tables(res).forEach(function (tb) { tb.cols.forEach(function (c, j) { if (!j || only) return; var vs = uniq(tb.rows.map(function (r) { return r[j]; })); if (vs.length < 2 || vs.length > 4 || vs.some(function (x) { return !x || isNum(x) || x.length > 14; })) return; vs.forEach(function (x) { var w = toks(x); if (w.length && w.every(function (y) { return t0.indexOf(y) > -1; })) only = tb.rows.filter(function (r) { return r[j] === x; }).map(function (r) { return r[0]; }); }); }); }); if (only) { var keep = src.filter(function (r) { return only.indexOf(r[0]) > -1; }); if (keep.length) src = keep; }
      var rows = src.filter(function (r) { return isNum(r[b.col] || "") && !/^(total|all)\b/i.test(r[0]); }).sort(function (x, y) { return (small ? 1 : -1) * (num(x[b.col]) - num(y[b.col])); }); if (!rows.length) return null;
      var one = rows[0], c = low1(b.tb.cols[b.col]); ctx.topic = "row"; ctx.row = one[0];
      return { p: [rows.length === 1 ? "Only " + one[0] + " fits, with " + c + " of " + one[b.col] + "." : one[0] + " has the " + (small ? "lowest " : "highest ") + c + ", at " + one[b.col] + "."], t: rows.length > 1 ? { cols: [b.tb.cols[0], b.tb.cols[b.col]], rows: rows.slice(0, n || 5).map(function (r) { return [r[0], r[b.col]]; }), more: n ? 0 : rows.length - 5 } : null, chips: ["Tell me about " + one[0]] };
    };
    var total = function (q, avg) {
      var b = pickTable(q, 1, avg ? "" : "sum"); if (!b) return null; var rows = b.tb.rows.filter(function (r) { return isNum(r[b.col] || "") && !/^(total|all)\b/i.test(r[0]); }), s = rows.reduce(function (a, r) { return a + num(r[b.col]); }, 0), c = low1(b.tb.cols[b.col]), pc = /%/.test(rows[0][b.col]) || isPct(b.tb.cols[b.col]) || /price|rate|share|margin|days/i.test(b.tb.cols[b.col]);
      if (!avg && pc) return { p: ["Adding up " + c + " would not mean anything, because each row stands on its own. The simple average is " + F(Math.round(s / rows.length * 100) / 100) + (/%/.test(rows[0][b.col]) ? "%" : "") + " across " + rows.length + " rows."] };
      return { p: [(avg ? "The simple average of " + c + " is " + F(Math.round(s / rows.length * 100) / 100) : "The " + c + " column adds up to " + F(Math.round(s * 100) / 100)) + ", across " + rows.length + " rows in \u201c" + b.tb.cap + "\u201d."] };
    };
    var about = function (q, strict) {
      var t = uniq(toks(q)); if (!t.length) return null; var best = null;
      tables(res).forEach(function (tb) { tb.rows.forEach(function (r) { [0, 1].forEach(function (i) { if (i && (isNum(r[1] || "0") || !tb.res)) return; var full = named(r[i], q), l = uniq(toks(r[i])); if (full === 2) { if (!best || best.s < 2.5) best = { s: 2.5, name: r[i] }; return; } if (!l.length || /\d/.test(r[i])) return; var h = l.filter(function (w) { return t.indexOf(w) > -1; }).length, s = h / l.length + h / t.length * 0.5; if (h && s > (strict ? 1 : 0.7) && (!best || s > best.s)) best = { s: s, name: r[i] }; }); }); });
      if (!best) return null; var rows = [], seen = {}; tables(res).forEach(function (tb) { tb.rows.forEach(function (r) { if (r[0] !== best.name && r[1] !== best.name) return; r.forEach(function (c, i) { if (r[i] === best.name || !c) return; var l = tb.cols[i]; if (seen[l + c]) return; seen[l + c] = 1; rows.push([(tb.res ? "" : "You entered: ") + (tb.res && tb.cols.length === 2 ? l : tb.res ? l : low1(l)), c]); }); }); });
      if (!rows.length) return null; var notes = (res.f || []).filter(function (x) { return x.toLowerCase().indexOf(best.name.toLowerCase()) > -1; }); ctx.topic = "row"; ctx.row = best.name;
      return { s: best.s, p: (rows.length === 1 ? [best.name + ": " + rows[0][1] + "."] : ["Here is everything I have on " + best.name + "."]).concat(notes), t: rows.length > 1 ? { cols: ["Figure", "Value"], rows: rows.slice(0, 9), more: rows.length - 9 } : null };
    };
    var inputAbout = function (q) {
      var t = uniq(toks(q)), b = cur.inputs.filter(function (i) { return i.type !== "g"; }).map(function (i) { return { i: i, s: share(i.label, t) }; }).sort(function (a, b) { return b.s - a.s; })[0]; if (!b || b.s < 0.75 || vals[b.i.k] == null) return null;
      var out = ["You entered " + (b.i.type === "n" ? F(vals[b.i.k]) : "\u201c" + String(vals[b.i.k]).slice(0, 160) + "\u201d") + " for \u201c" + b.i.label + "\u201d."];
      if (b.i.type === "n") { var v = copyOf(vals); v[b.i.k] = b.i.step === 1 ? vals[b.i.k] + 1 : vals[b.i.k] * 1.1; var r = limits(v) ? null : tryRun(v); if (r && !r.err) out.push(r.h === res.h ? "Raising it a little does not change the headline." : "At " + F(v[b.i.k]) + " the result would read: " + end(r.h)); ctx.targets = [{ k: b.i.k, label: b.i.label, inp: b.i }]; }
      return { s: b.s, p: out, chips: b.i.type === "n" ? ["Try " + low1(b.i.label.split(",")[0]) + " 10% lower"] : [] };
    };

    /* ---------- the result in words ---------- */
    var summary = function (short) { var f = res.f || [], big = (res.t || [])[0]; ctx.topic = "result"; if (short) return { p: [end(res.h) + (f[0] ? " " + f[0] : "")] }; return { p: ["The short version: " + end(res.h)].concat(f.length ? f.slice(0, 4) : big && big.rows[0] ? ["The first line to look at is " + big.rows[0].filter(Boolean).join(", ") + "."] : []).concat((res.c || []).length ? ["The checks " + (res.c.every(function (c) { return c[1]; }) ? "pass: " + low1(res.c[0][0]) + "." : "do not all pass. Look at: " + low1(res.c.filter(function (c) { return !c[1]; })[0][0]) + ".")] : []), chips: ["How did you work it out?", "What should I check?", "What matters most here?"] }; };
    var how = function () {
      var rows = cur.inputs.map(function (i) { return [i.label, i.type === "g" ? (vals[i.k] || []).length + " rows" : i.type === "n" ? vals[i.k] == null ? "empty" : F(vals[i.k]) : String(vals[i.k]).slice(0, 60)]; }), t = (res.t || [])[0]; ctx.topic = "how";
      var p = ["I take the figures below, apply fixed finance formulas and show the steps in the result."]; if (t && t.cols.length === 2 && t.rows.length > 1) p.push("The working is in \u201c" + t.cap + "\u201d: " + t.rows.slice(0, 5).map(function (r) { return low1(r[0]) + " " + r[1]; }).join("; ") + ".");
      if ((res.c || []).length) p.push("Then I check it. " + res.c.map(function (c) { return c[0] + (c[1] ? ": yes" : ": no") + "."; }).join(" ")); p.push("To see how one figure works, change it by asking me, for example \u201cwhat if\u201d and a number."); return { p: p, t: { cols: ["What I used", "Value"], rows: rows.slice(0, 9), more: rows.length - 9 }, chips: ["What matters most here?"] };
    };
    var check = function () { var bad = (res.c || []).filter(function (c) { return !c[1]; }), l = bad.map(function (c) { return "A check failed: " + low1(c[0]) + "."; }).concat(res.q || []), extra = ["Do the figures come from your final records, for the same period?", "Is anything large missing or counted twice?"]; ctx.topic = "check"; return { p: ["Before you use this, answer these:"], list: l.concat(l.length < 3 ? extra : []).slice(0, 6), after: "This one belongs with: " + low1(cur.sign) + ".", chips: ["What matters most here?", "Write a summary for my boss"] }; };
    var signed = function () { var t = (res.t || []).filter(function (t) { return t.rows.length > 1 && t.rows.some(function (r) { return r.some(function (c, i) { return i && /^[+\u2212]\d/.test(c); }); }); })[0]; if (!t) return null; var i = t.cols.map(function (c, j) { return j; }).filter(function (j) { return t.rows.some(function (r) { return /^[+\u2212]\d/.test(r[j] || ""); }); })[0]; return { cols: [t.cols[0], t.cols[i]], rows: t.rows.slice(0, 5).map(function (r) { return [r[0], r[i]]; }), more: t.rows.length - 5 }; };
    var bag = null, words = function () { if (!bag) { bag = {}; toks([cur.name, cur.line, res.h].concat(res.f || [], cur.inputs.map(function (i) { return i.label + " " + (i.cols || []).join(" "); }), tables(res).map(function (t) { return t.cap + " " + t.cols.join(" ") + " " + t.rows.map(function (r) { return r.join(" "); }).join(" "); })).join(" ")).forEach(function (w) { bag[w] = 1; }); } return bag; };
    var why = function (q) {
      var m = about(q), f = res.f || [], t = uniq(toks(q)), hit = f.filter(function (x) { var w = toks(x); return t.some(function (y) { return w.indexOf(y) > -1; }); }), l = (hit.length ? hit : f).slice(0, 4); ctx.topic = "result";
      if (!l.length && !m) return { p: ["The figures show what moved, not why: " + end(res.h) + " The reason usually sits with the person who owns the number. Ask them what changed, when, and if it will happen again."] };
      return { p: ["This is what the figures show."].concat(m && m.p[0].length < 90 && !m.t ? m.p : []), list: l.length ? l : null, t: !l.length && m ? m.t : signed(), after: "The figures can show where it moved. For the reason behind it, ask the person who owns that line.", chips: ["What matters most here?", "What should I check?"] };
    };
    var draft = function (q) {
      var boss = /\b(summary|summari[sz]e|boss|manager|ceo|cfo|board|owner|team|investor|update)\b/i.test(q); ctx.topic = "draft"; if (res.d && !boss) return { p: ["Here is the draft from this agent. Read it before you use it."], quote: res.d, chips: ["Write a summary for my boss"] };
      var f = (res.f || []).slice(0, 3), t = (res.t || [])[0], x = ["Hello,", "", "Here is the result from the " + low1(cur.name) + ".", "", end(res.h)]; if (f.length) x.push("", "What stands out", f.map(function (y) { return "- " + y; }).join("\n")); else if (t) x.push("", t.cap, t.rows.slice(0, 4).map(function (r) { return "- " + r.filter(Boolean).join(", "); }).join("\n")); if ((res.q || []).length) x.push("", "Still to confirm", res.q.slice(0, 2).map(function (y) { return "- " + y; }).join("\n")); x.push("", "Thank you.");
      return { p: ["Here is a short message built from the result."], quote: x.join("\n") };
    };
    var agentFor = function (q) { var t = uniq(toks(q.replace(/\b(agents?|tools?|use|which|run|there|marginova|another|other|next)\b/gi, " "))); return A.list.map(function (a) { return { a: a, s: share(a.name, t) * 1.5 + t.filter(function (w) { return toks(a.line).indexOf(w) > -1; }).length * 0.35 }; }).filter(function (x) { return x.s > 0.3 && x.a.id !== cur.id; }).sort(function (a, b) { return b.s - a.s; }).slice(0, 3).map(function (x) { return x.a; }); };

    var know = function (q, floor) {
      var hits = look(q, function (d) { return d.kind !== "Free agent"; }), h = hits[0]; if (!h || h.s < floor || h.cover < 0.5) return null; var d = h.d, parts = d.text.split("\n"), out = { p: [], list: [], links: [] };
      parts.forEach(function (x) { if (/^- /.test(x)) out.list.push(x.slice(2)); else if (out.list.length) out.after = (out.after ? out.after + " " : "") + x; else out.p.push(x); }); if (!out.list.length) out.list = null;
      if (d.kind === "Article" || d.kind === "Service" || d.kind === "Short project" || d.kind === "Checklist" || d.kind === "Sample report") { out.p.unshift("From our " + low1(d.kind) + " \u201c" + d.title + "\u201d:"); }
      if (d.url) out.links.push([d.kind === "Glossary" ? "See it in the glossary" : "Open this page", d.url]);
      var more = hits.filter(function (x) { return x.d !== d && x.d.url && x.s > 0.45 && x.d.kind !== "Glossary"; })[0]; if (more && !out.links.length) out.links.push([more.d.title, more.d.url]);
      var same = function (a, b) { a = uniq(toks(a)); b = uniq(toks(b)); return a.length === b.length && a.every(function (x) { return b.indexOf(x) > -1; }); }, m = metric(d.title.replace(/\(.+\)/, ""), res); if (m && d.title.split(/\W/).concat(q.split(/\W/)).length && (same(m.name, d.title.replace(/\(.+\)/, "")) || same(m.name, q)) && res.t[m.ti].rows.filter(function (r) { return r[0] === m.name; }).length === 1) out.p.push("In your result, " + low1(m.name) + (res.t[m.ti].cols.length > 2 ? " (" + low1(m.colName) + ")" : "") + " is " + res.t[m.ti].rows.filter(function (r) { return r[0] === m.name; })[0][m.col] + ".");
      ctx.topic = "know"; ctx.lastKnow = d; var ag = agentFor(d.title)[0]; var an = ag ? uniq(toks(ag.name.replace(/\b(agent|coach|builder|tester|checker|planner|writer|finder|tracker)\b/gi, ""))) : [], dt = toks(d.title); if (ag && an.length && an.every(function (w) { return dt.indexOf(w) > -1; })) out.links.push(["Try the " + low1(ag.name), "#" + ag.id]); out.s = h.s; out.exact = h.title; return out;
    };
    var rowIn = function (q) { return tables(res).some(function (t) { return t.rows.some(function (r) { return named(r[0], q) === 2 && String(r[0]).length > 2; }); }); };
    var versus = function (q) {
      var m = /(?:difference between|compare)\s+(.+?)\s+(?:and|with|vs\.?|versus|to)\s+(.+?)[?.!]*$/i.exec(q) || /^(?:what is |is )?(.+?)\s+(?:vs\.?|versus|or|same as|the same as)\s+(.+?)[?.!]*$/i.exec(q); if (!m || rowIn(q) && tables(res).some(function (t) { return t.cols.some(function (c, i) { return i && share(c, uniq(toks(q))) >= 1; }); })) return null; var whole = look("compare " + m[1] + " " + m[2], function (d) { return d.kind === "k"; })[0]; if (whole && whole.title > 0.8) return know("compare " + m[1] + " " + m[2], 0.3);
      var a = look(m[1])[0], b = look(m[2])[0]; if (!a || !b || a.d === b.d || a.title < 0.6 || b.title < 0.6) return null; var first = function (d) { return d.text.split("\n")[0]; }, cap = function (s) { s = s.trim().replace(/^(a|an|the|my) /i, ""); if (/^(npv|irr|arr|mrr|cac|ltv|dso|dpo|dio|roi|wacc|ebitda|nrr|grr|kpi|ifrs|gaap)$/i.test(s)) return s.toUpperCase(); return s.charAt(0).toUpperCase() + s.slice(1); }; ctx.topic = "know"; return { p: ["They answer different questions."], t: { cols: ["Term", "What it is"], rows: [[cap(m[1]), first(a.d)], [cap(m[2]), first(b.d)]], text: true } };
    };
    var sums = function (q) {
      var s = q.toLowerCase().replace(/[?=]+\s*$/, "").replace(/^(what is|what's|whats|calculate|work out|how much is|compute)\s+/, "").trim(), m, N = "([\\d,.]+)", g = function (x) { return Number(x.replace(/,/g, "")); }, ans = function (t, v, end) { return { p: [t + " " + F(Math.round(v * 100) / 100) + (end || "") + "."] }; };
      if ((m = new RegExp("^" + N + "\\s*(?:%|percent)\\s*of\\s*" + N + "$").exec(s))) return ans(m[1] + "% of " + m[2] + " is", g(m[1]) * g(m[2]) / 100);
      if ((m = new RegExp("(?:change|growth|increase|decrease|difference).*?from\\s*" + N + "\\s*to\\s*" + N).exec(s)) && /percent|%|change|growth/.test(s) && !find(s)) { var c = (g(m[2]) / g(m[1]) - 1) * 100; return isFinite(c) ? ans("From " + m[1] + " to " + m[2] + " is a change of", c, "%") : null; }
      if (/margin|markup/.test(s) && /cost/.test(s) && /price|sell|sale/.test(s)) { var a = /cost\D{0,12}([\d,.]+)/.exec(s), b = /(?:price|sell|selling|sale)\D{0,12}([\d,.]+)/.exec(s); if (a && b) { var co = g(a[1]), pr = g(b[1]); return pr && co ? { p: ["Profit is " + F(pr - co) + " a unit. That is a margin of " + F(Math.round((pr - co) / pr * 1000) / 10) + "% of the price, or a markup of " + F(Math.round((pr - co) / co * 1000) / 10) + "% on the cost."] } : null; } }
      if (/^[\d\s().,+\-*/x\u00d7\u00f7\u2212%^]+$/.test(s) && /\d\s*[+\-*/x\u00d7\u00f7\u2212%^]/.test(s)) { try { return ans("That comes to", calc(s)); } catch (e) { return null; } } return null;
    };

    var starters = function () {
      if (ctx.start) return ctx.start; var c = ["What does this result mean?"], tries = scal.filter(function (x) { return vals[x.k] > 0 && !/^(look|test|finish|pick|question|amber|your answer|stop|sample|number|extra)/i.test(x.label); }).map(function (x) { return low1(x.label.split(",")[0]); }), best = null, moved = null;
      grids.forEach(function (g) { var nc = g.cols.map(function (x, i) { return i; }).filter(function (i) { return /#$/.test(g.cols[i]); }); (vals[g.k] || []).slice(0, 3).forEach(function (r) { nc.forEach(function (j) { if (r[j]) tries.push(r[0] + (nc.length > 1 ? " " + low1(clean(g.cols[j])) : "")); }); }); });
      tries.slice(0, 14).some(function (n) { var t = "Try " + n + " 10% " + (/cost|price|overhead|discount/i.test(n) ? "lower" : "higher"), keep = [ctx.targets, ctx.topic, ctx.op], a = whatIf(t, false); ctx.targets = keep[0]; ctx.topic = keep[1]; ctx.op = keep[2]; if (!a || !a.use) return false; if (/^The result becomes/.test(a.p[1])) { best = t; return true; } if (a.t && !moved) moved = t; return false; });
      if (best || moved) c.push(best || moved); ctx.start = c;
      c.push(res.d ? "Give me the draft" : "Write a summary for my boss", "What should I check?"); return c;
    };

    var reply = function (raw) {
      var q = fix(String(raw).trim().slice(0, 600).replace(/\b(waht|wat|whta)\b/gi, "what").replace(/\b(teh|hte)\b/gi, "the").replace(/\bhwo\b/gi, "how")), s = " " + q.toLowerCase().replace(/[\u2019]/g, "'").replace(/[^a-z0-9%&'.,+\-*/ ]+/g, " ").replace(/\s+/g, " ").trim() + " ", r, is = function (re) { return re.test(s); }, short = s.trim().split(" ").length; ctx.said++;
      if (!q) return { p: ["Type a question and I will do my best."] };
      if (is(/\b(kill myself|suicide|suicidal|end my life|want to die|hurt myself|harm myself|self harm)\b/)) return { p: ["I am sorry you are going through this. You matter more than any number on this page.", "I am only a finance tool, so please talk to a person now. Call your local emergency number, or a crisis line in your country, and tell someone near you how you feel."] };
      if (/[^\u0000-\u024f\u2000-\u22ff]{3,}/.test(q)) return { p: ["I only understand English for now. Could you ask me in English?"] };
      if (short < 7 && is(/^ (hi|hello|hey|hiya|good (morning|afternoon|evening)|salam|assalam\w*|namaste|dear)\b/) && !is(/\bwhat|how|why|which\b/)) return { p: ["Hello! I am the " + low1(cur.name) + ". Your result so far: " + end(res.h) + " What would you like to know?"], chips: starters() };
      if (is(/\bhow are you\b|how's it going/)) return { p: ["All good, thank you. My sums add up, which is as happy as I get. What can I look at for you?"], chips: starters() };
      if (short < 8 && is(/\b(thanks|thank you|thx|great|perfect|awesome|nice|good job|well done|cool|ok|okay)\b/) && !/\?/.test(q) && !amounts(q).length) return { p: ["You're welcome. Ask me anything else about these figures."] };
      if (short < 5 && is(/\b(bye|goodbye|see you)\b/)) return { p: ["Goodbye. Copy your result before you close the page, because I do not keep it."] };
      if (is(/\b(are you|you) (a |an )?(human|person|real|robot|bot|ai|chatgpt|claude|gpt|live)\b|\b(chatgpt|claude|gemini|copilot|gpt)\b.*\b(you|this)\b|\byou\b.*\b(chatgpt|claude|gemini|copilot|gpt)\b|who (are you|made you|built you)|your name|what are you\b/)) return { p: ["I am the " + low1(cur.name) + " from Marginova. I am not a person, and I am not a live AI like ChatGPT or Claude. I answer from your figures, fixed finance rules and what our team has written.", "That means I do not guess. It also means some questions are beyond me, and I will say so."], chips: starters() };
      if (is(/\b(what can (you|i)|help me|how (do|can) i use|how does this work|what (questions|should i ask))\b|^ help $/)) return { p: ["You can talk to me as you would to a colleague."], list: ["Ask what the result means, or how I worked it out.", "Change a figure: \u201cwhat if sales fall 10%?\u201d", "Work backwards from a goal, when the result has a figure to aim for.", "Ask which figure matters most.", "Get a message or summary to send.", "Ask about any finance term, such as working capital or NPV."], chips: starters() };
      if (is(/\b(joke|funny)\b/)) return { p: ["Why did the budget break up with the forecast? It kept changing.", "Back to work?"], chips: starters() };
      if (is(/\b(stupid|idiot|useless|rubbish|bad answer|not helpful|wrong answer|that('s| is) wrong|you are wrong)\b/)) return { p: ["Sorry about that. Try naming the figure as it appears on the page, for example \u201c" + (scal[0] ? low1(scal[0].label) : grids[0] ? low1(grids[0].label) : "the headline") + "\u201d. If the result itself looks wrong, check the figures on the left first."], chips: ["How did you work it out?", "What should I check?"] };
      if (is(/\b(private|privacy|store|save|see|send|share|secret|confidential|safe)\b/) && is(/\b(data|figures|numbers|information|chat|messages?|this)\b/) && is(/\b(you|my|our|marginova|it|this)\b/) && !is(/\bai\b/) && short < 16 && !change(q)) return { p: ["Your figures and this chat stay in your browser. Nothing is sent to us or to an AI service. When you close or reload the page, the chat is gone."], links: [["Read the privacy page", "privacy.html"]] };
      if (is(/\b(bitcoin|crypto\w*|ethereum|forex|gold|shares|stock market|stocks|mutual funds?|etfs?)\b/) && is(/\b(should|buy|sell|invest|best|which|good time)\b/) && (r = know("personal investment", 0))) return r;
      if ((r = sums(q))) return r;
      if (short < 5 && is(/^ (what if|if|try|change) (i |we |it )?$/)) return { p: ["Tell me the figure and the change, such as \u201c" + (starters()[1] || "what if sales fall 10%") + "\u201d."], chips: starters().slice(1, 2) };
      if (is(/\b(where|which (city|country)|office|located|location|opening hours|phone|address|contact)\b/) && is(/\b(you|your|marginova)\b/) && short < 10) return { p: ["The contact page has the way to reach the Marginova team. I can only help with figures and finance questions here."], links: [["Open the contact page", "contact.html"]] };

      var goalish = is(/\b(need|needs|needed|required|makes?|last|reach|achieve|hit|get to|to make|to earn|to get|give|gives|target of|have to)\b/) && is(/\b(what|how|which)\b/), iffy = is(/\b(what if|if|suppose|imagine|assume|change|set|make|what happens|say|try)\b/) || DOWN.test(s) || UP.test(s) || is(/\b(double|half|halve|triple)\b/), hasNum = amounts(mask(q)).length > 0 || is(/\b(doubles?|half|halves?|triples?|twice)\b/);
      if ((hasNum || is(/\bbreaks? even\b/) && !is(/what is|what's/)) && goalish && !is(/what if|what happens| if /) && (r = goalSeek(q))) return r;
      if ((hasNum || is(/\b(what if|if)\b.*\b(leaves?|stops?|disappears?|goes away|remove|without|zero)\b/)) && iffy && (r = whatIf(q, false))) return r;
      if (is(/\btop (\d+)\b/) && (r = ranked(q, false, Number(/top (\d+)/.exec(s)[1])))) return r;
      if (hasNum && ctx.targets && short < 9 && is(/^ ?(and|or|now|then|what about|how about|make it|to|by|up|down|double|half|halve|triple|try|at|same|with|[-+]?\d)/) && !/\b(ifrs|ias|asc)\b/i.test(q) && (r = whatIf(q, true))) return r;
      if (is(/\bwhat if\b/) && !hasNum) { var w = find(q); if (w && w.col !== null) { ctx.targets = [w]; var n0 = w.g && w.row == null ? "" : " It is " + F(read(vals, w) || 0) + " now."; return { p: ["What should I change " + nameOf(w) + " to?" + n0], chips: ["Up 10%", "Down 10%", "Double it"] }; } }

      if (is(/^ (so )?what should (i|we) (check|ask|verify)\b/)) return check();
      if (is(/\btop (\d+)\b/) && (r = ranked(q, false, Number(/top (\d+)/.exec(s)[1])))) return r;
      if (is(/\b(matters?|matter most|affects?|drives?|driver|sensitive|sensitivity|biggest (impact|effect)|most (impact|effect|important)|lever)\b/) ) { if ((r = drivers(q))) return r; if (is(/\bmatters? most\b/)) return { p: ["Nothing here moves with a 10% change, because this agent works from words, whole counts or yes and no answers. These points carry the most weight:"], list: (res.f || []).concat(res.q || []).slice(0, 4).concat((res.f || []).concat(res.q || []).length ? [] : [end(res.h)]), chips: ["What should I check?"] }; }
      if (is(/\b(stress|stressed|worried|scared|anxious|afraid|overwhelmed|panic|panicking|struggling)\b/)) { r = is(/\b(cash|money|pay|bank|payroll|bills?)\b/) ? know("improve cash flow", 0) : summary(false); r.p.unshift("That is a hard place to be, and many owners have been there. Let us take one step at a time."); return r; }
      if (is(/\b(translate|formal|informal|polite|friendlier|friendly|rewrite|rephrase|reword|tone)\b/)) return { p: ["I can't rewrite text in a new style or language. That needs a live AI. I can give you the draft as it stands."], quote: draft("draft").quote, ask: q };
      if (is(/\b(shorter|in short|one sentence|simple words|simpler|simply|(i am|i'm) (5|five)|eli5|layman)\b/) && !look(q, function (d) { return d.title && d.kind !== "Free agent"; }).some(function (x) { return x.cover > 0.99; })) return summary(true);
      if ((r = versus(q))) return r;
      if (is(/^ (list|show)( me)?( all)?\b/) && !is(/\bagents?\b/) && (r = ranked(q, false, 12))) return r;
      var known = know(q, 0.62), defn = is(/^ (what is|what's|whats|what are|what does .* mean|define|explain|meaning of|how (do|to|can|should|does)|when (do|should)|can you explain)\b/), mine = is(/\b(my|our|this|these|here|result|(i|we) have|you (get|got|calculate|work))\b/), pool = uniq(toks([res.h].concat(res.f || [], (res.t || []).map(function (t) { return t.cap; })).join(" "))), qt = uniq(toks(q)), seenIn = qt.length ? qt.filter(function (w) { return pool.indexOf(w) > -1; }).length / qt.length : 0;
      if (mine && !is(/\bhow (do|to|can|should|does)\b/)) { var mm = metric(q, res), mv = mm && mm.s >= 1.1 && res.t[mm.ti].rows.filter(function (x) { return x[0] === mm.name; }); if (mv && mv.length === 1) { var kk = know(mm.name, 0.7); ctx.topic = "result"; return { p: [mm.name + (res.t[mm.ti].cols.length > 2 ? " (" + low1(mm.colName) + ")" : "") + " is " + mv[0][mm.col] + " in this result."].concat(kk ? kk.p.filter(function (x) { return !/^In your result/.test(x); }) : []), links: kk ? kk.links : null, chips: ["What matters most here?"] }; } }
      var deep = known && (known.exact > 0.9 || known.s > 0.72), local = qt.every(function (w) { return library().df[w] || words()[w]; }), us = is(/\b(we|our|my|i|it|this|that|them|they|these|he|she)\b/), judge = is(/\b(better|worth|enough|good|bad|okay|normal|risky|safe|cheaper|dangerous|serious)\b/);
      if (rowIn(q) && !(defn && known) && !is(/\b(why|largest|biggest|highest|most|write|draft|email)\b/) && (r = about(q))) return r;
      if (is(/\bwhat (went|is going|has gone) (wrong|well|right)\b/)) return why(q);
      if (is(/^ (so |but |and )?why (is|are|was|were|does|did|do) (it|this|that|they)\b/) && !deep) return why(q);
      if (!deep && !(known && !judge && is(/^ (will|can|could|do|does) (?!we|i |it |this|they)/)) && local && us && is(/^ (so |but |and )?(will|is|are|can|could|do|does|did|how (many|much|long|far)|when|have|has)\b/) || !deep && judge && is(/^ (so |but |and )?(is|are)\b/) && qt.some(function (w) { return words()[w]; })) { r = summary(false); r.p[0] = "Here is what your figures say about that: " + end(res.h); if (judge || is(/^ (can|could|should)\b/)) r.p.push("The final call is yours. Compare it with your target and with last period first."); return r; }
      if (!deep && local && is(/^ (so )?should (i|we)\b/)) { r = check(); r.p = ["The figures say: " + end(res.h) + " The decision is yours. These answers will settle most of it:"]; return r; }
      if (!known && is(/^ (what|how much) (is|was|are|were) (the|my|our)\b/) && qt.some(function (w) { return toks(res.h).indexOf(w) > -1; })) return summary(true);
      if (is(/^ (so |but |and )?why\b/) && short > 2 && qt.some(function (w) { return pool.indexOf(w) > -1; }) && !(known && known.exact > 0.95)) return why(q);
      if (short > 2 && seenIn >= 0.99 && !defn && qt.length > 1 && !is(/\b(about|tell me|show me|largest|biggest|highest|most|best|top|smallest|lowest|least|worst|total|sum|average|write|draft|email|message)\b/) && !(known && known.exact > 0.9)) return summary(false);
      if (known && (known.s > 0.8 || defn) && !is(/\b(this result|the result|this mean)\b/) && !(mine && known.s < 0.75)) return known;

      var top = /\btop (\d+)\b/.exec(s); if (top || is(/\b(largest|biggest|highest|most|best|greatest|maximum|max|top)\b/)) { if ((r = ranked(q, false, top ? Number(top[1]) : 0))) return r; }
      if (is(/\b(smallest|lowest|least|worst|weakest|minimum|min)\b/) && (r = ranked(q, true, 0))) return r;
      if (is(/\b(total|sum|add up|altogether|in all)\b/) && (r = total(q, false))) return r; if (is(/\b(average|mean of|typical)\b/) && (r = total(q, true))) return r;
      if (!known && !about(q) && is(/\b(largest|biggest|highest|most|smallest|lowest|total|sum|average)\b/)) return { p: ["There is no number column here that fits that question. The result says: " + end(res.h)], chips: starters().slice(0, 3) };
      if (is(/\b(write|draft|email|e-mail|message|letter|summary|summari[sz]e)\b/)) return is(/one sentence|short/) ? summary(true) : draft(q);
      if (is(/\b(shorter|in short|one sentence|brief|simple words|simpler|simply|like i('| a)?m (5|five)|eli5|layman)\b/)) return summary(true);
      if (is(/\bhow (did|do|was|were|is|are) (you|this|it|that|the|these)\b.*\b(work|calculate|calculated|get|got|find|made|done|worked|reach|computed)|\b(formula|method|workings|calculation|show me the sum)\b/)) return how();
      if (is(/\b(which|what|another|other|any) agents?\b|\bagent for\b/)) { var ags = agentFor(q); if (ags.length) return { p: ["These could help."], links: ags.map(function (a) { return [a.name + ": " + a.line, "#" + a.id]; }) }; return { p: ["There are " + A.list.length + " agents. You can search them by what you need to do."], links: [["See all agents", "agents.html"]] }; }
      if (is(/\b(check|risk|risks|careful|wrong|trust|sure|reliable|accurate|missing|questions?)\b/) && !(known && known.s > 0.7)) return check();
      if (is(/\b(what (should|do|can) (i|we) do|next steps?|what now|advice|recommend|suggest|what would you do|action)\b/)) { r = check(); r.p = ["The figures say: " + end(res.h) + " The decision is yours, and these answers will settle most of it:"]; return r; }
      if (short < 4 && is(/\b(why|how come)\b/)) return ctx.topic === "whatif" ? { p: ["Because the other figures stayed fixed, the whole change comes from the one you moved. Ask \u201cwhat matters most here?\u201d to compare it with the rest."] } : ctx.topic === "row" ? why(ctx.row) : why(q);
      if (short < 5 && is(/\b(more|continue|go on|details?|and)\b/)) { if (ctx.topic === "know" && ctx.lastKnow) { var also = look(ctx.lastKnow.title, function (d) { return d !== ctx.lastKnow && d.kind !== "Free agent"; })[0]; if (also) { r = know(also.d.title, 0); if (r) return r; } } return summary(false); }
      if (is(/\b(this|the|my) (result|answer|report|headline|numbers?|figures?)\b|\bwhat does (this|it|that) mean\b|\bexplain (this|it|that)?\s*$|\bis (this|it|that) (good|bad|ok|okay|normal)\b|\binsights?\b/) && !(known && known.s > 0.8)) { r = summary(false); if (is(/\b(good|bad|ok|okay|normal)\b/)) r.p.push("Good or bad depends on your target and last period. Compare it with both."); return r; }
      var row = about(q), inp = inputAbout(q); if (row && defn && row.s < 1.2) row = null; if (is(/\b(why|reason|cause|caused)\b/) && !(known && known.s > 0.7)) return why(q);
      if (!row && !inp && !known && is(/\b(tell me about|what about|show me|how about|look at)\b/)) { var tn = tables(res)[0], nm = tn ? uniq(tables(res).reduce(function (a, t) { return a.concat(t.rows.map(function (r) { return r[0]; })); }, [])) : []; if (nm.length) return { p: ["I do not see that in these figures. I can talk about:"], list: nm.slice(0, 8), chips: ["Tell me about " + nm[0]] }; }
      if (inp && (!row || inp.s >= row.s) && !(known && known.s > 0.75)) return inp; if (row && (row.s > 1 || !known)) return row; if (known) return known;
      if (inp) return inp; if ((r = know(q, 0.56))) { return r; }

      var near = look(q, function (d) { return d.kind !== "Free agent"; }).slice(0, 2).filter(function (x) { return x.s > 0.3; }), fin = near.length || /\b(money|cash|cost|price|profit|tax|bank|budget|account|financ|invest|sales?)/.test(s); ctx.topic = "none";
      return { p: [fin ? "I do not have a good answer to that one, and I would rather say so than guess." : "That is outside what I know. I cover this agent's figures and everyday finance."], links: near.filter(function (x) { return x.d.url; }).map(function (x) { return ["Close to it: " + x.d.title, x.d.url]; }), ask: q, chips: starters().slice(0, 3) };
    };
    return { reply: reply, starters: starters };
  };
  window.MNV_CHAT = { make: make, look: look, toks: toks };
})();
