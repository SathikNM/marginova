// Small illustrated "sheets" used on service tiles, service pages and article covers.
const B = '#2158D9', S = '#7FA3F5', I = '#A9C2FA', G = '#F0AE1B', L = '#D5DEF4', K = '#0E1B3D', M = '#46527A';
const t = (x, y, s, o = {}) => `<text x="${x}" y="${y}" font-family="Outfit,sans-serif" font-size="${o.z || 15}" font-weight="${o.w || 500}" fill="${o.f || K}" text-anchor="${o.a || 'start'}">${s}</text>`;
const r = (x, y, w, h, f) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}"/>`;
const ln = (x1, y1, x2, y2, c = L, w = 1) => `<path d="M${x1} ${y1}L${x2} ${y2}" stroke="${c}" stroke-width="${w}"/>`;
const sheet = (alt, body) => `<svg class="sheet" viewBox="0 0 440 270" role="img" aria-label="${alt}"><rect width="440" height="270" rx="10" fill="#fff"/>${body}</svg>`;

const table = [['Revenue', '1,240', '+60'], ['Cost of sales', '768', '−60'], ['Gross profit', '472', '0'], ['Overheads', '324', '+3'], ['EBITDA', '148', '+3']];
export const visuals = {
  report: () => sheet('Monthly profit table with actual results and variance to budget',
    t(28, 42, 'Profit for the month', { z: 18, w: 600 }) + t(300, 42, 'Actual', { a: 'end', f: M }) + t(412, 42, 'vs budget', { a: 'end', f: M }) +
    table.map((q, i) => { const y = 80 + i * 40, w = i % 2 === 0 && i ? 600 : 400; return ln(28, y - 26, 412, y - 26, i === 2 || i === 4 ? B : L, i === 2 || i === 4 ? 2 : 1) + t(28, y, q[0], { w, z: 17 }) + t(300, y, q[1], { a: 'end', w, z: 17 }) + t(412, y, q[2], { a: 'end', w, z: 17 }); }).join('')),
  forecast: () => sheet('Line chart of actual revenue continuing into a forecast above budget',
    t(28, 42, 'Revenue for the year', { z: 18, w: 600 }) + [70, 120, 170, 220].map(y => ln(28, y, 412, y)).join('') +
    `<path d="M28 200L412 108" stroke="${S}" stroke-width="2"/><path d="M28 210L63 196L98 188L133 170L168 164L203 146L238 140L273 118L300 104" fill="none" stroke="${B}" stroke-width="4" stroke-linejoin="round"/><path d="M300 104L337 94L374 84L412 70" fill="none" stroke="${G}" stroke-width="4"/>` +
    `<circle cx="300" cy="104" r="7" fill="${B}" stroke="#fff" stroke-width="2"/>` + t(290, 84, 'Today', { a: 'end', w: 600 }) + t(412, 52, 'Forecast', { a: 'end', w: 600 }) + t(412, 136, 'Budget', { a: 'end', f: M }) + t(28, 248, 'Jan', { f: M }) + t(412, 248, 'Dec', { a: 'end', f: M })),
  model: () => sheet('Three scenario lines, high, base and low, spreading from the same starting point',
    t(28, 42, 'Five-year cases', { z: 18, w: 600 }) + [60, 110, 160, 210].map(y => ln(28, y, 412, y)).join('') +
    `<path d="M150 150L330 62V206Z" fill="${I}" opacity=".35"/><path d="M28 172L90 160L150 150" fill="none" stroke="${B}" stroke-width="4"/><path d="M150 150L330 62" stroke="${G}" stroke-width="4"/><path d="M150 150L330 128" stroke="${B}" stroke-width="4"/><path d="M150 150L330 206" stroke="${S}" stroke-width="4"/><circle cx="150" cy="150" r="7" fill="${B}" stroke="#fff" stroke-width="2"/>` +
    t(344, 67, 'High case', { w: 600 }) + t(344, 133, 'Base case', { w: 600 }) + t(344, 211, 'Low case', { w: 600 }) + t(28, 248, 'Year 1', { f: M }) + t(330, 248, 'Year 5', { a: 'end', f: M })),
  cash: () => sheet('Weekly cash balance bars over thirteen weeks with the lowest week marked',
    [610, 584, 640, 598, 452, 498, 530, 476, 388, 431, 502, 548, 590].map((v, i) => r(30 + i * 29.6, 226 - v * .2, 22, v * .2, i === 8 ? G : B)).join('') + ln(28, 227, 412, 227, '#8FA0CC') +
    t(278, 76, 'Low point 388', { a: 'middle', w: 600 }) + ln(278, 84, 278, 143, K, 1.5) + t(28, 40, 'Cash, next 13 weeks', { z: 18, w: 600 }) + t(28, 250, 'Week 1', { f: M }) + t(412, 250, 'Week 13', { a: 'end', f: M })),
  variance: () => sheet('Bridge from budgeted to actual profit',
    // 145 +28 -10 -18 +3 = 148, drawn from 110 upward
    (() => { const y = v => 218 - (v - 110) * 2.35, it = [[110, 145, B, 'Budget', '145'], [145, 173, G, 'Volume', '+28'], [163, 173, S, 'Discount', '−10'], [145, 163, S, 'Costs', '−18'], [145, 148, G, 'Other', '+3'], [110, 148, B, 'Actual', '148']];
      return it.map((q, i) => { const x = 30 + i * 66, h = y(q[0]) - y(q[1]); return r(x, y(q[1]), 50, h, q[2]) + t(x + 25, y(q[1]) - 9, q[4], { a: 'middle', w: 600 }) + t(x + 25, 244, q[3], { a: 'middle', f: M, z: 14 }); }).join('') + ln(28, 219, 412, 219, '#8FA0CC'); })()),
  board: () => `<svg class="sheet" viewBox="0 0 440 270" role="img" aria-label="A board pack with a summary page on top"><path d="M150 26L404 48L386 252L132 230Z" fill="${S}"/><path d="M118 20L372 20L372 246L118 246Z" fill="${I}"/><rect x="60" y="14" width="262" height="242" rx="6" fill="#fff"/>` +
    t(84, 50, 'Board summary', { z: 20, w: 600 }) + r(84, 66, 214, 3, B) + t(84, 96, 'Revenue', { f: M }) + t(84, 120, '1,240', { z: 22, w: 600 }) + t(166, 96, 'Margin', { f: M }) + t(166, 120, '38.1%', { z: 22, w: 600 }) + t(240, 96, 'Cash', { f: M }) + t(240, 120, '610', { z: 22, w: 600 }) +
    ln(84, 138, 298, 138) + t(84, 164, 'Decisions needed', { w: 600 }) + [178, 202, 226].map((y, i) => `<rect x="84" y="${y}" width="12" height="12" fill="${i ? '#fff' : G}" stroke="${i ? B : G}" stroke-width="2"/>` + r(108, y + 3, [180, 146, 164][i], 6, L)).join('') + '</svg>',
  price: () => sheet('Two price bars with the same cost, showing 25 percent markup against 25 percent margin',
    r(70, 66, 110, 160, B) + r(70, 34, 110, 30, G) + r(260, 66, 110, 160, B) + r(260, 12, 110, 52, G) + t(125, 152, 'Cost 80', { a: 'middle', f: '#fff', w: 600, z: 17 }) + t(315, 152, 'Cost 80', { a: 'middle', f: '#fff', w: 600, z: 17 }) +
    t(125, 55, '20', { a: 'middle', w: 600, z: 17 }) + t(315, 44, '26.67', { a: 'middle', w: 600, z: 17 }) + t(125, 252, '25% markup', { a: 'middle', w: 600, z: 17 }) + t(315, 252, '25% margin', { a: 'middle', w: 600, z: 17 })),
  agent: () => sheet('An AI draft with its sources checked and a person approving it',
    t(28, 42, 'Draft commentary', { z: 18, w: 600 }) + [['Sales beat budget by 60', 1], ['A strong month for profit', 0], ['Discounts took 10', 1]].map((q, i) => { const y = 82 + i * 42; return r(28, y - 24, 384, 34, q[1] ? '#E9EFFD' : '#FCE9C0') + t(42, y, q[0], { z: 17 }) + (q[1] ? `<path d="M382 ${y - 7}l5 6l9-12" fill="none" stroke="${B}" stroke-width="3"/>` : t(398, y, 'Not true', { z: 15, w: 600, a: 'end' })); }).join('') +
    `<rect x="28" y="206" width="150" height="38" rx="7" fill="${B}"/>` + t(103, 231, 'Approve', { z: 16, w: 600, f: '#fff', a: 'middle' }) + `<rect x="190" y="207" width="130" height="36" rx="7" fill="none" stroke="${B}" stroke-width="2"/>` + t(255, 231, 'Send back', { z: 16, w: 600, f: B, a: 'middle' })),
  plan: () => sheet('Three growth choices compared by payback time',
    t(28, 42, 'Months to pay back', { z: 18, w: 600 }) + [['Raise prices', 1], ['Second sales team', 18], ['New branch', 30]].map((q, i) => { const y = 74 + i * 58; return t(28, y, q[0], { z: 16 }) + r(28, y + 9, Math.max(9, q[1] * 10.6), 24, i ? (i === 2 ? S : B) : G) + t(28 + Math.max(9, q[1] * 10.6) + 10, y + 27, q[1], { z: 17, w: 600 }); }).join('') + ln(28, 66, 28, 230, '#8FA0CC', 2) + t(28, 254, 'Stopping point agreed for each', { f: M })),
  retainer: () => sheet('Three months in a row, each with the same report, review call and forecast',
    t(28, 42, 'Your analyst, every month', { z: 18, w: 600 }) + ['January', 'February', 'March'].map((m, i) => { const y = 66 + i * 64; return t(28, y + 28, m, { z: 16, f: M }) + [[120, 118, B, 'Report', '#fff'], [244, 60, G, 'Call', K], [310, 102, I, 'Forecast', K]].map(q => `<rect x="${q[0]}" y="${y}" width="${q[1]}" height="44" rx="7" fill="${q[2]}"/>` + t(q[0] + q[1] / 2, y + 28, q[3], { a: 'middle', z: 16, w: 600, f: q[4] })).join(''); }).join('')),
  project: () => sheet('One project from an agreed scope to a finished file on day 5',
    t(28, 42, 'One project, five days', { z: 18, w: 600 }) + [1, 2, 3, 4, 5].map(n => t(66 + (n - 1) * 77, 78, 'Day ' + n, { a: 'middle', f: M, z: 14 }) + ln(28 + (n - 1) * 76.8, 90, 28 + (n - 1) * 76.8, 240)).join('') + ln(412, 90, 412, 240) +
    [[28, 77, 100, I, 'Scope', K], [105, 230, 148, B, 'The work', '#fff'], [335, 77, 196, G, 'Handover', K]].map(q => `<rect x="${q[0]}" y="${q[2]}" width="${q[1]}" height="40" rx="7" fill="${q[3]}"/>` + t(q[0] + q[1] / 2, q[2] + 26, q[4], { a: 'middle', z: 14, w: 600, f: q[5] })).join('')),
  checks: () => sheet('A model checklist with seven checks',
    t(28, 42, 'Model review', { z: 18, w: 600 }) + ['Balance sheet balances', 'Cash ties to cash flow', 'Inputs sit in one place', 'Totals match the ledger', 'Low case still funds itself'].map((q, i) => { const y = 74 + i * 39; return `<rect x="28" y="${y - 16}" width="22" height="22" rx="4" fill="${i === 4 ? '#fff' : B}" stroke="${B}" stroke-width="2"/>` + (i === 4 ? '' : `<path d="M34 ${y - 5}l4 5l7-10" fill="none" stroke="#fff" stroke-width="2.6"/>`) + t(64, y + 1, q, { z: 17 }); }).join(''))
};

