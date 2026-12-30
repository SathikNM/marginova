# Builds the database for SQL with AI for Finance: Copper Kettle leases coffee machines to offices. Run: python aisql.py OUTDIR
import sys, os, random, sqlite3
from datetime import date, timedelta
random.seed(37); o = sys.argv[1]; os.makedirs(o, exist_ok=True); p = f'{o}/copperkettle.db'
if os.path.exists(p): os.remove(p)
db = sqlite3.connect(p); X = db.execute
X('CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, name TEXT, city TEXT, since TEXT)')
X('CREATE TABLE invoices (invoice_id INTEGER PRIMARY KEY, customer_id INTEGER, created TEXT, due TEXT, kind TEXT, amount INTEGER, status TEXT)')
X('CREATE TABLE payments (payment_id INTEGER PRIMARY KEY, invoice_id INTEGER, paid_on TEXT, amount INTEGER)')
X('CREATE TABLE ledger (month TEXT, account INTEGER, name TEXT, amount INTEGER)')
A = 'Alder Amber Apex Aspen Beacon Birch Bright Canvas Cedar Clover Coral Delta Ember Falcon Fjord Garnet Granite Harvest Hazel Indigo Juniper Kestrel Lantern Linden Maple Meadow Nimbus Orchard Osprey Pebble Quartz Raven Ridge Sable Spruce Summit Tidal Umber Violet Willow'.split()
B = ['Law', 'Dental', 'Design', 'Insurance', 'Studios', 'Clinic', 'Logistics', 'Media']; C = ['Denver', 'Austin', 'Portland', 'Boston']
cu = [(i + 1, f'{a} {B[i % 8]}', C[i % 4], f'{2021 + i % 5}-{1 + i * 5 % 12:02d}-01') for i, a in enumerate(A)]; db.executemany('INSERT INTO customers VALUES (?,?,?,?)', cu)
END = date(2026, 11, 30); SLOW = {5, 17, 29}; inv = []; pay = []; n = 7000; q = 1
lease = {c[0]: random.choice([240, 320, 450, 600, 780]) for c in cu}; lag0 = {c[0]: random.randint(12, 34) for c in cu}
for s in SLOW: lease[s] = 780; lag0[s] = 24
def add(c, d, t, kind, amt, st=None, two=False):
    global n, q
    n += 1; due = d + timedelta(30); lag = max(4, lag0[c] + random.randint(-6, 6) + (45 if c in SLOW and d >= date(2026, 6, 1) else 0)); on = d + timedelta(lag); status = st or 'open'; got = 0
    if not st:
        if two:
            a = amt // 2; got = a if on <= END else 0
            if got: pay.append([None, n, str(on), a])
            o2 = on + timedelta(14)
            if o2 <= END: pay.append([None, n, str(o2), amt - a]); got = amt
        elif on <= END: pay.append([None, n, str(on), amt]); got = amt
        if got == amt: status = 'paid'
    inv.append((n, c, f'{d} {t}', str(due), kind, amt, status))
for m in range(1, 12):
    last = (date(2026, m + 1, 1) - timedelta(1)).day
    for c in cu: add(c[0], date(2026, m, 1), '08:00', 'lease', lease[c[0]])
    for k in range(26):
        c = random.randint(1, 40); d = random.randint(2, last - 1); amt = random.randint(6, 48) * 10
        add(c, date(2026, m, d), f'{random.randint(9,17):02d}:{random.randint(0,59):02d}', 'coffee', amt, two=k % 9 == 0 and c not in SLOW)
    for k in range(6): add(random.randint(1, 40), date(2026, m, last), f'{random.randint(9,17):02d}:{random.randint(0,59):02d}', 'service', random.randint(20, 90) * 10)
    for k in range(2): add(random.randint(1, 40), date(2026, m, random.randint(3, 27)), '10:30', 'coffee', random.randint(20, 60) * 10, 'void')
for k in range(3): add([4, 11, 26][k], END, '18:05', 'service', [900, 1150, 700][k], 'draft')
dup = next(x for x in pay if x[2] > '2026-10-20' and x[3] == 600); pay.append([None, dup[1], str(date.fromisoformat(dup[2]) + timedelta(6)), 600])
pay.sort(key=lambda x: x[2]); pay = [(5001 + i, *x[1:]) for i, x in enumerate(pay)]
db.executemany('INSERT INTO invoices VALUES (?,?,?,?,?,?,?)', inv); db.executemany('INSERT INTO payments VALUES (?,?,?,?)', pay)
for m in range(1, 12):
    M = f'2026-{m:02d}'; r = sum(i[5] for i in inv if i[2][:7] == M and i[6] in ('open', 'paid')); g = sum(x[3] for x in pay if x[2][:7] == M)
    db.executemany('INSERT INTO ledger VALUES (?,?,?,?)', [(M, 1000, 'Bank', g), (M, 1200, 'Receivables', r - g), (M, 4000, 'Revenue', -r)])
