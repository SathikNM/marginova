(function () {
  "use strict";
  var cfg = window.MARGINOVA || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var fmt = function (n, d) {
    var s = Math.abs(n).toLocaleString("en-US", { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
    return (n < 0 && Number(s.replace(/,/g, "")) !== 0 ? "\u2212" : "") + s;
  };
  var signed = function (n, d) { return (n > 0 ? "+" : "") + fmt(n, d); };
  var num = function (id) { var v = parseFloat($("#" + id).value); return isFinite(v) ? v : 0; };

  /* ---------- New Year touch on the logo. It goes away by itself after the last day below; delete this block to take it off sooner ---------- */
  var home = $("header .logo"), today = new Date();
  if (home && today >= new Date(2026, 11, 31) && today < new Date(2027, 0, 11)) home.insertAdjacentHTML("beforeend", '<svg class="ny" viewBox="0 -52 905.36 276" aria-hidden="true" focusable="false"><g class="hat"><path fill="#F2644B" d="M150 27L206 14L164 -32Z"/><path fill="#FFC445" d="M153 12L194 1L186 -9L156 -1Z"/><circle cx="164" cy="-33" r="10" fill="#F0AE1B"/><path d="M149 28L207 14" stroke="#fff" stroke-width="9" stroke-linecap="round"/><path d="M149 28L207 14" stroke="#FFC445" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 10"/></g><g class="tw" style="animation-delay:0.35s" stroke-width="7" stroke-linecap="round"><path stroke="#F0AE1B" d="M281 5L300 9"/><path stroke="#F2644B" d="M275 13L286 30"/><path stroke="#2158D9" d="M265 15L261 34"/><path stroke="#F0AE1B" d="M257 9L240 20"/><path stroke="#F2644B" d="M255 -1L236 -5"/><path stroke="#2158D9" d="M261 -9L250 -26"/><path stroke="#F0AE1B" d="M271 -11L275 -30"/><path stroke="#F2644B" d="M279 -5L296 -16"/></g><g class="tw" style="animation-delay:0.70s" stroke-width="7" stroke-linecap="round"><path stroke="#2158D9" d="M855 7L874 11"/><path stroke="#F0AE1B" d="M849 15L860 32"/><path stroke="#3FBF9B" d="M839 17L835 36"/><path stroke="#2158D9" d="M831 11L814 22"/><path stroke="#F0AE1B" d="M829 1L810 -3"/><path stroke="#3FBF9B" d="M835 -7L824 -24"/><path stroke="#2158D9" d="M845 -9L849 -28"/><path stroke="#F0AE1B" d="M853 -3L870 -14"/></g><path class="tw" style="animation-delay:1.05s" fill="#F0AE1B" d="M350 1Q350 18 367 18Q350 18 350 35Q350 18 333 18Q350 18 350 1Z"/><path class="tw" style="animation-delay:0.00s" fill="#6E97F2" d="M420 -19Q420 -6 433 -6Q420 -6 420 7Q420 -6 407 -6Q420 -6 420 -19Z"/><path class="tw" style="animation-delay:0.70s" fill="#F2644B" d="M488 5Q488 20 503 20Q488 20 488 35Q488 20 473 20Q488 20 488 5Z"/><text x="700" y="32" text-anchor="middle">2027</text></svg>');

  /* ---------- navigation ---------- */
  var menu = $(".menu"), nav = $(".nav"), drops = $$(".drop");
  if (menu) menu.addEventListener("click", function () {
    menu.setAttribute("aria-expanded", String(nav.classList.toggle("open")));
  });
  document.addEventListener("click", function (e) { drops.forEach(function (d) { if (!d.contains(e.target)) d.open = false; }); });
  // a menu link can lead to a place on the page you are on, so put the menu away
  if (nav) nav.addEventListener("click", function (e) {
    if (!e.target.closest("a")) return;
    drops.forEach(function (d) { d.open = false; });
    if (menu) { nav.classList.remove("open"); menu.setAttribute("aria-expanded", "false"); }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var drop = drops.filter(function (d) { return d.open; })[0];
    if (drop) { drop.open = false; $("summary", drop).focus(); }
    else if (nav && nav.classList.contains("open")) { nav.classList.remove("open"); menu.setAttribute("aria-expanded", "false"); menu.focus(); }
  });

  /* ---------- moving pictures: play on screen, stop off screen, and let people pause them ---------- */
  var films = $$("video.film"), stopped = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (films.length && "IntersectionObserver" in window) {
    var seen = [], turn = function (v) {
      if (!stopped && seen.indexOf(v) > -1) { var p = v.play(); if (p && p.catch) p.catch(function () {}); } else v.pause();
    };
    var eye = new IntersectionObserver(function (list) {
      list.forEach(function (x) {
        var i = seen.indexOf(x.target);
        if (x.isIntersecting && i < 0) seen.push(x.target); else if (!x.isIntersecting && i > -1) seen.splice(i, 1);
        turn(x.target);
      });
    }, { threshold: 0.25 });
    films.forEach(function (v) { v.muted = true; eye.observe(v); });
    $$("[data-films]").forEach(function (b) {
      var say = function () { b.textContent = stopped ? "Play the animations" : "Pause the animations"; b.setAttribute("aria-pressed", String(stopped)); };
      b.hidden = false; say();
      b.addEventListener("click", function () { stopped = !stopped; say(); films.forEach(turn); });
    });
  }

  /* ---------- forms go to the admin inbox, or to a form service ---------- */
  var formsOn = !!(cfg.inbox || cfg.formEndpoint);
  var sendForm = function (kind, f) {
    if (!cfg.inbox) return fetch(cfg.formEndpoint, { method: "POST", body: f, headers: { Accept: "application/json" } }).then(function (r) { if (!r.ok) throw 0; });
    var o = {}; f.forEach(function (v, k) { o[k] = v; }); o.form = kind;
    return fetch(cfg.inbox, { method: "POST", body: JSON.stringify(o) }).then(function (r) { return r.json(); }).then(function (r) { if (!r.ok) throw 0; });
  };

  /* ---------- contact details from config.js ---------- */
  var links = {
    email: ["mailto:" + cfg.email, cfg.email],
    phone: ["tel:" + String(cfg.phone || "").replace(/[^+\d]/g, ""), cfg.phone],
    whatsapp: ["https://wa.me/" + String(cfg.whatsapp || "").replace(/\D/g, ""), "WhatsApp"],
    linkedin: [cfg.linkedin, "LinkedIn"]
  };
  $$("[data-c]").forEach(function (el) {
    var k = el.getAttribute("data-c");
    if (!cfg[k]) return;
    if (links[k]) { el.href = links[k][0]; el.textContent = links[k][1]; } else el.textContent = cfg[k];
    el.hidden = false;
  });

  /* ---------- hero: bars and questions light up together ---------- */
  var bridge = $(".bridge");
  if (bridge) {
    var pairs = $$("[data-k]");
    var light = function (k) {
      bridge.classList.toggle("pick", !!k);
      pairs.forEach(function (p) { p.classList.toggle("lit", p.getAttribute("data-k") === k); });
    };
    pairs.forEach(function (p) {
      ["mouseenter", "focus"].forEach(function (ev) { p.addEventListener(ev, function () { light(p.getAttribute("data-k")); }); });
      ["mouseleave", "blur"].forEach(function (ev) { p.addEventListener(ev, function () { light(null); }); });
    });
  }

  /* ---------- charts ---------- */
  var NS = "http://www.w3.org/2000/svg";
  var node = function (tag, at, text) {
    var e = document.createElementNS(NS, tag);
    for (var k in at) e.setAttribute(k, at[k]);
    if (text != null) e.textContent = text;
    return e;
  };
  var tip = document.createElement("div");
  tip.className = "tip"; tip.setAttribute("aria-hidden", "true"); document.body.appendChild(tip);
  var showTip = function (e, text) {
    tip.textContent = text; tip.style.opacity = 1;
    var w = tip.offsetWidth, x = Math.min(Math.max(8, e.clientX - w / 2), innerWidth - w - 8), y = e.clientY - tip.offsetHeight - 16;
    tip.style.left = x + "px"; tip.style.top = (y < 8 ? e.clientY + 20 : y) + "px";
  };
  var hideTip = function () { tip.style.opacity = 0; };
  addEventListener("scroll", hideTip, { passive: true });

  var charts = [];
  var mount = function (el, h, aria, draw) {
    var c = el._chart;
    if (!c) {
      c = el._chart = { w: 0 };
      c.svg = node("svg", { role: "img" });
      el.appendChild(c.svg);
      charts.push(c);
      if (window.ResizeObserver) new ResizeObserver(function () { if (el.clientWidth !== c.w) c.go(); }).observe(el);
    }
    c.go = function () {
      var w = c.w = el.clientWidth; if (!w) return;
      c.svg.textContent = ""; c.svg.setAttribute("viewBox", "0 0 " + w + " " + h); c.svg.setAttribute("height", h);
      c.svg.setAttribute("aria-label", aria);
      draw(c.svg, w, h);
    };
    c.go();
  };

  /* items: [{name, v, total}] */
  var waterfall = function (el, items) {
    var run = 0;
    var rows = items.map(function (d) {
      var a = d.total ? 0 : run, b = d.total ? d.v : run + d.v; run = b;
      return { name: d.name, v: d.v, total: d.total, a: a, b: b };
    });
    var aria = "Bridge chart. " + rows.map(function (r) { return r.name + " " + (r.total ? fmt(r.v) : signed(r.v)); }).join(", ");
    mount(el, 330, aria, function (svg, w, h) {
      var ends = rows.reduce(function (o, r) { return o.concat(r.a, r.b); }, [0]);
      var hi = Math.max.apply(0, ends), lo = Math.min.apply(0, ends);
      var steps = rows.filter(function (r) { return !r.total; }).reduce(function (o, r) { return o.concat(r.a, r.b); }, []);
      var low = Math.min.apply(0, steps), base = 0;
      /* zoom the axis when the steps are small against the totals, and say so */
      if (lo >= 0 && low > hi * 0.6) { base = low - (hi - low) * 1.2; if (base < 0) base = 0; }
      var top = base > 0 ? 50 : 30, bot = h - 54, span = (hi - Math.min(lo, base)) || 1, floor = Math.min(lo, base);
      var y = function (v) { return bot - (Math.max(v, floor) - floor) / span * (bot - top); };
      var slot = w / rows.length, bw = Math.min(slot * 0.62, 84);
      svg.appendChild(node("line", { x1: 0, x2: w, y1: y(Math.max(0, floor)), y2: y(Math.max(0, floor)), stroke: "#8FA0CC" }));
      rows.forEach(function (r, i) {
        var x = slot * i + (slot - bw) / 2, y1 = y(Math.max(r.a, r.b)), y2 = y(Math.min(r.a, r.b));
        if (r.total) y1 = y(Math.max(r.v, 0)), y2 = y(Math.min(r.v, 0));
        var fill = r.total ? "#2158D9" : r.v < 0 ? "#7FA3F5" : "#F0AE1B";
        svg.appendChild(node("rect", { x: x, y: y1, width: bw, height: Math.max(2, y2 - y1), fill: fill }));
        if (i < rows.length - 1) svg.appendChild(node("line", { x1: x + bw, x2: x + slot, y1: y(r.b), y2: y(r.b), stroke: "#8FA0CC" }));
        svg.appendChild(node("text", { x: x + bw / 2, y: y1 - 9, "text-anchor": "middle", "font-size": w < 460 ? 14 : 17, "font-weight": 600 }, r.total ? fmt(r.v) : signed(r.v)));
        var words = r.name.split(" "), lines = [""], tight = slot < 70, maxc = tight ? 9 : Math.floor(slot / 7.6);
        words.forEach(function (t) { var l = lines.length - 1; if ((lines[l] + " " + t).trim().length > maxc && lines[l]) lines.push(t); else lines[l] = (lines[l] + " " + t).trim(); });
        lines.slice(0, 2).forEach(function (t, j) { svg.appendChild(node("text", { x: x + bw / 2, y: bot + 19 + j * 14 + (tight && i % 2 ? 17 : 0), "text-anchor": "middle", "font-size": tight ? 12.5 : 13.5, "class": "dim" }, t)); });
        var hit = node("rect", { x: slot * i, y: 0, width: slot, height: h, fill: "transparent" });
        hit.addEventListener("pointermove", function (e) { showTip(e, r.name + "\n" + (r.total ? fmt(r.v) : signed(r.v) + ", running total " + fmt(r.b))); });
        hit.addEventListener("pointerleave", hideTip);
        svg.appendChild(hit);
      });
      if (base > 0) svg.appendChild(node("text", { x: 0, y: 12, "font-size": 13, "class": "dim" }, "Axis starts at " + fmt(base)));
    });
  };

  /* o: {labels, series:[{name,color,data,dash,end}], ref:{v,name}, min} */
  var lines = function (el, o, aria) {
    mount(el, 300, aria, function (svg, w, h) {
      var all = o.series.reduce(function (a, s) { return a.concat(s.data.filter(function (v) { return v != null; })); }, o.ref ? [o.ref.v] : []);
      var hi = Math.max.apply(0, all), lo = o.min != null ? o.min : Math.min.apply(0, all.concat(0));
      var raw = (hi - lo) / 4 || 1, p = Math.pow(10, Math.floor(Math.log10(raw)));
      var step = [1, 2, 2.5, 5, 10].map(function (m) { return m * p; }).filter(function (m) { return m >= raw; })[0];
      lo = Math.floor(lo / step) * step; hi = Math.ceil(hi / step) * step;
      var L = 14 + 8 * Math.max(fmt(hi).length, fmt(lo).length), R = 14, T = 22, B = h - 32, n = o.labels.length;
      var x = function (i) { return L + (w - L - R) * i / (n - 1); }, y = function (v) { return B - (v - lo) / (hi - lo) * (B - T); };
      for (var v = lo; v <= hi + step / 100; v += step) {
        svg.appendChild(node("line", { x1: L, x2: w - R, y1: y(v), y2: y(v), stroke: Math.abs(v) < step / 100 ? "#8FA0CC" : "#DDE4F6" }));
        svg.appendChild(node("text", { x: L - 10, y: y(v) + 5, "text-anchor": "end", "font-size": 13.5, "class": "dim" }, fmt(v)));
      }
      var every = Math.ceil(n / Math.max(2, Math.floor((w - L) / 46)));
      o.labels.forEach(function (t, i) { if (i % every === 0) svg.appendChild(node("text", { x: x(i), y: h - 8, "text-anchor": "middle", "font-size": 13.5, "class": "dim" }, t)); });
      if (o.ref) {
        svg.appendChild(node("line", { x1: L, x2: w - R, y1: y(o.ref.v), y2: y(o.ref.v), stroke: "#46527A", "stroke-width": 1.5, "stroke-dasharray": "6 4" }));
        svg.appendChild(node("text", { x: L + 6, y: y(o.ref.v) + 18, "font-size": 13.5, "class": "dim" }, o.ref.name + " " + fmt(o.ref.v)));
      }
      o.series.forEach(function (s) {
        var d = "", pen = false;
        s.data.forEach(function (v, i) { if (v == null) { pen = false; return; } d += (pen ? "L" : "M") + x(i).toFixed(1) + " " + y(v).toFixed(1); pen = true; });
        svg.appendChild(node("path", { d: d, fill: "none", stroke: s.color, "stroke-width": s.w || 3, "stroke-linejoin": "round", "stroke-linecap": "round" }));
        (s.marks || []).forEach(function (i) {
          if (s.data[i] == null) return;
          svg.appendChild(node("circle", { cx: x(i), cy: y(s.data[i]), r: 6, fill: s.color, stroke: "#fff", "stroke-width": 2 }));
          svg.appendChild(node("text", { x: Math.min(Math.max(x(i), L + 20), w - R - 14), y: y(s.data[i]) - 13, "text-anchor": "middle", "font-size": 15, "font-weight": 600, stroke: "#fff", "stroke-width": 5, "paint-order": "stroke", "stroke-linejoin": "round" }, fmt(s.data[i])));
        });
      });
      var cross = node("line", { y1: T, y2: B, stroke: "#46527A", opacity: 0 }); svg.appendChild(cross);
      var hit = node("rect", { x: 0, y: 0, width: w, height: h, fill: "transparent" });
      hit.addEventListener("pointermove", function (e) {
        var i = Math.max(0, Math.min(n - 1, Math.round((e.clientX - svg.getBoundingClientRect().left - L) / (w - L - R) * (n - 1))));
        cross.setAttribute("x1", x(i)); cross.setAttribute("x2", x(i)); cross.setAttribute("opacity", 1);
        showTip(e, [(o.unit || "") + o.labels[i]].concat(o.series.filter(function (s) { return s.data[i] != null; }).map(function (s) { return s.name + " " + fmt(s.data[i]); })).join("\n"));
      });
      hit.addEventListener("pointerleave", function () { cross.setAttribute("opacity", 0); hideTip(); });
      svg.appendChild(hit);
    });
  };

  /* ---------- calculators ---------- */
  var live = function (form, fn) { var f = $(form); if (f) { f.addEventListener("input", fn); f.addEventListener("submit", function (e) { e.preventDefault(); }); fn(); } };
  var put = function (id, t) { $("#" + id).textContent = t; };

  live("#t-price", function () {
    var c = num("p-cost"), m = num("p-margin") / 100, d = num("p-disc") / 100;
    if (c <= 0 || m >= 1 || m <= 0) { put("p-out", "Check inputs"); put("p-say", "Enter a cost above zero and a margin between 0 and 100."); return; }
    var price = c / (1 - m), after = price * (1 - d) - c;
    put("p-out", fmt(price, 2));
    var say = "That price equals a " + fmt((price / c - 1) * 100, 1) + "% markup on cost and leaves " + fmt(price - c, 2) + " per unit. ";
    if (d > 0) say += after > 0
      ? "Give a " + fmt(d * 100, 1) + "% discount and you need " + fmt(((price - c) / after - 1) * 100) + "% more units to earn the same gross profit."
      : "A " + fmt(d * 100, 1) + "% discount wipes out the margin, so no extra volume can recover it.";
    put("p-say", say);
  });

  live("#t-bridge", function () {
    var R = num("b-rev"), gm = num("b-gm") / 100, O = num("b-oh"), p = num("b-p") / 100, v = num("b-v") / 100, c = num("b-c") / 100, o = num("b-o") / 100;
    var C = R * (1 - gm), start = R - C - O;
    var s = [v * (R - C), p * R * (1 + v), -c * C * (1 + v), -o * O];
    var end = start + s[0] + s[1] + s[2] + s[3];
    waterfall($("#b-chart"), [{ name: "This year", v: start, total: 1 }, { name: "Volume", v: s[0] }, { name: "Price", v: s[1] }, { name: "Unit costs", v: s[2] }, { name: "Overheads", v: s[3] }, { name: "Next year", v: end, total: 1 }]);
    put("b-out", fmt(end));
    var names = ["volume", "price", "unit costs", "overheads"], top = 0;
    s.forEach(function (x, i) { if (Math.abs(x) > Math.abs(s[top])) top = i; });
    var rev = R * (1 + v) * (1 + p);
    put("b-say", (Math.abs(end - start) < 0.5 ? "Profit stays level" : "Profit " + (end > start ? "rises" : "falls") + " by " + fmt(Math.abs(end - start))) + (rev ? ", an operating margin of " + fmt(end / rev * 100, 1) + "% against " + fmt(R ? start / R * 100 : 0, 1) + "% today" : "") + (Math.abs(s[top]) >= 0.5 ? ". The biggest single mover is " + names[top] + " at " + signed(s[top]) + "." : "."));
  });

  live("#t-runway", function () {
    var cash = num("r-cash"), inn = num("r-in"), out = num("r-out"), g = num("r-g") / 100, data = [cash], end = null, need = 0;
    for (var i = 1; i <= 24; i++) { cash += inn * Math.pow(1 + g, i - 1) - out; data.push(cash); if (cash < 0 && end === null) end = i; need = Math.min(need, cash); }
    var stop = end === null ? 24 : Math.min(24, end + 2);
    put("r-out-n", end === null ? "24+ months" : end === 1 ? "Under 1 month" : (end - 1) + (end === 2 ? " month" : " months"));
    put("r-say", end === null
      ? "Cash stays above zero for the whole 24 months, with a low point of " + fmt(Math.min.apply(0, data)) + "."
      : "Cash falls below zero in month " + end + ". The largest shortfall within 24 months is " + fmt(-need) + ", which is the least you need to raise, collect or save.");
    lines($("#r-chart"), { unit: "Month ", labels: data.slice(0, stop + 1).map(function (_, i) { return String(i); }), series: [{ name: "Cash", color: "#2158D9", data: data.slice(0, stop + 1), marks: [0, stop] }] }, "Cash balance by month, from " + fmt(data[0]) + " today to " + fmt(data[stop]) + " in month " + stop);
  });

  live("#t-even", function () {
    var F = num("e-fix"), P = num("e-price"), V = num("e-var"), U = num("e-units"), c = P - V;
    if (c <= 0) { put("e-out", "No break-even"); put("e-say", "Each unit costs as much as it sells for, or more. Raise the price or cut the variable cost first."); return; }
    var u = Math.ceil(F / c - 1e-9);
    put("e-out", fmt(u) + " units");
    put("e-say", "That is " + fmt(u * P) + " of sales a month. " + (U >= u
      ? (U > 0 ? "At " + fmt(U) + " units you earn " + fmt(U * c - F) + " a month, and sales can fall " + fmt((1 - u / U) * 100) + "% before you lose money." : "")
      : "At " + fmt(U) + " units you lose " + fmt(F - U * c) + " a month and need " + fmt(u - U) + " more units."));
  });

  /* ---------- profit check-up ---------- */
  var check = $("#t-check");
  if (check) {
    var el = function (tag, text, cls) { var e = document.createElement(tag); if (text != null) e.textContent = text; if (cls) e.className = cls; return e; };
    var keys = ["rev", "cos", "oh", "ar", "inv", "ap", "cash"], example = true;
    var pc = function (n) { return fmt(n * 100, 1) + "%"; };
    var days = function (n) { return fmt(n) + (Math.round(n) === 1 ? " day" : " days"); };
    var run = function () {
      var a = {}, b = {}, blank = false;
      keys.forEach(function (k) {
        a[k] = num("k-" + k + "1"); b[k] = num("k-" + k + "0");
        if ("rev cos oh".indexOf(k) >= 0 && ($("#k-" + k + "1").value === "" || $("#k-" + k + "0").value === "")) blank = true;
      });
      blank = blank || a.rev <= 0 || b.rev <= 0;
      $("#k-wait").hidden = !blank; $("#k-body").hidden = blank;
      if (blank) return;
      var ga = (a.rev - a.cos) / a.rev, gb = (b.rev - b.cos) / b.rev, pa = a.rev - a.cos - a.oh, pb = b.rev - b.cos - b.oh, d = pa - pb, g = a.rev / b.rev - 1;
      var small = Math.max(a.rev, b.rev) * 0.001, flat = Math.abs(d) < small, sale = Math.abs(g) < 0.0005 ? "Sales were level" : "Sales " + (g > 0 ? "grew " : "fell ") + pc(Math.abs(g));
      var up = d > 0, same = (g > 0) === up || Math.abs(g) < 0.0005;
      put("k-kind", example ? "Example report" : "Your profit check-up");
      put("k-head", flat ? sale + ", and profit stayed level" : pa < 0
        ? sale + ", and the year ended with a loss of " + fmt(-pa)
        : sale + (same ? ", and profit " : ", but profit ") + (up ? "rose by " : "fell by ") + fmt(Math.abs(d)));

      var A = { ar: a.ar / a.rev * 365, inv: a.cos > 0 ? a.inv / a.cos * 365 : 0, ap: a.cos > 0 ? a.ap / a.cos * 365 : 0 };
      var B = { ar: b.ar / b.rev * 365, inv: b.cos > 0 ? b.inv / b.cos * 365 : 0, ap: b.cos > 0 ? b.ap / b.cos * 365 : 0 };
      var box = $("#k-kpis"); box.textContent = "";
      var cover = pa < 0 ? ["Cash runway", fmt(a.cash / (-pa / 12), 1), "Months, at this year\u2019s rate of loss"] : ["Cash cover", a.oh > 0 ? fmt(a.cash / (a.oh / 12), 1) : "\u2013", "Months of overheads"];
      [["Gross margin", pc(ga), "Last year " + pc(gb)], ["Operating margin", pc(pa / a.rev), "Last year " + pc(pb / b.rev)], ["Days to collect", fmt(A.ar), "Last year " + fmt(B.ar)], cover].forEach(function (k) {
        var x = el("div", k[0]); x.appendChild(el("b", k[1])); x.appendChild(el("span", k[2])); box.appendChild(x);
      });
      waterfall($("#k-chart"), [{ name: "Last year", v: pb, total: 1 }, { name: g < 0 ? "Lower sales" : "Growth", v: (a.rev - b.rev) * gb }, { name: "Gross margin", v: (ga - gb) * a.rev }, { name: "Overheads", v: b.oh - a.oh }, { name: "This year", v: pa, total: 1 }]);

      var bad = [], good = [], over = a.oh - b.oh * a.rev / b.rev;
      var add = function (v, once, title, text, href, link) { if (v >= small) bad.push({ v: v, once: once, title: title, text: text, href: href, link: link }); };
      var slip = (gb - ga) * a.rev;
      add(slip, false, "Gross margin slipped", "It went from " + pc(gb) + " to " + pc(ga) + ". Check discounts, supplier prices and which products grew.", "article-sales-up-profit-flat.html", "See how to split the change");
      if (-slip >= small) good.push("Gross margin improved from " + pc(gb) + " to " + pc(ga) + ", worth " + fmt(-slip) + " this year.");
      if (g >= 0) add(over, false, "Overheads grew faster than sales", "They rose " + (b.oh > 0 ? pc(a.oh / b.oh - 1) : "from zero") + " while sales grew " + pc(g) + ". List what was added, and what each cost was meant to bring in.", "service-budgeting-forecasting.html", "Plan costs from drivers");
      else add(over, false, "Overheads did not follow sales down", "Sales fell " + pc(-g) + ", and overheads did not fall as much. Separate the costs you can change this year from the ones you cannot.", "service-budgeting-forecasting.html", "Plan costs from drivers");
      if (-over >= small) good.push("Overheads took a smaller share of sales, worth " + fmt(-over) + " this year.");
      var wc = function (diff, v, title, text, href, link, praise) { if (diff >= 0.5) add(v, true, title, text, href, link); else if (diff <= -0.5 && -v >= small) good.push(praise + ", which released " + fmt(-v) + " of cash."); };
      wc(A.ar - B.ar, (A.ar - B.ar) / 365 * a.rev, "Customers pay more slowly", "Collection went from " + days(B.ar) + " to " + days(A.ar) + ". Start with the five largest overdue invoices.", "article-13-week-cash.html", "Put it in a cash forecast", "Customers paid faster");
      wc(A.inv - B.inv, (A.inv - B.inv) / 365 * a.cos, "Stock sits longer", "Stock went from " + days(B.inv) + " to " + days(A.inv) + " of sales. Look for the items that have not moved in 90 days.", "service-cash-flow-planning.html", "See cash flow planning", "Stock moved faster");
      if (b.ap > 0 || a.ap > 0) wc(B.ap - A.ap, (B.ap - A.ap) / 365 * a.cos, "You pay suppliers sooner", "Payment went from " + days(B.ap) + " to " + days(A.ap) + ". Check that you use the terms you already agreed.", "service-cash-flow-planning.html", "See cash flow planning", "You used more of your supplier credit");
      bad.sort(function (x, y) { return y.v - x.v; });
      var list = $("#k-list"); list.textContent = "";
      put("k-intro", bad.length ? "Each amount is what getting back to last year\u2019s level would be worth. The largest comes first." : "Nothing slipped against last year. The next gain has to come from a new target.");
      bad.forEach(function (x) {
        var li = el("li"), l = el("div"), r = el("div", null, "worth");
        l.appendChild(el("h4", x.title)); l.appendChild(el("p", x.text));
        var k = el("a", x.link, "noprint"); k.href = x.href; l.appendChild(k);
        r.appendChild(el("b", fmt(x.v))); r.appendChild(el("span", x.once ? "cash, once" : "profit, each year"));
        li.appendChild(l); li.appendChild(r); list.appendChild(li);
      });
      $("#k-goodbox").hidden = !good.length;
      var gl = $("#k-good"); gl.textContent = ""; good.forEach(function (t) { gl.appendChild(el("li", t)); });
      put("k-lever", "Raise prices by 1% with no loss of volume and profit goes up by " + fmt(a.rev / 100, a.rev < 1000 ? 1 : 0) + (pa > 0 ? ", which is " + pc(a.rev / 100 / pa) + " more operating profit." : "."));
    };
    check.addEventListener("input", function () { example = false; $("#k-note").textContent = "Use the same currency and unit for every figure."; run(); });
    check.addEventListener("submit", function (e) { e.preventDefault(); });
    $("#k-clear").addEventListener("click", function () { example = false; $$("input", check).forEach(function (i) { i.value = ""; }); $("#k-note").textContent = "Use the same currency and unit for every figure."; run(); $("#k-rev1").focus(); });
    $("#k-print").addEventListener("click", function () { window.print(); });
    run();
  }

  /* ---------- sample report ---------- */
  var rep = $("#report-data");
  if (rep) {
    var D = JSON.parse(rep.textContent);
    waterfall($("#s-bridge"), D.bridge);
    lines($("#s-rev"), { unit: "Month ", min: D.revMin, labels: D.months, series: [
      { name: "Budget", color: "#7FA3F5", w: 2, data: D.budget },
      { name: "Actual", color: "#2158D9", data: D.actual, marks: [8] },
      { name: "Forecast", color: "#F0AE1B", data: D.forecast, marks: [11] }] }, D.revAria);
    lines($("#s-cash"), { unit: "Week ", min: 0, labels: D.weeks, ref: { v: D.floor, name: "Agreed minimum" }, series: [{ name: "Cash", color: "#2158D9", data: D.cash, marks: [D.lowAt] }] }, D.cashAria);
    $$(".seg button").forEach(function (b) {
      b.addEventListener("click", function () {
        $$(".seg button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
        $$("[data-view]").forEach(function (t) { t.hidden = t.getAttribute("data-view") !== b.value; });
      });
    });
    $("#print").addEventListener("click", function () { window.print(); });
  }

  /* ---------- report downloads: email first ---------- */
  var gate = $("#gate");
  if (gate) {
    var gform = $("#gate-form"), gsay = $("#gate-status"), want1 = null, known = false;
    try { known = sessionStorage.getItem("mnv-reports") === "1"; } catch (e) {}
    var save = function (file) {
      var a = document.createElement("a");
      a.href = "downloads/" + file; a.download = file.split("/").pop();
      document.body.appendChild(a); a.click(); a.remove();
    };
    $$("[data-file]").forEach(function (b) {
      b.addEventListener("click", function () {
        want1 = b;
        if (known) { save(b.getAttribute("data-file")); return; }
        gsay.textContent = "";
        $("#gate-what").textContent = "You chose: " + b.getAttribute("data-report") + ". The download starts as soon as you send this.";
        gate.showModal(); $("#g-email").focus();
      });
    });
    gform.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!formsOn && /^(file:|http:\/\/(localhost|127\.0\.0\.1))/.test(location.href)) {
        gsay.textContent = "Preview on your own computer: the file is downloading, and no email was sent.";
        save(want1.getAttribute("data-file"));
        return;
      }
      if (!formsOn) {
        gsay.textContent = "Downloads are not open yet, so nothing was sent. Site owner: add a form address in assets/js/config.js.";
        return;
      }
      var btn = $("button[type=submit]", gform), f = new FormData(gform);
      f.append("form", "Report download"); f.append("report", want1.getAttribute("data-report")); f.append("file", want1.getAttribute("data-file"));
      btn.disabled = true; gsay.textContent = "One moment.";
      sendForm("download", f)
        .then(function () { known = true; try { sessionStorage.setItem("mnv-reports", "1"); } catch (e) {}
          gsay.textContent = "Thank you. Your download has started, and the other reports will not ask again in this tab."; save(want1.getAttribute("data-file")); })
        .catch(function () { gsay.textContent = "That did not go through. Check your email address and connection, then try again."; })
        .then(function () { btn.disabled = false; });
    });
  }

  /* ---------- Ask Marginova: finds answers in our own pages, in the browser ---------- */
  (function () {
    var STOP = " a an the is are am be do does did how what when where which who why can could should would will i we you me my our your it its of to in on for with and or if at from this that much many have has get about there not no need want tell explain mean means ";
    /* words that visitors use, and the words our pages use */
    var SAME = { dso: ["collect"], debtors: ["receivable"], charge: ["price", "fee"], cost: ["price"], costs: ["price"], fees: ["price"], payroll: ["salary"], inventory: ["stock"], capex: ["capital"], chatgpt: ["ai"], automate: ["ai"], automation: ["ai"], learn: ["course"], class: ["course"], classes: ["course"], training: ["course"], lessons: ["course"], teach: ["course"], loan: ["lender"], late: ["overdue"], unpaid: ["overdue"], slowly: ["overdue"], down: ["fall"], drop: ["fall"], falling: ["fall"], safe: ["confidential"], secure: ["confidential"], private: ["confidential"], email: ["contact"], phone: ["contact"], last: ["runway"], calculate: ["calculator", "sum"], template: ["report"], check: ["review"] };
    var stem = function (w) { var x = w.replace(/ies$/, "y").replace(/(ing|ed|es|s)$/, function (m) { return w.length - m.length > 3 ? "" : m; }); return x.length > 3 ? x.replace(/e$/, "") : x; };
    var words = function (t) { return t.toLowerCase().replace(/[\u2019']/g, "").split(/[^a-z0-9]+/).filter(function (w) { return w && STOP.indexOf(" " + w + " ") < 0; }); };
    var bag = function (t) { var o = {}; words(t).forEach(function (w) { o[stem(w)] = 1; }); return o; };
    var open = document.createElement("button"); open.type = "button"; open.className = "askbtn noprint"; open.textContent = "Ask Marginova";
    document.body.appendChild(open);
    /* step aside when the page already shows a contact button or the footer */
    /* and when it would cover a button, a field or a card's call to action */
    var covers = function () {
      var r = open.getBoundingClientRect(), x0 = innerWidth - r.width - parseFloat(getComputedStyle(open).right), y0 = innerHeight - r.height - parseFloat(getComputedStyle(open).bottom);
      for (var i = 0; i < 5; i++) for (var k = 0; k < 3; k++) {
        var hit = document.elementsFromPoint(x0 + r.width * i / 4 - (i === 4 ? 1 : 0), y0 + r.height * k / 2 - (k === 2 ? 1 : 0));
        for (var n = 0; n < hit.length; n++) if (hit[n] !== open && hit[n].closest("main .ccard b, main .btn, main button, main input, main select, main textarea, main summary")) return true;
      }
      return false;
    };
    var near = [], tick = 0, step = function () { if (!tick) tick = requestAnimationFrame(function () { tick = 0; open.classList.toggle("away", near.length > 0 || covers()); }); };
    addEventListener("scroll", step, { passive: true }); addEventListener("resize", step); step();
    if (window.IntersectionObserver) { var io = new IntersectionObserver(function (es) { es.forEach(function (e) { near = near.filter(function (x) { return x !== e.target; }); if (e.isIntersecting) near.push(e.target); }); step(); }); $$(".close, footer").forEach(function (e) { io.observe(e); }); }
    var box, data, input, out;
    var make = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
    var search = function (q) {
      out.textContent = "";
      var seenWord = {}, want = words(q).filter(function (w) { var k = stem(w); if (seenWord[k]) return false; seenWord[k] = 1; return true; }).map(function (w) { return [stem(w)].concat((SAME[w] || []).map(stem)); });
      if (!want.length) { out.appendChild(make("p", "", "Type a few words, such as \u201crunning out of cash\u201d or \u201craise prices\u201d.")); return; }
      var has = function (o, g) { return o[g[0]] ? 1 : g.slice(1).some(function (w) { return o[w]; }) ? 0.8 : 0; };
      var idf = want.map(function (g) { var n = data.filter(function (d) { return has(d.t, g) || has(d.b, g); }).length; return n ? Math.log(1 + data.length / n) : 4; });
      var full = idf.reduce(function (a, b) { return a + b; }, 0);
      var hits = data.map(function (d) {
        var s = 0, seen = 0; want.forEach(function (g, i) { var t = has(d.t, g), b = has(d.b, g); if (t || b) { s += idf[i] * Math.max(t * 2.4, b); seen += idf[i]; } });
        return { d: d, s: s * (0.3 + seen / full) / (1 + Object.keys(d.t).length * 0.03), seen: seen / full };
      }).filter(function (h) { return h.seen >= 0.45; }).sort(function (a, b) { return b.s - a.s; }).slice(0, 4);
      if (!hits.length) {
        var none = make("p", "", "We have not written about that yet. "), l = make("a", "", "Send us the question"); l.href = "contact.html"; none.appendChild(l); out.appendChild(none); return;
      }
      hits.forEach(function (h, i) {
        var r = h.d.raw, a = make("article", i ? "" : "best"), t = r[2], cut = i ? 130 : 330;
        if (t.length > cut) t = t.slice(0, t.lastIndexOf(" ", cut)).replace(/[.,:;]$/, "") + "\u2026";
        var link = make("a", "", r[1]); link.href = r[3];
        a.appendChild(make("span", "tag", r[0])); var hd = make("h3"); hd.appendChild(link); a.appendChild(hd); a.appendChild(make("p", "", t)); out.appendChild(a);
      });
    };
    var show = function () { box.showModal(); input.focus(); };
    open.addEventListener("click", function () {
      if (box) return show();
      var s = document.createElement("script"); s.src = "assets/js/ask-index.js";
      s.onload = function () {
        if (box) return;
        data = window.MNV_INDEX.map(function (r) { return { raw: r, t: bag(r[1]), b: bag(r[2] + " " + r[0]) }; });
        box = make("dialog", "askbox"); box.setAttribute("aria-label", "Ask Marginova");
        var x = make("form"); x.method = "dialog"; var shut = make("button", "shut", "\u00d7"); shut.setAttribute("aria-label", "Close"); x.appendChild(shut); box.appendChild(x);
        box.appendChild(make("h2", "", "Ask Marginova"));
        box.appendChild(make("p", "tag", "This searches our own articles, terms and services. It is not a live AI, and your question stays in your browser."));
        var f = make("form", "askform"); input = make("input"); input.type = "search"; input.setAttribute("aria-label", "Your question"); input.placeholder = "Why is profit up but cash down?"; input.autocomplete = "off";
        var go = make("button", "btn", "Find"); go.type = "submit"; f.appendChild(input); f.appendChild(go); box.appendChild(f);
        var ideas = make("div", "ideas"); ["What is a good first task for AI?", "How do I calculate margin?", "How long will our cash last?", "What goes in a board pack?"].forEach(function (q) { var b = make("button", "", q); b.type = "button"; b.addEventListener("click", function () { input.value = q; search(q); }); ideas.appendChild(b); }); box.appendChild(ideas);
        out = make("div", "found2"); out.setAttribute("aria-live", "polite"); box.appendChild(out);
        f.addEventListener("submit", function (e) { e.preventDefault(); search(input.value); });
        box.addEventListener("click", function (e) { if (e.target === box) box.close(); });
        document.body.appendChild(box); show();
      };
      document.body.appendChild(s);
    });
  })();

  /* ---------- agent demonstration ---------- */
  var steps = $("#d-steps");
  if (steps) {
    var li = $$("li", steps), askBox = $("#d-ask"), run = $("#d-run"), dsay = $("#d-say"), timer, still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    var upto = function (n) { li.forEach(function (l, i) { l.classList.toggle("wait", i >= n); l.classList.toggle("on", i === n - 1); }); askBox.classList.toggle("wait", n <= li.length); $$("button", askBox).forEach(function (b) { b.disabled = n <= li.length; }); };
    var play = function () {
      clearTimeout(timer); dsay.textContent = ""; if (still) { upto(li.length + 1); return; }
      var n = 0; run.textContent = "Start again";
      (function next() { upto(++n); if (n <= li.length) timer = setTimeout(next, n === 4 ? 3400 : 2100); })();
    };
    run.hidden = false; run.addEventListener("click", play);
    
    $$("[data-d]").forEach(function (b) { b.addEventListener("click", function () {
      dsay.textContent = b.getAttribute("data-d") === "yes" ? "Approved. The log now shows your name, the time and the version you accepted. The question about discounts goes to the sales lead." : "Sent back. The agent keeps your note, and the report still shows last month\u2019s approved text until you accept a new one.";
    }); });
  }

  /* ---------- AI readiness check ---------- */
  var ready = $("#t-ready");
  if (ready) {
    var FIX = {
      Data: "Your data. Bring the numbers into one system and make names match before you add any agent. An agent on messy data gives you wrong answers faster.",
      Routine: "Your monthly routine. Fix the closing day and write the steps down. An agent can only repeat a process that exists.",
      Control: "Your controls. Agree who approves payments and journals, and write down which AI tools may see company data. Do this before any trial.",
      People: "Your people. Choose one owner and let them try AI on a small task for a month. Agents without an owner stop being used."
    };
    ready.addEventListener("change", function () {
      var got = {}, max = {}, done = 0, total = 0;
      $$("fieldset", ready).forEach(function (f) { var a = $("input", f).getAttribute("data-area"), on = $("input:checked", f); max[a] = (max[a] || 0) + 2; got[a] = got[a] || 0; if (on) { done++; got[a] += +on.value; total += +on.value; } });
      Object.keys(max).forEach(function (a) { $("#a-" + a).style.width = got[a] / max[a] * 100 + "%"; put("a-" + a + "-n", got[a] + " of " + max[a]); });
      var all = done === readinessCount; $("#a-body").hidden = !all;
      if (!all) { put("a-head", done + " of " + readinessCount + " answered"); return; }
      var share = function (a) { return got[a] / max[a]; };
      var weak = Object.keys(max).sort(function (a, b) { return share(a) - share(b) || (a === "Control" ? -1 : b === "Control" ? 1 : 0); })[0];
      put("a-head", total >= 16 ? "You are ready to start, with a score of " + total + " of 20" : total >= 10 ? "You are close, with a score of " + total + " of 20" : "Fix the basics first. Your score is " + total + " of 20");
      put("a-fix", share(weak) === 1 ? "Nothing stands out. Write your AI policy down if you have not, and choose the first task." : FIX[weak]);
      put("a-first", share("Control") < 0.5 ? "None yet. Settle your approval steps first. Until then, use AI only for drafts that contain no company data." : share("Data") < 0.5 ? "The board question finder. It reads text you already have, so messy ledgers do not matter." : share("Routine") < 0.5 ? "The bill reader. It works invoice by invoice and does not depend on a fixed closing day." : "The commentary writer. Your data and routine are steady enough to test it on three closed months.");
      put("a-leave", total >= 16 ? "Payments, journals and messages to customers. Agents may prepare them, but people should still approve each one." : "Forecasting with AI. It depends on clean history, and errors are hard to see until months later.");
    });
    var readinessCount = $$("fieldset", ready).length;
    ready.addEventListener("submit", function (e) { e.preventDefault(); });
    $("#a-print").addEventListener("click", function () { window.print(); });
  }

  /* ---------- copy a prompt ---------- */
  $$("[data-copy]").forEach(function (b) {
    b.addEventListener("click", function () {
      var pre = $("pre", b.parentNode), text = pre.textContent, ok = function (yes) { b.textContent = yes ? "Copied" : "Text selected. Press Ctrl+C"; setTimeout(function () { b.textContent = "Copy this prompt"; }, 2500); };
      var pickText = function () { var r = document.createRange(); r.selectNodeContents(pre); var s = getSelection(); s.removeAllRanges(); s.addRange(r); var done = false; try { done = document.execCommand("copy"); } catch (e) {} ok(done); };
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(function () { ok(true); }, pickText); else pickText();
    });
  });

  /* ---------- checklists ---------- */
  $$(".checks").forEach(function (f) {
    var key = "mnv-list-" + f.getAttribute("data-list"), boxes = $$("input", f), say = $("[role=status]", f), kept = [];
    try { kept = JSON.parse(localStorage.getItem(key)) || []; } catch (e) {}
    boxes.forEach(function (b) { b.checked = kept.indexOf(b.name) >= 0; });
    var count = function () {
      var on = boxes.filter(function (b) { return b.checked; }).map(function (b) { return b.name; });
      say.textContent = on.length === boxes.length ? "All " + boxes.length + " done" : on.length + " of " + boxes.length + " done";
      return on;
    };
    f.addEventListener("change", function () { var on = count(); try { localStorage.setItem(key, JSON.stringify(on)); } catch (e) {} });
    $("[data-do=clear]", f).addEventListener("click", function () { boxes.forEach(function (b) { b.checked = false; }); count(); try { localStorage.removeItem(key); } catch (e) {} });
    $("[data-do=print]", f).addEventListener("click", function () {
      var band = f.closest(".band");
      document.body.classList.add("one"); band.classList.add("printme");
      window.print();
      document.body.classList.remove("one"); band.classList.remove("printme");
    });
    count();
  });

  /* ---------- glossary search ---------- */
  var find = $("#g-find");
  if (find) find.addEventListener("input", function () {
    var q = find.value.trim().toLowerCase(), hits = 0;
    $$(".group").forEach(function (g) {
      var any = false;
      $$("dl > div", g).forEach(function (t) { var ok = t.textContent.toLowerCase().indexOf(q) >= 0; t.hidden = !ok; if (ok) { any = true; hits++; } });
      g.hidden = !any;
    });
    var none = $("#g-none"); none.hidden = hits > 0; none.textContent = hits ? "" : "No term matches \u201c" + find.value + "\u201d. Try a shorter word.";
  });

  /* ---------- company challenge ---------- */
  var yform = $("#y-form");
  if (yform) {
    var RENT = 18000, PAY = 5000, KEEP = 3, OPEN = { cash: 20000, ar: 30000, units: 200, value: 12000 };
    var Q = [
      { size: 1, cost: 60, news: "A normal quarter. Each unit costs you 60." },
      { size: 1.05, cost: 66, news: "Your supplier raises the cost from 60 to 66 a unit. Demand is slightly above normal." },
      { size: 0.8, cost: 66, news: "The quiet season. Expect about 20% fewer orders than normal. Each unit still costs 66." },
      { size: 1.35, cost: 66, news: "The busy season. Expect about 35% more orders than normal. Each unit costs 66." }];
    var team = { 1: 0.82, 2: 1, 3: 1.12, 4: 1.2 }, terms = { 30: 0.94, 45: 1, 60: 1.05 };
    var quarter = function (s, q, d) {
      var want = Math.round(1000 * q.size * Math.pow(d.price / 100, -2.5) * team[d.team] * terms[d.days]);
      var have = s.units + d.buy, avg = have ? (s.value + d.buy * q.cost) / have : 0, sold = Math.min(want, have);
      var rev = sold * d.price, cos = sold * avg, people = d.team * PAY, store = (have - sold) * KEEP;
      var due = rev * d.days / 90, got = s.ar + rev - due, paid = d.buy * q.cost, before = s.cash + got - paid - people - RENT - store;
      var fee = before < 0 ? -before * 0.05 : 0;
      return { d: d, want: want, sold: sold, rev: rev, cos: cos, people: people, store: store, fee: fee, got: got, paid: paid, from: s,
        profit: rev - cos - people - RENT - store - fee, cash: before - fee, ar: due, units: have - sold, value: (have - sold) * avg };
    };
    /* the cautious plan to beat: normal price, two salespeople, 45 days, stock for expected orders */
    var plan = (function () { var s = OPEN, p = 0; Q.forEach(function (q) { s = quarter(s, q, { price: 100, team: 2, days: 45, buy: Math.max(0, Math.round(1000 * q.size) - s.units) }); p += s.profit; }); return p; })();
    var turn, state, past;
    var pickOf = function (n) { return Number($("input[name=" + n + "]:checked").value); };
    var choices = function () { return { price: num("y-price"), buy: Math.round(num("y-buy")), team: pickOf("y-team"), days: pickOf("y-terms") }; };
    var tiles = function (id, rows) { var b = $("#" + id); b.textContent = ""; rows.forEach(function (k) { var x = document.createElement("div"), t = document.createElement("b"), l = document.createElement("span"); x.appendChild(document.createTextNode(k[0])); t.textContent = k[1]; l.textContent = k[2]; x.appendChild(t); x.appendChild(l); b.appendChild(x); }); };
    var grid = function (id, head, rows, sums) {
      var t = $("#" + id); t.textContent = "";
      var add = function (box, cells, tag) { var tr = document.createElement("tr"); cells.forEach(function (c, i) { var e = document.createElement(tag || (i ? "td" : "th")); e.scope = tag ? "col" : i ? "" : "row"; if (e.tagName === "TD") e.removeAttribute("scope"); e.textContent = c; tr.appendChild(e); }); box.appendChild(tr); return tr; };
      if (head) add(t.appendChild(document.createElement("thead")), head, "th");
      var body = t.appendChild(document.createElement("tbody"));
      rows.forEach(function (r, i) { if (sums.indexOf(i) >= 0) add(body, r).className = "sum"; else add(body, r); });
    };
    var show = function (id) { ["y-play", "y-result", "y-end"].forEach(function (x) { $("#" + x).hidden = x !== id; }); };
    var land = function (id) { $("#" + id).focus({ preventScroll: true }); $("#game").scrollIntoView(); };
    var progress = function (over) { $("#y-turns").classList.toggle("over", !!over); $$("#y-turns li").forEach(function (l, i) { l.className = i < turn ? "done" : i === turn ? "now" : ""; }); };
    var look = function () {
      var d = choices(), q = Q[turn], bill = d.buy * q.cost + d.team * PAY + RENT, ok = d.price >= 70 && d.price <= 160 && d.buy >= 0 && d.buy <= 4000;
      put("y-check", ok ? "You will pay out " + fmt(bill) + " this quarter: " + fmt(d.buy * q.cost) + " for stock, " + fmt(d.team * PAY) + " for salespeople and " + fmt(RENT) + " for rent and office." : "Choose a price from 70 to 160 and between 0 and 4,000 units.");
      $("#y-go").disabled = !ok;
    };
    var begin = function (first) {
      put("y-title", "Quarter " + (turn + 1)); put("y-news", Q[turn].news);
      var n = $("#y-now"); n.textContent = "";
      [["Cash", state.cash], ["Customers owe you", state.ar], ["Units in stock", state.units]].forEach(function (k) { var x = document.createElement("div"), a = document.createElement("dt"), b = document.createElement("dd"); a.textContent = k[0]; b.textContent = fmt(k[1]); x.appendChild(a); x.appendChild(b); n.appendChild(x); });
      progress(); show("y-play"); look(); if (!first) land("y-title");
    };
    var advice = function (r) {
      var out = [], left = r.want - r.sold;
      if (left > r.want * 0.03) out.push("Customers wanted " + fmt(r.want) + " units and you had " + fmt(r.sold) + ". The missing " + fmt(left) + " would have brought in " + fmt(left * (r.d.price - Q[turn].cost)) + " of gross profit.");
      else if (r.units > r.want * 0.15) out.push("You have " + fmt(r.units) + " units left. They hold " + fmt(r.value) + " of cash until you sell them.");
      else out.push("Your stock was close to what customers wanted. That is hard to do.");
      if (r.profit > 0 && r.cash < r.from.cash - 500) out.push("You made a profit and your cash still fell. Look at stock and at what customers owe you.");
      if (r.profit < 0 && r.cash > r.from.cash + 500) out.push("Cash went up in a losing quarter. Old invoices came in, and that only happens once.");
      if (r.cash < 0) out.push("You ran out of cash. The bank covered it for " + fmt(r.fee) + " of interest. A real bank might have said no.");
      if (r.d.days === 60 && r.ar > r.rev * 0.6) out.push("With 60 days to pay, two thirds of this quarter\u2019s sales is still waiting to be collected.");
      if (turn > 0 && turn < 3 && r.d.price <= 100 && Q[turn].cost > 60) out.push("Each unit now costs 6 more. At this price, that comes straight out of your margin.");
      return out.slice(0, 3);
    };
    yform.addEventListener("input", look);
    yform.addEventListener("submit", function (e) {
      e.preventDefault(); look(); if ($("#y-go").disabled) return;
      var r = quarter(state, Q[turn], choices()); past.push(r);
      put("y-head", "Quarter " + (turn + 1) + ": " + (r.profit >= 0 ? "a profit of " : "a loss of ") + fmt(Math.abs(r.profit)) + (r.cash < 0 ? ", and the bank account is empty" : r.cash >= r.from.cash ? ", and cash went up" : ", and cash went down"));
      tiles("y-kpis", [["Units sold", fmt(r.sold), "Customers wanted " + fmt(r.want)], ["Gross margin", r.rev ? fmt((r.rev - r.cos) / r.rev * 100, 1) + "%" : "0%", "Of sales of " + fmt(r.rev)], ["Cash", fmt(r.cash), "It was " + fmt(r.from.cash)], ["Customers owe you", fmt(r.ar), "Due next quarter"]]);
      var pl = [["Sales", fmt(r.rev)], ["Cost of units sold", fmt(-r.cos)], ["Gross profit", fmt(r.rev - r.cos)], ["Salespeople", fmt(-r.people)], ["Rent and office", fmt(-RENT)], ["Storage", fmt(-r.store)]];
      if (r.fee) pl.push(["Bank interest", fmt(-r.fee)]);
      pl.push(["Profit", fmt(r.profit)]); grid("y-pl", null, pl, [2, pl.length - 1]);
      var li = $("#y-say"); li.textContent = ""; advice(r).forEach(function (t) { var x = document.createElement("li"); x.textContent = t; li.appendChild(x); });
      put("y-next", turn < 3 ? "Go to quarter " + (turn + 2) : "See your year");
      show("y-result");
      waterfall($("#y-cash"), [{ name: "Start", v: r.from.cash, total: 1 }, { name: "Collected", v: r.got }, { name: "Stock", v: -r.paid }, { name: "Other costs", v: -(r.people + RENT + r.store + r.fee) }, { name: "End", v: r.cash, total: 1 }]);
      state = r; land("y-head");
    });
    $("#y-next").addEventListener("click", function () {
      turn++;
      if (turn < 4) { begin(); return; }
      var sum = function (k) { return past.reduce(function (a, r) { return a + r[k]; }, 0); };
      var profit = sum("profit"), lowq = past.reduce(function (a, r, i) { return r.cash < past[a].cash ? i : a; }, 0), low = past[lowq].cash, beat = profit > plan;
      put("y-verdict", low < 0 ? (profit > 0 ? "You made " + fmt(profit) + ", but you ran out of cash on the way" : "You lost " + fmt(-profit) + " and ran out of cash")
        : profit < 0 ? "You lost " + fmt(-profit) + ", and the cash lasted" : beat ? "You made " + fmt(profit) + " and beat the cautious plan" : "You made " + fmt(profit) + " and kept the company safe");
      tiles("y-total", [["Profit for the year", fmt(profit), "Cautious plan " + fmt(plan)], ["Cash at the end", fmt(state.cash), "You started with " + fmt(OPEN.cash)], ["Lowest cash", fmt(low), "In quarter " + (lowq + 1)], ["Units sold", fmt(sum("sold")), "Customers wanted " + fmt(sum("want"))]]);
      grid("y-table", ["Quarter", "Price", "Sales", "Profit", "Cash"], past.map(function (r, i) { return [String(i + 1), fmt(r.d.price), fmt(r.rev), fmt(r.profit), fmt(r.cash)]; }).concat([["Year", "", fmt(sum("rev")), fmt(profit), fmt(state.cash)]]), [4]);
      progress(true); show("y-end");
      waterfall($("#y-bridge"), [{ name: "Cash at start", v: OPEN.cash, total: 1 }, { name: "Profit", v: profit }, { name: "Customers owe", v: OPEN.ar - state.ar }, { name: "Stock", v: OPEN.value - state.value }, { name: "Cash at end", v: state.cash, total: 1 }]);
      land("y-verdict");
    });
    var start = function (first) { turn = 0; state = OPEN; past = []; yform.reset(); begin(first); };
    $("#y-again").addEventListener("click", function () { start(); });
    $("#y-print").addEventListener("click", function () { window.print(); });
    start(true);
  }

  /* ---------- practice questions ---------- */
  var quizzes = $$(".quiz");
  quizzes.forEach(function (q) {
    q.addEventListener("submit", function (e) {
      e.preventDefault();
      var v = parseFloat($("input", q).value.replace(/[\u2212\u2013]/g, "-").replace(/[,\s%]/g, "")), say = $(".status", q);
      if (!isFinite(v)) { say.textContent = "Enter a number."; return; }
      var ok = Math.abs(v - Number(q.getAttribute("data-answer"))) < (Number(q.getAttribute("data-tol")) || 0.05);
      say.textContent = ok ? "Correct." : "Not yet. The working is below, so follow it and try again.";
      $(".why", q).hidden = false;
      q.classList.toggle("done", ok);
      var s = $("#score"); if (s) s.textContent = quizzes.filter(function (x) { return x.classList.contains("done"); }).length + " of " + quizzes.length + " correct so far.";
    });
  });

  /* ---------- contact form ---------- */
  var form = $("#enquiry");
  if (form) {
    var want = new URLSearchParams(location.search).get("about");
    if (want) $$("option", form).forEach(function (op) { if (op.getAttribute("data-s") === want) op.selected = true; });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var say = $("#form-status"), f = new FormData(form), btn = $("button", form);
      if (formsOn) {
        btn.disabled = true; say.textContent = "Sending your message.";
        sendForm("enquiry", f)
          .then(function () { form.reset(); say.textContent = "Message sent. Thank you, we will reply by email."; })
          .catch(function () { say.textContent = "Your message was not sent. Check your connection and try again" + (cfg.email ? ", or write to " + cfg.email + "." : "."); })
          .then(function () { btn.disabled = false; });
      } else if (cfg.email) {
        var body = ["Name: " + f.get("name"), "Company: " + f.get("company"), "Email: " + f.get("email"), "Needs: " + f.get("need"), "", f.get("message")].join("\n");
        location.href = "mailto:" + cfg.email + "?subject=" + encodeURIComponent("Enquiry from " + (f.get("company") || f.get("name"))) + "&body=" + encodeURIComponent(body);
        say.textContent = "Your email app should now be open with the message ready to send. If it is not, write to " + cfg.email + ".";
      } else say.textContent = "This form is not connected yet, so nothing was sent. Site owner: add an email address in assets/js/config.js.";
    });
  }
  // Lesson videos are for watching here: no Download in the player, and no "Save video as" on a right-click or a long press.
  document.addEventListener("contextmenu", function (e) { if (e.target.closest && e.target.closest("video")) e.preventDefault(); });
  $$("video[controls]").forEach(function (v) { v.setAttribute("controlslist", "nodownload"); v.style.webkitTouchCallout = "none"; });
})();
