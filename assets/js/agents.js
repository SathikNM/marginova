/* Marginova agents. Each one is a set of inputs and a function that turns them into a checked draft.
   They use formulas and rules in the visitor's browser. They do not call an AI service and send nothing.
   To add one: copy an add(...) block, give it a new id and run `node _build/build.mjs`. */
(function () {
  "use strict";
  var list = [], teams = [], team = null;
  var F = function (n, d) {
    if (!isFinite(n)) return "not available";
    var s = Math.abs(n).toLocaleString("en-US", { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
    return (n < 0 && Number(s.replace(/,/g, "")) !== 0 ? "\u2212" : "") + s;
  };
  var P = function (x, d) { return isFinite(x) ? F(x * 100, d == null ? 1 : d) + "%" : "not available"; };
  var S = function (n, d) { return (n > 0 && F(n, d) !== F(0, d) ? "+" : "") + F(n, d); };
  var X = function (n) { return isFinite(n) ? F(n, 1) + "x" : "not available"; };
  var sum = function (rows, k) { return rows.reduce(function (a, r) { return a + (typeof k === "function" ? k(r) : r[k]); }, 0); };
  var desc = function (rows, k) { return rows.slice().sort(function (a, b) { return k(b) - k(a); }); };
  var need = function (ok, msg) { if (!ok) { var e = new Error(msg); e.friendly = true; throw e; } };
  var many = function (n, one, more) { return F(n) + " " + (n === 1 ? one : more || one + "s"); };
  var same = function (a, b) { return Math.abs(a - b) < 0.005; };
  var key = function (s) { return String(s).toLowerCase().replace(/[^a-z0-9]/g, ""); };
  var words = function (s) { return String(s).toLowerCase().split(/[^a-z0-9]+/).filter(function (w) { return w.length > 2; }); };
  var yes = function (s) { return /^(y|yes|true|1)$/i.test(String(s).trim()); };
  var join = function (a) { return a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1]; };
  var T = function (cap, cols, rows) { return { cap: cap, cols: cols, rows: rows }; };
  /* input kinds */
  var n = function (k, label, v, o) { return Object.assign({ k: k, label: label, v: v, type: "n", min: 0 }, o || {}); };
  var neg = { min: null }, whole = { step: 1, min: 1 };
  var w = function (k, label, v) { return { k: k, label: label, v: v, type: "t" }; };
  var tx = function (k, label, v) { return { k: k, label: label, v: v, type: "tx" }; };
  var o = function (k, label, opts, v) { return { k: k, label: label, opts: opts, v: v || opts[0], type: "o" }; };
  var g = function (k, label, cols, rows) { return { k: k, label: label, cols: cols, v: rows, type: "g" }; };
  var group = function (id, name, line, sign) { team = { id: id, name: name, line: line, sign: sign }; teams.push(team); };
  var add = function (id, name, line, inputs, run, sign) { list.push({ id: id, name: name, line: line, team: team.id, sign: sign || team.sign, inputs: inputs, run: run }); };

  /* =============== Month-end close =============== */
  group("close", "Month-end close", "Match, test and schedule, so the books close on time.", "Your accountant");

  add("bank-matcher", "Bank matcher", "Matches bank lines to the ledger and lists what is left on each side.", [
    g("bank", "Bank statement", ["Description", "Amount#"], [["Al Noor Trading", 12500], ["Office rent", -8000], ["Card fees", -145], ["Harbour Foods", 4860], ["Payroll", -31200]]),
    g("led", "Ledger", ["Description", "Amount#"], [["Al Noor Trading INV 204", 12500], ["Rent October", -8000], ["Harbour Foods INV 211", 4680], ["Payroll October", -31200], ["City Cafe INV 215", 2300]])
  ], function (v) {
    var L = v.led.map(function (r) { return { d: r[0], a: r[1], used: false }; }), left = [], done = 0;
    v.bank.forEach(function (b) {
      var c = L.filter(function (l) { return !l.used && same(l.a, b[1]); });
      if (!c.length) { left.push(b); return; }
      var bw = words(b[0]);
      c = desc(c, function (l) { return words(l.d).filter(function (x) { return bw.indexOf(x) > -1; }).length; });
      c[0].used = true; done++;
    });
    var ll = L.filter(function (l) { return !l.used; }), flags = [];
    left.forEach(function (b) { ll.forEach(function (l) {
      var df = Math.round(Math.abs(b[1] - l.a) * 100);
      if (words(b[0]).some(function (x) { return words(l.d).indexOf(x) > -1; })) flags.push(b[0] + " is " + F(b[1], 2) + " at the bank and " + F(l.a, 2) + " in the ledger." + (df % 9 === 0 ? " The gap divides by 9, which often means two digits were swapped." : ""));
    }); });
    var tb = sum(v.bank, 1), tl = sum(v.led, 1), a = sum(left, 1), b2 = sum(ll, "a");
    return { h: many(done, "line") + " matched, " + many(left.length + ll.length, "line") + " to explain",
      t: [T("Not matched", ["Side", "Description", "Amount"], left.map(function (r) { return ["Bank", r[0], F(r[1], 2)]; }).concat(ll.map(function (l) { return ["Ledger", l.d, F(l.a, 2)]; })))],
      f: flags, q: left.length ? ["Which of the bank lines still need an entry in the ledger?"].concat(ll.length ? ["Which ledger lines have not reached the bank yet, and when should they?"] : []) : [],
      c: [["Difference of " + F(tb - tl, 2) + " between bank and ledger equals the unmatched lines", same(tb - tl, a - b2)]] };
  });

  add("statement-matcher", "Supplier statement matcher", "Compares a supplier's statement with your ledger, invoice by invoice.", [
    g("st", "Supplier statement", ["Invoice", "Amount#"], [["A-1041", 3200], ["A-1046", 1850], ["A-1052", 4100], ["A-1060", 990]]),
    g("led", "Your ledger", ["Invoice", "Amount#"], [["A1041", 3200], ["A1046", 1580], ["A1052", 4100]])
  ], function (v) {
    var L = {}, seen = {}, rows = [], miss = 0, diff = 0;
    v.led.forEach(function (r) { L[key(r[0])] = (L[key(r[0])] || 0) + r[1]; });
    var St = {}; v.st.forEach(function (r) { var k = key(r[0]); if (!St[k]) St[k] = [r[0], 0]; St[k][1] += r[1]; });
    Object.keys(St).forEach(function (k) {
      seen[k] = 1; var s = St[k];
      if (!(k in L)) { miss++; rows.push([s[0], F(s[1], 2), "0.00", "Missing from your ledger"]); }
      else if (!same(L[k], s[1])) { diff++; rows.push([s[0], F(s[1], 2), F(L[k], 2), "Different amount"]); }
    });
    v.led.forEach(function (r) { var k = key(r[0]); if (!seen[k]) { seen[k] = 1; rows.push([r[0], "0.00", F(L[k], 2), "Not on their statement"]); } });
    var a = sum(v.st, 1), b = sum(v.led, 1);
    return { h: rows.length ? "The supplier says " + F(a, 2) + ". Your ledger says " + F(b, 2) : "Both sides agree at " + F(a, 2),
      t: rows.length ? [T("Items to resolve", ["Invoice", "Statement", "Ledger", "What is wrong"], rows)] : [],
      f: miss ? ["You may be missing a cost of " + F(sum(Object.keys(St).filter(function (k) { return !(k in L); }), function (k) { return St[k][1]; }), 2) + " this month."] : [],
      d: rows.length ? "Hello,\n\nWe compared your statement with our records. Please send us a copy of the invoices below, or confirm the correct amount:\n\n" + rows.map(function (r) { return r[0] + ": your figure " + r[1] + ", our figure " + r[2]; }).join("\n") + "\n\nThank you." : "",
      c: [["Listed differences add up to " + F(a - b, 2), same(sum(rows, function (r) { return num(r[1]) - num(r[2]); }), a - b)]] };
  });
  var num = function (s) {
    s = String(s == null ? "" : s).trim(); if (!s) return NaN;
    var m = /^\(.*\)$/.test(s) || /^[-\u2212]/.test(s) || /[-\u2212]$/.test(s), x = s.replace(/[^\d.]/g, "");
    return x && !isNaN(x) ? (m ? -1 : 1) * Number(x) : NaN;
  };

  add("journal-tester", "Journal tester", "Checks that journals balance and points at entries worth a second look.", [
    g("j", "Journal lines", ["Journal", "Account", "Debit#", "Credit#"], [["J101", "Rent", 8000, 0], ["J101", "Bank", 0, 8000], ["J102", "Consulting", 25000, 0], ["J102", "Accruals", 0, 25000], ["J103", "Travel", 1240, 0], ["J103", "Bank", 0, 1420]]),
    n("big", "Look closely at entries above", 20000)
  ], function (v) {
    var J = {}; v.j.forEach(function (r) { (J[r[0]] = J[r[0]] || []).push(r); });
    var f = [], rows = Object.keys(J).map(function (k) {
      var d = sum(J[k], 2), c = sum(J[k], 3), ok = same(d, c), notes = [];
      if (!ok) notes.push("Out by " + F(Math.abs(d - c), 2) + (Math.round(Math.abs(d - c) * 100) % 9 === 0 ? ", digits may be swapped" : ""));
      if (Math.max(d, c) >= v.big) notes.push("Large");
      if (d >= 5000 && d % 5000 === 0) notes.push("Round number, ask for support");
      if (notes.length) f.push(k + ": " + notes.join(". ") + ".");
      return [k, F(d, 2), F(c, 2), ok ? "Balances" : "Does not balance"];
    });
    var bad = rows.filter(function (r) { return r[3] !== "Balances"; }).length;
    return { h: bad ? many(bad, "journal does", "journals do") + " not balance" : "All " + rows.length + " journals balance", t: [T("By journal", ["Journal", "Debit", "Credit", "Result"], rows)], f: f,
      q: f.length ? ["Who prepared these, and what document supports each one?"] : [], c: [["Total debits equal total credits", same(sum(v.j, 2), sum(v.j, 3))]] };
  });

  add("accrual-finder", "Accrual finder", "Spots regular costs that are missing this month and suggests an accrual.", [
    g("c", "Costs by supplier", ["Supplier", "3 months ago#", "2 months ago#", "Last month#", "This month#"], [["Electricity", 910, 940, 925, 0], ["Cleaning", 600, 600, 600, 600], ["Agency", 4200, 3900, 4100, 1500], ["Legal", 0, 0, 2800, 0]])
  ], function (v) {
    var rows = [], total = 0, seen = [];
    v.c.forEach(function (r) {
      var a = [r[1], r[2], r[3]], avg = (a[0] + a[1] + a[2]) / 3, regular = Math.min.apply(0, a) > 0;
      if (regular && r[4] < avg * 0.75) { var x = avg - r[4]; total += x; rows.push([r[0], F(avg), F(r[4]), F(x)]); }
      else if (!regular && r[3] > 0 && r[4] === 0) seen.push(r[0] + " appeared last month but is not a monthly cost, so I left it out.");
    });
    return { h: rows.length ? "Costs look " + F(total) + " too low this month" : "No regular cost looks missing", t: rows.length ? [T("Suggested accruals", ["Supplier", "Usual month", "Booked", "Accrue"], rows)] : [],
      f: seen, d: rows.length ? "Debit expenses " + F(total) + ", credit accruals " + F(total) + ". Reverse on day 1 of next month.\nBasis: average of the last three months, less the amount already booked." : "",
      q: rows.map(function (r) { return "Did we use " + r[0] + " this month? If so, is " + r[3] + " close to the bill you expect?"; }) };
  });

  add("prepayment-scheduler", "Prepayment scheduler", "Spreads costs paid in advance over the months they cover.", [
    g("p", "Payments made in advance", ["What it covers", "Amount#", "Months covered#", "Months used, including this one#"], [["Insurance", 12000, 12, 4], ["Software licence", 5400, 12, 1], ["Trade fair", 3000, 1, 1]])
  ], function (v) {
    need(v.p.every(function (r) { return r[2] > 0; }), "Each line needs at least one month covered.");
    var cost = 0, bal = 0, rows = v.p.map(function (r) {
      var u = Math.max(0, Math.min(r[3], r[2])), m = u > 0 && r[3] <= r[2] ? r[1] / r[2] : 0, b = r[1] - r[1] / r[2] * u; cost += m; bal += b; return [r[0], F(m), F(r[1] - b), F(b)];
    });
    return { h: "Charge " + F(cost) + " this month and carry " + F(bal) + " forward", t: [T("Schedule", ["Item", "This month", "Charged to date", "Still prepaid"], rows)],
      d: "Debit expenses " + F(cost) + ", credit prepayments " + F(cost) + ".", c: [["Charged to date plus still prepaid equals the amount paid", true]].map(function (c) { return [c[0], same(sum(v.p, 1), sum(v.p, function (r) { return r[1] / r[2] * Math.max(0, Math.min(r[3], r[2])); }) + bal)]; }),
      f: v.p.filter(function (r) { return r[3] > r[2]; }).map(function (r) { return r[0] + " is past its last month. Its balance should be zero."; }) };
  });

  add("depreciation-scheduler", "Depreciation scheduler", "Works out the monthly charge and the value left for each asset.", [
    g("a", "Assets", ["Asset", "Cost#", "Value at the end#", "Life in years#", "Months used#"], [["Delivery van", 90000, 18000, 5, 14], ["Laptops", 24000, 0, 3, 36], ["Oven", 36000, 6000, 10, 40]])
  ], function (v) {
    need(v.a.every(function (r) { return r[3] > 0; }), "Each asset needs a life in years.");
    var m = 0, nb = 0, f = [], rows = v.a.map(function (r) {
      var life = r[3] * 12, per = (r[1] - r[2]) / life, used = Math.min(r[4], life), dep = per * used, live = r[4] < life;
      if (r[2] > r[1]) f.push(r[0] + ": the end value is higher than the cost.");
      if (!live) f.push(r[0] + " is fully depreciated. Is it still in use?");
      m += live ? per : 0; nb += r[1] - dep; return [r[0], F(live ? per : 0), F(dep), F(r[1] - dep)];
    });
    return { h: "The next monthly charge is " + F(m) + ", with " + F(nb) + " of value left", t: [T("Straight line", ["Asset", "Next month", "To date", "Value left"], rows)], f: f, d: "Debit depreciation expense " + F(m) + ", credit accumulated depreciation " + F(m) + "." };
  });

  add("trial-balance-checker", "Trial balance checker", "Finds out why a trial balance does not balance.", [
    g("t", "Trial balance", ["Account", "Debit#", "Credit#"], [["Bank", 42000, 0], ["Customers", 78000, 0], ["Stock", 47000, 0], ["Suppliers", 0, 38000], ["Capital", 0, 50000], ["Sales", 0, 240000], ["Cost of sales", 121000, 0], ["Overheads", 38900, 0], ["Sales returns", 0, 550]])
  ], function (v) {
    var d = sum(v.t, 1), c = sum(v.t, 2), x = Math.abs(d - c), f = [];
    if (!same(d, c)) {
      v.t.forEach(function (r) { var a = r[1] + r[2]; if (same(a, x / 2) && a) f.push(r[0] + " is exactly half the gap, so it may be on the wrong side."); if (same(a, x) && a) f.push(r[0] + " equals the gap. Its other half may be missing."); });
      if (Math.round(x * 100) % 9 === 0) f.push("The gap divides by 9. Look for two swapped digits, such as 540 typed as 450.");
    }
    v.t.forEach(function (r) {
      if (r[1] && r[2]) f.push(r[0] + " has both a debit and a credit.");
      if (/bank|stock|customers|receivable|expense|overhead|cost|return/i.test(r[0]) && r[2] > 0 && !r[1]) f.push(r[0] + " usually sits on the debit side.");
      if (/supplier|payable|capital|^sales$|revenue|loan/i.test(r[0]) && r[1] > 0 && !r[2]) f.push(r[0] + " usually sits on the credit side.");
    });
    return { h: same(d, c) ? "It balances at " + F(d, 2) : "It is out by " + F(x, 2), t: [T("Totals", ["Side", "Amount"], [["Debit", F(d, 2)], ["Credit", F(c, 2)], ["Difference", F(d - c, 2)]])], f: f, q: f.length ? ["Can you open each account above and check the entry behind it?"] : [], c: [["Debits equal credits", same(d, c)]] };
  });

  add("group-matcher", "Group balance matcher", "Compares what group companies say they owe each other.", [
    g("i", "Balances between companies", ["Owed to", "Owed by", "Owed to says#", "Owed by says#"], [["Trading Co", "Retail Co", 45000, 45000], ["Trading Co", "Services Co", 18200, 12200], ["Holding Co", "Trading Co", 60000, 60500]])
  ], function (v) {
    var bad = v.i.filter(function (r) { return !same(r[2], r[3]); });
    return { h: bad.length ? many(bad.length, "pair does", "pairs do") + " not agree" : "All " + v.i.length + " pairs agree", t: [T("Pairs", ["Owed to", "Owed by", "First says", "Second says", "Gap"], v.i.map(function (r) { return [r[0], r[1], F(r[2]), F(r[3]), F(r[2] - r[3])]; }))],
      f: bad.length ? ["Until these agree, the group accounts will carry a difference of " + F(Math.abs(sum(bad, function (r) { return r[2] - r[3]; }))) + "."] : [], q: bad.map(function (r) { return "Has " + r[1] + " booked everything " + r[0] + " charged? The gap is " + F(Math.abs(r[2] - r[3])) + "."; }) };
  });

  add("deferred-income", "Deferred income agent", "Splits contracts into income you have earned and income still to earn.", [
    g("c", "Contracts", ["Customer", "Contract value#", "Months#", "Months delivered#", "Billed so far#"], [["Orbit Ltd", 24000, 12, 5, 24000], ["Palm Group", 36000, 12, 6, 9000], ["Delta Co", 9000, 3, 3, 9000]])
  ], function (v) {
    need(v.c.every(function (r) { return r[2] > 0; }), "Each contract needs a length in months.");
    var e = 0, df = 0, ac = 0, rows = v.c.map(function (r) { var x = r[1] * Math.min(r[3], r[2]) / r[2], gap = r[4] - x; e += x; if (gap > 0) df += gap; else ac -= gap; return [r[0], F(x), F(r[4]), gap > 0.5 ? F(gap) + " deferred" : gap < -0.5 ? F(-gap) + " to bill" : "Even"]; });
    return { h: F(e) + " earned, " + F(df) + " deferred and " + F(ac) + " still to bill", t: [T("By contract", ["Customer", "Earned", "Billed", "Balance"], rows)],
      f: ac > 0.5 ? ["You delivered " + F(ac) + " that nobody has been billed for."] : [], q: ["Is the service delivered evenly each month? If not, this split needs another basis."], c: [["Billed equals earned plus deferred less unbilled", same(sum(v.c, 4), e + df - ac)]] };
  });

  add("close-planner", "Close planner", "Orders your close tasks and shows which ones hold up the finish.", [
    g("t", "Tasks", ["Task", "Days needed#", "Starts after"], [["Bank matching", 1, ""], ["Supplier cut-off", 2, ""], ["Stock count", 2, ""], ["Accruals", 1, "Supplier cut-off"], ["Stock value", 1, "Stock count"], ["Payroll journal", 1, ""], ["Review", 1, "Accruals, Stock value, Bank matching, Payroll journal"], ["Report", 2, "Review"]]),
    n("goal", "Finish by working day", 5, whole)
  ], function (v) {
    var M = {}, vis = {}; v.t.forEach(function (r) { M[key(r[0])] = { n: r[0], d: r[1], a: r[2].split(",").map(key).filter(Boolean) }; });
    var end = function (k) {
      var t = M[k]; if (t.e != null) return t.e; need(!vis[k], "Two tasks wait for each other. Check the task \u201c" + t.n + "\u201d."); vis[k] = 1;
      t.s = 0; t.a.forEach(function (x) { need(M[x], "\u201c" + t.n + "\u201d starts after a task that is not in the list."); var e = end(x); if (e > t.s) { t.s = e; t.by = x; } });
      return t.e = t.s + t.d;
    };
    var ks = Object.keys(M); ks.forEach(end); var last = desc(ks, function (k) { return M[k].e; })[0], path = [], p = last;
    while (p) { path.unshift(M[p].n); p = M[p].by; }
    var fin = M[last].e;
    return { h: "You finish on day " + F(Math.ceil(fin)) + (fin > v.goal ? ", " + many(Math.ceil(fin - v.goal), "day") + " late" : ", inside your target"),
      t: [T("Calendar", ["Task", "Starts on day", "Done on day"], ks.sort(function (a, b) { return M[a].s - M[b].s; }).map(function (k) { return [M[k].n, F(Math.floor(M[k].s) + 1), F(Math.max(1, Math.ceil(M[k].e)))]; }))],
      f: ["The chain that sets the date: " + path.join(", then ") + ".", "Speeding up any other task will not finish the close sooner."], q: ["Which task in that chain could start before month end?"] };
  });

  /* =============== Bills and buying =============== */
  group("bills", "Bills and buying", "Pay the right amount, to the right supplier, once.", "Whoever approves payments");

  add("duplicate-finder", "Duplicate bill finder", "Finds bills that may have been entered or paid twice.", [
    g("b", "Bills", ["Supplier", "Invoice", "Amount#"], [["Gulf Print", "GP-881", 1450], ["Gulf Print", "GP881", 1450], ["Nour Supplies", "5521", 3200], ["Nour Supplies", "5531", 3200], ["Swift Couriers", "SC-19", 260]])
  ], function (v) {
    var rows = [], risk = 0, hit = {};
    v.b.forEach(function (a, i) { v.b.slice(i + 1).forEach(function (b, j) {
      if (key(a[0]) !== key(b[0]) || !same(a[2], b[2])) return;
      var sameNo = key(a[1]) === key(b[1]); rows.push([a[0], a[1] + " and " + b[1], F(a[2], 2), sameNo ? "Very likely" : "Check"]); if (!hit[i + 1 + j]) { hit[i + 1 + j] = 1; risk += b[2]; }
    }); });
    return { h: rows.length ? "Up to " + F(risk, 2) + " may be billed twice" : "No duplicates found in " + many(v.b.length, "bill"), t: rows.length ? [T("Pairs to check", ["Supplier", "Invoices", "Amount", "How likely"], rows)] : [],
      f: rows.length ? ["\u201cVery likely\u201d means the same number once dashes and spaces are removed. \u201cCheck\u201d means the same supplier and amount."] : [], q: rows.map(function (r) { return "Did " + r[0] + " deliver twice, or send " + r[1] + " for the same thing?"; }) };
  });

  add("bank-change-guard", "Bank detail guard", "Stops a payment when a supplier's bank details have changed.", [
    g("s", "Payments waiting", ["Supplier", "Account on file, last 4", "Account on bill, last 4", "Amount#", "Confirmed by phone?"], [["Gulf Print", "4471", "4471", 1450, "No"], ["Nour Supplies", "9023", "1187", 32000, "No"], ["Swift Couriers", "3310", "7765", 260, "Yes"]])
  ], function (v) {
    var hold = 0, rows = v.s.map(function (r) { var ch = key(r[1]) !== key(r[2]), stop = ch && !yes(r[4]); if (stop) hold += r[3]; return [r[0], F(r[3], 2), stop ? "Hold" : "Clear", ch ? (stop ? "Account changed, nobody has called" : "Account changed, confirmed by phone") : "Same account"]; });
    return { h: hold ? "Hold " + F(hold, 2) + " until someone calls the supplier" : "Nothing needs to be held", t: [T("Payments", ["Supplier", "Amount", "Decision", "Reason"], rows)],
      f: hold ? ["Call a number you already had. Do not use the number on the new bill or in the email."] : [], d: hold ? "Hello,\n\nWe received a bill with bank details that differ from our records. For your protection we have paused the payment. Our team will call you on the number we hold on file to confirm the change." : "" };
  });

  add("three-way-match", "Three-way matcher", "Compares what you ordered, received and were billed for.", [
    g("m", "Order lines", ["Item", "Ordered#", "Received#", "Billed#", "Agreed price#", "Billed price#"], [["Boxes, large", 500, 480, 500, 2.4, 2.4], ["Tape", 200, 200, 200, 1.1, 1.25], ["Labels", 1000, 1000, 1000, 0.08, 0.08]])
  ], function (v) {
    var over = 0, tot = 0, rows = v.m.map(function (r) {
      var pay = Math.min(r[2], r[3], r[1]) * Math.min(r[4], r[5]), bill = r[3] * r[5], w2 = []; over += bill - pay; tot += bill;
      if (r[3] > r[2]) w2.push("Billed for " + F(r[3] - r[2]) + " not received"); if (r[2] > r[1] && r[3] > r[1]) w2.push("More than ordered"); if (r[5] > r[4]) w2.push("Price too high by " + F(r[5] - r[4], 2)); if (r[5] < r[4]) w2.push("Price below agreement");
      return [r[0], F(bill, 2), F(pay, 2), w2.join(". ") || "Matches"];
    });
    return { h: over > 0.005 ? "The bill is " + F(over, 2) + " too high" : "The bill matches the order and delivery", t: [T("Lines", ["Item", "Billed", "Supported", "Result"], rows)],
      d: over > 0.005 ? "Hello,\n\nWe checked your bill of " + F(tot, 2) + " against our order and delivery note. We can support " + F(tot - over, 2) + ". Please send a credit note for " + F(over, 2) + ":\n\n" + rows.filter(function (r) { return r[1] !== r[2]; }).map(function (r) { return r[0] + ": " + r[3]; }).join("\n") + "\n\nThank you." : "" };
  });

  add("payment-run-planner", "Payment run planner", "Chooses which bills to pay when cash cannot cover them all.", [
    n("cash", "Cash in the bank", 60000), n("keep", "Cash to keep back", 20000),
    g("b", "Bills waiting", ["Supplier", "Amount#", "Days late#", "Could stop your work?"], [["Main supplier", 22000, 12, "Yes"], ["Payroll tax", 9500, 0, "Yes"], ["Marketing agency", 11000, 25, "No"], ["Office supplies", 1200, 40, "No"], ["Landlord", 8000, 3, "Yes"]])
  ], function (v) {
    var left = v.cash - v.keep, paid = 0, open = 0, rows = v.b.slice().sort(function (a, b) { return (yes(b[3]) - yes(a[3])) || b[2] - a[2]; }).map(function (r) {
      var p = r[1] <= left; if (p) { left -= r[1]; paid += r[1]; } else open += r[1]; return [r[0], F(r[1]), F(r[2]), p ? "Pay" : "Wait"]; });
    var wait = rows.filter(function (r) { return r[3] === "Wait"; });
    return { h: "Pay " + F(paid) + " now and ask for time on " + F(open), t: [T("In order of priority", ["Supplier", "Amount", "Days late", "Draft decision"], rows)],
      f: ["You would have " + F(v.cash - paid) + " left in the bank."].concat(v.cash < v.keep ? ["Cash is already below the amount you want to keep."] : []), d: wait.length ? "Hello,\n\nWe are planning our payments and cannot settle your invoice in full this week. I would like to agree a date with you today, so you can plan around it. When is a good time to call?" : "", q: ["What cash arrives before the next payment run?"], c: [["Paid plus waiting equals all bills", same(paid + open, sum(v.b, 1))]] };
  });

  add("early-payment", "Early payment agent", "Tells you whether an early payment discount is worth taking.", [
    n("amt", "Invoice amount", 20000), n("disc", "Discount offered, %", 2), n("early", "Pay within, days", 10), n("late", "Normal terms, days", 30), n("rate", "What borrowing costs you a year, %", 9)
  ], function (v) {
    need(v.late > v.early, "The normal terms must be longer than the early payment terms."); need(v.disc > 0 && v.disc < 100, "The discount must be between 0 and 100%.");
    var d = v.disc / 100, y = d / (1 - d) * 365 / (v.late - v.early), save = v.amt * d, cost = v.amt * (1 - d) * v.rate / 100 * (v.late - v.early) / 365;
    return { h: save > cost ? "The discount beats your borrowing cost by " + F(save - cost, 2) : "The discount costs more than it saves", t: [T("The comparison", ["Measure", "Amount"], [["Discount", F(save, 2)], ["Cost of paying " + F(v.late - v.early) + " days sooner", F(cost, 2)], ["Yearly return on paying early", P(y)], ["Your borrowing cost", P(v.rate / 100)]])], q: ["Would paying early leave you short before the next customer payment?"] };
  }, "The finance lead");

  add("supplier-dependence", "Supplier dependence agent", "Shows how much you rely on a few suppliers.", [
    g("s", "Yearly spend", ["Supplier", "Spend#", "Could you replace them in 30 days?"], [["Main fabric mill", 420000, "No"], ["Button maker", 60000, "Yes"], ["Packaging", 85000, "Yes"], ["Freight", 135000, "No"]])
  ], function (v) {
    var t = sum(v.s, 1); need(t > 0, "Enter some spend first."); var r = desc(v.s, function (x) { return x[1]; }), hard = r.filter(function (x) { return !yes(x[2]); }), hs = sum(hard, 1) / t;
    return { h: P(hs, 0) + " of spend sits with suppliers you cannot replace quickly", t: [T("Largest first", ["Supplier", "Spend", "Share", "Replace in 30 days"], r.map(function (x) { return [x[0], F(x[1]), P(x[1] / t), yes(x[2]) ? "Yes" : "No"]; }))],
      f: r[0][1] / t > 0.4 ? [r[0][0] + " alone is " + P(r[0][1] / t, 0) + " of spend. A 5% price rise there costs " + F(r[0][1] * 0.05) + " a year."] : [], q: hard.map(function (x) { return "What would you do in the first week if " + x[0] + " stopped delivering?"; }) };
  }, "The operations lead");

  add("supplier-price-tracker", "Supplier price tracker", "Adds up what supplier price rises cost you in a year.", [
    g("p", "Prices", ["Item", "Old price#", "New price#", "Units a year#"], [["Flour, bag", 14, 15.4, 5200], ["Butter, box", 62, 71, 900], ["Sugar, bag", 11, 10.5, 2400]]), n("rev", "Yearly sales", 1200000)
  ], function (v) {
    need(v.p.every(function (r) { return r[1] > 0; }), "Each item needs an old price."); var r = desc(v.p, function (x) { return (x[2] - x[1]) * x[3]; }), t = sum(r, function (x) { return (x[2] - x[1]) * x[3]; });
    return { h: t > 0 ? "Price changes cost you " + F(t) + " a year" : "Price changes save you " + F(-t) + " a year", t: [T("Largest effect first", ["Item", "Change", "Yearly effect"], r.map(function (x) { return [x[0], (x[2] > x[1] ? "+" : "") + P(x[2] / x[1] - 1), S((x[2] - x[1]) * x[3])]; }))],
      f: v.rev > 0 && t > 0 ? ["To recover it, your own prices would need to rise " + P(t / v.rev, 2) + " with no lost sales."] : [], d: t > 0 ? "Hello,\n\nYour new price for " + r[0][0] + " is " + P(r[0][2] / r[0][1] - 1) + " above the old one. We buy " + F(r[0][3]) + " a year. Before we accept, please tell us what drove the change and what price you can offer for a 12-month commitment." : "" };
  }, "The buyer");

  add("expense-checker", "Expense claim checker", "Checks claims against your limits and finds missing receipts.", [
    g("e", "Claims", ["Person", "Type", "Amount#", "Limit#", "Receipt?"], [["Person A", "Hotel", 620, 500, "Yes"], ["Person A", "Meals", 85, 100, "No"], ["Person B", "Taxi", 40, 60, "Yes"], ["Person B", "Taxi", 40, 60, "Yes"]])
  ], function (v) {
    var seen = {}, ok = 0, ask = 0, rows = v.e.map(function (r) { var w2 = [], k = key(r[0] + r[1] + r[2]); if (r[2] > r[3]) w2.push("Over by " + F(r[2] - r[3], 2)); if (!yes(r[4])) w2.push("No receipt"); if (seen[k]) w2.push("Looks like a repeat"); seen[k] = 1; if (w2.length) ask += r[2]; else ok += r[2]; return [r[0], r[1], F(r[2], 2), w2.join(". ") || "Fine"]; });
    return { h: F(ok, 2) + " is ready to approve and " + F(ask, 2) + " needs an answer", t: [T("Claims", ["Person", "Type", "Amount", "Result"], rows)], d: ask ? "Hello,\n\nWe are ready to pay your claim once we have an answer on these points:\n\n" + rows.filter(function (r) { return r[3] !== "Fine"; }).map(function (r) { return r[1] + ", " + r[2] + ": " + r[3].toLowerCase(); }).join("\n") + "\n\nThank you." : "", c: [["Ready plus queried equals all claims", same(ok + ask, sum(v.e, 2))]] };
  }, "The line manager");

  add("subscription-auditor", "Subscription auditor", "Finds software seats you pay for and nobody uses.", [
    g("s", "Subscriptions", ["Tool", "Cost per seat a month#", "Seats paid#", "Seats used#"], [["Design suite", 55, 12, 5], ["CRM", 40, 20, 19], ["Video calls", 14, 40, 12], ["Survey tool", 30, 3, 0]])
  ], function (v) {
    var r = v.s.map(function (x) { var idle = Math.max(0, x[2] - x[3]); return [x[0], x[1] * x[2] * 12, idle, idle * x[1] * 12, x[3], x[2]]; }), t = sum(r, 3), a = sum(r, 1); r = desc(r, function (x) { return x[3]; });
    return { h: "Unused seats cost " + F(t) + " a year", t: [T("Most to save first", ["Tool", "Yearly cost", "Idle seats", "Could save"], r.map(function (x) { return [x[0], F(x[1]), F(x[2]), F(x[3])]; }))], f: [a ? "That is " + P(t / a, 0) + " of your software bill." : "There is no cost to review."].concat(r.filter(function (x) { return !x[4] && x[5]; }).map(function (x) { return "Nobody uses " + x[0] + ". Cancel it before it renews, or name an owner."; })), q: ["When does each contract renew, and how much notice does it need?"] };
  }, "The budget owner");

  add("order-size", "Order size agent", "Works out how much stock to order and when to order again.", [
    n("d", "Units sold a year", 6000), n("oc", "Cost to place one order", 120), n("uc", "Cost of one unit", 25), n("h", "Yearly cost of holding stock, % of its cost", 20), n("lead", "Days for delivery", 14), n("safe", "Days of extra stock", 7)
  ], function (v) {
    need(v.d > 0 && v.oc > 0 && v.uc > 0 && v.h > 0, "Units, order cost, unit cost and holding cost must be above zero.");
    var hc = v.uc * v.h / 100, q = Math.sqrt(2 * v.d * v.oc / hc), at = v.d / 365 * (v.lead + v.safe);
    return { h: "Order about " + F(Math.round(q)) + " units when stock falls to " + F(Math.ceil(at)), t: [T("The plan", ["Measure", "Amount"], [["Orders a year", F(v.d / q, 1)], ["Ordering cost a year", F(v.d / q * v.oc)], ["Holding cost a year", F(q / 2 * hc)], ["Cash in average stock", F((q / 2 + v.d / 365 * v.safe) * v.uc)]])], f: ["Ordering and holding costs are equal at this size, which is what makes the total lowest."], q: ["Does the supplier have a minimum order?", "Do sales jump in any month? This assumes steady demand."] };
  }, "The buyer");

  /* =============== Customers who owe you =============== */
  group("collect", "Getting paid", "Turn invoices into cash without losing the customer.", "The account manager");

  add("overdue-ranker", "Overdue ranker", "Puts today's collection calls in the right order.", [
    g("i", "Overdue invoices", ["Customer", "Amount#", "Days late#", "Usually pays on time?"], [["Harbour Foods", 18400, 12, "Yes"], ["City Cafe", 6200, 65, "No"], ["Al Noor Trading", 9800, 38, "Yes"], ["Palm Group", 1200, 95, "No"]])
  ], function (v) {
    var r = desc(v.i, function (x) { return x[1] * (1 + x[2] / 30) * (yes(x[3]) ? 1 : 1.3); }), t = sum(r, 1), top = r[0]; need(t > 0, "Enter at least one overdue amount.");
    return { h: "Call " + top[0] + " first. " + F(t) + " is overdue in total", t: [T("Call list", ["Customer", "Amount", "Days late", "How to open"], r.map(function (x) { return [x[0], F(x[1]), F(x[2]), x[2] > 60 ? "Ask for a payment date today" : yes(x[3]) ? "Ask if something went wrong" : "Remind and confirm a date"]; }))],
      f: ["The first two calls cover " + P(sum(r.slice(0, 2), 1) / t, 0) + " of the money.", "I ranked by amount and days late, with extra weight for customers who often pay late."], q: ["Is any of these in dispute? Fix the dispute before you chase."] };
  });

  add("reminder-writer", "Reminder writer", "Writes a payment reminder that fits the customer and the delay.", [
    w("who", "Customer", "Harbour Foods"), w("inv", "Invoice number", "INV 211"), n("amt", "Amount", 4860), n("days", "Days late", 18), o("hist", "Payment history", ["Usually on time", "Often late", "New customer"])
  ], function (v) {
    var firm = v.days > 45 || v.hist === "Often late" && v.days > 14, soft = v.days <= 14 && !firm;
    var open = soft ? "A quick note that invoice " + v.inv + " for " + F(v.amt, 2) + " passed its due date " + many(v.days, "day") + " ago. It may simply have been missed." : firm ? "Invoice " + v.inv + " for " + F(v.amt, 2) + " is now " + many(v.days, "day") + " late." : "I am writing about invoice " + v.inv + " for " + F(v.amt, 2) + ", which is now " + many(v.days, "day") + " past its due date.";
    var close = firm ? "Please reply today with the date we will receive payment. If something is wrong with the invoice, tell me what it is and I will deal with it now. If full payment is difficult, we can agree a plan in writing." : v.hist === "Usually on time" ? "You normally pay on time, so I wanted to check that nothing is wrong. Could you let me know when to expect it, or whether you need another copy?" : "Could you tell me when to expect payment, and whether you need anything else from us?";
    return { h: (firm ? "A firm" : soft ? "A light" : "A friendly but clear") + " reminder for " + v.who, d: "Subject: Invoice " + v.inv + ", " + F(v.amt, 2) + "\n\nHello,\n\n" + open + "\n\n" + close + "\n\nThank you,", f: [firm ? "At this stage, call first and send this straight after." : "If there is no answer in five working days, call."], q: ["Has the customer raised a problem with this invoice?"] };
  });

  add("ageing-builder", "Ageing builder", "Sorts unpaid invoices by how late they are.", [
    g("i", "Unpaid invoices", ["Customer", "Amount#", "Days late#"], [["Harbour Foods", 18400, 12], ["Harbour Foods", 7600, 0], ["City Cafe", 6200, 65], ["Al Noor Trading", 9800, 38], ["Palm Group", 1200, 95]])
  ], function (v) {
    var B = ["Not due", "1 to 30", "31 to 60", "61 to 90", "Over 90"], of = function (d) { return d <= 0 ? 0 : d <= 30 ? 1 : d <= 60 ? 2 : d <= 90 ? 3 : 4; }, t = sum(v.i, 1), b = [0, 0, 0, 0, 0], c = {};
    need(t > 0, "Enter at least one unpaid invoice."); v.i.forEach(function (r) { b[of(r[2])] += r[1]; if (r[2] > 0) c[r[0]] = (c[r[0]] || 0) + r[1]; });
    var top = desc(Object.keys(c), function (k) { return c[k]; });
    return { h: F(t - b[0]) + " of " + F(t) + " is late, or " + P((t - b[0]) / t, 0), t: [T("By age in days", ["Days late", "Amount", "Share"], B.map(function (x, i) { return [x, F(b[i]), P(b[i] / t)]; }))].concat(top.length ? [T("Late by customer", ["Customer", "Late amount"], top.map(function (k) { return [k, F(c[k])]; }))] : []),
      f: b[3] + b[4] ? [F(b[3] + b[4]) + " is more than 60 days late. Consider an allowance for it."] : [], c: [["The age groups add up to the total", same(sum(b, function (x) { return x; }), t)]] };
  });

  add("bad-debt-agent", "Bad debt agent", "Estimates how much of what customers owe may never arrive.", [
    g("a", "Unpaid by age", ["Age group", "Amount#", "Expected loss, %#"], [["Not due", 210000, 1], ["1 to 30 days", 64000, 3], ["31 to 60 days", 28000, 10], ["61 to 90 days", 12000, 25], ["Over 90 days", 9000, 50]]), n("have", "Allowance already booked", 9000)
  ], function (v) {
    var need2 = sum(v.a, function (r) { return r[1] * r[2] / 100; }), t = sum(v.a, 1), x = need2 - v.have; need(t > 0, "Enter the amounts customers owe.");
    return { h: x >= 0 ? "Add " + F(x) + " to the allowance" : "The allowance is " + F(-x) + " more than you need", t: [T("Expected loss", ["Age group", "Unpaid", "Rate", "Loss"], v.a.map(function (r) { return [r[0], F(r[1]), P(r[2] / 100), F(r[1] * r[2] / 100)]; }))], f: ["The total allowance would be " + F(need2) + ", or " + P(need2 / t) + " of unpaid invoices."],
      d: (x >= 0 ? "Debit bad debt expense " + F(x) + ", credit allowance for bad debts " + F(x) : "Debit allowance for bad debts " + F(-x) + ", credit bad debt expense " + F(-x)) + ".", q: ["What did you actually lose in each group over the last two years? Use those rates instead of my examples.", "Does any single customer need its own estimate?"] };
  }, "The finance lead");

  add("collection-days", "Collection days coach", "Shows the cash you would free by collecting faster.", [
    n("rev", "Yearly sales on credit", 2400000), n("ar", "Unpaid by customers", 420000), n("terms", "Your payment terms, days", 30), n("goal", "Days you want to reach", 45), n("rate", "What borrowing costs you a year, %", 9)
  ], function (v) {
    need(v.rev > 0, "Yearly sales must be above zero."); var d = v.ar / v.rev * 365, free = v.ar - v.rev / 365 * v.goal;
    return { h: free > 0 ? "Reaching " + F(v.goal) + " days would free " + F(free) + " of cash" : "You already collect faster than your goal", t: [T("Where you stand", ["Measure", "Amount"], [["Days to collect now", F(d)], ["Days beyond your terms", F(Math.max(0, d - v.terms))], ["Cash in one day of sales", F(v.rev / 365)], ["Interest saved a year", F(Math.max(0, free) * v.rate / 100)]])],
      f: d > v.terms * 1.5 ? ["Customers take " + X(d / v.terms) + " your agreed terms."] : [], q: ["How many days pass between delivery and sending the invoice?", "Which five customers hold most of the unpaid amount?"] };
  }, "The finance lead");

  add("credit-limit", "Credit limit agent", "Suggests how much credit to give a customer.", [
    n("buy", "Expected purchases a month", 15000), n("terms", "Payment terms, days", 45, { min: 1 }), n("late", "Average days late", 10), o("yrs", "How long have they traded with you?", ["More than 2 years", "6 months to 2 years", "New"]), n("loss", "Largest loss you could absorb", 25000)
  ], function (v) {
    var need2 = v.buy / 30 * (v.terms + v.late), k = v.yrs === "New" ? 0.5 : v.yrs === "More than 2 years" ? 1 : 0.8, pen = v.late > 30 ? 0.5 : v.late > 14 ? 0.75 : 1, lim = Math.min(need2 * k * pen, v.loss); lim = Math.floor(lim / 500) * 500;
    return { h: "Start with a limit of " + F(lim), t: [T("How I got there", ["Step", "Amount"], [["Credit they need on these terms", F(need2)], ["After history with you", F(need2 * k)], ["After late payment", F(need2 * k * pen)], ["Largest loss you accept", F(v.loss)]])],
      f: lim < need2 ? ["The limit is below what they need. Ask for part payment in advance, or shorter terms."] : [], q: ["Have you seen their accounts or a trade reference?", "Who can approve an order above the limit?"] };
  }, "The finance lead");

  add("customer-dependence", "Customer dependence agent", "Shows what happens to profit if a large customer leaves.", [
    g("c", "Customers", ["Customer", "Yearly sales#", "Margin, %#"], [["Harbour Foods", 620000, 22], ["Al Noor Trading", 310000, 34], ["Palm Group", 180000, 38], ["All others", 490000, 40]]), n("oh", "Yearly overheads", 380000)
  ], function (v) {
    var t = sum(v.c, 1), gp = sum(v.c, function (r) { return r[1] * r[2] / 100; }), pr = gp - v.oh; need(t > 0, "Enter some sales first."); var r = desc(v.c.filter(function (x) { return !/other/i.test(x[0]); }), function (x) { return x[1]; }); need(r.length, "Name at least one customer.");
    var x = r[0], after = pr - x[1] * x[2] / 100;
    return { h: "Without " + x[0] + ", profit moves from " + F(pr) + " to " + F(after), t: [T("If one leaves", ["Customer", "Share of sales", "Share of gross profit", "Profit without them"], r.map(function (c) { return [c[0], P(c[1] / t), P(c[1] * c[2] / 100 / gp), F(pr - c[1] * c[2] / 100)]; }))], f: x[1] / t > 0.25 ? [x[0] + " is " + P(x[1] / t, 0) + " of sales. Lenders and buyers will ask about this."] : [], q: ["When does the contract with " + x[0] + " end?", "Which overheads could you cut if they left?"] };
  }, "The owner");

  add("payment-plan", "Payment plan agent", "Turns an overdue balance into a plan both sides can sign.", [
    w("who", "Customer", "City Cafe"), n("debt", "Amount owed", 18600), n("first", "First payment now", 3600), n("m", "Monthly payments after that", 6, whole)
  ], function (v) {
    need(v.first < v.debt, "The first payment already covers the debt."); need(v.m <= 60, "Use 60 months or fewer."); var rest = v.debt - v.first, each = Math.floor(rest / v.m * 100) / 100, last = rest - each * (v.m - 1), bal = v.debt - v.first, rows = [["Today", F(v.first, 2), F(bal, 2)]];
    for (var i = 1; i <= v.m; i++) { var p = i === v.m ? last : each; bal -= p; rows.push(["Month " + i, F(p, 2), F(Math.abs(bal) < 0.005 ? 0 : bal, 2)]); }
    return { h: F(v.first, 2) + " today, then " + many(v.m, "payment") + " of " + F(each, 2), t: [T("Plan", ["When", "Payment", "Still owed"], rows)], d: "Hello,\n\nThank you for talking this through. We agree that " + v.who + " owes " + F(v.debt, 2) + ". You will pay " + F(v.first, 2) + " today and " + F(each, 2) + " on the same date each month for " + many(v.m, "month") + (same(last, each) ? "" : ", with a last payment of " + F(last, 2)) + ".\n\nIf a payment is missed, the full balance becomes due. Please reply \u201cagreed\u201d to confirm.", q: ["Will you keep supplying them while the plan runs, and on what terms?"], c: [["Payments add up to the debt", same(v.first + each * (v.m - 1) + last, v.debt)]] };
  });

  add("late-payment-cost", "Late payment cost agent", "Prices what slow customers cost you each year.", [
    g("c", "Customers", ["Customer", "Yearly sales#", "Days they take#", "Agreed days#"], [["Harbour Foods", 620000, 72, 30], ["Al Noor Trading", 310000, 34, 30], ["Palm Group", 180000, 95, 45]]), n("rate", "What borrowing costs you a year, %", 10)
  ], function (v) {
    var r = desc(v.c.map(function (x) { var d = Math.max(0, x[2] - x[3]), c = x[1] / 365 * d; return [x[0], d, c, c * v.rate / 100, x[1]]; }), function (x) { return x[3]; }), t = sum(r, 3);
    return { h: "Late payment costs you " + F(t) + " a year and ties up " + F(sum(r, 2)), t: [T("By customer", ["Customer", "Days late", "Cash tied up", "Yearly cost", "Cost as % of sales"], r.map(function (x) { return [x[0], F(x[1]), F(x[2]), F(x[3]), P(x[4] ? x[3] / x[4] : 0, 2)]; }))], f: ["The last column is the price increase that would pay for the delay."], q: ["Would " + r[0][0] + " accept a small discount for paying on time?"] };
  }, "The finance lead");

  add("invoice-checker", "Invoice checker", "Checks the sums on an invoice before you send it.", [
    g("l", "Invoice lines", ["Item", "Quantity#", "Price#", "Line total#"], [["Consulting days", 6, 850, 5100], ["Travel", 2, 145, 290], ["Workshop", 1, 1200, 1300]]), n("tax", "Tax rate, %", 15), n("tot", "Total on the invoice", 7693.5)
  ], function (v) {
    var net = sum(v.l, function (r) { return r[1] * r[2]; }), t = net * (1 + v.tax / 100), bad = v.l.filter(function (r) { return !same(r[1] * r[2], r[3]); }), ok = Math.abs(t - v.tot) < 0.011;
    return { h: ok && !bad.length ? "The invoice is right at " + F(t, 2) : "Do not send it yet. The total should be " + F(t, 2), t: [T("Lines", ["Item", "Should be", "Invoice says", "Result"], v.l.map(function (r) { return [r[0], F(r[1] * r[2], 2), F(r[3], 2), same(r[1] * r[2], r[3]) ? "Right" : "Wrong"]; })), T("Totals", ["Line", "Amount"], [["Before tax", F(net, 2)], ["Tax", F(net * v.tax / 100, 2)], ["Total", F(t, 2)], ["Invoice says", F(v.tot, 2)]])], c: [["Every line is quantity times price", !bad.length], ["The total matches", ok]], q: ["Does the invoice show the purchase order number, the due date and your bank details?"] };
  });

  /* =============== Cash and funding =============== */
  group("cash", "Cash and funding", "See the tight week early, while you still have choices.", "The owner or finance lead");

  add("cash-forecaster", "13-week cash forecaster", "Builds a 13-week cash view and points at the lowest week.", [
    n("open", "Cash today", 180000, neg), n("in", "Usual receipts a week", 62000), n("out", "Usual payments a week", 41000), n("pay", "Payroll", 78000), n("every", "Payroll comes every, weeks", 4, whole), n("one", "One large payment", 60000), n("wk", "In week", 6, whole), n("floor", "Lowest cash you accept", 50000), n("slip", "Receipts that slip a week, %", 0, { max: 100 })
  ], function (v) {
    var bal = v.open, held = 0, rows = [], low = Infinity, lw = 0, tin = 0, tout = 0;
    for (var i = 1; i <= 13; i++) { var slip = v["in"] * v.slip / 100, r = v["in"] - slip + held; held = slip; var p = v.out + (i % v.every === 0 ? v.pay : 0) + (i === v.wk ? v.one : 0); bal += r - p; tin += r; tout += p; if (bal < low) { low = bal; lw = i; } rows.push(["Week " + i, F(r), F(p), F(bal), bal < v.floor ? "Below your limit" : ""]); }
    var under = rows.filter(function (r) { return r[4]; }).length;
    return { h: "The lowest point is " + F(low) + " in week " + lw, t: [T("Week by week", ["Week", "In", "Out", "Cash left", "Note"], rows)], bars: rows.map(function (r, i) { return ["W" + (i + 1), num(r[3])]; }), f: under ? [many(under, "week is", "weeks are") + " below your limit. You need " + F(v.floor - low) + " more by week " + lw + "."] : ["You stay above your limit in every week."],
      q: ["Which receipts before week " + lw + " depend on one customer?", "What happens if 30% of receipts slip a week? Change the last input and run it again."], c: [["Opening cash plus receipts less payments equals closing cash", same(v.open + tin - tout, bal)]] };
  });

  add("runway-agent", "Runway agent", "Tells you how many months your cash will last.", [
    n("cash", "Cash today", 900000), n("in", "Cash in a month", 140000), n("out", "Cash out a month", 215000), n("gi", "Growth in cash in, % a month", 3, neg), n("go", "Growth in cash out, % a month", 1, neg), n("raise", "Months it takes you to raise money", 6)
  ], function (v) {
    var c = v.cash, i = v["in"], o2 = v.out, m = 0, low = c; while (m < 60 && c > 0) { c += i - o2; if (c < low) low = c; i *= 1 + v.gi / 100; o2 *= 1 + v.go / 100; m++; }
    var lasts = c <= 0 ? m - 1 : null, flat = v.out > v["in"] ? v.cash / (v.out - v["in"]) : null, st = lasts == null ? null : lasts - v.raise;
    return { h: lasts == null ? "At this pace your cash does not run out in five years" : "Your cash covers " + many(lasts, "full month"), t: [T("The numbers", ["Measure", "Amount"], [["Net cash used this month", F(Math.max(0, v.out - v["in"]))], ["Months, if nothing changes", flat ? F(flat, 1) : "No limit"], ["Months, with your growth rates", lasts == null ? "More than 60" : F(lasts)], ["Lowest cash on the way", F(Math.max(0, low))]])],
      f: st == null ? [] : [st > 0 ? "Start raising money within " + many(st, "month") + "." : "You need to start raising money, or cut costs, now."], q: ["Which costs could you stop within 30 days?"] };
  });

  add("cash-gap-closer", "Cash gap closer", "Combines small actions until they close a cash gap.", [
    n("gap", "Cash you are short", 60000), n("ar", "Overdue from customers", 90000), n("arp", "Share you could collect in time, %", 40, { max: 100 }), n("ap", "Supplier payments you could move", 30000), n("st", "Slow stock, at cost", 40000), n("stp", "What it would sell for, % of cost", 60), n("cap", "Purchases you could postpone", 15000), n("own", "Money the owners could add", 0)
  ], function (v) {
    var a = [["Collect overdue invoices", v.ar * v.arp / 100, "Ask for dates today"], ["Postpone purchases", v.cap, "Stop approvals now"], ["Agree later dates with suppliers", v.ap, "Call before the due date"], ["Sell slow stock", v.st * v.stp / 100, "You take a loss on cost"], ["Add owners' money", v.own, "Last choice"]], run = 0, rows = a.map(function (x) { run += x[1]; return [x[0], F(x[1]), F(Math.max(0, v.gap - run)), x[2]]; });
    return { h: run >= v.gap ? "You can close the gap with " + F(run - v.gap) + " to spare" : "You are still " + F(v.gap - run) + " short", t: [T("In the order I would try them", ["Action", "Cash", "Gap left", "Note"], rows)], f: run < v.gap ? ["Speak to your bank before the tight week arrives. You have more options while the account is in credit."] : [], q: ["Which supplier would stop your work if you paid late? Leave that one out."] };
  });

  add("loan-agent", "Loan repayment agent", "Works out payments, interest and what happens if the rate rises.", [
    n("amt", "Loan amount", 500000), n("rate", "Interest rate, % a year", 8), n("yrs", "Years", 5, { min: 0.5, max: 40 }), n("up", "Test a rate rise of, points", 2), n("cf", "Cash your business makes a month", 18000, neg)
  ], function (v) {
    var N = Math.round(v.yrs * 12), pay = function (r) { r = r / 1200; return r ? v.amt * r / (1 - Math.pow(1 + r, -N)) : v.amt / N; }, p = pay(v.rate), p2 = pay(v.rate + v.up), b = v.amt, rows = [];
    for (var y = 1; y <= Math.ceil(N / 12); y++) { var it = 0, pr = 0; for (var m = 0; m < 12 && (y - 1) * 12 + m < N; m++) { var i = b * v.rate / 1200; it += i; pr += p - i; b -= p - i; } rows.push(["Year " + y, F(it), F(pr), F(Math.max(0, b))]); }
    return { h: "You pay " + F(p) + " a month and " + F(p * N - v.amt) + " of interest in total", t: [T("Year by year", ["Year", "Interest", "Loan repaid", "Still owed"], rows)], f: ["At " + F(v.rate + v.up, 1) + "% the payment rises to " + F(p2) + " a month.", v.cf > 0 ? "Your monthly cash covers the payment " + X(v.cf / p) + (v.cf < p * 1.25 ? ". Lenders often want more room than that." : ".") : "The business does not make enough cash to pay this today."], q: ["Is the rate fixed, and is there a fee for paying early?"], c: [["The loan reaches zero at the end", Math.abs(b) < 0.01]] };
  });

  add("covenant-checker", "Covenant checker", "Checks your loan promises and how far profit could fall first.", [
    n("e", "EBITDA, last 12 months", 1200000), n("debt", "Total debt", 3000000), n("cash", "Cash", 400000), n("int", "Interest a year", 260000), n("rep", "Loan repayments a year", 450000), n("lev", "Highest net debt to EBITDA allowed", 3), n("cov", "Lowest debt service cover allowed", 1.25)
  ], function (v) {
    need(v.e > 0 && v.lev > 0 && v.cov > 0, "EBITDA and both limits must be above zero."); need(v.int + v.rep > 0, "Enter interest or repayments."); var nd = v.debt - v.cash, L = nd / v.e, C = v.e / (v.int + v.rep), m1 = nd / v.lev, m2 = v.cov * (v.int + v.rep), m = Math.max(m1, m2), room = 1 - m / v.e, ok = L <= v.lev && C >= v.cov;
    return { h: ok ? "You pass, and EBITDA could fall " + P(room, 0) + " before you do not" : "You are outside at least one limit", t: [T("Tests", ["Test", "Now", "Limit", "Result"], [["Net debt to EBITDA", X(L), "At most " + X(v.lev), L <= v.lev ? "Pass" : "Fail"], ["Debt service cover", F(C, 2) + "x", "At least " + F(v.cov, 2) + "x", C >= v.cov ? "Pass" : "Fail"]])], f: ["EBITDA must stay above " + F(m) + ". " + (m1 > m2 ? "The debt test" : "The cover test") + " would fail first."], d: ok ? "" : "Hello,\n\nOur latest figures suggest we will be outside a loan test at the next date. We would like to meet you before then, and we will bring our forecast and the actions we have started.", q: ["Does your agreement define EBITDA and debt the same way? Check the definitions before you rely on this."] };
  });

  add("cash-cycle", "Cash cycle agent", "Counts the days between paying suppliers and getting paid.", [
    n("rev", "Yearly sales", 3600000), n("cos", "Yearly cost of sales", 2200000), n("ar", "Unpaid by customers", 480000), n("st", "Stock", 390000), n("ap", "Owed to suppliers", 240000), n("g", "Growth you expect, %", 20, neg)
  ], function (v) {
    need(v.rev > 0 && v.cos > 0, "Sales and cost of sales must be above zero."); var a = v.ar / v.rev * 365, b = v.st / v.cos * 365, c = v.ap / v.cos * 365, nwc = v.ar + v.st - v.ap;
    return { h: "Your money is tied up for " + F(a + b - c) + " days", t: [T("The cycle", ["Part", "Days", "Cash in one day"], [["Stock sits", F(b), F(v.cos / 365)], ["Customers pay", F(a), F(v.rev / 365)], ["You pay suppliers", F(-c), F(v.cos / 365)], ["Total", F(a + b - c), ""]])], f: [v.g > 0 ? "Growing " + F(v.g) + "% on the same terms needs about " + F(nwc * v.g / 100) + " more cash." : "Shrinking " + F(-v.g) + "% on the same terms releases about " + F(-nwc * v.g / 100) + " of cash."], q: ["Which of the three could you move by five days this quarter?"] };
  });

  add("working-capital", "Working capital agent", "Prices what faster collection, less stock and better terms would free.", [
    n("rev", "Yearly sales", 3600000), n("cos", "Yearly cost of sales", 2200000), n("a", "Collect faster by, days", 7), n("b", "Hold less stock by, days", 10), n("c", "Pay suppliers later by, days", 5), n("rate", "What borrowing costs you a year, %", 9)
  ], function (v) {
    var x = v.rev / 365 * v.a, y = v.cos / 365 * v.b, z = v.cos / 365 * v.c, t = x + y + z, r = desc([["Collect faster", v.a, x], ["Hold less stock", v.b, y], ["Pay later", v.c, z]], function (i) { return i[2]; });
    return { h: "These changes would free " + F(t) + " of cash once", t: [T("Largest first", ["Action", "Days", "Cash freed"], r.map(function (i) { return [i[0], F(i[1]), F(i[2])]; }))], f: ["The yearly interest saved is about " + F(t * v.rate / 100) + ".", "The cash arrives one time. It does not repeat each year."], q: ["Who owns each action, and which date will you check it?"] };
  });

  add("lease-or-buy", "Lease or buy agent", "Compares leasing with buying in today's money.", [
    n("price", "Purchase price", 120000), n("resale", "Resale value at the end", 30000), n("keep", "Yearly upkeep if you own it", 4000), n("lease", "Lease payment a month", 2600), n("yrs", "Years", 4, { min: 1, max: 30, step: 1 }), n("rate", "What money costs you a year, %", 9)
  ], function (v) {
    var r = v.rate / 100, rm = Math.pow(1 + r, 1 / 12) - 1, lease = 0, buy = v.price; for (var m = 0; m < v.yrs * 12; m++) lease += v.lease / Math.pow(1 + rm, m); for (var y = 1; y <= v.yrs; y++) buy += v.keep / Math.pow(1 + r, y); buy -= v.resale / Math.pow(1 + r, v.yrs);
    return { h: (lease < buy ? "Leasing" : "Buying") + " costs " + F(Math.abs(lease - buy)) + " less in today's money", t: [T("Cost over " + F(v.yrs) + " years", ["Choice", "Cash paid", "In today's money"], [["Buy", F(v.price + v.keep * v.yrs - v.resale), F(buy)], ["Lease", F(v.lease * 12 * v.yrs), F(lease)]])], f: ["Buying takes " + F(v.price) + " out of the bank on day one. Leasing takes " + F(v.lease) + "."], q: ["Who pays for repairs under the lease?", "Tax can change the answer. Ask your accountant how each is treated."] };
  });

  add("funding-round", "Funding round agent", "Shows what founders own after a new investment.", [
    n("pre", "Value before the money", 6000000, { min: 1 }), n("raise", "Money raised", 1500000), n("pool", "Share for a new staff pool, % after the round", 10, { max: 80 }), g("h", "Owners today", ["Owner", "Shares#"], [["Founder A", 500000], ["Founder B", 400000], ["Early investor", 100000]])
  ], function (v) {
    var s = sum(v.h, 1), post = v.pre + v.raise, inv = v.raise / post, old = 1 - inv - v.pool / 100; need(s > 0, "Enter the shares each owner holds."); need(old > 0, "The new investor and the pool would own everything.");
    var rows = v.h.map(function (r) { return [r[0], P(r[1] / s), P(r[1] / s * old), F(r[1] / s * old * post)]; }); rows.push(["New investor", "0.0%", P(inv), F(inv * post)], ["Staff pool", "0.0%", P(v.pool / 100), F(v.pool / 100 * post)]);
    return { h: "The new investor gets " + P(inv) + " for " + F(v.raise), t: [T("Before and after", ["Owner", "Before", "After", "Value after"], rows)], f: ["The staff pool comes out of today's owners, not the new investor. The price for today's shares is really " + F(old * post) + ", not " + F(v.pre) + "."], q: ["Do any loans or notes turn into shares in this round? They would reduce everyone's share further."], c: [["All shares add up to 100%", Math.abs(old + inv + v.pool / 100 - 1) < 1e-9]] };
  }, "The founders and their lawyer");

  add("cash-accuracy", "Cash accuracy agent", "Measures how good your cash forecasts are and which way they lean.", [
    g("w", "Closing cash", ["Week", "Forecast#", "Actual#"], [["Week 1", 210000, 204000], ["Week 2", 195000, 181000], ["Week 3", 220000, 199000], ["Week 4", 160000, 166000], ["Week 5", 240000, 221000]])
  ], function (v) {
    need(v.w.every(function (r) { return r[2] !== 0; }), "Actual cash cannot be zero for this test."); var k = v.w.length, e = v.w.map(function (r) { return r[1] - r[2]; }), mape = sum(v.w, function (r) { return Math.abs((r[1] - r[2]) / r[2]); }) / k, bias = sum(e, function (x) { return x; }) / k, hi = e.filter(function (x) { return x > 0; }).length;
    var worst = desc(v.w, function (r) { return Math.abs(r[1] - r[2]); })[0];
    return { h: "Your forecast misses by " + P(mape) + " on average", t: [T("Week by week", ["Week", "Forecast", "Actual", "Miss"], v.w.map(function (r) { return [r[0], F(r[1]), F(r[2]), S(r[2] - r[1])]; }))], f: [hi > k * 0.6 && bias > 0 ? "You were too hopeful in " + hi + " of " + k + " weeks, by " + F(bias) + " on average." : hi < k * 0.4 && bias < 0 ? "You were too careful in " + (k - hi) + " of " + k + " weeks." : "The misses do not lean one way."], q: ["What happened in " + worst[0].toLowerCase() + "? It was the largest miss."] };
  });

  /* =============== Reporting =============== */
  group("report", "Reporting", "Explain the month in plain words, with every number traced.", "The finance lead");

  add("commentary-writer", "Commentary writer", "Turns actual and budget figures into a first draft of the month.", [
    g("p", "Profit and loss", ["Line", "Actual#", "Budget#", "Income or cost?"], [["Revenue", 1240, 1180, "Income"], ["Cost of sales", 768, 708, "Cost"], ["Payroll", 182, 180, "Cost"], ["Marketing", 54, 60, "Cost"], ["Admin", 88, 87, "Cost"]]), w("m", "Period", "September")
  ], function (v) {
    var inc = function (r) { return /^i/i.test(r[3]); }, k = v.p.map(function (r) { return { n: r[0], a: r[1], b: r[2], i: inc(r), e: inc(r) ? r[1] - r[2] : r[2] - r[1] }; }), a = sum(k, function (x) { return x.i ? x.a : -x.a; }), b = sum(k, function (x) { return x.i ? x.b : -x.b; });
    var big = desc(k.filter(function (x) { return x.e; }), function (x) { return Math.abs(x.e); }), good = big.filter(function (x) { return x.e > 0; }), bad = big.filter(function (x) { return x.e < 0; });
    var say = function (x) { return x.n + " " + (x.i ? (x.e > 0 ? "beat" : "missed") + " budget by " : (x.e > 0 ? "was below budget by " : "was above budget by ")) + F(Math.abs(x.e)) + (x.b ? " (" + P(Math.abs(x.e / x.b)) + ")" : ""); }, res = Math.abs(a - b) < 0.005 ? "in line with budget" : F(Math.abs(a - b)) + (a > b ? " above" : " below") + " budget";
    return { h: "Profit of " + F(a) + ", " + res, t: [T("Effect on profit, largest first", ["Line", "Actual", "Budget", "Effect on profit"], big.map(function (x) { return [x.n, F(x.a), F(x.b), S(x.e)]; }))],
      d: v.m + " closed with a profit of " + F(a) + ", " + res + ".\n\n" + (good.length ? "Helped: " + good.slice(0, 3).map(say).join(". ") + ".\n" : "") + (bad.length ? "Hurt: " + bad.slice(0, 3).map(say).join(". ") + ".\n" : "") + "\nCause: [write the reason here, with its source].\nAction and owner: [name and date].",
      f: ["The table says what moved. It cannot say why, so I left the cause open."], q: big.slice(0, 3).map(function (x) { return "Why did " + x.n.toLowerCase() + " move by " + F(Math.abs(x.e)) + "?"; }), c: [["The effects add up to the profit variance of " + S(a - b), same(sum(k, "e"), a - b)]] };
  });

  add("price-volume-mix", "Price, volume and mix agent", "Splits a sales change into price, volume and mix.", [
    g("p", "Products", ["Product", "Units before#", "Price before#", "Units now#", "Price now#"], [["Classic", 4000, 50, 4600, 48], ["Premium", 1500, 90, 1400, 95], ["Starter", 2000, 25, 2900, 25]])
  ], function (v) {
    var u0 = sum(v.p, 1), u1 = sum(v.p, 3), r0 = sum(v.p, function (r) { return r[1] * r[2]; }), r1 = sum(v.p, function (r) { return r[3] * r[4]; }); need(u0 > 0 && u1 > 0, "Units must be above zero in both periods."); var ap = r0 / u0, pr = sum(v.p, function (r) { return r[1] ? (r[4] - r[2]) * r[3] : 0; }), vol = (u1 - u0) * ap, mix = r1 - r0 - pr - vol;
    return { h: "Sales moved by " + S(r1 - r0) + ": volume " + S(vol) + ", price " + S(pr) + ", mix " + S(mix), t: [T("The split", ["Cause", "Effect"], [["Sales before", F(r0)], ["Volume", S(vol)], ["Price", S(pr)], ["Mix", S(mix)], ["Sales now", F(r1)]]), T("Price by product", ["Product", "Price change", "Effect"], v.p.map(function (r) { return [r[0], S(r[4] - r[2], 2), S(r[1] ? (r[4] - r[2]) * r[3] : 0)]; }))], f: [mix < 0 ? "Customers moved toward cheaper products. That cost " + F(-mix) + "." : "Customers moved toward dearer products. That added " + F(mix) + "."].concat(v.p.some(function (r) { return !r[1]; }) ? ["New products have no old price, so I counted them in mix."] : []), q: ["Did you choose the price changes, or did sales staff give them away?"], c: [["Volume, price and mix add up to the change", same(vol + pr + mix, r1 - r0)]] };
  });

  add("year-landing", "Year-end landing agent", "Estimates where the year will finish and what it takes to hit budget.", [
    n("ytd", "Sales so far", 10213), n("mo", "Months closed", 9, { min: 1, max: 11, step: 1 }), n("bud", "Full-year budget", 13670), n("last3", "Average of the last three months", 1206), n("ly", "Share of last year's sales made in the months still to come, %", 27, { max: 99 })
  ], function (v) {
    var left = 12 - v.mo, a = v.ytd / v.mo * 12, b = v.ytd + v.last3 * left, c = v.ytd / (1 - v.ly / 100), r = [["Average month so far", a], ["Last three months", b], ["Last year's pattern", c]], lo = Math.min(a, b, c), hi = Math.max(a, b, c), req = (v.bud - v.ytd) / left;
    return { h: "The year should land between " + F(lo) + " and " + F(hi), t: [T("Three ways to look", ["Method", "Full year", "Against budget"], r.map(function (x) { return [x[0], F(x[1]), S(x[1] - v.bud)]; }))], f: [req <= 0 ? "You have already passed the budget." : "To hit budget, each remaining month needs " + F(req) + ". The last three averaged " + F(v.last3) + "."], q: ["Which orders are already signed for the remaining months?"] };
  });

  add("kpi-status", "KPI status agent", "Marks each measure red, amber or green, and says where to look.", [
    g("k", "Measures", ["Measure", "Actual#", "Target#", "Higher or lower is better?"], [["Gross margin %", 38.1, 40, "Higher"], ["Days to collect", 52, 45, "Lower"], ["On-time delivery %", 96, 95, "Higher"], ["Staff leaving %", 14, 10, "Lower"]]), n("tol", "Amber if within, %", 10)
  ], function (v) {
    need(v.k.every(function (r) { return r[2] !== 0; }), "Targets cannot be zero."); var k = v.k.map(function (r) { var low = /^l/i.test(r[3]), miss = (low ? r[1] - r[2] : r[2] - r[1]) / Math.abs(r[2]); return { r: r, m: miss, s: miss <= 0 ? "Green" : miss <= v.tol / 100 ? "Amber" : "Red" }; }), s = desc(k, function (x) { return x.m; }), c = function (x) { return k.filter(function (i) { return i.s === x; }).length; };
    return { h: c("Red") + " red, " + c("Amber") + " amber and " + c("Green") + " green", t: [T("Worst first", ["Measure", "Actual", "Target", "Status", "Miss"], s.map(function (x) { return [x.r[0], F(x.r[1], 1), F(x.r[2], 1), x.s, x.m > 0 ? P(x.m) : "None"]; }))], f: s[0].m > 0 ? ["Start with " + s[0].r[0] + "."] : [], q: s.filter(function (x) { return x.s === "Red"; }).map(function (x) { return "Who owns " + x.r[0] + ", and what will change by next month?"; }) };
  });

  add("margin-bridge", "Margin change agent", "Explains why gross margin moved between two periods.", [
    g("p", "Products or branches", ["Name", "Sales before#", "Margin before, %#", "Sales now#", "Margin now, %#"], [["Wholesale", 500, 24, 720, 23], ["Shops", 420, 48, 400, 47], ["Online", 180, 41, 260, 43]])
  ], function (v) {
    var s0 = sum(v.p, 1), s1 = sum(v.p, 3); need(s0 > 0 && s1 > 0, "Sales must be above zero in both periods."); var m0 = sum(v.p, function (r) { return r[1] * r[2]; }) / s0, m1 = sum(v.p, function (r) { return r[3] * r[4]; }) / s1, rows = v.p.map(function (r) { return [r[0], (r[4] - r[2]) * r[3] / s1, (r[3] / s1 - r[1] / s0) * (r[2] - m0)]; }), rt = sum(rows, 1), mx = sum(rows, 2);
    return { h: "Margin moved from " + F(m0, 1) + "% to " + F(m1, 1) + "%", t: [T("In percentage points", ["Name", "Own margin", "Mix"], rows.map(function (r) { return [r[0], S(r[1], 2), S(r[2], 2)]; }).concat([["Total", S(rt, 2), S(mx, 2)]]))], f: [Math.abs(mx) > Math.abs(rt) ? "Most of it is mix. You sold more in places with a different margin, so check the sales plan before you cut costs." : "Most of it is the margin inside each area. Look at prices, discounts and supplier costs."], q: ["Is the change in mix something you planned?"], c: [["Own margin plus mix equals the change", Math.abs(rt + mx - (m1 - m0)) < 0.005]] };
  });

  add("overhead-tracker", "Overhead tracker", "Finds overheads that grow faster than sales.", [
    n("r0", "Sales, last year", 5000), n("r1", "Sales, this year", 5450), g("o", "Overheads", ["Cost", "Last year#", "This year#"], [["Payroll", 820, 930], ["Rent", 240, 240], ["Marketing", 180, 236], ["Software", 60, 84], ["Travel", 45, 38]])
  ], function (v) {
    need(v.r0 > 0 && v.r1 > 0, "Sales must be above zero."); var gr = v.r1 / v.r0, k = desc(v.o.map(function (r) { return [r[0], r[1], r[2], r[2] - r[1] * gr]; }), function (r) { return r[3]; }), over = sum(k.filter(function (r) { return r[3] > 0; }), 3), t0 = sum(v.o, 1), t1 = sum(v.o, 2);
    return { h: "Overheads went from " + P(t0 / v.r0) + " to " + P(t1 / v.r1) + " of sales", t: [T("Growth beyond sales, largest first", ["Cost", "Last year", "This year", "More than sales growth explains"], k.map(function (r) { return [r[0], F(r[1]), F(r[2]), S(r[3])]; }))], f: ["Sales changed by " + P(gr - 1) + ". Costs that outgrew sales add up to " + F(over) + "."], q: k.filter(function (r) { return r[3] > 0; }).slice(0, 3).map(function (r) { return "What did the extra " + r[0].toLowerCase() + " buy?"; }) };
  });

  add("currency-effect", "Currency effect agent", "Separates real growth from exchange rate movement.", [
    g("c", "Sales by currency", ["Currency", "Local sales before#", "Rate before#", "Local sales now#", "Rate now#"], [["USD", 200000, 3.75, 230000, 3.75], ["EUR", 90000, 4.1, 92000, 4.4], ["GBP", 50000, 4.8, 44000, 5.05]])
  ], function (v) {
    var a = sum(v.c, function (r) { return r[1] * r[2]; }), b = sum(v.c, function (r) { return r[3] * r[4]; }), k = sum(v.c, function (r) { return r[3] * r[2]; }); need(a > 0, "Sales before must be above zero.");
    return { h: "Reported growth is " + P(b / a - 1) + ". Real growth is " + P(k / a - 1), t: [T("In your own currency", ["Currency", "Real change", "Exchange rate effect"], v.c.map(function (r) { return [r[0], S((r[3] - r[1]) * r[2]), S((r[4] - r[2]) * r[3])]; }).concat([["Total", S(k - a), S(b - k)]]))], q: ["Do you pay any costs in the same currencies? They would offset part of this."], c: [["Real change plus rate effect equals the total change", same(k - a + b - k, b - a)]] };
  });

  add("branch-report", "Branch profit agent", "Shows which branches pay their way before and after shared costs.", [
    g("b", "Branches", ["Branch", "Sales#", "Direct costs#"], [["North", 820, 610], ["City centre", 640, 420], ["Airport", 310, 325], ["South", 480, 400]]), n("sh", "Shared head office costs", 260)
  ], function (v) {
    var s = sum(v.b, 1); need(s > 0, "Enter some sales first."); var rows = desc(v.b.map(function (r) { return [r[0], r[1], r[1] - r[2], r[1] - r[2] - v.sh * r[1] / s]; }), function (r) { return r[2]; }), t = sum(rows, 2), trap = rows.filter(function (r) { return r[2] > 0 && r[3] < 0; }), bad = rows.filter(function (r) { return r[2] < 0; });
    return { h: "Branches earn " + F(t) + " before shared costs and " + F(t - v.sh) + " after", t: [T("Ranked by their own profit", ["Branch", "Sales", "Own profit", "After shared costs"], rows.map(function (r) { return [r[0], F(r[1]), F(r[2]), F(r[3])]; }))], f: trap.map(function (r) { return "Do not close " + r[0] + " because of the last column. It adds " + F(r[2]) + " toward shared costs, which would stay if it closed."; }).concat(bad.map(function (r) { return r[0] + " loses " + F(-r[2]) + " before any shared costs. That is a real problem."; })), q: ["Is sales a fair way to share head office costs?"], c: [["Branch results add up to total profit", same(sum(rows, 3), t - v.sh)]] };
  });

  add("odd-number-spotter", "Odd number spotter", "Finds months that do not fit the pattern.", [
    g("m", "Monthly figures", ["Month", "Amount#"], [["January", 41200], ["February", 40100], ["March", 42600], ["April", 41900], ["May", 58400], ["June", 42300], ["July", 41000], ["August", 14200], ["September", 43100]])
  ], function (v) {
    need(v.m.length >= 5, "Enter at least five months."); var med = function (a) { a = a.slice().sort(function (x, y) { return x - y; }); var h = a.length >> 1; return a.length % 2 ? a[h] : (a[h - 1] + a[h]) / 2; }, x = v.m.map(function (r) { return r[1]; }), m = med(x), d = med(x.map(function (y) { return Math.abs(y - m); })) * 1.4826 || Math.abs(m) * 0.02 || 1, odd = v.m.filter(function (r) { return Math.abs(r[1] - m) / d > 3.5; });
    return { h: odd.length ? many(odd.length, "month does", "months do") + " not fit: " + join(odd.map(function (r) { return r[0]; })) : "Nothing looks out of place", t: [T("Against the usual month of " + F(m), ["Month", "Amount", "Difference", "Result"], v.m.map(function (r) { return [r[0], F(r[1]), S(r[1] - m), odd.indexOf(r) > -1 ? "Look at this" : "Normal"]; }))], bars: v.m.map(function (r) { return [r[0].slice(0, 3), r[1]]; }), f: ["Usual means the middle value, so one strange month cannot distort it."], q: odd.map(function (r) { return "Was " + r[0] + " a real event, a missing entry or a cost booked in the wrong month?"; }) };
  });

  add("flash-report", "Flash report agent", "Gives an early result before the month is fully closed.", [
    n("rev", "Sales invoiced", 1180), n("un", "Delivered but not invoiced", 60), n("gm", "Usual gross margin, %", 38), n("oh", "Overheads, usual month", 324), n("ex", "Unusual costs this month", 0), n("bud", "Budgeted profit", 145, neg), n("cash", "Cash at month end", 590, neg)
  ], function (v) {
    var r = v.rev + v.un, gp = r * v.gm / 100, p = gp - v.oh - v.ex, lo = r * (v.gm - 1) / 100 - v.oh - v.ex, hi = r * (v.gm + 1) / 100 - v.oh - v.ex;
    return { h: "Early profit is about " + F(p) + ", " + S(p - v.bud) + " against budget", t: [T("Flash result", ["Line", "Amount"], [["Sales", F(r)], ["Gross profit, estimated", F(gp)], ["Overheads", F(-v.oh - v.ex)], ["Profit", F(p)], ["Cash", F(v.cash)]])], f: ["One point of margin either way puts profit between " + F(lo) + " and " + F(hi) + ". The sample is an estimate until stock and supplier bills are in.".replace("The sample", "It")], d: "Early view, not final. Sales were " + F(r) + " and we expect a profit of about " + F(p) + ", against a budget of " + F(v.bud) + ". Cash closed at " + F(v.cash) + ". The margin is our usual " + F(v.gm, 1) + "%, not yet confirmed.", q: ["Did anything happen this month that would move the usual margin?"] };
  });

  /* =============== Budget and forecast =============== */
  group("budget", "Budget and forecast", "Build plans from things you can count and change.", "The budget owner");

  add("driver-budget", "Driver budget agent", "Builds a yearly sales budget from customers, orders and price.", [
    n("cust", "Customers today", 400), n("new", "New customers a month", 20), n("lost", "Customers lost a month, %", 2, { max: 100 }), n("ord", "Orders per customer a month", 1.5), n("price", "Average order value", 180), n("gm", "Gross margin, %", 40), n("oh", "Overheads a month", 42000)
  ], function (v) {
    var c = v.cust, rows = [], R = 0, Pf = 0; for (var i = 1; i <= 12; i++) { c = c * (1 - v.lost / 100) + v["new"]; var r = c * v.ord * v.price, p = r * v.gm / 100 - v.oh; R += r; Pf += p; rows.push(["Month " + i, F(c), F(r), F(p)]); }
    var one = function (k, f) { var y = Object.assign({}, v); y[k] = f; var c2 = y.cust, t = 0; for (var j = 0; j < 12; j++) { c2 = c2 * (1 - y.lost / 100) + y["new"]; t += c2 * y.ord * y.price * y.gm / 100 - y.oh; } return t - Pf; };
    var dr = desc([["Average order value up 5%", one("price", v.price * 1.05)], ["Five more new customers a month", one("new", v["new"] + 5)], ["Lose one point fewer customers", one("lost", Math.max(0, v.lost - 1))], ["Margin up one point", one("gm", v.gm + 1)]], function (x) { return x[1]; });
    return { h: "Sales of " + F(R) + " and a profit of " + F(Pf), t: [T("What moves profit most", ["Change", "Profit effect"], dr.map(function (x) { return [x[0], S(x[1])]; })), T("By month", ["Month", "Customers", "Sales", "Profit"], rows)], f: ["You end the year with " + F(c) + " customers."], q: ["Who owns each driver, and how will you count it every month?"] };
  });

  add("rolling-forecast", "Rolling forecast agent", "Extends your last 12 months using the season and the trend.", [
    g("h", "Last 12 months and the year before", ["Month", "Year before#", "Last 12 months#"], [["January", 80, 88], ["February", 76, 85], ["March", 90, 99], ["April", 95, 101], ["May", 99, 110], ["June", 104, 113], ["July", 98, 104], ["August", 92, 97], ["September", 101, 108], ["October", 108, 114], ["November", 116, 122], ["December", 131, 136]])
  ], function (v) {
    need(v.h.length === 12, "This agent needs exactly 12 months."); need(v.h.every(function (r) { return r[1] > 0 && r[2] > 0; }), "Every month needs a figure above zero."); var gy = sum(v.h, 2) / sum(v.h, 1) - 1, late = sum(v.h.slice(6), 2) / sum(v.h.slice(6), 1) - 1, use = (gy + late) / 2, f = v.h.map(function (r) { return [r[0], r[2] * (1 + use)]; }), t = sum(f, 1), base = sum(v.h, 2);
    return { h: "The next 12 months come to " + F(t) + ", up " + P(use), t: [T("Forecast", ["Month", "Last 12 months", "Next 12 months"], f.map(function (r, i) { return [r[0], F(v.h[i][2]), F(r[1])]; }))], bars: f.map(function (r) { return [r[0].slice(0, 3), r[1]]; }), f: ["Growth was " + P(gy) + " over the year and " + P(late) + " in the last six months. I used the middle.", late < gy ? "Growth is slowing, so test a case with " + P(late) + " as well: " + F(base * (1 + late)) + "." : "Growth is not slowing."], q: ["What will be different next year that history cannot show?"] };
  });

  add("hiring-cost", "Hiring cost agent", "Works out what new people really cost this year and next.", [
    g("p", "Planned hires", ["Role", "Monthly salary#", "Number#", "Start month, 1 to 12#"], [["Sales lead", 14000, 1, 3], ["Support agent", 6500, 2, 5], ["Analyst", 9000, 1, 9]]), n("on", "Costs on top of salary, %", 22), n("set", "One-time cost per hire", 6000)
  ], function (v) {
    need(v.p.every(function (r) { return r[3] >= 1 && r[3] <= 12; }), "Start months must be between 1 and 12."); var rows = v.p.map(function (r) { var m = r[1] * r[2] * (1 + v.on / 100); return [r[0], m * (13 - r[3]) + v.set * r[2], m * 12]; }), a = sum(rows, 1), b = sum(rows, 2);
    return { h: many(sum(v.p, 2), "hire costs", "hires cost") + " " + F(a) + " this year and " + F(b) + " next year", t: [T("By role", ["Role", "This year", "Full year"], rows.map(function (r) { return [r[0], F(r[1]), F(r[2])]; }))], f: ["The full-year cost is " + F(b - a) + " higher than this year shows. Approve the full year, not the part year.", "Each month you delay all of them saves " + F(b / 12) + "."], q: ["What will each role produce, and how will you know by month three?"] };
  }, "The hiring manager");

  add("scenario-builder", "Scenario builder", "Builds a low, base and high case that hang together.", [
    n("rev", "Base sales", 5000), n("gm", "Gross margin, %", 40), n("fix", "Fixed costs", 1500), n("dn", "Sales fall in the low case, %", 15, { max: 100 }), n("md", "Margin lost in the low case, points", 2), n("up", "Sales rise in the high case, %", 10), n("fu", "Extra fixed cost in the high case", 80), n("cut", "Fixed costs you could cut in the low case", 120)
  ], function (v) {
    var mk = function (n2, r, m, f) { return [n2, r, r * m / 100, f, r * m / 100 - f]; }, b = mk("Base", v.rev, v.gm, v.fix), l = mk("Low", v.rev * (1 - v.dn / 100), v.gm - v.md, v.fix), l2 = mk("Low, after cuts", v.rev * (1 - v.dn / 100), v.gm - v.md, v.fix - v.cut), h = mk("High", v.rev * (1 + v.up / 100), v.gm, v.fix + v.fu), all = [l, l2, b, h];
    return { h: "Profit runs from " + F(l[4]) + " to " + F(h[4]) + ", with " + F(b[4]) + " as the base", t: [T("Cases", ["Case", "Sales", "Gross profit", "Fixed costs", "Profit"], all.map(function (r) { return [r[0]].concat(r.slice(1).map(function (x) { return F(x); })); }))], f: [v.gm > 0 ? "You break even at sales of " + F(v.fix / (v.gm / 100)) + ", which is " + P(1 - v.fix / (v.gm / 100) / v.rev) + " below the base." : "", l2[4] < 0 ? "Cuts do not rescue the low case. Decide now what else you would do." : "The cuts keep the low case above zero."].filter(Boolean), q: ["Which number would tell you first that you are in the low case?", "On what date would you make the cuts?"] };
  });

  add("sensitivity-ranker", "Sensitivity ranker", "Ranks which assumption hurts profit most if it is wrong.", [
    n("u", "Units sold", 20000), n("p", "Price", 45), n("c", "Variable cost per unit", 27), n("f", "Fixed costs", 250000), n("x", "Test each one by, %", 10, { max: 90 })
  ], function (v) {
    var pf = function (u, p, c, f) { return u * (p - c) - f; }, b = pf(v.u, v.p, v.c, v.f), k = v.x / 100, r = desc([["Price", pf(v.u, v.p * (1 - k), v.c, v.f)], ["Units sold", pf(v.u * (1 - k), v.p, v.c, v.f)], ["Variable cost", pf(v.u, v.p, v.c * (1 + k), v.f)], ["Fixed costs", pf(v.u, v.p, v.c, v.f * (1 + k))]], function (x) { return b - x[1]; });
    return { h: r[0][0] + " matters most. A " + F(v.x) + "% miss costs " + F(b - r[0][1]), t: [T("If one thing goes wrong", ["Assumption", "Profit becomes", "Change"], r.map(function (x) { return [x[0], F(x[1]), S(x[1] - b)]; }))], f: ["Base profit is " + F(b) + "."].concat(r.filter(function (x) { return x[1] < 0 && b >= 0; }).map(function (x) { return "A " + F(v.x) + "% miss on " + x[0].toLowerCase() + " alone puts you in loss."; })), q: ["What evidence supports your number for " + r[0][0].toLowerCase() + "?"] };
  });

  add("budget-phasing", "Budget phasing agent", "Spreads a yearly budget over months using last year's pattern.", [
    n("tot", "Yearly budget", 1500000), g("m", "Last year by month", ["Month", "Amount#"], [["January", 88], ["February", 85], ["March", 99], ["April", 101], ["May", 110], ["June", 113], ["July", 104], ["August", 97], ["September", 108], ["October", 114], ["November", 122], ["December", 136]])
  ], function (v) {
    var s = sum(v.m, 1), run = 0; need(s > 0, "Last year needs figures above zero."); var x = v.m.map(function (r, i) { var a = i === v.m.length - 1 ? v.tot - run : Math.round(v.tot * r[1] / s); run += a; return [r[0], a, run]; }), hi = desc(x, function (r) { return r[1]; });
    return { h: hi[0][0] + " carries the most, at " + F(hi[0][1]), t: [T("Phased budget", ["Month", "Budget", "Total so far"], x.map(function (r) { return [r[0], F(r[1]), F(r[2])]; }))], bars: x.map(function (r) { return [r[0].slice(0, 3), r[1]]; }), f: ["An even split would put " + F(v.tot / v.m.length) + " in every month and make " + hi[hi.length - 1][0] + " look like a failure."], q: ["Did a one-time order distort any month last year?"], c: [["The months add up to the budget", same(sum(x, 1), v.tot)]] };
  });

  add("forecast-bias", "Forecast bias agent", "Shows who forecasts too high, too low or about right.", [
    g("f", "Past forecasts", ["Owner", "Forecast#", "Actual#"], [["North team", 400, 352], ["North team", 420, 371], ["South team", 300, 318], ["South team", 310, 322], ["Online team", 220, 218], ["Online team", 240, 247]])
  ], function (v) {
    var G = {}; v.f.forEach(function (r) { (G[r[0]] = G[r[0]] || []).push(r); }); var x = desc(Object.keys(G).map(function (k) { var a = sum(G[k], 2), f = sum(G[k], 1); return [k, a ? f / a - 1 : NaN, G[k].length]; }).filter(function (r) { return isFinite(r[1]); }), function (r) { return Math.abs(r[1]); }); need(x.length, "Actual figures must be above zero.");
    return { h: x[0][0] + " leans the most, at " + (x[0][1] > 0 ? "+" : "") + P(x[0][1]), t: [T("Lean", ["Owner", "Forecast against actual", "Reading", "Multiply their next forecast by"], x.map(function (r) { return [r[0], (r[1] > 0 ? "+" : "") + P(r[1]), r[1] > 0.05 ? "Too high" : r[1] < -0.05 ? "Too low" : "About right", F(1 / (1 + r[1]), 2)]; }))], f: x.some(function (r) { return r[2] < 4; }) ? ["Some owners have fewer than four forecasts, so treat this as an early sign."] : [], q: ["Do bonuses reward a low forecast or a high one?"] };
  });

  add("cost-review", "Cost review agent", "Sorts costs into keep, reduce and stop before budget season.", [
    g("c", "Costs", ["Cost", "Yearly amount#", "Needed to serve customers? (yes/no)", "Used every week? (yes/no)"], [["Warehouse rent", 180000, "Yes", "Yes"], ["Old CRM", 14000, "No", "No"], ["Sponsorship", 30000, "No", "No"], ["Delivery vans", 95000, "Yes", "Yes"], ["Research reports", 12000, "No", "Yes"]]), n("goal", "Savings you want", 45000)
  ], function (v) {
    var d = function (r) { return yes(r[2]) ? (yes(r[3]) ? "Keep, renegotiate" : "Reduce") : yes(r[3]) ? "Reduce" : "Stop"; }, sv = { "Keep, renegotiate": 0.03, Reduce: 0.3, Stop: 1 }, r = desc(v.c.map(function (x) { return [x[0], x[1], d(x), x[1] * sv[d(x)]]; }), function (x) { return x[3]; }), t = sum(r, 3);
    return { h: "I can see " + F(t) + " of savings, " + (t >= v.goal ? "enough for your goal" : F(v.goal - t) + " short of your goal"), t: [T("Draft decisions", ["Cost", "Yearly amount", "Draft decision", "Possible saving"], r.map(function (x) { return [x[0], F(x[1]), x[2], F(x[3])]; }))], f: ["I assumed you save all of a cost you stop, 30% of one you reduce and 3% of one you renegotiate. Replace these with real quotes."], q: ["What notice period does each contract have?", "Who would notice first if it stopped?"] };
  });

  add("capacity-planner", "Capacity planner", "Checks whether your team has the hours to deliver the plan.", [
    g("w", "Work planned next month", ["Work", "Jobs#", "Hours each#"], [["Installations", 60, 9], ["Repairs", 140, 2.5], ["Inspections", 80, 1.5]]), n("p", "People", 7), n("h", "Paid hours each", 176), n("u", "Share of time on jobs, %", 75, { min: 1, max: 100 }), n("cost", "Cost of one overtime hour", 45)
  ], function (v) {
    var needH = sum(v.w, function (r) { return r[1] * r[2]; }), have = v.p * v.h * v.u / 100, gap = needH - have; need(have > 0, "Enter people and hours first.");
    return { h: gap > 0 ? "You are " + F(gap) + " hours short, about " + F(gap / (v.h * v.u / 100), 1) + " people" : "You have " + F(-gap) + " hours to spare", t: [T("Hours", ["Item", "Hours"], v.w.map(function (r) { return [r[0], F(r[1] * r[2])]; }).concat([["Needed", F(needH)], ["Available", F(have)]]))], f: ["The team would be " + P(needH / have, 0) + " busy." + (needH / have > 0.9 && gap <= 0 ? " One sick day breaks the plan." : "")].concat(gap > 0 ? ["Overtime for the gap costs " + F(gap * v.cost) + "."] : []), q: ["Which jobs could move to the following month?"] };
  }, "The operations lead");

  add("pipeline-forecast", "Pipeline forecaster", "Turns open deals into a sales forecast you can defend.", [
    g("d", "Open deals", ["Deal", "Value#", "Chance, %#", "Days since last contact#"], [["Orbit renewal", 48000, 80, 6], ["Palm rollout", 120000, 50, 41], ["Delta pilot", 18000, 60, 12], ["Harbour upgrade", 65000, 30, 75]]), n("t", "Sales target", 140000)
  ], function (v) {
    var x = v.d.map(function (r) { var k = r[3] > 60 ? 0.25 : r[3] > 30 ? 0.6 : 1; return [r[0], r[1], r[1] * r[2] / 100, r[1] * r[2] / 100 * k, k]; }), a = sum(x, 1), b = sum(x, 2), c = sum(x, 3); x = desc(x, function (r) { return r[3]; });
    return { h: "Expect about " + F(c) + ", not the " + F(a) + " on the list", t: [T("Deals", ["Deal", "Full value", "By chance", "After silence"], x.map(function (r) { return [r[0], F(r[1]), F(r[2]), F(r[3])]; }).concat([["Total", F(a), F(b), F(c)]]))], f: ["I cut deals with no contact for 30 days by 40%, and for 60 days by 75%.", c < v.t ? "You are " + F(v.t - c) + " short of the target." : "The pipeline covers the target."], q: x.filter(function (r) { return r[4] < 1; }).map(function (r) { return "Is " + r[0] + " still alive? Ask for a date or remove it."; }) };
  }, "The sales lead");

  /* =============== Pricing and profit =============== */
  group("price", "Pricing and profit", "Know what each sale leaves behind before you agree to it.", "The owner or sales lead");

  add("price-setter", "Price setter", "Sets a price that leaves the margin you want after discounts.", [
    n("c", "Cost per unit", 80), n("m", "Margin you want, %", 35, { max: 95 }), n("d", "Discount customers usually get, %", 10, { max: 90 }), n("fee", "Card and platform fees, % of price", 3, { max: 50 }), n("comp", "What competitors charge", 145)
  ], function (v) {
    var k = 1 - v.m / 100 - v.fee / 100; need(k > 0, "The margin and fees together must be below 100%."); var net = v.c / k, lst = net / (1 - v.d / 100);
    return { h: "List it at " + F(lst, 2) + " and expect to receive " + F(net, 2), t: [T("Where the price goes", ["Part", "Amount"], [["List price", F(lst, 2)], ["Discount", F(net - lst, 2)], ["Fees", F(-net * v.fee / 100, 2)], ["Cost", F(-v.c, 2)], ["You keep", F(net * v.m / 100, 2)]])], f: [v.comp ? "That is " + P(Math.abs(lst / v.comp - 1)) + (lst > v.comp ? " above" : " below") + " the competitor's price." : "Add a competitor price to compare.", "Adding " + F(v.m) + "% to cost would give " + F(v.c * (1 + v.m / 100), 2) + ". That is a markup, and it leaves a smaller margin."], q: ["What do you do better than the competitor, and would customers pay for it?"], c: [["The parts add up to the list price", same(net - v.c - net * v.fee / 100, net * v.m / 100)]] };
  });

  add("discount-tester", "Discount tester", "Shows how much more you must sell to pay for a discount.", [
    n("p", "Price", 100), n("c", "Variable cost", 62), n("u", "Units sold now", 1200), n("d", "Discount, %", 10, { max: 99 })
  ], function (v) {
    var a = v.p - v.c, b = v.p * (1 - v.d / 100) - v.c; need(a > 0, "You lose money at the current price, so no discount can pay."); var x = b > 0 ? v.u * a / b : NaN;
    return { h: b > 0 ? "You need to sell " + P(x / v.u - 1, 0) + " more just to earn the same" : "This discount loses money on every sale", t: [T("Per unit and in total", ["Measure", "Now", "With discount"], [["Price", F(v.p, 2), F(v.p * (1 - v.d / 100), 2)], ["Left after variable cost", F(a, 2), F(b, 2)], ["Units for the same profit", F(v.u), b > 0 ? F(Math.ceil(x - 1e-9)) : "Impossible"]])], f: ["If sales do not move at all, the discount costs " + F(v.u * v.p * v.d / 100) + "."], q: ["Will the discount bring new buyers, or give money to people who would have paid the full price?"] };
  });

  add("price-rise-tester", "Price rise tester", "Shows how many customers you could lose and still earn the same.", [
    n("p", "Price now", 100), n("c", "Variable cost", 62), n("u", "Units sold now", 1200), n("r", "Price rise, %", 5), n("l", "Units you expect to lose, %", 4, { max: 100 })
  ], function (v) {
    var a = v.p - v.c, b = v.p * (1 + v.r / 100) - v.c; need(a > 0 && b > 0, "The price must be above the variable cost."); var lim = 1 - a / b, pf = v.u * (1 - v.l / 100) * b - v.u * a;
    return { h: "You can lose up to " + P(lim) + " of sales before you are worse off", t: [T("The test", ["Measure", "Now", "After the rise"], [["Price", F(v.p, 2), F(v.p * (1 + v.r / 100), 2)], ["Units", F(v.u), F(v.u * (1 - v.l / 100))], ["Profit before fixed costs", F(v.u * a), F(v.u * (1 - v.l / 100) * b)]])], f: ["With the loss you expect, profit changes by " + S(pf) + "."], d: "Hello,\n\nFrom [date], our price will be " + F(v.p * (1 + v.r / 100), 2) + ". Our costs have risen, and this lets us keep the same quality and delivery times. Orders placed before that date stay at today's price.\n\nPlease call me if you would like to talk about it.", q: ["Which customers could you tell first to test the reaction?"] };
  });

  add("break-even-agent", "Break-even agent", "Finds the sales that cover your costs, and your safety margin.", [
    n("f", "Fixed costs a month", 42000), n("p", "Average sale", 180), n("c", "Variable cost per sale", 105), n("u", "Sales a month now", 720), n("goal", "Profit you want a month", 15000), n("days", "Open days a month", 26, { min: 1 })
  ], function (v) {
    var k = v.p - v.c; need(k > 0, "Each sale must bring in more than its variable cost."); var b = v.f / k, t = (v.f + v.goal) / k;
    return { h: "You break even at " + F(Math.ceil(b - 1e-9)) + " sales a month, or " + F(b / v.days, 1) + " a day", t: [T("Targets", ["Point", "Sales a month", "Sales a day"], [["Break even", F(Math.ceil(b - 1e-9)), F(b / v.days, 1)], ["Today", F(v.u), F(v.u / v.days, 1)], ["Your profit goal", F(Math.ceil(t - 1e-9)), F(t / v.days, 1)]])], f: [v.u >= b ? "Sales could fall " + P(v.u ? 1 - b / v.u : 0) + " before you lose money." : "You lose " + F((b - v.u) * k) + " a month at today's sales.", "Every sale after break even adds " + F(k) + "."], q: ["Are any fixed costs going to step up if you sell more?"] };
  });

  add("product-ranker", "Product profit ranker", "Ranks products by the money they bring in, not by sales.", [
    g("p", "Products", ["Product", "Units#", "Price#", "Variable cost#"], [["Classic", 4600, 48, 31], ["Premium", 1400, 95, 52], ["Starter", 2900, 25, 22], ["Gift set", 300, 60, 64]])
  ], function (v) {
    var x = v.p.map(function (r) { return [r[0], r[1] * r[2], r[1] * (r[2] - r[3]), r[2] ? (r[2] - r[3]) / r[2] : 0]; }), t = sum(x, 2), s = sum(x, 1); x = desc(x, function (r) { return r[2]; });
    return { h: x[0][0] + " brings in " + (t > 0 ? P(x[0][2] / t, 0) + " of the money" : "the most"), t: [T("Ranked", ["Product", "Sales", "Money left", "Margin"], x.map(function (r) { return [r[0], F(r[1]), F(r[2]), P(r[3])]; }))], f: x.filter(function (r) { return r[2] < 0; }).map(function (r) { return r[0] + " loses " + F(-r[2]) + ". Raise its price, cut its cost or stop it."; }).concat(x.filter(function (r) { return r[2] >= 0 && r[1] / s > 0.1 && r[3] < 0.15; }).map(function (r) { return r[0] + " is " + P(r[1] / s, 0) + " of sales and leaves very little."; })), q: ["Do customers buy the weak products together with strong ones?"] };
  });

  add("customer-profit", "Customer profit agent", "Counts the service time that makes some customers unprofitable.", [
    g("c", "Customers", ["Customer", "Sales#", "Cost of goods#", "Service hours#"], [["Harbour Foods", 620000, 484000, 1900], ["Al Noor Trading", 310000, 205000, 400], ["City Cafe", 48000, 30000, 420], ["Palm Group", 180000, 112000, 260]]), n("h", "Cost of one service hour", 55)
  ], function (v) {
    var x = desc(v.c.map(function (r) { var g2 = r[1] - r[2]; return [r[0], g2, r[3] * v.h, g2 - r[3] * v.h, r[1]]; }), function (r) { return r[3]; }), w2 = x[x.length - 1];
    return { h: x[0][0] + " is your most profitable customer" + (w2[3] < 0 ? ". " + w2[0] + " loses money" : ""), t: [T("After service time", ["Customer", "Gross profit", "Service cost", "Real profit", "Real margin"], x.map(function (r) { return [r[0], F(r[1]), F(r[2]), F(r[3]), P(r[4] ? r[3] / r[4] : 0)]; }))], f: x.filter(function (r) { return r[3] < 0; }).map(function (r) { return r[0] + " needs " + F(-r[3]) + " more in price, or " + F(Math.ceil(-r[3] / v.h)) + " fewer service hours, to stop losing money."; }), q: ["Why does " + desc(x, function (r) { return r[2] / (r[4] || 1); })[0][0] + " need so much help?"] };
  });

  add("quote-builder", "Quote builder", "Prices a job from hours and materials, with room for surprises.", [
    g("l", "Work", ["Task", "Hours#", "Cost per hour#"], [["Design", 24, 60], ["Build", 80, 45], ["Install", 16, 45]]), n("mat", "Materials", 6200), n("oh", "Overheads, % of direct cost", 18), n("risk", "Room for surprises, %", 8), n("m", "Margin you want, %", 25, { max: 95 }), w("who", "Customer", "Palm Group")
  ], function (v) {
    var lab = sum(v.l, function (r) { return r[1] * r[2]; }), d = lab + v.mat, oh = d * v.oh / 100, rk = (d + oh) * v.risk / 100, c = d + oh + rk, p = c / (1 - v.m / 100);
    return { h: "Quote " + F(p) + ". Do not go below " + F(d + oh), t: [T("How the price builds up", ["Part", "Amount"], [["Labour", F(lab)], ["Materials", F(v.mat)], ["Overheads", F(oh)], ["Room for surprises", F(rk)], ["Profit", F(p - c)], ["Price", F(p)]])], d: "Hello " + v.who + ",\n\nThank you for asking us to quote. The price is " + F(p) + ", which includes:\n\n" + v.l.map(function (r) { return "\u2022 " + r[0]; }).join("\n") + "\n\u2022 Materials\n\nThe price holds for 30 days. We ask for [deposit] to start, and we will agree any extra work with you in writing first.", f: ["If the job takes 20% more hours, profit falls by " + F(lab * 0.2 * (1 + v.oh / 100)) + "."], q: ["What is outside the scope? Write it in the quote."] };
  });

  add("bundle-pricer", "Bundle pricer", "Prices a package so it sells more without giving profit away.", [
    g("b", "Items in the package", ["Item", "Price alone#", "Cost#"], [["Coffee machine", 480, 310], ["Grinder", 160, 95], ["Beans, 3 months", 120, 48]]), n("d", "Package discount, %", 12, { max: 99 }), n("one", "Share of buyers who would take only the first item, %", 60, { max: 100 })
  ], function (v) {
    var p = sum(v.b, 1), c = sum(v.b, 2), s = p * (1 - v.d / 100), k = s - c, a = v.b[0][1] - v.b[0][2], full = p - c, base = v.one / 100 * a + (1 - v.one / 100) * full;
    return { h: "Sell the package at " + F(s, 2) + " and keep " + F(k, 2), t: [T("Profit per buyer", ["Case", "Profit"], [["Buys only " + v.b[0][0].toLowerCase(), F(a, 2)], ["Buys everything at full price", F(full, 2)], ["Average buyer today", F(base, 2)], ["Buys the package", F(k, 2)]])], f: [k > base ? "The package earns " + F(k - base, 2) + " more than your average buyer today." : "The package earns less than your average buyer today. Lower the discount.", full > 0 ? "It gives up " + F(full - k, 2) + " on buyers who would have paid full price." : ""].filter(Boolean), q: ["Can you test it with one group of customers for two weeks?"] };
  });

  add("menu-engineer", "Range planner", "Sorts a menu or range into promote, reprice, rework and drop.", [
    g("i", "Items", ["Item", "Sold a month#", "Price#", "Cost#"], [["Grilled fish", 320, 68, 27], ["House burger", 610, 42, 19], ["Lamb shank", 90, 95, 41], ["Garden salad", 110, 30, 14], ["Pasta", 480, 38, 11]])
  ], function (v) {
    var u = sum(v.i, 1), m = v.i.map(function (r) { return [r[0], r[1], r[2] - r[3]]; }); need(u > 0, "Enter some sales first."); var avg = sum(m, function (r) { return r[1] * r[2]; }) / u, line = u / v.i.length * 0.7, act = function (r) { var pop = r[1] >= line, pr = r[2] >= avg; return pop && pr ? "Promote and protect" : pop ? "Raise price or cut cost" : pr ? "Show it better" : "Rework or drop"; };
    return { h: "Each sale leaves " + F(avg, 2) + " on average", t: [T("Draft plan", ["Item", "Sold", "Left per sale", "Total", "Plan"], desc(m, function (r) { return r[1] * r[2]; }).map(function (r) { return [r[0], F(r[1]), F(r[2], 2), F(r[1] * r[2]), act(r)]; }))], f: ["Popular means at least " + F(line) + " sold, which is 70% of an equal share.", "Profitable means above the average of " + F(avg, 2) + " left per sale."], q: ["Does any weak item bring in a customer who then buys more?"] };
  });

  add("scarce-hour", "Scarce hour agent", "Puts your busiest machine or person on the most valuable work.", [
    g("p", "Products", ["Product", "Money left per unit#", "Hours needed per unit#", "Units you could sell#"], [["Oak table", 420, 6, 60], ["Pine shelf", 95, 1, 220], ["Wardrobe", 610, 11, 40]]), n("h", "Hours available", 560)
  ], function (v) {
    need(v.p.every(function (r) { return r[2] > 0; }), "Every product needs some hours."); var x = desc(v.p, function (r) { return r[1] / r[2]; }), left = v.h, t = 0, rows = x.map(function (r) { var u = r[1] > 0 ? Math.min(r[3], Math.floor(left / r[2] + 1e-9)) : 0; left -= u * r[2]; t += u * r[1]; return [r[0], F(r[1] / r[2], 2), F(u), F(u * r[1]), u < r[3] ? F(r[3] - u) + " not made" : "All made"]; });
    return { h: "The best plan earns " + F(t) + " from " + F(v.h) + " hours", t: [T("Make in this order", ["Product", "Money per hour", "Make", "Earns", "Demand"], rows)], f: ["Rank by money per scarce hour, not by money per unit.", left > 0.01 ? F(left, 1) + " hours stay free." : "Every hour is used."], q: ["What would one more hour cost you? Compare it with the money per hour of the first product you could not finish."] };
  }, "The operations lead");

  /* =============== Strategy =============== */
  group("strategy", "Strategy and investment", "Compare choices with numbers and set the stopping point first.", "The CEO");

  add("project-appraiser", "Project appraiser", "Tests an investment with net present value, IRR and payback.", [
    n("i", "Money in at the start", 400000, { min: 1 }), g("c", "Cash back each year", ["Year", "Cash#"], [["Year 1", 90000], ["Year 2", 130000], ["Year 3", 150000], ["Year 4", 150000], ["Year 5", 120000]]), n("r", "Return you need, %", 12)
  ], function (v) {
    var npv = function (r) { return v.c.reduce(function (a, x, i) { return a + x[1] / Math.pow(1 + r, i + 1); }, -v.i); }, N = npv(v.r / 100), lo = -0.99, hi = 10, irr = NaN, cum = -v.i, pb = null;
    if (npv(lo) > 0 && npv(hi) < 0) { for (var k = 0; k < 200; k++) { var m = (lo + hi) / 2; if (npv(m) > 0) lo = m; else hi = m; } irr = lo; }
    var rows = v.c.map(function (x, i) { var b = cum; cum += x[1]; if (pb == null && cum >= 0 && x[1] > 0) pb = i - b / x[1]; return [x[0], F(x[1]), F(x[1] / Math.pow(1 + v.r / 100, i + 1)), F(cum)]; });
    return { h: N >= 0 ? "It adds " + F(N) + " of value at a " + F(v.r) + "% return" : "It falls " + F(-N) + " short of a " + F(v.r) + "% return", t: [T("Tests", ["Test", "Result"], [["Net present value", F(N)], ["Yearly return, IRR", isFinite(irr) ? P(irr) : "No single answer"], ["Payback", pb == null ? "Not within this period" : F(pb, 1) + " years"]]), T("Year by year", ["Year", "Cash", "In today's money", "Running total"], rows)], f: ["If every year comes in 20% lower, the value becomes " + F((N + v.i) * 0.8 - v.i) + "."], q: ["Which year's cash are you least sure about?", "At what point would you stop the project?"] };
  });

  add("option-ranker", "Growth option ranker", "Ranks ways to grow by payback, size and risk.", [
    g("p", "Options", ["Option", "Cash needed#", "Extra profit a year#", "Chance it works, %#"], [["Raise prices 3%", 10, 120, 85], ["Second sales team", 150, 100, 65], ["New branch", 400, 160, 50]]), n("b", "Cash you can invest", 450)
  ], function (v) {
    var x = v.p.map(function (r) { var e = r[2] * r[3] / 100; return [r[0], r[1], r[2], e, e > 0 ? r[1] / e * 12 : Infinity, r[3]]; }).sort(function (a, b) { return a[4] - b[4]; }), left = v.b, rows = x.map(function (r) { var ok = r[1] <= left && isFinite(r[4]); if (ok) left -= r[1]; return [r[0], F(r[1]), F(r[3]), isFinite(r[4]) ? F(r[4], 1) + " months" : "Never", ok ? "Fits" : "Does not fit"]; });
    return { h: x[0][0] + " pays back first" + (isFinite(x[0][4]) ? ", in " + F(x[0][4], 1) + " months" : ""), t: [T("Fastest payback first", ["Option", "Cash", "Expected profit a year", "Payback", "Within your cash"], rows)], f: ["Expected profit is the yearly profit times the chance it works.", "The ranking favours speed. A slower option can still matter more in year five."], q: ["What evidence supports each chance?", "Which options need the same people at the same time?"] };
  });

  add("decision-scorer", "Decision scorer", "Scores choices against what matters and tests how firm the winner is.", [
    g("c", "What matters", ["Criterion", "Weight#", "Option A, 1 to 5#", "Option B, 1 to 5#", "Option C, 1 to 5#"], [["Cost", 5, 4, 2, 3], ["Speed", 3, 3, 5, 2], ["Quality", 4, 3, 4, 5], ["Risk", 4, 4, 3, 2]]), w("names", "Names of the options, separated by commas", "Upgrade, Replace, Build")
  ], function (v) {
    var N = v.names.split(",").map(function (s) { return s.trim(); }), W = sum(v.c, 1); need(W > 0, "Give at least one criterion a weight."); var sc = function (skip) { var c = v.c.filter(function (r) { return r !== skip; }), s = sum(c, 1); return [0, 1, 2].map(function (i) { return [N[i] || "Option " + "ABC"[i], s ? sum(c, function (r) { return r[1] * r[i + 2]; }) / s : 0]; }).sort(function (a, b) { return b[1] - a[1]; }); };
    var s = sc(null), fl = v.c.filter(function (r) { return sc(r)[0][0] !== s[0][0]; });
    return { h: s[0][0] + " leads with " + F(s[0][1], 2) + " out of 5", t: [T("Scores", ["Option", "Score"], s.map(function (r) { return [r[0], F(r[1], 2)]; }))], f: [s[0][1] - s[1][1] < 0.25 ? "The lead over " + s[1][0] + " is small. Treat it as a tie." : "The lead over " + s[1][0] + " is clear.", fl.length ? "The winner changes if you leave out " + join(fl.map(function (r) { return r[0].toLowerCase(); })) + ". Agree that weight first." : "The winner stays the same whichever criterion you leave out."], q: ["Did you set the weights before you scored the options?"] };
  });

  add("new-branch", "New branch agent", "Tests a new location month by month until it pays back.", [
    n("fit", "Fit-out and opening costs", 320000), n("full", "Sales a month once established", 140000), n("ramp", "Months to get there", 9, whole), n("gm", "Gross margin, %", 58), n("fix", "Rent, staff and other fixed costs a month", 52000), n("stop", "Stop if losses pass", 450000)
  ], function (v) {
    var c = -v.fit, low = c, lm = 0, pb = null, be = null, rows = []; for (var m = 1; m <= 60; m++) { var s = v.full * Math.min(1, m / v.ramp), p = s * v.gm / 100 - v.fix; c += p; if (c < low) { low = c; lm = m; } if (be == null && p >= 0) be = m; if (pb == null && c >= 0) pb = m; if (m <= 6 || m % 6 === 0) rows.push(["Month " + m, F(s), F(p), F(c)]); }
    return { h: pb ? "It pays back in month " + pb + " and needs " + F(-low) + " at most" : "It does not pay back within five years", t: [T("The path", ["Month", "Sales", "Profit", "Total cash"], rows)], f: [be ? "It covers its own monthly costs from month " + be + "." : "It never covers its own monthly costs.", "The deepest point is " + F(low) + (lm ? " in month " + lm : " on opening day") + "." + (-low > v.stop ? " That passes your stopping point." : "")], q: ["Will it take sales from a branch you already have?", "Which month-six number would make you close it?"] };
  });

  add("sales-hire", "Sales hire agent", "Shows when a new salesperson pays for themselves.", [
    n("s", "Full monthly cost", 14000), n("r", "Sales they bring in a month, once trained", 70000), n("m", "Margin on those sales, %", 35), n("t", "Months to train", 5, { min: 0, step: 1 }), n("lag", "Months until customers pay", 2, { min: 0, step: 1 }), n("com", "Commission, % of sales", 3)
  ], function (v) {
    var c = 0, low = 0, pb = null, k = v.r * (v.m - v.com) / 100; for (var m = 1; m <= 48; m++) { c += (m > v.t + v.lag ? k : 0) - v.s; if (c < low) low = c; if (pb == null && c >= 0) pb = m; }
    return { h: pb ? "They pay for themselves in month " + pb : "They do not pay for themselves within four years", t: [T("The case", ["Measure", "Amount"], [["Monthly cost", F(v.s)], ["Monthly profit once trained", F(k)], ["Cash you need to fund it", F(-low)], ["Sales a month to cover the cost", v.m > v.com ? F(v.s / ((v.m - v.com) / 100)) : "Impossible"]])], f: ["Cash goes out for " + many(v.t + v.lag, "month") + " before the first return."], q: ["What should they have achieved by month three?", "Do you have enough leads to keep them busy?"] };
  }, "The sales lead");

  add("make-or-buy", "Make or buy agent", "Compares doing it yourself with paying a supplier.", [
    n("u", "Units a year", 8000, { min: 1 }), n("b", "Supplier price per unit", 14), n("mv", "Your variable cost per unit", 9.5), n("av", "Fixed costs you would really save by buying", 26000), n("al", "Fixed costs shared out that would stay", 18000), n("use", "Profit from using the free space another way", 0)
  ], function (v) {
    var mk = v.u * v.mv + v.av, by = v.u * v.b - v.use, d = by - mk, e = v.b > v.mv ? (v.av + v.use) / (v.b - v.mv) : NaN;
    return { h: Math.abs(d) < 1 ? "Both cost the same" : (d > 0 ? "Making" : "Buying") + " costs " + F(Math.abs(d)) + " less a year", t: [T("Costs that change", ["Choice", "Yearly cost", "Per unit"], [["Make", F(mk), F(mk / v.u, 2)], ["Buy", F(by), F(by / v.u, 2)]])], f: [isFinite(e) ? "The answer flips at " + F(Math.round(e)) + " units a year. Below that, buy." : "The supplier is cheaper at any volume.", "I left out " + F(v.al) + " of shared costs because you pay them either way."], q: ["What happens to quality and delivery time if you depend on the supplier?"] };
  }, "The operations lead");

  add("valuation-range", "Valuation range agent", "Gives a range for what a business might be worth.", [
    n("e", "Profit before interest, tax and depreciation", 1200000), n("own", "One-time or owner costs to add back", 150000), n("lo", "Low multiple", 4), n("hi", "High multiple", 6), n("debt", "Debt", 900000), n("cash", "Cash", 300000)
  ], function (v) {
    need(v.hi >= v.lo, "The high multiple must be at least the low one."); var e = v.e + v.own, f = function (m) { return e * m - v.debt + v.cash; }, mid = (v.lo + v.hi) / 2;
    return { h: "The owners' share would be between " + F(f(v.lo)) + " and " + F(f(v.hi)), t: [T("Range", ["Case", "Multiple", "Business", "Owners' share"], [["Low", v.lo], ["Middle", mid], ["High", v.hi]].map(function (r) { return [r[0], X(r[1]), F(e * r[1]), F(f(r[1]))]; }))], f: ["The amounts you add back are worth " + F(v.own * mid) + " in the middle case. A buyer will test each one.", "Each extra 10,000 of yearly profit adds about " + F(10000 * mid) + "."], q: ["Which recent sales of similar companies support your multiples?", "How much of the profit depends on the owner?"] };
  }, "The owner and an adviser");

  add("risk-ranker", "Risk ranker", "Ranks risks by expected cost and shows which fixes are worth it.", [
    g("r", "Risks", ["Risk", "Chance this year, %#", "Cost if it happens#", "Cost to reduce it#", "Chance after the fix, %#"], [["Main supplier fails", 15, 600000, 25000, 5], ["Key person leaves", 25, 180000, 12000, 12], ["Data breach", 8, 900000, 40000, 3], ["Oven breaks", 40, 15000, 14000, 10]])
  ], function (v) {
    var x = desc(v.r.map(function (r) { var a = r[1] / 100 * r[2], b = r[4] / 100 * r[2]; return [r[0], a, a - b - r[3], r[2]]; }), function (r) { return r[1]; }), w2 = x.filter(function (r) { return r[2] > 0; }), big = desc(x, function (r) { return r[3]; })[0];
    return { h: x[0][0] + " is the largest risk, at " + F(x[0][1]) + " a year on average", t: [T("Ranked", ["Risk", "Average yearly cost", "Fix is worth", "Draft decision"], x.map(function (r) { return [r[0], F(r[1]), S(r[2]), r[2] > 0 ? "Fix it" : "Accept or insure"]; }))], f: [w2.length ? "Fixing " + join(w2.map(function (r) { return r[0].toLowerCase(); })) + " pays for itself." : "None of the fixes pays for itself on these numbers.", "Averages hide size. Could you survive " + F(big[3]) + " in one hit?"], q: ["Who watches each risk, and what is the first warning sign?"] };
  });

  add("goal-gap", "Goal gap agent", "Turns a big goal into quarterly steps.", [
    w("g", "Goal", "Yearly sales"), n("a", "Today", 4200000), n("b", "Goal", 6000000), n("q", "Quarters to get there", 8, { min: 1, max: 24, step: 1 }), n("gr", "Growth per quarter you achieve now, %", 2.5, neg)
  ], function (v) {
    need(v.a > 0 && v.b > 0, "Both figures must be above zero."); var r = Math.pow(v.b / v.a, 1 / v.q) - 1, end = v.a * Math.pow(1 + v.gr / 100, v.q), rows = []; for (var i = 1; i <= v.q; i++) rows.push(["Quarter " + i, F(v.a * Math.pow(1 + r, i)), F(v.a * Math.pow(1 + v.gr / 100, i))]); var up = v.b >= v.a, short = up ? v.b - end : end - v.b;
    return { h: "You need " + P(r) + " a quarter. Today you do " + F(v.gr, 1) + "%", t: [T("Path for " + v.g.toLowerCase(), ["When", "Needed", "On today's pace"], rows)], f: [short > 0 ? "Today's pace ends " + F(short) + " away from the goal. New actions must fill that." : "Today's pace is already enough."], q: ["Which two actions fill the gap, and when does each start to count?", "What will you stop doing to make room?"] };
  });

  add("stop-or-continue", "Stop or continue agent", "Judges a struggling project by the future, not by money already spent.", [
    n("sp", "Already spent", 260000), n("m", "Still to spend", 120000), n("v2", "Value if it works", 300000), n("p", "Chance it works, %", 45, { max: 100 }), n("s", "What you get if you stop now", 30000), n("f", "What you get if it fails", 10000)
  ], function (v) {
    var p = v.p / 100, go = p * v.v2 + (1 - p) * v.f - v.m, d = go - v.s, be = v.v2 > v.f ? (v.s + v.m - v.f) / (v.v2 - v.f) : NaN;
    return { h: Math.abs(d) < 1 ? "Both choices are worth the same" : (d > 0 ? "Continuing" : "Stopping") + " is worth " + F(Math.abs(d)) + " more from here", t: [T("From today", ["Choice", "Expected value"], [["Continue", F(go)], ["Stop", F(v.s)]])], f: ["The " + F(v.sp) + " already spent is gone either way, so it is not in the sum.", be <= 1 && be >= 0 ? "Continuing makes sense only if the chance is above " + P(be, 0) + "." : be > 1 ? "Even certain success would not justify going on." : "Continuing wins at any chance."], q: ["What could you learn in the next 30 days that would change the chance?", "Would you start this project today?"] };
  });

  /* =============== Board, investors and subscriptions =============== */
  group("board", "Board and investors", "Answer the hard question before someone asks it.", "The CEO");

  add("board-questions", "Board question finder", "Lists the questions a director is likely to ask about your results.", [
    n("r1", "Sales, this year", 5450), n("r0", "Sales, last year", 5000), n("g1", "Gross margin now, %", 37, neg), n("g0", "Gross margin last year, %", 40, neg), n("p1", "Profit, this year", 376, neg), n("p0", "Profit, last year", 550, neg), n("c", "Cash", 260, neg), n("b", "Monthly costs paid in cash", 430), n("top", "Largest customer, % of sales", 34), n("bud", "Profit in the budget", 600, neg)
  ], function (v) {
    var q = [], a = function (w2, t) { q.push([w2, t]); }; need(v.r0 > 0 && v.r1 > 0, "Sales must be above zero."); var gr = v.r1 / v.r0 - 1, mon = v.b > 0 ? v.c / v.b : Infinity;
    if (mon < 3) a(9, "Cash covers " + F(mon, 1) + " months of costs. What is the lowest week ahead, and what is the plan?"); if (v.p1 < v.p0 && gr > 0) a(10, "Sales grew " + P(gr) + " and profit fell by " + F(v.p0 - v.p1) + ". Where did the money go?"); if (v.g1 < v.g0) a(8, "Gross margin lost " + F(v.g0 - v.g1, 1) + " points, worth " + F((v.g0 - v.g1) / 100 * v.r1) + ". Is it price, cost or mix?"); if (v.p1 < v.bud) a(7, "Profit is " + F(v.bud - v.p1) + " below budget. When did you know?"); if (v.top > 20) a(6, "One customer is " + F(v.top) + "% of sales. What happens if they leave?"); if (gr < 0) a(9, "Sales fell " + P(-gr) + ". Is the market smaller, or are you losing share?"); if (gr > 0.3) a(5, "Sales grew " + P(gr) + ". Can cash and people keep up?");
    a(3, "Which decision do you need from us today?"); a(2, "What are you most worried about that is not in this pack?"); q = desc(q, function (x) { return x[0]; });
    return { h: many(q.length, "question") + " to prepare, hardest first", q: q.map(function (x) { return x[1]; }), f: ["Write a one-line answer with a number for each. If you cannot, fix the pack first."] };
  });

  add("board-update-writer", "Board update writer", "Drafts a one-page board summary that ends with a decision.", [
    w("per", "Period", "Quarter 3"), n("rev", "Sales", 3617), n("revb", "Budgeted sales", 3480), n("p", "Profit", 431, neg), n("pb", "Budgeted profit", 452, neg), n("cash", "Cash", 590, neg), w("good", "What went well", "Two new wholesale customers signed"), w("bad", "What went wrong", "Supplier prices rose in August"), w("ask", "Decision you need", "Approve a 3% price rise from January"), w("why", "Why now", "It recovers the supplier increase within one quarter")
  ], function (v) {
    var vs = function (a, b) { return same(a, b) ? "in line with budget" : F(Math.abs(a - b)) + (a > b ? " above" : " below") + " budget"; };
    return { h: "Your summary leads with the result and ends with the decision", t: [T("Headline figures", ["Measure", "Actual", "Budget", "Difference"], [["Sales", F(v.rev), F(v.revb), S(v.rev - v.revb)], ["Profit", F(v.p), F(v.pb), S(v.p - v.pb)], ["Cash", F(v.cash), "", ""]])], d: v.per + " in one page\n\nResult: sales were " + F(v.rev) + ", " + vs(v.rev, v.revb) + ". Profit was " + F(v.p) + ", " + vs(v.p, v.pb) + ". Cash closed at " + F(v.cash) + ".\n\nWhat worked: " + v.good + ".\nWhat did not: " + v.bad + ".\n\nDecision needed: " + v.ask + ".\nWhy now: " + v.why + ".", f: v.rev > v.revb && v.p < v.pb ? ["Sales beat budget and profit missed it. Explain that in the first paragraph, because everyone will see it."] : [], q: ["What happens if the board says no? Add one line."] };
  });

  add("investor-update", "Investor update writer", "Drafts a short monthly note to investors, good news and bad.", [
    w("m", "Month", "November"), n("mrr", "Monthly recurring revenue", 82000), n("mrr0", "Last month", 78500), n("burn", "Net cash used", 61000, neg), n("cash", "Cash", 910000), n("cust", "Customers", 214), w("win", "Best news", "First customer in a second country"), w("low", "Hardest problem", "Trial sign-ups fell for the second month"), w("ask", "How they can help", "An introduction to a hotel group")
  ], function (v) {
    need(v.mrr0 > 0, "Last month's revenue must be above zero."); var gr = v.mrr / v.mrr0 - 1, rw = v.burn > 0 ? v.cash / v.burn : Infinity, r = isFinite(rw) ? F(rw, 0) + " months" : "no limit at this pace";
    return { h: "Growth of " + P(gr) + " with " + r + " of cash", t: [T("Numbers for the top", ["Measure", "Amount"], [["Monthly recurring revenue", F(v.mrr)], ["Growth in the month", P(gr)], ["Net cash used", F(v.burn)], ["Cash left", F(v.cash)], ["Runway", r]])], d: "Subject: " + v.m + " update\n\nMonthly recurring revenue reached " + F(v.mrr) + ", " + (gr >= 0 ? "up " : "down ") + P(Math.abs(gr)) + " in the month, from " + F(v.cust) + " customers. We " + (v.burn > 0 ? "used " + F(v.burn) + " of cash and have " + F(v.cash) + " left, which is " + r : "added " + F(-v.burn) + " of cash and hold " + F(v.cash)) + ".\n\nBest news: " + v.win + ".\nHardest problem: " + v.low + ".\nHow you can help: " + v.ask + ".\n\nReply with questions. I answer every one.", f: rw < 9 ? ["Runway is under nine months. Say what your plan is, or they will ask."] : [], q: ["Did last month's note promise anything? Report on it."] };
  });

  add("saas-metrics", "Subscription metrics agent", "Works out ARR, net retention and churn from one month's movement.", [
    n("o", "Monthly recurring revenue at the start", 78500, { min: 1 }), n("n", "New customers", 6200), n("e", "Upgrades", 2400), n("d", "Downgrades", 900), n("c", "Cancelled", 2100), n("k0", "Customers at the start", 208, { min: 1 }), n("k", "Customers who cancelled", 5)
  ], function (v) {
    var z = v.o + v.n + v.e - v.d - v.c, nr = (v.o + v.e - v.d - v.c) / v.o, gr = (v.o - v.d - v.c) / v.o; need(gr >= 0, "Downgrades and cancellations are larger than the opening figure.");
    return { h: "ARR is " + F(z * 12) + " and monthly net retention is " + P(nr), t: [T("Movement", ["Step", "Amount"], [["Start", F(v.o)], ["New", S(v.n)], ["Upgrades", S(v.e)], ["Downgrades", F(-v.d)], ["Cancelled", F(-v.c)], ["End", F(z)]]), T("Measures", ["Measure", "This month", "Same pace for a year"], [["Net revenue retention", P(nr), P(Math.pow(nr, 12))], ["Gross revenue retention", P(gr), P(Math.pow(gr, 12))], ["Customers lost", P(v.k / v.k0), P(1 - Math.pow(1 - Math.min(1, v.k / v.k0), 12))]])], f: [nr >= 1 ? "Existing customers grow even without new ones." : "Without new customers, revenue shrinks " + P(1 - nr) + " a month."], q: ["Why did the largest cancelled customer leave?"] };
  });

  add("unit-economics", "Customer value agent", "Compares what a customer brings in with what it costs to win them.", [
    n("sm", "Sales and marketing spend", 90000), n("nw", "New customers won", 45, { min: 1 }), n("rev", "Revenue per customer a month", 380), n("gm", "Gross margin, %", 75), n("ch", "Customers lost a month, %", 2.4, { min: 0.01, max: 100 })
  ], function (v) {
    need(v.sm > 0 && v.rev > 0 && v.gm > 0, "Spend, revenue and margin must be above zero."); var cac = v.sm / v.nw, m = v.rev * v.gm / 100, ltv = m / (v.ch / 100), pb = m > 0 ? cac / m : NaN, r = cac ? ltv / cac : Infinity;
    return { h: "A customer returns " + X(r) + " what you spend to win them", t: [T("Per customer", ["Measure", "Amount"], [["Cost to win, CAC", F(cac)], ["Gross profit a month", F(m)], ["Lifetime value, LTV", F(ltv)], ["LTV to CAC", X(r)], ["Months to earn it back", F(pb, 1)]])], f: [r < 3 ? "Many investors look for about 3x. You are below that." : r > 5 ? "This is high. You may be able to spend more and grow faster." : "This is around the 3x many investors look for.", "Losing one point fewer customers a month would lift lifetime value to " + F(m / (Math.max(0.01, v.ch - 1) / 100)) + "."], q: ["Does the spend include salaries?", "Lifetime value assumes customers keep leaving at this rate. How many months of data support it?"] };
  }, "The marketing lead");

  add("growth-efficiency", "Growth efficiency agent", "Measures burn multiple and the Rule of 40.", [
    n("a1", "ARR now", 984000), n("a0", "ARR a year ago", 610000, { min: 1 }), n("burn", "Net cash used in the year", 640000, neg), n("rev", "Revenue in the year", 810000, { min: 1 }), n("e", "Operating profit in the year", -520000, neg)
  ], function (v) {
    var d = v.a1 - v.a0, bm = d > 0 ? v.burn / d : NaN, g2 = v.a1 / v.a0 - 1, r = g2 + v.e / v.rev;
    return { h: d > 0 ? "You spend " + F(bm, 2) + " of cash for each 1.00 of new ARR" : "ARR did not grow, so the burn multiple does not apply", t: [T("Measures", ["Measure", "Result", "Often read as"], [["Burn multiple", isFinite(bm) ? F(bm, 2) + "x" : "Not applicable", !isFinite(bm) ? "Growth first" : bm < 1 ? "Exceptional" : bm <= 1.5 ? "Great" : bm <= 2 ? "Good" : bm <= 3 ? "Worth a closer look" : "Warning sign"], ["ARR growth", P(g2), ""], ["Operating margin", P(v.e / v.rev), ""], ["Rule of 40 score", F(r * 100, 0), r >= 0.4 ? "Above 40" : "Below 40"]])], f: ["Rule of 40 adds growth and margin. Fast growth can excuse losses, and profit can excuse slow growth."], q: ["Which spending would you cut first if growth slowed by half?"] };
  });

  add("cohort-reader", "Cohort reader", "Shows whether newer customers stay longer than older ones.", [
    g("c", "Customers still active", ["Joined in", "Started#", "After 1 month#", "After 3 months#", "After 6 months#"], [["January", 120, 96, 78, 66], ["February", 140, 115, 97, 85], ["March", 160, 138, 121, 109]])
  ], function (v) {
    need(v.c.length > 1 && v.c.every(function (r) { return r[1] > 0; }), "Enter at least two groups, each with customers at the start."); var a = v.c[0], z = v.c[v.c.length - 1], d = z[4] / z[1] - a[4] / a[1], drop = [1 - sum(v.c, 2) / sum(v.c, 1), (sum(v.c, 2) - sum(v.c, 3)) / sum(v.c, 1), (sum(v.c, 3) - sum(v.c, 4)) / sum(v.c, 1)], i = drop.indexOf(Math.max.apply(0, drop));
    return { h: Math.abs(d) < 0.01 ? "Newer customers stay about as long as older ones" : "Newer customers stay " + (d > 0 ? "longer" : "for less time") + ". " + P(z[4] / z[1], 0) + " remain after six months, against " + P(a[4] / a[1], 0), t: [T("Share still active", ["Joined in", "1 month", "3 months", "6 months"], v.c.map(function (r) { return [r[0], P(r[2] / r[1], 0), P(r[3] / r[1], 0), P(r[4] / r[1], 0)]; }))], f: ["You lose the most customers " + ["in the first month", "between months 1 and 3", "between months 3 and 6"][i] + ", " + P(drop[i], 0) + " of those who joined."], q: ["What did you change between the first group and the last?"] };
  }, "The marketing lead");

  add("operating-leverage", "Operating leverage agent", "Shows how strongly profit reacts when sales move.", [
    n("r", "Sales", 5450, { min: 1 }), n("vc", "Variable costs", 3434), n("f", "Fixed costs", 1640), n("x", "Sales change to test, %", 10, neg)
  ], function (v) {
    var c = v.r - v.vc, p = c - v.f, p2 = c * (1 + v.x / 100) - v.f, dol = p > 0 ? c / p : NaN;
    return { h: p > 0 ? "A 1% change in sales moves profit by " + F(dol, 1) + "%" : "You are below break even, so every extra sale cuts the loss", t: [T("Test", ["Measure", "Now", "After " + S(v.x) + "% sales"], [["Sales", F(v.r), F(v.r * (1 + v.x / 100))], ["Left after variable costs", F(c), F(c * (1 + v.x / 100))], ["Fixed costs", F(v.f), F(v.f)], ["Profit", F(p), F(p2)]])], f: c > 0 ? ["Break even is at sales of " + F(v.f / (c / v.r)) + "."] : ["Variable costs are higher than sales. More sales would make it worse."], q: ["Would fixed costs really stay flat if sales moved this much?"] };
  });

  add("decision-paper", "Decision paper writer", "Drafts a one-page case for a decision, with the other choices.", [
    w("t", "Decision", "Open a second warehouse"), w("p", "Problem it solves", "We turn away one order in ten because we lack space"), n("c", "Cost", 280000), n("b", "Yearly benefit", 130000), w("alt", "Best other choice", "Rent overflow space by the month"), n("ac", "Cost of the other choice, a year", 60000), n("ab", "Yearly benefit of the other choice, before that cost", 95000), w("r", "Biggest risk", "Orders fall and the space stays empty"), w("s", "You would stop if", "The warehouse is under half full after nine months")
  ], function (v) {
    var pb = v.b > 0 ? v.c / v.b : NaN, n1 = v.b * 3 - v.c, n2 = (v.ab - v.ac) * 3;
    return { h: "Over three years the decision returns " + F(n1) + ", against " + F(n2) + " for the other choice", t: [T("Side by side, three years", ["Choice", "Cost", "Benefit", "Net"], [[v.t, F(v.c), F(v.b * 3), F(n1)], [v.alt, F(v.ac * 3), F(v.ab * 3), F(n2)], ["Do nothing", "0", "0", "0"]])], d: "Decision: " + v.t + "\n\nProblem: " + v.p + ".\n\nProposal: spend " + F(v.c) + " for a yearly benefit of " + F(v.b) + ". It pays back in " + (isFinite(pb) ? F(pb, 1) + " years" : "no foreseeable period") + ".\n\nOther choice: " + v.alt + ". Over three years it returns " + F(n2) + ", against " + F(n1) + ".\n\nMain risk: " + v.r + ".\nWe will stop if: " + v.s + ".\n\nWe ask you to: approve, reject or send back with questions.", f: n2 > n1 ? ["On these numbers the other choice returns more over three years. Say why you still prefer yours."] : [], q: ["Who will report on the result, and on what date?"] };
  });

  /* =============== AI and controls =============== */
  group("ai", "AI and controls", "Use AI and people safely, with a check at every step.", "The finance lead");

  add("ai-output-checker", "AI text checker", "Traces every number in a piece of text back to your table.", [
    tx("t", "Text to check, for example from an AI tool", "Sales reached 1,240, which beat budget by 60 or 5.1%. Cost of sales rose to 768 because of strong demand. Marketing saved 9 against budget. EBITDA finished at 148."),
    g("s", "Your figures", ["Line", "Actual#", "Budget#"], [["Sales", 1240, 1180], ["Cost of sales", 768, 708], ["Payroll", 182, 180], ["Marketing", 54, 60], ["Admin", 88, 87], ["EBITDA", 148, 145]])
  ], function (v) {
    var src = [], A = function (x, w2, p) { if (isFinite(x)) src.push([Math.abs(x), w2, p]); }; v.s.forEach(function (r) { A(r[1], r[0] + ", actual"); A(r[2], r[0] + ", budget"); A(r[1] - r[2], r[0] + ", actual less budget"); if (r[2]) { A((r[1] / r[2] - 1) * 100, r[0] + ", % change", 1); A(r[1] / r[2] * 100, r[0] + ", % of budget", 1); } if (v.s[0][1]) A(r[1] / v.s[0][1] * 100, r[0] + ", % of " + v.s[0][0].toLowerCase(), 1); if (v.s[0][2]) A(r[2] / v.s[0][2] * 100, r[0] + ", budget % of " + v.s[0][0].toLowerCase(), 1); });
    var hits = v.t.match(/\d[\d,]*(?:\.\d+)?\s?%?/g) || []; need(hits.length, "The text contains no numbers to check."); var bad = 0, sents = v.t.split(/(?<=[.!?])\s+/);
    var rows = hits.map(function (h) { h = h.trim().replace(/,$/, ""); var pc = /%/.test(h), x = num(h), dp = (h.split(".")[1] || "").replace(/\D/g, "").length, tol = 0.5 * Math.pow(10, -dp) + 1e-9, m = src.filter(function (s) { return !!s[2] === pc && Math.abs(s[0] - x) <= tol; }); var sn = sents.filter(function (s) { return s.indexOf(h) > -1; })[0] || ""; m = desc(m, function (s) { return sn.toLowerCase().indexOf(s[1].split(",")[0].toLowerCase()) > -1 ? 1 : 0; }); if (!m.length) bad++; return [h, m.length ? m[0][1] : "No source found"]; });
    var why = sents.filter(function (s) { return /because|due to|driven by|thanks to|as a result|owing to/i.test(s); }), puff = v.t.match(/\b(strong|significant\w*|robust|solid|impressive|substantial\w*|healthy|remarkable)\b/gi) || [];
    return { h: bad ? many(bad, "number has", "numbers have") + " no source. Do not send this yet" : "All " + many(hits.length, "number") + " can be traced", t: [T("Each number", ["In the text", "Where it comes from"], rows)], f: why.map(function (s) { return "This gives a cause that the table cannot prove: \u201c" + s.trim() + "\u201d"; }).concat(puff.length ? ["Words that hide a number: " + join(puff.map(function (s) { return s.toLowerCase(); })) + "."] : []), q: why.length ? ["Who can confirm the cause, and from which document?"] : [], c: [["Every number has a source", !bad]] };
  });

  add("ai-task-ranker", "AI task ranker", "Ranks which finance tasks to give to AI first.", [
    g("t", "Tasks", ["Task", "Hours a month#", "Follows rules, 1 to 5#", "Harm if wrong, 1 to 5#", "Easy to check? (yes/no)"], [["Match bank lines", 14, 5, 2, "Yes"], ["Draft commentary", 10, 3, 3, "Yes"], ["Approve payments", 6, 4, 5, "No"], ["Code supplier bills", 22, 4, 2, "Yes"], ["Set credit limits", 4, 2, 5, "No"]])
  ], function (v) {
    var x = desc(v.t.map(function (r) { var e = yes(r[4]), s = r[1] * r[2] / 5 * (6 - r[3]) / 5 * (e ? 1 : 0.4); return [r[0], r[1], s, r[3] >= 5 ? "Keep with people" : r[3] >= 4 || !e ? "AI drafts, two people check" : "AI drafts, one person signs"]; }), function (r) { return r[2]; }), go = x.filter(function (r) { return !/^Keep/.test(r[3]); }); 
    return { h: go.length ? "Start with \u201c" + go[0][0] + "\u201d" : "Keep all of these with people for now", t: [T("Order", ["Task", "Hours a month", "Score", "How to do it"], x.map(function (r) { return [r[0], F(r[1]), F(r[2], 1), r[3]]; }))], f: ["The score rewards hours and clear rules, and takes points away for harm and for work that is hard to check.", "Test the first one on three months you have already closed."], q: ["Who owns the result of the first task?"] };
  });

  add("ai-saving", "AI saving agent", "Counts what an AI tool really saves after checking time.", [
    n("h", "Hours the task takes a month", 40), n("s", "Share AI can draft, %", 70, { max: 100 }), n("c", "Checking time, % of the drafted hours", 30), n("w", "Cost of one hour", 45), n("t", "Tool cost a month", 200), n("set", "Hours to set it up", 30)
  ], function (v) {
    var g2 = v.h * v.s / 100, ck = g2 * v.c / 100, net = g2 - ck, m = net * v.w - v.t, setc = v.set * v.w;
    return { h: m > 0 ? "It saves " + F(net, 1) + " hours and " + F(m) + " a month" : "It costs " + F(-m) + " a month more than it saves", t: [T("Per month", ["Step", "Hours", "Money"], [["Work AI drafts", F(g2, 1), F(g2 * v.w)], ["Time to check it", F(-ck, 1), F(-ck * v.w)], ["Tool", "", F(-v.t)], ["Real saving", F(net, 1), F(m)]])], f: [m > 0 ? "Set-up pays back in " + F(setc / m, 1) + " months." : "Set-up would never pay back.", g2 > 0 && v.w > 0 ? "The saving disappears if checking takes more than " + P(Math.max(0, 1 - v.t / (g2 * v.w)), 0) + " of the drafted hours." : ""].filter(Boolean), q: ["What will people do with the hours? A saving counts only if you use it."] };
  });

  add("ai-policy-writer", "AI policy writer", "Drafts a one-page AI policy for your finance team.", [
    w("co", "Company", "Our company"), w("ok", "Tools people may use", "The tools on our approved list"), o("data", "Data that may go into AI tools", ["Public information only", "Internal data with names removed", "Any data, in approved tools only"], "Internal data with names removed"), o("sign", "Who approves AI work before it leaves finance", ["The preparer's manager", "The finance lead", "Two people"], "The finance lead"), w("own", "Who owns this policy", "The finance lead")
  ], function (v) {
    return { h: "A one-page policy your team can follow", d: "Using AI in finance at " + v.co + "\n\n1. Tools. Use only: " + v.ok + ". Ask before you try a new one.\n2. Data. Allowed: " + v.data.toLowerCase() + ". Never enter passwords, bank details, salaries by name or customer identity numbers.\n3. Sources. Every number in AI work must point to a report, a ledger line or a file.\n4. Sums. Use a spreadsheet or the accounting system for totals. Do not rely on AI arithmetic.\n5. Approval. " + v.sign + (v.sign === "Two people" ? " approve" : " approves") + " AI work before it leaves finance. The person who signs is responsible for it.\n6. Limits. AI does not send, pay, post or approve anything.\n7. Mistakes. Report them the same day. We fix the process, not the person.\n8. Records. Keep the AI draft, the corrections and the name of the person who approved it.\n\nOwner: " + v.own + ". We review this page every six months.", f: v.data.indexOf("Any") === 0 ? ["You chose the widest data rule. Check each tool's contract for how it stores data and whether it trains on it."] : [], q: ["Do your customer contracts or local privacy law add limits? Ask your lawyer."] };
  });

  add("duty-checker", "Separation of duties checker", "Finds people who could make a mistake or a fraud and hide it.", [
    g("d", "Who does what", ["Person or role", "Adds suppliers", "Enters bills", "Approves payments", "Matches the bank"], [["Accountant", "Yes", "Yes", "No", "Yes"], ["Finance lead", "No", "No", "Yes", "No"], ["Office manager", "Yes", "No", "Yes", "No"]])
  ], function (v) {
    var P2 = [[1, 3, "High", "could create a supplier and pay it"], [2, 3, "High", "could enter a bill and approve it"], [3, 4, "High", "could make a payment and hide it"], [1, 2, "Medium", "could enter bills for a supplier they created"], [2, 4, "Medium", "could change a bill and match it"]], rows = [];
    v.d.forEach(function (r) { P2.forEach(function (p) { if (yes(r[p[0]]) && yes(r[p[1]])) rows.push([r[0], p[2], r[0] + " " + p[3]]); }); }); rows.sort(function (a, b) { return a[1] < b[1] ? -1 : a[1] > b[1] ? 1 : 0; }); var none = [["adds suppliers", 1], ["enters bills", 2], ["approves payments", 3], ["matches the bank", 4]].filter(function (x) { return !v.d.some(function (r) { return yes(r[x[1]]); }); });
    return { h: rows.length ? many(rows.length, "conflict") + " to fix" : "No one holds two duties that clash", t: rows.length ? [T("Conflicts", ["Who", "Level", "Why it matters"], rows)] : [], f: none.map(function (x) { return "Nobody " + x[0] + ". Someone should."; }).concat(rows.length ? ["In a small team, the owner can close the gap by reviewing the bank statement and new suppliers each month."] : []), q: ["Do your system permissions match this list? Check them, not only the job descriptions."] };
  }, "The owner");

  add("sample-picker", "Test sample picker", "Chooses which entries to test, starting with the largest.", [
    g("e", "Entries", ["Reference", "Amount#"], [["P-101", 42000], ["P-102", 1200], ["P-103", 8600], ["P-104", 310], ["P-105", 15400], ["P-106", 2750], ["P-107", 990], ["P-108", 5200], ["P-109", 730], ["P-110", 3100]]), n("big", "Test everything above", 10000), n("k", "Extra entries to pick", 3, { min: 0, step: 1 }), n("seed", "Pick number (change it for a new pick)", 1, { min: 0, step: 1 })
  ], function (v) {
    var a = v.e.filter(function (r) { return Math.abs(r[1]) > v.big; }), rest = v.e.filter(function (r) { return Math.abs(r[1]) <= v.big; }), s = v.seed * 7919 + 17, rnd = function () { s = (s * 16807) % 2147483647; return s / 2147483647; }, pick = []; rnd(); while (rest.length && pick.length < v.k) pick.push(rest.splice(Math.floor(rnd() * rest.length), 1)[0]); var all = a.concat(pick), t = sum(v.e, function (r) { return Math.abs(r[1]); }), c = sum(all, function (r) { return Math.abs(r[1]); }); need(t > 0, "Enter some amounts first.");
    return { h: "Test " + many(all.length, "entry", "entries") + " covering " + P(c / t, 0) + " of the value", t: [T("Sample", ["Reference", "Amount", "Reason"], a.map(function (r) { return [r[0], F(r[1], 2), "Above your limit"]; }).concat(pick.map(function (r) { return [r[0], F(r[1], 2), "Random pick"]; })))], f: ["The same pick number always gives the same sample, so someone else can repeat your work."], q: ["For each one: is there a document, was it approved, and is it in the right month?"] };
  }, "The reviewer");

  /* =============== Students and careers =============== */
  group("learn", "Students and careers", "Practise with real methods and see the working each time.", "You, or your teacher");

  add("ratio-explainer", "Ratio explainer", "Calculates the main ratios and says what each one means.", [
    n("rev", "Sales", 5450, { min: 1 }), n("cos", "Cost of sales", 3434), n("oh", "Overheads", 1640), n("int", "Interest", 60), n("ca", "Current assets", 1510), n("inv", "Stock, inside current assets", 470), n("cl", "Current liabilities", 980, { min: 1 }), n("ta", "Total assets", 3200, { min: 1 }), n("eq", "Owners' equity", 1400, { min: 1 })
  ], function (v) {
    var gp = v.rev - v.cos, op = gp - v.oh, pbt = op - v.int, r = [["Gross margin", P(gp / v.rev), "Left from each 100 of sales after making the product"], ["Operating margin", P(op / v.rev), "Left after running the business"], ["Current ratio", F(v.ca / v.cl, 2), "Short-term assets for each 1 owed soon"], ["Quick ratio", F((v.ca - v.inv) / v.cl, 2), "The same, without stock"], ["Interest cover", v.int ? X(op / v.int) : "No interest", "How many times profit pays the interest"], ["Return on equity before tax", P(pbt / v.eq), "Profit for each 100 the owners have in the business"], ["Assets to equity", X(v.ta / v.eq), "How much is funded by others"]];
    return { h: "Seven ratios, from a gross margin of " + r[0][1] + " to a current ratio of " + r[2][1], t: [T("Ratios", ["Ratio", "Result", "What it tells you"], r)], f: [(v.ca - v.inv) / v.cl < 1 ? "Without selling stock, the company could not pay everything due soon." : "The company can pay what is due soon without selling stock.", "One year says little. Compare with last year and with a similar company."], q: ["Your turn: if stock doubled and nothing else changed, which two of these ratios would not move?"] };
  });

  add("journal-coach", "Journal entry coach", "Shows the debit and credit for common transactions, and why.", [
    o("e", "Transaction", ["Sell on credit", "Customer pays an invoice", "Buy stock on credit", "Pay a supplier", "Pay rent for this month", "Pay insurance for a year ahead", "Buy equipment with cash", "Record depreciation", "Receive a bank loan", "Owner puts in cash", "Customer pays in advance", "Write off a bad debt"]), n("a", "Amount", 2500)
  ], function (v) {
    var M = { "Sell on credit": ["Customers (asset)", "Sales (income)", "Customers owe you more, and you earned income. Cash has not moved.", "up", "none"], "Customer pays an invoice": ["Bank (asset)", "Customers (asset)", "One asset turns into another. You counted the income when you made the sale.", "none", "up"], "Buy stock on credit": ["Stock (asset)", "Suppliers (liability)", "You own more and owe more. It becomes a cost only when you sell it.", "none", "none"], "Pay a supplier": ["Suppliers (liability)", "Bank (asset)", "You owe less and have less cash. Profit does not change.", "none", "down"], "Pay rent for this month": ["Rent (expense)", "Bank (asset)", "You used the building this month, so it is a cost now.", "down", "down"], "Pay insurance for a year ahead": ["Prepayments (asset)", "Bank (asset)", "You have paid but not used it. Move one month to expenses each month.", "none", "down"], "Buy equipment with cash": ["Equipment (asset)", "Bank (asset)", "It will help for years, so the cost spreads through depreciation.", "none", "down"], "Record depreciation": ["Depreciation (expense)", "Accumulated depreciation (reduces the asset)", "Part of the asset is used up. No cash moves.", "down", "none"], "Receive a bank loan": ["Bank (asset)", "Loan (liability)", "Borrowed money is not income.", "none", "up"], "Owner puts in cash": ["Bank (asset)", "Capital (equity)", "The owner invests. It is not income.", "none", "up"], "Customer pays in advance": ["Bank (asset)", "Deferred income (liability)", "You owe the work. It becomes income when you deliver.", "none", "up"], "Write off a bad debt": ["Bad debt (expense)", "Customers (asset)", "The money will not come, so the asset goes. If you already booked an allowance, use that instead.", "down", "none"] }, m = M[v.e], W = { up: "Goes up", down: "Goes down", none: "No change" };
    return { h: "Debit " + m[0] + ", credit " + m[1], t: [T("The entry", ["Account", "Debit", "Credit"], [[m[0], F(v.a, 2), ""], [m[1], "", F(v.a, 2)]]), T("The effect", ["On", "Effect"], [["Profit now", W[m[3]]], ["Cash now", W[m[4]]]])], f: [m[2]], q: ["Cover the table, pick another transaction and say the entry aloud before you run it."] };
  });

  add("statement-linker", "Three statements linker", "Shows how one event moves through all three financial statements.", [
    o("e", "Event", ["Depreciation rises", "A sale on credit", "Stock bought with cash", "A new loan", "Equipment bought with cash", "Customers pay what they owe"]), n("a", "Amount", 100), n("t", "Tax rate, %", 20, { max: 100 }), n("m", "Cost of the goods sold, % of the sale", 60, { max: 100 })
  ], function (v) {
    var a = v.a, x = v.t / 100, inc = [], cf = [], bs = [], np = 0, cash = 0, A = 0, L = 0, E = 0;
    if (v.e === "Depreciation rises") { np = -a * (1 - x); cash = a * x; inc = [["Depreciation", -a], ["Tax", a * x], ["Net profit", np]]; cf = [["Net profit", np], ["Add back depreciation", a], ["Cash", cash]]; bs = [["Cash", cash], ["Equipment", -a], ["Retained profit", np]]; A = cash - a; E = np; }
    else if (v.e === "A sale on credit") { var c = a * v.m / 100, pb = a - c; np = pb * (1 - x); cash = -pb * x; inc = [["Sales", a], ["Cost of sales", -c], ["Tax", -pb * x], ["Net profit", np]]; cf = [["Net profit", np], ["More owed by customers", -a], ["Less stock", c], ["Cash", cash]]; bs = [["Cash", cash], ["Customers", a], ["Stock", -c], ["Retained profit", np]]; A = cash + a - c; E = np; }
    else if (v.e === "Stock bought with cash") { cash = -a; cf = [["More stock", -a], ["Cash", -a]]; bs = [["Cash", -a], ["Stock", a]]; }
    else if (v.e === "A new loan") { cash = a; cf = [["Loan received", a], ["Cash", a]]; bs = [["Cash", a], ["Loan", a]]; A = a; L = a; }
    else if (v.e === "Equipment bought with cash") { cash = -a; cf = [["Equipment bought", -a], ["Cash", -a]]; bs = [["Cash", -a], ["Equipment", a]]; }
    else { cash = a; cf = [["Less owed by customers", a], ["Cash", a]]; bs = [["Cash", a], ["Customers", -a]]; }
    var f = function (l) { return l.map(function (r) { return [r[0], S(r[1], 1)]; }); };
    return { h: "Profit " + S(np, 1) + ", cash " + S(cash, 1), t: [T("Income statement", ["Line", "Change"], inc.length ? f(inc) : [["No line changes", "0.0"]]), T("Cash flow statement", ["Line", "Change"], f(cf)), T("Balance sheet", ["Line", "Change"], f(bs))], f: ["I assume tax is paid at once, so you can see the full effect."], c: [["Assets equal liabilities plus equity", same(A, L + E)]], q: ["Interviewers often ask this. Can you explain it in under a minute without the tables?"] };
  });

  add("cash-flow-builder", "Cash flow builder", "Turns profit into cash flow, the indirect way.", [
    n("np", "Net profit", 252, neg), n("dep", "Depreciation", 90), n("ar", "Customers owe more by", 180, neg), n("st", "Stock rose by", 70, neg), n("ap", "You owe suppliers more by", 40, neg), n("cx", "Equipment bought", 120), n("ln", "Loans received less repaid", 60, neg), n("dv", "Paid to owners", 30), n("op", "Opening cash", 210, neg)
  ], function (v) {
    var o2 = v.np + v.dep - v.ar - v.st + v.ap, i = -v.cx, f = v.ln - v.dv, t = o2 + i + f;
    return { h: "Profit of " + F(v.np) + " became a cash change of " + S(t), t: [T("Cash flow", ["Line", "Amount"], [["Net profit", F(v.np)], ["Depreciation", S(v.dep)], ["Customers owe more", S(-v.ar)], ["More stock", S(-v.st)], ["Owed to suppliers", S(v.ap)], ["From operations", F(o2)], ["From investing", F(i)], ["From financing", F(f)], ["Change in cash", S(t)], ["Closing cash", F(v.op + t)]])], f: [v.np > 0 ? "Each 1.00 of profit became " + F(o2 / v.np, 2) + " of operating cash." : "The company made no profit, so look at operating cash alone.", v.ar + v.st > v.ap ? "Customers and stock absorbed " + F(v.ar + v.st - v.ap) + "." : "Customers, stock and suppliers together released cash."], q: ["Why do we add depreciation back? Say it in one sentence."] };
  });

  add("time-value", "Time value tutor", "Shows what money today is worth later, and the other way round.", [
    o("k", "What do you want to find?", ["Value in the future", "Value today"]), n("a", "Amount", 10000), n("r", "Rate, % a year", 8), n("y", "Years", 5, { min: 1, max: 60, step: 1 }), n("m", "Times interest is added a year", 1, { min: 1, max: 365, step: 1 })
  ], function (v) {
    var k = Math.pow(1 + v.r / 100 / v.m, v.m * v.y), fu = v.k === "Value in the future", x = fu ? v.a * k : v.a / k, rows = [], step = Math.max(1, Math.ceil(v.y / 12)); for (var i = 0; i <= v.y; i += step) { var q = Math.pow(1 + v.r / 100 / v.m, v.m * i); rows.push(["Year " + i, F(fu ? v.a * q : x * q, 2)]); }
    return { h: fu ? F(v.a, 2) + " grows to " + F(x, 2) : F(v.a, 2) + " in " + many(v.y, "year") + " is worth " + F(x, 2) + " today", t: [T("Working", ["Step", "Value"], [["Rate each time", P(v.r / 100 / v.m, 3)], ["Number of times", F(v.m * v.y)], ["Growth factor", F(k, 4)], [fu ? "Amount times factor" : "Amount divided by factor", F(x, 2)]]), T("Year by year", ["Year", "Value"], rows)], f: ["Simple interest would give " + F(v.a * v.r / 100 * v.y, 2) + " on the same amount. The rest is interest on interest."], q: ["Halve the years. Does the interest halve? Test it."] };
  });

  add("practice-maker", "Practice question maker", "Makes a new question each time and checks your answer.", [
    o("t", "Topic", ["Break even", "Margin", "Markup to price", "Days to collect", "Contribution after a discount", "Straight-line depreciation"]), n("q", "Question number", 1, whole), n("ans", "Your answer (leave empty to see the question)", "", { opt: true, min: null })
  ], function (v) {
    var s = v.q * 48271 + 11, R = function (a, b, st) { s = (s * 16807) % 2147483647; return a + Math.floor(s / 2147483647 * ((b - a) / st + 1)) * st; }; R(0, 1, 1); var Q, A, W, u = "";
    if (v.t === "Break even") { var c = R(10, 60, 5), d = R(10, 40, 5), k = R(200, 900, 50); Q = "Fixed costs are " + F(k * d) + ". The price is " + (c + d) + " and the variable cost is " + c + ". How many units break even?"; A = k; W = "Each unit leaves " + (c + d) + " \u2212 " + c + " = " + d + ". Then " + F(k * d) + " \u00f7 " + d + " = " + F(k) + "."; }
    else if (v.t === "Margin") { var p = R(80, 400, 20), m = R(15, 60, 5); Q = "You sell for " + p + " and the cost is " + F(p * (1 - m / 100), 2) + ". What is the margin, in %?"; A = m; W = "Profit is " + F(p * m / 100, 2) + ". Divide by the price, not the cost: " + m + "%."; }
    else if (v.t === "Markup to price") { var c2 = R(40, 200, 10), g2 = R(20, 60, 5); Q = "The cost is " + c2 + " and you want a margin of " + g2 + "%. What is the price, to two decimals?"; A = Math.round(c2 / (1 - g2 / 100) * 100) / 100; W = c2 + " \u00f7 (1 \u2212 " + (g2 / 100) + ") = " + F(A, 2) + ". Adding " + g2 + "% to the cost gives a lower price and a lower margin."; }
    else if (v.t === "Days to collect") { var dy = R(20, 90, 5), day = R(2, 20, 1) * 100; Q = "Yearly credit sales are " + F(day * 365) + " and customers owe " + F(day * dy) + ". What are the days to collect?"; A = dy; W = F(day * dy) + " \u00f7 " + F(day * 365) + " \u00d7 365 = " + dy + "."; }
    else if (v.t === "Contribution after a discount") { var p3 = R(100, 300, 20), c3 = p3 / 2, d3 = R(5, 25, 5); Q = "The price is " + p3 + " and the variable cost is " + c3 + ". You give a " + d3 + "% discount. How much does each unit leave?"; A = p3 * (1 - d3 / 100) - c3; W = "The new price is " + F(p3 * (1 - d3 / 100), 2) + ". Less " + c3 + ", it leaves " + F(A, 2) + "."; }
    else { var y = R(3, 10, 1), an = R(4, 30, 2) * 1000, rs = R(2, 10, 1) * 1000; Q = "A machine costs " + F(an * y + rs) + ", lasts " + y + " years and will sell for " + F(rs) + " at the end. What is the yearly depreciation?"; A = an; W = "(" + F(an * y + rs) + " \u2212 " + F(rs) + ") \u00f7 " + y + " = " + F(an) + "."; }
    if (v.ans == null) return { h: "Question " + v.q, d: Q, f: ["Work it out on paper, type your answer and run the agent again."] };
    var ok = Math.abs(v.ans - A) < 0.011; return { h: ok ? "Correct" : "Not yet", d: Q, f: ok ? [W, "Change the question number for a new one."] : ["You wrote " + F(v.ans, 2) + ". Check which figure you divided by, then try again.", Math.abs(v.ans) > 0 && Math.abs(v.ans / A - 100) < 0.01 ? "Your answer is 100 times too large." : "", "Working: " + W].filter(Boolean) };
  });

  add("interview-coach", "Interview coach", "Asks a finance interview question and marks your answer.", [
    o("q", "Question", ["Tell me about a time you found an error", "How do you explain a variance to someone outside finance?", "How would you build a forecast for a new product?", "Describe a deadline you nearly missed", "Why do you want to work in finance?"]), tx("a", "Your answer, as you would say it", "In my internship I matched the bank to the ledger and found a payment of 4,680 recorded as 4,860. I checked the invoice, told my manager and suggested a daily check. The month closed one day earlier.")
  ], function (v) {
    var a = v.a.trim(), w2 = a.split(/\s+/).filter(Boolean).length; need(w2 > 4, "Write your answer first."); var T2 = [["Long enough to be specific, short enough to say", w2 >= 40 && w2 <= 220, w2 < 40 ? "Add detail. You have " + w2 + " words, aim for 40 to 220." : "Cut it. You have " + w2 + " words, aim for 40 to 220."], ["Contains a number", /\d/.test(a), "Add a size, a time or an amount."], ["Says what you did, not only the team", /\bI\b/.test(a) && (a.match(/\bI\b/g) || []).length >= (a.match(/\bwe\b/gi) || []).length, "Use \u201cI\u201d for your own part."], ["Shows a result", /result|closed|saved|reduced|increased|improved|earlier|faster|fixed|avoided|learn|now|so that|led to/i.test(a), "End with what changed."], ["Gives a real example", /when|in my|at my|last|during|for example|internship|project|university|course|job/i.test(a), "Name the place and the moment."], ["Avoids empty words", !/hard.?working|team player|perfectionist|passionate|think outside/i.test(a), "Replace the general claim with an example."]], s = T2.filter(function (x) { return x[1]; }).length;
    var fu = { "Tell me about a time you found an error": "How did the error happen, and what stops it now?", "How do you explain a variance to someone outside finance?": "Explain gross margin to me as if I run a bakery.", "How would you build a forecast for a new product?": "Your forecast was 40% too high. What do you do next?", "Describe a deadline you nearly missed": "What would you do differently from the first day?", "Why do you want to work in finance?": "What did you read about our company this week?" };
    return { h: s + " of 6 checks passed", t: [T("How it reads", ["Check", "Result", "What to do"], T2.map(function (x) { return [x[0], x[1] ? "Yes" : "Not yet", x[1] ? "Keep it" : x[2]]; }))], f: ["I check the shape of the answer. I cannot judge whether it is true or whether you sound natural. Ask a friend for that."], q: ["Expect this next: " + fu[v.q]] };
  });

  add("cv-bullet", "CV line builder", "Turns a task into a CV line with proof.", [
    w("v", "What you did, starting with a verb", "Rebuilt"), w("w", "What you worked on", "the weekly cash report"), w("how", "How", "in Excel with one input sheet"), n("b", "Before", 6), n("a", "After", 2), w("u", "Unit", "hours a week")
  ], function (v) {
    var weak = /^(helped|assisted|responsible|worked|did|was|involved)/i.test(v.v.trim()), d = v.b - v.a, pc = v.b ? Math.abs(d) / v.b : NaN, vb = v.v.trim().charAt(0).toUpperCase() + v.v.trim().slice(1), ch = (d > 0 ? "cutting it from " : "raising it from ") + F(v.b) + " to " + F(v.a) + " " + v.u;
    return { h: d ? "Your proof is a " + P(pc, 0) + " change" : "You need a before and an after", d: vb + " " + v.w + " " + v.how + (d ? ", " + ch : "") + ".\n\nShorter: " + vb + " " + v.w + (d ? " (" + F(v.b) + " to " + F(v.a) + " " + v.u + ")" : "") + ".", f: (weak ? ["\u201c" + v.v + "\u201d hides your part. Try built, found, fixed, checked, explained or automated."] : []).concat(["Use it only if you can explain how you measured both numbers."]), q: ["What would your manager say if someone asked them about this line?"] };
  });

  add("study-planner", "Study planner", "Builds a week-by-week plan around your weakest topics.", [
    g("t", "Topics", ["Topic", "How well you know it, 1 to 5#", "Weight in the exam, %#"], [["Financial statements", 4, 30], ["Costing and pricing", 2, 25], ["Budgeting", 3, 20], ["Investment decisions", 1, 25]]), n("w", "Weeks until the exam", 6, { min: 2, max: 52, step: 1 }), n("h", "Hours a week", 8)
  ], function (v) {
    var x = desc(v.t.map(function (r) { return [r[0], (6 - Math.min(5, Math.max(1, r[1]))) * r[2]]; }), function (r) { return r[1]; }), s = sum(x, 1); need(s > 0, "Give the topics a weight."); var tot = v.w * v.h, st = tot * 0.75, plan = x.map(function (r) { return [r[0], r[1] / s * st]; }), q = plan.map(function (r) { return r.slice(); }), rows = [];
    for (var i = 1; i <= v.w; i++) { var left = st / v.w, parts = []; while (left > 0.01 && q.length) { var u = Math.min(left, q[0][1]); parts.push(q[0][0] + " " + F(u, 1) + "h"); q[0][1] -= u; left -= u; if (q[0][1] < 0.01) q.shift(); } rows.push(["Week " + i, parts.join(", "), F(v.h * 0.25, 1) + "h " + (i > v.w - 2 ? "timed past papers" : "questions on earlier topics")]); }
    return { h: "Start with " + x[0][0].toLowerCase() + ". It gets " + F(plan[0][1], 1) + " of your " + F(tot) + " hours", t: [T("Weekly plan", ["Week", "New work", "Practice"], rows)], f: ["A topic gets more time when it counts for more and when you know it less.", "One hour in four goes to practice, because reading alone feels like learning and often is not."], q: ["Which day will you lose to something else? Plan for it."] };
  });

  add("finance-translator", "Plain words agent", "Replaces finance jargon with words anyone can follow.", [
    tx("t", "Text to rewrite", "EBITDA declined due to adverse gross margin mix, partially offset by opex savings. Working capital headwinds impacted free cash flow YoY, and DSO increased to 52.")
  ], function (v) {
    var D = [["EBITDA", "profit before interest, tax and depreciation"], ["adverse", "worse"], ["favou?rable", "better"], ["gross margin", "the share of sales left after direct costs"], ["partially offset by", "partly balanced by"], ["opex", "running cost"], ["capex", "spending on equipment"], ["working capital", "cash tied up in customers and stock"], ["headwinds", "problems"], ["tailwinds", "help"], ["impacted", "reduced or changed"], ["free cash flow", "cash left after running and investing in the business"], ["YoY", "compared with last year"], ["MoM", "compared with last month"], ["QoQ", "compared with last quarter"], ["DSO", "days customers take to pay"], ["accruals?", "costs used but not billed yet"], ["prepayments?", "costs paid in advance"], ["liquidity", "cash you can use now"], ["leverage", "level of debt"], ["utili[sz]e", "use"], ["due to", "because of"], ["revenue", "sales"], ["COGS", "direct costs"], ["variance", "difference from plan"], ["top.?line", "sales"], ["bottom.?line", "profit"], ["ARR", "yearly subscription income"], ["NRR", "income kept from existing customers"], ["runway", "months the cash will last"], ["churn", "customers who leave"], ["solvency", "ability to pay all debts"], ["amorti[sz]ation", "spreading a cost over years"]], hit = [], out = v.t;
    D.forEach(function (d, i) { out = out.replace(new RegExp("\\b" + d[0] + "\\b", "gi"), function (m) { hit.push([m, d[1]]); return "\u0001" + i + "\u0002"; }); }); out = out.replace(/\u0001(\d+)\u0002/g, function (m, i) { return D[i][1]; }).replace(/(^|[.!?]\s+)([a-z])/g, function (m, a, b) { return a + b.toUpperCase(); });
    var nums = function (s) { return (s.match(/\d[\d,.]*\d|\d/g) || []).join("|"); }, long = out.split(/[.!?]+\s/).filter(function (s) { return s.split(/\s+/).length > 22; }).length;
    return { h: hit.length ? many(hit.length, "term") + " replaced" : "I found no jargon that I know", t: hit.length ? [T("Changes", ["Before", "After"], hit)] : [], d: out, f: ["I swap terms one by one, so read the grammar before you use it."].concat(long ? [many(long, "sentence is", "sentences are") + " longer than 22 words. Split " + (long === 1 ? "it" : "them") + "."] : []), c: [["Every number is unchanged", nums(v.t) === nums(out)]] };
  }, "The writer");

  window.MNV_AGENTS = { list: list, teams: teams, num: num };
})();
