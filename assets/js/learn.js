// Starter courses and learning paths: remembers finished steps in this browser, and filters the course cards.
(function () {
  "use strict";
  var all = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var read = function (k, none) { try { return JSON.parse(localStorage.getItem(k)) || none; } catch (e) { return none; } };
  var KEY = "mnv-learn", store = read(KEY, {});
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
    all("[data-of]").forEach(function (c) {
      var rec = c.getAttribute("data-rec"), of = +c.getAttribute("data-of"), n = (rec ? read(rec, []) : store[c.getAttribute("data-course")] || []).length, s = c.querySelector("[data-say]");
      c.classList.toggle("done", n >= of);
      if (!s) { c.querySelector("i").textContent = n >= of ? "Finished" : n ? n + " of " + of : ""; return; }
      if (n) { s.textContent = n >= of ? "Finished" : n + " of " + of + (rec ? " lessons" : " steps") + " done"; c.querySelector("b").textContent = n >= of ? "Look again" : "Continue"; }
    });
    document.dispatchEvent(new Event("mnv-progress")); // award.js opens the badge and certificate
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
  // Courses page: topic, level, type and search work together
  var find = document.getElementById("c-find");
  if (find) {
    var topics = all("[data-t]"), level = document.getElementById("c-level"), type = document.getElementById("c-type"), topic = "";
    var words = function (s) { return s.toLowerCase().split(/[^a-z0-9&]+/).filter(function (w) { return w && ["a", "the", "to", "for", "and", "of", "in", "how", "course", "courses"].indexOf(w) < 0; }).map(function (w) { return w.length > 4 ? w.replace(/(ing|s)$/, "") : w; }); };
    var filter = function () {
      var want = words(find.value), n = 0;
      all(".shelf").forEach(function (box) {
        var some = 0;
        all(".ccard", box).forEach(function (c) {
          var text = c.getAttribute("data-text").toLowerCase();
          var on = (!topic || box.id === topic) && (!level.value || c.getAttribute("data-level") === level.value) && (!type.value || c.getAttribute("data-type") === type.value) && want.every(function (w) { return (" " + text).search(new RegExp("[^a-z0-9]" + w)) >= 0; });
          c.hidden = !on; if (on) some++;
        });
        box.hidden = !some; n += some;
      });
      topics.forEach(function (b) { var on = b.getAttribute("data-t") === topic; b.setAttribute("aria-pressed", String(on)); if (on) b.parentNode.scrollLeft = b.offsetLeft - b.parentNode.offsetLeft - 20; });
      document.getElementById("c-none").hidden = !!n;
      all("[data-clear]")[0].hidden = !(topic || find.value || level.value || type.value);
      document.getElementById("c-say").textContent = n + (n === 1 ? " course" : " courses");
    };
    var top = function () { document.getElementById("catalogue").scrollIntoView(); };
    topics.forEach(function (b) { b.addEventListener("click", function () { topic = b.getAttribute("data-t"); filter(); top(); }); });
    [level, type].forEach(function (x) { x.addEventListener("change", filter); });
    find.addEventListener("input", filter);
    find.form.addEventListener("submit", function (e) { e.preventDefault(); top(); });
    all("[data-clear]").forEach(function (b) { b.addEventListener("click", function () { topic = find.value = level.value = type.value = ""; filter(); top(); }); });
    // menu links such as courses.html#planning open that topic
    var hash = function () { var h = location.hash.slice(1), hit = topics.some(function (b) { return h && b.getAttribute("data-t") === h; }); if (hit) { topic = h; find.value = level.value = type.value = ""; filter(); top(); } };
    window.addEventListener("hashchange", hash);
    document.addEventListener("click", function (e) { var a = e.target.closest && e.target.closest('a[href^="courses.html#"]'); if (a && a.hash === location.hash) hash(); });
    hash();
  }
  show();
})();
