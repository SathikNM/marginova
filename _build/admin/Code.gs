/* Marginova admin. This script lives inside the "Marginova admin data" sheet.
   Two web addresses run the same code:
   - the inbox (access: Anyone): the website posts to it. It can add rows, and it can show the university totals of the public leaderboard. It shows nothing else.
   - the admin page (access: Only myself): Google asks for the owner's sign-in before it opens.
   Every function that reads data also checks the signed-in person, so the inbox address cannot show it. */

var TABS = {
  Enquiries: ['When', 'Id', 'Name', 'Email', 'Company', 'Needs', 'Message', 'Status'],
  Learners: ['When', 'Key', 'Name', 'Email', 'First course', 'Wants news', 'Country', 'University', 'Faculty', 'Year or job', 'Heard from'],
  Downloads: ['When', 'Name', 'Email', 'Report', 'File', 'Wants news'],
  Activity: ['When', 'What', 'Page', 'Course', 'Course name', 'Detail', 'Came from', 'Device', 'Time zone', 'Learner key'],
  Universities: ['Name as typed', 'Show it as (empty hides it)'] // optional: join two spellings on the public leaderboard
};
var KINDS = ['visit', 'view', 'start', 'lesson', 'finish', 'certificate'];
var KEEP_DAYS = 425; // activity older than about 14 months is deleted

/* ---------- the public inbox: adds rows, returns only yes or no ---------- */
function doPost(e) {
  var ok = false;
  try { ok = receive_(JSON.parse(String(e.postData.contents).slice(0, 20000))); } catch (err) { console.error(err); }
  return ContentService.createTextOutput(JSON.stringify({ ok: ok })).setMimeType(ContentService.MimeType.JSON);
}

function receive_(d) {
  if (!d || typeof d !== 'object') return false;
  if (d._gotcha) return true; // a robot filled in the hidden field
  var now = new Date();
  if (d.form === 'activity') {
    var list = (Array.isArray(d.events) ? d.events : []).slice(0, 30).filter(function (x) { return x && KINDS.indexOf(x.t) >= 0; });
    if (!list.length || !room_('a', 400, list.length)) return false;
    var key = key_(d.key);
    return add_('Activity', list.map(function (x) { return [now, x.t, text_(x.p, 80), text_(x.c, 60), text_(x.n, 120), text_(x.d, 40), text_(d.from, 80), d.device === 'Phone' ? 'Phone' : 'Computer', text_(d.zone, 50), key]; }));
  }
  if (d.form === 'leave') return key_(d.key) ? forget_(key_(d.key)) : false;
  var email = String(d.email || '').trim().slice(0, 150), name = text_(d.name, 100);
  if (!/^[^\s@<>"',;]+@[^\s@<>"',;]+\.[^\s@<>"',;]+$/.test(email) || !(d.form === 'learner' ? room_('l', 200, 1) : room_('m', 20, 1))) return false; // a whole class may sign up at once
  if (d.form === 'enquiry') {
    if (!name || !text_(d.message, 10)) return false;
    var row = [now, Utilities.getUuid(), name, text_(email, 150), text_(d.company, 120), text_(d.need, 80), text_(d.message, 5000), 'New'];
    add_('Enquiries', [row]);
    tell_('New enquiry from ' + plain_(d.name, 60), ['Name: ' + plain_(d.name, 100), 'Company: ' + plain_(d.company, 120), 'Email: ' + email, 'Needs: ' + plain_(d.need, 80), '', String(d.message).slice(0, 5000), '', 'Press Reply to answer this person.'], email);
    return true;
  }
  if (d.form === 'learner') {
    if (!name || !key_(d.key)) return false;
    forget_(key_(d.key));
    add_('Learners', [[now, key_(d.key), name, text_(email, 150), text_(d.first || (d.country ? '' : d.course), 120), d.updates === 'yes' ? 'Yes' : 'No', text_(d.country, 60), text_(d.university, 120), text_(d.faculty, 90), text_(d.stage, 60), text_(d.heard, 60)]]);
    tell_('New learner: ' + plain_(d.name, 60), [plain_(d.name, 100) + ' (' + email + ') signed up for the courses.', 'Country: ' + plain_(d.country, 60), 'University: ' + plain_(d.university, 120), 'Faculty: ' + plain_(d.faculty, 90), 'Year or job: ' + (plain_(d.stage, 60) || 'Not given'), 'Heard from: ' + (plain_(d.heard, 60) || 'Not given'), 'Course: ' + plain_(d.first, 120)], email);
    return true;
  }
  if (d.form === 'download') return add_('Downloads', [[now, name, text_(email, 150), text_(d.report, 120), text_(d.file, 120), d.updates === 'yes' ? 'Yes' : 'No']]);
  return false;
}

