// Articles page: filters the cards while you type, and hides topics with no match.
(function () {
  "use strict";
  var box = document.getElementById("art-find"); if (!box) return;
  var say = document.getElementById("art-say"), none = document.getElementById("art-none");
  var all = function (s, r) { return Array.prototype.slice.call(r.querySelectorAll(s)); };
  var shelves = all(".arts", document).map(function (s) { return { el: s, link: document.querySelector('.side a[href="#' + s.id + '"]'), name: s.querySelector("h2").textContent.toLowerCase(), cards: all(".post", s) }; });
  var run = function () {
    var words = box.value.toLowerCase().split(/\s+/).filter(Boolean), found = 0;
    shelves.forEach(function (s) {
      var n = 0;
      s.cards.forEach(function (c) {
        var t = c.getAttribute("data-text").toLowerCase() + " " + s.name, ok = words.every(function (w) { return t.indexOf(w.length > 4 ? w.replace(/(ing|s)$/, "") : w) >= 0; });
        c.hidden = !ok; if (ok) n++;
      });
      s.el.hidden = !n; if (s.link) s.link.hidden = !n; found += n;
    });
    say.textContent = words.length ? found + (found === 1 ? " article" : " articles") : ""; none.hidden = found > 0;
  };
  box.addEventListener("input", run); run();
})();
