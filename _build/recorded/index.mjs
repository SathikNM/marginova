// The recorded FP&A courses that are on the site, in the order students should take them.
// To add one: put its module here, its files in downloads/KEY, its videos in videos/KEY and its lesson lengths in times.json.
import * as foundations from './foundations.mjs';
import * as excel from './excel.mjs';
import * as budgeting from './budgeting.mjs';
import * as variance from './variance.mjs';
import * as forecasting from './forecasting.mjs';
import * as threestatement from './threestatement.mjs';
import * as cash from './cash.mjs';
import * as saas from './saas.mjs';
import * as board from './board.mjs';
import * as ratios from './ratios.mjs';
import * as kpi from './kpi.mjs';
import * as reporting from './reporting.mjs';
import * as headcount from './headcount.mjs';
import * as revenue from './revenue.mjs';
import * as aiagents from './aiagents.mjs';
import * as partner from './partner.mjs';
import * as costs from './costs.mjs';
import * as sql from './sql.mjs';
import * as excelai from './excelai.mjs';
import * as python from './python.mjs';
import * as dcf from './dcf.mjs';
import * as capex from './capex.mjs';
import * as dash from './dash.mjs';
import * as fundraise from './fundraise.mjs';
import * as merger from './merger.mjs';
import * as ecom from './ecom.mjs';
export const recorded = [foundations, excel, budgeting, variance, forecasting, threestatement, cash, saas, board, ratios, kpi, reporting, headcount, revenue, aiagents, partner, costs, sql, excelai, python, dcf, capex, dash, fundraise, merger, ecom].map(m => ({ ...m.course, lessons: m.lessons }));
