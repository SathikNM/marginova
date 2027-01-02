// The list on jobs.html. The jobs are in assets/data/jobs.json, which _build/jobs/fetch.mjs renews every day.
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); }, list = $("j-list"); if (!list) return;
  var find = $("j-find"), place = $("j-place"), type = $("j-type"), level = $("j-level"), clear = $("j-clear"), more = $("j-more"), say = $("j-say"), none = $("j-none");
  var STEP = 24, shown = STEP, jobs = [], DAY = 864e5;
  var make = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
  var typeOf = { "Full Time": "Full time", "Part Time": "Part time", Contractor: "Contract" }, levelOf = { "Entry-level": "First job", "Mid-level": "Some experience" };
  var every = { hourly: "an hour", weekly: "a week", fortnightly: "every two weeks", monthly: "a month", annual: "a year" };
  var where = function (j) { return !j.places.length ? "Anywhere" : j.places.length < 4 ? j.places.join(", ") : (place.value || j.places[0]) + " and " + (j.places.length - 1) + " more countries"; };
  var when = function (t) { var d = Math.floor((Date.now() - t * 1000) / DAY); return d < 1 ? "Updated today" : d === 1 ? "Updated yesterday" : "Updated " + d + " days ago"; };
  var pay = function (p) { var n = function (x) { return Number(x).toLocaleString("en-US", { maximumFractionDigits: 2 }); }; return p[2] + " " + n(p[0]) + (p[1] > p[0] ? " to " + n(p[1]) : "") + " " + (every[p[3]] || ""); };

  function row(j) {
    var li = make("li"), main = make("div"), chips = make("span", "chips"), go = make("a", "btn line", "View and apply");
    chips.append(make("i", "", typeOf[j.type] || j.type)); if (j.level) chips.append(make("i", "", levelOf[j.level] || j.level));
    main.append(chips, make("h3", "", j.title), make("p", "", j.company + " · " + where(j)), make("small", "", (j.pay ? pay(j.pay) + " · " : "") + when(j.updated)));
    go.href = j.link; go.target = "_blank"; go.rel = "noopener"; go.setAttribute("aria-label", "View and apply: " + j.title + " at " + j.company + ", on Himalayas, in a new tab");
    li.append(main, go); return li;
  }
  function match(j) {
    var t = type.value, l = level.value, words = find.value.toLowerCase().split(/\s+/).filter(Boolean), text = (j.title + " " + j.company + " " + j.places.join(" ")).toLowerCase();
    return (!place.value || !j.places.length || j.places.indexOf(place.value) >= 0)
      && (!t || j.type === t || (t === "Contractor" && j.type === "Temporary"))
      && (!l || j.level === l || (l === "Senior" && /Senior|Manager|Director|Executive/.test(j.level)))
      && words.every(function (w) { return text.indexOf(w) >= 0; });
  }
  function draw(focus) {
    var hit = jobs.filter(match);
    list.replaceChildren.apply(list, hit.slice(0, shown).map(row));
    say.textContent = hit.length + (hit.length === 1 ? " open job" : " open jobs");
    more.hidden = hit.length <= shown; none.hidden = hit.length > 0;
    clear.hidden = !(find.value || place.value || type.value || level.value);
    if (focus >= 0 && list.children[focus]) list.children[focus].querySelector("a").focus();
  }
  var again = function () { shown = STEP; draw(); };
  [place, type, level].forEach(function (x) { x.addEventListener("change", again); });
  find.addEventListener("input", again); find.form.addEventListener("submit", function (e) { e.preventDefault(); $("openings").scrollIntoView(); });
  clear.addEventListener("click", function () { find.value = place.value = type.value = level.value = ""; again(); place.focus(); });
  more.addEventListener("click", function () { var at = shown; shown += STEP; draw(at); });

  fetch("assets/data/jobs.json", { cache: "no-cache" }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) {
    jobs = d.jobs.filter(function (j) { return j.closes * 1000 > Date.now() && /^https:\/\/himalayas\.app\//.test(j.link); });
    var n = {}; jobs.forEach(function (j) { j.places.forEach(function (p) { n[p] = (n[p] || 0) + 1; }); });
    Object.keys(n).sort(function (a, b) { return a.localeCompare(b); }).forEach(function (p) { var o = make("option", "", p); o.value = p; place.append(o); });
    $("j-made").textContent = "List renewed on " + new Date(d.made).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }) + ".";
    draw();
  }).catch(function () { say.textContent = "The jobs did not load. Check your connection and open the page again."; });
})();
