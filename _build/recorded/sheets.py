# Builds the practice files for the Google Sheets course, and prints the numbers that the clips must show. Run: python sheets.py OUTDIR
import sys, datetime as dt, random, collections
from book import *
KINDS = [('Venue', 900, 4200), ('Food', 300, 2600), ('Travel', 80, 900), ('Print', 60, 700), ('Staff', 200, 1500)]
PEOPLE = ['Amira', 'Ben', 'Chloe', 'Diego']; EV = ['Spring fair', 'Book night', 'Food market', 'Tech day']
def rows(n, seed, cities):
    random.seed(seed); o = []
    for i in range(n):
        k, lo, hi = random.choice(KINDS); d = dt.date(2027, 1, 4) + dt.timedelta(days=round(i * 175 / n)); o.append([d, random.choice(EV), random.choice(cities), k, random.choice(PEOPLE), round(random.uniform(lo, hi), -1), random.choices(['Approved', 'Waiting', 'Rejected'], [8, 2, 1])[0]])
    return o
def sheet(w, rs):
    w.delete_rows(1, 20); head(w, 1, ['Date', 'Event', 'City', 'Type', 'Who', 'Amount', 'Status'])
    for r, x in enumerate(rs, 2): put(w, r, x); w[f'A{r}'].number_format = 'yyyy-mm-dd'; w[f'F{r}'].number_format = '#,##0'
    [setattr(w.column_dimensions[c], 'width', 15) for c in 'ABCDEFG']
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); S, N = rows(120, 5, ['Leeds', 'York', 'Hull']), rows(60, 9, ['Dublin', 'Cork'])
    b = Book('x', 'x', []); w = b.wb.active; w.title = 'Costs'; sheet(w, S)
    w = b.wb.create_sheet('Budget'); head(w, 1, ['Type', 'Budget', 'Spent', 'Left'])
    for r, (k, v) in enumerate([('Venue', 45000), ('Food', 36000), ('Travel', 12000), ('Print', 7000), ('Staff', 14000)], 2): put(w, r, [k, v]); w[f'B{r}'].number_format = '#,##0'
    [setattr(w.column_dimensions[c], 'width', 14) for c in 'ABCD']; b.wb.create_sheet('Summary'); b.save(f'{o}/marlow-costs.xlsx')
    b = Book('x', 'x', []); w = b.wb.active; w.title = 'Costs'; sheet(w, N); b.save(f'{o}/marlow-ireland-costs.xlsx')
    def by(rs, i, ok=True): c = collections.Counter(); [c.update({x[i]: x[5]}) for x in rs if not ok or x[6] == 'Approved']; return [(k, int(v)) for k, v in c.most_common()]
    print('all rows', len(S), int(sum(x[5] for x in S)), 'status', collections.Counter(x[6] for x in S)); print('approved by type', by(S, 3), sum(v for _, v in by(S, 3)))
    m = collections.defaultdict(collections.Counter); [m[x[3]].update({x[0].month: int(x[5])}) for x in S if x[6] == 'Approved']; print({k: [v[i] for i in range(1, 7)] for k, v in m.items()})
    print('Ireland', len(N), int(sum(x[5] for x in N)), 'approved', sum(v for _, v in by(N, 3)), by(N, 2))
