/* The home page: the AI course rail and "find the mistake". The robot is in robot.js. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- course rail ---------- */
  $$("[data-rail]").forEach(function (b) { b.hidden = false; b.addEventListener("click", function () { var r = $("#rail"); r.scrollBy({ left: (b.getAttribute("data-rail") === "next" ? 1 : -1) * r.clientWidth * 0.8, behavior: calm ? "auto" : "smooth" }); }); });

  /* ---------- find the mistake ---------- */
  var spot = $("#spot");
  if (spot) {
    var why = $("#spot-say");
    $$("button[data-why]", spot).forEach(function (b) { b.addEventListener("click", function () {
      var hit = b.hasAttribute("data-wrong"); b.classList.add(hit ? "caught" : "fine"); why.className = hit ? "status win" : "status";
      why.textContent = (hit ? "You caught it. " : "That line is right. ") + b.getAttribute("data-why") + (hit ? "" : " Try another one.");
    }); });
  }
})();
