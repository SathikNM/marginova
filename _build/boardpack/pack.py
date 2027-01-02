"""Writes the sample board pack as HTML from model.py. print.cjs turns it into the PDF.
  python3 pack.py > /tmp/pack.html
"""
import html, sys
from model import *
M = model(); ac, bu, py, ab, bb, cf, bcf = (M[k] for k in 'ac bu py ab bb acf bc'.split())
W, N27 = weeks(M), y27(M)
S = lambda x, a=0, b=9: sum(x[a:b])
Q = lambda x: S(x, 6, 9)
FY = lambda x: sum(x)
LTM = lambda k: S(py[k], 9, 12) + S(ac[k])
n = lambda v: ('−' if r(v) < 0 else '') + f'{abs(r(v)):,}'
sg = lambda v: ('+' if r(v) > 0 else '') + n(v)
pc = lambda a, b, d=1: f'{100 * a / b:.{d}f}%'
sp = lambda v, d=1: ('' if round(abs(v), d) == 0 else '+' if v > 0 else '−') + f'{abs(v):.{d}f}'
esc = html.escape
BLUE, ICE, GOLD, INK, SOFT, LINE, GOOD, BAD, GREY = '#2158D9', '#A9BDEB', '#F0AE1B', '#0E1B3D', '#46527A', '#DCE4F6', '#12805C', '#C2373B', '#C6CCDC'
cls = lambda v: 'up' if r(v) > 0 else 'dn' if r(v) < 0 else ''
V = lambda v: f'<td class="{cls(v)}">{sg(v)}</td>'

# ---------- charts ----------
def t(x, y, s, a='middle', c='', fs=13, f=INK, w=400): return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" font-size="{fs}" fill="{f}" font-weight="{w}" class="{c}">{s}</text>'
def svg(w, h, body, label): return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">{body}</svg>'
def waterfall(items, w, h, label, lo=0, hi=None, names=2):
    """items: (name, value, kind) where kind is 'total' or 'step'. Names may hold | for a line break."""
    run, pts = 0, []
    for nm, v, k in items:
        a, b = (lo, v) if k == 'total' else (run, run + v); run = v if k == 'total' else run + v; pts.append((nm, v, k, a, b))
    hi = hi or max(max(p[3], p[4]) for p in pts) * 1.06
    base = h - 16 - 17 * names; Y = lambda v: base - (v - lo) / (hi - lo) * (base - 24); step = w / len(pts); bw = min(step * .62, 92); o = ''
    for i, (nm, v, k, a, b) in enumerate(pts):
        x = i * step + (step - bw) / 2; y0, y1 = sorted((Y(a), Y(b))); ht = max(y1 - y0, 2.5)
        col = BLUE if k == 'total' else GOOD if v >= 0 else BAD
        o += f'<rect x="{x:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{ht:.1f}" rx="3" fill="{col}"/>'
        if i < len(pts) - 1: o += f'<path d="M{x + bw:.1f} {Y(b):.1f}H{x + step:.1f}" stroke="#8A97BC" stroke-width="1"/>'
        o += t(x + bw / 2, y0 - 8, n(v) if k == 'total' else sg(v), fs=16, w=600, c='h')
        for j, part in enumerate(nm.split('|')): o += t(x + bw / 2, base + 21 + 16 * j, part, fs=13.5, f=INK if k == 'total' else SOFT, w=600 if k == 'total' else 400)
    return svg(w, h, o + f'<path d="M0 {base}H{w}" stroke="#8A97BC"/>', label)
def lines(series, xs, w, h, label, lo, hi, ticks, floor=None, pad=(46, 20), every=1, tf=n):
    """series: (values with None for gaps, colour, width, dash, {index: (text, dy)})"""
    L, R = pad; T, B = 16, h - 28; X = lambda i: L + i * (w - L - R) / (len(xs) - 1); Y = lambda v: B - (v - lo) / (hi - lo) * (B - T); o = ''
    for k in ticks: o += f'<path d="M{L} {Y(k):.1f}H{w - R}" stroke="{LINE}"/>' + t(L - 9, Y(k) + 4, tf(k), 'end', fs=12.5, f=SOFT)
    for i, x in enumerate(xs):
        if i % every == 0: o += t(X(i), h - 8, x, fs=12.5, f=SOFT)
    if floor: o += f'<path d="M{L} {Y(floor[0]):.1f}H{w - R}" stroke="{BAD}" stroke-width="1.6" stroke-dasharray="6 5"/>' + t(L + 6, Y(floor[0]) + 17, floor[1], 'start', fs=13, f=BAD, w=600)
    for v, c, sw, dash, tags in series:
        pt = [(X(i), Y(y)) for i, y in enumerate(v) if y is not None]
        o += f'<path d="M{" L".join(f"{a:.1f} {b:.1f}" for a, b in pt)}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{" stroke-dasharray=%r" % dash if dash else ""}/>'
        for i, (s, dy) in tags.items(): o += f'<circle cx="{X(i):.1f}" cy="{Y(v[i]):.1f}" r="5" fill="{c}" stroke="#fff" stroke-width="2"/>' + (t(X(i), Y(v[i]) + dy, s, fs=14, w=600, c='h') if i < len(xs) - 1 else t(X(i) + 10, Y(v[i]) + 5 + (dy if abs(dy) < 10 else 0), s, 'start', fs=14, w=600, c='h'))
    return svg(w, h, o, label)
def spark(v, goal=None, w=118, h=26):
    a = v + ([goal] if goal is not None else []); lo, hi = min(a), max(a); k = (hi - lo) or 1; X = lambda i: 4 + i * (w - 10) / (len(v) - 1); Y = lambda x: h - 5 - (x - lo) / k * (h - 10)
    o = f'<path d="M4 {Y(goal):.1f}H{w - 6}" stroke="{GREY}" stroke-width="1.5"/>' if goal is not None else ''
    return svg(w, h, o + f'<path d="M{" L".join(f"{X(i):.1f} {Y(x):.1f}" for i, x in enumerate(v))}" fill="none" stroke="{BLUE}" stroke-width="2"/><circle cx="{X(len(v) - 1):.1f}" cy="{Y(v[-1]):.1f}" r="3.2" fill="{BLUE}"/>', 'Nine-month trend')
def columns(groups, w, h, label, keys, hi, lo=0, dec=0):
    """groups: (name, [values]); keys: [(name, colour)]"""
    base = h - 26; step = w / len(groups); k = len(keys); bw = min((step * .72 - 2 * (k - 1)) / k, 46); o = ''
    for i, (nm, vs) in enumerate(groups):
        x0 = i * step + (step - bw * k - 2 * (k - 1)) / 2
        for j, v in enumerate(vs):
            ht = (v - lo) / (hi - lo) * (base - 22); x = x0 + j * (bw + 2)
            o += f'<path d="M{x:.1f} {base}v{-ht + 3:.1f}q0 -3 3 -3h{bw - 6:.1f}q3 0 3 3v{ht - 3:.1f}z" fill="{keys[j][1]}"/>' + t(x + bw / 2, base - ht - 7, f'{v:,.{dec}f}', fs=13, w=600, c='h')
        o += t(i * step + step / 2, h - 7, nm, fs=13.5, f=SOFT)
    return svg(w, h, o + f'<path d="M0 {base}H{w}" stroke="#8A97BC"/>', label)
