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
    document.dispatchEvent(new Event("mnv-progress")); // award.js opens the badge and certificate
  };
  var set = function (id, on) {
    done = done.filter(function (x) { return x !== id; }); if (on) done.push(id);
    try { localStorage.setItem(KEY, JSON.stringify(done)); } catch (e) {}
    show();
  };
  all("[data-done]").forEach(function (b) { b.addEventListener("click", function () { set(b.getAttribute("data-done"), b.getAttribute("aria-pressed") !== "true"); }); });
  all("video[data-lesson]").forEach(function (v) { v.addEventListener("ended", function () { set(v.getAttribute("data-lesson"), true); }); });
  // English or Tamil voice: swaps the video, keeps the place, and remembers the choice for the next lesson.
  all(".voices").forEach(function (box) {
    var v = box.parentNode.querySelector("video.lesson"), src = v && v.querySelector("source"), track = v && v.querySelector("track"), en = src && src.getAttribute("src"), now = "en", pick;
    if (!src) return;
    pick = function (lang, keep) {
      if (lang !== now) {
        var part = v.duration ? v.currentTime / v.duration : 0, playing = !v.paused && !v.ended;
        now = lang; src.setAttribute("src", lang === "ta" ? box.getAttribute("data-ta") : en);
        if (track) { if (lang === "ta") track.remove(); else v.appendChild(track); } // the Tamil video has its English captions in the picture
        v.load();
        if (part > 0 && part < .99) v.addEventListener("loadedmetadata", function () { v.currentTime = part * v.duration; }, { once: true });
        if (part > 0 && v.preload === "none") v.preload = "metadata";
        if (playing) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
      }
      [].forEach.call(box.querySelectorAll("button"), function (b) { b.setAttribute("aria-pressed", b.value === now); });
      if (keep) try { localStorage.setItem("mnv-voice", now); } catch (e) {}
    };
    box.addEventListener("click", function (e) { var b = e.target.closest("button"); if (b) pick(b.value, true); });
    box.hidden = false;
    try { if (localStorage.getItem("mnv-voice") === "ta") pick("ta"); } catch (e) {}
  });
  show();
})();
