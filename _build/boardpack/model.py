"""The made-up company in the sample board pack: Tarnwick Medical Supplies.
Every figure in the pack starts here. All money is in US$ thousands.
  python3 model.py        prints the main results
model() returns everything as a dict; workbook.py and pack.py use it.
"""
import json
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
DIV = ['Equipment', 'Consumables', 'Service contracts']
OPEX = ['Payroll', 'Delivery and warehouse', 'Sales and marketing', 'Premises', 'Technology and admin']
SEAS = [.92, .94, 1.05, .98, 1.0, 1.04, .95, .93, 1.06, 1.05, 1.04, 1.04]
NA = 9  # months of actual results
r = lambda x: int(x + .5) if x >= 0 else -int(-x + .5)

def side(units, price, cost):
    """Whole-thousand revenue and cost per division and month."""
    return {'units': units, 'rev': [[r(units[d][m] * price[d][m]) for m in range(12)] for d in range(3)],
            'cos': [[r(units[d][m] * cost[d][m]) for m in range(12)] for d in range(3)]}

def flat(*v): return [[x] * 12 for x in v]

PY = side([[r(36 * s) for s in SEAS], [r(2050 * (1 + (s - 1) * .5)) for s in SEAS], [520 + 6 * m for m in range(12)]],
          flat(11.6, .405, .485), flat(8.3, .2605, .204))
PY['opex'] = [[242] * 6 + [248] * 6, [63, 63, 66, 64, 65, 67, 64, 63, 68, 68, 67, 69], [38, 36, 42, 39, 40, 42, 36, 35, 43, 42, 41, 40], [30] * 12, [26] * 12]
BU = side([[r(38 * s) for s in SEAS], [r(2150 * (1 + (s - 1) * .5)) for s in SEAS], [600 + 8 * m for m in range(12)]],
          flat(12.0, .420, .500), flat(8.6, .270, .210))
BU['opex'] = [[256] * 6 + [264] * 6, [66, 66, 70, 67, 68, 70, 67, 66, 71, 71, 70, 71], [42, 40, 46, 42, 43, 46, 40, 38, 47, 46, 45, 44], [31] * 12, [28] * 12]
# Nine months of actual results, then the three-month forecast before any board decision.
AC = side([[35, 37, 42, 40, 41, 45, 41, 40, 47, 45, 45, 46],
           [2070, 2095, 2210, 2150, 2165, 2215, 2130, 2120, 2240, 2215, 2205, 2200],
           [600, 606, 613, 619, 626, 632, 637, 643, 648, 653, 658, 664]],
          [[11.95, 11.95, 11.9, 11.85, 11.85, 11.8, 11.75, 11.75, 11.7, 11.75, 11.75, 11.75],
           [.420, .420, .419, .417, .416, .415, .413, .412, .411, .411, .411, .411], [.5] * 12],
          [[8.6, 8.6, 8.6, 8.62, 8.62, 8.64, 8.65, 8.65, 8.65, 8.65, 8.65, 8.65],
           [.270, .270, .271, .276, .277, .278, .281, .282, .283, .283, .283, .283],
           [.210, .210, .211, .211, .212, .212, .213, .213, .213, .213, .213, .213]])
AC['opex'] = [[251, 252, 254, 256, 257, 258, 266, 267, 268, 268, 268, 268], [67, 67, 73, 71, 73, 76, 75, 75, 81, 79, 78, 79],
              [40, 38, 41, 39, 40, 41, 37, 36, 42, 43, 42, 41], [31] * 12, [28, 28, 29, 28, 29, 29, 29, 29, 30, 29, 29, 29]]