db.commit()
if __name__ == '__main__':
    def show(t, s): print('\n--', t); [print(r) for r in X(s).fetchall()[:14]]
    import shutil; shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'aisql-queries.sql'), f'{o}/queries.sql')
    show('counts', "SELECT (SELECT COUNT(*) FROM customers),(SELECT COUNT(*) FROM invoices),(SELECT COUNT(*) FROM payments)")
    show('status', 'SELECT status, COUNT(*), SUM(amount) FROM invoices GROUP BY status')
    show('all', 'SELECT SUM(amount) FROM invoices'); show('ledger', 'SELECT account, SUM(amount) FROM ledger GROUP BY account')
    show('nov between', "SELECT COUNT(*), SUM(amount) FROM invoices WHERE status IN ('open','paid') AND created BETWEEN '2026-11-01' AND '2026-11-30'")
    show('nov right', "SELECT COUNT(*), SUM(amount) FROM invoices WHERE status IN ('open','paid') AND created >= '2026-11-01' AND created < '2026-12-01'"); show('led nov', "SELECT * FROM ledger WHERE month='2026-11'")
    show('naive open', "SELECT SUM(i.amount), SUM(p.amount), SUM(i.amount)-SUM(p.amount) FROM invoices i LEFT JOIN payments p ON p.invoice_id=i.invoice_id WHERE i.status IN ('open','paid')")
    show('two payments', "SELECT COUNT(*) , SUM(a) FROM (SELECT i.amount a FROM invoices i JOIN payments p ON p.invoice_id=i.invoice_id GROUP BY i.invoice_id HAVING COUNT(*)>1)")
    AG = """WITH paid AS (SELECT invoice_id, SUM(amount) AS paid FROM payments GROUP BY invoice_id),
openinv AS (SELECT i.*, i.amount - COALESCE(p.paid, 0) AS open FROM invoices AS i LEFT JOIN paid AS p ON p.invoice_id = i.invoice_id WHERE i.status IN ('open', 'paid'))"""
    show('aging', AG + """ SELECT CASE WHEN due >= '2026-11-30' THEN '0 not due' WHEN due >= '2026-10-31' THEN '1 to 30' WHEN due>='2026-10-01' THEN '31 to 60' ELSE 'over 60' END b, COUNT(*), SUM(open) FROM openinv WHERE open <> 0 GROUP BY b""")
    show('top', AG + " SELECT c.name, SUM(open) o, SUM(CASE WHEN due < '2026-11-30' THEN open ELSE 0 END) late FROM openinv JOIN customers c USING(customer_id) WHERE open<>0 GROUP BY c.name ORDER BY late DESC")
    show('neg', AG + " SELECT c.name, invoice_id, i.amount, open FROM openinv i JOIN customers c USING(customer_id) WHERE open<0")
    show('avg days', "SELECT substr(i.created,1,7) m, COUNT(*), ROUND(AVG(julianday(p.paid_on)-julianday(date(i.created))),1) FROM invoices i JOIN payments p ON p.invoice_id=i.invoice_id GROUP BY m")
    show('avg days by paid month', "SELECT substr(p.paid_on,1,7) m, COUNT(*), ROUND(AVG(julianday(p.paid_on)-julianday(date(i.created))),1) FROM invoices i JOIN payments p ON p.invoice_id=i.invoice_id GROUP BY m")
    show('share 30', AG + " , f AS (SELECT invoice_id, MAX(paid_on) lastp FROM payments GROUP BY invoice_id) SELECT substr(created,1,7) m, COUNT(*), ROUND(100.0*SUM(CASE WHEN o.open<=0 AND f.lastp<=due THEN o.amount ELSE 0 END)/SUM(o.amount),1) pct FROM openinv o LEFT JOIN f USING(invoice_id) WHERE due<='2026-11-30' GROUP BY m")
    show('slow', "SELECT c.name, ROUND(AVG(CASE WHEN i.created<'2026-06-01' THEN julianday(p.paid_on)-julianday(date(i.created)) END)) a, ROUND(AVG(CASE WHEN i.created>='2026-06-01' THEN julianday(p.paid_on)-julianday(date(i.created)) END)) b FROM invoices i JOIN payments p USING(invoice_id) JOIN customers c USING(customer_id) GROUP BY c.name ORDER BY b-a DESC LIMIT 5")
