/* The speaking robot at the top of the home page. It plays silently with its words on screen, and speaks when a visitor asks.
   The film is made in _build/robot/speaking. To bring back the silent 3D robot, set heroRobot in _build/build.mjs. */
(function () {
  "use strict";
  var box = document.getElementById("talker"); if (!box) return;
  var film = box.querySelector("video"), say = document.getElementById("talk-say"), btn = document.getElementById("talk"), hold = document.getElementById("talk-hold");
  /* start in seconds, the words (* marks a highlight), when each word is spoken after the start */
  var LINES = [
    [0.3, "Hello! Yes, *you!", [0.0, 0.48, 0.8]],
    [1.95, "Your numbers are trying", [0.0, 0.2, 0.52, 0.69]],
    [2.919, "to tell you *something.", [0.0, 0.13, 0.33, 0.5]],
    [4.35, "Sales went up.", [0.0, 0.26, 0.49]],
    [5.1, "So where did the *money *go?", [0.0, 0.14, 0.4, 0.58, 0.75, 1.01]],
    [7.05, "Hi! I'm the robot from *Marginova.", [0.0, 0.43, 0.66, 0.9, 1.24, 1.52]],
    [9.31, "We find the *answer in your numbers.", [0.0, 0.14, 0.37, 0.56, 0.87, 1.01, 1.24]],
    [11.25, "Not ready for a *full-time analyst?", [0.0, 0.21, 0.51, 0.72, 0.84, 1.33]],
    [13.1, "Take a *part-time *one!", [0.0, 0.26, 0.38, 0.87]],
    [14.6, "Your *report, your *forecast, your cash *plan.", [0.0, 0.28, 0.7, 1.08, 1.87, 1.98, 2.1]],
    [16.98, "Every month, for one agreed fee.", [0.0, 0.28, 0.66, 0.9, 1.13, 1.53]],
    [19.3, "Just one *problem to fix?", [0.0, 0.26, 0.46, 0.86, 1.02]],
    [20.66, "Make it a *short-term *project!", [0.0, 0.29, 0.48, 0.62, 1.23]],
    [22.75, "Clear *start.", [0.0, 0.27]],
    [23.42, "Clear *finish.", [0.0, 0.32]],
    [24.24, "And you keep the *file!", [0.0, 0.17, 0.35, 0.56, 0.73]],
    [25.8, "Want to learn it yourself?", [0.0, 0.18, 0.29, 0.5, 0.61]],
    [26.93, "More than *eighty *courses,", [0.0, 0.26, 0.52, 0.88]],
    [28.35, "in finance and *AI.", [0.0, 0.2, 0.68, 0.93]],
    [29.85, "All *free!", [0.0, 0.31]],
    [30.67, "Yes, *free!", [0.0, 0.11]],
    [31.85, "I'm *fast.", [0.0, 0.24]],
    [32.55, "But *real *people", [0.0, 0.19, 0.43]],
    [33.299, "check every *number.", [0.0, 0.28, 0.56]],
    [35.1, "*Marginova. AI finance, for all.", [0.0, 0.85, 1.05, 1.61, 1.86]]
  ], END = 40.6;
  var saver = navigator.connection && navigator.connection.saveData, calm = saver || matchMedia("(prefers-reduced-motion: reduce)").matches;
  var loud = false, stopped = calm, seen = false, now = -1, words = [], raf = 0;

  var show = function (i) {
    if (i === now) return;
    now = i; say.textContent = ""; words = []; say.hidden = i < 0; if (i < 0) return;
    LINES[i][1].split(" ").forEach(function (w, k) {
      var el = document.createElement(w[0] === "*" ? "b" : "span");
      el.textContent = w.replace("*", ""); if (k) say.appendChild(document.createTextNode(" ")); say.appendChild(el); words.push(el);
    });
  };
  var follow = function () {
    var t = film.currentTime + 0.06, i = LINES.length - 1;
    while (i >= 0 && LINES[i][0] > t) i--;
    if (t > END) i = -1;
    show(i);
    if (i >= 0) words.forEach(function (el, k) { el.className = t >= LINES[i][0] + LINES[i][2][k] ? "on" : ""; });
  };
  var tick = function () { raf = 0; follow(); if (!film.paused) raf = requestAnimationFrame(tick); };
  var label = function () {
    btn.lastChild.textContent = loud ? "Turn the sound off" : "Hear the robot speak";
    btn.setAttribute("aria-pressed", String(loud)); box.classList.toggle("loud", loud);
    hold.textContent = film.paused ? "Play" : "Pause"; hold.setAttribute("aria-label", film.paused ? "Play the robot film" : "Pause the robot film");
  };
  var load = function () { if (!film.getAttribute("src")) { film.src = "assets/films/" + (innerWidth < 760 ? "robot-speaks-small.mp4" : "robot-speaks.mp4"); } };
  var play = function () { load(); var p = film.play(); if (p && p.catch) p.catch(function () { quiet(); label(); }); };
  var quiet = function () { loud = false; film.muted = true; film.loop = true; };

  btn.addEventListener("click", function () {
    if (loud) { quiet(); label(); return; }
    load(); loud = true; stopped = false; film.muted = false; film.volume = 1; film.loop = false;
    try { film.currentTime = 0; } catch (e) {}
    play(); label();
  });
  hold.addEventListener("click", function () { stopped = !film.paused; if (stopped) film.pause(); else play(); });
  film.addEventListener("click", function () { btn.click(); });
  film.addEventListener("playing", function () { box.classList.add("live"); label(); if (!raf) tick(); });
  film.addEventListener("pause", label);
  film.addEventListener("ended", function () { quiet(); label(); if (calm) { stopped = true; show(0); words.forEach(function (w) { w.className = "on"; }); box.classList.remove("live"); } else play(); });

  /* it stops when nobody can see it, and it never starts talking again by itself */
  var turn = function () { if (seen && !document.hidden) { if (!stopped) play(); } else if (!film.paused) { film.pause(); quiet(); label(); } };
  new IntersectionObserver(function (e) { seen = e[e.length - 1].isIntersecting; turn(); }, { threshold: 0.15 }).observe(film);
  document.addEventListener("visibilitychange", turn);
  show(0); words.forEach(function (w) { w.className = "on"; });
  btn.hidden = hold.hidden = false; label();
})();
