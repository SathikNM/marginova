# Builds the files for Python with AI for Finance, No Coding Background: Tidewater Ferries. Run: python aipython.py OUTDIR
import sys, os, io, csv, random, zipfile
from datetime import date, timedelta
random.seed(38); o = sys.argv[1]; os.makedirs(o, exist_ok=True)
R = {'Island': (24, 1.0), 'Lighthouse': (18, .7), 'Night': (46, .35), 'Bay': (12, 1.2)}; KIND = [('Adult', 1.0, .6), ('Child', .5, .22), ('Bike', .4, .1), ('Car', 2.2, .08)]; OFF = ['Pier 1', 'Pier 2', 'Online']
def tickets():
    n = 100000; d = date(2026, 1, 1)
    while d <= date(2026, 11, 30):
        s = [.5, .5, .7, .9, 1.1, 1.4, 1.8, 1.8, 1.2, .9, .6][d.month - 1] * (1.35 if d.weekday() > 4 else 1)
        for r, (p, w) in R.items():
            for _ in range(int(46 * s * w * random.uniform(.8, 1.2))):
                k = random.choices(KIND, [x[2] for x in KIND])[0]; n += 1; yield [n, d, r, random.choices(OFF, [3, 2, 5])[0], k[0], f'{p * k[1]:.2f}']
        d += timedelta(1)
AG = [('A01', 'Harbour Tours', 1), ('A02', 'Blue Whale Travel', 1.4), ('A03', 'Sunny Days Holidays', .8), ('A04', 'Harbour Towers Hotel', .7), ('A05', 'Coastline Coaches', 1.6), ('A06', 'Anchor Inn', .4), ('A07', 'Seagull School Trips', .9), ('A08', 'Miller & Park Events', .6), ('A09', 'Northern Lights Travel', 1.1), ('A10', 'Old Port Guides', .5), ('A11', 'Pelican Cruises', 1.3), ('A12', 'Riverside Hostel', .3)]
def agency():
    rows = []; n = 500
    for m in range(1, 12):
        for a, nm, w in AG:
            n += 1; v = round(random.uniform(500, 1500) * w * [.5, .5, .7, .9, 1.1, 1.4, 1.8, 1.8, 1.2, .9, .6][m - 1], 2); rows.append((n, f'2026-{m:02d}', a, v))
        if m % 3 == 0: n += 1; rows.append((n, f'2026-{m:02d}', random.choice(AG)[0], -round(random.uniform(60, 240), 2)))
    return rows
def txt(v): return f'({-v:,.2f})' if v < 0 else f'{v:,.2f}'
SA = agency(); NOV = {a: v for n, m, a, v in SA if m == '2026-11'}
BANK = {'A01': 'HARBOUR TOURS LTD', 'A02': 'Blue Whale Travl', 'A03': 'SUNNY DAYS HOLIDAYS', 'A04': 'Harbour Towers', 'A05': 'COASTLINE COACHES INC', 'A06': 'Anchor Inn', 'A07': 'SEAGULL SCHOOL TRIP', 'A08': 'Miller and Park Events', 'A09': 'NORTHERN LIGHTS TRAVEL', 'A10': 'J. Brown', 'A11': 'Pelican Cruises', 'A12': 'RIVERSIDE HOSTEL'}
PAY = [(f'2026-12-{2 + i:02d}', BANK[a], NOV[a]) for i, a in enumerate(['A03', 'A06', 'A01', 'A11', 'A05', 'A09', 'A04', 'A02', 'A10', 'A07', 'A08'])]  # A12 hasn't paid
def w(z, name, rows):
    s = io.StringIO(); csv.writer(s, lineterminator='\r\n').writerows(rows); i = zipfile.ZipInfo(name, (2026, 12, 14, 9, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, s.getvalue())
with zipfile.ZipFile(f'{o}/tidewater-files.zip', 'w') as z:
    w(z, 'tickets.csv', [['ticket', 'day', 'route', 'office', 'kind', 'amount'], *tickets()])
    w(z, 'agency-sales.csv', [['invoice', 'month', 'agency', 'amount'], *[(n, m, a, txt(v)) for n, m, a, v in SA]])
    w(z, 'agencies.csv', [['agency', 'name'], *[(a, n) for a, n, _ in AG]])
    w(z, 'payments.csv', [['day', 'text', 'amount'], *PAY])
print(len(SA), round(sum(x[3] for x in SA), 2), sum(1 for x in SA if x[3] < 0), sum(1 for x in SA if abs(x[3]) >= 1000), round(sum(NOV.values()), 2), NOV['A12'])
