-- 1. Big orders
SELECT order_id, day, amount
FROM orders
WHERE amount >= 1000
ORDER BY amount DESC;

-- 2. Revenue by month
SELECT substr(day, 1, 7) AS month,
ROUND(SUM(amount)) AS revenue,
COUNT(*) AS orders
FROM orders
GROUP BY month;

-- 3. Revenue by region
SELECT c.region, ROUND(SUM(o.amount)) AS revenue
FROM orders AS o
JOIN customers AS c
ON c.customer_id = o.customer_id
GROUP BY c.region;

-- 3. Orders without a customer
SELECT COUNT(*) AS orders, SUM(o.amount) AS revenue
FROM orders AS o
LEFT JOIN customers AS c
ON c.customer_id = o.customer_id
WHERE c.customer_id IS NULL;

-- 3. Margin by product
SELECT p.product, ROUND(SUM(o.amount)) AS revenue,
ROUND(100 * (1 - SUM(o.quantity * p.unit_cost) / SUM(o.amount)), 1) AS margin
FROM orders AS o
JOIN products AS p ON p.product_id = o.product_id
GROUP BY p.product ORDER BY margin;

-- 4. Wrong on purpose: counts every order 12 times
SELECT c.region, ROUND(SUM(o.amount)) AS actual
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
JOIN budget AS b ON b.region = c.region
GROUP BY c.region;

-- 4. Budget against actual
WITH actual AS (
SELECT c.region, SUM(o.amount) AS revenue
FROM orders AS o JOIN customers AS c ON c.customer_id = o.customer_id
GROUP BY c.region),
plan AS (SELECT region, SUM(revenue) AS budget FROM budget GROUP BY region)
SELECT plan.region, ROUND(revenue) AS actual, budget, ROUND(revenue - budget) AS difference
FROM plan JOIN actual ON actual.region = plan.region
ORDER BY difference;

-- 4. East by month
WITH actual AS (
SELECT substr(o.day, 1, 7) AS month, SUM(o.amount) AS revenue
FROM orders AS o JOIN customers AS c ON c.customer_id = o.customer_id
WHERE c.region = 'East' GROUP BY month)
SELECT b.month, b.revenue AS budget, ROUND(a.revenue - b.revenue) AS difference
FROM budget AS b JOIN actual AS a ON a.month = b.month
WHERE b.region = 'East' AND b.month >= '2026-07';

-- 5. Who buys less
WITH t AS (
SELECT c.name,
SUM(CASE WHEN o.day < '2026-09-01' THEN o.amount ELSE 0 END) / 8 AS early,
SUM(CASE WHEN o.day >= '2026-09-01' THEN o.amount ELSE 0 END) / 4 AS late
FROM orders AS o JOIN customers AS c ON c.customer_id = o.customer_id
WHERE c.region = 'East' GROUP BY c.customer_id, c.name)
SELECT name, ROUND(early) AS early, ROUND(late) AS late, ROUND(late - early) AS change
FROM t ORDER BY change;
