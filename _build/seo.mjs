// What search engines and AI assistants read: titles, descriptions, structured data, the sitemap and llms.txt.
// build.mjs calls seo() once. To change how a page appears in Google, edit `head` below, then run the build.
// Everything here must also be true on the page itself. Do not add ratings, prices or clients that the site does not show.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { packHead, packs, packFile } from './packs/pages.mjs';

// [title, description] for pages where the words people search differ from the heading. Titles stay under about 60 characters.
const head = {
  ...packHead,
  'index.html': ['Marginova: Free AI and FP&A Courses, Part-Time Analysts', 'AI Finance for all. Marginova offers {courses} free FP&A and AI finance courses with certificates, {agents} free finance tools, and part-time analysts for companies.'],
  'courses.html': ['Free FP&A and Finance Courses with Certificates | Marginova', '{courses} free online finance courses with certificates: FP&A, Excel, budgeting, forecasting, financial modelling, Power BI and AI for finance.'],
  'ai-pro.html': ['Free AI for Finance Courses, in Three Levels | Marginova', 'Learn AI for finance free: {ai} courses on ChatGPT, Claude, Copilot and Gemini for FP&A and accounting, plus {agents} finance tools and ready prompts.'],
  'course-claude-fpa.html': ['Claude for FP&A: Free Course with 10 Lessons | Marginova', 'Free Claude for FP&A course: ten recorded lessons on variance analysis, forecasting, model audits, SaaS metrics, cash and board reporting, with working files.'],
  'services.html': ['FP&A and Finance Services for Companies | Marginova', 'Outsourced FP&A support: a part-time analyst on a monthly retainer, or a short-term project with one agreed fee. Reporting, budgets, models and cash.'],
  'part-time-analyst.html': ['Part-Time Finance Analyst, Outsourced FP&A | Marginova', 'Hire a part-time finance analyst on a monthly retainer. Management reports, forecasts, cash flow and board packs for one agreed fee.'],
  'short-projects.html': ['Short-Term Finance Projects, Fixed Scope | Marginova', 'Fixed-scope finance projects in three to seven working days: financial model review, new budget, pricing check or a plan for starting with AI.'],
  'service-management-reporting.html': ['Management Reporting Services | Marginova', 'Monthly management reports that open with the result, explain what moved profit and end with what to decide. Every month, or as one project.'],
  'service-budgeting-forecasting.html': ['Budgeting and Forecasting Services | Marginova', 'Budgeting and forecasting support: an annual budget built from real drivers, then a rolling forecast that keeps it honest.'],
  'service-financial-modelling.html': ['Financial Modelling Services | Marginova', 'Three-statement financial models and scenarios for funding, pricing, expansion and investment decisions, with formulas you can follow and change.'],
  'service-cash-flow-planning.html': ['Cash Flow Planning and 13-Week Forecasts | Marginova', 'Cash flow planning support: a 13-week cash forecast that shows the tight week early enough to act on it, kept up to date with you.'],
  'service-variance-analysis.html': ['Variance and KPI Analysis Services | Marginova', 'Budget vs actual variance analysis, profit bridges and a short set of KPIs that explain why results moved and who can act.'],
  'service-board-investor-reporting.html': ['Board Pack and Investor Reporting Services | Marginova', 'Board packs and investor reports that a board, a bank or an investor can read in ten minutes and trust.'],
  'service-ai-finance.html': ['AI Agents for Finance Teams: Setup Service | Marginova', 'AI agents that draft, match and flag inside your finance process, tested on closed months, with a person who approves every result.'],
  'service-pricing-profitability.html': ['Pricing and Profitability Analysis Services | Marginova', 'Find out which products, customers and discounts make money, and what to change first. Pricing and profitability analysis by Marginova.'],
  'service-strategic-planning.html': ['Strategic and Growth Planning Services | Marginova', 'Turn a growth goal into a plan with numbers, milestones and a price for each choice. Strategic planning support by Marginova.'],
  'ai.html': ['AI Agents for Finance: Close, Cash, Commentary | Marginova'],
  'agents.html': ['{agents} Free Online Finance Tools and Agents | Marginova', '{agents} free finance tools in your browser: break-even, 13-week cash forecast, price volume mix, bank matching, budgets, ratios and more. No account.'],
  'tools.html': ['Free Finance Calculators: Margin, Break-Even | Marginova', 'Four free finance calculators: price and margin, profit bridge, cash runway and break-even. They run in your browser and store nothing.'],
  'checkup.html': ['Free Profit Check-Up for Your Business | Marginova'],
  'reports.html': ['Free Excel Finance Templates and Sample Reports | Marginova', 'Free Excel templates and sample reports: management report, budget, 13-week cash forecast, three-statement model, price volume mix and board pack.'],
  'sample-board-pack.html': ['Board Pack Example with KPIs and Variance | Marginova', 'A full board pack example to read online: KPIs, budget variance, cash, bank limits, forecast, 2027 budget, risks and decisions. PDF and Excel too.'],
  'board-pack-maker.html': ['Free Board Pack Maker: Excel to PDF Report | Marginova', 'Free board pack generator. Type your numbers or upload Excel and get KPIs, budget variance, cash, forecast, risks and decisions as a PDF. No account.'],
  'sample-report.html': ['Management Report Example with Commentary | Marginova'],
  'ai-prompts.html': ['AI Prompts for Finance and FP&A, Free to Copy | Marginova', 'Free AI prompts for finance: variance commentary, forecasts, board questions, payment reminders and learning finance. Copy, paste and check.'],
  'ai-check.html': ['AI Readiness Check for Finance Teams | Marginova'],
  'glossary.html': ['Finance Glossary: {terms} Terms in Plain Words | Marginova', '{terms} finance and FP&A terms explained in plain words, with formulas and worked numbers: EBITDA, gross margin, NRR, runway, working capital and more.'],
  'checklists.html': ['Month-End Close and Finance Checklists | Marginova', 'Free finance checklists for month-end close, tight cash, budget season, board packs and meetings with lenders or investors.'],
  'insights.html': ['100 FP&A and Finance Articles with Examples | Marginova'],
  'videos.html': ['Short Finance Videos: Margin, Cash, Profit | Marginova'],
  'resources.html': ['Free Finance Resources and Templates | Marginova', 'Free finance resources: articles, videos, checklists, calculators, a glossary, Excel templates and a company challenge for students.'],
  'projects.html': ['FP&A Practice Projects with Excel Files | Marginova', '{projects} free finance practice projects in Excel. Each has step-by-step guidance, a working file and a completed file, from month end to DCF valuation.'],
  'labs.html': ['Hands-On Excel and AI Finance Labs, Free | Marginova'],
  'paths.html': ['FP&A Learning Paths: Student to CFO | Marginova', 'Free finance learning paths in order: student or graduate, FP&A analyst, finance manager or CFO, and founder or business owner.'],
  'cohorts.html': ['Live Finance and FP&A Cohorts, 4 Weeks | Marginova'],
  'live-class.html': ['Free Monthly Live Finance Class | Marginova', 'Join a free one-hour live finance class each month. We solve one FP&A case together in Excel, with time for your questions.'],
  'competitions.html': ['Finance Case Competitions for Students | Marginova'],
  'challenge.html': ['Business Simulation Game for Students, Free | Marginova', 'A free business simulation for finance students: set price, stock, sales team and credit terms for four quarters, and watch profit and cash.'],
  'training.html': ['Finance and AI Training for Teams | Marginova', 'Finance and AI training for company teams, built around the reports your team already uses. Variance analysis, forecasting, modelling and safe AI.'],
  'certificate.html': ['Free Finance Course Certificate and Badge | Marginova', 'Finish a free Marginova finance course, type your name and download your certificate and badge. It shows completion and is not an accredited qualification.'],
  'about.html': ['About Marginova (Marginova AI): AI Finance for All', 'Marginova, also called Marginova AI, is an online finance company with free finance courses and tools, part-time analysts and short projects for companies.'],
  'how-we-work.html': ['How We Work: Your First 90 Days | Marginova'],
  'contact.html': ['Contact Marginova: Finance Help and Courses', 'Contact Marginova about a part-time finance analyst, a short project, team training, sample reports or free finance courses.'],
  'privacy.html': ['Privacy Policy | Marginova', 'What the Marginova website does and does not collect when you take a course, use a tool or download a report.'],
  'stories.html': ['Student Success Stories in Finance | Marginova'],
  'quiz.html': ['Finance Career Path Quiz: Which Course First? | Marginova', 'Answer five questions and get the right free FP&A and finance courses in the right order, for students, analysts, managers and business owners.'],
  'weekly.html': ['Weekly Finance Challenge for Students, Free | Marginova', 'One short Excel or FP&A problem each week. Check your number at once, then send your explanation for a place on the winners page.'],
  'leaderboard.html': ['University Finance Leaderboard | Marginova', 'See which universities have the most learners and finished finance courses on Marginova, and help yours climb.'],
  'job-kit.html': ['Finance CV Template and Interview Questions | Marginova', 'Free finance job kit: a one-page CV template in Word, FP&A interview questions with answers, and your certificates on LinkedIn.'],
  'interview-prep.html': ['FP&A Interview Questions and Answers, Free | Marginova', 'FP&A interview questions with model answers, by topic and level. Practise with a clock, then take a free 45-minute Excel test and get your score.'],
  'excel-test.html': ['Excel Test for Finance Interviews, Free Practice | Marginova', 'A free 45-minute Excel test for FP&A and analyst interviews: a messy sales list, ten questions, your score with hints, and the full answer file.'],
  'jobs.html': ['Remote Finance Jobs and Internships | Marginova', 'Open remote finance jobs and internships in many countries, updated every day: analyst, accounting, audit, tax and FP&A. Filter by country, type and level.'],
  'ambassadors.html': ['Student Ambassador Programme for Finance | Marginova', 'Become the Marginova student ambassador at your university: share free finance courses, help classmates and earn a special badge.'],
  'invite.html': ['Invite a Friend to Free Finance Courses | Marginova', 'Share your own link to free finance courses on Marginova and earn the Community Builder badge when three friends join.'],
  'winners.html': ['Student Finance Competition Winners | Marginova'],
  'article-sales-up-profit-flat.html': ['Why Profit Stays Flat When Sales Beat Budget | Marginova', 'A worked price, volume and cost variance example. Split one month into volume, discounts and supplier costs, and see why profit stayed flat.'],
  'article-markup-vs-margin.html': ['Markup vs Margin: the Difference, with Examples | Marginova', 'Markup vs margin explained with a worked example. The same 25% gives two different prices, and on 10,000 units the gap is 66,667.'],
  'article-13-week-cash.html': ['How to Build a 13-Week Cash Flow Forecast | Marginova', 'How to build a 13-week cash flow forecast in simple steps: work from invoices and payment dates, not from the profit and loss account.'],
  'article-driver-budget.html': ['Driver-Based Budgeting in Five Steps | Marginova', 'How to build a driver-based budget. Replace “last year plus 8%” with the handful of things that really move the result.'],
  'article-board-pack.html': ['What to Include in a Board Pack, What to Cut | Marginova', 'What belongs in a board pack: seven sections, one page of summary, and a test for every page after that.'],
  'article-model-checks.html': ['7 Financial Model Checks Before You Trust It | Marginova', 'How to review a financial model: seven checks that find most serious errors in under an hour, if you know where to look.'],
  'article-ai-first-draft.html': ['Using AI for Finance Commentary Safely | Marginova', 'Let AI write the first draft of finance commentary, never the last number. What to hand over, what to keep, and four rules that catch mistakes.'],
  'article-strategy-one-page.html': ['One-Page Strategy with Numbers: How To | Marginova', 'Put your strategy on one page, with numbers. Compare each choice by cost, payback and the point where you would stop.']
};

