// The ambassador dashboard: sign in with an emailed code, read and sign the agreement, then see the students and the signed PDF.
// Everything comes from the inbox script (_build/admin/Ambassadors.gs), which checks the session each time. This page holds no data of its own.
(function () {
  "use strict";
  var cfg = window.MARGINOVA || {}, root = document.getElementById("amb-app"), KEY = "mnv-amb-in", mem = "", D = null, strokes = [];
  if (!root) return;
  var $ = function (s, r) { return (r || root).querySelector(s); };
  var get = function () { try { return localStorage.getItem(KEY) || mem; } catch (e) { return mem; } };
  var put = function (v) { mem = v; try { if (v) localStorage.setItem(KEY, v); else localStorage.removeItem(KEY); } catch (e) {} };
  // every value is placed as text, never as HTML
  var el = function (tag, cls, kids) { var e = document.createElement(tag); if (cls) e.className = cls; [].concat(kids === undefined ? [] : kids).forEach(function (k) { e.append(k); }); return e; };
  var day = function (t) { return new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }); };
  var post = function (o) {
    return fetch(cfg.inbox, { method: "POST", body: JSON.stringify(o) }).then(function (r) { return r.json(); }, function () { throw new Error("net"); }).then(function (r) { if (r.ok) return r; throw new Error(r.why || "net"); });
  };
  var SAY = {
    net: "That did not go through. Check your connection and try again.", busy: "We cannot send an email right now. Please try again in about an hour.",
    code: "This code is not right, or it is too old. Check the newest email, or ask for a new code.", signin: "You were signed out. Please sign in again.",
    name: "Type your full name in English letters, and tick the box to agree.", age: "Tell us that you are 18 or older, or give the name of the parent or guardian who agreed.",
    sign: "We could not read the signature. Clear it and sign again, or use your typed name.", version: "The agreement changed while this page was open. Reload the page and read it again.", unsigned: "There is no signed agreement yet."
  };
  var words = function (e) { return SAY[e.message] || SAY.net; };
  var step = function (name) { ["wait", "in", "code", "home"].forEach(function (x) { $("[data-step=" + x + "]").hidden = x !== name; }); };
  var fail = function (e, say) { if (e.message === "signin") { put(""); step("in"); $("#am-in .status").textContent = SAY.signin; } else say.textContent = words(e); };

  /* ---- sign in ---- */
  var mail = "", ask = $("#am-in"), check = $("#am-code");
  var send = function (say, go) {
    go.disabled = true; say.textContent = "One moment.";
    return post({ form: "amb-code", email: mail }).then(function () { say.textContent = ""; step("code"); $("#am-sent").textContent = mail; $(".status", check).textContent = ""; $("#ac-code").value = ""; $("#ac-code").focus(); }, function (e) { say.textContent = words(e); }).then(function () { go.disabled = false; });
  };
  ask.addEventListener("submit", function (e) {
    e.preventDefault(); mail = ask.elements.email.value.trim(); var say = $(".status", ask);
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mail)) { say.textContent = "Check your email address, such as name@example.com."; return; }
    send(say, $("[type=submit]", ask));
  });
  check.addEventListener("submit", function (e) {
    e.preventDefault(); var say = $(".status", check), go = $("[type=submit]", check), code = check.elements.code.value.replace(/\D/g, "");
    if (code.length !== 6) { say.textContent = "The code has six numbers."; return; }
    go.disabled = true; say.textContent = "One moment.";
    post({ form: "amb-in", email: mail, code: code }).then(function (r) { put(r.token); say.textContent = ""; home(r.data); $("#ad-hi").focus(); }, function (x) { say.textContent = words(x); }).then(function () { go.disabled = false; });
  });
  $("#am-again").addEventListener("click", function () { var b = this; send($(".status", check), b).then(function () { $(".status", check).textContent = "We sent a new code. Use the newest email."; }); });
  $("#am-back").addEventListener("click", function () { step("in"); ask.elements.email.focus(); });
  $("#ad-out").addEventListener("click", function () { var t = get(); put(""); D = null; noBadge(); strokes = []; form.reset(); $("#as-name").value = ""; $("#as-par").hidden = true; $("#as-draw").hidden = false; $("#ad-saved").hidden = true; post({ form: "amb-out", token: t }).catch(function () {}); step("in"); $(".status", ask).textContent = "You are signed out."; ask.elements.email.focus(); });

  /* ---- the dashboard ---- */
  var agreement = function (box) {
    var a = D.agreement; box.textContent = "";
    box.append(el("h3", "", a.title), el("p", "", a.intro), el("ul", "", a.glance.map(function (g) { return el("li", "", g[0] + ": " + g[1].charAt(0).toLowerCase() + g[1].slice(1) + "."); })));
    a.parts.forEach(function (p, i) {
      box.append(el("h4", "", (i + 1) + ". " + p[0])); var ul = null;
      p[1].forEach(function (t) { if (t.indexOf("- ") === 0) { if (!ul) { ul = el("ul"); box.append(ul); } ul.append(el("li", "", t.slice(2))); } else { ul = null; box.append(el("p", "", t)); } });
    });
  };
  var home = function (d) {
    D = d; var s = d.signed, list = d.students || [];
    $("#ad-hi").textContent = "Hello, " + d.name.split(" ")[0]; $("#ad-who").textContent = "Student ambassador, " + d.university + ". Since " + day(d.since) + ".";
    $("#ad-todo").hidden = !!s; $("#ad-done").hidden = !s;
    agreement($("#ad-text"));
    if (!s) { if (!$("#as-name").value) $("#as-name").value = d.name; step("home"); pad.fit(); return; }
    $("#ad-n").textContent = list.length; $("#ad-v").textContent = d.visits || 0;
    $("#ad-s").textContent = list.reduce(function (n, x) { return n + x.started; }, 0); $("#ad-f").textContent = list.reduce(function (n, x) { return n + x.finished; }, 0);
    $("#ad-link").value = d.link; $("#ad-wa").href = "https://wa.me/?text=" + encodeURIComponent("I am learning finance free on Marginova. Start with my link: " + d.link);
    $("#ad-listed").textContent = d.listed ? "Your name is in the sign-up form, so students can also choose you there." : "Your name is not in the sign-up form at the moment. Write to hello@marginovaai.com if you want it back.";
    var body = $("#ad-rows"); body.textContent = "";
    list.forEach(function (x) { var th = el("th", "", x.name); th.scope = "row"; body.append(el("tr", "", [th, el("td", "", day(x.when)), el("td", "", String(x.started)), el("td", "", String(x.finished))])); });
    $("#ad-table").hidden = !list.length; $("#ad-none").hidden = !!list.length;
    $("#ad-sno").textContent = s.no; $("#ad-sname").textContent = s.name; $("#ad-swhen").textContent = day(s.when);
    var old = $("#ad-sign"); old.textContent = "";
    if (s.sign) { var NS = "http://www.w3.org/2000/svg", v = document.createElementNS(NS, "svg"), p = document.createElementNS(NS, "path"); v.setAttribute("viewBox", "0 0 600 200"); v.setAttribute("role", "img"); v.setAttribute("aria-label", "Your signature"); p.setAttribute("d", s.sign.split(";").map(function (k) { var q = k.split(" "); return "M" + q[0] + (q.length > 1 ? "L" + q.slice(1).join(" ") : "h.1"); }).join("")); v.append(p); old.append(v); }
    else old.append(el("i", "", s.name));
    step("home");
  };

  /* ---- the signature: lines on a grid of 600 by 200, so it stays sharp in the PDF ---- */
  var pad = (function () {
    var c = $("#as-pad"), g = c.getContext("2d"), on = null;
    var draw = function () {
      var k = c.width / 600; g.clearRect(0, 0, c.width, c.height); g.lineWidth = 4.5 * k; g.lineCap = g.lineJoin = "round"; g.strokeStyle = g.fillStyle = "#12398F";
      strokes.forEach(function (s) { g.beginPath(); s.forEach(function (p, i) { g[i ? "lineTo" : "moveTo"](p[0] * k, p[1] * k); }); if (s.length < 2) g.lineTo(s[0][0] * k + .1, s[0][1] * k); g.stroke(); });
      $("#as-hint").hidden = strokes.length > 0;
    };
    var at = function (e) { var b = c.getBoundingClientRect(), f = function (v, m) { return Math.max(0, Math.min(m, Math.round(v))); }; return [f((e.clientX - b.left) / b.width * 600, 600), f((e.clientY - b.top) / b.height * 200, 200)]; };
    c.addEventListener("pointerdown", function (e) { e.preventDefault(); c.setPointerCapture(e.pointerId); on = [at(e)]; strokes.push(on); draw(); });
    c.addEventListener("pointermove", function (e) { if (!on) return; var p = at(e), q = on[on.length - 1]; if (Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1]) < 4) return; on.push(p); draw(); });
    ["pointerup", "pointercancel"].forEach(function (n) { c.addEventListener(n, function () { on = null; }); });
    $("#as-clear").addEventListener("click", function () { strokes = []; draw(); });
    return { fit: function () { var w = Math.round(c.clientWidth * (window.devicePixelRatio || 1)); if (!w) return; c.width = w; c.height = Math.round(w / 3); draw(); }, text: function () { return strokes.map(function (s) { return s.map(function (p) { return p.join(","); }).join(" "); }).join(";"); } };
  })();
  window.addEventListener("resize", pad.fit);
  var form = $("#ad-form"), typed = $("#as-typed"), under = $("#as-under");
  typed.addEventListener("change", function () { $("#as-draw").hidden = typed.checked; if (!typed.checked) pad.fit(); });
  form.addEventListener("change", function () { $("#as-par").hidden = !under.checked; $("#as-parent").required = under.checked; });
  form.addEventListener("submit", function (e) {
    e.preventDefault(); var say = $(".status", form), go = $("[type=submit]", form), sign = typed.checked ? "" : pad.text();
    if (!form.reportValidity()) return;
    if (!typed.checked && !sign) { say.textContent = "Sign in the box with your finger or mouse, or choose to use your typed name."; $("#as-pad").scrollIntoView({ block: "center" }); return; }
    if (sign.length > 12000) { say.textContent = "This signature is too long to save. Clear it and sign with fewer lines."; return; }
    go.disabled = true; say.textContent = "Signing. This takes a few seconds.";
    post({ form: "amb-sign", token: get(), version: D.agreement.version, name: $("#as-name").value, sign: sign, agree: $("#as-agree").checked ? "yes" : "", adult: under.checked ? "" : "yes", under: under.checked ? "yes" : "", parent: $("#as-parent").value, page: $("#as-page").checked ? "yes" : "" })
      .then(function (r) { say.textContent = ""; home(r.data); $("#ad-saved").hidden = false; $("#ad-hi").focus(); scrollTo(0, 0); }, function (x) { fail(x, say); }).then(function () { go.disabled = false; });
  });

  /* ---- PDF, link ---- */
  var file = null, pdf = function () {
    return file ? Promise.resolve(file) : post({ form: "amb-pdf", token: get() }).then(function (r) {
      var b = atob(r.pdf), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
      return file = { url: URL.createObjectURL(new Blob([u], { type: "application/pdf" })), name: r.file };
    });
  };
  var told = $("#ad-pdfsay");
  $("#ad-open").addEventListener("click", function () {
    var w = window.open("", "_blank"); told.textContent = "Opening your PDF."; // opened now, because browsers block a window that comes later
    pdf().then(function (f) { told.textContent = ""; if (w) w.location = f.url; else location.href = f.url; }, function (e) { if (w) w.close(); fail(e, told); });
  });
  $("#ad-save").addEventListener("click", function () {
    told.textContent = "Preparing your PDF.";
    pdf().then(function (f) { var a = el("a"); a.href = f.url; a.download = f.name; document.body.append(a); a.click(); a.remove(); told.textContent = "Saved. Look in your downloads."; }, function (e) { fail(e, told); });
  });
  $("#ad-copy").addEventListener("click", function () { var b = this, i = $("#ad-link"); i.select(); (navigator.clipboard ? navigator.clipboard.writeText(i.value) : Promise.reject()).catch(function () { document.execCommand("copy"); }).then(function () { b.textContent = "Copied"; setTimeout(function () { b.textContent = "Copy"; }, 2000); }); });

  /* ---- the badge with the signed name: drawn here in the browser, 1600 by 1900, ready for LinkedIn ---- */
  var badge = null, bsay = $("#ab-say"), pic = $("#ab-pic");
  var rows = function (g, font, size, least, text, w) { // the largest size that fits on one line, or else two lines
    var set = function (s) { g.font = font.replace("@", s); }, wide = function (t) { return g.measureText(t).width; }, s = size, a = text.split(" "), best = null;
    for (set(s); wide(text) > w && s > least; set(--s)); if (wide(text) <= w) return { size: s, list: [text] };
    for (var i = 1; i < a.length; i++) { var two = [a.slice(0, i).join(" "), a.slice(i).join(" ")], m = Math.max(wide(two[0]), wide(two[1])); if (!best || m < best.m) best = { m: m, two: two }; }
    if (!best) best = { m: wide(text), two: [text] };
    s = Math.min(s, Math.floor(s * w / best.m)); set(s); return { size: s, list: best.two };
  };
  var drawBadge = function () {
    var img = new Image(), F = 'px Outfit,"Segoe UI",system-ui,sans-serif';
    return Promise.all([new Promise(function (ok, no) { img.onload = ok; img.onerror = no; img.src = "assets/img/ambassador.svg"; }), document.fonts.load("800 100px Outfit"), document.fonts.load("700 50px Outfit")]).then(function () {
      var g = pic.getContext("2d"), round = function (x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
      g.fillStyle = "#12398F"; g.fillRect(0, 0, 1600, 1900); g.fillStyle = "#fff"; round(40, 40, 1520, 1820, 52); g.fill(); g.strokeStyle = "#F0AE1B"; g.lineWidth = 6; round(65, 65, 1470, 1770, 34); g.stroke();
      g.drawImage(img, 270, 105, 1060, 1060); g.textAlign = "center"; g.textBaseline = "alphabetic";
      var write = function (font, size, least, text, colour, y, up) { var r = rows(g, font, size, least, text, 1300); g.fillStyle = colour; r.list.forEach(function (t, i) { g.fillText(t, 800, y - (up ? (r.list.length - 1 - i) * r.size * 1.08 : -i * r.size * 1.2)); }); };
      write("800 @" + F, 104, 74, D.signed.name, "#0D2C74", 1337, true);
      g.fillStyle = "#F0AE1B"; round(710, 1382, 180, 9, 4.5); g.fill();
      write("700 @" + F, 57, 57, "Marginova Student Ambassador", "#2158D9", 1480); write("700 @" + F, 50, 38, D.university, "#46527A", 1564); write("700 @" + F, 46, 46, "marginovaai.com", "#0D2C74", 1752);
      pic.setAttribute("aria-label", "Ambassador badge for " + D.signed.name + ", " + D.university);
      return new Promise(function (ok, no) { pic.toBlob(function (b) { if (b) ok(b); else no(); }, "image/png"); });
    }).then(function (b) { return badge = new File([b], "marginova-ambassador-badge-" + (D.signed.name.toLowerCase().normalize("NFD").replace(/[^a-z]+/g, "-").replace(/^-|-$/g, "") || "student") + ".png", { type: "image/png" }); });
  };
  $("#ab-make").addEventListener("click", function () {
    var b = this; b.disabled = true; bsay.textContent = "Drawing your badge.";
    drawBadge().then(function () {
      $("#ab-plain").hidden = true; pic.hidden = false; b.hidden = true; $("#ab-save").hidden = false; $("#ab-save").focus({ preventScroll: true }); bsay.textContent = "Your badge is ready.";
      $("#ab-share").hidden = !(navigator.canShare && navigator.canShare({ files: [badge] }));
    }, function () { bsay.textContent = "The badge was not drawn. Check your connection and try again."; }).then(function () { b.disabled = false; });
  });
  $("#ab-save").addEventListener("click", function () { var a = el("a"), u = URL.createObjectURL(badge); a.href = u; a.download = badge.name; document.body.append(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 60000); bsay.textContent = "Saved. Look in your downloads."; });
  $("#ab-share").addEventListener("click", function () { navigator.share({ files: [badge], title: "Marginova Student Ambassador" }).catch(function () {}); });
  var noBadge = function () { badge = file = null; pic.hidden = true; $("#ab-plain").hidden = false; $("#ab-make").hidden = false; $("#ab-save").hidden = $("#ab-share").hidden = true; bsay.textContent = told.textContent = ""; }; // the next person on this computer starts clean

  /* ---- start ---- */
  if (!cfg.inbox) { step("in"); $(".status", ask).textContent = "The dashboard is not connected yet."; return; }
  if (!get()) { step("in"); return; }
  step("wait");
  post({ form: "amb-me", token: get() }).then(function (r) { home(r.data); }, function (e) { step("in"); if (e.message === "signin") put(""); $(".status", ask).textContent = e.message === "signin" ? SAY.signin : "We could not load your dashboard. Check your connection and reload the page."; });
})();
