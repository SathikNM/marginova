/* Marginova admin. This script lives inside the "Marginova admin data" sheet.
   Two web addresses run the same code:
   - the inbox (access: Anyone): the website posts to it. It can add rows, and it can show the university totals of the public leaderboard the names of the listed ambassadors and the learner stories that are on the website. An ambassador who signed in with an emailed code also gets their own dashboard from it (Ambassadors.gs). A learner who sends their own key gets the number of friends who joined with their link (Friends.gs). It shows nothing else.
   - the admin page (access: Only myself): Google asks for the owner's sign-in before it opens.
   Every function that reads data also checks the signed-in person, so the inbox address cannot show it. */

var TABS = {
  Enquiries: ['When', 'Id', 'Name', 'Email', 'Company', 'Needs', 'Message', 'Status'],
  Learners: ['When', 'Key', 'Name', 'Email', 'First course', 'Wants news', 'Country', 'University', 'Faculty', 'Year or job', 'Heard from', 'Ambassador', 'Friend code'], // the last one: see Friends.gs
  Downloads: ['When', 'Name', 'Email', 'Report', 'File', 'Wants news'],
  Activity: ['When', 'What', 'Page', 'Course', 'Course name', 'Detail', 'Came from', 'Device', 'Time zone', 'Learner key'],
  Emails: ['When', 'Id', 'Email', 'What', 'Course', 'Course name', 'Result'], // every email sent to a learner, and who asked us to stop
  Ambassadors: ['When', 'Id', 'Name', 'Email', 'University', 'Country', 'Status', 'In the sign-up form', 'On the ambassadors page'], // see Ambassadors.gs
  Agreements: ['When', 'Number', 'Ambassador id', 'Signed name', 'Email', 'Version', 'Fingerprint of the text', 'Signature', 'Parent or guardian'],
  Stories: ['When', 'Id', 'Name', 'Email', 'University or company', 'Course', 'Story', 'What came of it', 'Name to show', 'May be used on', 'Status', 'On the website since', 'Learner key'], // see Stories.gs
  Universities: ['Name as typed', 'Show it as (empty hides it)'] // optional: join two spellings on the public leaderboard
};
var KINDS = ['visit', 'view', 'start', 'lesson', 'finish', 'certificate'];
var KEEP_DAYS = 425; // activity older than about 14 months is deleted