// free tools: what people type in a search box. The rest use their own name.
const tool = {
  'bank-matcher': 'Bank Reconciliation Tool', 'statement-matcher': 'Supplier Statement Reconciliation Tool', 'journal-tester': 'Journal Entry Testing Tool', 'accrual-finder': 'Missing Accruals Finder',
  'prepayment-scheduler': 'Prepayment Schedule Calculator', 'depreciation-scheduler': 'Depreciation Schedule Calculator', 'trial-balance-checker': 'Trial Balance Checker', 'group-matcher': 'Intercompany Reconciliation Tool',
  'deferred-income': 'Deferred Revenue Calculator', 'close-planner': 'Month-End Close Planner', 'duplicate-finder': 'Duplicate Invoice Finder', 'three-way-match': 'Three-Way Match Tool',
  'early-payment': 'Early Payment Discount Calculator', 'order-size': 'Economic Order Quantity Calculator', 'overdue-ranker': 'Overdue Invoice Priority Tool', 'reminder-writer': 'Payment Reminder Writer',
  'ageing-builder': 'Accounts Receivable Ageing Tool', 'bad-debt-agent': 'Bad Debt Provision Calculator', 'collection-days': 'DSO Calculator', 'credit-limit': 'Customer Credit Limit Calculator', 'late-payment-cost': 'Late Payment Cost Calculator',
  'cash-forecaster': '13-Week Cash Flow Forecast Tool', 'runway-agent': 'Cash Runway Calculator', 'loan-agent': 'Business Loan Repayment Calculator', 'covenant-checker': 'Loan Covenant Calculator', 'cash-cycle': 'Cash Conversion Cycle Calculator',
  'working-capital': 'Working Capital Calculator', 'lease-or-buy': 'Lease vs Buy Calculator', 'funding-round': 'Funding Round Dilution Calculator', 'commentary-writer': 'Variance Commentary Generator', 'price-volume-mix': 'Price Volume Mix Calculator',
  'margin-bridge': 'Gross Margin Bridge Calculator', 'currency-effect': 'Currency Effect Calculator', 'kpi-status': 'KPI Red Amber Green Tool', 'flash-report': 'Flash Report Generator', 'driver-budget': 'Driver-Based Budget Tool', 'rolling-forecast': 'Rolling Forecast Tool',
  'hiring-cost': 'Hiring Cost Calculator', 'scenario-builder': 'Scenario Analysis Tool', 'sensitivity-ranker': 'Sensitivity Analysis Tool', 'budget-phasing': 'Budget Phasing Calculator', 'pipeline-forecast': 'Sales Pipeline Forecast Tool',
  'price-setter': 'Price and Margin Calculator', 'discount-tester': 'Discount Impact Calculator', 'price-rise-tester': 'Price Increase Calculator', 'break-even-agent': 'Break-Even Calculator', 'product-ranker': 'Product Profitability Tool',
  'customer-profit': 'Customer Profitability Calculator', 'quote-builder': 'Job Quote Calculator', 'bundle-pricer': 'Bundle Pricing Calculator', 'menu-engineer': 'Menu Engineering Tool', 'project-appraiser': 'NPV, IRR and Payback Calculator',
  'sales-hire': 'Sales Hire Payback Calculator', 'make-or-buy': 'Make or Buy Calculator', 'valuation-range': 'Business Valuation Calculator', 'saas-metrics': 'SaaS Metrics Calculator: ARR, NRR', 'unit-economics': 'LTV to CAC Calculator',
  'growth-efficiency': 'Burn Multiple and Rule of 40 Calculator', 'cohort-reader': 'Cohort Retention Tool', 'operating-leverage': 'Operating Leverage Calculator', 'board-questions': 'Board Meeting Questions Finder', 'investor-update': 'Investor Update Writer',
  'ai-policy-writer': 'AI Policy Generator for Finance', 'duty-checker': 'Segregation of Duties Checker', 'sample-picker': 'Audit Sample Picker', 'ratio-explainer': 'Financial Ratio Calculator', 'journal-coach': 'Journal Entry Examples and Practice',
  'cash-flow-builder': 'Indirect Cash Flow Statement Builder', 'time-value': 'Time Value of Money Calculator', 'interview-coach': 'Finance Interview Practice Questions', 'statement-linker': 'How the Three Statements Link', 'cv-bullet': 'Finance CV Bullet Writer'
};

