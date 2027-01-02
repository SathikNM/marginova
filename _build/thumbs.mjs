// Which picture goes on which card. The scenes are our own 3D drawings in _build/scenes.
// titled: [scene, words on the picture]. A | sets a line break by hand. After adding or changing one, run: node _build/make-thumbs.mjs [id]
// It needs Chrome or Chromium: CHROME=/path/to/chrome node _build/make-thumbs.mjs
import { readFileSync } from 'node:fs';
import { articles } from './articles/index.mjs';
export const titled = {
  // recorded courses: the key is the course id
  foundations: ['stairs', 'FP&A Foundations'], excel: ['grid', 'Excel|for FP&A'], budgeting: ['calendar', 'Budgets That Work'],
  variance: ['variance', 'Variance Analysis'], forecasting: ['threeroads', 'Rolling Forecasts'], threestatement: ['gears', 'Three Statement Modelling'],
  cash: ['runway', 'Cash Flow & Runway'], saas: ['magnet', 'SaaS Metrics'], board: ['table', 'Board Reporting'],
  ratios: ['scale', 'Financial Ratios'], kpi: ['target', 'KPIs That Matter'], reporting: ['stack', 'Reports That Get Read'],
  headcount: ['people', 'Headcount & Payroll'], revenue: ['tagbox', 'Price, Volume & Mix'], aiagents: ['robotdesk', 'AI Agents|for|Finance'],
  partner: ['bubbles', 'Finance Business Partner'], costs: ['leak', 'Find the|Profit|Leaks'], sql: ['database', 'SQL for|Finance'],
  excelai: ['gridbot', 'Excel with AI'], python: ['snake', 'Python for FP&A'], dcf: ['tower', 'DCF & Valuation'],
  'claude-fpa': ['claude', 'Claude for FP&A'],
  aivariance: ['clipboard', 'Variance|Commentary|with AI'], aipack: ['onepage', 'Monthly Management Pack with AI'],
  aibudget: ['target', 'Build a Budget with AI'], aicash: ['hourglass', '13-Week|Cash|Forecast|with AI'],
  aithree: ['puzzle', 'Three-|Statement|Model|with AI'], aiclose: ['checklist', 'Month-End Close with AI'], copilotxl: ['grid', 'Copilot|in Excel|for Finance'], whichai: ['threeroads', 'Which AI|for Which|Task?'], aistudent: ['student', 'AI for|Accounting|Students'], aiboard: ['people', 'Board|Papers|with AI'], aikpi: ['gauges', 'KPI Analysis|and Early|Warnings'], aislides: ['onepage', 'Finance|Slides|with AI'], aiforecast: ['storm', 'AI Forecasting|Methods|and Limits'], airevenue: ['funnel', 'Revenue|Forecasting|with AI'], aihead: ['desk', 'Headcount|Planning|with AI'], aiaudit: ['bug', 'Audit a|Financial Model|with AI'], ailease: ['doors', 'Lease and|Contract Reading|with AI'], aigst: ['tagbox', 'GST Checks|with AI'], aitally: ['database', 'Tally Data|Analysis|with AI'], aipbi: ['gauges', 'Power BI|with AI'], aipq: ['toolbox', 'Power Query|Clean It Once|with AI'], aisql: ['bubbles', 'SQL with AI|for Finance'], aipython: ['play', 'Python|with AI|No Coding'], aisheets: ['plant', 'Google Sheets|with Gemini|for Finance'], aiflow: ['robotdesk', 'Automate|Finance Work|with AI'], aibot: ['robotcheck', 'Build Your Own|Finance Chatbot|with AI'], aiapp: ['blocks', 'Build a|Finance App|without Code'], aiinternal: ['read', 'Internal|Audit|with AI'], aifraud: ['bug', 'Fraud and|Anomalies|with AI'], aipolicy: ['onepage', 'AI Policy|and Controls|for Finance'], aicfo: ['levers', 'AI for CFOs|Where to Start|What to Pay'], aiprice: ['tagbox', 'Pricing|and Margin|with AI'], aismall: ['cart', 'Small Business|Know Your|Numbers'], aifcfo: ['desk', 'AI for|Fractional|CFOs'], aijob: ['stairs', 'Finance Jobs|and Interviews|with AI'], aiifrs: ['books', 'IFRS and GAAP|Research|with AI'], aiexpense: ['leak', 'Expense Review|and Duplicate|Payments'], ailate: ['hourglass', 'Collect Late|Payments|with AI'], aiinvoice: ['stack', 'Invoice|Processing|with AI'], aibankrec: ['magnet', 'Bank|Reconciliation|with AI'], aipitch: ['rocket', 'Fundraising|and Pitch Deck|with AI'], aicase: ['gears', 'Investment|Cases|with AI'], aidd: ['briefcase', 'M&A Due|Diligence|with AI'], aidcf: ['scale', 'DCF|Valuation|with AI'], aiscenario: ['doors', 'Scenario|Planning|with AI'], aistory: ['bubbles', 'Turn Numbers|into a Story|with AI'], aiannual: ['read', 'Read Annual|Reports|with AI'],
  firstweek: ['student', 'AI for Finance Beginners'], datasafe: ['umbrella', 'Keep Client Data Safe with AI'],
  prompting: ['bubbles', 'Prompt Writing for Finance'],
  // drawn for the next courses: use these ids, or rename the key
  dash: ['gauges', 'Excel Dashboards'], capex: ['plant', 'NPV, IRR & Payback'], fundraise: ['rocket', 'Startup Fundraising'],
  merger: ['puzzle', 'M&A Modelling'], ecom: ['cart', 'FP&A for Online Shops'], cfokit: ['toolbox', 'Fractional CFO Toolkit'],
  interview: ['briefcase', 'FP&A Interview Prep'], powerquery: ['funnel', 'Power Query'], sheets: ['twocursors', 'Google Sheets'],
  // starter courses
  'monthly-report': ['read', 'Read a|Monthly|Report'], 'pricing-margin': ['tag', 'Pricing & Margin'], 'variance-analysis': ['clipboard', 'What Moved & Why'],
  'cash-forecasting': ['hourglass', 'Cash Forecasting'], 'driver-budget': ['levers', 'Budget|from|Drivers'], 'financial-modelling': ['blocks', 'Financial Modelling'],
  'checking-ai': ['robotcheck', 'Check What AI Says'], 'strategy-payback': ['chess', 'Strategy & Payback'],
  // practice projects
  'bad-month': ['storm', 'Explain a Bad Month'], 'broken-model': ['bug', 'Audit a|Broken|Model'], 'thirteen-weeks': ['thirteen', '13 Weeks of Cash'],
  'three-futures': ['doors', 'Forecast Three Futures'], 'board-page': ['onepage', 'One Page|for the|Board'],
  'shop-products': ['cart', 'Which Products Lose Money?'], 'make-or-buy': ['factory', 'Make It|or Buy It?'], 'clinic-budget': ['clinic', 'Budget|the People'],
  'late-payers': ['phonebill', 'Who Do We Call First?'], 'two-sites': ['twoshops', 'Which Site Should Open?'],
  // build labs
  'lab-price': ['tag', 'Price & Break-Even Tool'], 'lab-duplicates': ['read', 'Find What|Was Paid|Twice'], 'lab-dashboard': ['gauges', 'Build a Sales Dashboard'], 'lab-ai': ['robotcheck', 'AI Writes, You Check'],
  // student competitions
  'margin-cup': ['trophy', 'The|Margin|Cup'], 'cash-cup': ['hourglass', 'The|Cash|Cup'], 'ai-check-cup': ['robotcheck', 'The|AI Check'], 'winners': ['podium', 'Your Name Here?'], 'cohorts': ['livecall', 'Live Cohorts'], 'labs': ['labbench', 'Build Labs'],
  // what we offer
  'offer-analyst': ['analyst', 'Part Time Analyst'], 'offer-project': ['runner', 'Short Term Projects'], 'offer-courses': ['student', 'Finance & AI Courses'],
  // articles
  'a-sales-up-profit-flat': ['leak', 'Sales Up,|Profit|Flat'], 'a-markup-vs-margin': ['tag', 'Markup or Margin?'], 'a-13-week-cash': ['thirteen', '13 Week Cash View'],
  'a-driver-budget': ['levers', 'Build It|from|Drivers'], 'a-board-pack': ['table', 'A Better Board Pack'], 'a-model-checks': ['bug', 'Checks for Your Model'],
  'a-ai-first-draft': ['robotdesk', 'AI Writes, You Check'], 'a-strategy-one-page': ['chess', 'Strategy on One Page'],
  // short videos: the key is the file name in /videos
  'v-profit-bridge': ['variance', 'Read a|Profit|Bridge'], 'v-markup-and-margin': ['tag', 'Markup Is Not Margin'], 'v-profit-without-cash': ['hourglass', 'Profit, but No Cash']
};
for (const [id, k] of Object.entries(JSON.parse(readFileSync(new URL('projects/made.json', import.meta.url), 'utf8')))) if (k.pic) titled[id] = k.pic; // pic=... of each project in _build/projects
for (const a of articles) titled['a-' + a.id] = a.pic; // the "pic" line of each article in _build/articles
// Pictures without words, for places that already have a large heading.
export const wordless = {
  'management-reporting': 'clipboard', 'budgeting-forecasting': 'calendar', 'financial-modelling': 'gears', 'cash-flow-planning': 'umbrella', 'variance-analysis': 'variance',
  'board-investor-reporting': 'table', 'ai-finance': 'robotdesk', 'pricing-profitability': 'tag', 'strategic-planning': 'chess',
  'r-management-report': 'clipboard', 'r-budget-and-forecast': 'calendar', 'r-13-week-cash': 'thirteen', 'r-three-statement-model': 'gears', 'r-price-volume-mix': 'tagbox', 'r-board-pack': 'table',
  'insights.html': 'read', 'videos.html': 'play', 'course-claude-fpa.html': 'claude', 'projects.html': 'flag', 'paths.html': 'threeroads', 'checklists.html': 'checklist', 'challenge.html': 'chess',
  'labs.html': 'labbench', 'competitions.html': 'trophy', 'tools.html': 'toolbox', 'agents.html': 'robotdesk', 'ai-check.html': 'gauges', 'reports.html': 'stack', 'report-packs.html': 'clipboard', 'glossary.html': 'books',
  // short projects, in the order of the list in ai.mjs
  'p-0': 'bug', 'p-1': 'thirteen', 'p-2': 'tag', 'p-3': 'table', 'p-4': 'target', 'p-5': 'calendar', 'p-6': 'rocket', 'p-7': 'robotdesk', 'p-8': 'levers',
  student: 'books', analyst: 'desk', manager: 'table', owner: 'runway'
};
// A new course with no picture of its own gets the picture for its topic.
export const byTopic = { reporting: 'clipboard', planning: 'calendar', profit: 'umbrella', modelling: 'gears', 'ai-tools': 'robotdesk', career: 'briefcase' };
// Course cards with a cinematic 3D picture, made in Blender by _build/thumbs-3d. make-thumbs.mjs leaves these files alone.
export const cinematic = new Set(['aiagents', 'aiannual', 'aiapp', 'aiaudit', 'aibankrec', 'aiboard', 'aibot', 'aibudget', 'aicase', 'aicash', 'aicfo', 'aiclose', 'aidcf', 'aidd', 'aiexpense', 'aifcfo', 'aiflow', 'aiforecast', 'aifraud', 'aigst', 'aihead', 'aiifrs', 'aiinternal', 'aiinvoice', 'aijob', 'aikpi', 'ailate', 'ailease', 'aipack', 'aipbi', 'aipitch', 'aipolicy', 'aipq', 'aiprice', 'aipython', 'airevenue', 'aiscenario', 'aisheets', 'aislides', 'aismall', 'aisql', 'aistory', 'aistudent', 'aitally', 'aithree', 'aivariance', 'board', 'budgeting', 'capex', 'cash', 'cash-forecasting', 'cfokit', 'checking-ai', 'claude-fpa', 'copilotxl', 'costs', 'dash', 'datasafe', 'dcf', 'driver-budget', 'ecom', 'excel', 'excelai', 'financial-modelling', 'firstweek', 'forecasting', 'foundations', 'fundraise', 'headcount', 'interview', 'kpi', 'merger', 'monthly-report', 'partner', 'pricing-margin', 'prompting', 'python', 'ratios', 'reporting', 'revenue', 'saas', 'sql', 'strategy-payback', 'threestatement', 'variance', 'variance-analysis', 'whichai']);
