/* The home page: figures that settle into the Marginova M, an agent that runs in front of the visitor,
   the list of agents, the course rail and "find the mistake".
   The agents are the ones in agents.js. They use finance rules in the visitor's browser and call no AI service. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var make = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  var calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- the M, drawn in figures ---------- */
  var stage = $("#stage"), canvas = $("#figures"), field = null;
  if (canvas && canvas.getContext) field = (function () {
    var g = canvas.getContext("2d"), W, H, dots = [], sheet, cell = 20, ratio, mode = "m", raf = 0, seen = true, moving = 0, mouse = null, lastFlip = 0, HUE = ["#2158D9", "#8FB0F7", "#F0AE1B"];
    /* the shapes of the logo, in a box 482 wide and 466 high */
    var part = function (x, y) {
      if (x < 102) return y > 80 ? 0 : -1;
      if (x > 380) return 0;
      if (x > 118 && x < 233) { var a = 80 + (x - 118) * 139 / 115; return y > a && y < a + 155 ? 1 : -1; }
      if (x > 249 && x < 364) { var t = (x - 249) / 115; return y > 219 * (1 - t) && y < 374 - 171 * t ? 2 : -1; }
      return -1;
    };
    var draw = function () { /* every digit in every colour, drawn once */
      sheet = document.createElement("canvas"); sheet.width = 10 * cell * ratio; sheet.height = 3 * cell * ratio;
      var s = sheet.getContext("2d"); s.scale(ratio, ratio); s.font = "700 15px Outfit, sans-serif"; s.textAlign = "center"; s.textBaseline = "middle";
      HUE.forEach(function (c, r) { s.fillStyle = c; for (var i = 0; i < 10; i++) s.fillText(i, (i + 0.5) * cell, (r + 0.55) * cell); });
    };
    var layout = function () {
      var first = !dots.length; W = canvas.clientWidth; H = canvas.clientHeight; if (!W || !H) return;
      ratio = Math.min(2, window.devicePixelRatio || 1); canvas.width = W * ratio; canvas.height = H * ratio; draw();
      var k = Math.min(W / 482, H / 466) * 0.98, ox = (W - 482 * k) / 2, oy = H - 466 * k, sx = 11.5, sy = 14.5, pts = [];
      for (var y = sy / 2; y < 466 * k - 5; y += sy) for (var x = sx / 2; x < 482 * k; x += sx) { var h = part(x / k, y / k); if (h > -1) pts.push([ox + x, oy + y, h]); }
      /* the same digits as rows of a ledger: groups of three, in columns */
      var perRow = Math.ceil(pts.length / Math.floor(H / 23)), pitch = W / perRow;
      dots = pts.map(function (p, i) {
        var row = Math.floor(i / perRow), col = i % perRow, o = dots[i] || { n: Math.floor(Math.random() * 10) };
        o.mx = p[0]; o.my = p[1]; o.h = p[2]; o.lx = (Math.floor(col / 4) * 4 + (col % 4) * 0.72 + 0.6) * pitch; o.ly = row * 23 + 14; o.wait = p[0] / W * 520 + Math.random() * 260;
        if (first) { o.x = o.lx; o.y = o.ly; } else if (!raf) { o.x = mode === "m" ? o.mx : o.lx; o.y = mode === "m" ? o.my : o.ly; } return o;
      });
      wake();
    };
    var start = 0;
    var paint = function (now) {
      raf = 0; if (!seen || document.hidden) return;
      var t = now - start, busy = false; g.setTransform(ratio, 0, 0, ratio, 0, 0); g.clearRect(0, 0, W, H);
      if (now - lastFlip > 130) { lastFlip = now; for (var f = 0; f < 5; f++) { var q = dots[Math.floor(Math.random() * dots.length)]; if (q) q.n = (q.n + 1 + Math.floor(Math.random() * 8)) % 10; } }
      for (var i = 0; i < dots.length; i++) {
        var d = dots[i], tx = mode === "m" ? d.mx : d.lx, ty = mode === "m" ? d.my : d.ly;
        if (mouse && mode === "m") { var ax = d.mx - mouse[0], ay = d.my - mouse[1], r = Math.sqrt(ax * ax + ay * ay) || 1; if (r < 70) { tx += ax / r * (70 - r) * 0.55; ty += ay / r * (70 - r) * 0.55; } }
        if (t > d.wait) { d.x += (tx - d.x) * 0.095; d.y += (ty - d.y) * 0.095; }
        if (Math.abs(tx - d.x) + Math.abs(ty - d.y) > 0.4) busy = true;
        g.drawImage(sheet, d.n * cell * ratio, d.h * cell * ratio, cell * ratio, cell * ratio, d.x - cell / 2, d.y - cell / 2, cell, cell);
      }
      /* full speed while figures travel, then slow ticks that only change a few digits */
      if (busy) raf = requestAnimationFrame(paint); else { clearTimeout(moving); moving = setTimeout(function () { if (!raf) raf = requestAnimationFrame(paint); }, 140); }
    };
    var wake = function () {
      if (calm) { g.setTransform(ratio, 0, 0, ratio, 0, 0); g.clearRect(0, 0, W, H); dots.forEach(function (d) { g.drawImage(sheet, d.n * cell * ratio, d.h * cell * ratio, cell * ratio, cell * ratio, d.mx - cell / 2, d.my - cell / 2, cell, cell); }); return; }
      if (!raf) raf = requestAnimationFrame(paint);
    };
    var to = function (m) { mode = m; start = performance.now(); wake(); };
    var begin = function () { start = performance.now() + 500; layout(); };
    if (document.fonts && document.fonts.load) document.fonts.load("700 15px Outfit").then(begin, begin); else begin();
    var size; window.addEventListener("resize", function () { clearTimeout(size); size = setTimeout(function () { if (canvas.clientWidth !== W || canvas.clientHeight !== H) layout(); }, 150); });
    if (window.IntersectionObserver) new IntersectionObserver(function (e) { seen = e[0].isIntersecting; if (seen) wake(); }).observe(canvas);
    document.addEventListener("visibilitychange", wake);
    stage.addEventListener("pointermove", function (e) { if (e.pointerType === "touch") return; var b = canvas.getBoundingClientRect(); mouse = [e.clientX - b.left, e.clientY - b.top]; wake(); });
    stage.addEventListener("pointerleave", function () { mouse = null; wake(); });
    return { to: to };
  })();

  /* ---------- say what you need, and an agent does it ---------- */
  var form = $("#do"), input = $("#do-what"), card = $("#work");
  if (form && card) (function () {
    var STOP = " a an the is are am be been do does did how what when where which who why can could should would will i we you me my our your it its of to in on for with and or if at from this that many have has get need want tell help please find show make give about some any there not no ";
    var SAME = [["customer", "client", "buyer"], ["late", "overdue", "unpaid", "owe", "chase"], ["supplier", "vendor"], ["bill", "invoice"], ["twice", "duplicate", "double"], ["stock", "inventory"], ["salary", "payroll", "wage"], ["hire", "hiring", "recruit", "employee"], ["sale", "revenue", "turnover"], ["runway", "survive", "burn"], ["price", "pricing", "charge"], ["loan", "borrow", "debt"], ["explain", "commentary", "variance"], ["forecast", "predict", "projection"], ["reconcile", "match"], ["fraud", "suspicious", "odd"], ["learn", "study", "practise", "practice", "exam"], ["invest", "investor", "fundraise", "funding"]];
    var stem = function (w) { var x = w.replace(/ies$/, "y").replace(/(ing|ed|er|es|s)$/, function (m) { return w.length - m.length > 3 ? "" : m === "s" && w.length > 3 ? "" : m; }); return x.length > 3 ? x.replace(/e$/, "") : x; };
    var canon = {}; SAME.forEach(function (l) { l.forEach(function (w) { canon[stem(w)] = stem(l[0]); }); });
    var words = function (t) { return t.toLowerCase().replace(/[\u2019']/g, "").split(/[^a-z0-9]+/).filter(function (w) { return w && STOP.indexOf(" " + w + " ") < 0; }).map(function (w) { var s = stem(w); return canon[s] || s; }); };
    var bag = function (t) { var o = {}; words(t).forEach(function (w) { o[w] = 1; }); return o; };
    var also = JSON.parse(form.getAttribute("data-also")), A = null, index = null, waiting = [], turn = 0, touched = false, sayBox = $("#do-say");

    var load = function (then) {
      if (A) return then(); waiting.push(then); if (waiting.length > 1) return;
      var s = document.createElement("script"); s.src = form.getAttribute("data-src");
      s.onload = function () { A = window.MNV_AGENTS; index = A.list.map(function (a) { return { a: a, n: bag(a.name), l: bag(a.line), m: bag(also[a.team] + " " + a.inputs.map(function (i) { return i.label; }).join(" ")) }; }); waiting.splice(0).forEach(function (f) { f(); }); };
      s.onerror = function () { waiting = []; sayBox.textContent = "The agents did not load. Check your connection and try again."; s.remove(); };
      document.body.appendChild(s);
    };
    /* the way people say common jobs. Anything else is matched on the words in each agent */
    var SAID = [[/out of cash|cash (last|left)|runway|survive|burn/i, "runway-agent"], [/chat ?gpt|copilot|gemini|ai (answer|wrote|said|output)|hallucinat/i, "ai-output-checker"], [/(late|slow|overdue) (customer|client|payer|invoice)|chase|owes? us|unpaid/i, "overdue-ranker"], [/loan|borrow|repay/i, "loan-agent"], [/\bbudget\b(?!.*(phas|month))/i, "driver-budget"], [/cash (flow|forecast)|13.week/i, "cash-forecaster"], [/(set|raise|change|right).*price|price (my|our|a)|how much.*charge/i, "price-setter"], [/bank.*(match|ledger|rec)|reconcil/i, "bank-matcher"], [/variance|commentary|explain.*(month|result)/i, "commentary-writer"], [/board/i, "board-questions"]];
    var pick = function (q) {
      var said = SAID.filter(function (x) { return x[0].test(q); })[0], hit = said && A.list.filter(function (a) { return a.id === said[1]; })[0]; if (hit) return hit;
      var want = Object.keys(bag(q)), best = null; if (!want.length) return null;
      var idf = want.map(function (w) { var n = index.filter(function (x) { return x.n[w] || x.l[w] || x.m[w]; }).length; return n ? Math.log(1 + index.length / n) : 0; });
      index.forEach(function (x) { var s = 0; want.forEach(function (w, i) { s += idf[i] * (x.n[w] ? 2.2 : x.l[w] ? 1.5 : x.m[w] ? 0.7 : 0); }); if (s > 0 && (!best || s > best.s)) best = { a: x.a, s: s }; });
      return best && best.s > 1.6 ? best.a : null;
    };
    var bars = function (b) {
      var v = b.map(function (x) { return x[1]; }), hi = Math.max.apply(0, v.concat(0)), lo = Math.min.apply(0, v.concat(0)), sp = hi - lo || 1, min = Math.min.apply(0, v), box = make("div", "minibars"); box.setAttribute("aria-hidden", "true");
      b.forEach(function (x, i) { var c = make("div", x[1] === min ? "lowest" : ""), p = make("p"), bar = make("i"), h = Math.max(1, Math.abs(x[1]) / sp * 100), base = -lo / sp * 100; bar.style.cssText = "height:" + h + "%;bottom:" + (x[1] < 0 ? base - h : base) + "%;animation-delay:" + i * 35 + "ms"; p.appendChild(bar); c.appendChild(p); c.appendChild(make("span", "", x[0])); box.appendChild(c); });
      return box;
    };
    var table = function (t) {
      var e = make("table"), h = make("thead"), r = make("tr"), b = make("tbody"), n = Math.min(4, t.cols.length); e.appendChild(make("caption", "", t.cap));
      var num = t.cols.map(function (c, i) { return t.rows.every(function (x) { return /^[+\u2212-]?[\d,.]*\s?[%xh]?$/.test(x[i]); }); });
      t.cols.slice(0, n).forEach(function (c, i) { var th = make("th", i && !num[i] ? "tx" : "", c); th.scope = "col"; r.appendChild(th); }); h.appendChild(r); e.appendChild(h);
      t.rows.slice(0, 4).forEach(function (x) { var tr = make("tr"); x.slice(0, n).forEach(function (c, i) { var y = make(i ? "td" : "th", i && !num[i] ? "tx" : "", c); if (!i) y.scope = "row"; tr.appendChild(y); }); b.appendChild(tr); });
      e.appendChild(b); return e;
    };
    var run = function (a, auto) {
      var my = ++turn, v = {}, r; a.inputs.forEach(function (i) { v[i.k] = i.type === "n" ? (i.v === "" || i.v == null ? null : A.num(i.v)) : i.v; });
      try { r = a.run(v); } catch (e) { location.href = "agent.html#" + a.id; return; }
      var lines = a.inputs.reduce(function (n, i) { return n + (i.type === "g" ? i.v.length : 0); }, 0);
      var log = [["Chose this agent from " + A.list.length, true], ["Read " + (lines ? lines + " lines of example figures" : "the example figures"), true]].concat((r.c || []).slice(0, 2)); if (log.length < 3) log.push(["Worked out the answer and kept the working", true]);
      sayBox.textContent = ""; card.textContent = ""; card.setAttribute("aria-live", auto ? "off" : "polite"); card.hidden = false; stage.classList.add("working"); if (field) field.to("ledger");
      var top = make("header"); top.appendChild(make("h2", "", a.name)); top.appendChild(make("span", "", "Example figures")); card.appendChild(top);
      var ul = make("ul", "log"), body = make("div", "result"), gap = calm ? 0 : 520; card.appendChild(ul); card.appendChild(body);
      log.forEach(function (l, i) { setTimeout(function () { if (my !== turn) return; ul.appendChild(make("li", l[1] ? "yes" : "no", l[0])); }, 350 * !calm + i * gap); });
      setTimeout(function () {
        if (my !== turn) return; var h = make("p", "head", r.h); body.appendChild(h); if (r.bars) body.appendChild(bars(r.bars)); else if (r.t && r.t[0]) body.appendChild(table(r.t[0]));
        if (r.f && r.f[0]) body.appendChild(make("p", "note", r.f[0]));
        var foot = make("div", "btns"), own = make("a", "btn", "Use your own figures"), back = make("button", "btn line", "Close"); own.href = "agent.html#" + a.id; back.type = "button";
        back.addEventListener("click", function () { turn++; card.hidden = true; stage.classList.remove("working"); if (field) field.to("m"); input.focus({ preventScroll: true }); }); foot.appendChild(own); foot.appendChild(back); body.appendChild(foot);
      }, 350 * !calm + log.length * gap);
      if (!auto) { var b = stage.getBoundingClientRect(); if (b.top < 0 || b.top > innerHeight * 0.55) stage.scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "start" }); }
    };
    var ask = function (q, id, auto) {
      load(function () {
        var a = id ? A.list.filter(function (x) { return x.id === id; })[0] : pick(q);
        if (a) return run(a, auto);
        sayBox.textContent = q.trim() ? "No agent fits that yet. " : "Type a finance job first, such as \u201cset a price\u201d. "; if (q.trim()) { var l = make("a", "", "See all " + A.list.length + " agents"); l.href = "agents.html"; sayBox.appendChild(l); }
      });
    };
    var mine = function () { touched = true; };
    form.addEventListener("pointerdown", mine); form.addEventListener("focusin", function () { mine(); load(function () {}); });
    form.addEventListener("submit", function (e) { e.preventDefault(); mine(); ask(input.value); });
    $$("[data-do]", form).forEach(function (b) { b.addEventListener("click", function () { mine(); input.value = b.textContent; ask(b.textContent, b.getAttribute("data-do")); }); });

    /* one demonstration for a visitor who is only looking. Any touch of the form stops it. */
    var saver = navigator.connection && navigator.connection.saveData;
    if (!calm && !saver) setTimeout(function () {
      if (touched || document.hidden || window.scrollY > 200) return;
      var b = $("[data-do]", form), q = b.textContent, n = 0;
      load(function () { (function type() { if (touched) { if (input.value === q.slice(0, n)) input.value = ""; return; } input.value = q.slice(0, ++n); if (n < q.length) setTimeout(type, 42); else setTimeout(function () { if (!touched) ask(q, b.getAttribute("data-do"), true); }, 450); })(); });
    }, 5200);
  })();

  /* ---------- every agent: the line under the list says what the one you point at does ---------- */
  var wall = $("#wall"), line = $("#wall-say");
  if (wall && line) {
    var tell = function (e) { var a = e.target.closest("a[data-line]"); if (a) { line.textContent = ""; line.appendChild(make("b", "", a.textContent + ". ")); line.appendChild(document.createTextNode(a.getAttribute("data-line"))); } };
    wall.addEventListener("pointerover", tell); wall.addEventListener("focusin", tell);
  }

  /* ---------- course rail ---------- */
  $$("[data-rail]").forEach(function (b) { b.hidden = false; b.addEventListener("click", function () { var r = $("#rail"); r.scrollBy({ left: (b.getAttribute("data-rail") === "next" ? 1 : -1) * r.clientWidth * 0.8, behavior: calm ? "auto" : "smooth" }); }); });

  /* ---------- find the mistake ---------- */
  var spot = $("#spot");
  if (spot) {
    var why = $("#spot-say");
    $$("button[data-why]", spot).forEach(function (b) { b.addEventListener("click", function () {
      var hit = b.hasAttribute("data-wrong"); b.classList.add(hit ? "caught" : "fine"); why.className = hit ? "status win" : "status";
      why.textContent = (hit ? "You caught it. " : "That line is right. ") + b.getAttribute("data-why") + (hit ? "" : " Try another one.");
    }); });
  }
})();