// The logo's four shapes, drawn to scale as a real profit bridge: 480 - 173 + 273 = 580.
export const heroBridge = () => {
  const bar = (k, href, label, d, f, inner) => `<a data-k="${k}" href="${href}" aria-label="${label}"><path d="${d}" fill="${f}"/>${inner}</a>`;
  const n = (x, y, s, f, z = 34) => `<text x="${x}" y="${y}" fill="${f}" font-size="${z}" text-anchor="middle">${s}</text>`;
  return `<svg class="bridge" viewBox="20 6 560 536" role="group" aria-label="Profit bridge in the shape of the Marginova logo. Illustrative figures: starting profit 480, costs minus 173, margin gained plus 273, finishing profit 580.">` +
    bar('a', 'service-management-reporting.html', 'Starting profit 480. See management reporting', 'M30 108H144V540H30Z', B, n(87, 160, '480', '#fff') + n(87, 496, 'Starting', '#fff', 21) + n(87, 520, 'profit', '#fff', 21)) +
    bar('b', 'service-variance-analysis.html', 'Costs minus 173. See variance and KPI analysis', 'M162 108L291 264V438L162 282Z', I, n(227, 284, '−173', K) + n(200, 400, 'Costs', K, 21)) +
    bar('c', 'service-financial-modelling.html', 'Margin gained plus 273. See financial modelling', 'M309 264L438 18V246L309 438Z', G, n(374, 244, '+273', K) + n(400, 372, 'Margin', K, 21) + n(400, 396, 'gained', K, 21)) +
    bar('d', 'service-budgeting-forecasting.html', 'Finishing profit 580. See budgeting and forecasting', 'M456 18H570V540H456Z', B, n(513, 70, '580', '#fff') + n(513, 496, 'Finishing', '#fff', 21) + n(513, 520, 'profit', '#fff', 21)) + '</svg>';
};

