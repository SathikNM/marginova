# Builds the database for the SQL course. Run: python sql.py OUTDIR
import sys, os, random, sqlite3, datetime as dt
REG = [('North', .26), ('South', .31), ('East', .18), ('West', .25)]
A = ['Alder', 'Birch', 'Cedar', 'Dune', 'Ember', 'Fjord', 'Grove', 'Haven', 'Iris', 'Juno', 'Kite', 'Lark', 'Maple', 'Nova', 'Opal', 'Pine']; B = ['Hotel', 'Cafe', 'Clinic', 'School', 'Kitchen', 'Bakery']
P = [('Paper towels, box', 'Paper', 14.0, 24), ('Napkins, box', 'Paper', 9.5, 17), ('Coffee cups, box', 'Paper', 21.0, 34), ('Floor cleaner, 5 l', 'Cleaning', 11.0, 22), ('Glass cleaner, 5 l', 'Cleaning', 8.0, 18), ('Hand soap, 5 l', 'Cleaning', 7.5, 19), ('Gloves, box', 'Safety', 6.0, 13), ('Aprons, pack', 'Safety', 18.0, 32), ('First aid kit', 'Safety', 26.0, 45), ('Trash bags, box', 'Paper', 16.5, 26), ('Dish tabs, box', 'Cleaning', 23.0, 27), ('Hair nets, box', 'Safety', 5.0, 12)]
SEASON = [.86, .84, .95, .98, 1.02, 1.08, 1.12, 1.10, 1.02, .98, 1.0, 1.05]
def make(path):
    random.seed(8); os.path.exists(path) and os.remove(path); c = sqlite3.connect(path)
    c.executescript('CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, name TEXT, region TEXT);CREATE TABLE products (product_id INTEGER PRIMARY KEY, product TEXT, category TEXT, unit_cost REAL);CREATE TABLE orders (order_id INTEGER PRIMARY KEY, day TEXT, customer_id INTEGER, product_id INTEGER, quantity INTEGER, amount REAL);CREATE TABLE budget (month TEXT, region TEXT, revenue REAL);')
    names = random.sample([f'{a} {b}' for a in A for b in B], 60); cust = []
    for i, n in enumerate(names): cust.append((101 + i, n, random.choices([r for r, _ in REG], [w for _, w in REG])[0], random.choices([1, 2, 5], [6, 3, 1])[0]))
    c.executemany('INSERT INTO customers VALUES (?,?,?)', [x[:3] for x in cust]); c.executemany('INSERT INTO products VALUES (?,?,?,?)', [(i + 1, *p[:3]) for i, p in enumerate(P)]); rows = []
    for m in range(1, 13):
        for _ in range(round(200 * SEASON[m - 1])):
            k = random.choices(cust, [x[3] * (.55 if x[2] == 'East' and m > 8 else 1) for x in cust])[0]; p = random.randrange(12); q = random.choice([2, 3, 4, 5, 6, 8, 10, 12, 20]) * (2 if k[3] == 5 else 1)
            rows.append([f'2026-{m:02}-{random.randint(1, 28):02}', k[0], p + 1, q, round(q * P[p][3] * random.choice([1, 1, 1, .95, .9]), 2)])
    for i in random.sample([i for i, r in enumerate(rows) if '-11-' in r[0] or '-12-' in r[0]], 23): rows[i][1] = random.choice([161, 162, 163])  # three new customers that nobody added to the customer table
    rows.sort(key=lambda r: r[0]); c.executemany('INSERT INTO orders VALUES (?,?,?,?,?,?)', [(5001 + i, *r) for i, r in enumerate(rows)])
    tot = {r: v for r, v in c.execute('SELECT region, SUM(amount) FROM orders JOIN customers USING (customer_id) GROUP BY region')}; f = {'North': .97, 'South': 1.03, 'East': 1.12, 'West': .96}
    c.executemany('INSERT INTO budget VALUES (?,?,?)', [(f'2026-{m:02}', r, round(tot[r] * f[r] / 12 * SEASON[m - 1], -2)) for m in range(1, 13) for r, _ in REG]); c.commit(); return c
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); c = make(f'{o}/fernway.db')
    for q in sys.argv[2:]:
        print('>>', q); cur = c.execute(q); print([d[0] for d in cur.description]); [print(' ', r) for r in cur.fetchall()[:14]]