export const toolName = a => tool[a.id] || a.name;
export const plain = t => String(t).replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&nbsp;/g, ' ').trim();
const attr = t => plain(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
// joins the parts that fit in a search result, starting with the first
const join = (first, ...rest) => rest.reduce((a, x) => a.length + x.length < 165 ? `${a} ${x}` : a, first);
const iso = s => `PT${Math.floor(s / 60)}M${s % 60}S`;

export function seo({ root, site, recorded, rtimes, rmedia, rfile, rmins, starters, sfile, course, lessons, times, media, lfile, total, services, posts, live, labs, projects, terms, aiCount, titled }) {
  const org = { '@type': 'Organization', '@id': `${site}/#organization`, name: 'Marginova', url: `${site}/` }, abs = f => `${site}/${f === 'index.html' ? '' : f}`;
  const img = id => existsSync(new URL(`assets/thumbs/${id}.jpg`, root)) ? `${site}/assets/thumbs/${id}.jpg` : null;
  const far = p => /^https?:/.test(p) ? p : `${site}/${p}`;
  const nCourses = recorded.length + starters.length + 1;
  const fill = t => t && t.replace('{courses}', nCourses).replace('{agents}', live.list.length).replace('{ai}', aiCount).replace('{terms}', terms).replace('{projects}', projects.length);
  const crumbs = l => ({ '@type': 'BreadcrumbList', itemListElement: [['Marginova', 'index.html'], ...l].map(([name, f], i) => ({ '@type': 'ListItem', position: i + 1, name: plain(name), item: abs(f) })) });
  const about = {}; // file -> { title, desc, image, graph: published => [...] }
  const put = (file, x) => { about[file] = { ...about[file], ...x }; };
  for (const [f, [t, d]] of Object.entries(head)) put(f, { title: fill(t), ...(d ? { desc: fill(d) } : {}) });

  const isCourse = (file, name, desc, minutes, level, image) => ({ '@type': 'Course', '@id': `${abs(file)}#course`, name: plain(name), description: plain(desc), url: abs(file), inLanguage: 'en', isAccessibleForFree: true, educationalLevel: level, provider: org, ...(image ? { image } : {}), offers: { '@type': 'Offer', category: 'Free', price: 0, priceCurrency: 'USD' }, ...(minutes ? { hasCourseInstance: { '@type': 'CourseInstance', courseMode: 'Online', courseWorkload: `PT${minutes}M` } } : {}) });
  const isVideo = (name, desc, base, secs, when, poster) => ({ '@type': 'VideoObject', name: plain(name), description: plain(desc), thumbnailUrl: [far(poster || base + '.jpg')], uploadDate: when, duration: iso(secs), contentUrl: far(base + '.mp4'), inLanguage: 'en', isAccessibleForFree: true, publisher: org });
  const lessonTitle = (l, name) => [`${plain(l.name)} | ${plain(name).split(':')[0]}`, `${plain(l.name)} | Marginova`].find(t => t.length <= 65) || plain(l.name);

  // recorded courses and lessons
  const course1 = (id, file, name, level, line, m, n, ls, fileOf, baseOf, secs, poster) => {
    const nm = plain(name), free = [`${nm}: Free Course | Marginova`, `${nm.split(':')[0]}: Free Course | Marginova`, `${nm.split(':')[0]} | Free Course`].find(t => t.length <= 62) || nm;
    if (!head[file]) put(file, { title: free, desc: join(`Free ${nm.split(':')[0]} course: ${n} video lessons, ${m} minutes, practice files and a certificate.`, plain(line)) });
    put(file, { image: img(id), graph: () => [isCourse(file, name, line, m, level, img(id)), crumbs([['Courses', 'courses.html'], [name, file]])] });
    for (const l of ls) put(fileOf(l), { title: lessonTitle(l, name), desc: join(plain(l.line), `Lesson ${l.id} of ${n} in the free ${nm.split(':')[0]} course.`, 'Video, transcript and practice file.'), image: img(id), graph: when => [isVideo(l.name, `${plain(l.line)} Lesson ${l.id} of the ${nm} course.`, baseOf(l), secs(l), when, poster && poster(l)), crumbs([['Courses', 'courses.html'], [name, file], [l.name, fileOf(l)]])] });
  };
  for (const c of recorded) course1(c.id, `${c.id}.html`, c.name, c.level, c.line, rmins(c), c.lessons.length, c.lessons, l => rfile(c, l), l => rmedia(c, l), l => rtimes[c.id][l.id]);
  course1('claude-fpa', `${course.id}.html`, course.name, 'Intermediate', 'Ten recorded lessons on using Claude for variance analysis, forecasting, model audits, SaaS metrics, cash and board reporting.', total, lessons.length, lessons, lfile, media, l => times[l.id], l => `videos/claude-fpa/cover-${l.id}.jpg`);
  for (const c of starters) put(sfile(c), { title: `${plain(c.name)}: Free Starter Course | Marginova`, image: img(c.id), graph: () => [isCourse(sfile(c), c.name, c.line, 0, c.level, img(c.id)), crumbs([['Courses', 'courses.html'], [c.name, sfile(c)]])] });
  put('courses.html', { graph: () => [{ '@type': 'ItemList', name: 'Free finance courses', itemListElement: [`${course.id}.html`, ...recorded.map(c => `${c.id}.html`), ...starters.map(sfile)].map((f, i) => ({ '@type': 'ListItem', position: i + 1, url: abs(f) })) }] });

  // services, articles, labs, free tools
  for (const s of services) put(`service-${s.id}.html`, { graph: () => [{ '@type': 'Service', name: plain(s.name), description: plain(s.line), url: abs(`service-${s.id}.html`), provider: org }, crumbs([['Services', 'services.html'], [s.name, `service-${s.id}.html`]])] });
  for (const p of posts) put(`article-${p.id}.html`, { ...(p.seo ? { title: p.seo[0], desc: p.seo[1] } : {}), image: img('a-' + p.id), type: 'article', graph: (when, changed) => [{ '@type': 'Article', headline: plain(p.title), description: plain(p.line), url: abs(`article-${p.id}.html`), datePublished: p.date || '2026-12-24', dateModified: changed.slice(0, 10), author: org, publisher: org, ...(img('a-' + p.id) ? { image: img('a-' + p.id) } : {}) }, crumbs([['Articles', 'insights.html'], [p.title, `article-${p.id}.html`]])] });
  for (const k of projects) { const f = `project-${k.id}.html`, n = plain(k.name); put(f, { title: [`${n} | ${k.cat} Project in Excel`, `${n} | Practice Project`, `${n} | Marginova`].find(t => t.length <= 62) || n, desc: join(`${k.cat} practice project with an Excel working file, guidance and a completed file.`, plain(k.brief), `Level: ${k.level.toLowerCase()}.`), image: img(k.id), graph: (when, changed) => [{ '@type': 'LearningResource', name: n, description: plain(k.brief), url: abs(f), learningResourceType: 'Practice project', educationalLevel: k.level, teaches: plain(k.skills), inLanguage: 'en', isAccessibleForFree: true, datePublished: when.slice(0, 10), dateModified: changed.slice(0, 10), provider: org }, crumbs([['Practice projects', 'projects.html'], [k.name, f]])] }); }
  for (const l of labs) put(`${l.id}.html`, { image: img(l.id) });
  for (const a of live.list) {
    const t = tool[a.id] || a.name, f = `agent-${a.id}.html`;
    put(f, { title: [`Free ${t} Online | Marginova`, `Free ${t} | Marginova`].find(x => x.length <= 62) || `${t} | Marginova`, desc: join(plain(a.line), 'Free online tool with no account.', 'Use your own figures and see the working.', 'Your data stays in your browser.'), graph: () => [{ '@type': 'WebApplication', name: plain(a.name), alternateName: t, description: plain(a.line), url: abs(f), applicationCategory: 'FinanceApplication', operatingSystem: 'Any', browserRequirements: 'Requires JavaScript', isAccessibleForFree: true, offers: { '@type': 'Offer', price: 0, priceCurrency: 'USD' }, publisher: org }, crumbs([['Free finance tools', 'agents.html'], [a.name, f]])] });
  }
  put('index.html', { graph: () => [
    { ...org, alternateName: 'Marginova AI', logo: `${site}/assets/img/app-icon.png`, slogan: 'Light up your margins.', disambiguatingDescription: 'Online finance education and FP&A services company at marginovaai.com.', description: `Marginova offers part-time finance analysts, short-term finance projects and ${nCourses} free finance courses, many of them about using AI.` },
    { '@type': 'WebSite', '@id': `${site}/#website`, name: 'Marginova', alternateName: ['Marginova AI', 'marginovaai.com'], url: `${site}/`, inLanguage: 'en', publisher: org }] });

  // when each page first appeared and last changed. The build keeps this file up to date.
  const book = new URL('_build/dates.json', root), dates = existsSync(book) ? JSON.parse(readFileSync(book, 'utf8')) : {}, now = new Date().toISOString().slice(0, 19) + '+00:00', seen = {};
  const stamp = (file, text) => { const h = createHash('sha1').update(text).digest('hex').slice(0, 10), d = dates[file]; seen[file] = !d ? [now, now, h] : d[2] === h ? d : [d[0], now, h]; return seen[file]; };

  return {
    // title, description and the tags for <head>
    head(file, title, desc, body) {
      const a = about[file] || {}, t = attr(a.title || title), d = attr(a.desc || desc), [born, changed] = stamp(file, t + d + body), url = abs(file), image = a.image || `${site}/assets/img/share.png`;
      const graph = a.graph ? `<script type="application/ld+json">${JSON.stringify({ '@context': 'https://schema.org', '@graph': a.graph(born, changed) }).replace(/</g, '\\u003c')}</script>\n` : '';
      return { title: t, desc: d, tags: `<meta property="og:site_name" content="Marginova"><meta property="og:type" content="${a.type || 'website'}"><meta property="og:title" content="${t}"><meta property="og:description" content="${d}"><meta property="og:url" content="${url}"><meta property="og:image" content="${image}"><meta name="twitter:card" content="summary_large_image">\n${graph}` };
    },
    finish(made, hidden) {
      const list = made.filter(f => !hidden.includes(f)), titles = {};
      writeFileSync(new URL('sitemap.xml', root), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${list.map(f => `<url><loc>${abs(f)}</loc><lastmod>${seen[f][1].slice(0, 10)}</lastmod></url>`).join('\n')}\n</urlset>\n`);
      writeFileSync(new URL('robots.txt', root), `User-agent: *\nAllow: /\nSitemap: ${site}/sitemap.xml\n`);
      writeFileSync(book, `{\n${Object.keys(seen).sort().map(f => `${JSON.stringify(f)}:${JSON.stringify(seen[f])}`).join(',\n')}\n}\n`);
      const li = (name, f, line) => `- [${plain(name)}](${abs(f)}): ${plain(line)}`;
      writeFileSync(new URL('llms.txt', root), `# Marginova

> Marginova (marginovaai.com) teaches finance and does finance work. It has ${nCourses} free online finance courses, ${live.list.length} free finance tools, and two paid services for companies: a part-time finance analyst and short-term projects.

- All courses are free today. A short sign-up (name, email, country, university and faculty) opens them, with no password. Finishing one gives a certificate of completion, which is not an accredited qualification.
- The free finance tools run on built-in rules in the visitor's browser. They are not a live AI service, and the figures typed into them are not sent to Marginova.
- Fees for company work are agreed in writing after a conversation. There is no public price list.
- Marginova does not give investment advice.
- Contact: ${abs('contact.html')}

## Services for companies
${[li('Part-time analyst', 'part-time-analyst.html', 'A finance analyst for part of every month, for one agreed monthly fee.'), li('Short-term projects', 'short-projects.html', 'One finance problem, one agreed fee, usually three to seven working days.'), li('Team training', 'training.html', 'Finance and AI training built around the reports a team already uses.'), ...services.map(s => li(s.name, `service-${s.id}.html`, s.line))].join('\n')}

## Free courses
${[li('All courses', 'courses.html', `${nCourses} courses by topic.`), li(course.name, `${course.id}.html`, course.line), ...recorded.map(c => li(c.name, `${c.id}.html`, `${c.level}, ${c.lessons.length} lessons. ${plain(c.line)}`)), ...starters.map(c => li(c.name, sfile(c), `${c.level} starter course. ${plain(c.line)}`))].join('\n')}

## For students
${[li('Find your finance path', 'quiz.html', 'Five questions that give the right courses in the right order.'), li('Monthly live class', 'live-class.html', 'A free hour on one finance case, solved together in Excel.'), li('Weekly challenge', 'weekly.html', 'One short finance problem each week.'), li('University leaderboard', 'leaderboard.html', 'Universities by courses finished and learners, as totals only.'), li('Job-ready kit', 'job-kit.html', 'CV template, interview questions with answers and certificates on LinkedIn.'), li('Interview preparation', 'interview-prep.html', 'FP&A interview questions with model answers and a practice interview.'), li('Practice Excel test', 'excel-test.html', 'A 45-minute Excel test for finance interviews, with a score and an answer file.'), li('Finance jobs and internships', 'jobs.html', 'Open remote finance jobs in many countries, updated every day, from the Himalayas job board.'), li('Student ambassadors', 'ambassadors.html', 'A volunteer role for one student at each university.'), li('Invite a friend', 'invite.html', 'A personal link for each learner, and a badge when three friends join.')].join('\n')}

## Practice projects
${projects.map(k => li(k.name, `project-${k.id}.html`, `${k.cat}, ${k.level.toLowerCase()}. ${plain(k.brief)}`)).join('\n')}

## Articles and references
${[...posts.map(p => li(p.title, `article-${p.id}.html`, p.line)), li('Glossary', 'glossary.html', `${terms} finance terms in plain words.`), li('Checklists', 'checklists.html', 'Month-end close, tight cash, budgets, board packs and funding.'), li('Sample reports', 'reports.html', 'Sample financial reports and Excel files.'), li('50 report packs', 'report-packs.html', 'Sample report packs on cash, budgets, margins, investors, deals and single industries, which you can change online or in Excel, with a free PDF.'), ...packs.map(p => li(p.name, packFile(p), p.question))].join('\n')}

## Free finance tools
${live.list.map(a => li(a.name, `agent-${a.id}.html`, a.line)).join('\n')}
`);
    }
  };
}
