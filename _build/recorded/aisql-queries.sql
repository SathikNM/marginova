-- SQL with AI for Finance: all queries of the course, for copperkettle.db (SQLite). Open the database in DB Browser, and paste one query at a time.

-- Lesson 1: what's in the column status?
SELECT status, COUNT(*) AS invoices, SUM(amount) AS dollars
FROM invoices
GROUP BY status;

-- Lesson 1: revenue in 2026, without the drafts and the cancelled ones
SELECT SUM(amount) AS revenue
FROM invoices
WHERE status IN ('open', 'paid');

-- Lesson 1: and what does the ledger say?
SELECT account, name, SUM(amount) AS dollars
FROM ledger
GROUP BY account, name;

-- Lesson 2: November, the wrong way. It loses the last day
SELECT COUNT(*) AS invoices, SUM(amount) AS revenue
FROM invoices
WHERE status IN ('open', 'paid')
AND created BETWEEN '2026-11-01' AND '2026-11-30';

-- Lesson 2: November, the right way
SELECT COUNT(*) AS invoices, SUM(amount) AS revenue
FROM invoices
WHERE status IN ('open', 'paid')
AND created >= '2026-11-01' AND created < '2026-12-01';

-- Lesson 3: what's still open? The wrong way. Invoices with two payments count twice
SELECT SUM(i.amount) - SUM(p.amount) AS still_open
FROM invoices AS i
LEFT JOIN payments AS p ON p.invoice_id = i.invoice_id
WHERE i.status IN ('open', 'paid');

-- Lesson 3: the right way. First add up the payments, then join
WITH paid AS (
SELECT invoice_id, SUM(amount) AS paid
FROM payments GROUP BY invoice_id)
SELECT SUM(i.amount - COALESCE(p.paid, 0)) AS still_open
FROM invoices AS i
LEFT JOIN paid AS p ON p.invoice_id = i.invoice_id
WHERE i.status IN ('open', 'paid');

-- Lesson 3: who owes us money, and how much of it is late? The 30th of November is our day
WITH paid AS (
SELECT invoice_id, SUM(amount) AS paid
FROM payments GROUP BY invoice_id)
SELECT c.name, SUM(i.amount - COALESCE(p.paid, 0)) AS still_open,
SUM(CASE WHEN i.due < '2026-11-30' THEN i.amount - COALESCE(p.paid, 0) ELSE 0 END) AS late
FROM invoices AS i
JOIN customers AS c ON c.customer_id = i.customer_id
LEFT JOIN paid AS p ON p.invoice_id = i.invoice_id
WHERE i.status IN ('open', 'paid')
GROUP BY c.name HAVING still_open <> 0
ORDER BY late DESC, still_open DESC;

-- Lesson 4: how many days until they pay? It only sees the invoices that are paid
SELECT substr(i.created, 1, 7) AS month,
ROUND(AVG(julianday(p.paid_on) - julianday(date(i.created))), 1) AS days
FROM invoices AS i
JOIN payments AS p ON p.invoice_id = i.invoice_id
GROUP BY month;

-- Lesson 4: a fair question. How much was paid on time? Only invoices that are due
WITH paid AS (
SELECT invoice_id, SUM(amount) AS paid, MAX(paid_on) AS last_day
FROM payments GROUP BY invoice_id)
SELECT CASE WHEN i.created < '2026-06-01' THEN 'January to May' ELSE 'June to October' END AS period,
SUM(i.amount) AS invoiced,
ROUND(100.0 * SUM(CASE WHEN p.paid >= i.amount AND p.last_day <= i.due THEN i.amount ELSE 0 END) / SUM(i.amount), 1) AS on_time
FROM invoices AS i
LEFT JOIN paid AS p ON p.invoice_id = i.invoice_id
WHERE i.status IN ('open', 'paid') AND i.due <= '2026-11-30'
GROUP BY period;

-- Lesson 4: which customers got slower?
SELECT c.name,
ROUND(AVG(CASE WHEN i.created < '2026-06-01' THEN julianday(p.paid_on) - julianday(date(i.created)) END)) AS before_june,
ROUND(AVG(CASE WHEN i.created >= '2026-06-01' THEN julianday(p.paid_on) - julianday(date(i.created)) END)) AS since_june
FROM invoices AS i
JOIN payments AS p ON p.invoice_id = i.invoice_id
JOIN customers AS c ON c.customer_id = i.customer_id
GROUP BY c.name ORDER BY since_june - before_june DESC LIMIT 5;

-- Lesson 5: five tests in one query. Run it before each report. 0 is good
WITH paid AS (SELECT invoice_id, SUM(amount) AS paid FROM payments GROUP BY invoice_id),
good AS (SELECT i.*, COALESCE(p.paid, 0) AS paid FROM invoices AS i
LEFT JOIN paid AS p ON p.invoice_id = i.invoice_id WHERE i.status IN ('open', 'paid')),
tests AS (
SELECT 1 AS nr, 'Revenue against the ledger' AS test, (SELECT SUM(amount) FROM good) + (SELECT SUM(amount) FROM ledger WHERE account = 4000) AS result
UNION ALL SELECT 2, 'Open invoices against the ledger', (SELECT SUM(amount - paid) FROM good) - (SELECT SUM(amount) FROM ledger WHERE account = 1200)
UNION ALL SELECT 3, 'Invoices without a customer', (SELECT COUNT(*) FROM good WHERE customer_id NOT IN (SELECT customer_id FROM customers))
UNION ALL SELECT 4, 'Paid more than the invoice', (SELECT COUNT(*) FROM good WHERE paid > amount)
UNION ALL SELECT 5, 'Payments for cancelled invoices', (SELECT COUNT(*) FROM payments WHERE invoice_id NOT IN (SELECT invoice_id FROM good)))
SELECT test, result, CASE WHEN result = 0 THEN 'ok' ELSE 'look' END AS answer FROM tests ORDER BY nr;

-- Lesson 5: which one is it?
SELECT c.name, i.invoice_id, i.amount, COUNT(*) AS payments, SUM(p.amount) AS paid
FROM invoices AS i
JOIN customers AS c ON c.customer_id = i.customer_id
JOIN payments AS p ON p.invoice_id = i.invoice_id
GROUP BY i.invoice_id HAVING paid > i.amount;