// Courses page: a report page marked up the way a teacher would.
export const lesson = () => {
  const row = (y, n, a, v, b) => `${ln(40, y - 27, 372, y - 27, b ? B : L, b ? 2 : 1)}${t(40, y, n, { z: 18, w: b ? 600 : 400 })}${t(262, y, a, { z: 18, a: 'end', w: b ? 600 : 400 })}${t(372, y, v, { z: 18, a: 'end', w: b ? 600 : 400 })}`;
  const pin = (x, y, n) => `<circle cx="${x}" cy="${y}" r="17" fill="${G}"/>${t(x, y + 6, n, { a: 'middle', z: 18, w: 600 })}`;
  const note = (y, h, n, a, b) => `<rect x="440" y="${y}" width="210" height="${h}" rx="10" fill="${I}"/>${t(458, y + 30, a, { z: 18, w: 600 })}${t(458, y + 54, b, { z: 16 })}`;
  return `<svg class="lesson" viewBox="0 0 660 470" role="img" aria-label="A monthly report with three teaching notes: start with the gap in revenue, see where it went, then explain the margin"><rect x="8" y="8" width="396" height="454" rx="12" fill="#fff"/>` +
    t(40, 56, 'Profit for the month', { z: 24, w: 600 }) + t(262, 92, 'Actual', { a: 'end', f: M }) + t(372, 92, 'vs budget', { a: 'end', f: M }) +
    row(130, 'Revenue', '1,240', '+60') + row(172, 'Cost of sales', '768', '−60') + row(214, 'Gross profit', '472', '0', 1) + row(256, 'Overheads', '324', '+3') + row(298, 'EBITDA', '148', '+3', 1) +
    t(40, 350, 'Gross margin', { f: M }) + r(40, 366, 332 * .4, 14, I) + r(40, 388, 332 * .381, 14, B) + t(40 + 332 * .4 + 12, 379, 'Budget 40.0%', { z: 14 }) + t(40 + 332 * .4 + 12, 401, 'Actual 38.1%', { z: 14, w: 600 }) +
    [[124, 88], [208, 208], [384, 328]].map(([y, n]) => `<path d="M404 ${y}C424 ${y} 420 ${n + 36} 440 ${n + 36}" fill="none" stroke="${G}" stroke-width="3"/>`).join('') +
    note(88, 74, 1, 'Find the good news', 'Sales beat budget by 60') + note(208, 74, 2, 'See where it went', 'Costs took all of it') + note(328, 74, 3, 'Say why', 'Margin fell by 1.9 points') +
    pin(404, 124, 1) + pin(404, 208, 2) + pin(404, 384, 3) + '</svg>';
};
