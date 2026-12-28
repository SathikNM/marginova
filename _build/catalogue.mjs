// How the Courses page and menu are organised. Every course sits under one topic.
// A new recorded course needs no change here: its `group` decides the topic (see byGroup).
// To put it somewhere else, add its id to `place`. To give it its own picture, add its id to `art`.
export const subjects = [
  { id: 'reporting', name: 'Reporting and analysis', line: 'Read the numbers, explain what moved and say it clearly.' },
  { id: 'planning', name: 'Budgets and forecasts', line: 'Plan the year, then keep the plan honest when things change.' },
  { id: 'profit', name: 'Profit and cash', line: 'Find where money is made, where it leaks and when it runs short.' },
  { id: 'modelling', name: 'Modelling and big decisions', line: 'Build a model that ties, and use it before you commit.' },
  { id: 'ai-tools', name: 'AI and tools', line: 'Let Claude, Excel, SQL and other tools do the slow part, and check their work.' },
  { id: 'career', name: 'Industry and career', line: 'Finance for one kind of business, and the skills that get you heard.' }
];
export const byGroup = { series: 'reporting', skills: 'reporting', tools: 'ai-tools', modelling: 'modelling', career: 'career' };
export const place = {
  foundations: 'reporting', excel: 'ai-tools', budgeting: 'planning', variance: 'reporting', forecasting: 'planning', threestatement: 'modelling', cash: 'profit', saas: 'career', board: 'reporting',
  headcount: 'planning', revenue: 'planning', costs: 'profit', partner: 'career',
  'monthly-report': 'reporting', 'pricing-margin': 'profit', 'variance-analysis': 'reporting', 'cash-forecasting': 'profit', 'driver-budget': 'planning', 'financial-modelling': 'modelling', 'checking-ai': 'ai-tools', 'strategy-payback': 'modelling'
};
export const art = { excel: 'grid', excelai: 'formula', saas: 'cohort', kpi: 'tiles', sql: 'query', threestatement: 'linked', partner: 'talk', costs: 'leak', headcount: 'people', revenue: 'pvm', ratios: 'ratio', reporting: 'pages', aiagents: 'cycle' };
