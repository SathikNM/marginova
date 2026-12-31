// Course badges and certificates. Everything is drawn in the visitor's browser: no name leaves it.
// award-data.js (written by the build) lists the courses. The signature comes from config.js.
(function () {
  "use strict";
  var DATA = window.MNV_COURSES || {}, C = window.MARGINOVA || {};
  var all = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var read = function (k, none) { try { return JSON.parse(localStorage.getItem(k)) || none; } catch (e) { return none; } };
  var save = function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
  var two = function (n) { return (n < 10 ? "0" : "") + n; };

  /* ---- which courses are finished ---- */
  var doneOf = function (id) { // how many lessons or steps are finished
    var c = DATA[id], list = c.kind === "step" ? read("mnv-learn", {})[id] : read(c.key, []), n = 0;
    list = Array.isArray(list) ? list.map(String) : [];
    for (var i = 1; i <= c.count; i++) if (list.indexOf(String(i)) >= 0) n++;
    return n;
  };
  var code = function () {
    var abc = "ABCDEFGHJKMNPQRSTUVWXYZ23456789", a = new Uint32Array(8), s = "";
    crypto.getRandomValues(a);
    for (var i = 0; i < 8; i++) s += (i === 4 ? "-" : "") + abc[a[i] % abc.length];
    return "MN-" + s;
  };
  // the finish date and number are set once, when the last lesson is done
  var record = function (id) {
    var log = read("mnv-finished", {}), on = doneOf(id) >= DATA[id].count;
    if (on && !log[id]) { var d = new Date(); log[id] = { date: d.getFullYear() + "-" + two(d.getMonth() + 1) + "-" + two(d.getDate()), no: code() }; save("mnv-finished", log); }
    if (!on && log[id]) { delete log[id]; save("mnv-finished", log); }
    return on ? log[id] : null;
  };
  var words = function (c) { return c.count + " " + c.kind + (c.count === 1 ? "" : "s"); };
  var nice = function (iso) { var p = iso.split("-"); return +p[2] + " " + ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"][p[1] - 1] + " " + p[0]; };

  /* ---- drawing ---- */
  var HEAD = 'Outfit,"Segoe UI","Nirmala UI",system-ui,sans-serif', TEXT = 'Figtree,"Segoe UI","Nirmala UI",system-ui,sans-serif';
  var picture = function (src) { return new Promise(function (ok, no) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = no; i.src = src; }); };
  var ready, load = function () {
    return ready = ready || Promise.all([picture("assets/img/medal.svg"), picture("assets/img/logo-certificate.svg"), C.signImage ? picture(C.signImage).catch(function () { return null; }) : null, document.fonts.load("600 40px Outfit"), document.fonts.load("700 40px Outfit"), document.fonts.load("500 16px Outfit"), document.fonts.load("400 16px Figtree")]).then(function (r) { return { medal: r[0], logo: r[1], sign: r[2] }; }, function (e) { ready = null; throw e; });
  };
  var wide = function (g, font, t) { g.font = font; return g.measureText(t).width; };
  var wrap = function (g, font, t, w) {
    var rows = [], row = "";
    t.split(/\s+/).forEach(function (x) { var next = row ? row + " " + x : x; if (row && wide(g, font, next) > w) { rows.push(row); row = x; } else row = next; });
    return rows.concat(row);
  };
  var badge = function (g, art, name, x, y, size) { // the medal is drawn on a 1200 grid
    g.save(); g.translate(x, y); g.scale(size / 1200, size / 1200); g.drawImage(art.medal, 0, 0, 1200, 1200);
    g.fillStyle = "#12398F"; g.textAlign = "center"; g.textBaseline = "alphabetic";
    name = name.split(":")[0];
    var f = function (s) { return "700 " + s + "px " + HEAD; }, one = Math.min(112, 98000 / wide(g, f(100), name)), w = name.split(" "), best = null;
    if (one >= 78 || w.length < 2) { g.font = f(one); g.fillText(name, 600, 763 + one * .35); }
    else {
      for (var i = 1; i < w.length; i++) { var a = w.slice(0, i).join(" "), b = w.slice(i).join(" "), m = Math.max(wide(g, f(100), a), wide(g, f(100), b)); if (!best || m < best.m) best = { a: a, b: b, m: m }; }
      var s = Math.min(72, 98000 / best.m); g.font = f(s); g.fillText(best.a, 600, 763 - s * .18); g.fillText(best.b, 600, 763 + s * .88);
    }
    g.restore();
  };
  var ring = function (g, r, amp, n, ph) {
    g.beginPath();
    for (var i = 0; i <= 900; i++) { var a = 2 * Math.PI * i / 900, q = r + amp * Math.cos(n * a + ph); g.lineTo(160 + q * Math.sin(a), 397 - q * Math.cos(a)); }
    g.stroke();
  };
  var certificate = function (canvas, art, c, who, got, px) { // drawn on an A4 landscape grid of 1123 by 794
    canvas.width = px; canvas.height = Math.round(px * 210 / 297);
    var g = canvas.getContext("2d"), k, x, X = 584, W = 475;
    g.scale(px / 1123, canvas.height / 794);
    g.fillStyle = "#fff"; g.fillRect(0, 0, 1123, 794);
    var blue = g.createLinearGradient(0, 0, 0, 794); blue.addColorStop(0, "#1A47B3"); blue.addColorStop(1, "#0D2C74");
    g.save(); g.beginPath(); g.rect(0, 0, 320, 794); g.clip(); g.fillStyle = blue; g.fillRect(0, 0, 320, 794);
    g.strokeStyle = "rgba(127,162,240,.2)"; g.lineWidth = 1;
    [[215, 34, 24], [305, 40, 32], [400, 46, 40]].forEach(function (r) { for (k = 0; k < 8; k++) ring(g, r[0], r[1], r[2], k * Math.PI / 4); });
    g.restore();
    g.fillStyle = "#F0AE1B"; g.fillRect(320, 0, 7, 794);
    g.strokeStyle = "rgba(201,133,6,.6)"; g.lineWidth = .8;
    [13, 781].forEach(function (y) { for (k = 0; k < 6; k++) { g.beginPath(); for (x = 328; x <= 1124; x += 2) g.lineTo(x, y + 5 * Math.sin(x / 9 + k * Math.PI / 3)); g.stroke(); } });
    badge(g, art, c.name, 104, 181, 432);
    g.drawImage(art.logo, X - 3, 74, 206, 206 * art.logo.naturalHeight / art.logo.naturalWidth);
    var put = function (font, colour, t, px, y) { g.font = font; g.fillStyle = colour; g.fillText(t, px, y); };
    var BLUE = "#12398F", INK = "#0E1B3D", SOFT = "#46527A", y;
    put("600 37px " + HEAD, BLUE, "Certificate of completion", X, 204);
    put("400 17px " + TEXT, SOFT, "This certificate is awarded to", X, 254);
    // the name: one line if it fits at a good size, otherwise two
    var nf = function (s) { return "600 " + s + "px " + HEAD; }, size = 56, rows = [who];
    while (size > 34 && wide(g, nf(size), who) > W) size--;
    if (wide(g, nf(size), who) > W) { rows = wrap(g, nf(size), who, W); while (size > 14 && (rows.length > 2 || rows.some(function (r) { return wide(g, nf(size), r) > W; }))) { size--; rows = wrap(g, nf(size), who, W); } }
    y = 262;
    rows.forEach(function (r) { y += size * 1.12; put(nf(size), INK, r, X, y - size * .12); });
    y += 16; g.fillStyle = "#F0AE1B"; g.fillRect(X, y, W, 3);
    y += 37; put("400 17px " + TEXT, SOFT, "for completing the " + c.count + "-" + c.kind + " " + (c.what || "course"), X, y);
    var tf = "600 31px " + HEAD, title = wrap(g, tf, c.name, W), tw = W; // even out two lines, so no word stands alone
    while (title.length === 2 && tw > 200) { var t = wrap(g, tf, c.name, tw -= 8); if (t.length > 2 || t.some(function (r) { return wide(g, tf, r) > W; })) break; title = t; }
    var half = c.name.replace(": ", ":\n").split("\n"); if (title.length === 2 && half.length === 2 && half.every(function (r) { return wide(g, tf, r) <= W; })) title = half;
    y += 1; title.forEach(function (r) { y += 36; put("600 31px " + HEAD, BLUE, r, X, y); });
    y += 13; if (c.skills) wrap(g, "400 15.5px " + TEXT, c.skills, W).forEach(function (r) { y += 23; put("400 15.5px " + TEXT, SOFT, r, X, y); });
    [[X, nice(got.date), "Date completed"], [X + 253, art.sign ? "" : "Marginova", art.sign ? C.signTitle || "For Marginova" : "Issued by"]].forEach(function (d) {
      put("500 16px " + HEAD, INK, d[1], d[0], 654); g.fillStyle = "#9FB0DA"; g.fillRect(d[0], 662, 221, 1); put("400 13.5px " + TEXT, SOFT, d[2], d[0], 685);
    });
    if (art.sign) { var sw = 158, sh = sw * art.sign.naturalHeight / art.sign.naturalWidth; g.drawImage(art.sign, X + 257, 657 - sh, sw, sh); }
    put("400 13px " + TEXT, SOFT, "Certificate number " + got.no, X, 722);
  };
  var blob = function (canvas, type, q) { return new Promise(function (ok, no) { canvas.toBlob(function (b) { if (b) ok(b); else no(new Error("No picture")); }, type, q); }); };
  // a one-page A4 PDF around the picture
  var pdf = function (jpg, w, h) {
    var parts = [], at = 0, xref = [], enc = new TextEncoder();
    var add = function (s) { var b = typeof s === "string" ? enc.encode(s) : s; parts.push(b); at += b.size === undefined ? b.length : b.size; };
    var obj = function (n, s) { xref[n] = at; add(n + " 0 obj\n" + s); };
    var draw = "q 841.89 0 0 595.28 0 0 cm /P Do Q";
    add("%PDF-1.4\n");
    obj(1, "<</Type/Catalog/Pages 2 0 R>>\nendobj\n");
    obj(2, "<</Type/Pages/Kids[3 0 R]/Count 1>>\nendobj\n");
    obj(3, "<</Type/Page/Parent 2 0 R/MediaBox[0 0 841.89 595.28]/Resources<</XObject<</P 5 0 R>>>>/Contents 4 0 R>>\nendobj\n");
    obj(4, "<</Length " + draw.length + ">>\nstream\n" + draw + "\nendstream\nendobj\n");
    obj(5, "<</Type/XObject/Subtype/Image/Width " + w + "/Height " + h + "/ColorSpace/DeviceRGB/BitsPerComponent 8/Filter/DCTDecode/Length " + jpg.size + ">>\nstream\n"); add(jpg); add("\nendstream\nendobj\n");
    obj(6, "<</Title(Marginova certificate of completion)/Producer(Marginova)>>\nendobj\n");
    var start = at, t = "xref\n0 7\n0000000000 65535 f \n";
    for (var i = 1; i < 7; i++) t += ("0000000000" + xref[i]).slice(-10) + " 00000 n \n";
    add(t + "trailer\n<</Size 7/Root 1 0 R/Info 6 0 R>>\nstartxref\n" + start + "\n%%EOF\n");
    return new Blob(parts, { type: "application/pdf" });
  };
  var give = function (b, name) { var a = document.createElement("a"), u = URL.createObjectURL(b); a.href = u; a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 60000); };

  /* ---- course and lesson pages ---- */
  var show = function () {
    all("[data-award]").forEach(function (box) {
      var id = box.getAttribute("data-award"), c = DATA[id]; if (!c) return;
      var on = !!record(id), n = doneOf(id), h = box.querySelector("h2"), p = box.querySelector(".lead"), a = box.querySelector("a");
      box.classList.toggle("won", on); a.hidden = !on;
      h.textContent = on ? "You earned your badge and certificate" : "Earn a badge and a certificate";
      p.textContent = on ? "Type your name, then download both." : "Finish all " + words(c) + ", then type your name to download both. " + (n ? "You have finished " + n + " of " + c.count + "." : "They are free.");
    });
    all("[data-award-go]").forEach(function (a) { var id = a.getAttribute("data-award-go"); if (DATA[id]) a.hidden = !record(id); });
  };
  document.addEventListener("mnv-progress", show);
  window.addEventListener("pageshow", show);
  show();
  var pics = all("canvas[data-badge]");
  if (pics.length) load().then(function (art) { pics.forEach(function (k) { k.width = k.height = 800; badge(k.getContext("2d"), art, k.getAttribute("data-badge"), 0, 0, 800); }); }).catch(function () { pics.forEach(function (k) { k.hidden = true; }); });

  /* ---- certificate.html ---- */
  var desk = document.getElementById("award"); if (!desk) return;
  var part = function (n) { return desk.querySelector("[data-part=" + n + "]"); }, id = new URLSearchParams(location.search).get("course"), c = Object.prototype.hasOwnProperty.call(DATA, id) ? DATA[id] : null;
  if (!c) {
    part("list").hidden = false;
    var ul = part("list").querySelector("ul"), ids = Object.keys(DATA).filter(function (k) { return doneOf(k) > 0; }).sort(function (a, b) { return doneOf(b) / DATA[b].count - doneOf(a) / DATA[a].count; });
    part("list").querySelector("[data-none]").hidden = !!ids.length;
    ids.forEach(function (k) {
      var on = !!record(k), li = document.createElement("li"), h = document.createElement("h3"), p = document.createElement("p"), a = document.createElement("a");
      h.textContent = DATA[k].name; a.className = "more"; a.href = on ? "certificate.html?course=" + k : DATA[k].url; a.textContent = on ? "Get your badge and certificate" : "Continue the course";
      p.textContent = on ? "Finished" : doneOf(k) + " of " + words(DATA[k]) + " finished"; li.append(h, p, a); ul.appendChild(li);
    });
    return;
  }
  var got = record(id);
  if (!got) {
    part("wait").hidden = false;
    part("wait").querySelector("h1").textContent = "Finish “" + c.name + "” first";
    part("wait").querySelector(".lead").textContent = "You have finished " + doneOf(id) + " of " + words(c) + ". Your badge and certificate open when all of them are marked as done. Progress is saved in the browser you used for the course.";
    part("wait").querySelector("a").href = c.url;
    return;
  }
  part("make").hidden = false;
  // LinkedIn opens its own form with these details filled in. The learner checks and saves them there.
  var when = got.date.split("-"), site = C.siteUrl || location.origin;
  document.getElementById("aw-linkedin").href = "https://www.linkedin.com/profile/add?startTask=CERTIFICATION_NAME&name=" + encodeURIComponent(c.name) + "&organizationName=Marginova&issueYear=" + when[0] + "&issueMonth=" + +when[1] + "&certId=" + encodeURIComponent(got.no) + "&certUrl=" + encodeURIComponent(site + "/" + c.url.split("#")[0]);
  part("make").querySelector("h1 span").textContent = c.name;
  var form = part("make").querySelector("form"), input = document.getElementById("aw-name"), say = form.querySelector(".status"), view = document.getElementById("aw-cert"), small = document.getElementById("aw-badge");
  var tidy = function () { return input.value.replace(/\s+/g, " ").trim(); };
  var draw = function () { load().then(function (art) { certificate(view, art, c, tidy() || "Your name", got, 1684); view.setAttribute("aria-label", "Your certificate: " + (tidy() || "your name") + ", " + c.name + ", " + nice(got.date)); }).catch(function () { say.textContent = "The certificate could not load. Check your connection and reload the page."; }); };
  try { input.value = localStorage.getItem("mnv-name") || ""; } catch (e) {}
  var wait; input.addEventListener("input", function () { clearTimeout(wait); wait = setTimeout(draw, 120); input.removeAttribute("aria-invalid"); say.textContent = ""; });
  draw();
  load().then(function (art) { small.width = small.height = 800; badge(small.getContext("2d"), art, c.name, 0, 0, 800); }).catch(function () {});
  var make = function (what, b) {
    var who = tidy();
    if (!who && what !== "badge") { input.setAttribute("aria-invalid", "true"); say.textContent = "Type your name first."; input.focus(); return; }
    try { if (who) localStorage.setItem("mnv-name", who); } catch (e) {}
    b.disabled = true; say.textContent = "Preparing your file.";
    if (what !== "badge") document.dispatchEvent(new CustomEvent("mnv-certificate", { detail: { id: id, name: c.name, no: got.no } })); // counted by signal.js, without the name
    load().then(function (art) {
      var k = document.createElement("canvas");
      if (what === "badge") { k.width = k.height = 1200; badge(k.getContext("2d"), art, c.name, 0, 0, 1200); return blob(k, "image/png").then(function (x) { give(x, "marginova-badge-" + id + ".png"); }); }
      certificate(k, art, c, who, got, what === "pdf" ? 3508 : 2400);
      if (what === "png") return blob(k, "image/png").then(function (x) { give(x, "marginova-certificate-" + id + ".png"); });
      return blob(k, "image/jpeg", .93).then(function (x) { give(pdf(x, k.width, k.height), "marginova-certificate-" + id + ".pdf"); });
    }).then(function () { say.textContent = what === "badge" ? "Your badge is in your downloads." : "Your certificate is in your downloads."; }, function () { say.textContent = "The file could not be made. Reload the page and try again."; }).then(function () { b.disabled = false; });
  };
  all("[data-make]", desk).forEach(function (b) { b.addEventListener("click", function () { make(b.getAttribute("data-make"), b); }); });
  form.addEventListener("submit", function (e) { e.preventDefault(); make("pdf", form.querySelector("[data-make=pdf]")); });
})();
