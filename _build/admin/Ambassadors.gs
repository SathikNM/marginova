/* Student ambassadors: approval, sign-in with an emailed code, the agreement with its electronic signature, and the signed PDF.
   This file sits next to Code.gs in the same script and uses its helpers.
   The public can read one thing: the names and universities of ambassadors who agreed to be listed (ambassadorList_).
   Everything else needs a session, which needs a code sent to the ambassador's own email address, or the owner's sign-in (the functions without a _ at the end). */

var AMB = {
  page: 'ambassador-dashboard.html',
  codeMinutes: 10, tries: 5, codesAnHour: 4,
  sessionDays: 30,
  mailbox: 19 // the mailbox allows 20 emails an hour until 31 January 2027, and course emails use up to 15 of them (MAIL.anHour)
};

/* ---------- the agreement ----------
   Never change a version that somebody has signed: their PDF is made from it. Add '2', then set AGREEMENT to '2', and every ambassador is asked to sign again. */
var AGREEMENT = '1';
var AGREEMENTS = {
  '1': {
    title: 'Student Ambassador Agreement',
    intro: 'This agreement is between Marginova (marginovaai.com) and you, the student ambassador who signs it.',
    parts: [
      ['The role', ['You represent Marginova at your university and help other students learn finance for free.', 'This is a volunteer role. It is unpaid, it is not a job or an internship, and it does not promise one later.', 'Plan for about two hours a month. Your studies come first.']],
      ['What you do', ['- Share Marginova with your class and your finance club.', '- Help classmates sign up and choose a first course.', '- Run one study hour a month, online or on campus.', '- Tell us what students at your university need.']],
      ['What you get', ['- The student ambassador badge.', '- Your own link and dashboard, which show the students you brought.', '- Your name and university on our ambassadors page, if you agree.', '- Real experience to talk about in an interview.']],
      ['How you represent us', ['- Tell the truth about the courses. Our certificates show that a course was completed. They are not an accredited qualification.', '- Do not promise anyone a job, pay or a place.', '- Never ask students for money in the name of Marginova.', '- Do not send unwanted messages, and follow the rules of your university.', '- Do not sign or agree to anything for Marginova.']],
      ['Student details', ['Your dashboard shows the first name of each student you brought, the first letter of their last name, the day they signed up, and how many courses they started and finished.', 'Use this only to help them learn. Do not copy it, post it or share it with anyone. Tell us at once if somebody else has seen it.']],
      ['Your details', ['We keep your name, email, university, country and this signed agreement in a private Google Sheet, which only the owner of Marginova can open.', 'While you are an ambassador, your name and university appear in our course sign-up form, so that students can choose you. They appear on our ambassadors page only if you tick that box when you sign.', 'You can ask us to take your name down at any time.']],
      ['Name, logo and badge', ['You may use our name, logo and badge to talk about Marginova while you are an ambassador. Do not change them or use them for anything else.', 'After you stop, you may still say that you were an ambassador, with the correct dates.']],
      ['Ending', ['Either side can end this agreement at any time, for any reason, with an email. Ours is hello@marginovaai.com.', 'Your dashboard then closes and your name leaves the sign-up form. We keep the signed agreement as a record.']],
      ['Age and signature', ['You are 18 or older, or your parent or guardian has agreed and you give their name below.', 'When you type your name and press "Sign the agreement", that is your signature. You and Marginova each receive the same PDF.']]
    ]
  }
};
function agreementText_(v) { var a = AGREEMENTS[v]; return [a.title, a.intro].concat(a.parts.map(function (p, i) { return (i + 1) + '. ' + p[0] + '\n' + p[1].join('\n'); })).join('\n\n'); }

/* ---------- small helpers ---------- */
function rows_(name) { return tab_(name).getDataRange().getValues().slice(1); }
function low_(v) { return String(v || '').trim().toLowerCase(); }
function sha_(v) { return Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, String(v), Utilities.Charset.UTF_8).map(function (b) { return ('0' + (b & 255).toString(16)).slice(-2); }).join(''); }
function person_(r) { return { since: new Date(r[0]).getTime(), id: String(r[1]), name: String(r[2]), email: String(r[3]).trim(), university: String(r[4]), country: String(r[5]), active: r[6] === 'Active', listed: r[7] === 'Yes', page: r[8] === 'Yes' }; }
function people_() { return rows_('Ambassadors').filter(function (r) { return r[1]; }).map(person_); }
function findAmbassador_(id) { return people_().filter(function (p) { return p.id === id; })[0] || null; }
function signed_(id, version) { // the newest signature, for any version or for one
  return rows_('Agreements').filter(function (r) { return r[2] === id && (!version || String(r[5]) === version); }).map(function (r) {
    return { when: new Date(r[0]).getTime(), no: String(r[1]), id: String(r[2]), name: String(r[3]), email: String(r[4]), version: String(r[5]), print: String(r[6]), sign: String(r[7] || ''), parent: String(r[8] || '') };
  }).pop() || null;
}
function setCells_(id, values) { // values: { column number: value }
  locked_(function () {
    var s = tab_('Ambassadors'), v = s.getDataRange().getValues();
    for (var i = 1; i < v.length; i++) if (v[i][1] === id) { Object.keys(values).forEach(function (c) { s.getRange(i + 1, Number(c)).setValue(values[c]); }); return; }
    throw new Error('This ambassador is no longer in the sheet.');
  });
  CacheService.getScriptCache().remove('ambassadors');
}