def pl(s, da, debt):
    """Monthly P&L from one side. debt is the loan balance at the start of each month."""
    o = {'units': s['units'], 'drev': s['rev'], 'dcos': s['cos'], 'dgp': [[a - b for a, b in zip(s['rev'][d], s['cos'][d])] for d in range(3)], 'dopex': s['opex']}
    col = lambda t: [sum(x[m] for x in t) for m in range(12)]
    o['rev'], o['cos'], o['opex'] = col(s['rev']), col(s['cos']), col(s['opex'])
    o['gp'] = [a - b for a, b in zip(o['rev'], o['cos'])]
    o['ebitda'] = [a - b for a, b in zip(o['gp'], o['opex'])]
    o['da'] = da
    o['ebit'] = [a - b for a, b in zip(o['ebitda'], da)]
    o['int'] = [r(d * .075 / 12) for d in debt]
    o['pbt'] = [a - b for a, b in zip(o['ebit'], o['int'])]
    o['tax'] = [r(p * .2) for p in o['pbt']]
    o['np'] = [a - b for a, b in zip(o['pbt'], o['tax'])]
    return o

def balance(p, prev_rev, prev_cos, op, dso, dio, dpo, capex, repay, accr, div):
    """Rolls the balance sheet month by month. Cash is the result of the cash flow, and the sheet must still balance."""
    rev, cos = prev_rev + p['rev'], prev_cos + p['cos']
    b = {k: [] for k in 'ar inv ap accr fa debt eq cash'.split()}
    c = {k: [] for k in 'dar dinv dap daccr ocf capex repay int tax div net'.split()}
    last = dict(op)
    for m in range(12):
        r3, c3 = sum(rev[m + 1:m + 4]), sum(cos[m + 1:m + 4])
        now = {'ar': r(dso[m] * r3 / 91), 'inv': r(dio[m] * c3 / 91), 'ap': r(dpo[m] * c3 / 91), 'accr': accr[m],
               'fa': last['fa'] + capex[m] - p['da'][m], 'debt': last['debt'] - repay[m], 'eq': last['eq'] + p['np'][m] - div[m]}
        f = {'dar': last['ar'] - now['ar'], 'dinv': last['inv'] - now['inv'], 'dap': now['ap'] - last['ap'], 'daccr': now['accr'] - last['accr'],
             'capex': -capex[m], 'repay': -repay[m], 'int': -p['int'][m], 'tax': -p['tax'][m], 'div': -div[m]}
        f['ocf'] = p['ebitda'][m] + f['dar'] + f['dinv'] + f['dap'] + f['daccr']
        f['net'] = f['ocf'] + f['capex'] + f['repay'] + f['int'] + f['tax'] + f['div']
        now['cash'] = last['cash'] + f['net']
        assert now['ar'] + now['inv'] + now['fa'] + now['cash'] == now['ap'] + now['accr'] + now['debt'] + now['eq'], MON[m]
        for k in b: b[k].append(now[k])
        for k in c: c[k].append(f[k])
        last = now
    return b, c

OPEN = dict(ar=2442, inv=1630, ap=1236, accr=310, fa=4180, debt=5600, cash=1210)
OPEN['eq'] = OPEN['ar'] + OPEN['inv'] + OPEN['fa'] + OPEN['cash'] - OPEN['ap'] - OPEN['accr'] - OPEN['debt']
REPAY = [0, 0, 200] * 4
def loan(start): 
    out, d = [], start
    for x in REPAY: out.append(d); d -= x
    return out

def model():
    py = pl(PY, [45] * 12, loan(6400))
    bu = pl(BU, [48] * 12, loan(5600))
    ac = pl(AC, [47] * 9 + [49] * 3, loan(5600))
    div = [0] * 5 + [150] + [0] * 6
    bb, bc = balance(bu, py['rev'][-3:], py['cos'][-3:], OPEN, [46, 46, 46, 46, 46, 45, 45, 45, 45, 45, 45, 45], [52] * 12, [40] * 12,
                     [40, 40, 50, 40, 90, 90, 60, 50, 40, 40, 30, 30], REPAY, [310, 314, 318, 320, 322, 324, 326, 328, 330, 332, 334, 336], div)
    ab, acf = balance(ac, py['rev'][-3:], py['cos'][-3:], OPEN, [47, 47, 48, 49, 50, 51, 52, 53, 54, 54, 53, 52], [52, 52, 52, 53, 53, 54, 54, 55, 55, 55, 54, 53], [40, 40, 41, 41, 42, 42, 43, 44, 44, 44, 43, 42],
                      [36, 30, 52, 44, 96, 104, 58, 41, 39, 45, 40, 35], REPAY, [310, 312, 316, 318, 322, 326, 328, 332, 334, 334, 334, 336], div)
    return dict(py=py, bu=bu, ac=ac, bb=bb, bc=bc, ab=ab, acf=acf, open=OPEN)

