// Counts visits and course activity without names or cookies, and adds the learner's key once they have signed up (signup.js).
// It sends to the "inbox" address in config.js. Nothing is sent if that is empty, if the visitor turned counting off
// on the privacy page, or if the browser asks sites not to track.
(function () {
  "use strict";
  var cfg = window.MARGINOVA || {}, DATA = window.MNV_COURSES || {};
  var get = function (k, none) { try { return JSON.parse(localStorage.getItem(k)) || none; } catch (e) { return none; } };
  var put = function (k, v) { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
  var asked = navigator.doNotTrack === "1" || navigator.globalPrivacyControl === true;
  var quiet = function () { return !cfg.inbox || asked || get("mnv-nocount", false) === true; };
  var me = function () { return get("mnv-learner", null); };

  /* ---- privacy page: turn counting off and on ---- */
  var box = document.getElementById("count-me");
  if (box) {
    box.checked = !asked && get("mnv-nocount", false) !== true; box.disabled = asked;
    if (asked) document.getElementById("count-say").textContent = "Your browser asks sites not to track, so counting is already off.";
    box.addEventListener("change", function () { put("mnv-nocount", box.checked ? null : true); document.getElementById("count-say").textContent = box.checked ? "Counting is on in this browser." : "Counting is off in this browser."; });
  }

  /* ---- sending: a few events travel together ---- */
  var page = location.pathname.split("/").pop() || "index.html", queue = [], timer;
  var from = function () {
    var ask = new URLSearchParams(location.search), amb = ask.get("amb"), tag = /^[a-z0-9-]{3,40}$/.test(amb || "") ? "amb-" + amb : ask.get("friend") ? "Invite a friend" : ask.get("utm_source"), host = ""; if (tag) return tag.slice(0, 60);
    try { host = new URL(document.referrer).hostname.replace(/^www\./, ""); } catch (e) {}
    return !host || host === location.hostname ? "Direct" : host;
  };
  var flush = function () {
    clearTimeout(timer); timer = 0; if (!queue.length) return;
    var zone = ""; try { zone = Intl.DateTimeFormat().resolvedOptions().timeZone; } catch (e) {}
    var who = me(), body = JSON.stringify({ form: "activity", events: queue.splice(0, 30), from: from(), device: matchMedia("(max-width:760px)").matches ? "Phone" : "Computer", zone: zone, key: who ? who.key : "" });
    if (!(navigator.sendBeacon && navigator.sendBeacon(cfg.inbox, body))) fetch(cfg.inbox, { method: "POST", body: body, keepalive: true }).catch(function () {});
  };
  var tell = function (e) { if (quiet()) return; e.p = page; queue.push(e); if (!timer) timer = setTimeout(flush, 4000); };
  document.addEventListener("visibilitychange", function () { if (document.visibilityState === "hidden") flush(); });
  window.addEventListener("pagehide", flush);

  if (!quiet()) {
    var seen = true; try { seen = sessionStorage.getItem("mnv-visit") === "1"; sessionStorage.setItem("mnv-visit", "1"); } catch (e) {}
    if (!seen) tell({ t: "visit" });
    tell({ t: "view" });
  }

  /* ---- courses: started, each lesson done, finished. Each is told once ---- */
  var list = document.querySelector(".lessons[data-course],.csteps[data-course],[data-lab]"), id = list && (list.getAttribute("data-course") || list.getAttribute("data-lab")), c = id && Object.prototype.hasOwnProperty.call(DATA, id) ? DATA[id] : null;
  var doneNow = function () { var a = c.kind === "step" ? get("mnv-learn", {})[id] : get(c.key, []); return (Array.isArray(a) ? a : []).map(String); };
  var course = function (t, d) { tell({ t: t, c: id, n: c.name, d: d || "" }); };
  if (c) {
    var told = function () { return get("mnv-told", {}); };
    var note = function (k, v) { var all = told(); all[id] = all[id] || { done: [] }; all[id][k] = v; put("mnv-told", all); };
    var start = function () { if (quiet() || (told()[id] || {}).start) return; note("start", 1); course("start"); };
    if (!quiet() && !told()[id]) { note("done", doneNow()); if (doneNow().length) note("start", 1); if (doneNow().length >= c.count) note("finish", 1); } // progress from before counting began
    document.addEventListener("mnv-progress", function () {
      if (quiet()) return;
      var now = doneNow(), was = (told()[id] || {}).done || [], fresh = now.filter(function (x) { return was.indexOf(x) < 0; });
      if (!fresh.length) return;
      start(); fresh.forEach(function (x) { course("lesson", x); }); note("done", was.concat(fresh));
      if (now.length >= c.count && !(told()[id] || {}).finish) { note("finish", 1); course("finish"); }
    });
    [].forEach.call(document.querySelectorAll("video[data-lesson]"), function (v) { v.addEventListener("play", start); });
  }
  document.addEventListener("mnv-certificate", function (e) {
    var x = e.detail, sent = get("mnv-told", {}), k = "no-" + x.no; if (quiet() || sent[k]) return;
    sent[k] = 1; put("mnv-told", sent); tell({ t: "certificate", c: x.id, n: x.name, d: x.no });
  });
})();