// The leading ' makes Sheets keep the value as text, so nobody can send a formula.
function text_(v, max) { v = plain_(v, max, true); return v ? "'" + v : ''; }
function plain_(v, max, lines) { return String(v === undefined || v === null ? '' : v).replace(lines ? /[\u0000-\u0009\u000b-\u001f\u007f]/g : /[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, max); }
function key_(v) { return /^[a-z0-9]{16,40}$/.test(String(v || '')) ? String(v) : ''; }

// limits per minute, so a flood cannot fill the sheet
function room_(kind, max, n) {
  var c = CacheService.getScriptCache(), k = kind + Math.floor(Date.now() / 60000), used = Number(c.get(k) || 0);
  if (used + n > max) return false;
  c.put(k, String(used + n), 120); return true;
}

function tab_(name) {
  var book = SpreadsheetApp.getActiveSpreadsheet(), s = book.getSheetByName(name);
  if (!s) { s = book.insertSheet(name); s.appendRow(TABS[name]); s.setFrozenRows(1); }
  else if (s.getLastColumn() < TABS[name].length) s.getRange(1, 1, 1, TABS[name].length).setValues([TABS[name]]); // columns added later
  return s;
}
function locked_(work) { var l = LockService.getScriptLock(); l.waitLock(15000); try { return work(); } finally { l.releaseLock(); } }
function add_(name, rows) {
  return locked_(function () { var s = tab_(name); s.getRange(s.getLastRow() + 1, 1, rows.length, rows[0].length).setValues(rows); return true; });
}
function forget_(key) {
  return locked_(function () { var s = tab_('Learners'), v = s.getDataRange().getValues(); for (var i = v.length - 1; i > 0; i--) if (v[i][1] === key) s.deleteRow(i + 1); return true; });
}
function tell_(subject, lines, reply) {
  try {
    var c = CacheService.getScriptCache(), n = Number(c.get('mail') || 0); if (n >= 30) return;
    c.put('mail', String(n + 1), 21600);
    MailApp.sendEmail({ to: Session.getEffectiveUser().getEmail(), subject: '[Marginova] ' + subject, body: lines.join('\n'), replyTo: reply, name: 'Marginova website' });
  } catch (err) { console.error(err); } // the row is already saved
}

/* ---------- the public leaderboard: university totals only, never a name, an email or a key ---------- */
var LEAST = 3; // a university appears when it has this many learners, so nobody can be picked out
function board_() {
  var c = CacheService.getScriptCache(), hit = c.get('board'); if (hit) return JSON.parse(hit);
  var read = function (n) { return tab_(n).getDataRange().getValues().slice(1); };
  var out = rank_(read('Learners'), read('Activity'), read('Universities'));
  c.put('board', JSON.stringify(out), 900); return out;
}
// "The Univ. of  Madras" and "university of madras" are one university
function uni_(v) {
  return String(v || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/&/g, ' and ').replace(/[.'\u2019]/g, '').replace(/[^\p{L}\p{M}\p{N}]+/gu, ' ').replace(/\b(univ|uni)\b/g, 'university').replace(/^\s*the /, '').trim();
}
function rank_(learners, activity, fixes) {
  var skip = ['', 'none', 'no', 'na', 'n a', 'nil', 'not applicable', 'not studying', 'self', 'university', 'college', 'test'], alias = {}, of = {}, all = {}, seen = {};
  fixes.forEach(function (r) { if (uni_(r[0])) alias[uni_(r[0])] = String(r[1] || '').trim(); }); // an empty second column hides the name
  learners.forEach(function (r) {
    var old = String(r[4] || '').split(' | '), late = !r[7] && old.length >= 3, name = String(late ? old[1] : r[7] || '').trim(), faculty = String(late ? old[2] : r[8] || ''); // sign-ups from before the columns existed
    var id = uni_(name); if (!r[1] || skip.indexOf(id) >= 0 || faculty === 'I am not a student') return;
    if (alias.hasOwnProperty(id)) { name = alias[id]; id = uni_(name); if (!id) return; }
    var u = all[id] = all[id] || { names: {}, people: {}, done: {} }, person = String(r[3] || r[1]).toLowerCase(); // two browsers with one email are one learner
    u.names[name] = (u.names[name] || 0) + 1; u.people[person] = 1; of[r[1]] = [id, person];
  });
  activity.forEach(function (r) { var o = of[r[9]]; if (o && r[1] === 'finish' && String(r[3]).indexOf('lab-') !== 0) all[o[0]].done[o[1] + '|' + r[3]] = 1; });
  return Object.keys(all).map(function (id) {
    var u = all[id], name = Object.keys(u.names).sort(function (a, b) { return u.names[b] - u.names[a] || b.length - a.length; })[0];
    return { name: name.slice(0, 90), learners: Object.keys(u.people).length, finished: Object.keys(u.done).length };
  }).filter(function (u) { return u.learners >= LEAST; }).sort(function (a, b) { return b.finished - a.finished || b.learners - a.learners || (a.name < b.name ? -1 : 1); }).slice(0, 100);
}

/* ---------- the private page ---------- */
function isOwner_() { var a = Session.getActiveUser().getEmail(); return !!a && a === Session.getEffectiveUser().getEmail(); }
function owner_() { if (!isOwner_()) throw new Error('This page is private.'); }

function doGet(e) {
  if (e && e.parameter && e.parameter.show === 'universities') return ContentService.createTextOutput(JSON.stringify({ universities: board_() })).setMimeType(ContentService.MimeType.JSON);
  if (!isOwner_()) return ContentService.createTextOutput('This page is private.');
  return HtmlService.createHtmlOutputFromFile('Admin').setTitle('Marginova admin').addMetaTag('viewport', 'width=device-width,initial-scale=1');
}

function getData(days) {
  owner_();
  var read = function (n) { return tab_(n).getDataRange().getValues().slice(1); };
  tidy_();
  var out = summarise_({ enquiries: read('Enquiries'), learners: read('Learners'), downloads: read('Downloads'), activity: read('Activity') }, Number(days) || 0, Date.now(), Session.getScriptTimeZone());
  out.sheet = SpreadsheetApp.getActiveSpreadsheet().getUrl();
  return JSON.stringify(out);
}

function setStatus(id, status) {
  owner_();
  if (['New', 'Answered'].indexOf(status) < 0) throw new Error('Unknown status.');
  return locked_(function () {
    var s = tab_('Enquiries'), v = s.getDataRange().getValues();
    for (var i = 1; i < v.length; i++) if (v[i][1] === id) { s.getRange(i + 1, 8).setValue(status); return true; }
    throw new Error('This enquiry is no longer in the sheet.');
  });
}

function tidy_() { // rows are in date order, so the old ones are at the top
  locked_(function () {
    var s = tab_('Activity'), n = s.getLastRow() - 1; if (n < 1) return;
    var v = s.getRange(2, 1, n, 1).getValues(), old = 0, limit = Date.now() - KEEP_DAYS * 864e5;
    while (old < n && new Date(v[old][0]).getTime() < limit) old++;
    if (old === n) { s.getRange(2, 1, n, TABS.Activity.length).clearContent(); } else if (old) s.deleteRows(2, old);
  });
}

function summarise_(d, days, now, zone) {
  var ms = function (x) { return new Date(x).getTime(); }, DAY = 864e5;
  var day = function (t) { return Utilities.formatDate(new Date(t), zone, 'yyyy-MM-dd'); };
  var from = days ? now - days * DAY : 0, before = days ? from - days * DAY : 0;
  var part = function (t) { return t >= from ? 'now' : days && t >= before ? 'was' : ''; };
  var tiles = {}, count = function (k, p) { if (!p) return; tiles[k] = tiles[k] || { now: 0, was: 0 }; tiles[k][p]++; };
  ['visits', 'views', 'starts', 'finishes', 'certificates', 'enquiries', 'learners', 'downloads'].forEach(function (k) { tiles[k] = { now: 0, was: 0 }; });
  var courses = {}, pages = {}, sources = {}, devices = {}, zones = {}, series = {}, people = {}, certs = [];
  var up = function (o, k) { k = k || 'Not known'; o[k] = (o[k] || 0) + 1; };
  d.learners.forEach(function (r) { if (!r[1]) return; people[r[1]] = { when: ms(r[0]), name: String(r[2]), email: String(r[3]), course: String(r[4]), news: r[5] === 'Yes', country: String(r[6] || ''), university: String(r[7] || ''), faculty: String(r[8] || ''), stage: String(r[9] || ''), heard: String(r[10] || ''), lessons: 0, started: {}, finished: {}, last: ms(r[0]) }; count('learners', part(ms(r[0]))); });
  d.activity.forEach(function (r) {
    if (!r[0]) return;
    var t = ms(r[0]), p = part(t), what = r[1], id = String(r[3]), who = people[r[9]], name = String(r[4] || r[3]);
    if (who) { who.last = Math.max(who.last, t); if (what === 'lesson') who.lessons++; if (what === 'start') who.started[id] = name; if (what === 'finish') who.finished[id] = name; }
    if (what === 'certificate') certs.push({ when: t, course: name, no: String(r[5]), who: who ? who.name : '' });
    count({ visit: 'visits', view: 'views', start: 'starts', finish: 'finishes', certificate: 'certificates' }[what] || 'lessons', p);
    if (p !== 'now') return;
    if (what === 'visit') { up(sources, String(r[6])); up(devices, r[7]); up(zones, String(r[8])); up(series, day(t)); }
    if (what === 'view') up(pages, String(r[2]));
    if (id) { var c = courses[id] = courses[id] || { name: name, start: 0, lesson: 0, finish: 0, certificate: 0 }; if (what in c && what !== 'name') c[what]++; }
  });
  var enquiries = d.enquiries.filter(function (r) { return r[1]; }).map(function (r) { count('enquiries', part(ms(r[0]))); return { when: ms(r[0]), id: r[1], name: String(r[2]), email: String(r[3]), company: String(r[4]), need: String(r[5]), message: String(r[6]), status: r[7] }; });
  var downloads = d.downloads.filter(function (r) { return r[0]; }).map(function (r) { count('downloads', part(ms(r[0]))); return { when: ms(r[0]), name: String(r[1]), email: String(r[2]), report: String(r[3]), news: r[5] === 'Yes' }; });
  var top = function (o, n) { return Object.keys(o).map(function (k) { return [k, o[k]]; }).sort(function (a, b) { return b[1] - a[1]; }).slice(0, n); };
  var late = function (a, b) { return b.when - a.when; };
  // one bar a day, or a week when the period is long
  var first = days ? from + DAY : Object.keys(series).length ? new Date(Object.keys(series).sort()[0] + 'T12:00:00Z').getTime() : now, step = (now - first) / DAY > 62 ? 7 : 1, bars = [];
  for (var t = now; day(t) >= day(first); t -= step * DAY) { var n = 0; for (var i = 0; i < step; i++) n += series[day(t - i * DAY)] || 0; bars.unshift([day(t - (step - 1) * DAY), n]); }
  return {
    days: days, tiles: tiles, unanswered: enquiries.filter(function (x) { return x.status !== 'Answered'; }).length,
    enquiries: enquiries.sort(late).slice(0, 300), downloads: downloads.sort(late).slice(0, 300), certificates: certs.sort(late).slice(0, 300),
    learners: Object.keys(people).map(function (k) { var x = people[k], list = function (o) { return Object.keys(o).map(function (i) { return o[i]; }); }; x.started = list(x.started); x.finished = list(x.finished); return x; }).sort(function (a, b) { return b.last - a.last; }).slice(0, 500),
    courses: Object.keys(courses).map(function (k) { return courses[k]; }).sort(function (a, b) { return b.start - a.start || b.lesson - a.lesson; }),
    pages: top(pages, 15), sources: top(sources, 10), devices: top(devices, 3), zones: top(zones, 12), bars: bars, weekly: step === 7
  };
}