def pvm(b, a, n0, n1):
    """Volume, mix, price and cost effects on gross profit, per division. They add up to the whole change."""
    S = lambda t, d: sum(t[d][n0:n1])
    BR = sum(S(b['drev'], d) for d in range(3)); BG = sum(S(b['dgp'], d) for d in range(3))
    out = []
    for d in range(3):
        bu, au = S(b['units'], d), S(a['units'], d)
        bp, ap, bc, ak = S(b['drev'], d) / bu, S(a['drev'], d) / au, S(b['dcos'], d) / bu, S(a['dcos'], d) / au
        vol = (au - bu) * bp * BG / BR
        out.append(dict(vol=vol, mix=(au - bu) * (bp - bc) - vol, price=(ap - bp) * au, cost=-(ak - bc) * au, total=S(a['dgp'], d) - S(b['dgp'], d)))
    return out

# ---------- the next 13 weeks: the three forecast months, spread over weeks from 1 October ----------
WK = {'rec': [7.6, 8.4, 8.0, 8.8, 7.2, 6.9, 6.6, 7.4, 7.9, 8.2, 8.3, 7.5, 7.2], 'sup': [8.2, 7.2, 7.8, 7.0, 8.6, 8.2, 8.0, 7.8, 8.4, 7.2, 7.4, 7.2, 7.0]}
MINCASH, LATE, COV, COV_DSCR = 500, .15, 2.25, 1.25
def spread(total, w):
    out = [r(total * x / sum(w)) for x in w]; out[w.index(max(w))] += total - sum(out); return out
def at(**k): return [k.get('w%d' % (i + 1), 0) for i in range(13)]
def weeks(M):
    a, b = M['ac'], M['ab']; q = lambda x: sum(x[9:12]); d = lambda k: b[k][11] - b[k][8]
    f = M['acf']
    L = {'rec': spread(q(a['rev']) - d('ar'), WK['rec']),
         'sup': [-x for x in spread(q(a['cos']) + d('inv') - d('ap'), WK['sup'])],
         'pay': at(w4=-a['dopex'][0][9], w9=-a['dopex'][0][10], w13=-a['dopex'][0][11]),
         'ovh': [-x for x in spread(q(a['opex']) - q(a['dopex'][0]) - d('accr'), [1] * 13)],
         'cap': at(w3=f['capex'][9], w7=f['capex'][10], w11=f['capex'][11]),
         'tax': at(w4=f['tax'][9], w9=f['tax'][10], w13=f['tax'][11]),
         'bank': at(w4=f['int'][9], w9=f['int'][10], w13=f['int'][11] + f['repay'][11])}
    net = [sum(L[k][i] for k in L) for i in range(13)]
    cash, late, c, l = [], [], b['cash'][8], b['cash'][8]
    for i in range(13):
        c += net[i]; cash.append(c)
        l += net[i] - r(L['rec'][i] * LATE) + (r(L['rec'][i - 1] * LATE) if i else 0); late.append(l)
    assert cash[-1] == b['cash'][11]
    return dict(L=L, net=net, cash=cash, late=late, open=b['cash'][8])

