// The monthly live class: shows the time where the visitor is, makes a calendar file, and shows the Join button from 15 minutes before the start until the end.
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); }, box = document.querySelector("[data-live]");
  if (!box) return; // no date yet
  var start = new Date(box.getAttribute("data-live")), end = new Date(start.getTime() + box.getAttribute("data-minutes") * 6e4), name = box.getAttribute("data-name");
  var when = start.toLocaleString("en-GB", { weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit", timeZoneName: "short" });
  var state = "";
  var show = function () {
    var now = new Date(), s = now >= end ? "over" : now >= start - 9e5 ? "open" : "soon";
    if (s === state) return;
    state = s;
    $("lc-when").textContent = s === "over" ? "This class is over. The recording and the next date will be here soon." : s === "open" ? (now < start ? "The class is about to start, at " : "The class is on. It started at ") + start.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" }) + "." : "Next class: " + when + ", your time.";
    $("lc-join").href = box.getAttribute("data-join"); $("lc-join").hidden = s !== "open";
    $("lc-reg").hidden = s !== "soon"; $("register").hidden = s === "over"; $("lc-cal").hidden = s !== "soon";
  };
  show(); setInterval(show, 2e4);
  $("lc-cal").addEventListener("click", function () {
    var z = function (d) { return d.toISOString().replace(/[-:]|\.\d+/g, ""); }, page = location.origin + location.pathname, t = function (x) { return x.replace(/([\\;,])/g, "\\$1"); };
    var ics = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Marginova//Live class//EN", "BEGIN:VEVENT", "UID:" + z(start) + "@marginovaai.com", "DTSTAMP:" + z(new Date()), "DTSTART:" + z(start), "DTEND:" + z(end), "SUMMARY:" + t("Marginova live class: " + name), "DESCRIPTION:" + t("Join here: " + page), "URL:" + page, "BEGIN:VALARM", "TRIGGER:-PT30M", "ACTION:DISPLAY", "DESCRIPTION:Marginova live class", "END:VALARM", "END:VEVENT", "END:VCALENDAR", ""].join("\r\n");
    var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([ics], { type: "text/calendar" })); a.download = "marginova-live-class.ics"; a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1e4);
  });
})();
