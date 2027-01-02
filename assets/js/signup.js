// Sign up once, then every course opens. The details go to the "inbox" address in config.js, and only the site owner can read them.
// Without an inbox the courses stay open. On a plain website this is a polite request, not a lock: it cannot protect the files themselves.
(function () {
  "use strict";
  var cfg = window.MARGINOVA || {}, KEY = "mnv-learner", mem = null;
  if (!cfg.inbox) return;
  var COUNTRIES = "Afghanistan|Åland Islands|Albania|Algeria|American Samoa|Andorra|Angola|Anguilla|Antigua & Barbuda|Argentina|Armenia|Aruba|Australia|Austria|Azerbaijan|Bahamas|Bahrain|Bangladesh|Barbados|Belarus|Belgium|Belize|Benin|Bermuda|Bhutan|Bolivia|Bosnia & Herzegovina|Botswana|Brazil|British Indian Ocean Territory|British Virgin Islands|Brunei|Bulgaria|Burkina Faso|Burundi|Cambodia|Cameroon|Canada|Cape Verde|Caribbean Netherlands|Cayman Islands|Central African Republic|Chad|Chile|China|Christmas Island|Cocos (Keeling) Islands|Colombia|Comoros|Congo (Brazzaville)|Congo (Kinshasa)|Cook Islands|Costa Rica|Côte d’Ivoire|Croatia|Cuba|Curaçao|Cyprus|Czechia|Denmark|Djibouti|Dominica|Dominican Republic|Ecuador|Egypt|El Salvador|Equatorial Guinea|Eritrea|Estonia|Eswatini|Ethiopia|Falkland Islands|Faroe Islands|Fiji|Finland|France|French Guiana|French Polynesia|Gabon|Gambia|Georgia|Germany|Ghana|Gibraltar|Greece|Greenland|Grenada|Guadeloupe|Guam|Guatemala|Guernsey|Guinea|Guinea-Bissau|Guyana|Haiti|Honduras|Hong Kong|Hungary|Iceland|India|Indonesia|Iran|Iraq|Ireland|Isle of Man|Israel|Italy|Jamaica|Japan|Jersey|Jordan|Kazakhstan|Kenya|Kiribati|Kosovo|Kuwait|Kyrgyzstan|Laos|Latvia|Lebanon|Lesotho|Liberia|Libya|Liechtenstein|Lithuania|Luxembourg|Macao|Madagascar|Malawi|Malaysia|Maldives|Mali|Malta|Marshall Islands|Martinique|Mauritania|Mauritius|Mayotte|Mexico|Micronesia|Moldova|Monaco|Mongolia|Montenegro|Montserrat|Morocco|Mozambique|Myanmar|Namibia|Nauru|Nepal|Netherlands|New Caledonia|New Zealand|Nicaragua|Niger|Nigeria|Niue|Norfolk Island|North Korea|North Macedonia|Northern Mariana Islands|Norway|Oman|Pakistan|Palau|Palestine|Panama|Papua New Guinea|Paraguay|Peru|Philippines|Pitcairn Islands|Poland|Portugal|Puerto Rico|Qatar|Réunion|Romania|Russia|Rwanda|Samoa|San Marino|São Tomé & Príncipe|Saudi Arabia|Senegal|Serbia|Seychelles|Sierra Leone|Singapore|Sint Maarten|Slovakia|Slovenia|Solomon Islands|Somalia|South Africa|South Georgia & South Sandwich Islands|South Korea|South Sudan|Spain|Sri Lanka|St. Barthélemy|St. Helena|St. Kitts & Nevis|St. Lucia|St. Martin|St. Pierre & Miquelon|St. Vincent & Grenadines|Sudan|Suriname|Svalbard & Jan Mayen|Sweden|Switzerland|Syria|Taiwan|Tajikistan|Tanzania|Thailand|Timor-Leste|Togo|Tokelau|Tonga|Trinidad & Tobago|Tunisia|Türkiye|Turkmenistan|Turks & Caicos Islands|Tuvalu|U.S. Virgin Islands|Uganda|Ukraine|United Arab Emirates|United Kingdom|United States|Uruguay|Uzbekistan|Vanuatu|Vatican City|Venezuela|Vietnam|Wallis & Futuna|Western Sahara|Yemen|Zambia|Zimbabwe".split("|");
  var FACULTIES = ["Accounting and finance", "Business and management", "Commerce", "Economics", "Computer science and IT", "Engineering", "Mathematics and statistics", "Science", "Law", "Arts and humanities", "Social sciences", "Medicine and health", "Education", "I am not a student"];
  var STAGES = ["School", "First year", "Second year", "Third year", "Fourth year or later", "Master\u2019s or PhD", "Professional course (CA, ACCA, CMA, CFA)", "Looking for a job", "Working in finance", "Working in another field"];
  var SOURCES = ["Google or another search", "LinkedIn", "Instagram", "WhatsApp", "YouTube", "A friend", "My university or teacher", "An AI assistant, such as ChatGPT or Claude", "Somewhere else"];
  var get = function () { try { return JSON.parse(localStorage.getItem(KEY)) || mem; } catch (e) { return mem; } };
  var put = function (v) { mem = v; try { if (v === null) localStorage.removeItem(KEY); else localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {} };
  var post = function (o) { return fetch(cfg.inbox, { method: "POST", body: JSON.stringify(o), keepalive: true }).then(function (r) { return r.json(); }).then(function (r) { if (!r.ok) throw 0; }); };
  var isIn = function () { var who = get(); return !!(who && who.full); }; // people from the older name-and-email list are asked once for the rest

  // Details that could not be sent wait in this browser and go out on the next page. The key stays the same, so nobody is listed twice.
  var deliver = function () {
    var who = get(); if (!who || !who.wait) return Promise.resolve();
    return post(who.wait).then(function () { var now = get(); if (now && now.key === who.key) { delete now.wait; put(now); } });
  };
  deliver().catch(function () {});

  /* ---- ambassadors who agreed to be listed (Ambassadors.gs, ambassadorList_). Their own link, ?amb=..., chooses them (community.js saves it) ---- */
  var ambassadors = function (pick, say) {
    var line = say.textContent, mine = ""; try { mine = localStorage.getItem("mnv-amb") || ""; } catch (e) {}
    var tell = function () { say.textContent = pick.value && pick.value !== "none" ? "Your ambassador can see your first name, the first letter of your last name, the day you sign up, and how many courses you start and finish." : line; };
    pick.addEventListener("change", tell);
    fetch(cfg.inbox + "?show=ambassadors").then(function (r) { return r.json(); }).then(function (r) {
      var l = r.ambassadors; if (!Array.isArray(l) || !l.length) return; // "None" stays the only choice
      var ask = new Option("Choose one", ""); pick.insertBefore(ask, pick.firstChild); pick.required = true;
      l.forEach(function (a) { pick.add(new Option(a.name + ", " + a.university, a.id)); });
      pick.value = l.some(function (a) { return a.id === mine; }) ? mine : ""; tell();
    }).catch(function () {});
  };

  /* ---- the form ---- */
  var friend = function () { try { var f = localStorage.getItem("mnv-friend") || ""; return /^[0-9a-f]{12}$/.test(f) ? f : ""; } catch (e) { return ""; } }; // whose ?friend= link brought this person (community.js saves it)
  var box, again;
  var build = function () {
    box = document.createElement("dialog"); box.className = "signup"; box.setAttribute("aria-labelledby", "su-title");
    var opts = function (l, first) { return '<option value="">' + (first || "Choose one") + "</option>" + l.map(function (x) { return "<option>" + x.replace(/&/g, "&amp;") + "</option>"; }).join(""); };
    box.innerHTML = '<button class="shut" type="button" aria-label="Close">\u00d7</button><h2 id="su-title">Sign up to start</h2><p class="su-lead">It is free. You do this once, and every course opens in this browser.</p>' +
      '<form><label for="su-name">Full name<input id="su-name" name="name" autocomplete="name" maxlength="100" required></label>' +
      '<label for="su-email">Email<input id="su-email" name="email" type="email" autocomplete="email" maxlength="150" required></label>' +
      '<label for="su-country">Country<select id="su-country" name="country" autocomplete="country-name" required>' + opts(COUNTRIES) + "</select></label>" +
      '<label for="su-uni">University or college<input id="su-uni" name="university" autocomplete="organization" maxlength="120" required><small>Not studying? Write your company, or \u201cNone\u201d.</small></label>' +
      '<label for="su-fac">Faculty<select id="su-fac" name="faculty" required>' + opts(FACULTIES.concat("Other")) + "</select></label>" +
      '<label for="su-other" hidden>Your faculty<input id="su-other" name="other" maxlength="80"></label>' +
      '<label for="su-amb">Student ambassador<select id="su-amb" name="ambassador"><option value="none">None</option></select><small id="su-amb-say">Did an ambassador invite you? Choose their name. If not, choose \u201cNone\u201d.</small></label>' +
      '<label for="su-stage"><span>Year of study or job <i>(optional)</i></span><select id="su-stage" name="stage">' + opts(STAGES, "Skip this") + "</select></label>" +
      '<label for="su-heard"><span>How did you hear about us? <i>(optional)</i></span><select id="su-heard" name="heard">' + opts(SOURCES, "Skip this") + "</select></label>" +
      '<label class="tick" for="su-news"><input id="su-news" name="updates" type="checkbox" value="yes">Tell me about new courses</label><input name="_gotcha" tabindex="-1" autocomplete="off" hidden>' +
      '<p class="tag">Marginova receives these details and sees the lessons you finish. We email you a welcome, a reminder if you stop halfway, and our best wishes when you finish. You can stop these emails at any time. If you are under 18, ask a parent first. See <a href="privacy.html">privacy</a>.</p>' +
      '<button class="btn" type="submit">Start learning</button><div class="status" role="status"></div></form>';
    document.body.appendChild(box);
    var form = box.querySelector("form"), fac = box.querySelector("#su-fac"), other = box.querySelector("#su-other"), say = box.querySelector(".status"), go = form.querySelector("[type=submit]");
    var who = get(); if (who) { box.querySelector("#su-name").value = who.name || ""; box.querySelector(".su-lead").textContent = "You joined our learner list before. Please add the rest once, and every course opens."; }
    else if (friend()) box.querySelector(".su-lead").textContent = "A friend invited you. It is free, you do this once, and every course opens in this browser. Your friend sees how many people joined, not who.";
    ambassadors(box.querySelector("#su-amb"), box.querySelector("#su-amb-say"));
    fac.addEventListener("change", function () { var on = fac.value === "Other"; other.parentNode.hidden = !on; other.required = on; if (on) other.focus(); });
    box.querySelector(".shut").addEventListener("click", function () { box.close(); });
    box.addEventListener("close", function () { if (!isIn()) again = null; });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var f = new FormData(form), v = function (n) { return String(f.get(n) || "").replace(/\s+/g, " ").trim(); }, bad = "";
      ["name", "university"].concat(fac.value === "Other" ? "other" : []).some(function (n) { if (!v(n)) { bad = n; return true; } return false; });
      if (bad) { form.elements[bad].value = ""; form.reportValidity(); return; }
      if (!/^[^\s@<>"',;]+@[^\s@<>"',;]+\.[^\s@<>"',;]+$/.test(v("email"))) { say.textContent = "Check your email address. It needs a name, an @ and a domain, such as name@example.com."; form.elements.email.focus(); return; }
      var old = get(), key = old && old.key || "", a = new Uint8Array(12), place = document.querySelector(".lessons[data-course],.csteps[data-course],[data-lab]");
      if (!key) { crypto.getRandomValues(a); [].forEach.call(a, function (x) { key += ("0" + x.toString(16)).slice(-2); }); }
      var id = place && (place.getAttribute("data-course") || place.getAttribute("data-lab")), c = (window.MNV_COURSES || {})[id], first = c ? c.name : "", faculty = fac.value === "Other" ? "Other: " + v("other") : fac.value;
      // "course" repeats the new details for an inbox script from before they had their own columns
      put({ key: key, name: v("name"), full: 1, wait: { form: "learner", key: key, name: v("name"), email: v("email"), country: v("country"), university: v("university"), faculty: faculty, stage: v("stage"), heard: v("heard"), ambassador: v("ambassador") === "none" ? "" : v("ambassador"), friend: old ? "" : friend(), updates: f.get("updates") || "", _gotcha: f.get("_gotcha"), first: first, course: [v("country"), v("university"), faculty, first, v("stage"), v("heard")].filter(Boolean).join(" | ") } });
      try { if (!localStorage.getItem("mnv-name")) localStorage.setItem("mnv-name", v("name").slice(0, 60)); } catch (x) {}
      go.disabled = true; say.textContent = "One moment.";
      Promise.race([deliver().catch(function () {}), new Promise(function (r) { setTimeout(r, 7000); })]).then(function () {
        go.disabled = false; say.textContent = ""; form.reset(); box.close(); open(); document.dispatchEvent(new Event("mnv-signed"));
        var t = again; again = null; if (t) t();
      });
    });
  };
  var ask = function (then) { if (!box) build(); again = then || null; box.showModal(); var first = box.querySelector("#su-name"); (first.value ? box.querySelector("#su-email") : first).focus(); };

  window.MNV_SIGNUP = { isIn: isIn, ask: ask }; // for other pages that need the sign-up, such as the Excel test

  /* ---- course pages stay closed until the form is sent ---- */
  var list = document.querySelector(".lessons[data-course],.csteps[data-course]"), covers = [];
  var open = function () {
    document.documentElement.classList.remove("closed"); show();
    covers.splice(0).forEach(function (x) { x.video.controls = true; x.cover.replaceWith(x.video); });
  };
  var SHUT = "#main .lessons a,#main [data-resume],#main a[download],#main [data-done],#main .csteps a,#main [data-step],#main .quiz button,#main [data-copy]";
  if (list && !isIn()) {
    document.documentElement.classList.add("closed");
    [].forEach.call(document.querySelectorAll("video.lesson"), function (v) {
      var cover = document.createElement("div"), b = document.createElement("button");
      cover.className = "cover"; b.type = "button"; b.className = "btn gold"; b.textContent = "Sign up free to watch";
      v.replaceWith(cover); v.controls = false; cover.appendChild(v); cover.appendChild(b); covers.push({ video: v, cover: cover });
      cover.addEventListener("click", function () { ask(function () { var p = v.play(); if (p && p.catch) p.catch(function () {}); }); });
    });
    document.addEventListener("click", function (e) {
      var t = e.target.closest && e.target.closest(SHUT); if (!t || isIn()) return;
      e.preventDefault(); e.stopPropagation(); ask(function () { t.click(); });
    }, true);
  }

  /* ---- "your sign-up" on course and lab pages ---- */
  var part = document.getElementById("join");
  var show = function () {
    if (!part) return;
    var on = isIn(), who = get(); part.hidden = false;
    part.querySelector("[data-out]").hidden = on; part.querySelector("[data-in]").hidden = !on;
    if (on) part.querySelector("[data-in] p").textContent = "You are signed up as " + who.name + ".";
  };
  if (part) {
    var leave = part.querySelector("[data-in] button"), told = part.querySelector(".status");
    part.querySelector("[data-out] button").addEventListener("click", function () { ask(); });
    leave.addEventListener("click", function () {
      leave.disabled = true; told.textContent = "One moment.";
      post({ form: "leave", key: get().key }).then(function () { put(null); location.reload(); }, function () { leave.disabled = false; told.textContent = "That did not go through. Check your connection and try again."; });
    });
    show();
  }
  window.addEventListener("storage", function (e) { if (e.key === KEY && isIn() && document.documentElement.classList.contains("closed")) open(); }); // signed up in another tab
})();
