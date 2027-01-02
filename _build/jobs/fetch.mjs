// Gets open finance jobs and internships from the Himalayas API and writes assets/data/jobs.json, which jobs.html shows.
// .github/workflows/jobs.yml runs it every day. Run it by hand: node _build/jobs/fetch.mjs
// Their terms (https://himalayas.app/terms#api): keep applicationLink unchanged, name Himalayas with a link, show the jobs only on
// our own site, no JobPosting structured data, and remove closed jobs. The whole list is made again on each run, so closed jobs leave.
import { mkdirSync, writeFileSync } from 'node:fs';
const out = new URL('../../assets/data/jobs.json', import.meta.url);
const wait = ms => new Promise(r => setTimeout(r, ms));
const words = ['finance', 'financial analyst', 'fp&a', 'accountant', 'accounting', 'finance manager', 'internal audit', 'accounts payable', 'accounts receivable', 'bookkeeper', 'payroll', 'treasury', 'tax', 'credit analyst', 'investment analyst', 'financial controller'];
// [filter, pages to read for each word]. Internships and first jobs come first, because most visitors are students.
const passes = [['employment_type=Intern', 4], ['seniority=Entry-level', 4], ['seniority=Mid-level', 2], ['seniority=Senior,Manager', 1]];
const MOST = 400, PER_COUNTRY = 40, LEAST = 40, MAX_AGE = 60 * 86400;
// the title must say finance, because the source also files sales and insurance jobs under finance
const isFinance = /financ|fp&a|account(ant|ing|s (payable|receivable))|\baudit|bookkeep|payroll|treasur|\btax\b|\bcredit (analyst|risk|control)|investment|controller|controlling|budget|billing analyst|\bcfo\b|actuar|\bequity (research|analyst)|contador|contab|finanz|buchhalt|comptab/i;
const notFinance = /account (executive|manager|director)|software|engineer|developer|designer|sales|recruit|attorney|lawyer|nurse|insurance agent|financial advis|marketing|quality control|document control|security audit|asesor financiero|tarjeta de cr/i;

async function get(url) {
  for (let n = 0; n < 6; n++) {
    const r = await fetch(url, { headers: { accept: 'application/json' }, signal: AbortSignal.timeout(30000) }).catch(e => ({ status: String(e), headers: new Headers() }));
    if (r.ok) return r.json();
    if (r.status >= 400 && r.status < 500 && r.status !== 429) throw new Error(`${r.status} for ${url}`);
    await wait(1000 * Math.min(120, Number(r.headers.get('retry-after')) || 10 * 2 ** n));
  }
  throw new Error('No answer from ' + url);
}

const old = t => [...t.matchAll(/\b(?:spring|summer|fall|autumn|winter) (20\d\d)/gi)].some(m => +m[1] < new Date().getFullYear()); // last year's internship, still listed
const now = Date.now() / 1000, found = new Map();
const level = s => ['Entry-level', 'Mid-level', 'Senior', 'Manager', 'Director', 'Executive'].find(x => (s || []).includes(x)) || '';
const text = s => String(s || '').replace(/\s+/g, ' ').trim();
for (const [filter, pages] of passes) for (const q of words) for (let page = 1; page <= pages; page++) {
  const { jobs = [] } = await get(`https://himalayas.app/jobs/api/search?q=${encodeURIComponent(q)}&${encodeURI(filter)}&sort=recent&ai_training=hide&page=${page}`);
  await wait(1200);
  if (!jobs.length) break;
  for (const j of jobs) {
    const title = text(j.title);
    if (found.has(j.guid) || !(j.parentCategories || []).includes('Finance') || !isFinance.test(title) || notFinance.test(title) || old(title)) continue;
    if (!/^https:\/\/himalayas\.app\//.test(j.applicationLink || '') || !(j.expiryDate > now + 86400) || j.pubDate < now - MAX_AGE) continue;
    const intern = j.employmentType === 'Intern' || /\bintern(ship)?\b/i.test(title);
    found.set(j.guid, {
      title, company: text(j.companyName), link: j.applicationLink, type: intern ? 'Internship' : text(j.employmentType), level: intern ? '' : level(j.seniority),
      places: (j.locationRestrictions || []).map(x => text(x.name || x)).filter(Boolean).sort(), updated: j.pubDate, closes: j.expiryDate,
      ...(j.minSalary > 0 && j.currency && ((j.salaryPeriod || 'annual') !== 'annual' || j.minSalary > 3000) ? { pay: [j.minSalary, j.maxSalary || j.minSalary, j.currency, j.salaryPeriod || 'annual'] } : {})
    });
  }
}
// internships, then first jobs, then the rest; no country may fill the list
const rank = j => j.type === 'Internship' ? 0 : j.level === 'Entry-level' ? 1 : j.level === 'Mid-level' ? 2 : 3;
const count = {}, seen = new Set(), jobs = [];
for (const j of [...found.values()].sort((a, b) => rank(a) - rank(b) || b.updated - a.updated)) {
  const same = [j.title, j.company, j.places[0]].join('|').toLowerCase(), home = j.places.length === 1 ? j.places[0] : '';
  if (seen.has(same) || jobs.length >= MOST || (home && (count[home] || 0) >= PER_COUNTRY)) continue;
  seen.add(same); if (home) count[home] = (count[home] || 0) + 1; jobs.push(j);
}
console.log(`${found.size} found, ${jobs.length} kept, ${jobs.filter(j => !rank(j)).length} internships, ${new Set(jobs.flatMap(j => j.places)).size} countries`);
if (jobs.length < LEAST) throw new Error(`Only ${jobs.length} jobs came back, so the old list stays. Check the API at https://himalayas.app/api`);
jobs.sort((a, b) => b.updated - a.updated);
mkdirSync(new URL('./', out), { recursive: true });
writeFileSync(out, JSON.stringify({ source: 'https://himalayas.app/', made: new Date().toISOString(), jobs }).replace(/\},\{/g, '},\n{') + '\n');
