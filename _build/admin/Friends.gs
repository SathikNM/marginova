/* Invite a friend: every learner has a link that ends in ?friend= and a code. The page is invite.html, and assets/js/invite.js is the other side.
   This file sits next to Code.gs in the same script and uses its helpers and those of Ambassadors.gs.
   The code is made from the learner's key and cannot be turned back into it, because the key can delete the learner's details.
   The Learners tab keeps the code of the friend who invited each person, in its column "Friend code". */

var FRIENDS = { badge: 3 }; // friends who must join before the badge opens. invite.mjs says the same number on the page

function friendCode_(key) { return sha_(key).slice(0, 12); } // invite.js makes the same code in the browser
function friendSent_(v) { return /^[0-9a-f]{12}$/.test(String(v || '')) ? "'" + v : ''; } // what the sign-up form sent. The ' keeps a code of numbers only as text

// A learner asks with their own key and gets one number back: never who joined.
function friends_(d) {
  var key = key_(d.key); if (!key || !room_('f', 120, 1)) return { ok: false, why: 'busy' };
  var rows = rows_('Learners'), me = rows.filter(function (r) { return r[1] === key; })[0]; if (!me) return { ok: false, why: 'unknown' };
  return { ok: true, joined: friendsJoined_(rows, key, me[3]), badge: FRIENDS.badge };
}
// One email counts once, and only if its first sign-up came from this link. So old learners in a new browser do not count, and nobody can invite themselves.
function friendsJoined_(rows, key, email) {
  var code = friendCode_(key), seen = {}, n = 0; seen[low_(email)] = 1;
  rows.forEach(function (r) { var e = low_(r[3]); if (!r[1] || !e || seen[e]) return; seen[e] = 1; if (String(r[12] || '') === code) n++; });
  return n;
}
// For the admin page: the name of the learner who invited each person, instead of the code.
function friendNames_(list, rows) {
  if (!list.some(function (x) { return x.friend; })) return list;
  var names = {}; rows.forEach(function (r) { if (r[1]) names[friendCode_(r[1])] = String(r[2]); });
  list.forEach(function (x) { if (x.friend) x.friend = names[x.friend] || 'A learner who left'; }); return list;
}
