/* Board pack maker, part 1: turns one set of numbers into board pack pages.
   build(data, logo) returns { pages, checks }. Each page is a list of drawing steps (text, boxes, lines),
   so the same page becomes a picture on screen (svg) and real text in the PDF (pdf). Nothing here sends anything. */
window.BoardPack = (function () {
  "use strict";
  var BLUE = "#2158D9", ICE = "#A9BDEB", GOLD = "#F0AE1B", INK = "#0E1B3D", SOFT = "#46527A", LINE = "#DCE4F6", GOOD = "#12805C", BAD = "#C2373B", UP = "#0E6E4E", DN = "#B32A2F", WASH = "#F6F9FF", PALE = "#E9EFFD", CREAM = "#FFF5DB", RULE = "#8A97BC";
  var W = 1280, H = 720, X0 = 56, X1 = 1224, CW = X1 - X0;
  var MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" "), LONG = "January February March April May June July August September October November December".split(" ");
  var WORD = "zero one two three four five six seven eight nine ten eleven twelve".split(" ");

  /* ---------- measuring text ---------- */
  var ctx = document.createElement("canvas").getContext("2d");
  function width(s, f, z) { ctx.font = z + "px mnv-" + f + ", system-ui, sans-serif"; return ctx.measureText(s).width; }
  function wrap(s, f, z, w) {
    var out = [];
    String(s).split(/\n/).forEach(function (part) {
      var line = "";
      part.split(/\s+/).forEach(function (word) {
        if (!word) return;
        while (width(word, f, z) > w) { var k = word.length - 1; while (k > 1 && width(word.slice(0, k), f, z) > w) k--; if (line) { out.push(line); line = ""; } out.push(word.slice(0, k)); word = word.slice(k); }
        var next = line ? line + " " + word : word;
        if (width(next, f, z) > w) { out.push(line); line = word; } else line = next;
      });
      if (line) out.push(line);
    });
    return out;
  }
  function cut(s, f, z, w) { s = String(s); if (width(s, f, z) <= w) return s; while (s.length > 1 && width(s + "…", f, z) > w) s = s.slice(0, -1); return s.replace(/\s+$/, "") + "…"; }

  /* ---------- a page ---------- */
  function Page() { this.o = []; }
  Page.prototype = {
    text: function (s, x, y, z, f, c, a, max) { s = String(s); if (max) s = cut(s, f || "b4", z, max); if (s.trim()) this.o.push({ t: "t", s: s, x: x, y: y, z: z, f: f || "b4", c: c || INK, a: a || "start" }); },
    rect: function (x, y, w, h, c, r, s) { this.o.push({ t: "r", x: x, y: y, w: w, h: h, c: c, r: r || 0, s: s }); },
    line: function (pts, c, w, dash) { this.o.push({ t: "l", p: pts, c: c, w: w || 1, d: dash }); },
    area: function (pts, c) { this.o.push({ t: "a", p: pts, c: c }); },
    dot: function (x, y, r, c, s) { this.o.push({ t: "c", x: x, y: y, r: r, c: c, s: s }); },
    img: function (src, x, y, w, h) { this.o.push({ t: "i", src: src, x: x, y: y, w: w, h: h }); },
    // fits words into a space: the letters get a little smaller before anything is cut
    para: function (s, x, y, w, h, z, f, c) {
      var k = z, L; f = f || "b4";
      for (;;) { L = wrap(s, f, k, w); if (L.length * k * 1.42 <= h || k <= 11) break; k -= .5; }
      var n = Math.max(1, Math.floor(h / (k * 1.42)));
      if (L.length > n) { L = L.slice(0, n); L[n - 1] = cut(L[n - 1] + " …………", f, k, w); }
      for (var i = 0; i < L.length; i++) this.text(L[i], x, y + k + i * k * 1.42, k, f, c);
      return y + L.length * k * 1.42;
    },
    bullets: function (list, x, y, w, h, num) {
      var z = 15, self = this, L;
      for (;;) { var tot = 0; L = list.map(function (s) { var l = wrap(s, "b4", z, w - 20); tot += l.length * z * 1.4 + 7; return l; }); if (tot <= h || z <= 11.5) break; z -= .5; }
      if (tot > h) L = L.map(function (l) { return l.length < 3 ? l : [l[0], cut(l[1] + " …………", "b4", z, w - 20)]; });
      L.forEach(function (l, i) {
        if (num) self.text(i + 1 + ".", x, y + z, z, "b6", BLUE); else self.dot(x + 4, y + z * .68, 2.6, BLUE);
        l.forEach(function (s, j) { self.text(s, x + 20, y + z + j * z * 1.4, z); }); y += l.length * z * 1.4 + 7;
      });
    },
    box: function (title, x, y, w, h, c) { this.rect(x, y, w, h, c || WASH, 12); this.text(title, x + 20, y + 32, 17, "h6", INK, "start", w - 40); },
    status: function (s, x, y, lab) {
      if (!s) { this.text("No target", x, y, 13, "b4", SOFT); return; }
      var col = { g: GOOD, a: GOLD, r: BAD, p: BLUE }[s], k = s === "a" ? INK : "#fff", cx = x + 8, cy = y - 4.5;
      this.dot(cx, cy, 8, col);
      if (s === "g") this.line([[cx - 3.6, cy + .4], [cx - 1, cy + 3], [cx + 3.8, cy - 2.8]], k, 1.8);
      else if (s === "p") this.dot(cx, cy, 2.6, k);
      else if (s === "a") { this.line([[cx, cy - 4], [cx, cy + .8]], k, 1.9); this.dot(cx, cy + 3.8, 1.1, k); }
      else { this.line([[cx - 2.8, cy - 2.8], [cx + 2.8, cy + 2.8]], k, 1.8); this.line([[cx + 2.8, cy - 2.8], [cx - 2.8, cy + 2.8]], k, 1.8); }
      this.text(lab || { g: "On track", a: "Watch", r: "Off track" }[s], x + 22, y, 13, "b6");
    },
    // cols: [{w, a, t}]; rows: {c:[cells], k:"sum|sub|key|mut|head"}; a cell may be {s, c, f, st} for colour, font or status
    table: function (x, y, cols, rows, rh, z) {
      var self = this, px = [], p = x, tw = 0; cols.forEach(function (c) { px.push(p); p += c.w; tw += c.w; });
      var has = cols.some(function (c) { return c.t; });
      if (has) { cols.forEach(function (c, i) { if (c.t) self.text(c.t, c.a === "l" ? px[i] + (i ? 8 : 0) : px[i] + c.w - 8, y + 14, 12.5, "h5", SOFT, c.a === "l" ? "start" : "end", c.w - 6); }); y += 21; this.line([[x, y], [x + tw, y]], RULE, 1.3); }
      rows.forEach(function (r) {
        if (r.k === "key") self.rect(x, y, tw, rh, PALE);
        var b = y + rh / 2 + z * .35;
        if (r.k === "group") { self.text(r.c[0], x, y + rh - 7, 15, "h6", BLUE); self.line([[x, y + rh], [x + tw, y + rh]], RULE, 1); y += rh; return; }
        r.c.forEach(function (v, i) {
          if (v === null || v === undefined || v === "") return; var o = typeof v === "object" ? v : { s: v }, c = cols[i], bold = r.k === "sum" || r.k === "key", l = c.a === "l";
          if (o.draw) { o.draw(px[i], y, c.w, rh); return; }
          if ("st" in o) { self.status(o.st, px[i] + 12, b, o.lab); return; }
          self.text(o.s, l ? px[i] + (i ? 8 : r.k === "sub" ? 14 : r.k === "key" ? 8 : 0) : px[i] + c.w - 8, b, z, o.f || (bold ? "b6" : "b4"), o.c || (r.k === "sub" && !i || r.k === "mut" ? SOFT : INK), l ? "start" : "end", c.w - (i ? 8 : r.k === "sub" ? 18 : 6));
        });
        y += rh; self.line([[x, y], [x + tw, y]], r.k === "sum" ? RULE : LINE, 1);
      });
      return y;
    }
  };

  /* ---------- small sums ---------- */
  var z0 = function (v) { return typeof v === "number" && isFinite(v) ? v : 0; };
  function sum(a, i, j) { var t = 0; for (var k = i; k < j; k++) t += z0(a[k]); return t; }
  function any(a) { return a.some(function (v) { return Array.isArray(v) ? any(v) : typeof v === "number" && v !== 0; }); }
  function side(s, P, O) {
    var q = function (rows, ids) { var o = []; for (var m = 0; m < 12; m++) o.push(ids.reduce(function (t, i) { return t + z0(rows[i][m]); }, 0)); return o; };
    var m2 = function (a, b) { return a.map(function (v, i) { return v - b[i]; }); }, f = function (a) { return a.map(z0); };
    var o = { u: s.u.map(f), pr: s.r.map(f), pc: s.c.map(f), po: s.o.map(f), rev: q(s.r, P), cos: q(s.c, P), op: q(s.o, O), da: f(s.da), int: f(s.int), tax: f(s.tax) };
    o.gp = m2(o.rev, o.cos); o.eb = m2(o.gp, o.op); o.np = m2(m2(m2(o.eb, o.da), o.int), o.tax); o.has = any(o.rev); return o;
  }
  // rounds the parts so that they still add up to the rounded total
  function parts(v, total, k) {
    var R = function (x) { return Math.round(x * k); }, o = v.map(R), gap = R(total) - o.reduce(function (a, b) { return a + b; }, 0), s = gap > 0 ? 1 : -1;
    while (gap) { var b = 0, best = -9; for (var i = 0; i < v.length; i++) { var e = (v[i] * k - o[i]) * s; if (e > best) { best = e; b = i; } } o[b] += s; gap -= s; }
    return o.map(function (x) { return x / k; });
  }

  function build(d, logo) {
    var n = Math.min(12, Math.max(1, Math.round(z0(d.n)) || 1)), fm = Math.min(12, Math.max(1, Math.round(z0(d.first)) || 1)), tol = z0(d.tol) / 100;
    var used = function (names, key) { return names.map(function (_, i) { return i; }).filter(function (i) { return names[i].trim() || [d.act, d.bud, d.ly].some(function (s) { return key.some(function (k) { return any(s[k][i]); }); }); }); };
    var P = used(d.prod, ["r", "c"]), O = used(d.ovh, ["o"]), pn = function (i) { return d.prod[i].trim() || "Product line " + (i + 1); }, on = function (i) { return d.ovh[i].trim() || "Overhead " + (i + 1); };
    var A = side(d.act, P, O), B = side(d.bud, P, O), Y = side(d.ly, P, O), hasB = B.has, hasY = Y.has;
    var mon = function (m, l) { return (l ? LONG : MON)[(fm - 1 + m) % 12]; };
    var big = Math.max(sum(A.rev, 0, 12), sum(B.rev, 0, 12)), dec = big && big < 1000 ? 1 : 0, K = dec ? 10 : 1;
    var T = function (v, k) { return Math.abs(v).toLocaleString("en-US", { minimumFractionDigits: k, maximumFractionDigits: k }); };
    var f = function (v) { return (Math.round(v * K) < 0 ? "−" : "") + T(v, dec); }, sg = function (v) { return (Math.round(v * K) > 0 ? "+" : "") + f(v); }, ab = function (v) { return T(v, dec); };
    var pct = function (v, k) { k = k === undefined ? 1 : k; return !isFinite(v) ? "n/a" : (Number(v.toFixed(k)) < 0 ? "−" : "") + T(v, k) + "%"; }, spct = function (v) { return !isFinite(v) ? "n/a" : (Number(v.toFixed(1)) > 0 ? "+" : "") + pct(v); };
    var rt = function (a, b) { return b ? 100 * a / b : NaN; }, col = function (v) { return Math.round(v * K) > 0 ? UP : Math.round(v * K) < 0 ? DN : INK; };
    var eff = function (v) { return { s: sg(v), c: col(v) }; }, hasFc = n < 12 && A.rev.slice(n).every(function (v) { return v !== 0; });
    var span = n === 1 ? "one month" : WORD[n] + " months", Span = span[0].toUpperCase() + span.slice(1), yr = String(d.year || "").trim(), cur = d.cur.trim(), co = d.co.trim() || "Your company";
    var asAt = mon(n - 1, 1) + (fm === 1 ? (yr ? " " + yr : "") : ""), fy = yr ? (fm === 1 ? yr : "financial year " + yr) : "this year", upto = Span + " to " + asAt + (fm === 1 || !yr ? "" : ", financial year " + yr);
    var checks = [], warn = function (bad, sheet, s) { checks.push({ bad: bad, sheet: sheet, s: s }); };

    /* ---------- checks, in words ---------- */
    if (!A.has) warn(1, "act", "Actual has no revenue yet. Type at least one month.");
    else for (var m = 0; m < n; m++) if (!P.some(function (i) { return typeof d.act.r[i][m] === "number"; })) warn(1, "act", mon(m, 1) + " revenue is missing in Actual.");
    if (A.has) { var nc = []; for (m = 0; m < n; m++) if (A.rev[m] && !A.cos[m] && any(A.cos)) nc.push(mon(m, 1)); if (nc.length) warn(1, "act", nc.join(", ") + ": revenue has no cost of sales in Actual."); if (!any(A.cos)) warn(0, "act", "Actual has no cost of sales, so gross margin shows 100%."); }
    if (!hasB) warn(1, "bud", "Budget is empty. Variance pages need it.");
    else { var mb = []; for (m = 0; m < 12; m++) if (!B.rev[m]) mb.push(mon(m)); if (mb.length) warn(1, "bud", "Budget revenue is missing for " + mb.join(", ") + "."); }
    [["act", "Actual"], ["bud", "Budget"], ["ly", "Last year"]].forEach(function (s) {
      var neg = function (k) { return d[s[0]][k].some(function (r) { return r.some(function (v) { return v < 0; }); }); };
      if (neg("c") || neg("o")) warn(0, s[0], s[1] + " has a cost below zero. Costs should be positive numbers, unless it is a refund."); if (neg("r")) warn(0, s[0], s[1] + " has revenue below zero.");
    });
    if (hasY) { var my = []; for (m = 0; m < 12; m++) if (!Y.rev[m]) my.push(mon(m)); if (my.length) warn(0, "ly", "Last year revenue is missing for " + my.join(", ") + "."); }
    if (n < 12 && A.has && !hasFc) warn(0, "act", "The forecast is not complete. Fill " + mon(n, 1) + (n < 11 ? " to " + mon(11, 1) : "") + " in Actual to add the full-year page.");
    // units are used only when every line has them
    var UN = P.length > 0 && hasB && P.every(function (i) { for (var m = 0; m < n; m++) if ((A.pr[i][m] && !A.u[i][m]) || (B.pr[i][m] && !B.u[i][m])) return false; return true; }) && P.some(function (i) { return any(A.u[i]); });
    if (!UN && hasB && (any(d.act.u) || any(d.bud.u))) warn(0, "act", "Some units are missing in Actual or Budget, so the pack can’t separate price from cost.");

    /* ---------- balance sheet ---------- */
    var L = d.bal, last = n, bal = function (k, m) { return z0(L[k][m]); }, filled = function (m) { return typeof L.cash[m] === "number"; }, hasBal = filled(n), hasOpen = hasBal && filled(0);
    var gapAt = function (m) { return bal("fa", m) + bal("inv", m) + bal("ar", m) + bal("cash", m) - bal("ap", m) - bal("oth", m) - bal("debt", m) - bal("eq", m); }, off = [];
    if (hasBal) { for (m = 0; m <= 12; m++) if (filled(m) && Math.abs(gapAt(m)) > .5 / K) off.push([m, gapAt(m)]);
      if (off.length) warn(1, "bal", "The balance sheet doesn’t balance in " + (off[0][0] ? mon(off[0][0] - 1, 1) : "the opening column") + " (difference " + sg(off[0][1]) + ")" + (off.length > 1 ? " and " + (off.length - 1) + " more" : "") + ".");
      if (!hasOpen) warn(0, "bal", "The opening column of the balance sheet is empty, so the cash page is left out."); }
    else if (any(Object.keys(L).map(function (k) { return L[k]; }))) warn(1, "bal", "Cash is missing for " + mon(n - 1, 1) + " in Balance sheet.");
    else warn(0, "bal", "No balance sheet yet. Add it to get the cash, balance sheet and bank pages.");
    if (hasOpen && bal("eq", n) - bal("eq", 0) - sum(A.np, 0, n) > .5 / K) warn(0, "bal", "Equity rose by " + ab(bal("eq", n) - bal("eq", 0) - sum(A.np, 0, n)) + " more than net profit. If nobody paid in new capital, update the balance sheet to match the new profit.");
    while (hasBal && last < 12 && filled(last + 1)) last++;
    var flow = function (act, bud, arr, m) { var t = 0, c = 0; for (var k = 0; k < 3; k++) { var i = m - k; if (i >= 0) { t += arr[i]; c++; } else if (hasY) { t += (act === "rev" ? Y.rev : Y.cos)[12 + i]; c++; } } return [t, c]; };
    var days = function (v, kind, S, m) { if (typeof v !== "number") return NaN; var x = flow(kind, 0, S[kind], m); return x[0] ? 91 * v / x[0] * x[1] / 3 : NaN; };
    var dz = { ar: "rev", inv: "cos", ap: "cos" }, dayA = function (k, m) { return days(L[k][m + 1], dz[k], A, m); }, dayB = function (k, m) { return hasB ? days(d.bb[k][m + 1], dz[k], B, m) : NaN; };
    var ltm = function (m, S) { return hasY ? sum(S.eb, 0, m + 1) + sum(Y.eb, m + 1, 12) : sum(S.eb, 0, m + 1) * 12 / (m + 1); }, nd = function (m) { return bal("debt", m + 1) - bal("cash", m + 1); };
    var lev = function (m) { var e = ltm(m, A); return e > 0 ? nd(m) / e : nd(m) > 0 ? Infinity : NaN; }, xx = function (v) { return v === Infinity ? "Loss" : isFinite(v) ? (v < 0 ? "Net cash" : v.toFixed(2) + "x") : "n/a"; }, lim = z0(d.lev), minc = typeof d.minc === "number" ? d.minc : null;
    var cash = bal("cash", n), cashB = d.bb.cash[n], hasCB = typeof cashB === "number", debt = hasBal && any(L.debt);

    /* ---------- year to date ---------- */
    var S = function (a) { return sum(a, 0, n); }, rv = S(A.rev), rb = S(B.rev), ry = S(Y.rev), eb = S(A.eb), ebb = S(B.eb), gpA = S(A.gp), gpB = S(B.gp), gmA = rt(gpA, rv), gmB = rt(gpB, rb), op = S(A.op), opB = S(B.op);
    var fE = sum(A.eb, 0, 12), fB = sum(B.eb, 0, 12), fR = sum(A.rev, 0, 12), full = hasFc || n === 12;
    var mark = function (a, b, dir) { if (!isFinite(a) || !isFinite(b) || b === 0 || b === null || a === null) return null; var g = (a - b) / Math.abs(b) * (dir || 1); return g >= -.0005 ? "g" : g >= -tol ? "a" : "r"; };
    var vs = function (v, b, w) { var x = rt(v - b, Math.abs(b)); return Math.abs(x) < .05 || !isFinite(x) ? "on budget" : (b > 0 ? pct(Math.abs(x)) : ab(v - b)) + (x > 0 ? " above " : " below ") + (w || "budget"); };
    var gap = function (v, w) { return Math.round(v * K) === 0 ? "on " + (w || "budget") : ab(v) + (v > 0 ? " above " : " below ") + (w || "budget"); };
    var levMark = function (v) { return !lim || isNaN(v) ? null : v > lim ? "r" : v > lim * .85 ? "a" : "g"; };
    var cashMark = minc !== null && cash < minc ? "r" : hasCB ? mark(cash, cashB) : minc !== null ? (cash < minc * 1.15 ? "a" : "g") : null;
    var burn = -(eb ? (hasOpen && n >= 1 ? (cash - bal("cash", Math.max(0, n - 3))) / Math.min(3, n) : 0) : 0), runway = eb < 0 && burn > 0 ? cash / burn : NaN;
    var list = function (a) { return a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1]; }, cap = function (s) { return s ? s[0].toUpperCase() + s.slice(1) : s; }, num = function (k) { return k <= 12 ? WORD[k] : String(k); };

    /* ---------- what moved profit ---------- */
    var gmr = rb ? gpB / rb : 0, V = P.map(function (i) {
      var ra = S(A.pr[i]), ca = S(A.pc[i]), r0 = S(B.pr[i]), c0 = S(B.pc[i]), tot = ra - ca - r0 + c0;
      if (UN) { var ua = S(A.u[i]), ub = S(B.u[i]), pa = ua ? ra / ua : 0, ka = ua ? ca / ua : 0, pb = ub ? r0 / ub : pa, kb = ub ? c0 / ub : ka; if (!ua) { pa = pb; ka = kb; }
        var vol = (ua - ub) * pb * gmr; return { v: [vol, (ua - ub) * (pb - kb) - vol, (pa - pb) * ua, -(ka - kb) * ua], tot: tot }; }
      var m0 = r0 ? 1 - c0 / r0 : ra ? 1 - ca / ra : 0, vl = (ra - r0) * gmr; return { v: [vl, (ra - r0) * m0 - vl, tot - (ra - r0) * m0], tot: tot };
    });
    var names = UN ? ["Volume", "Product mix", "Selling prices", "Unit costs"] : ["Sales", "Product mix", "Margin rate"], words = UN ? ["Volume", "Product mix", "Selling prices", "Unit costs"] : ["Sales", "Product mix", "The margin rate"];
    var ef = names.map(function (_, j) { return V.reduce(function (t, x) { return t + x.v[j]; }, 0); }), ov = O.map(function (i) { return { i: i, v: S(B.po[i]) - S(A.po[i]) }; }).sort(function (a, b) { return Math.abs(b.v) - Math.abs(a.v); });
    var steps = names.map(function (s, j) { return { s: s, w: words[j], v: ef[j] }; }); ov.slice(0, 3).forEach(function (x) { steps.push({ s: on(x.i), w: on(x.i), v: x.v, o: 1 }); });
    if (ov.length > 3) steps.push({ s: "Other overheads", w: "Other overheads", v: ov.slice(3).reduce(function (t, x) { return t + x.v; }, 0), o: 1 });
    var fix = parts(steps.map(function (x) { return x.v; }), Math.round(eb * K) / K - Math.round(ebb * K) / K, K); steps.forEach(function (x, i) { x.v = fix[i]; }); steps = steps.filter(function (x) { return x.v; });
    var rank = steps.slice().sort(function (a, b) { return a.v - b.v; }), hurt = rank.filter(function (x) { return x.v < 0; }), help = rank.filter(function (x) { return x.v > 0; }).reverse();

    /* ---------- charts ---------- */
    function nice(lo, hi, k) { var r = (hi - lo) / k || 1, e = Math.pow(10, Math.floor(Math.log(r) / Math.LN10)), s = [1, 2, 2.5, 5, 10].map(function (x) { return x * e; }).filter(function (x) { return x >= r - 1e-9; })[0], a = [], t = Math.floor(lo / s) * s; for (; t < hi + s * .999; t += s) a.push(Math.abs(t) < s / 1e6 ? 0 : t); return a; }
    function falls(g, items, x, y, w, h) {
      var run = 0, pts = items.map(function (i) { var a = i.tot ? 0 : run, b = i.tot ? i.v : run + i.v; run = b; return [i, a, b]; }), all = [], lo, hi, note = "";
      pts.forEach(function (p) { all.push(p[2]); if (!p[0].tot) all.push(p[1]); }); lo = Math.min.apply(0, all); hi = Math.max.apply(0, all);
      if (lo > 0 && lo > hi * .45) { var q = nice(0, hi, 8), s = q[1]; lo = Math.max(0, Math.floor((lo - (hi - lo) * .6) / s) * s); if (lo > 0) note = "The chart starts at " + f(lo) + " to make the steps visible."; } else lo = Math.min(0, lo);
      hi = Math.max(hi, 0); var base = y + h - 46, top = y + 26, YY = function (v) { return base - (v - lo) / ((hi - lo) || 1) * (base - top); }, st = w / pts.length, bw = Math.min(st * .62, 96), zero = lo > 0 ? lo : 0;
      pts.forEach(function (p, i) {
        var bx = x + i * st + (st - bw) / 2, a = YY(p[0].tot ? zero : p[1]), b = YY(p[2]), t = Math.min(a, b), ht = Math.max(Math.abs(a - b), 2.5), c = p[0].tot ? BLUE : p[0].v >= 0 ? GOOD : BAD;
        g.rect(bx, t, bw, ht, c, Math.min(3, ht / 2)); if (i < pts.length - 1) g.line([[bx + bw, b], [bx + st, b]], RULE, 1);
        g.text(p[0].tot ? f(p[0].v) : sg(p[0].v), bx + bw / 2, t - 8, 16, "h6", INK, "middle");
        wrap(p[0].s, p[0].tot ? "b6" : "b4", 13.5, st - 6).slice(0, 2).forEach(function (s, j) { g.text(s, bx + bw / 2, base + 21 + j * 16, 13.5, p[0].tot ? "b6" : "b4", p[0].tot ? INK : SOFT, "middle"); });
      });
      g.line([[x, YY(zero)], [x + w, YY(zero)]], RULE, 1); return note;
    }
    // series: {v, c, w, dash, from, tag}
    function lines(g, series, x, y, w, h, o) {
      o = o || {}; var all = []; series.forEach(function (s) { s.v.forEach(function (v) { if (typeof v === "number" && isFinite(v)) all.push(v); }); }); if (o.floor !== undefined && o.floor !== null) all.push(o.floor); if (!all.length) return;
      var lo = Math.min.apply(0, all), hi = Math.max.apply(0, all); if (lo === hi) { lo -= Math.abs(lo) * .1 || 1; hi += Math.abs(hi) * .1 || 1; } if (o.zero) lo = Math.min(0, lo);
      var tk = nice(lo, hi, h < 190 ? 2 : 4), tf = o.tf || function (v) { return T(v, tk[1] - tk[0] < 1 ? 1 : 0); }, sgn = function (v) { return (v < 0 ? "−" : "") + tf(v); }; lo = tk[0]; hi = tk[tk.length - 1];
      var lw = Math.max.apply(0, tk.map(function (v) { return width(sgn(v), "b4", 12); })) + 10, N = o.n || 12, top = y + 14, bot = y + h - 24, rx = x + w - (o.right === undefined ? 50 : o.right), XX = function (i) { return N < 2 ? (x + lw + rx) / 2 : x + lw + i * (rx - x - lw) / (N - 1); }, YY = function (v) { return bot - (v - lo) / (hi - lo) * (bot - top); };
      tk.forEach(function (v) { g.line([[x + lw, YY(v)], [rx, YY(v)]], LINE, 1); g.text(sgn(v), x + lw - 8, YY(v) + 4, 12, "b4", SOFT, "end"); });
      var ev = (rx - x - lw) / N < 30 ? 2 : 1; for (var i = 0; i < N; i++) if (i % ev === 0) g.text(mon(i), XX(i), y + h - 5, 12, "b4", SOFT, "middle");
      if (o.floor !== undefined && o.floor !== null) { g.line([[x + lw, YY(o.floor)], [rx, YY(o.floor)]], BAD, 1.6, [6, 5]); g.text(o.floorName, x + lw + 6, YY(o.floor) + (YY(o.floor) > bot - 20 ? -7 : 17), 12.5, "b6", DN); }
      series.forEach(function (s) {
        var pt = [], e = null; s.v.forEach(function (v, i) { if (typeof v === "number" && isFinite(v) && i < N) { pt.push([XX(i), YY(v)]); e = i; } }); if (!pt.length) return;
        if (pt.length > 1) g.line(pt, s.c, s.w || 3, s.dash); if (s.tag || pt.length === 1) { g.dot(XX(e), YY(s.v[e]), 4.5, s.c, "#fff"); g.text(s.tag || "", XX(e) + 9, YY(s.v[e]) + 5 + (s.dy || 0), 14, "h6"); }
      });
    }
    function legend(g, x, y, l) { l.forEach(function (k) { g.rect(x, y - 7, 18, 5, k[1], 2.5); g.text(k[0], x + 25, y, 13, "b4", SOFT); x += 25 + width(k[0], "b4", 13) + 22; }); }
    function spark(g, v, goal) { return { draw: function (x, y, w, h) { v = v.filter(isFinite); if (v.length < 2) return; var a = v.concat(isFinite(goal) && goal !== null ? [goal] : []), lo = Math.min.apply(0, a), k = Math.max.apply(0, a) - lo || 1, XX = function (i) { return x + 14 + i * (w - 26) / (v.length - 1); }, YY = function (q) { return y + h - 7 - (q - lo) / k * (h - 14); };
      if (a.length > v.length) g.line([[x + 14, YY(goal)], [x + w - 12, YY(goal)]], "#C6CCDC", 1.5); g.line(v.map(function (q, i) { return [XX(i), YY(q)]; }), BLUE, 2); g.dot(XX(v.length - 1), YY(v[v.length - 1]), 3.1, BLUE); } }; }

    /* ---------- pages ---------- */
    var pages = [], STEP = ["Results", "Reasons", "Cash", "Outlook", "Decisions"];
    function page(id, name, step, q, title, draw, com) { pages.push({ id: id, name: name, step: step, q: q, title: title, draw: draw, com: com || "" }); }
    // the foot of a page: what the numbers say, and the company's own comment beside it
    function foot(g, com, say, y, h) {
      var c = (d.com[com] || "").trim(), w = c ? (CW - 22) / 2 : CW; h = h || 86; y = y || 660 - h;
      if (say) { g.rect(X0, y, w, h, WASH, 12); g.text("What the numbers say", X0 + 20, y + 25, 14.5, "h6"); g.para(say, X0 + 20, y + 31, w - 40, h - 38, 14.5); }
      if (c) { var x = say ? X0 + w + 22 : X0, cw = say ? w : CW; g.rect(x, y, cw, h, CREAM, 12); g.text("Our comment", x + 20, y + 25, 14.5, "h6"); g.para(c, x + 20, y + 31, cw - 40, h - 38, 14.5); }
    }
    function sumTitle() {
      if (!hasB) return upto; var g = [["sales", rv, rb], ["profit", eb, ebb]]; if (hasBal && hasCB) g.push(["cash", cash, cashB]); var ah = [], be = [], at = [];
      g.forEach(function (x) { var k = Math.round((x[1] - x[2]) * K), t = Math.abs(rt(x[1] - x[2], Math.abs(x[2]))) < .05; (k === 0 || t ? at : k > 0 ? ah : be).push(x[0]); });
      var is = function (l) { return l.length > 1 || l[0] === "sales" ? " are " : " is "; }, all = g.length === 2 ? "both " : "all ";
      if (ah.length === g.length) return cap(list(ah)) + " are " + all + "ahead of budget"; if (be.length === g.length) return cap(list(be)) + " are " + all + "behind budget"; if (at.length === g.length) return cap(list(at)) + " are on budget";
      if (ah.length && be.length) return cap(list(ah)) + is(ah) + "ahead of budget, but " + list(be) + is(be) + "behind"; if (ah.length) return cap(list(ah)) + is(ah) + "ahead of budget, and " + list(at) + is(at) + "on it"; return cap(list(be)) + is(be) + "behind budget, and " + list(at) + is(at) + "on it";
    }
    var decs = d.dec.filter(function (x) { return x[0].trim(); }), risks = d.risk.filter(function (x) { return x[0].trim(); }), acts = d.acts.filter(function (x) { return x[0].trim(); }), own = d.kpi.filter(function (x) { return x[0].trim() && typeof x[2] === "number"; });

    if (A.has) {
      page("sum", "Summary", 0, "Executive summary", sumTitle(), function (g, y) {
        var t = [["Revenue, " + n + (n > 1 ? " months" : " month"), f(rv), hasB ? cap(vs(rv, rb)) : "", hasB ? mark(rv, rb) : null], ["Gross margin", pct(gmA), hasB ? "Budget " + pct(gmB) : "", hasB ? mark(gmA, gmB) : null], ["EBITDA, " + n + (n > 1 ? " months" : " month"), f(eb), hasB ? sg(eb - ebb) + " against budget" : "", hasB ? mark(eb, ebb) : null]];
        if (hasBal) t.push(["Cash, end of " + mon(n - 1, 1), f(cash), [hasCB ? "Budget " + f(cashB) : "", minc !== null ? "minimum " + f(minc) : ""].filter(Boolean).join(", "), cashMark]);
        if (isFinite(runway)) t.push(["Runway", runway.toFixed(runway < 10 ? 1 : 0) + " months", "Cash ÷ average use in three months", runway < 6 ? "r" : runway < 12 ? "a" : "g"]); else if (debt && isFinite(lev(n - 1))) t.push(["Net debt to EBITDA", xx(lev(n - 1)), lim ? "Bank limit " + lim.toFixed(2) + "x" : "", levMark(lev(n - 1))]);
        else t.push(["Net profit, " + n + (n > 1 ? " months" : " month"), f(S(A.np)), hasB ? sg(S(A.np) - S(B.np)) + " against budget" : "", hasB ? mark(S(A.np), S(B.np)) : null]);
        if (full) t.push([n === 12 ? "Full-year net profit" : "Full-year EBITDA", f(n === 12 ? sum(A.np, 0, 12) : fE), hasB ? "Budget " + f(n === 12 ? sum(B.np, 0, 12) : fB) : "", hasB ? mark(n === 12 ? sum(A.np, 0, 12) : fE, n === 12 ? sum(B.np, 0, 12) : fB) : null]);
        var w = (CW - 14 * (t.length - 1)) / t.length;
        t.forEach(function (c, i) { var x = X0 + i * (w + 14), z = 32; g.rect(x, y, w, 142, "#fff", 12, LINE); g.text(c[0], x + 16, y + 28, 13, "b4", SOFT, "start", w - 26); while (width(c[1], "h6", z) > w - 30 && z > 15) z--; g.text(c[1], x + 16, y + 65, z, "h6"); wrap(c[2], "b4", 12.5, w - 28).slice(0, 2).forEach(function (s, j) { g.text(s, x + 16, y + 86 + j * 16, 12.5, "b4", SOFT); }); if (c[3]) g.status(c[3], x + 16, y + 126); });
        var by = y + 162, com = (d.com.sum || "").trim(), bh = com ? 222 : 306, bw = (CW - 44) / 3, a = [];
        a.push("Revenue is " + f(rv) + (hasB ? ", which is " + gap(rv - rb) : "") + (hasY && ry ? " and " + pct(Math.abs(rt(rv - ry, ry))) + (rv >= ry ? " higher" : " lower") + " than last year" : "") + ".");
        a.push("Gross margin is " + pct(gmA) + (hasB ? " against a budget of " + pct(gmB) : "") + "."); a.push("EBITDA is " + f(eb) + (hasB ? ", which is " + gap(eb - ebb) : "") + ".");
        if (hasOpen) a.push("Cash " + (Math.round((cash - bal("cash", 0)) * K) === 0 ? "has not moved" : (cash < bal("cash", 0) ? "fell by " : "rose by ") + ab(cash - bal("cash", 0))) + " since the start of the year.");
        g.box("What happened", X0, by, bw, bh); g.bullets(a, X0 + 20, by + 44, bw - 40, bh - 54);
        var why = []; if (hasB) { hurt.slice(0, 2).forEach(function (s) { why.push(s.w + " took " + ab(s.v) + " from profit."); }); help.slice(0, 2).forEach(function (s) { why.push(s.w + " added " + ab(s.v) + "."); }); }
        if (hasBal && isFinite(dayB("ar", n - 1))) { var dd = Math.round(dayA("ar", n - 1)) - Math.round(dayB("ar", n - 1)); if (dd) why.push("Customers take " + Math.round(dayA("ar", n - 1)) + " days to pay, " + Math.abs(dd) + (dd > 0 ? " more" : " fewer") + " than planned."); }
        g.box("Why it happened", X0 + bw + 22, by, bw, bh); g.bullets(why.length ? why : ["Add a budget to see what moved profit."], X0 + bw + 42, by + 44, bw - 40, bh - 54);
        var ask = decs.length ? decs.map(function (x) { return x[0].trim().replace(/\.?$/, "."); }) : t.filter(function (c) { return c[3] === "r" || c[3] === "a"; }).map(function (c) { return c[0].replace(/, .*/, "") + ": " + c[1] + ". " + c[2] + "."; });
        g.box(decs.length ? "What we ask of the board" : "What to watch", X0 + 2 * (bw + 22), by, bw, bh, CREAM); g.bullets(ask.length ? ask : ["Every main number is on track."], X0 + 2 * (bw + 22) + 20, by + 44, bw - 40, bh - 54, decs.length > 0);
        if (com) foot(g, "sum", "", by + bh + 14, 660 - by - bh - 14);
      }, "sum");

      /* key measures */
      var ms = function (fn) { var o = []; for (var i = 0; i < n; i++) o.push(fn(i)); return o; }, kpis = [], cashK = [], ownK = [];
      var kp = function (nm, a, b, l, tr, goal, st, fm) { return { nm: nm, a: fm(a), b: isFinite(b) ? fm(b) : "–", l: isFinite(l) ? fm(l) : "–", tr: tr, goal: goal, st: st }; }, d0 = function (v) { return isFinite(v) ? String(Math.round(v)) : "–"; };
      if (hasY && ry) kpis.push(kp("Revenue growth on last year", rt(rv - ry, ry), hasB ? rt(rb - ry, ry) : NaN, NaN, ms(function (i) { return Y.rev[i] ? rt(A.rev[i] - Y.rev[i], Y.rev[i]) : NaN; }), null, hasB ? mark(rv, rb) : null, pct));
      var ra = function (nm, k, dir) { kpis.push(kp(nm, rt(S(A[k]), rv), hasB ? rt(S(B[k]), rb) : NaN, hasY ? rt(S(Y[k]), ry) : NaN, ms(function (i) { return rt(A[k][i], A.rev[i]); }), hasB ? rt(S(B[k]), rb) : null, hasB ? mark(rt(S(A[k]), rv), rt(S(B[k]), rb), dir) : null, pct)); };
      ra("Gross margin", "gp", 1); ra("EBITDA margin", "eb", 1); ra("Overheads to revenue", "op", -1); ra("Net profit margin", "np", 1);
      if (hasBal) {
        cashK.push({ nm: "Cash", a: f(cash), b: hasCB ? f(cashB) : "–", l: "–", tr: ms(function (i) { return filled(i + 1) ? bal("cash", i + 1) : NaN; }), goal: null, st: cashMark });
        [["Days customers take to pay", "ar", -1], ["Days of stock", "inv", -1], ["Days we take to pay suppliers", "ap", 0]].forEach(function (x) { if (any(L[x[1]])) { var a = dayA(x[1], n - 1), b = dayB(x[1], n - 1); cashK.push(kp(x[0], a, b, NaN, ms(function (i) { return dayA(x[1], i); }), b, x[2] ? mark(Math.round(a), Math.round(b), -1) : null, d0)); } });
        if (hasOpen && eb > 0) { var wc = function (i) { return bal("ar", 0) - bal("ar", i) + bal("inv", 0) - bal("inv", i) + bal("ap", i) - bal("ap", 0) + bal("oth", i) - bal("oth", 0); }; cashK.push(kp("EBITDA turned into cash", rt(eb + wc(n), eb), NaN, NaN, ms(function (i) { return sum(A.eb, 0, i + 1) > 0 ? rt(sum(A.eb, 0, i + 1) + wc(i + 1), sum(A.eb, 0, i + 1)) : NaN; }), null, null, function (v) { return pct(v, 0); })); }
        if (debt) cashK.push(kp("Net debt to EBITDA", lev(n - 1), NaN, NaN, ms(lev), null, levMark(lev(n - 1)), xx)); if (isFinite(runway)) cashK.push(kp("Runway, months", runway, NaN, NaN, [], null, runway < 6 ? "r" : runway < 12 ? "a" : "g", function (v) { return v.toFixed(1); }));
      }
      own.forEach(function (k) { var u = k[1].trim(), fo = function (v) { return typeof v !== "number" ? NaN : v; }, sh = function (v) { var s = (v < 0 ? "−" : "") + Math.abs(v).toLocaleString("en-US", { maximumFractionDigits: 2 }); return u === "%" ? s + "%" : u ? s + " " + u : s; }, dir = { higher: 1, lower: -1 }[k[5].trim().toLowerCase()]; ownK.push(kp(k[0], k[2], fo(k[3]), fo(k[4]), [], null, dir ? mark(k[2], fo(k[3]), dir) : null, sh)); });
      var rated = kpis.concat(cashK, ownK).filter(function (k) { return k.st; }), bad = rated.filter(function (k) { return k.st === "r"; }).length, allK = kpis.length + cashK.length + ownK.length;
      page("kpi", "Key measures", 1, "How did we do?", !rated.length ? "Our key measures for " + span : bad ? cap(num(bad)) + " of the " + num(rated.length) + " measures with a target " + (bad === 1 ? "is" : "are") + " off track" : "No key measure is off track", function (g, y) {
        var two = allK > 6, cw = two ? (CW - 44) / 2 : CW;
        var rows = function (h, l) { return l.length ? [{ k: "group", c: [h] }].concat(l.map(function (k) { return { c: [k.nm, { s: k.a, f: "b6" }, k.b, k.l, spark(g, k.tr, k.goal), { st: k.st }] }; })) : []; };
        var tb = function (x, l, rh) { var ly = l.some(function (r) { return r.k !== "group" && r.c[3] !== "–"; }), cs = [{ w: cw - (ly ? 192 : 128) - 162, a: "l", t: " " }, { w: 64, t: "Actual" }, { w: 64, t: "Budget" }, { w: 64, t: "Last year" }, { w: 62, t: "Trend" }, { w: 100, a: "l", t: "  Status" }]; if (!ly) { cs.splice(3, 1); l = l.map(function (r) { return r.k === "group" ? r : { c: r.c.slice(0, 3).concat(r.c.slice(4)) }; }); } g.table(x, y, cs, l, rh, 14); };
        var lft = rows("Growth and profit", kpis), rgt = rows("Cash and debt", cashK), ow = rows("Our own measures", ownK); if (!two) lft = lft.concat(rgt, ow); else if (rgt.length) lft = lft.concat(ow); else rgt = ow;
        var mx = Math.max(lft.length, two ? rgt.length : 0), rh = Math.min(36, (535 - y) / mx); tb(X0, lft, rh); if (two && rgt.length) tb(X0 + cw + 44, rgt, rh);
        var gd = rated.filter(function (k) { return k.st === "r"; }).map(function (k) { return k.nm; }); foot(g, "kpi", (gd.length ? "Off track: " + gd.join(", ") + ". " : "") + "“Watch” means up to " + pct(tol * 100, tol * 100 % 1 ? 1 : 0) + " worse than budget" + (lim && debt ? ", or close to the bank limit" : "") + ". The blue line is the monthly trend and the grey line is the budget.");
      }, "kpi");

      /* profit and loss */
      var me = A.eb[n - 1] - B.eb[n - 1];
      page("pl", "Profit against budget", 1, "How did we do?", !hasB ? "EBITDA is " + f(eb) + " for " + span : n === 1 ? "EBITDA for " + mon(0, 1) + " is " + f(eb) + ", which is " + gap(eb - ebb) : "EBITDA was " + gap(me) + " in " + mon(n - 1, 1) + ", and is " + gap(eb - ebb) + " for the year so far", function (g, y) {
        var blocks = n === 1 ? [[0, 1, mon(0, 1)]].concat(full ? [[0, 12, "Full year"]] : []) : [[n - 1, n, mon(n - 1, 1)], [0, n, Span + " to " + mon(n - 1, 1)]], nw = 200, gp = 22, bw = (CW - nw - gp * (blocks.length - 1)) / blocks.length, cs = [{ w: nw, a: "l" }];
        var hd = ["Actual"].concat(hasB ? ["Budget", "Effect", "Change"] : [], hasY ? ["Last year"] : []);
        blocks.forEach(function (b, i) { var x = X0 + nw + i * (bw + gp); g.text(b[2], x + 30, y + 13, 14, "h6"); hd.forEach(function (h, j) { cs.push({ w: bw / hd.length + (i && !j ? gp : 0), t: h }); }); });
        var row = function (nm, k, fn, s) { var c = [nm]; blocks.forEach(function (b) { var a = sum(fn(A), b[0], b[1]), q = sum(fn(B), b[0], b[1]); c.push(f(a)); if (hasB) c.push(f(q), eff((a - q) * (s || 1)), q ? spct(rt(a - q, Math.abs(q))) : "–"); if (hasY) c.push({ s: f(sum(fn(Y), b[0], b[1])), c: SOFT }); }); return { k: k, c: c }; }, ky = function (k) { return function (s) { return s[k]; }; };
        var rows = (P.length > 1 ? P.map(function (i) { return row(pn(i), "sub", function (s) { return s.pr[i]; }); }) : []).concat([row("Revenue", "sum", ky("rev")), row("Cost of sales", "", ky("cos"), -1), row("Gross profit", "sum", ky("gp"))], O.length > 1 ? O.map(function (i) { return row(on(i), "sub", function (s) { return s.po[i]; }, -1); }) : [], [row("Overheads", "sum", ky("op"), -1), row("EBITDA", "key", ky("eb")), row("Depreciation", "sub", ky("da"), -1), row("Interest", "sub", ky("int"), -1), row("Tax", "sub", ky("tax"), -1), row("Net profit", "sum", ky("np"))]);
        var c = (d.com.pl || "").trim(), end = c ? 575 : 630; g.table(X0, y + 18, cs, rows, Math.min(25, (end - y - 39) / rows.length), 13.5);
        if (c) foot(g, "pl", "", 586, 74); else if (hasB) g.text("“Effect” is the effect on profit: plus is good and minus is bad. “Change” compares actual with budget.", X0, 655, 12.5, "b4", SOFT);
      }, "pl");

      /* products */
      if (P.length) { var pv = P.map(function (i, j) { return { i: i, t: V[j].tot, g: S(A.pr[i]) - S(A.pc[i]) }; }).sort(function (a, b) { return a.t - b.t; }), lo = pv[0], hi = pv[pv.length - 1];
        page("prod", "Products and services", 1, "How did we do?", !hasB || P.length === 1 ? (P.length === 1 ? pn(P[0]) + " earned a gross profit of " + f(pv[0].g) : pn(pv.slice().sort(function (a, b) { return b.g - a.g; })[0].i) + " earns the most gross profit") : Math.round(lo.t * K) < 0 && Math.round(hi.t * K) > 0 ? pn(hi.i) + " earned " + ab(hi.t) + " more gross profit than planned, but " + pn(lo.i) + " earned " + ab(lo.t) + " less" : Math.round(lo.t * K) < 0 ? pn(lo.i) + " is furthest behind: gross profit is " + gap(lo.t) : Math.round(hi.t * K) > 0 ? pn(hi.i) + " leads: gross profit is " + gap(hi.t) : "Every product line earned its budgeted gross profit", function (g, y) {
          legend(g, X0, y + 8, [["Actual", BLUE]].concat(hasB ? [["Budget", ICE]] : [])); y += 22; var k = P.length, gp = 18, w = (CW - gp * (k - 1)) / k, h = 548 - y;
          P.forEach(function (i, j) { var x = X0 + j * (w + gp), r = S(A.pr[i]), r0 = S(B.pr[i]), m1 = rt(r - S(A.pc[i]), r), m0 = rt(r0 - S(B.pc[i]), r0), z = k > 3 ? 21 : 27, h2 = x + 20 + (w - 40) * .54; g.box(pn(i), x, y, w, h);
            g.text("Revenue", x + 20, y + 58, 13, "b4", SOFT); g.text(f(r), x + 20, y + 87, z, "h6"); g.text("Gross margin", h2, y + 58, 13, "b4", SOFT, "start", x + w - h2 - 8); g.text(pct(m1), h2, y + 87, z, "h6");
            if (hasB) { g.text(sg(r - r0) + (k > 3 ? "" : " against budget"), x + 20, y + 107, 13, "b4", col(r - r0), "start", h2 - x - 24); if (isFinite(m0) && isFinite(m1)) { var dm = Number((m1 - m0).toFixed(1)); g.text((dm > 0 ? "+" : dm < 0 ? "−" : "") + Math.abs(dm).toFixed(1) + " points", h2, y + 107, 13, "b4", dm > 0 ? UP : dm < 0 ? DN : INK); } }
            lines(g, (hasB ? [{ v: B.pr[i].slice(0, n), c: ICE, w: 2.5 }] : []).concat([{ v: A.pr[i].slice(0, n), c: BLUE, tag: k > 3 ? " " : f(A.pr[i][n - 1]) }]), x + 14, y + 122, w - 28, h - 132, { n: n, right: k > 3 ? 14 : 24 + width(f(A.pr[i][n - 1]), "h6", 14) }); });
          var top = pv.slice().sort(function (a, b) { return S(A.pr[b.i]) - S(A.pr[a.i]); })[0]; foot(g, "prod", pn(top.i) + " brings " + pct(rt(S(A.pr[top.i]), rv), 0) + " of revenue and " + pct(rt(top.g, gpA), 0) + " of gross profit. Charts show monthly revenue. Each has its own scale and may not start at zero.");
        }, "prod"); }

      /* bridge */
      if (hasB) {
        var nh = hurt.length, title;
        if (Math.round((eb - ebb) * K) < 0) title = hurt[0].w + " took " + ab(hurt[0].v) + (nh > 1 ? " and " + (hurt[1].w === "Selling prices" || hurt[1].w === "Unit costs" || hurt[1].w === "Product mix" || hurt[1].w === "Volume" || hurt[1].w === "Sales" ? hurt[1].w.toLowerCase() : hurt[1].w) + " " + ab(hurt[1].v) : "") + (help.length ? ", more than the gains could give back" : " from profit");
        else if (Math.round((eb - ebb) * K) > 0) title = help[0].w + " added " + ab(help[0].v) + ", which helped put EBITDA " + gap(eb - ebb); else title = steps.length ? "Gains and losses cancel out, and EBITDA is on budget" : "EBITDA is on budget, and no cost or product moved it";
        page("bridge", "What moved EBITDA", 2, Math.round((eb - ebb) * K) < 0 ? "Why did profit fall behind?" : "Why did profit move?", title, function (g, y) {
          var items = [{ s: "Budget EBITDA", v: ebb, tot: 1 }].concat(steps, [{ s: "Actual EBITDA", v: eb, tot: 1 }]), note = falls(g, items, X0, y, CW, 345), by = y + 362, c = (d.com.bridge || "").trim(), k = c ? 3 : 2, w = (CW - 22 * (k - 1)) / k, h = 634 - by;
          var ln = function (l, v) { return l.length ? l.slice(0, 4).map(function (s) { return s.w + " " + sg(s.v); }).join(", ") + (l.length > 4 ? ", and " + num(l.length - 4) + " smaller" : "") + ". Together: " + sg(l.reduce(function (t, s) { return t + s.v; }, 0)) + "." : v; };
          g.box("What helped", X0, by, w, h); g.para(ln(help, "Nothing added to profit against budget."), X0 + 20, by + 40, w - 40, h - 48, 14.5); g.box("What hurt", X0 + w + 22, by, w, h); g.para(ln(hurt, "Nothing took profit away against budget."), X0 + w + 42, by + 40, w - 40, h - 48, 14.5);
          if (c) { g.box("Our comment", X0 + 2 * (w + 22), by, w, h, CREAM); g.para(c, X0 + 2 * (w + 22) + 20, by + 40, w - 40, h - 48, 14.5); }
          g.text(upto + ". " + note, X0, 654, 12.5, "b4", SOFT);
        }, "bridge");
      }

      /* overheads */
      if (O.length) { var od = op - opB; page("ovh", "Overheads", 2, "What did we spend?", !hasB ? "Overheads are " + f(op) + ", or " + pct(rt(op, rv)) + " of revenue" : Math.round(od * K) === 0 ? "Overheads are on budget at " + f(op) : "Overheads are " + ab(od) + (od > 0 ? " over budget" : " under budget") + (function () { var t = ov.filter(function (x) { return od > 0 ? x.v < 0 : x.v > 0; })[0]; return t && O.length > 1 ? ", led by " + on(t.i) : ""; })(), function (g, y) {
        var tw = 690, cs = [{ w: 230, a: "l", t: " " }, { w: 92, t: "Actual" }].concat(hasB ? [{ w: 92, t: "Budget" }, { w: 92, t: "Effect" }, { w: 92, t: "Change" }] : [], hasY ? [{ w: 92, t: "Last year" }] : []);
        var row = function (nm, k, a, b, l) { return { k: k, c: [nm, f(a)].concat(hasB ? [f(b), eff(b - a), b ? spct(rt(a - b, b)) : "–"] : [], hasY ? [{ s: f(l), c: SOFT }] : []) }; };
        g.table(X0, y, cs, O.map(function (i) { return row(on(i), "", S(A.po[i]), S(B.po[i]), S(Y.po[i])); }).concat([row("Overheads", "key", op, opB, S(Y.op))]), 42, 15);
        g.box("Overheads by month", X0 + tw + 30, y, CW - tw - 30, 372); legend(g, X0 + tw + 50, y + 56, [["Actual", BLUE]].concat(hasB ? [["Budget", ICE]] : [])); lines(g, (hasB ? [{ v: B.op.slice(0, n), c: ICE, w: 2.5 }] : []).concat([{ v: A.op.slice(0, n), c: BLUE, tag: f(A.op[n - 1]) }]), X0 + tw + 46, y + 68, CW - tw - 62, 292, { n: n, right: 24 + width(f(A.op[n - 1]), "h6", 14) });
        foot(g, "ovh", "Overheads take " + pct(rt(op, rv)) + " of revenue" + (hasB ? " against a budget of " + pct(rt(opB, rb)) : "") + (hasY && ry ? " and " + pct(rt(S(Y.op), ry)) + " last year" : "") + "." + (hasB && od > 0 && rt(op, rv) < rt(opB, rb) ? " They rose more slowly than sales." : ""));
      }, "ovh"); }

      /* cash */
      if (hasOpen) {
        var c0 = bal("cash", 0), D = function (k) { return bal(k, n) - bal(k, 0); }, cf = [{ s: "EBITDA", v: eb }, { s: "Customers", v: -D("ar") }, { s: "Stock", v: -D("inv") }, { s: "Suppliers and others owed", v: D("ap") + D("oth") }, { s: "Tax and interest", v: -S(A.tax) - S(A.int) }, { s: "Equipment and projects", v: -(D("fa") + S(A.da)) }, { s: D("debt") > 0 ? "New loans" : "Loans repaid", v: D("debt") }, { s: "Dividends and equity", v: D("eq") - S(A.np) }, { s: "Does not balance", v: gapAt(n) - gapAt(0) }];
        var fx = parts(cf.map(function (x) { return x.v; }), Math.round(cash * K) / K - Math.round(c0 * K) / K, K); cf.forEach(function (x, i) { x.v = fx[i]; }); cf = cf.filter(function (x) { return x.v; }); var wk = -D("ar") - D("inv") + D("ap") + D("oth");
        page("cash", "Cash", 3, "Is our cash safe?", Math.round((cash - c0) * K) === 0 ? "Cash is unchanged at " + f(cash) : "Cash " + (cash < c0 ? "fell" : "rose") + " by " + ab(cash - c0) + " to " + f(cash) + (hasCB ? ", which is " + gap(cash - cashB) : minc !== null ? ", which is " + gap(cash - minc, "the minimum") : ""), function (g, y) {
          var note = falls(g, [{ s: "Opening cash", v: c0, tot: 1 }].concat(cf, [{ s: mon(n - 1, 1) + " cash", v: cash, tot: 1 }]), X0, y, CW, 372), t = cf.slice().sort(function (a, b) { return a.v - b.v; })[0];
          foot(g, "cash", (Math.round(wk * K) < 0 ? "Customers, stock and suppliers together used " + ab(wk) + " of cash. " : Math.round(wk * K) > 0 ? "Customers, stock and suppliers together released " + ab(wk) + " of cash. " : "") + (t && t.v < 0 ? "The largest use was " + t.s.toLowerCase().replace("ebitda", "the loss at EBITDA level") + ", " + ab(t.v) + ". " : "") + (minc !== null ? "Cash is " + gap(cash - minc, "the agreed minimum") + "." : ""), 0, 92); if (note) g.text(note, X0, y + 388, 12.5, "b4", SOFT);
        }, "cash");
      }
      if (hasBal) {
        var da = dayA("ar", n - 1), db = dayB("ar", n - 1), dg = Math.round(da) - Math.round(db);
        page("bal", "Balance sheet", 3, "Is our cash safe?", off.some(function (x) { return x[0] === n; }) ? "The balance sheet does not balance yet" : !isFinite(da) || !bal("ar", n) ? "What we own and what we owe" : "Customers take " + Math.round(da) + " days to pay" + (!isFinite(db) ? "" : dg === 0 ? ", as planned" : ", " + Math.abs(dg) + (dg > 0 ? " more" : " fewer") + " than planned"), function (g, y) {
          var bbv = function (k) { return d.bb[k] && typeof d.bb[k][n] === "number" ? f(d.bb[k][n]) : "–"; }, cs = [{ w: 236, a: "l", t: " " }].concat(hasOpen ? [{ w: 96, t: "Opening" }] : [], [{ w: 96, t: mon(n - 1, 1) }], hasOpen ? [{ w: 96, t: "Change" }] : [], [{ w: 96, t: "Budget" }]);
          var r = function (nm, k) { return { c: [nm].concat(hasOpen ? [f(bal(k, 0))] : [], [f(bal(k, n))], hasOpen ? [sg(bal(k, n) - bal(k, 0))] : [], [bbv(k)]) }; }, tt = function (nm, ks) { var q = function (m) { return ks.reduce(function (t, k) { return t + bal(k, m); }, 0); }; return { k: "sum", c: [nm].concat(hasOpen ? [f(q(0))] : [], [f(q(n))], hasOpen ? [sg(q(n) - q(0))] : []) }; };
          g.table(X0, y, cs, [r("Fixed and other assets", "fa"), r("Stock", "inv"), r("Owed by customers", "ar"), r("Cash", "cash"), tt("What we own", ["fa", "inv", "ar", "cash"]), r("Owed to suppliers", "ap"), r("Other amounts owed", "oth"), r("Bank loans", "debt"), r("Shareholders’ equity", "eq"), tt("What we owe, plus equity", ["ap", "oth", "debt", "eq"])], 34, 14.5);
          var x = X0 + 650, w = CW - 650, t3 = [["Customers pay in", "ar"], ["Stock is held for", "inv"], ["We pay suppliers in", "ap"]].filter(function (q) { return isFinite(dayA(q[1], n - 1)) && bal(q[1], n); }), tw = (w - 14 * (t3.length - 1)) / (t3.length || 1);
          t3.forEach(function (q, i) { var tx = x + i * (tw + 14), b = dayB(q[1], n - 1); g.rect(tx, y, tw, 104, "#fff", 12, LINE); g.text(q[0], tx + 14, y + 26, 13, "b4", SOFT, "start", tw - 20); g.text(Math.round(dayA(q[1], n - 1)) + " days", tx + 14, y + 60, 25, "h6", INK, "start", tw - 20); if (isFinite(b)) g.text("Budget " + Math.round(b), tx + 14, y + 84, 13, "b4", SOFT); });
          if (t3.length && n > 1) { var c2 = [BLUE, GOLD, "#8A97BC"]; g.box("Days by month", x, y + 122, w, 240); legend(g, x + 20, y + 176, t3.map(function (q, i) { return [{ ar: "Customers", inv: "Stock", ap: "Suppliers" }[q[1]], c2[i]]; })); lines(g, t3.map(function (q, i) { return { v: ms(function (m) { return dayA(q[1], m); }), c: c2[i], tag: " " }; }), x + 14, y + 186, w - 28, 170, { n: n, right: 20 }); }
          var one = rv / (n * 365 / 12); foot(g, "bal", bal("ar", n) ? "One day less to collect from customers would release about " + f(one) + " of cash." + (isFinite(db) && dg > 0 ? " Back at the planned " + Math.round(db) + " days, that is about " + f(one * dg) + "." : "") : "Days compare each balance with the last three months of sales or costs.");
        }, "bal");
      }

      /* outlook */
      if (full && hasB) page("fc", "Full-year forecast", 4, "Where are we heading?", "The year " + (n === 12 ? "finished" : "should finish") + " with EBITDA of " + f(fE) + ", which is " + gap(fE - fB), function (g, y) {
        legend(g, X0, y + 8, [["Actual", BLUE]].concat(n < 12 ? [["Forecast", GOLD]] : [], [["Budget", ICE]])); var h = 210, top = y + 40, hi = Math.max.apply(0, A.eb.concat(B.eb, [0])), low = Math.min.apply(0, A.eb.concat(B.eb, [0])), base = top + h, YY = function (v) { return base - (v - low) / ((hi - low) || 1) * (low < 0 ? h - 18 : h) - (low < 0 ? 18 : 0); }, st = CW / 12;
        for (var i = 0; i < 12; i++) [[B.eb[i], ICE, 0], [A.eb[i], i < n ? BLUE : GOLD, 1]].forEach(function (b) { var bw = 32, x = X0 + i * st + (st - 66) / 2 + b[2] * 34, a = YY(Math.max(0, b[0])), ht = Math.max(1.5, Math.abs(YY(b[0]) - YY(0))); g.rect(x, a, bw, ht, b[1], Math.min(3, ht / 2)); if (b[2]) g.text(f(b[0]), x + bw / 2, b[0] < 0 ? a + ht + 14 : a - 6, 12.5, "h6", INK, "middle"); });
        g.line([[X0, YY(0)], [X1, YY(0)]], RULE, 1); for (i = 0; i < 12; i++) g.text(mon(i), X0 + i * st + st / 2, base + 22, 13, "b4", SOFT, "middle");
        var cs = [{ w: 260, a: "l", t: " " }, { w: 150, t: n + (n > 1 ? " months actual" : " month actual") }, { w: 150, t: n < 12 ? "Forecast to year end" : " " }, { w: 130, t: "Full year" }, { w: 120, t: "Budget" }, { w: 120, t: "Effect" }, { w: 118, t: "Change" }].concat(hasY ? [{ w: 120, t: "Last year" }] : []);
        var r = function (nm, k, q, s) { var a = sum(A[q], 0, 12), b = sum(B[q], 0, 12); return { k: k, c: [nm, f(S(A[q])), n < 12 ? f(a - S(A[q])) : "", { s: f(a), f: "b6" }, f(b), eff((a - b) * (s || 1)), b ? spct(rt(a - b, Math.abs(b))) : "–"].concat(hasY ? [{ s: f(sum(Y[q], 0, 12)), c: SOFT }] : []) }; };
        g.table(X0, base + 34, cs, [r("Revenue", "", "rev"), r("Gross profit", "", "gp"), r("Overheads", "", "op", -1), r("EBITDA", "key", "eb"), r("Net profit", "", "np")], 23, 14);
        var need = (fB - S(A.eb)) / (12 - n); foot(g, "fc", n < 12 ? "The " + (n === 11 ? "last month needs" : "last " + num(12 - n) + " months need") + " EBITDA of " + f(need) + (n < 11 ? " a month" : "") + " to reach the budget. The forecast has " + f((fE - S(A.eb)) / (12 - n)) + "." : "Revenue for the year is " + f(fR) + ", which is " + vs(fR, sum(B.rev, 0, 12)) + ".", 582, 78);
      }, "fc");
      if (hasBal && last > 1 && (minc !== null || (debt && lim))) {
        var cs2 = [], lowM = n, e2 = last - 1; for (m = n; m <= last; m++) { if (bal("cash", m) < bal("cash", lowM)) lowM = m; } for (m = 0; m < 12; m++) cs2.push(filled(m + 1) ? bal("cash", m + 1) : null);
        var lv = lev(n - 1), lvE = lev(e2), endOk = last > n && hasFc, room = debt && lim && isFinite(lv) ? ltm(n - 1, A) - nd(n - 1) / lim : NaN, brk = [], t2 = last > n ? " until " + mon(e2, 1) : "";
        if (minc !== null && bal("cash", lowM) < minc) brk.push("cash falls below the minimum in " + mon(lowM - 1, 1)); if (debt && lim && (lv > lim || (endOk && lvE > lim))) brk.push("net debt passes the bank limit");
        page("room", "Limits and what-if", 4, "How much room do we have?", brk.length ? cap(list(brk)) : (minc !== null ? "Cash stays above " + f(minc) + t2 : "") + (isFinite(room) && nd(n - 1) > 0 ? (minc !== null ? ", and " : "") + "EBITDA could fall " + ab(room) + " before we break the bank limit" : "") || "We stay inside our limits", function (g, y) {
          var w = 690; g.box("Cash by month", X0, y, w, 262); legend(g, X0 + 150, y + 32, [["Actual", BLUE]].concat(last > n ? [["Forecast", GOLD]] : [], any(d.bb.cash) ? [["Budget", ICE]] : [])); var fc = cs2.map(function (v, i) { return i >= n - 1 ? v : null; });
          lines(g, [{ v: d.bb.cash.slice(1), c: ICE, w: 2.5 }].concat(last > n ? [{ v: fc, c: GOLD, tag: f(bal("cash", last)) }] : [], [{ v: cs2.map(function (v, i) { return i < n ? v : null; }), c: BLUE, tag: last > n ? "" : f(cash) }]), X0 + 14, y + 44, w - 28, 210, { floor: minc, floorName: "Minimum " + f(minc || 0), right: 30 + width(f(bal("cash", last)), "h6", 14) });
          var x = X0 + w + 22, rw = CW - w - 22, rs = [], ok = function (v) { return { st: v ? "g" : "r", lab: v ? "Above" : "Below" }; }; if (minc !== null) rs.push({ c: ["Lowest cash, " + mon(lowM - 1, 1), f(bal("cash", lowM)), "min. " + f(minc), ok(bal("cash", lowM) >= minc)] }); if (debt) { rs.push({ c: ["Net debt to EBITDA, now", xx(lv), lim ? lim.toFixed(2) + "x" : "–", { st: levMark(lv) }] }); if (endOk) rs.push({ c: ["Net debt to EBITDA, " + mon(e2), xx(lvE), lim ? lim.toFixed(2) + "x" : "–", { st: levMark(lvE) }] }); if (isFinite(room)) rs.push({ c: ["EBITDA can fall by", room > 0 ? f(room) : "0", "", ""] }); }
          g.table(x, y, [{ w: rw - 282, a: "l", t: "Our limits" }, { w: 86, t: "Result" }, { w: 90, t: "Limit" }, { w: 106, a: "l", t: " " }], rs, 40, 13.5);
          if (!hasY && debt) g.para("Without last year, EBITDA for 12 months is estimated from the year so far.", x, y + 228, rw, 34, 12.5, "b4", SOFT);
          var yy = y + 280;
          if (hasFc && last === 12) {
            var rR = fR - rv, rG = sum(A.gp, n, 12), rO = sum(A.op, n, 12), ce = bal("cash", 12), de = bal("debt", 12), d10 = -10 * (A.rev[9] + A.rev[10] + A.rev[11]) / 91, left = 12 - n, tail = left === 1 ? "in the last month" : "in the last " + num(left) + " months";
            var wr = function (nm, e, c, k) { var E = fE + e, C = ce + c, l = E > 0 ? (de - C) / E : de > C ? Infinity : 0; return { k: k, c: [nm, e ? eff(e) : "–", f(E), f(C)].concat(minc !== null ? [ok(C >= minc)] : [], debt && lim ? [xx(l), { st: l > lim ? "r" : "g", lab: l > lim ? "Broken" : "Inside" }] : []) }; };
            g.table(X0, yy, [{ w: 400, a: "l", t: "What if, " + tail }, { w: 130, t: "Effect on EBITDA" }, { w: 130, t: "Full-year EBITDA" }, { w: 130, t: "Year-end cash" }].concat(minc !== null ? [{ w: 120, a: "l", t: "  Minimum" }] : [], debt && lim ? [{ w: 138, t: "Net debt to EBITDA" }, { w: 120, a: "l", t: "  Bank limit" }] : []), [wr("Today’s forecast", 0, 0, "sum"), wr("Sales are 5% lower", -.05 * rG, -.05 * rG), wr("Gross margin is 2 points lower", -.02 * rR, -.02 * rR), wr("Overheads are 5% higher", -.05 * rO, -.05 * rO), wr("Customers pay 10 days later", 0, d10)], 25, 13.5); yy += 150;
          }
          var c = (d.com.room || "").trim(), s = hasFc && last === 12 ? "Each what-if stands alone, before any tax effect. Costs of sales follow sales." : ""; if (c) foot(g, "room", "", Math.min(yy + 10, 590), 660 - Math.min(yy + 10, 590)); else if (s) g.text(s, X0, yy + 20, 12.5, "b4", SOFT);
        }, "room");
      }

      /* decisions */
      var lvl = { high: 3, medium: 2, low: 1 }, lev2 = function (s) { return lvl[String(s).trim().toLowerCase()] || 0; };
      if (risks.length) { var rs2 = risks.map(function (r) { return { r: r, k: lev2(r[1]) * lev2(r[2]) }; }).sort(function (a, b) { return b.k - a.k; }), hg = rs2.filter(function (x) { return x.k >= 6; }).length;
        page("risk", "Risks", 5, "What must we decide?", (risks.length === 1 ? "We watch one risk" : "We watch " + num(risks.length) + " risks") + (hg ? ", and " + num(hg) + (hg === 1 ? " needs" : " need") + " attention now" : ", and none is urgent"), function (g, y) {
          var c = (d.com.risk || "").trim(), rh = Math.min(74, ((c ? 560 : 640) - y - 21) / rs2.length), xs = [X0, X0 + 46, X0 + 410, X0 + 530, X0 + 650, X0 + 1040], hs = ["", "Risk", "How likely", "How much it hurts", "What we do about it", "Owner"];
          hs.forEach(function (h, i) { g.text(h, xs[i], y + 14, 12.5, "h5", SOFT, "start", i === 3 ? 116 : 300); }); y += 21; g.line([[X0, y], [X1, y]], RULE, 1.3);
          rs2.forEach(function (x, i) { var mid = y + rh / 2, put = function (s, px, w, ft) { var L = wrap(s, ft || "b4", 14.5, w).slice(0, 3); L.forEach(function (t, j) { g.text(t, px, mid + 5 + (j - (L.length - 1) / 2) * 19, 14.5, ft || "b4"); }); }, chip = function (s, px) { var v = lev2(s); if (!v) return; g.rect(px, mid - 13, 82, 26, ["", "#DFF0E9", CREAM, "#F9DEDF"][v], 13); g.text(["", "Low", "Medium", "High"][v], px + 41, mid + 5, 13.5, "b6", INK, "middle"); };
            g.dot(X0 + 14, mid, 13, INK); g.text(i + 1, X0 + 14, mid + 5, 13.5, "h6", "#fff", "middle"); put(x.r[0], xs[1], 340, "b6"); chip(x.r[1], xs[2]); chip(x.r[2], xs[3]); put(x.r[3], xs[4], 370); put(x.r[4], xs[5], 120); y += rh; g.line([[X0, y], [X1, y]], LINE, 1); });
          if (c) foot(g, "risk", "", 574, 86);
        }, "risk"); }
      if (decs.length || acts.length) { var dn = acts.filter(function (a) { return a[3].trim().toLowerCase() === "done"; }).length;
        page("dec", "Decisions and actions", 5, "What must we decide?", decs.length ? "We ask the board for " + num(decs.length) + (decs.length === 1 ? " decision" : " decisions") + (acts.length ? ", and " + (dn ? num(dn) : "none") + " of " + num(acts.length) + " earlier actions " + (dn === 1 ? "is" : "are") + " done" : "") : cap(dn ? num(dn) : "none") + " of " + num(acts.length) + " actions " + (dn === 1 ? "is" : "are") + " done", function (g, y) {
          var c = (d.com.dec || "").trim(), end = c ? 562 : 650, lw = decs.length && acts.length ? 600 : CW;
          if (decs.length) { var h = Math.min(150, (end - y - 12 * (decs.length - 1)) / decs.length); decs.forEach(function (x, i) { var t = y + i * (h + 12), tx = X0 + 66; g.rect(X0, t, lw, h, CREAM, 12); g.dot(X0 + 34, t + 32, 17, GOLD); g.text(i + 1, X0 + 34, t + 38, 17, "h6", INK, "middle"); var q = g.para(x[0], tx, t + 14, lw - 84 - (x[3] ? 110 : 0), 44, 16.5, "h6"); if (x[3]) g.text(x[3], X0 + lw - 18, t + 32, 13, "b4", SOFT, "end", 110); var left = t + h - q - 10; if (left > 16) g.para([x[1], x[2]].filter(Boolean).join(" "), tx, q + 4, lw - 84, left, 14); }); }
          if (acts.length) { var x = decs.length ? X0 + lw + 30 : X0, w = X1 - x, rh = Math.min(50, (end - y - 21) / acts.length), px = [x, x + w - 262, x + w - 170, x + w - 96]; ["Earlier actions", "Owner", "Due", "  Status"].forEach(function (s, i) { g.text(s, px[i], y + 14, 12.5, "h5", SOFT); }); y += 21; g.line([[x, y], [X1, y]], RULE, 1.3);
            acts.forEach(function (a) { var mid = y + rh / 2, L = wrap(a[0], "b4", 14, w - 276).slice(0, 2), s = a[3].trim().toLowerCase(); L.forEach(function (t, j) { g.text(t, x, mid + 5 + (j - (L.length - 1) / 2) * 17, 14); }); g.text(a[1], px[1], mid + 5, 13.5, "b4", INK, "start", 86); g.text(a[2], px[2], mid + 5, 13.5, "b4", INK, "start", 70);
              if (s === "done" || s === "on track" || s === "late") g.status(s === "late" ? "r" : s === "done" ? "g" : "p", px[3], mid + 5, cap(s)); else if (a[3]) g.text(a[3], px[3], mid + 5, 13, "b6", INK, "start", 96); y += rh; g.line([[x, y], [X1, y]], LINE, 1); }); }
          if (c) foot(g, "dec", "", 576, 84);
        }, "dec"); }

      /* details */
      page("mon", "Results by month", 6, "Details", "Results by month, " + fy, function (g, y) {
        var mw = 70, cs = [{ w: CW - 13 * mw - 8, a: "l", t: " " }]; for (var i = 0; i < 12; i++) cs.push({ w: mw, t: mon(i) }); cs.push({ w: mw + 8, t: "Year" }); var upTo = full ? 12 : n;
        if (n < 12 && full) g.rect(X0 + cs[0].w + n * mw, y, (12 - n) * mw, 21, CREAM);
        var r = function (nm, k, a, fn, tot) { var c = [nm]; fn = fn || f; for (var i = 0; i < 12; i++) c.push(i < (a.to || upTo) && isFinite(a[i]) && a[i] !== null ? fn(a[i]) : ""); c.push({ s: tot !== undefined ? tot : fn(sum(a, 0, a.to || upTo)), f: "b6" }); return { k: k, c: c }; }, all = function (a) { a = a.slice(); a.to = 12; return a; };
        var rows = (P.length > 1 ? P.map(function (i) { return r(pn(i), "sub", A.pr[i]); }) : []).concat([r("Revenue", "sum", A.rev)], hasB ? [r("Budget", "mut", all(B.rev))] : [], [r("Gross profit", "sum", A.gp), r("Gross margin", "mut", A.rev.map(function (v, i) { return rt(A.gp[i], v); }), pct, pct(rt(sum(A.gp, 0, upTo), sum(A.rev, 0, upTo))))], O.length > 1 ? O.map(function (i) { return r(on(i), "sub", A.po[i]); }) : [], [r("Overheads", "sum", A.op), r("EBITDA", "key", A.eb)], hasB ? [r("Budget", "mut", all(B.eb))] : [], [r("Net profit", "sum", A.np)]);
        if (hasBal) { var ca = cs2row(); rows.push(r("Closing cash", "", ca, f, f(bal("cash", last)))); }
        g.table(X0, y, cs, rows, Math.min(25, (628 - y) / rows.length), Math.max(f(big).length > 9 ? 10 : 12.5, 10)); g.text(n < 12 && full ? mon(n, 1) + (n < 11 ? " to " + mon(11, 1) : "") + ", under the gold heading, " + (n < 11 ? "are" : "is") + " the forecast." : "", X0, 655, 12.5, "b4", SOFT);
      });
      function cs2row() { var a = []; for (var i = 0; i < 12; i++) a.push(filled(i + 1) ? bal("cash", i + 1) : NaN); a.to = 12; return a; }
      page("how", "How it is worked out", 6, "Details", "How these numbers are worked out", function (g, y) {
        var w = (CW - 30) / 2, def = [["EBITDA", "Profit before interest, tax and depreciation"], ["Gross margin", "Gross profit divided by revenue"]].concat(hasB ? UN ? [["Volume", "More or fewer units, at the budget gross margin"], ["Product mix", "Selling more of a line that earns more or less"], ["Selling prices", "Change in price per unit, times units sold"], ["Unit costs", "Change in cost per unit, times units sold"]] : [["Sales", "More or less revenue, at the budget gross margin"], ["Product mix", "Selling more of a line that earns more or less"], ["Margin rate", "Change in the margin of each line. Add units sold to split price from cost"]] : [], hasBal ? [["Days", "Balance ÷ last three months of sales or costs × 91"], ["Net debt", "Bank loans less cash"]] : [], [["Effect", "Plus is good for profit, minus is bad"]]);
        g.box("What the measures mean", X0, y, w, 470); var yy = y + 48; def.forEach(function (p) { g.text(p[0], X0 + 20, yy + 14, 14.5, "b6"); yy = Math.max(yy + 26, g.para(p[1], X0 + 160, yy, w - 180, 42, 14.5) + 8); });
        var x = X0 + w + 30, bad = checks.filter(function (c) { return c.bad; }), rs = bad.length ? bad.slice(0, 5).map(function (c) { return [c.s, "r"]; }) : [[cap(span) + " of actual results are complete", "g"]].concat(hasB ? [["The budget has all 12 months", "g"], ["The steps add up to the EBITDA gap of " + sg(eb - ebb), "g"]] : [], hasBal ? [["The balance sheet balances in every month", "g"]] : [], hasOpen ? [["The cash steps arrive at the cash in the balance sheet", "g"]] : []);
        g.box("Automatic checks", x, y, w, 250); yy = y + 50; rs.forEach(function (c) { var k = g.o.length; g.status(c[1], x + 20, yy + 14); g.o.splice(k + (c[1] === "g" ? 2 : 3), 1); yy = g.para(c[0], x + 48, yy, w - 68, 42, 14.5) + 10; });
        g.box("Basis", x, y + 270, w, 200); g.para("The figures come from " + co + " and are not audited." + (cur ? " Money is in " + cur + "." : "") + " The headings and the boxes called “What the numbers say” are written automatically from the figures. The comments are the company’s own.", x + 20, y + 312, w - 40, 90, 14.5); g.text("Made with the free board pack maker at marginovaai.com", x + 20, y + 444, 14, "b6", BLUE);
      });
    }

    /* ---------- cover, header and footer ---------- */
    var out = [], steps2 = STEP.filter(function (_, i) { return pages.some(function (p) { return p.step === i + 1; }); }), C = new Page();
    C.rect(0, 0, W, H, "#12398F");
    [["#fff", [[10, 36], [48, 36], [48, 180], [10, 180]]], ["#fff", [[152, 6], [190, 6], [190, 180], [152, 180]]], [ICE, [[54, 36], [97, 88], [97, 146], [54, 94]]], [GOLD, [[103, 88], [146, 22], [146, 80], [103, 146]]]].forEach(function (s) { C.area(s[1].map(function (p) { return [720 + (p[0] - 10) * 2.75, 225 + p[1] * 2.75]; }), s[0]); });
    if (logo) { var k = Math.min(230 / logo.w, 84 / logo.h); C.rect(64, 48, logo.w * k + 36, logo.h * k + 28, "#fff", 12); C.img(logo.src, 82, 62, logo.w * k, logo.h * k); }
    if (d.sample) { C.rect(64, 196, 150, 32, GOLD, 6); C.text("Sample figures", 139, 217, 15, "h6", INK, "middle"); }
    C.text("Board pack", 62, 318, 84, "h6", "#fff"); var cy = 372; wrap(co, "h5", 30, 600).slice(0, 2).forEach(function (s) { C.text(s, 64, cy, 30, "h5", "#fff"); cy += 38; }); C.text(upto, 64, cy, 19, "b4", "#DCE6FF"); if (cur) C.text("Money in " + cur, 64, cy + 30, 19, "b4", "#DCE6FF"); C.text("Made with the free board pack maker at marginovaai.com", 64, 672, 14, "b4", "#DCE6FF");
    out.push({ id: "cover", name: "Cover", title: "Cover", com: "", o: C.o });
    pages.forEach(function (p, i) {
      var g = new Page(), x = X1; g.rect(0, 0, W, H, "#fff");
      if (logo) { var k = Math.min(190 / logo.w, 34 / logo.h); g.img(logo.src, X0, 43 - logo.h * k / 2, logo.w * k, logo.h * k); } else g.text(co, X0, 49, 18, "h6", "#12398F", "start", 520);
      for (var j = steps2.length - 1; j >= 0; j--) { var s = steps2[j], si = STEP.indexOf(s) + 1, tw = width(s, "h5", 13), w = tw + 46, cu = p.step === si; x -= w; if (cu) g.rect(x, 27, w, 32, BLUE, 16); g.dot(x + 16, 43, 10, cu ? GOLD : p.step > si ? ICE : PALE); g.text(j + 1, x + 16, 47, 11.5, "h5", cu || p.step > si ? INK : BLUE, "middle"); g.text(s, x + 33, 47.5, 13, "h5", cu ? "#fff" : SOFT); x -= 4; }
      g.text(p.q, X0, 92, 15, "h5", BLUE); var z = 28, L; for (;;) { L = wrap(p.title, "h6", z, CW); if (L.length < 2 || z <= 23) break; z--; } L = L.slice(0, 2); L.forEach(function (s, j) { g.text(s, X0, 125 + j * z * 1.18, z, "h6"); });
      p.draw(g, 146 + (L.length - 1) * z * 1.18);
      if (pages[i + 1]) { g.text("Next: " + pages[i + 1].name.toLowerCase().replace("ebitda", "EBITDA"), X0, 694, 13, "b4", BLUE); } g.text(co + (d.sample ? ". Sample with made-up figures" : "") + (cur ? ", " + cur : ""), X1 - 50, 694, 12, "b4", SOFT, "end", 640); g.text(i + 2, X1, 694, 14, "h6", INK, "end");
      out.push({ id: p.id, name: p.name, title: p.title, com: p.com, o: g.o });
    });
    return { pages: out, checks: checks, name: co + " board pack" + (A.has ? ", " + mon(n - 1) + (yr ? " " + yr : "") : ""), mon: mon };
  }

  /* ---------- on screen ---------- */
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, ""); }, q = function (v) { return Math.round(v * 100) / 100; };
  function svg(p) {
    return '<svg viewBox="0 0 1280 720" role="img" aria-label="' + esc(p.title) + '">' + p.o.map(function (o) {
      if (o.t === "t") return '<text x="' + q(o.x) + '" y="' + q(o.y) + '" font-size="' + o.z + '" fill="' + o.c + '"' + (o.a !== "start" ? ' text-anchor="' + o.a + '"' : "") + ' font-family="mnv-' + o.f + ', system-ui, sans-serif">' + esc(o.s) + "</text>";
      if (o.t === "r") return '<rect x="' + q(o.x) + '" y="' + q(o.y) + '" width="' + q(o.w) + '" height="' + q(o.h) + '" rx="' + o.r + '" fill="' + o.c + '"' + (o.s ? ' stroke="' + o.s + '"' : "") + "/>";
      if (o.t === "c") return '<circle cx="' + q(o.x) + '" cy="' + q(o.y) + '" r="' + o.r + '" fill="' + o.c + '"' + (o.s ? ' stroke="' + o.s + '" stroke-width="2"' : "") + "/>";
      if (o.t === "i") return '<image href="' + esc(o.src) + '" x="' + q(o.x) + '" y="' + q(o.y) + '" width="' + q(o.w) + '" height="' + q(o.h) + '"/>';
      var P = "M" + o.p.map(function (a) { return q(a[0]) + " " + q(a[1]); }).join("L");
      return o.t === "a" ? '<path d="' + P + 'Z" fill="' + o.c + '"/>' : '<path d="' + P + '" fill="none" stroke="' + o.c + '" stroke-width="' + o.w + '" stroke-linecap="round" stroke-linejoin="round"' + (o.d ? ' stroke-dasharray="' + o.d.join(" ") + '"' : "") + "/>";
    }).join("") + "</svg>";
  }

  /* ---------- the PDF, with real text ---------- */
  function pdf(res, fonts, chars, JsPDF) {
    var k = .75, doc = new JsPDF({ unit: "pt", format: [W * k, H * k], orientation: "landscape", compress: true }), ok = {}; chars.split("").forEach(function (c) { ok[c] = 1; });
    Object.keys(fonts).forEach(function (f) { doc.addFileToVFS(f + ".ttf", fonts[f]); doc.addFont(f + ".ttf", f, "normal"); });
    doc.setProperties({ title: res.name, creator: "Marginova board pack maker" });
    res.pages.forEach(function (p, i) {
      if (i) doc.addPage([W * k, H * k], "landscape"); doc.outline.add(null, p.id === "cover" ? "Cover" : p.title, { pageNumber: i + 1 });
      p.o.forEach(function (o) {
        if (o.t === "t") {
          if (o.s.split("").every(function (c) { return ok[c]; })) { doc.setFont(o.f, "normal"); doc.setFontSize(o.z * k); doc.setTextColor(o.c); doc.text(o.s, o.x * k, o.y * k, { align: o.a === "middle" ? "center" : o.a === "end" ? "right" : "left" }); return; }
          // letters outside our fonts, such as Arabic or Tamil, go in as a sharp picture
          var w = Math.ceil(width(o.s, o.f, o.z)) + 4, h = Math.ceil(o.z * 1.7), c = document.createElement("canvas"), r = 4; c.width = w * r; c.height = h * r; var x = c.getContext("2d"); x.scale(r, r); x.font = o.z + "px mnv-" + o.f + ", system-ui, sans-serif"; x.fillStyle = o.c; x.direction = "ltr"; x.textAlign = "left"; x.fillText(o.s, 2, o.z * 1.2);
          doc.addImage(c.toDataURL("image/png"), "PNG", (o.x - 2 - (o.a === "middle" ? w / 2 - 2 : o.a === "end" ? w - 4 : 0)) * k, (o.y - o.z * 1.2) * k, w * k, h * k, undefined, "FAST"); return;
        }
        if (o.t === "r") { doc.setFillColor(o.c); if (o.s) { doc.setDrawColor(o.s); doc.setLineWidth(k); doc.setLineDashPattern([], 0); } var st = o.s ? "FD" : "F"; if (o.r) doc.roundedRect(o.x * k, o.y * k, o.w * k, o.h * k, Math.min(o.r, o.w / 2, o.h / 2) * k, Math.min(o.r, o.w / 2, o.h / 2) * k, st); else doc.rect(o.x * k, o.y * k, o.w * k, o.h * k, st); return; }
        if (o.t === "c") { doc.setFillColor(o.c); if (o.s) { doc.setDrawColor(o.s); doc.setLineWidth(2 * k); doc.setLineDashPattern([], 0); } doc.circle(o.x * k, o.y * k, o.r * k, o.s ? "FD" : "F"); return; }
        if (o.t === "i") { doc.addImage(o.src, "PNG", o.x * k, o.y * k, o.w * k, o.h * k, "logo", "FAST"); return; }
        var v = []; for (var j = 1; j < o.p.length; j++) v.push([(o.p[j][0] - o.p[j - 1][0]) * k, (o.p[j][1] - o.p[j - 1][1]) * k]);
        if (o.t === "a") { doc.setFillColor(o.c); doc.lines(v, o.p[0][0] * k, o.p[0][1] * k, [1, 1], "F", true); return; }
        doc.setDrawColor(o.c); doc.setLineWidth(o.w * k); doc.setLineCap("round"); doc.setLineJoin("round"); doc.setLineDashPattern(o.d ? o.d.map(function (a) { return a * k; }) : [], 0); doc.lines(v, o.p[0][0] * k, o.p[0][1] * k, [1, 1], "S", false);
      });
    });
    return doc.output("blob");
  }
  return { build: build, svg: svg, pdf: pdf };
})();
