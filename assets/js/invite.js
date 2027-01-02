// Invite a friend (invite.html): the learner's own link, how many friends joined with it, and the badge after three.
// The link holds a code made from the learner's key, never the key itself. The inbox script (_build/admin/Friends.gs) makes the same code and sends back one number.
(function () {
  "use strict";
  var cfg = window.MARGINOVA || {}, app = document.getElementById("invite-app"); if (!app) return;
  var $ = function (s) { return app.querySelector(s); }, need = +app.getAttribute("data-need"), WON = "mnv-friends", code = "", file = null, wait = 0;
  var read = function (k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } };
  var say = $("#iv-say"), again = $("#iv-again"), form = $("#iv-form"), name = $("#iv-name"), told = form.querySelector(".status"), pic = $("#iv-pic"), share = $("#iv-share");
  var me = function () { var w = read("mnv-learner"); return w && w.full && w.key ? w : null; };
  var codeOf = function (key) { return crypto.subtle.digest("SHA-256", new TextEncoder().encode(key)).then(function (b) { return [].map.call(new Uint8Array(b), function (x) { return ("0" + x.toString(16)).slice(-2); }).join("").slice(0, 12); }); };

  /* ---- the number ---- */
  var show = function (n) {
    [].forEach.call(app.querySelectorAll(".inv-count li"), function (li, i) { li.className = i < n ? "on" : ""; });
    var left = need - n, people = function (k) { return k + (k === 1 ? " friend" : " friends"); };
    say.textContent = !n ? "Nobody has joined yet. Your badge opens after " + people(need) + "." : left > 0 && read(WON) === code ? people(n) + " joined. Your badge stays yours." : left > 0 ? people(n) + " joined. " + left + " more for your badge." : people(n) + " joined. Thank you for bringing them.";
  };
  var open = function () {
    if (!$("#iv-badge").hidden) return;
    $("#iv-badge").hidden = false; try { name.value = localStorage.getItem("mnv-name") || me().name || ""; } catch (e) { name.value = me().name || ""; } draw();
  };
  var count = function () {
    again.disabled = true;
    fetch(cfg.inbox, { method: "POST", body: JSON.stringify({ form: "friends", key: me().key }) }).then(function (r) { return r.json(); }).then(function (r) {
      if (!r.ok) throw new Error(r.why || "");
      show(r.joined);
      if (r.joined >= need) { try { localStorage.setItem(WON, JSON.stringify(code)); } catch (e) {} open(); } // it stays earned if a friend later deletes their details
    }).catch(function (e) { say.textContent = e.message === "unknown" ? "Your sign-up has not reached us yet. Open any course page while you are online, then check again." : "We could not count your friends just now. Your link works. Try again in a minute."; })
      .then(function () { again.disabled = false; });
  };
  again.addEventListener("click", function () { say.textContent = "Counting your friends."; count(); });

  /* ---- the link ---- */
  var start = function () {
    var who = me(); $("[data-part=out]").hidden = !!who; $("[data-part=in]").hidden = !who; if (!who) return;
    codeOf(who.key).then(function (c) {
      code = c; var link = (cfg.siteUrl || location.origin) + "/courses.html?friend=" + c;
      $("#iv-link").value = link; $("#iv-wa").href = "https://wa.me/?text=" + encodeURIComponent("I am learning finance free on Marginova. Join me with my link: " + link);
      if (read(WON) === c) open();
      count();
    }).catch(function () { say.textContent = "Your browser could not make the link. Please update it, or use another one."; });
  };
  $("#iv-copy").addEventListener("click", function () { var b = this, i = $("#iv-link"); i.select(); (navigator.clipboard ? navigator.clipboard.writeText(i.value) : Promise.reject()).catch(function () { document.execCommand("copy"); }).then(function () { b.textContent = "Copied"; setTimeout(function () { b.textContent = "Copy"; }, 2000); }); });
  $("#iv-join").addEventListener("click", function () { var b = document.querySelector("#join [data-out] button"); if (cfg.inbox && b) b.click(); });
  document.addEventListener("mnv-signed", start);

  /* ---- the badge: drawn here, 1600 by 1900, the same shape as the ambassador badge ---- */
  var art, tidy = function () { return name.value.replace(/\s+/g, " ").trim(); };
  var draw = function () {
    var F = 'px Outfit,"Segoe UI","Nirmala UI",system-ui,sans-serif';
    art = art || Promise.all([new Promise(function (ok, no) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = no; i.src = "assets/img/friends.svg"; }), document.fonts.load("800 100px Outfit"), document.fonts.load("700 50px Outfit")]);
    return art.then(function (r) {
      var g = pic.getContext("2d"), who = tidy() || "Your name", size = 104, rows = [who];
      var box = function (x, y, w, h, c) { g.beginPath(); g.moveTo(x + c, y); g.arcTo(x + w, y, x + w, y + h, c); g.arcTo(x + w, y + h, x, y + h, c); g.arcTo(x, y + h, x, y, c); g.arcTo(x, y, x + w, y, c); g.closePath(); };
      var wide = function (t, s) { g.font = "800 " + s + F; return g.measureText(t).width; }, put = function (t, font, colour, y) { g.font = font + F; g.fillStyle = colour; g.fillText(t, 800, y); };
      g.fillStyle = "#12398F"; g.fillRect(0, 0, 1600, 1900); g.fillStyle = "#fff"; box(40, 40, 1520, 1820, 52); g.fill(); g.strokeStyle = "#7FA2F0"; g.lineWidth = 6; box(65, 65, 1470, 1770, 34); g.stroke();
      g.drawImage(r[0], 270, 105, 1060, 1060); g.textAlign = "center"; g.textBaseline = "alphabetic";
      while (size > 74 && wide(who, size) > 1300) size--;
      if (wide(who, size) > 1300) { // two lines
        var w = who.split(" "), best = 1e9; for (var i = 1; i < w.length; i++) { var a = w.slice(0, i).join(" "), b = w.slice(i).join(" "), m = Math.max(wide(a, size), wide(b, size)); if (m < best) { best = m; rows = [a, b]; } }
        while (size > 20 && rows.some(function (t) { return wide(t, size) > 1300; })) size--;
      }
      rows.forEach(function (t, i) { put(t, "800 " + size, "#0D2C74", 1337 - (rows.length - 1 - i) * size * 1.08); });
      g.fillStyle = "#F0AE1B"; box(710, 1382, 180, 9, 4.5); g.fill();
      put("Marginova Community Builder", "700 57", "#2158D9", 1480); put("Helped " + need + " friends start learning finance", "700 46", "#46527A", 1564); put("marginovaai.com", "700 46", "#0D2C74", 1752);
      pic.setAttribute("aria-label", "Community Builder badge for " + who);
      return new Promise(function (ok, no) { pic.toBlob(function (b) { if (b) ok(b); else no(); }, "image/png"); });
    }).then(function (b) { file = new File([b], "marginova-community-builder-badge.png", { type: "image/png" }); share.hidden = !(navigator.canShare && navigator.canShare({ files: [file] })); }, function () { art = null; file = null; told.textContent = "The badge was not drawn. Check your connection and reload the page."; });
  };
  name.addEventListener("input", function () { clearTimeout(wait); wait = setTimeout(draw, 150); told.textContent = ""; name.removeAttribute("aria-invalid"); });
  var ready = function (then) {
    if (!tidy()) { name.setAttribute("aria-invalid", "true"); told.textContent = "Type your name first."; name.focus(); return; }
    clearTimeout(wait); draw().then(function () { if (file) then(); });
  };
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    ready(function () { var a = document.createElement("a"), u = URL.createObjectURL(file); a.href = u; a.download = file.name; document.body.append(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 60000); told.textContent = "Saved. Look in your downloads."; });
  });
  share.addEventListener("click", function () { if (!tidy() || !file) { ready(function () {}); return; } navigator.share({ files: [file], title: "Marginova Community Builder" }).catch(function () {}); }); // no waiting here: phones allow sharing only straight after the tap
  start();
})();