/* ---------- the public inbox: adds rows and returns only yes or no, except to a signed-in ambassador ---------- */
function doPost(e) {
  var out = { ok: false };
  try { var d = JSON.parse(String(e.postData.contents).slice(0, 20000)); out = d && /^amb-/.test(d.form) ? ambassador_(d) : d && d.form === 'friends' ? friends_(d) : { ok: receive_(d) }; } catch (err) { console.error(err); }
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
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
  if (d.form === 'leave') { if (!key_(d.key)) return false; dropStories_(key_(d.key)); return leave_(key_(d.key)); }
  if (d.form === 'stop') return room_('s', 60, 1) && stop_(d.id);
  var email = String(d.email || '').trim().slice(0, 150), name = text_(d.name, 100);
  if (!/^[^\s@<>"',;]+@[^\s@<>"',;]+\.[^\s@<>"',;]+$/.test(email) || !(d.form === 'learner' ? room_('l', 200, 1) : room_('m', 20, 1))) return false; // a whole class may sign up at once
  if (d.form === 'story') return story_(d); // Stories.gs
  if (d.form === 'enquiry') {
    if (!name || !text_(d.message, 10)) return false;
    var row = [now, Utilities.getUuid(), name, text_(email, 150), text_(d.company, 120), text_(d.need, 80), text_(d.message, 5000), 'New'];
    add_('Enquiries', [row]);
    tell_('New enquiry from ' + plain_(d.name, 60), ['Name: ' + plain_(d.name, 100), 'Company: ' + plain_(d.company, 120), 'Email: ' + email, 'Needs: ' + plain_(d.need, 80), '', String(d.message).slice(0, 5000), '', 'Press Reply to answer this person.'], email);
    return true;
  }
  if (d.form === 'learner') {
    if (!name || !key_(d.key)) return false;
    var amb = referred_(d.ambassador);
    forget_(key_(d.key));
    add_('Learners', [[now, key_(d.key), name, text_(email, 150), text_(d.first || (d.country ? '' : d.course), 120), d.updates === 'yes' ? 'Yes' : 'No', text_(d.country, 60), text_(d.university, 120), text_(d.faculty, 90), text_(d.stage, 60), text_(d.heard, 60), amb, friendSent_(d.friend)]]);
    tell_('New learner: ' + plain_(d.name, 60), [plain_(d.name, 100) + ' (' + email + ') signed up for the courses.', 'Country: ' + plain_(d.country, 60), 'University: ' + plain_(d.university, 120), 'Faculty: ' + plain_(d.faculty, 90), 'Year or job: ' + (plain_(d.stage, 60) || 'Not given'), 'Heard from: ' + (plain_(d.heard, 60) || 'Not given'), 'Course: ' + plain_(d.first, 120), 'Ambassador: ' + (amb || 'None'), 'Invited by a friend: ' + (friendSent_(d.friend) ? 'Yes' : 'No')], email);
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

/* ---------- emails to learners: a welcome after the sign-up, a reminder when a course stands still, best wishes when it is finished ----------
   A time trigger runs courseEmails every 10 minutes (Triggers > Add trigger). Run emailSamples to send all three to yourself.
   They leave from hello@marginovaai.com: the owner's Gmail has that address under "Send mail as", and the Gmail service in appsscript.json may only send.
   Without that service they leave from the owner's own address, and no welcome is sent.
   Names of courses come from the list below, never from what a browser sent, so nobody can put their own text in our emails. */
var SITE = 'https://marginovaai.com/';
var MAIL = {
  from: 'hello@marginovaai.com',
  anHour: 15,        // the mailbox may send 20 an hour until its first paid renewal (31 January 2027), then 500. Some stay free for the owner
  welcome: 3,        // a sign-up older than this many days gets no welcome
  tries: 3,          // an email that fails is tried again in the next runs, up to this many times
  quiet: [3, 6, 9, 12, 15], // days without a visit before each reminder. A learner who comes back starts again
  gap: 2.8,          // days between two reminders, at least. Just under 3, so a late run does not push the next one back a day
  perCourse: 5,      // reminders for one course, ever
  forgetAfter: 30,   // days without a visit after which we leave the learner alone
  lateWish: 7,       // a finish older than this gets no email
  wishesADay: 3,     // congratulation emails to one address in 24 hours
  hours: [16, 20],   // reminders go out between these hours in Riyadh. Best wishes go out at any hour
  keepBack: 20       // only without the Gmail service: Google then allows 100 emails a day, and this many stay free for the owner's own alerts
};
/* courses:start (written by _build/build.mjs) */
var COURSES = {
  "course-claude-fpa": ["Claude for FP&A",10],
  "foundations": ["FP&A Foundations",5],
  "excel": ["Excel for FP&A",5],
  "budgeting": ["Budgeting That Works",5],
  "variance": ["Variance Analysis",5],
  "forecasting": ["Rolling Forecasts and Scenarios",5],
  "threestatement": ["Three-Statement Modelling",5],
  "cash": ["Cash Flow and Runway",5],
  "saas": ["SaaS Metrics and Unit Economics",5],
  "board": ["Board Reporting",5],
  "ratios": ["Financial Ratios for Decision Making",5],
  "kpi": ["KPI Design: Choose the Numbers That Matter",5],
  "reporting": ["Management Reporting Packs That Get Read",5],
  "headcount": ["Headcount and Payroll Planning",5],
  "revenue": ["Revenue Forecasting: Price, Volume and Mix",5],
  "aiagents": ["AI Agents for Finance: Automate the Monthly Cycle",5],
  "partner": ["Finance Business Partnering: Influence Decisions with Numbers",5],
  "costs": ["Cost Control: Find and Fix Profit Leaks",5],
  "sql": ["SQL for Finance Analysts",5],
  "excelai": ["Excel with AI: Build Reports Faster",5],
  "python": ["Python for FP&A",5],
  "dcf": ["Business Valuation and DCF Modelling",5],
  "capex": ["Capital Budgeting: NPV, IRR and Payback",5],
  "dash": ["Excel Dashboards for Finance",5],
  "fundraise": ["Startup Fundraising Model: From Seed to Series A",5],
  "merger": ["M&A Modelling: Is the Deal Worth It?",5],
  "ecom": ["FP&A for E-commerce and Retail",5],
  "cfokit": ["Fractional CFO Toolkit: Run Many Clients Well",5],
  "interview": ["FP&A Interview Prep: Case Studies and Excel Tests",5],
  "firstweek": ["AI for Finance Beginners: Your First Week",5],
  "prompting": ["Prompt Writing for Finance",5],
  "datasafe": ["Keep Client Data Safe When You Use AI",5],
  "aivariance": ["Variance Commentary with AI",5],
  "aipack": ["Monthly Management Pack with AI",5],
  "aibudget": ["Build a Budget with AI",5],
  "aicash": ["13-Week Cash Forecast with AI",5],
  "aithree": ["Build a Three-Statement Model with AI",5],
  "aiclose": ["Month-End Close with AI",5],
  "copilotxl": ["Copilot in Excel for Finance",5],
  "whichai": ["ChatGPT, Claude, Copilot or Gemini: Which for Which Task",5],
  "aistudent": ["AI for Accounting Students",5],
  "aiboard": ["Board Papers with AI",5],
  "aikpi": ["KPI Analysis and Early Warnings with AI",5],
  "aislides": ["Finance Slides with AI",5],
  "aistory": ["Turn Numbers into a Story with AI",5],
  "aiannual": ["Read Annual Reports with AI",5],
  "aiforecast": ["AI Forecasting: Methods and Limits",5],
  "aiscenario": ["Scenario Planning with AI",5],
  "airevenue": ["Revenue Forecasting with AI",5],
  "aihead": ["Headcount Planning with AI",5],
  "aiaudit": ["Audit a Financial Model with AI",5],
  "aidcf": ["DCF Valuation with AI",5],
  "aidd": ["M&A Due Diligence with AI",5],
  "aicase": ["Investment Cases with AI",5],
  "aipitch": ["Fundraising Model and Pitch Deck with AI",5],
  "aibankrec": ["Bank Reconciliation with AI",5],
  "aiinvoice": ["Invoice Processing with AI",5],
  "ailate": ["Collect Late Payments with AI",5],
  "aiexpense": ["Expense Review and Duplicate Payments with AI",5],
  "ailease": ["Lease and Contract Reading with AI",5],
  "aiifrs": ["IFRS and GAAP Research with AI",5],
  "aigst": ["GST Checks with AI",5],
  "aitally": ["Tally Data Analysis with AI",5],
  "aipbi": ["Power BI with AI",5],
  "aipq": ["Power Query with AI",5],
  "aisql": ["SQL with AI for Finance",5],
  "aipython": ["Python with AI for Finance, No Coding Background",5],
  "aisheets": ["Google Sheets with Gemini for Finance",5],
  "aiflow": ["Automate Finance Work with Power Automate and AI",5],
  "aibot": ["Build a Finance Chatbot on Your Own Documents",5],
  "aiapp": ["Build a Finance App without Code",5],
  "aiinternal": ["Internal Audit with AI",5],
  "aifraud": ["Fraud and Anomaly Detection with AI",5],
  "aipolicy": ["AI Policy and Controls for Finance Teams",5],
  "aicfo": ["AI for CFOs: Where to Start and What to Pay For",5],
  "aiprice": ["Pricing and Margin Decisions with AI",5],
  "aismall": ["AI for Small Business Owners: Know Your Numbers",5],
  "aifcfo": ["AI for Fractional CFOs: Serve More Clients",5],
  "aijob": ["Finance Job Search and Interviews with AI",5],
  "monthly-report": ["Read a monthly report",4,"course-monthly-report.html#steps"],
  "pricing-margin": ["Pricing and margin",5,"course-pricing-margin.html#steps"],
  "variance-analysis": ["Variance analysis",5,"course-variance-analysis.html#steps"],
  "cash-forecasting": ["Cash forecasting",5,"course-cash-forecasting.html#steps"],
  "driver-budget": ["Budgeting from drivers",4,"course-driver-budget.html#steps"],
  "financial-modelling": ["Financial modelling",4,"course-financial-modelling.html#steps"],
  "checking-ai": ["Check what AI tells you",4,"course-checking-ai.html#steps"],
  "strategy-payback": ["Strategy and payback",4,"course-strategy-payback.html#steps"]
};
/* courses:end */

function courseEmails() {
  var lock = LockService.getUserLock(); if (!lock.tryLock(1000)) return; // not the script lock: sending takes time, and the inbox needs that one
  try {
    var read = function (n) { return tab_(n).getDataRange().getValues().slice(1); }, now = new Date();
    var hour = Number(Utilities.formatDate(now, Session.getScriptTimeZone(), 'H')), log = read('Emails'), own = hello_(), cache = CacheService.getScriptCache(), sent = {}, bad = 0;
    log.forEach(function (r) { if (r[1] && now - new Date(r[0]) < 36e5) sent[r[1]] = 1; });
    var room = own ? MAIL.anHour - Object.keys(sent).length : MailApp.getRemainingDailyQuota() - MAIL.keepBack;
    plan_(read('Learners'), read('Activity'), log.filter(function (r) { return r[3] !== 'Ambassador'; }), now.getTime(), hour >= MAIL.hours[0] && hour < MAIL.hours[1]).filter(function (m) {
      return (own || m.what !== 'Welcome') && !cache.get('left:' + m.email.toLowerCase());
    }).slice(0, Math.max(0, room)).forEach(function (m) {
      if (bad > 2) return; // something is wrong with the mailbox: wait for the next run
      var id = Utilities.getUuid(), letter = letter_(m, id);
      // written down first: if the run breaks off, a learner misses one email and never gets it twice
      add_('Emails', m.courses.map(function (c) { return [new Date(), id, text_(m.email, 150), m.what, text_(c.id, 60), text_(c.name, 120), 'Sent']; }));
      try { send_(letter); } catch (err) { bad++; console.error(err); failed_(id); }
    });
  } finally { lock.releaseLock(); }
}

function hello_() { return typeof Gmail !== 'undefined'; }
function send_(x) {
  if (!hello_()) return MailApp.sendEmail({ to: x.to, name: x.name, subject: x.subject, body: x.body, htmlBody: x.htmlBody, attachments: x.file ? [Utilities.newBlob(Utilities.base64Decode(x.file.b64), 'application/pdf', x.file.name)] : [] });
  var b64 = function (t) { return Utilities.base64Encode(t, Utilities.Charset.UTF_8); }, wrap = function (t) { return b64(t).replace(/(.{76})/g, '$1\r\n'); }, cut = 'mnv' + Utilities.getUuid().replace(/-/g, '');
  var part = function (type, t) { return ['--' + cut, 'Content-Type: ' + type + '; charset=UTF-8', 'Content-Transfer-Encoding: base64', '', wrap(t)]; };
  // a long subject is cut into pieces of whole characters, because one encoded word may hold 75 signs
  var subject = (x.subject.match(/[\s\S]{1,14}/gu) || []).map(function (t) { return '=?UTF-8?B?' + b64(t) + '?='; }).join('\r\n ');
  var mime = ['From: ' + x.name + ' <' + MAIL.from + '>', 'To: <' + x.to.replace(/[\r\n<>]/g, '') + '>', 'Subject: ' + subject].concat(x.stop ? ['List-Unsubscribe: <' + x.stop + '>'] : [],
    ['MIME-Version: 1.0'], x.file ? ['Content-Type: multipart/mixed; boundary="' + cut + 'f"', '', '--' + cut + 'f'] : [], ['Content-Type: multipart/alternative; boundary="' + cut + '"', ''], part('text/plain', x.body), part('text/html', x.htmlBody), ['--' + cut + '--', ''],
    x.file ? ['--' + cut + 'f', 'Content-Type: application/pdf; name="' + x.file.name + '"', 'Content-Disposition: attachment; filename="' + x.file.name + '"', 'Content-Transfer-Encoding: base64', '', x.file.b64.replace(/(.{76})/g, '$1\r\n'), '--' + cut + 'f--', ''] : []).join('\r\n');
  Gmail.Users.Messages.send({ raw: Utilities.base64EncodeWebSafe(mime, Utilities.Charset.UTF_8) }, 'me');
}

// Decides who gets what. It only reads, so it can be tested without sending anything.
function plan_(learners, activity, emails, now, remind) {
  var DAY = 864e5, ms = function (x) { return new Date(x).getTime(); }, low = function (x) { return String(x || '').trim().toLowerCase(); };
  var people = {}, byKey = {}, out = [];
  learners.forEach(function (r) { // two browsers with one email are one learner
    var id = low(r[3]); if (!r[1] || !id) return;
    var p = people[id] = people[id] || { email: String(r[3]).trim(), courses: {}, last: 0, stopped: false, wished: {}, wishes: {}, reminders: [], per: {}, joined: 0, first: '', mailed: false, failed: {} };
    p.name = String(r[2] || ''); p.last = Math.max(p.last, ms(r[0])); byKey[r[1]] = p;
    if (ms(r[0]) >= p.joined) { p.joined = ms(r[0]); p.first = String(r[4] || ''); }
  });
  activity.forEach(function (r) {
    var p = byKey[r[9]]; if (!p) return;
    var t = ms(r[0]), id = String(r[3] || ''); p.last = Math.max(p.last, t);
    if (['start', 'lesson', 'finish'].indexOf(r[1]) < 0 || !/^[a-z0-9-]{2,60}$/.test(id) || id.indexOf('lab-') === 0) return;
    var c = p.courses[id] = p.courses[id] || { last: 0, done: {}, finish: 0 };
    c.last = Math.max(c.last, t); if (r[1] === 'lesson') c.done[r[5]] = 1; if (r[1] === 'finish') c.finish = c.finish || t;
  });
  emails.forEach(function (r) {
    var p = people[low(r[2])], t = ms(r[0]); if (!p) return;
    if (r[3] === 'Stopped') { p.stopped = true; return; }
    var k = r[3] + '|' + r[4]; if (r[6] === 'Failed' && (p.failed[k] = (p.failed[k] || 0) + 1) < MAIL.tries) return;
    p.mailed = true;
    if (r[3] === 'Best wishes') { p.wished[r[4]] = 1; if (now - t < DAY) p.wishes[r[1]] = 1; }
    if (r[3] === 'Reminder') { p.reminders.push(t); p.per[r[4]] = (p.per[r[4]] || 0) + 1; }
  });
  var all = Object.keys(people).map(function (k) { return people[k]; }).filter(function (p) { return !p.stopped; });
  all.forEach(function (p) {
    var fresh = Object.keys(p.courses).filter(function (id) { var c = p.courses[id]; return c.finish && now - c.finish <= MAIL.lateWish * DAY && !p.wished[id]; });
    if (fresh.length && Object.keys(p.wishes).length < MAIL.wishesADay) out.push({ what: 'Best wishes', email: p.email, name: p.name, courses: fresh.slice(0, 10).map(course_) });
    else if (!p.mailed && !fresh.length && now - p.joined <= MAIL.welcome * DAY) out.push({ what: 'Welcome', email: p.email, name: p.name, courses: [course_(byName_(p.first))] });
  });
  out.sort(function (a, b) { return (a.what === 'Welcome') - (b.what === 'Welcome'); }); // best wishes first, if there is no room for all
  if (remind) all.forEach(function (p) {
    var since = p.reminders.filter(function (t) { return t > p.last; }).length, quiet = now - p.last, lastOne = Math.max.apply(null, [0].concat(p.reminders));
    if (since >= MAIL.quiet.length || quiet < MAIL.quiet[since] * DAY || quiet > MAIL.forgetAfter * DAY || now - lastOne < MAIL.gap * DAY) return;
    var id = Object.keys(p.courses).filter(function (id) {
      var c = p.courses[id]; return !c.finish && now - c.last <= MAIL.forgetAfter * DAY && (p.per[id] || 0) < MAIL.perCourse && Object.keys(c.done).length < (course_(id).count || 1e9);
    }).sort(function (a, b) { return p.courses[b].last - p.courses[a].last; })[0];
    if (id) out.push({ what: 'Reminder', email: p.email, name: p.name, courses: [course_(id)], done: Object.keys(p.courses[id].done).length });
  });
  return out;
}
function course_(id) {
  var c = COURSES.hasOwnProperty(id) ? COURSES[id] : null; // a course that is newer than this script gets a general text
  return c ? { id: id, name: c[0], count: c[1], url: SITE + (c[2] || id + '.html'), unit: c[2] ? 'step' : 'lesson' } : { id: id, name: '', count: 0, url: SITE + 'courses.html', unit: 'lesson' };
}
function byName_(name) { return Object.keys(COURSES).filter(function (id) { return COURSES[id][0] === name; })[0] || ''; }
function first_(name) { // letters only, so a web address typed as a name never reaches an email
  var w = String(name || '').trim().split(/\s+/).filter(function (x) { return /^[\p{L}\p{M}'\u2019-]{2,30}$/u.test(x); });
  return w.filter(function (x) { return x.length > 2; })[0] || w[0] || '';
}
function letter_(m, id) {
  var hi = first_(m.name), c = m.courses[0], named = m.courses.filter(function (x) { return x.name; }), what = c.name || 'your Marginova course', subject, title, text, button, link, more;
  if (m.what === 'Reminder') {
    var left = c.count ? c.count - m.done : 0, unit = function (n) { return n + ' ' + c.unit + (n === 1 ? '' : 's'); };
    subject = c.name ? 'Your course is waiting: ' + c.name : 'Your Marginova course is waiting';
    title = 'Ready for the next ' + c.unit + '?';
    text = [m.done && left ? 'You have finished ' + m.done + ' of ' + unit(c.count) + ' in ' + what + '. Only ' + unit(left) + ' to go.' : 'You started ' + what + ' and have not finished it yet.',
      'Finish the course to get your free badge and certificate.'];
    button = 'Continue the course'; link = c.url; more = 'Open it in the browser you used before, because your progress is saved there.';
  } else if (m.what === 'Welcome') {
    subject = 'Welcome to Marginova' + (hi ? ', ' + hi : '');
    title = 'Welcome' + (hi ? ', ' + hi : '') + '!';
    text = ['You are signed up, and every course is open to you. They are all free.', 'Take one lesson at a time, and mark each one when you finish it. Finish a whole course to get a free badge and certificate.'].concat(c.name ? ['You chose ' + c.name + '. It is a good place to begin.'] : [], ['Do you have a question? Reply to this email.']);
    button = c.name ? 'Open your course' : 'See the courses'; link = c.url; more = 'Use the same browser each time, because your progress is saved there.';
  } else {
    var several = m.courses.length > 1;
    subject = !several && c.name ? 'Congratulations on finishing ' + c.name : several ? 'Congratulations on finishing ' + m.courses.length + ' courses' : 'Congratulations on finishing your course';
    title = 'Congratulations' + (hi ? ', ' + hi : '') + '!';
    text = [several ? 'You finished ' + m.courses.length + ' courses' + (named.length === m.courses.length ? ': ' + named.map(function (x) { return x.name; }).join(', ') : '') + '. Well done.' : 'You finished ' + what + '. Well done.',
      'We wish you the very best in your studies and your career. Put what you learned to work, and add the certificate to your CV or LinkedIn.'];
    button = several ? 'Get your certificates' : 'Get your certificate'; link = SITE + 'certificate.html' + (several || !c.name ? '' : '?course=' + c.id); more = 'Open it in the browser you used for the course, because your progress is saved there.';
  }
  var stop = SITE + 'emails.html#' + id, hello = m.what === 'Reminder' ? 'Hello' + (hi ? ' ' + hi : '') + ',' : '';
  var why = 'You get this email because this address was used to sign up for the free courses on marginovaai.com.';
  var h = function (x) { return String(x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
  var para = function (x) { return '<p style="margin:0 0 16px">' + h(x) + '</p>'; };
  return {
    to: m.email, name: 'Marginova', subject: subject, stop: stop,
    body: [title, '', hello, hello ? '' : null].filter(function (x) { return x !== null; }).concat(text.join('\n\n'), '', button + ': ' + link, more, '', 'Best wishes,', 'Marginova', '', why, 'Stop course emails: ' + stop).join('\n').replace(/\n{3,}/g, '\n\n'),
    htmlBody: '<div style="background:#eef2fa;padding:24px 12px"><div style="max-width:560px;margin:0 auto;background:#ffffff;border-radius:12px;overflow:hidden;font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.55;color:#1b2540">' +
      '<div style="background:#12398F;border-bottom:4px solid #F0AE1B;padding:18px 28px;color:#ffffff;font-size:20px;font-weight:bold">Marginova</div><div style="padding:28px">' +
      '<h1 style="margin:0 0 16px;font-size:24px;line-height:1.25;color:#12398F">' + h(title) + '</h1>' + (hello ? para(hello) : '') + text.map(para).join('') +
      '<p style="margin:24px 0 12px"><a href="' + h(link) + '" style="display:inline-block;background:#12398F;color:#ffffff;text-decoration:none;font-weight:bold;padding:13px 22px;border-radius:8px">' + h(button) + '</a></p>' +
      '<p style="margin:0 0 24px;font-size:14px;color:#55607a">' + h(more) + '</p><p style="margin:0">Best wishes,<br>Marginova</p></div>' +
      '<div style="padding:16px 28px;background:#f6f8fc;font-size:13px;color:#55607a">' + h(why) + ' <a href="' + h(stop) + '" style="color:#12398F">Stop course emails</a></div></div></div>'
  };
}
function failed_(id) {
  locked_(function () { var s = tab_('Emails'), v = s.getDataRange().getValues(); for (var i = 1; i < v.length; i++) if (v[i][1] === id) s.getRange(i + 1, 7).setValue('Failed'); });
}
// The link in each email carries that email's own id, so it can stop emails to that address and do nothing else.
function stop_(id) {
  if (!/^[0-9a-f-]{36}$/.test(String(id || ''))) return false;
  var v = tab_('Emails').getDataRange().getValues().slice(1), hit = v.filter(function (r) { return r[1] === id; })[0]; if (!hit) return false;
  if (v.some(function (r) { return r[3] === 'Stopped' && String(r[2]).toLowerCase() === String(hit[2]).toLowerCase(); })) return true;
  return add_('Emails', [[new Date(), '', text_(hit[2], 150), 'Stopped', '', '', '']]);
}
// "Delete my details" also clears the emails we sent to that address, unless another browser still uses it. A request to stop stays.
function leave_(key) {
  var low = function (x) { return String(x || '').toLowerCase(); }, rows = tab_('Learners').getDataRange().getValues().slice(1), me = rows.filter(function (r) { return r[1] === key; })[0];
  forget_(key); if (!me || rows.some(function (r) { return r[1] !== key && low(r[3]) === low(me[3]); })) return true;
  CacheService.getScriptCache().put('left:' + low(me[3]), '1', 21600); // no emails to this address for 6 hours, so nobody can flood it by joining and leaving
  return locked_(function () { var s = tab_('Emails'), v = s.getDataRange().getValues(); for (var i = v.length - 1; i > 0; i--) if (low(v[i][2]) === low(me[3]) && v[i][3] !== 'Stopped') s.deleteRow(i + 1); return true; });
}
function emailSamples() { // to the owner only
  var to = Session.getEffectiveUser().getEmail(), c = [course_('foundations')];
  [{ what: 'Welcome', email: to, name: 'Sathik', courses: c }, { what: 'Reminder', email: to, name: 'Sathik', courses: c, done: 2 }, { what: 'Best wishes', email: to, name: 'Sathik', courses: c }].forEach(function (m) {
    var x = letter_(m, 'sample'); x.subject = '[Sample] ' + x.subject; send_(x);
  });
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
  if (e && e.parameter && e.parameter.show === 'ambassadors') return ContentService.createTextOutput(JSON.stringify({ ambassadors: ambassadorList_() })).setMimeType(ContentService.MimeType.JSON);
  if (e && e.parameter && e.parameter.show === 'stories') return ContentService.createTextOutput(JSON.stringify({ stories: storyList_() })).setMimeType(ContentService.MimeType.JSON);
  if (!isOwner_()) return ContentService.createTextOutput('This page is private.');
  return HtmlService.createHtmlOutputFromFile('Admin').setTitle('Marginova admin').addMetaTag('viewport', 'width=device-width,initial-scale=1');
}

function getData(days) {
  owner_();
  var read = function (n) { return tab_(n).getDataRange().getValues().slice(1); };
  tidy_();
  var learners = read('Learners'), activity = read('Activity');
  var out = summarise_({ enquiries: read('Enquiries'), learners: learners, downloads: read('Downloads'), activity: activity }, Number(days) || 0, Date.now(), Session.getScriptTimeZone());
  out.ambassadors = ambassadors_(learners, activity); friendNames_(named_(out.learners), learners);
  out.stories = stories_(learners, activity);
  out.sheet = SpreadsheetApp.getActiveSpreadsheet().getUrl();
  return JSON.stringify(out);
}

function getLearners() { // every learner, for the Excel file. The page itself shows the newest 500
  owner_();
  var read = function (n) { return tab_(n).getDataRange().getValues().slice(1); };
  var all = read('Learners');
  return JSON.stringify(friendNames_(named_(summarise_({ enquiries: [], learners: all, downloads: [], activity: read('Activity') }, 0, Date.now(), Session.getScriptTimeZone(), 1e6).learners), all));
}
function named_(list) { var n = {}; people_().forEach(function (p) { n[p.id] = p.name; }); list.forEach(function (x) { x.ambassador = n[x.ambassador] || x.ambassador; }); return list; } // the sheet keeps the ambassador's id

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

function summarise_(d, days, now, zone, most) {
  var ms = function (x) { return new Date(x).getTime(); }, DAY = 864e5;
  var day = function (t) { return Utilities.formatDate(new Date(t), zone, 'yyyy-MM-dd'); };
  var from = days ? now - days * DAY : 0, before = days ? from - days * DAY : 0;
  var part = function (t) { return t >= from ? 'now' : days && t >= before ? 'was' : ''; };
  var tiles = {}, count = function (k, p) { if (!p) return; tiles[k] = tiles[k] || { now: 0, was: 0 }; tiles[k][p]++; };
  ['visits', 'views', 'starts', 'finishes', 'certificates', 'enquiries', 'learners', 'downloads'].forEach(function (k) { tiles[k] = { now: 0, was: 0 }; });
  var courses = {}, pages = {}, sources = {}, devices = {}, zones = {}, series = {}, people = {}, certs = [];
  var up = function (o, k) { k = k || 'Not known'; o[k] = (o[k] || 0) + 1; };
  d.learners.forEach(function (r) { if (!r[1]) return; people[r[1]] = { when: ms(r[0]), name: String(r[2]), email: String(r[3]), course: String(r[4]), news: r[5] === 'Yes', country: String(r[6] || ''), university: String(r[7] || ''), faculty: String(r[8] || ''), stage: String(r[9] || ''), heard: String(r[10] || ''), ambassador: String(r[11] || ''), friend: String(r[12] || ''), lessons: 0, courses: {}, last: ms(r[0]) }; count('learners', part(ms(r[0]))); });
  d.activity.forEach(function (r) {
    if (!r[0]) return;
    var t = ms(r[0]), p = part(t), what = r[1], id = String(r[3]), who = people[r[9]], name = String(r[4] || r[3]);
    if (who) { who.last = Math.max(who.last, t); if (what === 'lesson') who.lessons++; if (id && ['start', 'lesson', 'finish'].indexOf(what) >= 0) {
      var k = who.courses[id] = who.courses[id] || { name: course_(id).name || name, of: course_(id).count, start: 0, finish: 0, last: 0, done: {} };
      k.last = Math.max(k.last, t); if (what === 'finish') k.finish = k.finish ? Math.min(k.finish, t) : t; else k.start = k.start ? Math.min(k.start, t) : t; // the first start and the first finish
      if (what === 'lesson') k.done[r[5]] = 1;
    } }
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
    learners: Object.keys(people).map(function (k) { var x = people[k]; x.courses = Object.keys(x.courses).map(function (i) { var c = x.courses[i]; c.done = Object.keys(c.done).length; return c; }).sort(function (a, b) { return b.last - a.last; }); return x; }).sort(function (a, b) { return b.last - a.last; }).slice(0, most || 500),
    courses: Object.keys(courses).map(function (k) { return courses[k]; }).sort(function (a, b) { return b.start - a.start || b.lesson - a.lesson; }),
    pages: top(pages, 15), sources: top(sources, 10), devices: top(devices, 3), zones: top(zones, 12), bars: bars, weekly: step === 7
  };
}
