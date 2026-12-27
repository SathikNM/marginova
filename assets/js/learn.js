// Starter courses and learning paths: remembers finished steps in this browser, and filters the course cards.
(function () {
  "use strict";
  var all = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var KEY = "mnv-learn", store = {}, claude = [];
  try { store = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}
  try { claude = JSON.parse(localStorage.getItem("mnv-course-claude-fpa")) || []; } catch (e) {}
  var list = document.querySelector(".csteps"), id = list && list.getAttribute("data-course");
  var show = function () {
    if (list) {
      var mine = store[id] || [], items = all("li", list), say = document.querySelector("[data-steps-say]");
      items.forEach(function (li) {
        var n = li.getAttribute("data-s"), on = mine.indexOf(n) >= 0, b = li.querySelector("[data-step]");
        li.classList.toggle("done", on); b.setAttribute("aria-pressed", on); b.textContent = on ? "Done" : "Mark as done";
        b.setAttribute("aria-label", "Step " + n + (on ? " is done. Mark as not done" : ", mark as done"));
      });
      if (mine.length) say.textContent = mine.length === items.length ? "Course finished. Well done." : mine.length + " of " + items.length + " steps done.";
      else say.textContent = "Mark each step when you finish it. Your browser remembers.";
    }
    all(".ccard[data-course]").forEach(function (c) {
      var n = (store[c.getAttribute("data-course")] || []).length, s = c.querySelector("[data-say]"), m = /(\d+) steps/.exec(s.textContent);
      if (n && m) { s.textContent = n >= +m[1] ? "Finished" : n + " of " + m[1] + " steps done"; c.querySelector("b").textContent = n >= +m[1] ? "Look again" : "Continue"; }
    });
    all("[data-done-course]").forEach(function (li) {
      var k = li.getAttribute("data-done-course"), of = +li.getAttribute("data-of"), n = k === "claude" ? claude.length : (store[k] || []).length;
      li.classList.toggle("done", n >= of); li.querySelector("i").textContent = n >= of ? "Finished" : n ? n + " of " + of : "";
    });
  };
  var set = function (n, on) {
    var a = (store[id] || []).filter(function (x) { return x !== n; }); if (on) a.push(n); store[id] = a;
    try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {}
    show();
  };
  all("[data-step]").forEach(function (b) {
    b.addEventListener("click", function () { set(b.closest("li").getAttribute("data-s"), b.getAttribute("aria-pressed") !== "true"); });
  });
  // three right answers finish the last step
  if (list) all(".quiz").forEach(function (q) { q.addEventListener("submit", function () { setTimeout(function () { if (all(".quiz").every(function (x) { return x.classList.contains("done"); })) set(String(all("li", list).length), true); }, 0); }); });
  var picks = all("[data-pick]");
  picks.forEach(function (b) {
    b.addEventListener("click", function () {
      var v = b.getAttribute("data-pick"), n = 0;
      picks.forEach(function (x) { x.setAttribute("aria-pressed", x === b); });
      all("#practice .ccard").forEach(function (c) { var on = !v || c.getAttribute("data-cat") === v; c.hidden = !on; if (on) n++; });
      document.getElementById("pick-say").textContent = "Showing " + n + (n === 1 ? " course" : " courses");
    });
  });
  show();
})();
