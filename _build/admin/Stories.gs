/* Learner stories. A learner sends one from stories.html, the owner puts it on the website or not in the admin page (Admin.html, Stories tab),
   and the home page and stories.html read the ones that are on the website. Nothing appears without the learner's consent and the owner's click.
   The words are never changed here: a story appears as it was sent, or not at all. The sheet's columns are in TABS (Code.gs). */
var STORY = { least: 40, most: 600, result: 200, shown: 60 };

function story_(d) { // from receive_ in Code.gs, which has already checked the email
  var name = plain_(d.name, 100), words = plain_(d.story, STORY.most, true);
  if (!name || words.length < STORY.least || d.agree !== 'yes' || d.adult !== 'yes') return false; // no consent, no story
  var c = COURSES.hasOwnProperty(d.course) ? d.course : '', email = String(d.email).trim().slice(0, 150);
  add_('Stories', [[new Date(), Utilities.getUuid(), text_(name, 100), text_(email, 150), text_(d.place, 120), text_(c, 60), text_(words, STORY.most), text_(plain_(d.result, STORY.result), STORY.result), d.show === 'short' ? 'Short' : 'Full', d.social === 'yes' ? 'Website and social media' : 'Website', 'New', '', key_(d.key)]]);
  tell_('New learner story from ' + plain_(name, 60), ['Name: ' + name, 'Email: ' + email, 'University or company: ' + plain_(d.place, 120), 'Course: ' + (c ? course_(c).name : 'Not given'), '', words, '', 'What came of it: ' + (plain_(d.result, STORY.result) || 'Not given'), '', 'It is not on the website yet. Open the Stories tab of your admin page to put it there.'], email);
  return true;
}

function storyOf_(r) {
  return { when: new Date(r[0]).getTime(), id: String(r[1]), name: String(r[2]), email: String(r[3]), place: String(r[4]), course: String(r[5]), story: String(r[6]), result: String(r[7]), shown: r[8] === 'Full' ? String(r[2]) : short_(r[2]), may: String(r[9]), status: String(r[10]), live: r[11] ? new Date(r[11]).getTime() : 0, key: String(r[12] || '') };
}

// What anyone may see: only stories that are on the website, and never an email, a key or a name the learner asked us to shorten.
function storyList_() {
  var c = CacheService.getScriptCache(), hit = c.get('stories'); if (hit) return JSON.parse(hit);
  var out = rows_('Stories').filter(function (r) { return r[1]; }).map(storyOf_).filter(function (s) { return s.status === 'On the website'; }).sort(function (a, b) { return b.live - a.live; }).slice(0, STORY.shown).map(function (s) {
    var k = course_(s.course); return { name: s.shown, place: s.place, course: k.name, url: k.name ? k.url.replace(SITE, '') : '', story: s.story, result: s.result };
  });
  try { c.put('stories', JSON.stringify(out), 900); } catch (err) { console.error(err); } // too long for the cache: read from the sheet each time
  return out;
}

// For the admin page, with what the writer has done on the site, so the owner can judge whether the person is a real learner.
function stories_(learners, activity) {
  var mail = {}, done = {};
  learners.forEach(function (r) { if (r[1]) mail[r[1]] = low_(r[3]); });
  activity.forEach(function (r) { var e = mail[r[9]]; if (e && r[1] === 'finish') (done[e] = done[e] || {})[r[3]] = 1; });
  return rows_('Stories').filter(function (r) { return r[1]; }).map(storyOf_).sort(function (a, b) { return b.when - a.when; }).slice(0, 300).map(function (s) {
    var e = low_(s.email), f = done[e] || {};
    s.learner = Object.keys(mail).some(function (k) { return mail[k] === e; }); s.finished = Object.keys(f).length; s.didIt = !!f[s.course]; s.course = course_(s.course).name; delete s.key; return s;
  });
}

function setStory(id, what) { // the buttons in the Stories tab
  owner_(); if (['On the website', 'Hidden', 'Delete'].indexOf(what) < 0) throw new Error('Unknown change.');
  locked_(function () {
    var s = tab_('Stories'), v = s.getDataRange().getValues();
    for (var i = 1; i < v.length; i++) if (v[i][1] === id) {
      if (what === 'Delete') s.deleteRow(i + 1); else s.getRange(i + 1, 11, 1, 2).setValues([[what, what === 'Hidden' ? '' : new Date()]]);
      return;
    }
    throw new Error('This story is no longer in the sheet.');
  });
  CacheService.getScriptCache().remove('stories'); return true;
}

function dropStories_(key) { // "Delete my details" on a course page
  locked_(function () { var s = tab_('Stories'), v = s.getDataRange().getValues(); for (var i = v.length - 1; i > 0; i--) if (v[i][12] === key) s.deleteRow(i + 1); });
  CacheService.getScriptCache().remove('stories');
}