key = lambda *k: '<p class="key">' + ''.join(f'<span><i style="background:{c}"></i>{s}</span>' for s, c in k) + '</p>'
def dot(s): return {'g': '<b class="st g"><svg viewBox="0 0 12 12"><path d="M2.5 6.4l2.4 2.4 4.6-5"/></svg>On track</b>', 'a': '<b class="st a"><svg viewBox="0 0 12 12"><path d="M6 2.4v4.4M6 9.3v.3"/></svg>Watch</b>', 'r': '<b class="st r"><svg viewBox="0 0 12 12"><path d="M3 3l6 6M9 3l-6 6"/></svg>Off track</b>'}[s]
def table(head, rows, c='', widths=None):
    col = '<colgroup>' + ''.join(f'<col style="width:{x}">' for x in widths) + '</colgroup>' if widths else ''
    return f'<table class="{c}">{col}<thead><tr>' + ''.join(f'<th class="l">{h[1:]}</th>' if h[:1] == '~' else f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table>'
def tr(name, cells, c=''): return f'<tr class="{c}"><th>{name}</th>' + ''.join(x if str(x).startswith('<td') else f'<td>{x}</td>' for x in cells) + '</tr>'
ul = lambda *x: '<ul>' + ''.join(f'<li>{i}</li>' for i in x) + '</ul>'
def box(h, body, c=''): return f'<div class="box {c}"><h3>{h}</h3>{body}</div>'

# ---------- figures used in the words ----------
e9, eb9 = S(ac['ebitda']), S(bu['ebitda']); rv9, rvb9 = S(ac['rev']), S(bu['rev'])
gm = lambda s, a, b: 100 * S(s['gp'], a, b) / S(s['rev'], a, b)
P = pvm(bu, ac, 0, 9); EF = ['vol', 'mix', 'price', 'cost']
PR = []
for d in range(3):
    x = [r(P[d][k]) for k in EF]; gap = P[d]['total'] - sum(x)
    if gap: i = max(range(4), key=lambda i: (P[d][EF[i]] - x[i]) * gap); x[i] += gap
    PR.append(x)
VOL, MIX, PRICE, COST = (sum(x[i] for x in PR) for i in range(4))
OV = [S(bu['dopex'][i]) - S(ac['dopex'][i]) for i in range(5)]
assert VOL + MIX + PRICE + COST + sum(OV) == e9 - eb9
days = lambda bal, flow, m, prev: 91 * bal[m] / sum((prev + flow)[m + 1:m + 4])
dso = [days(ab['ar'], ac['rev'], m, py['rev'][-3:]) for m in range(12)]; dio = [days(ab['inv'], ac['cos'], m, py['cos'][-3:]) for m in range(12)]; dpo = [days(ab['ap'], ac['cos'], m, py['cos'][-3:]) for m in range(12)]
dsob = [days(bb['ar'], bu['rev'], m, py['rev'][-3:]) for m in range(12)]; diob = [days(bb['inv'], bu['cos'], m, py['cos'][-3:]) for m in range(12)]; dpob = [days(bb['ap'], bu['cos'], m, py['cos'][-3:]) for m in range(12)]
cash, cashb = ab['cash'][8], bb['cash'][8]
nd = lambda b, m: b['debt'][m] - b['cash'][m]
LE = LTM('ebitda'); lev = nd(ab, 8) / LE; fe, fbe = FY(ac['ebitda']), FY(bu['ebitda']); levd = nd(ab, 11) / fe; levb = nd(bb, 11) / fbe
dscr = lambda e, tax, i, rep: (e - tax) / (i + rep)
ds9 = dscr(LE, LTM('tax'), LTM('int'), 800); dsd = dscr(fe, FY(ac['tax']), FY(ac['int']), 800); dsb = dscr(*(S(py[k], 9, 12) + S(bu[k]) for k in ('ebitda', 'tax', 'int')), 800)
cases12 = ac['units'][1][10] + ac['units'][1][11]; p0, c0 = .411, .283; p1 = p0 * 1.04; LOSS = .03
price26 = cases12 * ((1 - LOSS) * (p1 - c0) - (p0 - c0)); pricefy = FY(ac['units'][1]) * ((1 - LOSS) * (p1 - c0) - (p0 - c0)); breakeven = 1 - (p0 - c0) / (p1 - c0)
perday = Q(ac['rev']) / 91; freed = 6 * perday
W['L']['bt'] = [a + b for a, b in zip(W['L']['tax'], W['L']['bank'])]
lowwk = min(range(13), key=lambda i: W['cash'][i]); lowlate = min(W['late'])
B, H, LO = N27['base'], N27['high'], N27['low']
ocf9 = S(cf['ocf']); wc9 = S(cf['dar']) + S(cf['dinv']) + S(cf['dap']) + S(cf['daccr'])
over = 100 * S(ac['opex']) / rv9; overb = 100 * S(bu['opex']) / rvb9
srv = lambda s: 100 * S(s['drev'][2]) / S(s['rev'])
facts = dict(e9=e9, eb9=eb9, rv=(rv9, rvb9), lev=lev, levd=levd, ds9=ds9, dsd=dsd, price26=price26, pricefy=pricefy, be=breakeven, freed=freed, low=(lowwk + 1, W['cash'][lowwk], lowlate), pvm=(VOL, MIX, PRICE, COST, OV), wc9=wc9, dso=dso[8], dio=dio[8], dpo=dpo[8])
print(facts, file=sys.stderr)

# ---------- pages ----------
STEPS = [('Results', 'How did we do?'), ('Reasons', 'Why did profit fall behind?'), ('Cash', 'Is our cash safe?'), ('Outlook', 'Where are we heading?'), ('Decisions', 'What must we decide?')]
pages = []
def page(step, q, title, body, nxt='', c=''): pages.append((step, q, title, body, nxt, c))

tile = lambda nm, v, sub, st: f'<div class="tile"><p>{nm}</p><b>{v}</b><span>{sub}</span>{dot(st)}</div>'

page(0, 'The meeting on one page', 'Five questions, in the order the board needs them', f'''<ol class="road">{''.join(f'<li><a href="#p{p}"><i>{i + 1}</i><div><h3>{STEPS[i][1]}</h3><p>{a}</p></div><dl><div><dt>Pages</dt><dd>{pg}</dd></div><div><dt>Leads</dt><dd>{who}</dd></div><div><dt>Time</dt><dd>{mins} min</dd></div></dl></a></li>' for i, (p, a, pg, who, mins) in enumerate([
  (5, f'Revenue is {pc(rv9 - rvb9, rvb9)} above budget for nine months, and EBITDA is {pc(eb9 - e9, eb9)} below.', '5 to 8', 'CEO', 15),
  (9, f'Supplier costs and lower prices took {n(-COST - PRICE)}. Higher volume gave back {VOL}.', '9 to 11', 'CFO', 20),
  (12, f'Cash is {n(cash)}, only {cash - MINCASH} above the minimum, because customers pay {r(dso[8] - dsob[8])} days later than planned.', '12 to 16', 'CFO', 20),
  (17, f'The year should finish with EBITDA of {n(fe)}, which is {n(fbe - fe)} below budget. 2027 recovers if prices move.', '17 to 19', 'CEO and CFO', 20),
  (20, 'Four approvals: a price rise, a credit policy, a pause on one project and the 2027 budget.', '20 to 23', 'Chair', 45)]))}</ol>
<p class="note">Papers taken as read: 120 minutes in total. Conflicts of interest and the minutes of 23 July 2026 come first. Money is in US$ thousands unless a page says otherwise.</p>''', 'the result in one page')

page(0, 'Executive summary', 'Sales are ahead of budget, but profit and cash are behind', f'''<div class="tiles">{tile('Revenue, 9 months', n(rv9), f'{sp(100 * (rv9 / rvb9 - 1))}% against budget', 'g')}{tile('Gross margin', f'{gm(ac, 0, 9):.1f}%', f'Budget {gm(bu, 0, 9):.1f}%', 'r')}{tile('EBITDA, 9 months', n(e9), f'{sg(e9 - eb9)} against budget', 'r')}{tile('Cash at 30 September', n(cash), f'Budget {n(cashb)}, minimum {MINCASH}', 'r')}{tile('Net debt to EBITDA', f'{lev:.2f}x', f'Bank limit {COV}x', 'a')}{tile('Full-year EBITDA', n(fe), f'Budget {n(fbe)}', 'r')}</div>
<div class="three">{box('What happened', ul(f'Revenue grew {pc(rv9 - S(py["rev"]), S(py["rev"]), 0)} on last year and beat budget by {n(rv9 - rvb9)}, led by Equipment.', f'Gross margin fell from {gm(ac, 0, 3):.1f}% in the first quarter to {gm(ac, 6, 9):.1f}% in the third.', f'Cash fell by {n(OPEN["cash"] - cash)} since January. The budget expected a rise of {n(cashb - OPEN["cash"])}.'))}
{box('Why it happened', ul(f'Consumables suppliers raised prices from April, and we did not pass it on. That cost {n(-PR[1][3])}.', f'Discounts and lower prices cost a further {n(-PRICE)}.', f'Customers take {dso[8]:.0f} days to pay against a plan of {dsob[8]:.0f}, and stock is {r(dio[8] - diob[8])} days higher.'))}
{box('What we ask of the board', '<ol>' + ''.join(f'<li>{x}</li>' for x in ['Approve a 4% price rise on Consumables from 1 November.', 'Approve a credit policy that brings customer days down to 48.', 'Hold stage 2 of the warehouse project until debt falls.', 'Approve the 2027 budget.']) + '</ol>', 'ask')}</div>''', 'what we promised in July')

page(0, 'Actions from the last meeting', 'We finished four of seven July actions, and the two missed ones cost us margin and cash', table(['Action agreed on 23 July 2026', 'Owner', 'Due', 'Status', 'What happened'], [f'<tr><th>{a}</th><td>{b}</td><td>{c}</td><td>{dot(d) if d != "d" else "<b class=" + chr(34) + "st g" + chr(34) + "><svg viewBox=" + chr(34) + "0 0 12 12" + chr(34) + "><path d=" + chr(34) + "M2.5 6.4l2.4 2.4 4.6-5" + chr(34) + "/></svg>Done</b>"}</td><td>{e}</td></tr>' for a, b, c, d, e in [
  ('Get quotes from two more Consumables suppliers', 'Operations', '31 Aug', 'd', 'Two quotes received. The best one is 2% below our current cost, from January.'),
  ('Move credit control into Finance', 'CFO', '31 Aug', 'd', 'Moved on 17 August. One person now owns collections.'),
  ('Finish stage 1 of the warehouse project', 'Operations', '30 Sep', 'd', 'Live since 21 September, 10 over its budget of 280.'),
  ('Review the insurance cover', 'CFO', '30 Sep', 'd', 'Renewed at the same price, with cyber cover added.'),
  ('Put one person in charge of discounts', 'Sales', '31 Aug', 'r', 'Not done. Three people can still approve a discount. See decision 1.'),
  ('Bring overdue accounts below 1,000', 'CFO', '30 Sep', 'r', 'Overdue accounts are 1,281. Two hospital groups owe half of it. See decision&nbsp;2.'),
  ('Hire a service engineer', 'Operations', '31 Oct', 'a', 'Offer made on 2 October. Start expected in November.')]], 'txt', ['28%', '9%', '7%', '11%', '45%']), 'did we do what we planned this year?', 'air')

otd = [96.1, 95.8, 95.4, 94.9, 94.2, 93.6, 92.8, 92.1, 91.6]; ren = [93.5, 93.2, 93.4, 93.0, 92.7, 92.9, 92.6, 92.4, 92.3]
m9 = lambda num, den: [100 * a / b for a, b in zip(num[:9], den[:9])]
revhead = lambda s, h: 1000 * 0 + S(s['rev']) / h
def kp(name, a, b, p, trend, goal, st, grp=''): return f'<tr><th>{name}</th><td><b>{a}</b></td><td>{b}</td><td>{p}</td><td class="sp">{spark(trend, goal)}</td><td>{dot(st)}</td></tr>'
grp = lambda s: f'<tr class="grp"><th colspan="6">{s}</th></tr>'
kh = ['', 'Actual', 'Budget', 'Last year', '9 months', 'Status']
left = [grp('Growth and profit'), kp('Revenue growth on last year', pc(rv9 - S(py['rev']), S(py['rev'])), pc(rvb9 - S(py['rev']), S(py['rev'])), 'n/a', [100 * (a / b - 1) for a, b in zip(ac['rev'][:9], py['rev'])], None, 'g'),
  kp('Gross margin', f'{gm(ac, 0, 9):.1f}%', f'{gm(bu, 0, 9):.1f}%', f'{gm(py, 0, 9):.1f}%', m9(ac['gp'], ac['rev']), gm(bu, 0, 9), 'r'), kp('EBITDA margin', pc(e9, rv9), pc(eb9, rvb9), pc(S(py['ebitda']), S(py['rev'])), m9(ac['ebitda'], ac['rev']), 100 * eb9 / rvb9, 'r'),
  kp('Overheads to revenue', f'{over:.1f}%', f'{overb:.1f}%', pc(S(py['opex']), S(py['rev'])), m9(ac['opex'], ac['rev']), overb, 'g'), kp('Service share of revenue', f'{srv(ac):.1f}%', f'{srv(bu):.1f}%', f'{srv(py):.1f}%', m9(ac['drev'][2], ac['rev']), srv(bu), 'a'),
  grp('Customers and service'), kp('Deliveries on time', '91.6%', '95.0%', '95.3%', otd, 95, 'r'), kp('Service contracts renewed', '92.3%', '92.0%', '91.5%', ren, 92, 'g')]
right = [grp('Cash and debt'), kp('Days customers take to pay', f'{dso[8]:.0f}', f'{dsob[8]:.0f}', '46', dso[:9], dsob[8], 'r'), kp('Days of stock', f'{dio[8]:.0f}', f'{diob[8]:.0f}', '51', dio[:9], diob[8], 'a'), kp('Days we take to pay suppliers', f'{dpo[8]:.0f}', f'{dpob[8]:.0f}', '40', dpo[:9], dpob[8], 'a'),
  kp('EBITDA turned into cash', pc(ocf9, e9, 0), pc(S(bcf['ocf']), eb9, 0), '94%', [100 * S(cf['ocf'], 0, m + 1) / S(ac['ebitda'], 0, m + 1) for m in range(9)], 100 * S(bcf['ocf']) / eb9, 'r'), kp('Net debt to EBITDA', f'{lev:.2f}x', '1.68x', '2.23x', [nd(ab, m) / (S(py['ebitda'], m + 1, 12) + S(ac['ebitda'], 0, m + 1)) for m in range(9)], None, 'a'),
  grp('People'), kp('Headcount', '46', '47', '44', [45, 45, 45, 45, 45, 45, 46, 46, 46], 47, 'g'), kp('Staff leaving, yearly rate', '9%', '12%', '13%', [8, 8, 9, 9, 10, 10, 9, 9, 9], 12, 'g')]
levb9 = nd(bb, 8) / (S(py['ebitda'], 9, 12) + eb9); levpy = (5600 - OPEN['cash']) / FY(py['ebitda'])
right = [x.replace('1.68x', f'{levb9:.2f}x').replace('2.23x', f'{levpy:.2f}x') for x in right]
OFF = {4: 'Four', 5: 'Five', 6: 'Six'}[sum(x.count('Off track') for x in left + right)]; assert sum(x.count('class="st') for x in left + right) == 14
page(1, STEPS[0][1], f'{OFF} of the 14 key measures are off track, and all but one of them are about margin or cash', f'<div class="two kpi">{table(kh, left)}{table(kh, right)}</div><p class="note">Nine months to September 2026. The blue line is the monthly trend and the grey line is the budget. Last year’s net debt to EBITDA is at 31 December 2025.</p>', 'the profit and loss account behind these measures')

def plrow(nm, k, sgn=1, c='', f=None):
    f = f or (lambda s: s[k]); o = []
    for a, b in ((6, 9), (0, 9)):
        A, Bu, L = (S(f(x), a, b) for x in (ac, bu, py)); o += [n(A), n(Bu), V(sgn * (A - Bu)), f'<td>{sp(100 * (A / Bu - 1))}%</td>', f'<td class="mut{" gap" if a else ""}">{n(L)}</td>']
    return tr(nm, o, c)
plt = [plrow(DIV[i], '', c='sub', f=lambda s, i=i: s['drev'][i]) for i in range(3)] + [plrow('Revenue', 'rev', c='sum'), plrow('Cost of sales', 'cos', -1), plrow('Gross profit', 'gp', c='sum')] + [plrow(o, '', -1, 'sub', lambda s, i=i: s['dopex'][i]) for i, o in enumerate(OPEX)] + [plrow('Overheads', 'opex', -1, 'sum'), plrow('EBITDA', 'ebitda', c='sum key2'), plrow('Depreciation', 'da', -1, 'sub'), plrow('Interest', 'int', -1, 'sub'), plrow('Tax', 'tax', -1, 'sub'), plrow('Net profit', 'np', c='sum')]
page(1, STEPS[0][1], f'The third quarter made the gap: EBITDA was {n(Q(bu["ebitda"]) - Q(ac["ebitda"]))} below budget in three months', '<table class="pl"><thead><tr><th></th><th colspan="5" class="c gap">Third quarter, July to September</th><th colspan="5" class="c">Nine months, January to September</th></tr><tr><th></th>' + '<th>Actual</th><th>Budget</th><th>Effect</th><th>Change</th><th class="gap">Last year</th><th>Actual</th><th>Budget</th><th>Effect</th><th>Change</th><th>Last year</th>' + '</tr></thead><tbody>' + ''.join(plt) + '</tbody></table><p class="note">“Effect” is the effect on profit: plus is good and minus is bad. “Change” compares actual with budget.</p>', 'which part of the business moved')

def divcard(d, say):
    A, Bx, L = (S(x['drev'][d]) for x in (ac, bu, py)); g = lambda s, a=0, b=9: 100 * S(s['dgp'][d], a, b) / S(s['drev'][d], a, b)
    return f'''<div class="box"><h3>{DIV[d]}</h3><div class="mini"><div><p>Revenue</p><b>{n(A)}</b><span class="{cls(A - Bx)}">{sg(A - Bx)} against budget</span></div><div><p>Gross margin</p><b>{g(ac):.1f}%</b><span class="{cls((g(ac) - g(bu)) * 10)}">{sp(g(ac) - g(bu))} points</span></div></div>
{lines([(bu['drev'][d][:9], ICE, 2.5, '', {}), (ac['drev'][d][:9], BLUE, 3, '', {8: (n(ac['drev'][d][8]), -12)})], MON[:9], 366, 200, f'{DIV[d]} monthly revenue', *{0: (350, 600, [400, 500, 600]), 1: (800, 1000, [800, 900, 1000]), 2: (280, 360, [280, 320, 360])}[d], pad=(40, 40), every=2)}<p class="say">{say}</p></div>'''
page(1, STEPS[0][1], 'Equipment drives the growth, but Consumables lost most of the margin', key(('Actual', BLUE), ('Budget', ICE)) + '<div class="three">' + divcard(0, f'We sold {S(ac["units"][0]) - S(bu["units"][0])} more units than planned, at prices {pc(12 - S(ac["drev"][0]) / S(ac["units"][0]), 12)} lower.') + divcard(1, f'Revenue is on budget, but gross profit is {n(S(bu["dgp"][1]) - S(ac["dgp"][1]))} below it. Cost per case is up {pc(S(ac["dcos"][1]) / S(ac["units"][1]) - .27, .27)}.') + divcard(2, f'We have {ac["units"][2][8]} contracts against a plan of {bu["units"][2][8]}. One engineer post is empty, so new contracts start late.') + '</div><p class="note">Monthly revenue. Each chart has its own scale and does not start at zero.</p>', 'whether customers and the team are in good shape')

top = [('Hospital group A', 11.2), ('Hospital group B', 8.4), ('Clinic network C', 6.1), ('Care home group D', 4.6), ('Public tender E', 3.9)]
bars = ''.join(f'<div class="hb"><span>{a}</span><i style="width:{b * 17}px"></i><b>{b}%</b></div>' for a, b in top)
team = [('Service engineers', 13, 14), ('Warehouse and delivery', 12, 12), ('Sales', 9, 9), ('Finance and admin', 6, 6), ('Purchasing', 3, 3), ('Management', 3, 3)]
page(1, STEPS[0][1], 'Customers stay with us, but late deliveries are rising and two customers carry a fifth of sales', f'''<div class="three"><div class="box"><h3>Our five largest customers</h3><p class="cap">Share of nine-month revenue</p>{bars}<p class="say">The top five are {sum(b for _, b in top):.1f}% of revenue. Groups A and B are 19.6%, and they owe half of what is overdue.</p></div>
<div class="box"><h3>Deliveries on time</h3><p class="cap">Share of orders, %</p>{lines([(otd, BLUE, 3, '', {0: ('96.1', -12), 8: ('91.6', 0)})], MON[:9], 366, 250, 'Deliveries on time fell from 96.1% to 91.6%', 88, 98, [88, 92, 96], (95, 'Target 95'), pad=(36, 42), every=2)}<p class="say">Late supplier loads force us to split orders. That also explains the delivery overspend on page 11.</p></div>
<div class="box"><h3>Our team</h3>{table(['', 'Now', 'Budget'], [tr(a, [b, V(0).replace(">0<", f">{c}<")]) for a, b, c in team] + [tr('Total', [sum(x[1] for x in team), sum(x[2] for x in team)], 'sum')])}<p class="say">One injury led to lost time this year, in May. The warehouse layout has been changed since.</p></div></div>''', 'why higher sales did not bring higher profit', 'air')

page(2, STEPS[1][1], f'Higher supplier costs took {n(-COST)} and lower prices {n(-PRICE)}, more than volume could give back', f'''{waterfall([('Budget|EBITDA', eb9, 'total'), ('Volume', VOL, 's'), ('Product|mix', MIX, 's'), ('Selling|prices', PRICE, 's'), ('Supplier|costs', COST, 's'), ('Delivery and|warehouse', OV[1], 's'), ('Sales and|marketing', OV[2], 's'), ('Other|overheads', OV[0] + OV[3] + OV[4], 's'), ('Actual|EBITDA', e9, 'total')], 1168, 330, 'Bridge from budget EBITDA to actual EBITDA for nine months', lo=1400, hi=2030)}
<div class="three" style="margin-top:16px">{box('What helped', f'<p>Higher Equipment volume, and {OV[2]} less spending on marketing. Part of that saving is timing: two trade fairs moved to the fourth quarter.</p>')}{box('What hurt', f'<p>Consumables suppliers have raised prices by about 5% since April. We absorbed all of it.</p>')}{box('What it means', f'<p>The gap is not a one-off. At September’s prices and costs, Consumables earns 31.1% against a budget of 35.7%.</p>')}</div><p class="note">Nine months to September 2026. The chart starts at 1,400 to make the steps visible.</p>''', 'the same gap, product by product')

heat = lambda v: f'<td style="background:{"rgba(18,128,92,%.2f)" % min(.34, abs(v) / 420) if v > 0 else "rgba(194,55,59,%.2f)" % min(.38, abs(v) / 380) if v < 0 else "none"}">{sg(v)}</td>'
unit = [(S(s['units'][d]), S(s['drev'][d]) * 1000 / S(s['units'][d]), S(s['dcos'][d]) * 1000 / S(s['units'][d])) for s in (bu, ac) for d in range(3)]
page(2, STEPS[1][1], f'Consumables lost {n(-sum(PR[1]))}, more than the whole fall of {n(S(bu["gp"]) - S(ac["gp"]))} in gross profit', f'''<div class="wide"><div>{table(['Effect on gross profit', 'Budget', 'Volume', 'Mix', 'Price', 'Cost', 'Actual', 'Change'], [tr(DIV[d], [n(S(bu['dgp'][d]))] + [heat(v) for v in PR[d]] + [n(S(ac['dgp'][d])), V(sum(PR[d]))]) for d in range(3)] + [tr('Total', [n(S(bu['gp']))] + [sg(v) for v in (VOL, MIX, PRICE, COST)] + [n(S(ac['gp'])), V(S(ac['gp']) - S(bu['gp']))], 'sum')], 'big')}
<h3 style="margin:30px 0 8px">What is behind it, per unit in US$</h3>{table(['', 'Units sold', 'Budget', 'Price', 'Budget', 'Change', 'Unit cost', 'Budget', 'Change'], [tr(DIV[d] + {0: ' (unit)', 1: ' (case)', 2: ' (contract, a month)'}[d], [n(unit[d + 3][0]), n(unit[d][0]), n(unit[d + 3][1]), n(unit[d][1]), f'{sp(100 * (unit[d + 3][1] / unit[d][1] - 1))}%', n(unit[d + 3][2]), n(unit[d][2]), f'{sp(100 * (unit[d + 3][2] / unit[d][2] - 1))}%']) for d in range(3)])}</div>
{box('How to read it', ul('<b>Volume:</b> we sold more or less, at budget margin.', '<b>Mix:</b> we sold more of what earns less. Equipment earns 28%, Service 58%.', '<b>Price:</b> we charged more or less than planned.', '<b>Cost:</b> each unit cost us more or less than planned.') + f'<p class="say"><b>The one to fix:</b> price and cost in Consumables, worth {n(-PR[1][2] - PR[1][3])} in nine months.</p>')}</div><p class="note">Nine months to September 2026, rounded to whole thousands. Service contracts are counted in contract months.</p>''', 'whether overheads are under control', 'air')

why = ['On budget. An empty engineer post offsets a higher pay award from July.', 'Split deliveries and overtime. This continues until suppliers deliver on time.', 'Two trade fairs moved to the fourth quarter. About half of the saving will be spent.', 'On budget. The lease is fixed until 2029.', 'Cyber cover and two extra software licences. This is permanent.']; kind = ['On plan', 'Continues', 'Partly timing', 'On plan', 'Permanent']
page(2, STEPS[1][1], f'Overheads are {n(-sum(OV))} over budget, so cost control alone will not close the gap', f'''{table(['Overheads, nine months', 'Actual', 'Budget', 'Effect', 'Change', 'Last year', '~Type', '~Reason'], [f'<tr><th>{OPEX[i]}</th><td>{n(S(ac["dopex"][i]))}</td><td>{n(S(bu["dopex"][i]))}</td>{V(OV[i])}<td>{sp(100 * (S(ac["dopex"][i]) / S(bu["dopex"][i]) - 1))}%</td><td class="mut">{n(S(py["dopex"][i]))}</td><td class="l">{kind[i]}</td><td class="l">{why[i]}</td></tr>' for i in range(5)] + [f'<tr class="sum"><th>Total</th><td>{n(S(ac["opex"]))}</td><td>{n(S(bu["opex"]))}</td>{V(sum(OV))}<td>{sp(100 * (S(ac["opex"]) / S(bu["opex"]) - 1))}%</td><td class="mut">{n(S(py["opex"]))}</td><td></td><td></td></tr>'], 'over', ['19%', '7%', '7%', '7%', '7%', '8%', '10%', '35%'])}
<div class="two" style="margin-top:26px">{box('Delivery and warehouse: spending above budget, by quarter', columns([(f'Quarter {i + 1}', [S(ac['dopex'][1], 3 * i, 3 * i + 3) - S(bu['dopex'][1], 3 * i, 3 * i + 3)]) for i in range(3)], 500, 122, 'Delivery overspend by quarter', [('', BAD)], 31))}
{box('What it means', f'<p>Overheads take {over:.1f}% of revenue, better than last year’s {100 * S(py["opex"]) / S(py["rev"]):.1f}%. The profit problem sits in gross margin.</p><p>Delivery is the one line to act on. It is {pc(-OV[1], S(bu["dopex"][1]))} over budget, and the gap has grown every quarter.</p>')}</div>''', 'what this did to our cash')

page(3, STEPS[2][1], f'Customer bills and stock took {n(-S(cf["dar"]) - S(cf["dinv"]))} of cash, and suppliers gave back only {n(S(cf["dap"]) + S(cf["daccr"]))}', f'''{waterfall([('Cash|1 January', OPEN['cash'], 'total'), ('EBITDA', e9, 's'), ('Customers|owe us more', S(cf['dar']), 's'), ('More|stock', S(cf['dinv']), 's'), ('We owe|more', S(cf['dap']) + S(cf['daccr']), 's'), ('Tax and|interest', S(cf['tax']) + S(cf['int']), 's'), ('Equipment|and projects', S(cf['capex']), 's'), ('Loan|repaid', S(cf['repay']), 's'), ('Dividend', S(cf['div']), 's'), ('Cash|30 September', cash, 'total')], 1168, 290, 'Cash from 1 January to 30 September')}
<div class="wide" style="margin-top:14px">{table(['Nine months', 'Actual', 'Budget', 'Effect on cash'], [tr(a, [n(x), n(y), V(x - y)], c) for a, x, y, c in [('EBITDA', e9, eb9, ''), ('Customers, stock and suppliers', wc9, S(bcf['ocf']) - eb9, ''), ('Operating cash', ocf9, S(bcf['ocf']), 'sum'), ('Tax, interest, projects, loan, dividend', S(cf['net']) - ocf9, S(bcf['net']) - S(bcf['ocf']), ''), ('Change in cash', S(cf['net']), S(bcf['net']), 'sum')]])}{box('What it means', f'<p>Cash is {n(cashb - cash)} below budget. Lower EBITDA explains {n(eb9 - e9)} of that, and slower customers and higher stock explain most of the rest.</p>')}</div>''', 'where that cash is stuck')

AGE = [('Not due yet', 1770), ('1 to 30 days late', 560), ('31 to 60 days late', 368), ('61 to 90 days late', 212), ('More than 90 days late', 141)]
assert sum(x[1] for x in AGE) == ab['ar'][8]; late_ = ab['ar'][8] - AGE[0][1]; assert late_ == 1281
debt = [('Hospital group A', 412, 58), ('Hospital group B', 229, 47), ('Public tender E', 148, 83), ('Clinic network C', 96, 39), ('Care home group D', 51, 22)]
page(3, STEPS[2][1], f'{n(late_)} is overdue, and two hospital groups owe half of it', f'''<div class="three"><div class="box"><h3>Days it takes to turn stock into cash</h3>{table(['', 'Sep 26', 'Budget', 'Dec 25'], [tr('Stock is held', [f'{dio[8]:.0f}', f'{diob[8]:.0f}', '52']), tr('Customers pay after', [f'{dso[8]:.0f}', f'{dsob[8]:.0f}', '47']), tr('We pay suppliers after', [f'−{dpo[8]:.0f}', f'−{dpob[8]:.0f}', '−40']), tr('Cash is tied up for', [f'{r(dio[8]) + r(dso[8]) - r(dpo[8])}', f'{r(diob[8]) + r(dsob[8]) - r(dpob[8])}', '59'], 'sum')])}<p class="say">Each customer day is worth {perday:.0f} of cash. Going from {dso[8]:.0f} days to 48 would release about {r(freed / 10) * 10}.</p></div>
<div class="box"><h3>Customer bills by age</h3><p class="cap">Total {n(ab['ar'][8])} at 30 September</p>{''.join(f'<div class="hb ag"><span>{a}</span><i style="width:{v / 1770 * 128:.0f}px;background:{ICE if i == 0 else BLUE if i < 3 else BAD}"></i><b>{n(v)}</b></div>' for i, (a, v) in enumerate(AGE))}<p class="say">{pc(late_, ab['ar'][8], 0)} is past its due date. We hold a provision of 60 against the bills that are more than 90 days late.</p></div>
<div class="box"><h3>Who owes the overdue amount</h3>{table(['', 'Overdue', 'Average days late'], [tr(a, [n(b), c]) for a, b, c in debt] + [tr('All other customers', [n(late_ - sum(x[1] for x in debt)), 19]), tr('Total', [n(late_), ''], 'sum')])}<p class="say">Groups A and B pay late because our invoices miss their order numbers. 31 invoices were returned in the quarter.</p></div></div>
<p class="note">Customer days use the last three months of revenue. Stock and supplier days use the last three months of cost of sales.</p>''', 'the full balance sheet', 'air')

def bsrow(nm, f, c='', eff=None): A, Bx, O = f(ab, 8), f(bb, 8), f({k: [v] * 12 for k, v in OPEN.items()}, 8); return tr(nm, [n(A), n(Bx), sg(A - Bx) if A != Bx else '0', n(O)], c)
g = lambda *k: lambda b, m: sum(b[x][m] for x in k)
page(3, STEPS[2][1], 'The balance sheet grew on customers’ bills and stock, paid for with our cash', f'''<div class="wide">{table(['', '30 Sep 2026', 'Budget', 'Difference', '31 Dec 2025'], [bsrow('Equipment and vehicles', g('fa')), bsrow('Stock', g('inv')), bsrow('Owed by customers', g('ar')), bsrow('Cash', g('cash')), bsrow('Total assets', g('fa', 'inv', 'ar', 'cash'), 'sum'), bsrow('Owed to suppliers', g('ap')), bsrow('Other amounts owed', g('accr')), bsrow('Bank loan', g('debt')), bsrow('Total owed', g('ap', 'accr', 'debt'), 'sum'), bsrow('Shareholders’ equity', g('eq'), 'sum key2')], 'big')}
<div>{box('What changed since December', ul(f'Customers owe {n(ab["ar"][8] - OPEN["ar"])} more and stock is {n(ab["inv"][8] - OPEN["inv"])} higher.', f'Suppliers funded {n(ab["ap"][8] - OPEN["ap"])} of it. Our cash and profit funded the rest.', f'The bank loan fell by 600, as agreed.', f'Equity rose by {n(ab["eq"][8] - OPEN["eq"])}: net profit of {n(S(ac["np"]))} less a dividend of 150.'))}
<div class="mini" style="margin-top:26px"><div><p>Current ratio</p><b>{(ab['inv'][8] + ab['ar'][8] + cash) / (ab['ap'][8] + ab['accr'][8] + 800):.2f}</b><span>December 2025: {(OPEN['inv'] + OPEN['ar'] + OPEN['cash']) / (OPEN['ap'] + OPEN['accr'] + 800):.2f}</span></div><div><p>Equity to total assets</p><b>{pc(ab['eq'][8], g('fa', 'inv', 'ar', 'cash')(ab, 8), 0)}</b><span>December 2025: {pc(OPEN['eq'], OPEN['fa'] + OPEN['inv'] + OPEN['ar'] + OPEN['cash'], 0)}</span></div></div></div></div><p class="note">Current ratio is stock, customers and cash divided by suppliers, other amounts owed and the 800 of loan due within a year.</p>''', 'whether cash lasts through December', 'air')

page(3, STEPS[2][1], f'Cash stays above {MINCASH} for 13 weeks, but late payments would break the limit in week 13', f'''{key(('Forecast', BLUE), (f'If {LATE:.0%} of receipts arrive a week late', GOLD))}{lines([(W['late'], GOLD, 2.5, '', {12: (n(W['late'][-1]), 5)}), (W['cash'], BLUE, 3, '', {8: (n(W['cash'][8]), -14), 12: (n(W['cash'][-1]), -4), 11: (n(W['cash'][11]), -12)})], [str(i + 1) for i in range(13)], 1168, 196, 'Cash by week', 350, 1050, [400, 600, 800, 1000], (MINCASH, f'Minimum {MINCASH}'), pad=(50, 50))}
<table class="wk"><thead><tr><th>Week</th>{''.join(f'<th>{i + 1}</th>' for i in range(13))}<th>Total</th></tr></thead><tbody>{''.join(f'<tr class="{c}"><th>{a}</th>' + ''.join(f'<td>{n(x) if x else ""}</td>' for x in v) + f'<td>{tot}</td></tr>' for a, v, c, tot in [('From customers', W['L']['rec'], '', n(sum(W['L']['rec'])))] + [(a, W['L'][k], '', n(sum(W['L'][k]))) for a, k in [('Suppliers', 'sup'), ('Payroll', 'pay'), ('Other overheads', 'ovh'), ('Projects', 'cap'), ('Tax, loan and interest', 'bt')]] + [('Net change', W['net'], 'sum', n(sum(W['net']))), ('Closing cash', W['cash'], 'sum key2', '')])}</tbody></table>
<p class="say" style="margin-top:12px">Payroll, interest and the loan instalment all fall in week 13. The forecast leaves {W['cash'][-1] - MINCASH} to spare. Decisions 2 and 3 widen that gap.</p><p class="note">Week 1 starts on 1 October 2026. Week 13 includes 31 December. Opening cash is {n(cash)}.</p>''', 'whether the bank will be comfortable')

def gauge(val, lim, hi, better):  # a scale with the allowed side tinted
    w = 520; X = lambda v: v / hi * w; ok = f'<rect x="0" y="34" width="{X(lim):.0f}" height="16" rx="3" fill="#CFE8DE"/><rect x="{X(lim) + 2:.0f}" y="34" width="{w - X(lim) - 2:.0f}" height="16" rx="3" fill="#F4D3D4"/>' if better == 'low' else f'<rect x="0" y="34" width="{X(lim) - 2:.0f}" height="16" rx="3" fill="#F4D3D4"/><rect x="{X(lim):.0f}" y="34" width="{w - X(lim):.0f}" height="16" rx="3" fill="#CFE8DE"/>'
    o = ok + f'<path d="M{X(lim):.0f} 28v28" stroke="{BAD}" stroke-width="2.5"/>' + t(X(lim), 76, f'Limit {lim}x', fs=13, f=BAD, w=600)
    for v, nm, c, up in val: o += f'<circle cx="{X(v):.0f}" cy="42" r="8" fill="{c}" stroke="#fff" stroke-width="2.5"/>' + t(X(v), 20 if up else 76, f'{nm} {v:.2f}x', fs=13.5, w=600, c='h')
    return svg(w, 84, o, 'Covenant position')
room = lambda l, e_, d: e_ - d / l
page(3, STEPS[2][1], f'We meet both bank tests, and EBITDA could fall {n(room(COV, LE, nd(ab, 8)))} before we break the first one', f'''<div class="two"><div class="box"><h3>Net debt to EBITDA, at most {COV}x</h3>{gauge([(lev, 'Now', BLUE, 1), (levb9, 'Budget', GREY, 0)], COV, 3, 'low')}</div><div class="box"><h3>Debt service cover, at least {COV_DSCR}x</h3>{gauge([(ds9, 'Now', BLUE, 1), (dsb, 'Budget', GREY, 0)], COV_DSCR, 2.6, 'high')}</div></div>
<div class="wide" style="margin-top:22px">{table(['Last 12 months', 'Dec 25', 'Sep 26', 'Dec 26 forecast', 'Dec 27 budget', 'Dec 27 low case'], [
  tr('EBITDA', [n(x) for x in (FY(py['ebitda']), LE, fe, B['ebitda'], LO['ebitda'])]), tr('Net debt', [n(x) for x in (5600 - OPEN['cash'], nd(ab, 8), nd(ab, 11), B['debt'] - B['cash'], LO['debt'] - LO['cash'])]),
  tr('Net debt to EBITDA', [f'{x:.2f}x' for x in (levpy, lev, levd, B['lev'])] + [f'<td class="dn">{LO["lev"]:.2f}x</td>'], 'sum'), tr('Debt service cover', [f'{x:.2f}x' for x in (dscr(FY(py['ebitda']), FY(py['tax']), FY(py['int']), 800), ds9, dsd, B['dscr'], LO['dscr'])], 'sum')], 'big')}
{box('What it means', ul(f'The bank tests us every quarter. The next certificate is due on 30 October, and we pass.', f'In the low case for 2027 we break the debt limit: {LO["lev"]:.2f}x against {COV}x. See page 19.', 'We propose to show the bank this pack now, before there is a problem.'))}</div><p class="note">Net debt is the bank loan less cash. Debt service cover is EBITDA less tax, divided by interest and loan repayments. The loan is 5,000 at 7.5%, repaid by 200 each quarter.</p>''', 'where the year will finish', 'air')

A12 = ac['ebitda'][:9] + [None] * 3; F12 = [None] * 8 + ac['ebitda'][8:]
def frow(nm, k, sgn=1, c=''): a, b_, l = FY(ac[k]), FY(bu[k]), FY(py[k]); return tr(nm, [n(S(ac[k])), n(S(ac[k], 9, 12)), f'<td><b>{n(a)}</b></td>', n(b_), V(sgn * (a - b_)), f'<td class="mut">{n(l)}</td>'], c)
page(4, STEPS[3][1], f'Without action, the year finishes with EBITDA of {n(fe)}, {n(fbe - fe)} below budget', f'''<div class="wide"><div>{key(('Actual', BLUE), ('Forecast', GOLD), ('Budget', ICE))}<p class="cap">EBITDA by month</p>{lines([(bu['ebitda'], ICE, 2.5, '', {11: (n(bu['ebitda'][11]), -12)}), (F12, GOLD, 3, '', {11: (n(ac['ebitda'][11]), 22)}), (A12, BLUE, 3, '', {2: (n(ac['ebitda'][2]), -12), 7: (n(ac['ebitda'][7]), 22)})], MON, 720, 220, 'EBITDA by month', 120, 240, [120, 160, 200, 240])}
{table(['Full year 2026', '9 months actual', '3 months forecast', 'Full year', 'Budget', 'Effect', '2025'], [frow('Revenue', 'rev'), frow('Gross profit', 'gp', c=''), frow('Overheads', 'opex', -1), frow('EBITDA', 'ebitda', c='sum key2'), frow('Net profit', 'np')])}</div>
<div>{box('What we assumed', ul('Prices and supplier costs stay at their September level.', 'Equipment sells 136 units. Customers have already signed for 121.', 'The postponed trade fairs take place in October.', 'No decision from this meeting is included.'))}<div class="box" style="margin-top:22px"><h3>How good is our forecast?</h3><p>Our July forecast for the third quarter was 498 of EBITDA. The result was {n(Q(ac['ebitda']))}, a miss of {pc(498 - Q(ac['ebitda']), 498, 0)}. We expected supplier costs to stop rising in July, and they rose until September.</p></div></div></div><p class="note">The chart starts at 120.</p>''', 'what we propose for 2027')

vm = {k: 0 for k in ('v', 'p', 'c')}
for d, kk in enumerate(('eq', 'co', 'se')):
    u1, pp, kk1 = C27['base'][kk]; u0, r0, k0 = FY(ac['units'][d]), FY(ac['drev'][d]), FY(ac['dcos'][d])
    if d == 2: u0 /= 12
    vm['v'] += (u1 - u0) * (r0 - k0) / u0; vm['p'] += u1 * (pp - r0 / u0); vm['c'] -= u1 * (kk1 - k0 / u0)
BV = [r(vm['v']), r(vm['p']), r(vm['c'])]; BV[0] += (B['gp'] - FY(ac['gp'])) - sum(BV); pay27 = FY(ac['dopex'][0]) - B['dopex'][0]; oth27 = FY(ac['opex']) - B['opex'] - pay27
assert fe + sum(BV) + pay27 + oth27 == B['ebitda']
def brow(nm, a, b, sgn=1, c='', f=n): return tr(nm, [f(FY(py[a]) if isinstance(a, str) else a[0]), f(FY(ac[a]) if isinstance(a, str) else a[1]), f'<td><b>{f(b)}</b></td>', f'{sp(100 * (b / (FY(ac[a]) if isinstance(a, str) else a[1]) - 1))}%'], c)
page(4, STEPS[3][1], f'The 2027 budget lifts EBITDA to {n(B["ebitda"])}, and most of the gain depends on prices', f'''{waterfall([('2026|forecast', fe, 'total'), ('Volume|and mix', BV[0], 's'), ('Selling|prices', BV[1], 's'), ('Supplier|costs', BV[2], 's'), ('Payroll', pay27, 's'), ('Other|overheads', oth27, 's'), ('2027|budget', B['ebitda'], 'total')], 1168, 226, 'Bridge from the 2026 forecast to the 2027 budget', lo=1600)}
<div class="wide" style="margin-top:12px">{table(['', '2025 actual', '2026 forecast', '2027 budget', 'Change'], [brow('Equipment', (FY(py['drev'][0]), FY(ac['drev'][0])), B['drev'][0], c='sub'), brow('Consumables', (FY(py['drev'][1]), FY(ac['drev'][1])), B['drev'][1], c='sub'), brow('Service contracts', (FY(py['drev'][2]), FY(ac['drev'][2])), B['drev'][2], c='sub'), brow('Revenue', 'rev', B['rev'], c='sum'), brow('Gross profit', 'gp', B['gp']), brow('Overheads', 'opex', B['opex']), brow('EBITDA', 'ebitda', B['ebitda'], c='sum key2')], 'tight')}
{box('The main assumptions', ul('Consumables price up 4% from November 2026, and cases sold down 1%.', f'Service grows from {FY(ac["units"][2]) / 12:.0f} to 710 contracts on average.', 'Equipment discounts stop: 12,000 a unit, from 11,810.', 'Pay rises by 4%, and two engineers join.'))}</div><p class="note">The chart starts at 1,600. Projects cost 540, without stage 2 of the warehouse. Gross margin moves from {gm(ac, 0, 12):.1f}% to {pc(B['gp'], B['rev'])}.</p>''', 'what happens if we are wrong')

def crow(nm, f, c='', fl=None): return tr(nm, [f(x) for x in (LO, B, H)], c)
mark = lambda s, ok: f'<td class="{"up" if ok else "dn"}">{s}{"" if ok else " ✕"}</td>'
page(4, STEPS[3][1], f'In the low case, cash falls to {n(LO["cash"])} and we break the bank limit', f'''<div class="wide"><div>{table(['2027', 'Low case', 'Budget', 'High case'], [crow('Consumables price a case, US$', lambda x: n(1000 * C27[{id(LO): 'low', id(B): 'base', id(H): 'high'}[id(x)]]['co'][1])), crow('Equipment units', lambda x: C27[{id(LO): 'low', id(B): 'base', id(H): 'high'}[id(x)]]['eq'][0]), crow('Average service contracts', lambda x: C27[{id(LO): 'low', id(B): 'base', id(H): 'high'}[id(x)]]['se'][0]),
  crow('Revenue', lambda x: n(x['rev']), 'sum'), crow('Gross margin', lambda x: pc(x['gp'], x['rev'])), crow('EBITDA', lambda x: n(x['ebitda']), 'sum key2'), crow('Net profit', lambda x: n(x['np'])), crow(f'Cash at year end, minimum {MINCASH}', lambda x: mark(n(x['cash']), x['cash'] >= MINCASH)), crow(f'Net debt to EBITDA, at most {COV}x', lambda x: mark(f'{x["lev"]:.2f}x', x['lev'] <= COV)), crow(f'Debt service cover, at least {COV_DSCR}x', lambda x: mark(f'{x["dscr"]:.2f}x', x['dscr'] >= COV_DSCR))], 'big', ['43%', '19%', '19%', '19%'])}</div>
<div>{box('What the low case means', f'<p>Less than half of the price rise holds, Equipment sells 24 units fewer than budget, and customers keep paying late. EBITDA is {n(B["ebitda"] - LO["ebitda"])} below the budget.</p>')}<div style="margin-top:22px">{box('What we would do, and when', table(['If we see', 'We would'], ['<tr><td class="l">Cash below 500 anywhere in the 13-week forecast</td><td class="l">Stop project spending, worth up to 540</td></tr>', '<tr><td class="l">Gross margin below 34% for two months</td><td class="l">Raise prices again and move volume to the new supplier</td></tr>', '<tr><td class="l">Net debt to EBITDA above 2.15x</td><td class="l">Hold the dividend of 150 and talk to the bank</td></tr>'], 'txt'))}</div></div></div><p class="note">All three cases repay 800 of the loan, and they include projects of 540 and a dividend of 150.</p>''', 'the risks behind these cases', 'air')

RISK = [(1, 'Supplier costs keep rising', 4, 4, f'{n(-PR[1][3])} lost in 9 months', 'Second supplier from January. Prices reviewed every quarter.', 'Operations', 'Same'), (2, 'Large customers pay later', 4, 4, f'{perday:.0f} of cash for each day', 'Credit policy, and correct order numbers on invoices.', 'CFO', 'Up'), (3, 'Price rise costs us volume', 3, 4, f'Gain is lost if volume falls {100 * breakeven:.0f}%', 'Tell the top 20 customers in person. Track orders weekly.', 'Sales', 'New'), (4, 'We break a bank limit', 2, 5, f'5,000 loan could be recalled', 'Share this pack with the bank. Act on the triggers on page 19.', 'CFO', 'Up'), (5, 'We lose hospital group A', 2, 4, '11.2% of revenue', 'Renew the contract early. It ends in June 2027.', 'CEO', 'Same'), (6, 'Cyber attack stops orders', 2, 4, 'About 80 of revenue a day', 'Backups tested in September. Insurance in place.', 'CFO', 'Down')]
def heatmap():
    o, s = '', 62
    for i in range(5):
        for j in range(5):
            k = (i + 1) * (j + 1); o += f'<rect x="{34 + i * s}" y="{(4 - j) * s}" width="{s - 3}" height="{s - 3}" rx="4" fill="{"#F4C9CA" if k >= 15 else "#FCE7B6" if k >= 8 else "#DDEFE7"}"/>'
    cell = {}
    for num, _, l, m, *_x in RISK: cell.setdefault((l, m), []).append(num)
    for (l, m), v in cell.items():
        for z, num in enumerate(v):
            x = 34 + (l - 1) * s + (s - 3) / 2 + (z - (len(v) - 1) / 2) * 27; y = (5 - m) * s + (s - 3) / 2
            o += f'<circle cx="{x}" cy="{y}" r="12.5" fill="{INK}"/>' + t(x, y + 5, num, fs=14, f='#fff', w=600)
    return svg(345, 340, o + t(190, 330, 'How likely it is', fs=13, f=SOFT) + f'<g transform="translate(18 155) rotate(-90)">{t(0, 0, "How much it would hurt", fs=13, f=SOFT)}</g>', 'Risk map')
page(5, STEPS[4][1], 'Supplier costs and late payment are our two biggest risks, and both need a decision today', f'''<div class="risk">{heatmap()}{table(['', 'Risk', 'What it could cost', 'What we do about it', 'Owner', 'Trend'], [f'<tr><td class="l"><b class="num">{a}</b></td><th>{b}</th><td>{e}</td><td>{f_}</td><td>{g_}</td><td>{h_}</td></tr>' for a, b, c_, d_, e, f_, g_, h_ in RISK], 'txt')}</div><p class="note">“Trend” compares with the July meeting. The Audit Committee reviewed the full list of 14 risks on 8 October 2026.</p>''', 'the projects we are paying for', 'air')

PJ = [('Warehouse automation, stage 1', 280, 262, 290, 'g', 'Live since 21 September. Picking is 18% faster in the first weeks.'), ('Service planning software', 110, 96, 130, 'a', 'Four weeks late and 20 over budget. Live in November.'), ('Two delivery vans', 110, 82, 110, 'g', 'One van in use. The second arrives in November.'), ('Repairs and small equipment', 100, 60, 90, 'g', 'Normal yearly spending.')]
assert sum(x[2] for x in PJ) == S(cf['capex']) * -1 and sum(x[3] for x in PJ) == -FY(cf['capex']) and sum(x[1] for x in PJ) == -FY(bcf['capex'])
page(5, STEPS[4][1], 'Projects will cost 20 more than planned, and stage 2 of the warehouse should wait', f'''{table(['Project', 'Budget 2026', 'Spent so far', 'Full-year forecast', 'Effect', '~Status', '~Progress'], [f'<tr><th>{a}</th><td>{b}</td><td>{c_}</td><td>{d_}</td>{V(b - d_)}<td class="l">{dot(e)}</td><td class="l">{f_}</td></tr>' for a, b, c_, d_, e, f_ in PJ] + [f'<tr class="sum"><th>Total</th><td>{sum(x[1] for x in PJ)}</td><td>{sum(x[2] for x in PJ)}</td><td>{sum(x[3] for x in PJ)}</td>{V(sum(x[1] - x[3] for x in PJ))}<td></td><td></td></tr>'], 'big over', ['23%', '9%', '9%', '11%', '7%', '11%', '30%'])}
<div class="two" style="margin-top:28px">{box('Warehouse automation, stage 2', table(['', ''], [tr('Cost', ['420']), tr('Yearly saving', ['140']), tr('Payback', ['3.0 years']), tr('Net debt to EBITDA if we start now', [f'{(nd(ab, 11) + 420) / fe:.2f}x'])], 'nohead'))}{box('Why wait', f'<p>The project is good: it pays back in three years. The timing is the problem. Spending 420 now would take cash far below our minimum, and net debt to EBITDA to {(nd(ab, 11) + 420) / fe:.2f}x against a bank limit of {COV}x.</p><p>The 2027 budget brings net debt to EBITDA down to {B["lev"]:.2f}x by December 2027. Stage 2 can restart when it is below 1.75x.</p>')}</div>''', 'the four decisions')

DEC = [('Raise Consumables prices by 4% from 1 November', f'Worth {r(price26)} in 2026 and about {r(pricefy / 10) * 10} in a full year, if we lose 3% of volume. We gain as long as we lose less than {100 * breakeven:.0f}%.', 'Keep prices and wait for the new supplier in January.', 'The board approves the price rise. Only the Sales Director may approve a discount.'),
       ('Adopt the new credit policy', f'Releases about {r(freed / 10) * 10} of cash by March 2027, when customer days reach 48.', 'Offer a discount for early payment. This costs margin.', 'The board approves the credit policy, with a limit for each customer and a stop on new orders after 60 days late.'),
       ('Hold stage 2 of the warehouse project', 'Keeps 420 in the bank. Delays a yearly saving of 140.', 'Lease the equipment. This adds debt under the bank’s rules.', 'The board holds the 420 until net debt to EBITDA is below 1.75x for two quarters.'),
       ('Approve the 2027 budget', f'Revenue {n(B["rev"])}, EBITDA {n(B["ebitda"])}, projects 540.', 'Approve only the first quarter and return in January.', 'The board approves the 2027 budget and the actions listed on page 19.')]
page(5, STEPS[4][1], 'We ask the board for four approvals', '<div class="dec">' + ''.join(f'<div class="box"><i>{i + 1}</i><div><h3>{a}</h3><dl><dt>What it brings</dt><dd>{b}</dd><dt>Other option</dt><dd>{c_}</dd><dt>Resolution</dt><dd class="res">{d_}</dd></dl><p class="tick"><span></span>Approved<span></span>Changed<span></span>Not approved</p></div></div>' for i, (a, b, c_, d_) in enumerate(DEC)) + '</div>', 'what happens after today')

PLAN = [('Letters to Consumables customers', 'Sales', 1, 1, 'Price list sent by 26 October'), ('New prices in use', 'Sales', 2, 10, 'Consumables margin above 33%'), ('Credit limits and order stops', 'CFO', 1, 5, 'All customers have a limit'), ('Collect from groups A and B', 'CFO', 1, 6, 'Overdue below 900 by 30 November'), ('Trial with the second supplier', 'Operations', 4, 9, 'First delivery in December'), ('New service engineer starts', 'Operations', 3, 4, '655 contracts by November'), ('Meeting with the bank', 'CFO', 1, 2, 'Certificate sent by 30 October'), ('2027 targets for every team', 'CEO', 5, 9, 'Signed by 18 December')]
gw = lambda a, b: f'<div class="g" style="grid-column:{a}/{b + 1}"></div>'
page(5, STEPS[4][1], 'If the board approves, eight actions follow in the next ten weeks', f'''<div class="gantt"><div class="gh"><b>Action</b><b>Owner</b><div class="wkh">{''.join(f'<span>{x}</span>' for x in ['22 Oct', '29 Oct', '5 Nov', '12 Nov', '19 Nov', '26 Nov', '3 Dec', '10 Dec', '17 Dec', '24 Dec'])}</div><b>How we will know it worked</b></div>{''.join(f'<div class="gr"><b>{a}</b><span>{b}</span><div class="wks">{gw(c_, d_)}</div><span>{e}</span></div>' for a, b, c_, d_, e in PLAN)}</div>
<div class="three" style="margin-top:24px">{box('Every month', '<p>The board receives a two-page update by the 12th: results, cash, and the status of these eight actions.</p>')}{box('Next meeting', '<p>Thursday 21 January 2027, 10:00. Main topics: the 2026 result, prices after two months, and the bank.</p>')}{box('Sent between meetings', '<p>We tell the chair within one day if the cash forecast falls below 500 or a bank limit is at risk.</p>')}</div>''', 'the details behind the numbers')

def mrow(nm, v, c='', f=n, tot=None): return f'<tr class="{c}"><th>{nm}</th>' + ''.join(f'<td class="{"fc" if i > 8 else ""}">{f(x)}</td>' for i, x in enumerate(v)) + f'<td><b>{tot if tot is not None else n(sum(v))}</b></td></tr>'
p1 = lambda x: f'{x:.1f}%'
page(6, 'Appendix A', 'Results by month, 2026', f'''<table class="mo"><thead><tr><th></th>{''.join(f'<th class="{"fc" if i > 8 else ""}">{m}</th>' for i, m in enumerate(MON))}<th>Year</th></tr></thead><tbody>{''.join(mrow(DIV[d], ac['drev'][d], 'sub') for d in range(3))}{mrow('Revenue', ac['rev'], 'sum')}{mrow('Budget', bu['rev'], 'mutr')}{mrow('Gross profit', ac['gp'], 'sum')}{mrow('Gross margin', [100 * a / b for a, b in zip(ac['gp'], ac['rev'])], 'mutr', p1, f'{gm(ac, 0, 12):.1f}%')}{''.join(mrow(OPEX[i], ac['dopex'][i], 'sub') for i in range(5))}{mrow('EBITDA', ac['ebitda'], 'sum key2')}{mrow('Budget', bu['ebitda'], 'mutr')}{mrow('Net profit', ac['np'])}{mrow('Operating cash', cf['ocf'], 'sum')}{mrow('Closing cash', ab['cash'], '', n, n(ab['cash'][11]))}{mrow('Customer days', dso, 'mutr', lambda x: f'{x:.0f}', f'{dso[11]:.0f}')}</tbody></table><p class="note">October to December, on the gold background, are the forecast.</p>''', 'how we prepared the numbers')

page(6, 'Appendix B', 'How we prepared and checked these numbers', f'''<div class="two"><div>{box('What the measures mean', '<dl class="def">' + ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in [('EBITDA', 'Profit before interest, tax and depreciation'), ('Gross margin', 'Gross profit divided by revenue'), ('Net debt', 'Bank loan less cash'), ('Customer days', 'Amount owed by customers ÷ last three months’ revenue × 91'), ('Stock and supplier days', 'The same sum, on cost of sales'), ('Operating cash', 'EBITDA after changes in customers, stock and suppliers'), ('Debt service cover', 'EBITDA less tax, divided by interest and repayments'), ('Effect', 'The change in profit or cash: plus is good, minus is bad')]) + '</dl>')}</div>
<div>{box('Checks before this pack was sent', table(['Check', 'Result'], [f'<tr><td class="l">{a}</td><td class="l">{b}</td></tr>' for a, b in [('Assets equal what we owe plus equity, all 12 months', 'Pass, difference 0'), ('Cash flow ends at the cash in the balance sheet', 'Pass, difference 0'), ('Bridge steps add up to the EBITDA gap', f'Pass, {n(e9 - eb9)}'), ('13-week forecast ends at the December forecast', f'Pass, {n(ab["cash"][11])}'), ('Customer bills by age agree with the balance sheet', f'Pass, {n(ab["ar"][8])}'), ('Projects agree with the cash flow', 'Pass, 500')]], 'txt'))}
<div style="margin-top:24px">{box('Basis', '<p>The accounts are not audited. They follow IFRS, except that leases are shown in overheads. The CFO reviewed the pack on 15 October 2026, and the CEO approved it on 16 October 2026.</p>')}</div></div></div>''')

CSS = open(__file__.replace('pack.py', 'pack.css')).read()
A = '../assets/' if len(sys.argv) < 2 else sys.argv[1]
mark_ = f'<img src="{A}img/logo-name.svg" alt="Marginova">'
def nav(step): return '<nav>' + ''.join(f'<a href="#p{p}" class="{"on" if step == i + 1 else "was" if step > i + 1 else ""}"><i>{i + 1}</i>{STEPS[i][0]}</a>' for i, p in enumerate([5, 9, 12, 17, 20])) + '</nav>'
cover = f'''<section class="cover" id="p1"><img src="{A}img/logo-slogan-on-blue.svg" alt="Marginova. Light up your margins."><div><p class="smp">Sample report</p><h1>Board pack</h1><p class="co">Tarnwick Medical Supplies</p><p>Nine months to 30 September 2026<br>Board meeting, Thursday 22 October 2026</p></div>
<svg class="art" viewBox="10 0 180 180" aria-hidden="true"><path fill="#fff" d="M10 36L48 36L48 180L10 180ZM152 6L190 6L190 180L152 180Z"/><path fill="#A9BDEB" d="M54 36L97 88L97 146L54 94Z"/><path fill="#F0AE1B" d="M103 88L146 6L146 82L103 146Z"/></svg>
<p class="lic">Tarnwick is a made-up company, and every name and figure in this pack is made up. Money is in US$ thousands.</p></section>'''
back = f'''<section class="cover back" id="p{len(pages) + 2}"><img src="{A}img/logo-slogan-on-blue.svg" alt="Marginova"><div><h1>Want your own numbers in a pack like this?</h1><p>We prepare board packs every month or every quarter, from your accounting system to the finished file.</p><p class="go"><a href="https://marginovaai.com/contact.html">marginovaai.com/contact</a><a href="mailto:hello@marginovaai.com">hello@marginovaai.com</a></p><p>Download the Excel file behind this pack: <a href="https://marginovaai.com/reports.html#board-pack">marginovaai.com/reports</a></p></div></section>'''
body = ''.join(f'''<section id="p{i + 2}" class="{c}"><header>{mark_}{nav(s)}</header><p class="q">{q}</p><h2>{ti}</h2><main>{b}</main><footer><span>{f'<a href="#p{i + 3}"><b>Next:</b> {nx}</a>' if nx else ''}</span><span>Tarnwick Medical Supplies. Sample with made-up figures, US$ thousands.</span><b>{i + 2}</b></footer></section>''' for i, (s, q, ti, b, nx, c) in enumerate(pages))
print(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Sample board pack | Marginova</title><style>{CSS.replace("FONTS", A + "fonts")}</style></head><body>{cover}{body}{back}</body></html>')
