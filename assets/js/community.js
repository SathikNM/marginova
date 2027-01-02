// The career path quiz, the weekly challenge, the university leaderboard, the forms that go with them, and the WhatsApp group button.
(function () {
  "use strict";
  var cfg = window.MARGINOVA || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var all = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var read = function (k, none) { try { return JSON.parse(localStorage.getItem(k)) || none; } catch (e) { return none; } };
  var save = function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
  var make = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };

  /* ---- student ambassadors: remember whose link brought the visitor (signup.js), and list those who agreed to be shown.
     A learner's own link (?friend=, invite.js) is remembered too. The newest link wins, so one sign-up never counts for both ---- */
  var amb = new URLSearchParams(location.search).get("amb"); if (/^[a-z0-9-]{3,40}$/.test(amb || "")) { try { localStorage.setItem("mnv-amb", amb); localStorage.removeItem("mnv-friend"); } catch (e) {} }
  var pal = new URLSearchParams(location.search).get("friend"); if (/^[0-9a-f]{12}$/.test(pal || "") && !amb) { try { localStorage.setItem("mnv-friend", pal); localStorage.removeItem("mnv-amb"); } catch (e) {} }
  var team = $("#our-ambassadors");
  if (team && cfg.inbox) fetch(cfg.inbox + "?show=ambassadors").then(function (r) { return r.json(); }).then(function (r) {
    (r.ambassadors || []).filter(function (a) { return a.page; }).forEach(function (a) { var li = make("li"); li.append(make("h3", "", a.name), make("p", "", a.university)); $("ul", team).append(li); team.hidden = false; });
  }).catch(function () {});

  /* ---- WhatsApp group: hidden until "community" in config.js has an invite link ---- */
  var wa = /^https:\/\/((chat|www)\.)?whatsapp\.com\//.test(cfg.community || "") ? cfg.community : "";
  if (wa) {
    var join = function (a) { a.href = wa; a.target = "_blank"; a.rel = "noopener"; a.hidden = false; a.addEventListener("click", function () { save("mnv-group", 1); }); };
    all("[data-wa]").forEach(join); all("[data-wa-box]").forEach(function (b) { b.hidden = false; });
    var who = read("mnv-learner", null), inbox = $("#join [data-in]");
    if (inbox) { var more = make("a", "btn line", "Join our WhatsApp group"); more.style.margin = "14px 12px 0 0"; join(more); inbox.insertBefore(more, inbox.querySelector("button")); }
    // once, on the first page after the sign-up
    if (who && who.full && !read("mnv-group", 0)) {
      var card = make("aside", "wacard"), go = make("a", "btn", "Join on WhatsApp"), no = make("button", "mini", "Not now"), row = make("div", "btns");
      card.setAttribute("aria-label", "WhatsApp group"); no.type = "button"; join(go); row.append(go, no);
      card.append(make("strong", "", "You are signed up. Join the group too?"), make("p", "", "Get the weekly challenge and new courses, and ask other learners. Members of a WhatsApp group can see your phone number."), row);
      var away = function () { save("mnv-group", 1); card.remove(); };
      no.addEventListener("click", away); go.addEventListener("click", away); document.body.appendChild(card);
    }
  }

  /* ---- forms that go to the owner's inbox ---- */
  all(".sendit").forEach(function (form) {
    var say = $(".status", form), go = $("[type=submit]", form);
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var f = new FormData(form), v = function (n) { return String(f.get(n) || "").trim(); };
      if (!v("name")) { say.textContent = "Type your name first."; form.elements.name.focus(); return; }
      if (!/^[^\s@<>"',;]+@[^\s@<>"',;]+\.[^\s@<>"',;]+$/.test(v("email"))) { say.textContent = "Check your email address. It needs a name, an @ and a domain, such as name@example.com."; form.elements.email.focus(); return; }
      if (!cfg.inbox) { say.textContent = "This form is not connected yet, so nothing was sent."; return; }
      var text = all("[data-label]", form).map(function (x) { return x.getAttribute("data-label") + ": " + (x.type === "checkbox" ? (x.checked ? "Yes" : "No") : x.value.trim()); }).join("\n");
      go.disabled = true; say.textContent = "Sending.";
      fetch(cfg.inbox, { method: "POST", body: JSON.stringify({ form: "enquiry", name: v("name"), email: v("email"), company: v("company"), need: form.getAttribute("data-send"), message: text, _gotcha: f.get("_gotcha") }) })
        .then(function (r) { return r.json(); }).then(function (r) { if (!r.ok) throw 0; form.reset(); say.textContent = form.getAttribute("data-ok") || "Sent. Thank you, we have received it."; })
        .catch(function () { say.textContent = "That was not sent. Check your connection and try again. Your text is still here."; })
        .then(function () { go.disabled = false; });
    });
  });

  /* ---- weekly challenge: a new problem each Monday, where the visitor is ---- */
  var weeks = $("[data-weekly]");
  if (weeks) {
    var DAY = 864e5, p = weeks.getAttribute("data-weekly").split("-"), first = new Date(p[0], p[1] - 1, p[2]), today = new Date(), list = all("[data-week]", weeks);
    today.setHours(0, 0, 0, 0);
    var n = Math.max(0, Math.floor(Math.round((today - first) / DAY) / 7)), over = n >= list.length, end = new Date(first.getFullYear(), first.getMonth(), first.getDate() + n * 7 + 6);
    list.forEach(function (a, i) { a.hidden = i !== n; });
    $("#wk-over").hidden = !over; $("#send").hidden = over;
    $("#wk-when").textContent = over ? "" : "Week " + (n + 1) + " is open until " + end.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" }) + ".";
    if (!over) $("#send .sendit").setAttribute("data-send", "Weekly challenge " + (n + 1) + ": " + $("h2", list[n]).textContent);
    all("[data-past]").forEach(function (d) { if (d.getAttribute("data-past") <= n) { d.hidden = false; $("#past").hidden = false; d.parentNode.insertBefore(d, d.parentNode.firstChild); } });
    all(".wkcheck", weeks).forEach(function (q) {
      q.addEventListener("submit", function (e) {
        e.preventDefault();
        var box = $("input", q), raw = box.value.replace(/[\s,%]/g, "").replace(/^[−–]/, "-"), v = raw === "" ? NaN : Number(raw), say = $(".status", q);
        if (isNaN(v)) { say.textContent = "Type a number, such as 1250 or 12.5."; return; }
        var ok = Math.abs(v - q.getAttribute("data-answer")) <= +q.getAttribute("data-tol");
        q.classList.toggle("done", ok);
        say.textContent = ok ? "Correct. Now explain it in the form below." : "Not yet. Read the story again and check each step. The working appears here when the week is over.";
        if (ok && !$("#wk-num").value) $("#wk-num").value = box.value.trim();
      });
    });
  }

  /* ---- university leaderboard: the inbox script sends totals only (Code.gs, board_) ---- */
  var board = $("#board");
  if (board) {
    var told = $("#lb-say"), soon = "The first table is on its way. A university appears here when three of its learners have signed up.";
    var stop = new AbortController(); setTimeout(function () { stop.abort(); }, 20000);
    (cfg.inbox ? fetch(cfg.inbox + "?show=universities", { signal: stop.signal }).then(function (r) { return r.json(); }) : Promise.reject()).then(function (d) {
      var rows = d.universities; if (!Array.isArray(rows)) throw 0;
      if (!rows.length) { told.textContent = "No university has three learners yet. Yours could be the first."; return; }
      var body = $("tbody", board), place = 0;
      rows.forEach(function (u, i) {
        var was = rows[i - 1]; if (!was || was.finished !== u.finished || was.learners !== u.learners) place = i + 1;
        var tr = make("tr", place <= 3 ? "top3" : ""), th = make("th", "", String(u.name)); th.scope = "row";
        tr.append(make("td", "", String(place)), th, make("td", "", Number(u.finished).toLocaleString("en-US")), make("td", "", Number(u.learners).toLocaleString("en-US"))); body.appendChild(tr);
      });
      told.textContent = rows.length === 1 ? "One university is on the table so far." : rows.length + " universities are on the table.";
      $(".scroll", board).hidden = false;
    }).catch(function () { told.textContent = soon; });
  }

  /* ---- career path quiz ---- */
  var box = $("#path-quiz");
  if (box) {
    var D = JSON.parse($("#pq-data").textContent), sets = all("fieldset", box), got = {}, at = 0, KEY = "mnv-path", part = $("#your-path");
    var pick = function (a) { // course ids for these answers, from easy to hard
      var g = D.goals[a.goal], C = D.courses, want = g.steps.slice(), add = function (id) { want = want.filter(function (x) { return x !== id; }); want.unshift(id); };
      if (a.who === "lead") add(a.goal === "ai" ? "aicfo" : "partner");
      if (a.who === "owner" && a.goal === "ai") add("aismall");
      if (a.excel === "0" && ["job", "explain", "plan", "model"].indexOf(a.goal) >= 0) add("excel");
      if (a.know === "0" && a.goal !== "ai") add(a.goal === "business" ? "monthly-report" : "foundations");
      var fits = function (id) {
        var lv = C[id].l;
        if (id === "interview" || id === "aijob") return true;
        if (id === "excel") return a.excel !== "2";
        if (a.know === "0") return lv !== "Advanced";
        return a.know === "1" || lv !== "Beginner" || id === "aismall";
      };
      var good = want.filter(fits), rest = want.filter(function (id) { return !fits(id) && !(a.know === "0"); });
      return good.concat(rest).slice(0, +a.time).sort(function (x, y) { return D.order.indexOf(x) - D.order.indexOf(y); });
    };
    var step = function (li, no, url, name, line, state) {
      var l = make("a"), b = make("b", "", String(no)), s = make("span"); l.href = url; s.append(make("strong", "", name), make("span", "more-line", line)); l.append(b, s, make("i", "", state)); li.appendChild(l); return li;
    };
    var result = function (a) {
      var g = D.goals[a.goal], ids = pick(a), ol = $("#yp-list"), mins = 0, next = null, steps = read("mnv-learn", {});
      $("#yp-name").textContent = g.name; $("#yp-line").textContent = g.line; ol.textContent = "";
      ids.forEach(function (id, i) {
        var c = D.courses[id], done = ((c.k ? read(c.k, []) : steps[id]) || []).length, fin = done >= c.of; mins += c.m; if (!fin && !next) next = c;
        ol.appendChild(step(make("li", fin ? "pstep done" : "pstep"), i + 1, c.u, c.n, c.s, fin ? "Finished" : done ? done + " of " + c.of : ""));
      });
      ol.appendChild(step(make("li", "pstep"), ids.length + 1, g.end[0], g.end[1], g.end[2] + ", to use what you learned", ""));
      $("#yp-sum").textContent = ids.length + " courses, then one thing to do with them." + (mins ? " The videos take about " + mins + " minutes in all, and the practice comes on top." : "");
      var go = $("#yp-go"); go.href = next ? next.u : g.end[0]; go.textContent = !next ? g.end[1] : next === D.courses[ids[0]] ? "Start the first course" : "Go to your next course";
      part.hidden = false;
    };
    var show = function (i, move) {
      at = i; sets.forEach(function (f, k) { f.hidden = k !== i; }); $("#pq-back").hidden = !i;
      $("#pq-count").textContent = "Question " + (i + 1) + " of " + sets.length; $(".pqbar i", box).style.width = (i + 1) / sets.length * 100 + "%";
      if (move) $("legend", sets[i]).focus();
    };
    sets.forEach(function (f, i) {
      all("button", f).forEach(function (b) {
        b.addEventListener("click", function () {
          got[f.getAttribute("data-q")] = b.getAttribute("data-v"); all("button", f).forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
          if (i < sets.length - 1) { show(i + 1, true); return; }
          save(KEY, got); result(got); $("#yp-name").focus({ preventScroll: true }); part.scrollIntoView();
        });
      });
    });
    $("#pq-back").addEventListener("click", function () { show(at - 1, true); });
    $("#yp-again").addEventListener("click", function () { part.hidden = true; got = {}; try { localStorage.removeItem(KEY); } catch (e) {} all("[aria-pressed]", box).forEach(function (x) { x.setAttribute("aria-pressed", "false"); }); show(0, true); box.scrollIntoView({ block: "center" }); });
    show(0);
    var old = read(KEY, null); // a path from an earlier visit
    if (old && sets.every(function (f) { return $('[data-v="' + String(old[f.getAttribute("data-q")]).replace(/\W/g, "") + '"]', f); })) { got = old; result(old); }
  }
})();
