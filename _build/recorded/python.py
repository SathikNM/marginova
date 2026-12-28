# Builds the monthly files for the Python course. Run: python python.py OUTDIR
import sys, os, random, zipfile, io, csv, json
GYMS = [('Harbor', 1.0), ('Station', 1.25), ('Riverside', .9), ('Parkside', .7), ('Old Mill', .55), ('Airport', .8)]
LINES = [('Memberships', 62000), ('Training', 14000), ('Shop', 5200), ('Rent', -16500), ('Wages', -31000), ('Energy', -7400), ('Cleaning', -4100)]
SEASON = [1.06, 1.04, 1.02, 1.0, .98, .96, .94, .93, 1.0, 1.01, 1.02, 1.0]
def files():
    random.seed(23); o = {}; late = None
    for m in range(1, 13):
        rows = []
        for g, k in GYMS:
            for l, a in LINES:
                v = a * k
                if a > 0: v *= SEASON[m - 1] * (1 + (.018 * m if g == 'Station' else -.012 * m if g == 'Parkside' else 0))
                if l != 'Rent': v *= random.uniform(.97, 1.03)
                if g == 'Riverside' and l == 'Energy' and m >= 9: v *= 1.62
                rows.append([f'2026-{m:02}', g, l, round(v)])
        if m == 8: late = [r for r in rows if r[1] == 'Airport']; rows = [r for r in rows if r[1] != 'Airport']
        o[f'gym-2026-{m:02}.csv'] = rows
    o['late-airport-08.csv'] = late; return o, [[g, l, round(a * k * 12, -2)] for g, k in GYMS for l, a in LINES]
if __name__ == '__main__':
    d = sys.argv[1]; os.makedirs(d, exist_ok=True); fs, bud = files()
    with zipfile.ZipFile(f'{d}/halden-files.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for n, h, rows in [(n, ['month', 'gym', 'line', 'amount'], r) for n, r in fs.items()] + [('budget.csv', ['gym', 'line', 'budget'], [[a, b, int(c)] for a, b, c in bud])]:
            t = io.StringIO(); w = csv.writer(t, lineterminator='\n'); w.writerow(h); w.writerows(rows); z.writestr(zipfile.ZipInfo(n, (2026, 12, 28, 9, 0, 0)), t.getvalue())
