// Course pages: remembers finished lessons in this browser. site.js copies the prompts.
(function () {
  "use strict";
  var all = function (s) { return [].slice.call(document.querySelectorAll(s)); };
  var list = document.querySelector(".lessons[data-course]"), id = list ? list.getAttribute("data-course") : "course-claude-fpa", KEY = "mnv-" + (id.indexOf("course-") ? "course-" + id : id), done = [];
  try { done = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) {}
  var show = function () {
    all(".lessons li").forEach(function (li) {
      var on = done.indexOf(li.getAttribute("data-l")) >= 0, a = li.querySelector("a");
      li.classList.toggle("done", on);
      if (on) a.setAttribute("aria-description", "Done"); else a.removeAttribute("aria-description");
    });
    all("[data-done]").forEach(function (b) {
      var on = done.indexOf(b.getAttribute("data-done")) >= 0;
      b.setAttribute("aria-pressed", on); b.textContent = on ? "Mark as not done" : "Mark as done";
    });
    var items = all(".lessons li"), open = items.filter(function (li) { return !li.classList.contains("done"); }), say = document.querySelector("[data-progress]"), go = document.querySelector("[data-resume]");
    if (say) say.textContent = done.length ? done.length + " of " + items.length + " lessons done." : "";
    if (go && done.length && open.length) { go.href = open[0].querySelector("a").getAttribute("href"); go.textContent = "Continue with lesson " + open[0].getAttribute("data-l"); }
  };
  var set = function (id, on) {
    done = done.filter(function (x) { return x !== id; }); if (on) done.push(id);
    try { localStorage.setItem(KEY, JSON.stringify(done)); } catch (e) {}
    show();
  };
  all("[data-done]").forEach(function (b) { b.addEventListener("click", function () { set(b.getAttribute("data-done"), b.getAttribute("aria-pressed") !== "true"); }); });
  all("video[data-lesson]").forEach(function (v) { v.addEventListener("ended", function () { set(v.getAttribute("data-lesson"), true); }); });
  show();
})();
