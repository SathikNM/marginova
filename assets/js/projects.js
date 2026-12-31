// Practice projects page: filters the cards by words and level, and sends old links (projects.html#ID) to the project's own page.
(function () {
  "use strict";
  var box = document.getElementById("pro-find"); if (!box) return;
  var id = location.hash.slice(1), all = function (s, r) { return Array.prototype.slice.call(r.querySelectorAll(s)); };
  if (/^[a-z0-9-]+$/.test(id) && !document.getElementById(id) && document.querySelector('.post[href="project-' + id + '.html"]')) { location.replace("project-" + id + ".html"); return; }
  var say = document.getElementById("pro-say"), none = document.getElementById("pro-none"), level = "";
  var shelves = all(".arts", document).map(function (s) { return { el: s, link: document.querySelector('.side a[href="#' + s.id + '"]'), name: s.querySelector("h2").textContent.toLowerCase(), cards: all(".post", s) }; });
  var run = function () {
    var words = box.value.toLowerCase().split(/\s+/).filter(Boolean), found = 0;
    shelves.forEach(function (s) {
      var n = 0;
      s.cards.forEach(function (c) {
        var t = c.getAttribute("data-text").toLowerCase() + " " + s.name, ok = (!level || c.getAttribute("data-level") === level) && words.every(function (w) { return t.indexOf(w.length > 4 ? w.replace(/(ing|s)$/, "") : w) >= 0; });
        c.hidden = !ok; if (ok) n++;
      });
      s.el.hidden = !n; if (s.link) { s.link.hidden = !n; s.link.querySelector("i").textContent = n; } found += n;
    });
    say.textContent = words.length || level ? found + (found === 1 ? " project" : " projects") : ""; none.hidden = found > 0;
  };
  var keys = all(".pick .seg button", document);
  keys.forEach(function (b) { b.addEventListener("click", function () { level = b.value; keys.forEach(function (x) { x.setAttribute("aria-pressed", x === b); }); run(); }); });
  box.addEventListener("input", run); run();
})();
