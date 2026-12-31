/* The speaking robot at the top of the home page. It plays and speaks by itself, pauses when it is out of sight and carries on after.
   Browsers can refuse sound until the visitor clicks, taps or presses a key. Then it plays silently, and speaks from the start at that moment.
   It speaks once, then repeats silently. A tap on the robot turns the voice off, or on again.
   The film is made in _build/robot/speaking. To bring back the silent 3D robot, set heroRobot in _build/build.mjs. */
(function () {
  "use strict";
  var box = document.getElementById("talker"); if (!box) return;
  var film = box.querySelector("video"), say = document.getElementById("talk-say"), stage = document.getElementById("talk");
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
  var voice = !calm, waiting = false, resting = calm, seen = false, woke = 0, now = -1, words = [], raf = 0;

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
  var label = function () { stage.setAttribute("aria-pressed", String(!film.paused && !film.muted)); };
  var play = function () {
    if (!film.getAttribute("src")) film.src = "assets/films/" + (innerWidth < 760 ? "robot-speaks-small.mp4" : "robot-speaks.mp4");
    film.muted = !voice; film.loop = !voice;
    var p = film.play();
    if (p && p.catch) p.catch(function (e) { if (e.name === "NotAllowedError" && !film.muted) { waiting = true; voice = false; if (seen && !document.hidden) play(); } });
  };
  var speak = function () { waiting = false; voice = true; resting = false; try { film.currentTime = 0; } catch (e) {} if (seen && !document.hidden) play(); };

  /* the first click, tap or key anywhere lets the robot speak, if the browser had refused */
  var drag = false; document.addEventListener("touchstart", function () { drag = false; }, { passive: true }); document.addEventListener("touchmove", function () { drag = true; }, { passive: true }); /* scrolling with a finger is not a tap */
  var first = function (e) { if (!waiting || (e.type === "touchend" && drag) || (e.type === "keydown" && /^(Tab|Escape|Shift|Control|Alt|Meta)$/.test(e.key))) return; woke = Date.now(); speak(); };
  ["click", "touchend", "keydown"].forEach(function (k) { document.addEventListener(k, first, { capture: true, passive: true }); });
  stage.addEventListener("click", function () {
    if (Date.now() - woke < 700) return;
    if (voice && !film.paused) { voice = false; film.muted = film.loop = true; label(); } else speak();
  });
  stage.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); stage.click(); } });
  film.addEventListener("playing", function () { box.classList.add("live"); label(); if (!raf) tick(); });
  film.addEventListener("pause", label); film.addEventListener("volumechange", label);
  film.addEventListener("ended", function () { voice = false; if (calm) { resting = true; box.classList.remove("live"); invite(); } else if (seen && !document.hidden) play(); });

  /* out of sight, or on another tab: pause. Back again: carry on from the same word */
  var turn = function () { if (seen && !document.hidden) { if (!resting) play(); } else film.pause(); };
  new IntersectionObserver(function (e) { seen = e[e.length - 1].intersectionRatio >= 0.3; turn(); }, { threshold: [0, 0.3] }).observe(film);
  document.addEventListener("visibilitychange", turn);
  addEventListener("pagehide", function () { film.pause(); });

  /* visitors who ask for less movement or less data get a still picture, and can tap it */
  var invite = function () { now = -1; say.hidden = false; say.innerHTML = '<b class="on">Tap me and I will speak!</b>'; };
  if (calm) invite(); else { show(0); words.forEach(function (w) { w.className = "on"; }); }
})();