# ---------- 2027: the proposed budget and two other cases ----------
C27 = {  # equipment units, price, cost; cases, price, cost; average contracts, yearly fee and cost
    'base': dict(eq=(524, 12.0, 8.85), co=(25800, .428, .285), se=(710, 6.18, 2.592), opex=[3378, 905, 510, 384, 370], capex=540, wc=250, div=150),
    'high': dict(eq=(540, 12.0, 8.80), co=(26400, .432, .284), se=(728, 6.18, 2.58), opex=[3420, 920, 530, 384, 370], capex=540, wc=300, div=150),
    'low': dict(eq=(500, 11.75, 8.85), co=(25250, .418, .287), se=(672, 6.06, 2.592), opex=[3340, 905, 480, 384, 365], capex=540, wc=-60, div=150)}
def y27(M):
    """wc is cash released from working capital. Debt falls by 800, as in 2026."""
    out, debt0, cash0 = {}, M['ab']['debt'][11], M['ab']['cash'][11]
    for k, c in C27.items():
        rev = [r(c[d][0] * c[d][1]) for d in ('eq', 'co', 'se')]; cos = [r(c[d][0] * c[d][2]) for d in ('eq', 'co', 'se')]
        gp = [a - b for a, b in zip(rev, cos)]; e = sum(gp) - sum(c['opex']); da = 600; i = sum(r(x * .075 / 12) for x in loan(debt0))
        tax = r((e - da - i) * .2); cash = cash0 + e + c['wc'] - c['capex'] - i - tax - 800 - c['div']; debt = debt0 - 800
        out[k] = dict(rev=sum(rev), drev=rev, dgp=gp, gp=sum(gp), opex=sum(c['opex']), dopex=c['opex'], ebitda=e, da=da, int=i, tax=tax, np=e - da - i - tax, wc=c['wc'], capex=c['capex'], div=c['div'], cash=cash, debt=debt, lev=(debt - cash) / e, dscr=(e - tax) / (i + 800))
    return out

if __name__ == '__main__':
    M = model(); ac, bu, py = M['ac'], M['bu'], M['py']
    Y = lambda x, a=0, b=9: sum(x[a:b])
    for nm, a, b in (('Q3', 6, 9), ('YTD', 0, 9), ('FY', 0, 12)):
        print(nm)
        for k in 'rev gp opex ebitda ebit int pbt tax np'.split(): print('  %-7s A %6d  B %6d  PY %6d  var %5d' % (k, Y(ac[k], a, b), Y(bu[k], a, b), Y(py[k], a, b), Y(ac[k], a, b) - Y(bu[k], a, b)))
        for d in range(3): print('   ', DIV[d], [Y(x['drev'][d], a, b) for x in (ac, bu, py)], [round(100 * Y(x['dgp'][d], a, b) / Y(x['drev'][d], a, b), 1) for x in (ac, bu, py)])
        for i, o in enumerate(OPEX): print('   ', o, [Y(x['dopex'][i], a, b) for x in (ac, bu, py)])
        print('    GM%', [round(100 * Y(x['gp'], a, b) / Y(x['rev'], a, b), 1) for x in (ac, bu, py)])
    for x in pvm(bu, ac, 0, 9): print({k: round(v, 1) for k, v in x.items()})
    for n in ('bb', 'ab'): print(n, {k: (v[8], v[11]) for k, v in M[n].items()}); print('   cash', M[n]['cash'])
    for n in ('bc', 'acf'): print(n, {k: (sum(v[:9]), sum(v)) for k, v in M[n].items()})
    l9, l12 = Y(py['ebitda'], 9, 12) + Y(ac['ebitda']), sum(ac['ebitda'])
    print('LTM', l9, l12, 'lev', (M['ab']['debt'][8] - M['ab']['cash'][8]) / l9, (M['ab']['debt'][11] - M['ab']['cash'][11]) / l12, 'bud', (M['bb']['debt'][11] - M['bb']['cash'][11]) / sum(bu['ebitda']))
    print('ebitda m', ac['ebitda'], bu['ebitda'])
    w = weeks(M); print('weeks', w['cash'], 'late', w['late']); print({k: sum(v) for k, v in w['L'].items()})
    for k, v in y27(M).items(): print(k, v)