/* ---------- what everyone can read: the choice in the sign-up form and the names on the ambassadors page ---------- */
function ambassadorList_() {
  var c = CacheService.getScriptCache(), hit = c.get('ambassadors'); if (hit) return JSON.parse(hit);
  var out = people_().filter(function (p) { return p.active && p.listed; }).map(function (p) { var o = { id: p.id, name: p.name, university: p.university }; if (p.page) o.page = 1; return o; }).sort(function (a, b) { return a.name < b.name ? -1 : 1; });
  c.put('ambassadors', JSON.stringify(out), 600); return out;
}
// what the sign-up form sent: the id of an ambassador, or nothing
function referred_(id) { id = String(id || ''); if (!/^[a-z0-9-]{3,40}$/.test(id)) return ''; var p = findAmbassador_(id); return p && p.active ? id : ''; }

/* ---------- emails to ambassadors ---------- */
function mailAmbassador_(to, what, subject, title, text, button, link, file) {
  var used = {}; rows_('Emails').forEach(function (r) { if (r[1] && Date.now() - new Date(r[0]) < 36e5) used[r[1]] = 1; });
  if (Object.keys(used).length >= AMB.mailbox) return false;
  var h = function (x) { return String(x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }, id = Utilities.getUuid();
  var why = 'You get this email because this address belongs to a Marginova student ambassador.';
  add_('Emails', [[new Date(), id, text_(to, 150), 'Ambassador', text_(what, 60), '', 'Sent']]);
  try {
    send_({
      to: to, name: 'Marginova', subject: subject, file: file,
      body: [title, ''].concat(text.join('\n\n'), link ? ['', button + ': ' + link] : [], '', 'Best wishes,', 'Marginova', '', why).join('\n'),
      htmlBody: '<div style="background:#eef2fa;padding:24px 12px"><div style="max-width:560px;margin:0 auto;background:#ffffff;border-radius:12px;overflow:hidden;font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.55;color:#1b2540">' +
        '<div style="background:#12398F;border-bottom:4px solid #F0AE1B;padding:18px 28px;color:#ffffff;font-size:20px;font-weight:bold">Marginova</div><div style="padding:28px">' +
        '<h1 style="margin:0 0 16px;font-size:24px;line-height:1.25;color:#12398F">' + h(title) + '</h1>' + text.map(function (x) { return '<p style="margin:0 0 16px">' + h(x) + '</p>'; }).join('') +
        (link ? '<p style="margin:24px 0"><a href="' + h(link) + '" style="display:inline-block;background:#12398F;color:#ffffff;text-decoration:none;font-weight:bold;padding:13px 22px;border-radius:8px">' + h(button) + '</a></p>' : '') +
        '<p style="margin:0">Best wishes,<br>Marginova</p></div><div style="padding:16px 28px;background:#f6f8fc;font-size:13px;color:#55607a">' + h(why) + '</div></div></div>'
    });
    return true;
  } catch (err) { console.error(err); failed_(id); return false; }
}

/* ---------- the dashboard: every request comes through here (doPost) ---------- */
function ambassador_(d) {
  if (!room_('b', 90, 1)) return { ok: false, why: 'busy' };
  if (d.form === 'amb-code') return sendCode_(low_(d.email));
  if (d.form === 'amb-in') return signIn_(low_(d.email), String(d.code || '').replace(/\D/g, ''));
  var me = session_(d.token); if (!me) return { ok: false, why: 'signin' };
  if (d.form === 'amb-me') return { ok: true, data: dashboard_(me) };
  if (d.form === 'amb-sign') return sign_(me, d);
  if (d.form === 'amb-pdf') { var s = signed_(me.id); return s ? { ok: true, file: pdfName_(s), pdf: Utilities.base64Encode(agreementPdf_(me, s)) } : { ok: false, why: 'unsigned' }; }
  if (d.form === 'amb-out') { PropertiesService.getScriptProperties().deleteProperty('amb:' + sha_(d.token)); return { ok: true }; }
  return { ok: false };
}
function byEmail_(email) { return people_().filter(function (p) { return p.active && low_(p.email) === email; })[0] || null; }
// The answer is the same for an address we do not know, so nobody can test who is an ambassador.
function sendCode_(email) {
  var p = byEmail_(email); if (!p) return { ok: true };
  var c = CacheService.getScriptCache(), code = ('00000' + parseInt(Utilities.getUuid().slice(0, 8), 16) % 1e6).slice(-6);
  var free = locked_(function () {
    var n = Number(c.get('codes:' + p.id) || 0); if (n >= AMB.codesAnHour) return false;
    c.put('codes:' + p.id, String(n + 1), 3600); c.put('code:' + p.id, sha_(p.id + code) + '|0', AMB.codeMinutes * 60); return true;
  });
  if (!free) return { ok: true }; // the codes already sent still say what to do
  var sent = mailAmbassador_(p.email, 'Sign-in code', code + ' is your Marginova code', 'Your sign-in code is ' + code, ['Type it on the page where you asked for it. It works for ' + AMB.codeMinutes + ' minutes.', 'Did you not ask for a code? Then you can ignore this email. Do not give the code to anyone. We never ask for it.']);
  return sent ? { ok: true } : { ok: false, why: 'busy' };
}
function signIn_(email, code) {
  var p = byEmail_(email), c = CacheService.getScriptCache(), no = { ok: false, why: 'code' }; if (!p || code.length !== 6) return no;
  var good = locked_(function () {
    var k = 'code:' + p.id, saved = String(c.get(k) || '').split('|'); if (saved.length !== 2) return false;
    if (saved[0] === sha_(p.id + code)) { c.remove(k); return true; }
    if (Number(saved[1]) + 1 >= AMB.tries) c.remove(k); else c.put(k, saved[0] + '|' + (Number(saved[1]) + 1), AMB.codeMinutes * 60);
    return false;
  });
  if (!good) return no;
  var token = (Utilities.getUuid() + Utilities.getUuid()).replace(/-/g, ''), store = PropertiesService.getScriptProperties(), all = store.getProperties();
  Object.keys(all).forEach(function (k) { if (k.indexOf('amb:') === 0 && Number(all[k].split('|')[1]) < Date.now()) store.deleteProperty(k); });
  store.setProperty('amb:' + sha_(token), p.id + '|' + (Date.now() + AMB.sessionDays * 864e5)); // only the fingerprint of the token is kept
  return { ok: true, token: token, data: dashboard_(p) };
}
function session_(token) {
  if (!/^[0-9a-f]{64}$/.test(String(token || ''))) return null;
  var v = String(PropertiesService.getScriptProperties().getProperty('amb:' + sha_(token)) || '').split('|'); if (v.length !== 2 || Number(v[1]) < Date.now()) return null;
  var p = findAmbassador_(v[0]); return p && p.active ? p : null;
}
function dashboard_(p) {
  var s = signed_(p.id, AGREEMENT), a = AGREEMENTS[AGREEMENT], out = { name: p.name, university: p.university, country: p.country, since: p.since, listed: p.listed, link: SITE + 'courses.html?amb=' + p.id, agreement: { version: AGREEMENT, title: a.title, intro: a.intro, parts: a.parts }, signed: s && { when: s.when, name: s.name, no: s.no, sign: s.sign } };
  if (s) { var r = referrals_(p, rows_('Learners'), rows_('Activity')); out.students = r.students; out.visits = r.visits; } // student details open only after the privacy rules are signed
  return out;
}
// First name, first letter of the last name, and counts. Never an email, a university or a key.
function referrals_(p, learners, activity) {
  var people = {}, of = {}, visits = 0, list = [], ms = function (x) { return new Date(x).getTime(); };
  learners.forEach(function (r) { var e = low_(r[3]); if (r[1] && e && e !== low_(p.email) && String(r[11] || '') === p.id) { var x = people[e] = people[e] || { name: short_(r[2]), when: ms(r[0]), s: {}, f: {} }; x.when = Math.min(x.when, ms(r[0])); } });
  learners.forEach(function (r) { var x = people[low_(r[3])]; if (x && r[1]) of[r[1]] = x; }); // the same student in a second browser
  activity.forEach(function (r) {
    if (r[1] === 'visit' && r[6] === 'amb-' + p.id) visits++;
    var x = of[r[9]]; if (!x) return;
    if (['start', 'lesson', 'finish'].indexOf(r[1]) < 0 || !r[3] || String(r[3]).indexOf('lab-') === 0) return;
    x.s[r[3]] = 1; if (r[1] === 'finish') x.f[r[3]] = 1;
  });
  Object.keys(people).forEach(function (e) { var x = people[e]; list.push({ name: x.name, when: x.when, started: Object.keys(x.s).length, finished: Object.keys(x.f).length }); });
  return { visits: visits, students: list.sort(function (a, b) { return b.when - a.when; }) };
}
function short_(name) {
  var w = String(name || '').trim().split(/\s+/), first = first_(name) || 'Student', last = w[w.length - 1].replace(/[^\p{L}]/gu, '');
  return first + (w.length > 1 && last && w[w.length - 1] !== first ? ' ' + Array.from(last)[0].toUpperCase() + '.' : '');
}

/* ---------- signing ---------- */
function sign_(me, d) {
  var name = plain_(d.name, 80).replace(/\s+/g, ' '), parent = plain_(d.parent, 80).replace(/\s+/g, ' '), sign = String(d.sign || ''), latin = /^[A-Za-z\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u00ff][A-Za-z\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u00ff .'\u2019-]{2,79}$/;
  if (d.version !== AGREEMENT) return { ok: false, why: 'version' }; // the text changed while the page was open
  if (!latin.test(name) || d.agree !== 'yes') return { ok: false, why: 'name' };
  if (d.under === 'yes' ? !latin.test(parent) : d.adult !== 'yes') return { ok: false, why: 'age' };
  if (sign && !(sign.length <= 12000 && /^\d{1,3},\d{1,3}([ ;]\d{1,3},\d{1,3})*$/.test(sign))) return { ok: false, why: 'sign' };
  var now = new Date(), no = 'MA-' + Utilities.formatDate(now, 'Asia/Riyadh', 'yyyyMMdd') + '-' + Utilities.getUuid().slice(0, 6).toUpperCase();
  var fresh = locked_(function () {
    var s = tab_('Agreements'); if (s.getDataRange().getValues().some(function (r) { return r[2] === me.id && String(r[5]) === AGREEMENT; })) return false;
    s.getRange(s.getLastRow() + 1, 1, 1, TABS.Agreements.length).setValues([[now, no, me.id, text_(name, 80), text_(me.email, 150), "'" + AGREEMENT, sha_(agreementText_(AGREEMENT)), sign ? "'" + sign : '', d.under === 'yes' ? text_(parent, 80) : '']]); return true;
  });
  if (fresh) {
    setCells_(me.id, { 8: 'Yes', 9: d.page === 'yes' ? 'Yes' : 'No' }); // the agreement says that the name joins the sign-up form
    try { // the signature is saved, so a problem with the email must not lose it
      var got = signed_(me.id);
      mailAmbassador_(me.email, 'Signed agreement', 'Your signed Marginova agreement', 'Your agreement is signed', ['Thank you, ' + (first_(name) || name) + '. Your signed agreement is attached. You can also open it in your dashboard at any time.', 'Students can now choose your name when they sign up. Share your own link to make it easier for them.'], 'Open your dashboard', SITE + AMB.page, { name: pdfName_(got), b64: Utilities.base64Encode(agreementPdf_(me, got)) });
    } catch (err) { console.error(err); }
    tell_(plain_(name, 60) + ' signed the ambassador agreement', [plain_(name, 80) + ' (' + me.email + ') signed the student ambassador agreement, number ' + no + '.', 'Their name is now in the course sign-up form.', 'The PDF is in your admin page, under Ambassadors.'], me.email);
  }
  return { ok: true, data: dashboard_(findAmbassador_(me.id)) };
}

/* ---------- the owner's side (the admin page) ---------- */
function ambassadors_(learners, activity) { // for the admin page
  return people_().map(function (p) { var r = referrals_(p, learners, activity), s = signed_(p.id); p.signed = s ? s.when : 0; p.current = !!s && s.version === AGREEMENT; p.students = r.students.length; p.finished = r.students.reduce(function (n, x) { return n + x.finished; }, 0); p.visits = r.visits; return p; }).sort(function (a, b) { return b.since - a.since; });
}
function approveEnquiry(id) { // the Approve button on an application
  owner_();
  var r = rows_('Enquiries').filter(function (x) { return x[1] === id; })[0]; if (!r || r[5] !== 'Student ambassador') throw new Error('This application is no longer in the sheet.');
  var country = /^Country: (.+)$/m.exec(String(r[6])), show = /^May show my name and university: Yes$/m.test(String(r[6]));
  var out = welcome_(String(r[2]), String(r[3]), String(r[4]), country ? country[1] : '', show); setStatus(id, 'Answered'); return out;
}
function addAmbassador(d) { owner_(); return welcome_(d.name, d.email, d.university, d.country, false); } // someone who was approved by email
function welcome_(name, email, university, country, show) {
  name = plain_(name, 100).replace(/\s+/g, ' '); email = String(email || '').trim();
  if (!name || !plain_(university, 120) || !/^[^\s@<>"',;]+@[^\s@<>"',;]+\.[^\s@<>"',;]+$/.test(email)) throw new Error('Fill in the name, a correct email address and the university.');
  var id = (first_(name).toLowerCase().normalize('NFD').replace(/[^a-z]/g, '').slice(0, 20) || 'student') + '-' + Utilities.getUuid().slice(0, 4);
  locked_(function () {
    var s = tab_('Ambassadors'), v = s.getDataRange().getValues().slice(1);
    if (v.some(function (r) { return r[1] && low_(r[3]) === low_(email); })) throw new Error('This email address already belongs to an ambassador.');
    if (v.some(function (r) { return r[1] === id; })) throw new Error('Please try once more.');
    s.getRange(s.getLastRow() + 1, 1, 1, TABS.Ambassadors.length).setValues([[new Date(), id, text_(name, 100), text_(email, 150), text_(university, 120), text_(country, 60), 'Active', show ? 'Yes' : 'No', 'No']]);
  });
  CacheService.getScriptCache().remove('ambassadors');
  return JSON.stringify({ id: id, mailed: invite_(findAmbassador_(id)) });
}
function invite_(p) {
  return mailAmbassador_(p.email, 'Welcome', 'Your Marginova ambassador dashboard is open', 'Welcome, ' + (first_(p.name) || p.name) + '!', ['You are a Marginova student ambassador for ' + p.university + ', and your own dashboard is open.', 'Sign in with this email address. We send you a code each time, so there is no password. Then read the agreement and sign it on the page.', 'After that you see your own link, the students who chose you, and your signed agreement as a PDF.'], 'Open your dashboard', SITE + AMB.page);
}
function inviteAmbassador(id) { owner_(); var p = findAmbassador_(id); if (!p || !p.active) throw new Error('This ambassador is not active.'); if (!invite_(p)) throw new Error('The email did not go out. Try again in an hour.'); return true; }
function setAmbassador(id, what, on) {
  owner_(); var cell = { active: [7, 'Active', 'Ended'], listed: [8, 'Yes', 'No'], page: [9, 'Yes', 'No'] }[what]; if (!cell) throw new Error('Unknown change.');
  var v = {}; v[cell[0]] = on ? cell[1] : cell[2]; setCells_(id, v); return true;
}
function ambassadorPdf(id) { owner_(); var p = findAmbassador_(id), s = p && signed_(id); if (!s) throw new Error('There is no signed agreement.'); return JSON.stringify({ file: pdfName_(s), pdf: Utilities.base64Encode(agreementPdf_(p, s)) }); }

/* ---------- the PDF: written by hand, so the same signature always gives the same file ---------- */
function pdfName_(s) { return 'marginova-ambassador-agreement-' + s.no + '.pdf'; }
function agreementPdf_(p, s) {
  var a = AGREEMENTS[s.version]; if (!a || sha_(agreementText_(s.version)) !== s.print) throw new Error('The text of agreement version ' + s.version + ' was changed after it was signed.');
  var when = function (t) { return Utilities.formatDate(new Date(t), 'Asia/Riyadh', 'd MMMM yyyy'); }, day = when(s.when), time = Utilities.formatDate(new Date(s.when), 'Asia/Riyadh', 'HH:mm');
  return pdf_(a, { no: s.no, version: s.version, name: s.name, email: s.email, university: p.university, country: p.country, parent: s.parent, sign: s.sign, when: day + ' at ' + time + ' (Riyadh time)', day: day, approved: when(p.since), print: s.print });
}
// The owner's signature, the same one as on the certificates (assets/img/certificate-sign.png), as outlines on a grid of 9000 by 3710.
// Sathik asked for it here. It is printed only on the agreement of an ambassador whom the owner approved.
var OWNER_SIGN = '3286,3511 3260,3509 3236,3498 3226,3489 3212,3467 3204,3422 3211,3376 3228,3321 3255,3258 3298,3175 3385,3028 3504,2841 4056,2007 4364,1523 4612,1105 5132,191 5126,190 5087,222 4951,356 4768,551 4303,1058 4132,1229 4055,1296 4032,1308 4003,1312 3991,1306 3984,1295 3985,1283 3993,1275 4019,1272 4042,1258 4071,1234 4152,1153 4842,403 5150,81 5180,57 5204,45 5218,41 5249,44 5271,58 5287,78 5297,122 5294,155 5284,199 5255,278 5233,328 5166,459 4748,1193 4513,1588 4219,2050 3674,2873 3520,3115 3364,3369 3368,3372 3378,3367 3436,3317 3508,3245 3601,3140 3728,2979 4001,2604 4098,2485 4160,2421 4199,2388 4243,2360 4283,2345 4314,2341 4330,2341 4373,2352 4397,2364 4436,2397 4473,2450 4499,2514 4510,2575 4510,2659 4497,2736 4472,2819 4441,2895 4379,3021 4386,3020 4434,2979 4737,2706 4885,2584 4941,2550 4968,2541 4999,2537 5028,2543 5040,2549 5060,2565 5082,2598 5095,2639 5106,2789 5117,2850 5133,2888 5147,2910 5173,2939 5202,2963 5235,2984 5283,3008 5336,3027 5407,3046 5482,3061 5561,3072 5679,3080 5769,3080 5887,3072 6028,3051 6161,3022 6354,2963 6510,2903 6685,2826 6867,2738 7357,2490 7567,2394 7813,2298 8037,2233 8156,2209 8267,2194 8385,2186 8475,2186 8593,2194 8733,2216 8889,2258 8943,2276 8957,2286 8836,2253 8732,2231 8622,2215 8486,2207 8348,2211 8251,2221 8143,2239 8011,2270 7820,2331 7716,2371 7590,2425 7383,2524 7040,2703 6752,2847 6566,2931 6464,2973 6291,3034 6165,3070 6017,3102 5858,3123 5773,3128 5683,3128 5581,3122 5469,3108 5335,3081 5250,3057 5185,3032 5149,3014 5106,2986 5068,2952 5043,2922 5017,2876 4999,2822 4992,2775 4990,2633 4984,2621 4971,2617 4957,2619 4918,2635 4873,2662 4771,2740 4486,2995 4268,3209 4235,3230 4206,3235 4180,3225 4162,3207 4156,3195 4152,3164 4156,3133 4191,3042 4268,2885 4324,2761 4365,2640 4378,2563 4375,2497 4367,2468 4356,2444 4339,2424 4316,2412 4301,2409 4271,2413 4233,2430 4202,2452 4155,2495 4103,2552 3985,2704 3735,3048 3647,3158 3538,3283 3361,3466 3320,3497 3286,3511;934,3667 869,3668 733,3660 622,3645 476,3612 380,3581 304,3549 234,3511 161,3458 124,3423 78,3361 51,3298 42,3253 40,3203 46,3155 57,3112 89,3035 122,2978 143,2946 160,2927 168,2927 169,2936 121,3014 87,3088 68,3159 64,3191 65,3242 74,3287 95,3338 116,3371 158,3419 197,3452 263,3494 350,3534 416,3557 517,3583 578,3594 708,3608 813,3610 882,3607 995,3594 1144,3563 1268,3525 1385,3480 1472,3441 1687,3332 1790,3273 1912,3197 2060,3093 2170,3005 2227,2954 2343,2836 2424,2737 2490,2641 2536,2561 2582,2463 2625,2344 2653,2228 2666,2133 2669,2010 2665,1960 2649,1868 2633,1812 2594,1707 2496,1499 2458,1411 2423,1302 2411,1242 2405,1176 2409,1072 2422,995 2446,911 2476,833 2538,715 2603,618 2701,500 2811,394 2850,361 2933,300 3045,232 3118,196 3181,170 3274,137 3360,115 3436,101 3567,88 3674,89 3771,100 3831,112 3887,128 3939,148 3975,166 4008,187 4048,219 4090,267 4116,313 4133,368 4139,434 4133,500 4127,530 4096,625 4048,721 4040,731 4031,734 4026,726 4078,583 4095,492 4097,441 4091,392 4073,338 4039,282 4003,246 3982,231 3923,200 3826,171 3779,164 3711,160 3607,164 3544,172 3468,187 3357,219 3266,255 3182,297 3125,330 3029,396 2931,478 2833,578 2784,637 2738,699 2675,798 2632,881 2600,957 2574,1039 2561,1098 2555,1146 2552,1213 2557,1280 2569,1340 2590,1409 2620,1487 2712,1683 2765,1810 2794,1907 2806,1967 2817,2065 2818,2136 2814,2205 2801,2299 2788,2359 2759,2456 2729,2533 2682,2631 2649,2688 2599,2764 2520,2865 2443,2949 2360,3029 2212,3151 2139,3204 2031,3276 1919,3344 1780,3421 1660,3481 1548,3531 1430,3575 1291,3616 1173,3642 1063,3658 934,3667';
// Helvetica, widths of the characters 32 to 255
var WIDE = {
  n: [278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,278,278,584,584,584,556,1015,667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611,278,278,278,469,556,333,556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500,334,260,334,584,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,278,333,556,556,556,556,260,556,333,737,370,556,584,0,737,552,400,549,333,333,333,576,537,333,333,333,365,556,834,834,834,611,667,667,667,667,667,667,1000,722,667,667,667,667,278,278,278,278,722,722,778,778,778,778,778,584,778,722,722,722,722,667,667,611,556,556,556,556,556,556,889,500,556,556,556,556,278,278,278,278,556,556,556,556,556,556,556,549,611,556,556,556,556,500,556,500],
  b: [278,333,474,556,556,889,722,238,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,333,333,584,584,584,611,975,722,722,722,722,667,611,778,722,278,556,722,611,833,722,778,667,778,722,667,611,722,667,944,667,667,611,333,278,333,584,556,333,556,611,556,611,556,333,611,611,278,278,556,278,889,611,611,611,611,389,556,333,611,556,778,556,556,500,389,280,389,584,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,278,333,556,556,556,556,280,556,333,737,370,556,584,0,737,552,400,549,333,333,333,576,556,333,333,333,365,556,834,834,834,611,722,722,722,722,722,722,1000,722,667,667,667,667,278,278,278,278,722,722,778,778,778,778,778,584,778,722,722,722,722,667,667,611,556,556,556,556,556,556,889,556,556,556,556,556,278,278,278,278,611,611,611,611,611,611,611,549,611,611,611,611,611,556,611,556]
};
function pdf_(a, s) {
  var odd = { '\u2018': 145, '\u2019': 146, '\u201c': 147, '\u201d': 148, '\u2022': 149, '\u2013': 150, '\u2014': 151 }, oddWide = { 145: [222, 278], 146: [222, 278], 147: [333, 500], 148: [333, 500], 149: [350, 350], 150: [556, 556], 151: [1000, 1000] };
  var codes = function (t) { return Array.from(String(t)).map(function (c) { var n = c.charCodeAt(0); return odd[c] || (n >= 32 && n < 127 || n > 159 && n < 256 ? n : 63); }); };
  var width = function (t, f, size) { return codes(t).reduce(function (w, n) { return w + (oddWide[n] ? oddWide[n][f === 'b' ? 1 : 0] : WIDE[f][n - 32]); }, 0) * size / 1000; };
  var lit = function (t) { return '(' + codes(t).map(function (n) { return n === 40 || n === 41 || n === 92 ? '\\' + String.fromCharCode(n) : n < 127 ? String.fromCharCode(n) : '\\' + n.toString(8); }).join('') + ')'; };
  var NIGHT = '.071 .224 .561', GOLD = '.941 .682 .106', INK = '.055 .106 .239', SOFT = '.275 .322 .478', PALE = '.965 .976 1', LINE = '.863 .894 .965';
  var pages = [], out, y, L = 56, R = 539, r2 = function (n) { return Math.round(n * 100) / 100; };
  var put = function (t, x, at, f, size, colour) { out.push('BT /' + { n: 'F1', b: 'F2', i: 'F3' }[f] + ' ' + size + ' Tf ' + colour + ' rg ' + r2(x) + ' ' + r2(at) + ' Td ' + lit(t) + ' Tj ET'); };
  var box = function (x, at, w, h, colour) { out.push(colour + ' rg ' + [x, at, w, h].map(r2).join(' ') + ' re f'); };
  var wrap = function (t, f, size, w) {
    var rows = [], row = '';
    String(t).split(' ').forEach(function (x) {
      while (width(x, f, size) > w) { var k = x.length - 1; while (k > 1 && width(x.slice(0, k), f, size) > w) k--; if (row) { rows.push(row); row = ''; } rows.push(x.slice(0, k)); x = x.slice(k); } // one very long word
      var next = row ? row + ' ' + x : x; if (row && width(next, f, size) > w) { rows.push(row); row = x; } else row = next;
    });
    return rows.concat(row);
  };
  var mark = function (x, at, k) { // the logo, on a 200 grid
    [[NIGHT, 'M10 36L48 36L48 180L10 180ZM152 6L190 6L190 180L152 180Z'], ['.31 .49 .878', 'M54 36L97 88L97 146L54 94Z'], [GOLD, 'M103 88L146 6L146 82L103 146Z']].forEach(function (p) {
      out.push(p[0] + ' rg ' + p[1].replace(/([ML])(\d+) (\d+)/g, function (_, c, a, b) { return r2(x + a * k) + ' ' + r2(at - b * k) + (c === 'M' ? ' m ' : ' l '); }).replace(/Z/g, 'h ') + 'f');
    });
  };
  var open = function (first) {
    out = []; pages.push(out);
    box(0, 836, 595, 6, NIGHT); box(0, 833, 595, 3, GOLD);
    if (first) { mark(L - 2, 808, .2); put('Marginova', L + 46, 778, 'b', 20, NIGHT); put(s.no, R - width(s.no, 'n', 9), 782, 'n', 9, SOFT); y = 734; } else y = 796;
  };
  var need = function (h) { if (y - h < 66) open(false); };
  var text = function (t, x, f, size, lead, colour, w) { wrap(t, f, size, w || R - x).forEach(function (row) { need(lead); y -= lead; put(row, x, y, f, size, colour); }); };
  open(true);
  text(a.title, L, 'b', 24, 28, NIGHT); y -= 6; text(a.intro, L, 'n', 10.5, 15, SOFT); y -= 8;
  a.parts.forEach(function (p, i) {
    need(54); y -= 8; text((i + 1) + '. ' + p[0], L, 'b', 12, 17, NIGHT); y -= 1;
    p[1].forEach(function (t) {
      var dot = t.indexOf('- ') === 0, x = dot ? L + 13 : L; if (dot) { need(14.5); put('\u2022', L + 2, y - 14.5, 'n', 10, GOLD); }
      text(dot ? t.slice(2) : t, x, 'n', 10, 14.5, INK); y -= 2.5;
    });
  });
  /* the signatures stay together on one page */
  var H = 226; need(H + 36); y -= 38; var top = y, half = 232, X2 = R - half;
  put('Signatures', L, top, 'b', 14, NIGHT); top -= 14;
  [L, X2].forEach(function (x) { box(x, top - 190, half, 190, PALE); box(x, top, half, 1.5, NIGHT); });
  put('The student ambassador', L + 12, top - 20, 'b', 10, NIGHT); put('For Marginova', X2 + 12, top - 20, 'b', 10, NIGHT);
  if (s.sign) {
    out.push('q ' + NIGHT + ' RG 1.6 w 1 J 1 j');
    s.sign.split(';').forEach(function (k) { var pts = k.split(' ').map(function (q) { q = q.split(','); return r2(L + 16 + q[0] / 600 * 198) + ' ' + r2(top - 28 - q[1] / 200 * 66); }); out.push(pts[0] + ' m ' + (pts.length > 1 ? pts.slice(1) : pts).map(function (q) { return q + ' l'; }).join(' ') + ' S'); });
    out.push('Q');
  } else put(s.name, L + 16, top - 76, 'i', Math.min(26, 26 * 190 / Math.max(190, width(s.name, 'n', 26))), NIGHT);
  out.push('.086 .133 .31 rg ' + OWNER_SIGN.split(';').map(function (k) { return k.split(' ').map(function (q, i) { q = q.split(','); return r2(X2 + 16 + q[0] * .0172) + ' ' + r2(top - 29 - q[1] * .0172) + (i ? ' l' : ' m'); }).join(' ') + ' h'; }).join(' ') + ' f');
  [L, X2].forEach(function (x) { box(x + 12, top - 98, half - 24, .7, SOFT); });
  var facts = function (x, list) { var at = top - 113; list.forEach(function (t, i) { wrap(t, i ? 'n' : 'b', i ? 8.8 : 10.5, half - 24).slice(0, 2).forEach(function (row) { put(row, x + 12, at, i ? 'n' : 'b', i ? 8.8 : 10.5, i ? SOFT : INK); at -= i ? 12 : 14; }); }); };
  facts(L, [s.name, [s.university, s.country].filter(Boolean).join(', '), s.email, 'Signed ' + s.when].concat(s.parent ? ['Parent or guardian who agreed: ' + s.parent] : []));
  facts(X2, ['CEO of Marginova', 'Approved this ambassador on ' + s.approved, 'hello@marginovaai.com']);
  y = top - 206; text('Signed electronically on marginovaai.com, after signing in with a code sent to ' + s.email + '. Agreement version ' + s.version + '. Fingerprint of the text (SHA-256): ' + s.print, L, 'n', 7.5, 10, SOFT);
  pages.forEach(function (p, i) { out = p; box(L, 44, R - L, .7, LINE); put('Marginova Student Ambassador Agreement, ' + s.no, L, 31, 'n', 8, SOFT); var n = 'Page ' + (i + 1) + ' of ' + pages.length; put(n, R - width(n, 'n', 8), 31, 'n', 8, SOFT); });

  var file = '%PDF-1.4\n', at = [], obj = function (t) { at.push(file.length); file += at.length + ' 0 obj\n' + t + '\nendobj\n'; }, font = function (n) { return '<< /Type /Font /Subtype /Type1 /BaseFont /' + n + ' /Encoding /WinAnsiEncoding >>'; };
  obj('<< /Type /Catalog /Pages 2 0 R /Lang (en) >>');
  obj('<< /Type /Pages /Count ' + pages.length + ' /Kids [' + pages.map(function (_, i) { return (7 + i * 2) + ' 0 R'; }).join(' ') + '] >>');
  obj(font('Helvetica')); obj(font('Helvetica-Bold')); obj(font('Times-Italic'));
  obj('<< /Title ' + lit(a.title + ' ' + s.no) + ' /Author (Marginova) >>');
  pages.forEach(function (p, i) {
    var body = p.join('\n');
    obj('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R >> >> /Contents ' + (8 + i * 2) + ' 0 R >>');
    obj('<< /Length ' + body.length + ' >>\nstream\n' + body + '\nendstream');
  });
  var start = file.length;
  return file + 'xref\n0 ' + (at.length + 1) + '\n0000000000 65535 f \n' + at.map(function (n) { return ('000000000' + n).slice(-10) + ' 00000 n \n'; }).join('') + 'trailer\n<< /Size ' + (at.length + 1) + ' /Root 1 0 R /Info 6 0 R >>\nstartxref\n' + start + '\n%%EOF\n';
}
