// Interview preparation: the question filter and the practice interview (interview-prep.html), and the timed Excel test (excel-test.html).
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var all = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var mmss = function (s) { return Math.floor(s / 60) + ":" + ("0" + s % 60).slice(-2); };
  var keys = function (box, then) { var b = all("button", box); b.forEach(function (x) { x.addEventListener("click", function () { b.forEach(function (y) { y.setAttribute("aria-pressed", y === x); }); then(x.value); }); }); };
  var level = function (d) { return d.getAttribute("data-level"); };

  /* ---- filter ---- */
  var find = $("#iv-find"), cards = all("#questions details");
  if (find) {
    var want = "", run = function () {
      var words = find.value.toLowerCase().split(/\s+/).filter(Boolean), found = 0;
      all("#questions .arts").forEach(function (s) {
        var n = 0;
        all("details", s).forEach(function (d) { var t = d.textContent.toLowerCase(), ok = (!want || level(d) === want) && words.every(function (w) { return t.indexOf(w) >= 0; }); d.hidden = !ok; if (ok) n++; });
        s.hidden = !n; var a = $('.side a[href="#' + s.id + '"]'); a.hidden = !n; $("i", a).textContent = n; found += n;
      });
      $("#iv-say").textContent = words.length || want ? found + (found === 1 ? " question" : " questions") : ""; $("#iv-none").hidden = found > 0;
    };
    keys($("#questions .seg"), function (v) { want = v; run(); }); find.addEventListener("input", run);
    var open = function () { var d = /^#q\d+$/.test(location.hash) && $(location.hash); if (d) { if (d.hidden) { find.value = ""; $("#questions .seg button").click(); } d.open = true; d.scrollIntoView(); } };
    window.addEventListener("hashchange", open); open();
  }

  /* ---- practice interview: five questions from different topics, the last one about you ---- */
  var mock = $("#mock");
  if (mock) {
    var lv = "", used = [], set = [], at = 0, weak = [], tick, part = function (n) { all("[data-at]", mock).forEach(function (p) { p.hidden = p.getAttribute("data-at") !== n; }); };
    var shuffle = function (l) { for (var i = l.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = l[i]; l[i] = l[j]; l[j] = t; } return l; };
    var choose = function () {
      var pool = function () { return cards.filter(function (d) { return (!lv || level(d) === lv) && used.indexOf(d) < 0; }); };
      if (pool().length < 5) used = [];
      var got = [], topics = {}; shuffle(pool()).forEach(function (d) { var k = d.closest(".arts").id; (topics[k] = topics[k] || []).push(d); });
      while (got.length < 5) shuffle(Object.keys(topics)).forEach(function (k) { if (got.length < 5 && topics[k].length) got.push(topics[k].pop()); });
      used = used.concat(got);
      return got.sort(function (a, b) { return (a.closest("#iv-you") ? 1 : 0) - (b.closest("#iv-you") ? 1 : 0); });
    };
    var ask = function () {
      var d = set[at], left = 120, c = $("[data-clock]", mock); part("ask");
      $("[data-count]", mock).textContent = "Question " + (at + 1) + " of 5"; $("[data-q]", mock).textContent = $("summary span", d).textContent;
      $("[data-answer]", mock).hidden = true; $("[data-show]", mock).hidden = false; all("[data-rate]", mock).forEach(function (b) { b.hidden = true; });
      c.textContent = "2:00"; c.classList.remove("late"); clearInterval(tick);
      tick = setInterval(function () { left--; c.textContent = left > 0 ? mmss(left) : "Time"; c.classList.toggle("late", left <= 15); if (left <= 0) clearInterval(tick); }, 1000);
      $("[data-q]", mock).focus();
    };
    var go = function () { set = choose(); at = 0; weak = []; ask(); };
    keys($(".seg", mock), function (v) { lv = v; });
    $("[data-go]", mock).addEventListener("click", go); $("[data-again]", mock).addEventListener("click", go);
    $("[data-show]", mock).addEventListener("click", function () {
      clearInterval(tick); var a = $("[data-answer]", mock); a.innerHTML = ""; all("p", set[at]).forEach(function (p) { a.appendChild(p.cloneNode(true)); });
      a.hidden = false; this.hidden = true; all("[data-rate]", mock).forEach(function (b) { b.hidden = false; }); $("[data-rate]", mock).focus({ preventScroll: true });
    });
    all("[data-rate]", mock).forEach(function (b) { b.addEventListener("click", function () {
      if (b.getAttribute("data-rate") === "0") weak.push(set[at]);
      if (++at < 5) return ask();
      part("end"); $("[data-score]", mock).textContent = "You had " + (5 - weak.length) + " of 5";
      $("[data-line]", mock).textContent = weak.length ? "Read these again, close them, and say them once more:" : "Good. Try the next level, or take the Excel test.";
      var ul = $("[data-list]", mock); ul.innerHTML = ""; ul.hidden = !weak.length;
      weak.forEach(function (d) { var li = document.createElement("li"), a = document.createElement("a"); a.href = "#" + d.id; a.textContent = $("summary span", d).textContent; li.appendChild(a); ul.appendChild(li); });
      $("[data-score]", mock).focus();
    }); });
  }

  /* ---- Excel test ---- */
  var form = $("#xt-form"); if (!form) return;
  var KEY = "mnv-xtest", data = JSON.parse($("#xt-data").textContent), box = $("#xt-start"), clock = $("[data-clock]", box), say = $("[data-say]", box), start = $("[data-go]", box), file = $("[data-file]", box), stop = $("[data-stop]", box), res = $("#xt-result"), ans = $("#xt-answers"), timer, MIN = 45, mem = null;
  var get = function () { try { return JSON.parse(localStorage.getItem(KEY)) || mem; } catch (e) { return mem; } };
  var put = function (v) { mem = v; try { if (v) localStorage.setItem(KEY, JSON.stringify(v)); else localStorage.removeItem(KEY); } catch (e) {} };
  var field = function (i) { return $("#xt-" + i); };
  var paint = function () {
    var s = get(), on = !!s; clearInterval(timer);
    form.hidden = !on; file.hidden = !on; stop.hidden = !on; start.hidden = on;
    if (!on) { clock.textContent = MIN + ":00"; clock.classList.remove("late"); say.textContent = "The clock has not started."; return; }
    (s.v || []).forEach(function (v, i) { if (field(i)) field(i).value = v; });
    var beat = function () {
      var used = Math.floor(((s.end || Date.now()) - s.t) / 1000), left = MIN * 60 - used;
      clock.textContent = left > 0 ? mmss(left) : "Time"; clock.classList.toggle("late", left <= 300);
      say.textContent = s.end ? "You checked your answers after " + Math.max(1, Math.round(used / 60)) + " min." : left > 0 ? "The clock is running. Your answers stay in this browser." : "The 45 minutes are over. Finish if you like, then check your answers.";
      if (s.end || left <= 0) clearInterval(timer);
    };
    timer = setInterval(beat, 1000); beat();
  };
  var begin = function () { put({ t: Date.now(), v: [] }); paint(); file.click(); form.scrollIntoView(); };
  start.addEventListener("click", function () { var su = window.MNV_SIGNUP; if (su && !su.isIn()) su.ask(begin); else begin(); });
  stop.addEventListener("click", function () { put(null); form.reset(); clear(); res.hidden = ans.hidden = true; paint(); start.focus(); });
  form.addEventListener("input", function () { var s = get(); if (s) { s.v = data.map(function (x, i) { return field(i).value; }); put(s); } });
  var clear = function () { all("li", form).forEach(function (li) { li.className = ""; $(".xmark", li).hidden = true; }); };
  var near = function (v, a, t) { return Math.abs(v - a) <= t; };
  var mark = function (x, raw) { // [right, hint]
    raw = raw.trim(); if (!raw) return [false, "No answer yet."];
    if (x.k === "pick") { var p = x.s.filter(function (s) { return s[0] === raw; })[0]; return [raw === x.a, p ? p[1] : "Not this one. Add up the gross profit of each product."]; }
    var v = parseFloat(raw.replace(/[\u2212\u2013]/g, "-").replace(/^\((.*)\)$/, "-$1").replace(/[,\s$%]/g, "")); if (!isFinite(v)) return [false, "Type a number."];
    if (x.k === "%" && Math.abs(v) < 1) v *= 100;
    if (near(v, x.a, x.t)) return [true, ""];
    var hit = x.s.filter(function (s) { return near(v, s[0], Math.max(x.t, .05)); })[0];
    return [false, hit ? hit[1] : "Not yet."];
  };
  form.addEventListener("submit", function (e) {
    e.preventDefault(); var ok = 0, learn = {}, s = get();
    data.forEach(function (x, i) {
      var m = mark(x, field(i).value), li = $('li[data-i="' + i + '"]', form), p = $(".xmark", li);
      li.className = m[0] ? "right" : "wrong"; p.hidden = false; p.textContent = m[0] ? "Correct." : m[1]; if (m[0]) ok++; else learn[x.l[0]] = x.l[1];
    });
    if (s && !s.end) { s.end = Date.now(); s.v = data.map(function (x, i) { return field(i).value; }); put(s); paint(); }
    $("[data-score]", res).textContent = ok + " of " + data.length + " correct";
    $("[data-line]", res).textContent = ok === data.length ? "Every number is right. Now make sure that your three sentences are as good." : ok >= 7 ? "A strong result. Fix the rest, and do it again in a week to get faster." : ok >= 4 ? "You have the base. The notes next to your answers show where it went wrong." : "That is a fair start for a first test. Open the answer file, follow one formula at a time, and try again tomorrow.";
    var l = $("[data-learn]", res), links = $(".links", l); links.innerHTML = ""; l.hidden = ok === data.length; $("[data-fix]", res).hidden = ok === data.length;
    Object.keys(learn).forEach(function (u) { var a = document.createElement("a"); a.href = u; a.innerHTML = learn[u]; links.appendChild(a); });
    res.hidden = false; $("[data-score]", res).focus({ preventScroll: true }); res.scrollIntoView();
  });
  $("[data-fix]", res).addEventListener("click", function () { var w = $("li.wrong input,li.wrong select", form); if (w) w.focus(); });
  $("[data-open]", res).addEventListener("click", function () { ans.hidden = false; $("h2", ans).focus({ preventScroll: true }); ans.scrollIntoView(); });
  paint();
})();
