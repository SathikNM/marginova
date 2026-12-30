// Competitions, build labs and the story helper. Everything runs in the visitor's browser and nothing is sent.
(function () {
  "use strict";
  var cfg = window.MARGINOVA || {};
  var all = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var nice = function (iso) { return new Date(iso + "T00:00").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }); };

  /* ---- a competition opens and closes by its dates. The closing day counts until midnight where the visitor is ---- */
  all("[data-comp]").forEach(function (box) {
    var o = box.getAttribute("data-opens"), c = box.getAttribute("data-closes"), r = box.getAttribute("data-results");
    if (!o) return;
    var now = new Date(), a = new Date(o + "T00:00"), z = new Date(c + "T23:59:59"), state = now < a ? "soon" : now <= z ? "open" : "closed";
    var left = Math.ceil((z - now) / 864e5);
    all("[data-comp-say]", box).forEach(function (e) { e.textContent = state === "soon" ? "Opens " + nice(o) : state === "open" ? "Open now" : "Closed"; });
    all("[data-comp-date]", box).forEach(function (e) {
      e.textContent = state === "soon" ? "Opens on " + nice(o) + " and closes on " + nice(c) + "." : state === "open" ? "Closes on " + nice(c) + (left > 1 ? ", in " + left + " days." : ", today.") : r ? "Results on " + nice(r) + "." : "Thank you to everyone who entered.";
    });
    all("[data-when]", box).forEach(function (e) { e.hidden = e.getAttribute("data-when") !== state; });
    all("[data-entry]", box).forEach(function (e) { if (cfg.entryForm) e.href = cfg.entryForm; else e.hidden = true; });
  });

  /* ---- mark your own work ---- */
  var score = document.querySelector(".scoreit");
  if (score) score.addEventListener("change", function () {
    var sets = all("fieldset", score), sum = 0, n = 0, worst = null;
    sets.forEach(function (f) {
      var on = f.querySelector("input:checked"), max = +f.getAttribute("data-max"); if (!on) return;
      var lost = max * (1 - on.value / 5); n++; sum += max - lost; if (lost && (!worst || lost > worst[0])) worst = [lost, f.querySelector("small").textContent.split(",")[0].toLowerCase()];
    });
    document.getElementById("sc-out").textContent = Math.round(sum);
    document.getElementById("sc-say").textContent = n < sets.length ? n + " of " + sets.length + " answered." : worst ? "You lose the most marks on “" + worst[1] + "”. Work on that one first." : "Full marks. Ask someone else to mark it before you send it.";
  });

  /* ---- build labs: a right number finishes a step ---- */
  var lab = document.querySelector("[data-lab]");
  if (lab) {
    var id = lab.getAttribute("data-lab"), KEY = "mnv-learn", steps = all(":scope > li", lab), say = document.getElementById("lab-say");
    var read = function () { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } };
    var show = function () {
      var done = read()[id] || [];
      steps.forEach(function (li) { li.classList.toggle("done", done.indexOf(li.getAttribute("data-s")) >= 0); });
      if (done.length) say.textContent = done.length >= steps.length ? "Lab finished. Well done." : done.length + " of " + steps.length + " checkpoints passed.";
      document.dispatchEvent(new Event("mnv-progress"));
    };
    steps.forEach(function (li) {
      var q = li.querySelector(".quiz");
      q.addEventListener("submit", function () {
        setTimeout(function () {
          if (!q.classList.contains("done")) return;
          var s = read(), n = li.getAttribute("data-s"), a = s[id] || []; if (a.indexOf(n) < 0) a.push(n); s[id] = a;
          try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {}
          show();
        }, 0);
      });
    });
    show();
  }

  /* ---- write your story ---- */
  var form = document.getElementById("t-story");
  if (form) {
    var out = document.getElementById("st-out");
    var draw = function () {
      var v = function (k) { return document.getElementById("st-" + k).value.trim().replace(/[.\s]+$/, ""); };
      var rows = [["what", "I made "], ["find", "What I found: "], ["do", "What I would tell the manager: "], ["learn", "The hard part: "]].filter(function (r) { return v(r[0]); }).map(function (r) { return r[1] + v(r[0]) + "."; });
      out.textContent = rows.length ? rows.join("\n\n") + "\n\nI practised with Marginova." : "Your post appears here when you type.";
    };
    form.addEventListener("input", draw); form.addEventListener("submit", function (e) { e.preventDefault(); }); draw();
  }
})();
