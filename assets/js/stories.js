// Learner stories: shows the ones the owner approved (home page and stories.html), and sends a new one. The other side is _build/admin/Stories.gs.
(function () {
  "use strict";
  var cfg = window.MARGINOVA || {}, $ = function (s, r) { return (r || document).querySelector(s); };
  var make = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
  var read = function (k) { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch (e) { return {}; } };

  /* ---- the list stays hidden until there is an approved story. Visitors wrote the words, so they are placed as text, never as HTML ---- */
  var part = $("#learner-stories");
  if (part && cfg.inbox) fetch(cfg.inbox + "?show=stories").then(function (r) { return r.json(); }).then(function (r) {
    var l = Array.isArray(r.stories) ? r.stories : [], most = +part.getAttribute("data-most") || l.length, ul = $("ul", part);
    l.slice(0, most).forEach(function (s) {
      var li = make("li"), by = make("footer"), q = make("blockquote", "", s.story);
      by.append(make("strong", "", s.name)); if (s.place) by.append(make("span", "", s.place));
      if (s.course && /^[a-z0-9-]+\.html(#[a-z]+)?$/.test(s.url)) { var a = make("a", "", s.course); a.href = s.url; by.append(a); }
      li.append(q); if (s.result) { var p = make("p", "came"); p.append(make("b", "", "What came of it"), s.result); li.append(p); }
      li.append(by); ul.append(li);
    });
    part.hidden = !l.length;
  }).catch(function () {});

  /* ---- send a story ---- */
  var form = $("#tell-form"); if (!form) return;
  var f = form.elements, say = $(".status", form), go = $("[type=submit]", form), left = $("#ts-left"), who = read("mnv-learner"), done = read("mnv-finished");
  var last = Object.keys(done).sort(function (a, b) { return String(done[b].date).localeCompare(String(done[a].date)); })[0];
  if (last && $('option[value="' + last + '"]', f.course)) f.course.value = last;
  var fill = function () { if (who.name) f.name.value = who.name; if (who.email) f.email.value = who.email; }; fill();
  var count = function () { var n = f.story.value.trim().length; left.textContent = n < 40 ? "At least 40 characters. Two to four sentences are enough." : n + " of 600 characters."; };
  f.story.addEventListener("input", count); count();
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!form.reportValidity()) return;
    var v = function (n) { return f[n].value.trim(); };
    if (!v("name")) { say.textContent = "Type your name first."; f.name.focus(); return; }
    if (v("story").length < 40) { say.textContent = "Write a little more, at least 40 characters."; f.story.focus(); return; }
    if (!/^[^\s@<>"',;]+@[^\s@<>"',;]+\.[^\s@<>"',;]+$/.test(v("email"))) { say.textContent = "Check your email address. It needs a name, an @ and a domain, such as name@example.com."; f.email.focus(); return; }
    if (!cfg.inbox) { say.textContent = "This form is not connected yet, so nothing was sent."; return; }
    go.disabled = true; say.textContent = "Sending.";
    fetch(cfg.inbox, { method: "POST", body: JSON.stringify({ form: "story", name: v("name"), email: v("email"), place: v("place"), course: v("course"), story: v("story"), result: v("result"), show: v("show"), agree: f.agree.checked ? "yes" : "", adult: f.adult.checked ? "yes" : "", social: f.social.checked ? "yes" : "", key: who.key || "", _gotcha: f._gotcha.value }) })
      .then(function (r) { return r.json(); }).then(function (r) { if (!r.ok) throw 0; form.reset(); fill(); count(); say.textContent = "Sent. Thank you. We read every story before it goes on the website."; })
      .catch(function () { say.textContent = "That was not sent. Check your connection and try again. Your text is still here."; })
      .then(function () { go.disabled = false; });
  });
})();
