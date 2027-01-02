// Board pack maker, part 2: the table, the Excel file and the buttons. The pages are made in pack/engine.js.
// Everything happens in the visitor's browser. Figures, comments and the logo are never sent anywhere. They stay in this tab only.
(function () {
  "use strict";
  var $ = function (i) { return document.getElementById(i); }, root = $("bpm"); if (!root) return;
  var file = function (k) { return document.querySelector('link[data-pack="' + k + '"]').href; }, KEY = "mnv-board-pack";
  var D, MAP, SAMPLE, state, logo = null, tab = "set", res, old = [], past = [], buffers = {}, timer, moreP = 0, moreO = 0;
  var copy = function (o) { return JSON.parse(JSON.stringify(o)); }, esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var get = function (p) { return p.split(".").reduce(function (o, k) { return o[k]; }, state); }, put = function (o, p, v) { var k = p.split("."), e = k.pop(); k.reduce(function (a, b) { return a[b]; }, o)[e] = v; };
  var isText = function (p) { return /^(co|cur|year|prod\.|ovh\.|risk\.|dec\.|acts\.|com\.)/.test(p) || /^kpi\.\d\.[015]$/.test(p); };
  var MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" "), mon = function (m) { return MON[((state.first || 1) - 1 + m) % 12]; };

  /* ---------- numbers ---------- */
  // reads 1,234.5 and (1,234) and −5 and 12%. Returns null when empty and undefined when it isn't a number
  function read(s) {
    s = String(s).replace(/[\s\u00a0\u202f']/g, ""); if (!s || s === "-" || s === "–") return null; var neg = /^\(.*\)$/.test(s); s = s.replace(/^\(|\)$/g, "").replace(/[−–]/g, "-").replace(/^(-?)[^\d.,-]{1,3}/, "$1").replace(/%$/, "");
    if (/^-?\d{1,3}(,\d{2,3})+(\.\d+)?$/.test(s)) s = s.replace(/,/g, ""); else if (/^-?\d{1,3}(\.\d{3}){2,}(,\d+)?$/.test(s) || /^-?\d{1,3}(\.\d{3})+,\d+$/.test(s)) s = s.replace(/\./g, "").replace(",", "."); else if (/^-?\d+,\d{1,2}$/.test(s)) s = s.replace(",", ".");
    if (!/^-?(\d+\.?\d*|\.\d+)$/.test(s)) return undefined; var v = Number(s); return Math.abs(v) < 1e13 ? (neg ? -v : v) : undefined;
  }
  var show = function (v) { return v === null || v === undefined ? "" : typeof v === "number" ? (v < 0 ? "-" : "") + Math.abs(v).toLocaleString("en-US", { maximumFractionDigits: 2 }) : String(v); };
  function blank() { var b = copy(SAMPLE), w = function (o) { Object.keys(o).forEach(function (k) { if (o[k] && typeof o[k] === "object") w(o[k]); else o[k] = null; }); }; w(b); Object.keys(MAP).forEach(function (p) { if (isText(p)) put(b, p, ""); }); b.first = 1; b.n = 1; b.tol = 3; b.cur = ""; return b; }

  /* ---------- the table ---------- */
  var cell = function (p, lab, extra) { var v = get(p); return '<input data-p="' + p + '" value="' + esc(show(v)) + '" aria-label="' + esc(lab) + '"' + (isText(p) ? ' maxlength="' + (p.slice(0, 4) === "com." ? 400 : 200) + '"' : ' inputmode="decimal"') + ' autocomplete="off"' + (extra || "") + ">"; };
  var pick = function (p, opts, lab) { var v = get(p); return '<select data-p="' + p + '" aria-label="' + esc(lab) + '">' + [""].concat(opts).map(function (o) { return "<option" + (String(v).toLowerCase() === o.toLowerCase() ? " selected" : "") + ">" + o + "</option>"; }).join("") + "</select>"; };
  var lineOn = function (i, kind) { return state[kind][i].trim() || ["act", "bud", "ly"].some(function (s) { return (kind === "prod" ? ["u", "r", "c"] : ["o"]).some(function (k) { return state[s][k][i].some(function (v) { return v; }); }); }); };
  var lines = function (kind) { var a = state[kind].map(function (_, i) { return i; }).filter(function (i) { return lineOn(i, kind); }); return a.length ? a : [0]; }, nm = function (kind, i) { return state[kind][i].trim() || (kind === "prod" ? "Product line " : "Overhead ") + (i + 1); };
  var tot = {};   // the running totals under the numbers
  function months(key, lead) { var h = "<thead><tr><th scope='col'>" + (state.cur ? esc(state.cur) : "") + "</th>" + (lead ? "<th scope='col'>Opening</th>" : ""); for (var m = 0; m < 12; m++) h += '<th scope="col"' + (key === "act" && m >= state.n ? ' class="fc" title="Forecast"' : "") + ">" + mon(m) + "</th>"; return h + (lead ? "" : "<th scope='col'>Year</th>") + "</tr></thead>"; }
  function row(path, name, from, to, sum) { var h = "<tr><th scope='row'>" + esc(name) + "</th>"; for (var m = from; m < to; m++) h += "<td>" + cell(path + "." + m, name + ", " + (from === 0 && to === 13 ? m ? mon(m - 1) : "opening" : mon(to === 13 ? m - 1 : m))) + "</td>"; return h + (sum ? '<td class="tt" data-t="' + path + '"></td>' : "") + "</tr>"; }
  function totrow(key, name, span) { var h = '<tr class="tot"><th scope="row">' + name + "</th>"; for (var m = 0; m < span; m++) h += '<td class="tt" data-t="' + key + "." + m + '"></td>'; return h + "</tr>"; }
  var sec = function (t, n, extra) { return '<tr class="sec"><th scope="rowgroup" colspan="' + n + '">' + t + (extra || "") + "</th></tr>"; }, add = function (k) { return state[k].some(function (_, i) { return !lineOn(i, k); }) ? ' <button type="button" class="lnk" data-go="set">Add or rename lines</button>' : ' <button type="button" class="lnk" data-go="set">Rename lines</button>'; };
  var listT = function (key, heads, picks, n, wide) { return '<div class="scroll"><table class="gl' + (wide ? " wide" : "") + '"><thead><tr>' + heads.map(function (h) { return '<th scope="col">' + h + "</th>"; }).join("") + "</tr></thead><tbody>" + state[key].slice(0, n).map(function (_, i) { return "<tr>" + heads.map(function (h, j) { var p = key + "." + i + "." + j; return "<td>" + (picks[j] ? pick(p, picks[j], h + " " + (i + 1)) : cell(p, h + " " + (i + 1))) + "</td>"; }).join("") + "</tr>"; }).join("") + "</tbody></table></div>"; };
  var VIEWS = {
    set: function () {
      var q = function (p, l, n, sel) { return "<label>" + l + (sel || cell(p, l)) + (n ? "<small>" + n + "</small>" : "") + "</label>"; }, opt = function (p, f) { var h = '<select data-p="' + p + '" data-num>'; for (var i = 1; i <= 12; i++) h += '<option value="' + i + '"' + (state[p] === i ? " selected" : "") + ">" + f(i) + "</option>"; return h + "</select>"; };
      return '<div class="set">' + q("co", "Company name") + q("cur", "Currency and unit", "For example: US$ thousands") + q("year", "Financial year") + q("first", "Year starts in", "", opt("first", function (i) { return MON[i - 1]; })) + q("n", "Last month with actual results", "Later months are your forecast", opt("n", function (i) { return mon(i - 1); })) + q("minc", "Minimum cash", "Optional") + q("lev", "Net debt to EBITDA, at most", "Optional. Your bank limit") + q("tol", "Show “Watch” up to this % from budget", "A larger gap is “Off track”") +
        '</div><div class="set two"><fieldset><legend>Products or services</legend>' + state.prod.map(function (_, i) { return cell("prod." + i, "Product or service " + (i + 1), ' placeholder="Line ' + (i + 1) + '"'); }).join("") + "</fieldset><fieldset><legend>Overheads</legend>" + state.ovh.map(function (_, i) { return cell("ovh." + i, "Overhead " + (i + 1), ' placeholder="Line ' + (i + 1) + '"'); }).join("") + "</fieldset></div>";
    },
    act: function () { return pl("act"); }, bud: function () { return pl("bud"); }, ly: function () { return pl("ly"); },
    bal: function () {
      var r = function (k, n) { return row("bal." + k, n, 0, 13); }, b = function (k, n) { return row("bb." + k, n, 1, 13).replace("</th>", "</th><td></td>"); };
      return '<p class="hint">Optional. Type the balances from your accounts. They do not follow when you change profit, so update cash and equity too.</p><div class="scroll"><table class="gt">' + months("bal", 1) + "<tbody>" + sec("Actual, then forecast", 14) + r("fa", "Fixed and other assets") + r("inv", "Stock") + r("ar", "Owed by customers") + r("cash", "Cash") + r("ap", "Owed to suppliers") + r("oth", "Other amounts owed") + r("debt", "Bank loans") + r("eq", "Shareholders’ equity") + totrow("gap", "Check: must be zero", 13) + sec("Budget", 14) + b("inv", "Stock") + b("ar", "Owed by customers") + b("cash", "Cash") + b("ap", "Owed to suppliers") + b("debt", "Bank loans") + "</tbody></table></div>";
    },
    own: function () { return '<p class="hint">Up to six measures of your own, such as new customers or staff turnover. Use the year to date.</p>' + listT("kpi", ["Measure", "Unit, such as %", "Actual", "Budget", "Last year", "Better when"], { 5: ["Higher", "Lower"] }, 6); },
    board: function () { return "<h3>Decisions for the board</h3>" + listT("dec", ["Decision", "Why now", "What it brings", "Owner"], {}, 4, 1) + "<h3>Risks</h3>" + listT("risk", ["Risk", "How likely", "How much it hurts", "What we do about it", "Owner"], { 1: ["High", "Medium", "Low"], 2: ["High", "Medium", "Low"] }, 6, 1) + "<h3>Earlier actions</h3>" + listT("acts", ["Action", "Owner", "Due", "Status"], { 3: ["Done", "On track", "Late"] }, 8, 1); }
  };
  function pl(k) {
    var P = lines("prod"), O = lines("ovh"), b = function (t, key, kind, ids) { return sec(t, 14, add(kind)) + ids.map(function (i) { return row(k + "." + key + "." + i, nm(kind, i), 0, 12, 1); }).join(""); };
    return (k === "ly" ? '<p class="hint">Optional. It adds last year to the tables, growth, and EBITDA for the last 12 months.</p>' : k === "act" ? '<p class="hint">Months on gold are your forecast. Type costs as positive numbers.</p>' : "") + '<div class="scroll"><table class="gt">' + months(k) + "<tbody>" + b("Revenue", "r", "prod", P) + totrow(k + ".rev", "Total revenue", 13) + b("Cost of sales", "c", "prod", P) + totrow(k + ".gp", "Gross profit", 13) + b("Overheads", "o", "ovh", O) + totrow(k + ".eb", "EBITDA", 13) + sec("Below EBITDA", 14) + row(k + ".da", "Depreciation", 0, 12, 1) + row(k + ".int", "Interest", 0, 12, 1) + row(k + ".tax", "Tax", 0, 12, 1) + totrow(k + ".np", "Net profit", 13) + b("Units sold (optional, to split price from cost)", "u", "prod", P) + "</tbody></table></div>";
  }
  function totals() {
    var n0 = function (v) { return typeof v === "number" ? v : 0; }, S = function (a) { return a.reduce(function (t, v) { return t + n0(v); }, 0); }; tot = {};
    if (tab === "act" || tab === "bud" || tab === "ly") { var s = state[tab], y = { rev: 0, gp: 0, eb: 0, np: 0 }, c = function (k, m) { return s[k].reduce(function (t, r) { return t + n0(r[m]); }, 0); };
      for (var m = 0; m < 12; m++) { var r = c("r", m), g = r - c("c", m), e = g - c("o", m), q = { rev: r, gp: g, eb: e, np: e - n0(s.da[m]) - n0(s.int[m]) - n0(s.tax[m]) }; for (var k in q) { tot[tab + "." + k + "." + m] = q[k]; y[k] += q[k]; } } for (k in y) tot[tab + "." + k + ".12"] = y[k]; }
    var b = state.bal; if (tab === "bal") for (m = 0; m < 13; m++) tot["gap." + m] = n0(b.fa[m]) + n0(b.inv[m]) + n0(b.ar[m]) + n0(b.cash[m]) - n0(b.ap[m]) - n0(b.oth[m]) - n0(b.debt[m]) - n0(b.eq[m]);
    $("bp-grid").querySelectorAll("[data-t]").forEach(function (td) { var k = td.getAttribute("data-t"), v = k in tot ? tot[k] : S(get(k)); v = Math.round(v * 100) / 100; td.textContent = v.toLocaleString("en-US", { maximumFractionDigits: 2 }); td.classList.toggle("bad", k.slice(0, 4) === "gap." && Math.abs(v) > .5); });
  }
  function grid() {
    $("bp-grid").innerHTML = VIEWS[tab](); root.querySelectorAll("[role=tab]").forEach(function (b) { var on = b.getAttribute("data-tab") === tab; b.setAttribute("aria-selected", on); b.tabIndex = on ? 0 : -1; }); $("bp-grid").setAttribute("aria-labelledby", "tab-" + tab); totals();
  }

  /* ---------- the pack ---------- */
  function draw() {
    state.sample = state.co.trim() === SAMPLE.co; res = BoardPack.build(state, logo);
    var box = $("bp-pages"), ids = res.pages.map(function (p) { return p.id; }).join(), flash = old.length && box.getAttribute("data-ids") === ids, art = res.pages.map(BoardPack.svg);
    if (!flash) {
      box.innerHTML = res.pages.map(function (p, i) { return '<li id="bp-' + p.id + '"><div class="pg">' + art[i] + "</div>" + (p.com ? '<label><span>Your comment on “' + esc(p.name) + "”</span>" + '<textarea rows="2" maxlength="400" data-p="com.' + p.com + '" placeholder="Why did this happen? It appears on the page."></textarea></label>' : "") + "</li>"; }).join("");
      box.setAttribute("data-ids", ids); $("bp-jump").innerHTML = res.pages.map(function (p, i) { return '<option value="bp-' + p.id + '">' + (i + 1) + ". " + esc(p.name) + "</option>"; }).join("");
    } else art.forEach(function (a, i) { if (a === old[i]) return; var g = box.children[i].firstChild; g.innerHTML = a; g.classList.remove("hit"); void g.offsetWidth; g.classList.add("hit"); });
    box.querySelectorAll("textarea").forEach(function (t) { var v = get(t.getAttribute("data-p")); if (t !== document.activeElement && t.value !== v) t.value = v; });
    old = art; var bad = res.checks.filter(function (c) { return c.bad; }), tips = res.checks.filter(function (c) { return !c.bad; }), c = $("bp-check");
    c.className = "bp-check" + (bad.length ? " bad" : ""); $("bp-say").textContent = bad.length ? bad.length + (bad.length === 1 ? " thing to fix" : " things to fix") : tips.length ? "Ready. " + tips.length + (tips.length === 1 ? " tip" : " tips") + " to make it fuller" : "All checks passed";
    $("bp-list").innerHTML = bad.concat(tips).map(function (x) { return '<li><button type="button" class="lnk" data-go="' + x.sheet + '">' + esc(x.s) + "</button></li>"; }).join(""); $("bp-list").hidden = !res.checks.length; if (bad.length && !c.hasAttribute("data-seen")) { c.open = true; c.setAttribute("data-seen", ""); } if (!bad.length) c.removeAttribute("data-seen");
    $("bp-count").textContent = res.pages.length + " pages"; try { sessionStorage.setItem(KEY, JSON.stringify({ s: state, l: logo })); } catch (e) {}
  }
  var later = function () { clearTimeout(timer); timer = setTimeout(draw, 180); }, keep = function () { past.push(JSON.stringify(state)); if (past.length > 60) past.shift(); $("bp-undo").disabled = false; };
  function say(t, bad) { var m = $("bp-msg"); m.textContent = t; m.className = "bp-msg" + (bad ? " bad" : ""); m.hidden = !t; }
  function load(s, msg) { keep(); state = s; grid(); draw(); say(msg); }
  // true when the value went in
  function enter(p, text) { var v = isText(p) ? String(text).slice(0, p.slice(0, 4) === "com." ? 400 : 200) : read(text); if (v === undefined) { put(state, p, null); return false; } put(state, p, v); return true; }

  /* ---------- typing, arrows and pasting from Excel ---------- */
  var g = $("bp-grid");
  root.addEventListener("focusin", function (e) { var p = e.target.getAttribute && e.target.getAttribute("data-p"); if (!p) return; e.target.was = JSON.stringify(state); if (e.target.tagName === "INPUT" && !isText(p)) e.target.select(); });
  root.addEventListener("input", function (e) { var t = e.target, p = t.getAttribute("data-p"); if (!p || t.tagName === "SELECT") return; if (t.was) { past.push(t.was); if (past.length > 60) past.shift(); t.was = null; $("bp-undo").disabled = false; } var ok = enter(p, t.value); t.setAttribute("aria-invalid", !ok); t.title = ok ? "" : "This is not a number"; totals(); later(); });
  root.addEventListener("change", function (e) { var t = e.target, p = t.getAttribute("data-p"); if (!p) return; if (t.tagName === "SELECT") { keep(); put(state, p, t.hasAttribute("data-num") ? Number(t.value) : t.value); if (p === "first") grid(); draw(); return; } if (t.tagName === "INPUT" && !isText(p) && t.getAttribute("aria-invalid") !== "true") t.value = show(get(p)); });
  g.addEventListener("keydown", function (e) {
    var t = e.target; if (t.tagName !== "INPUT" || !/^(Enter|ArrowUp|ArrowDown|ArrowLeft|ArrowRight)$/.test(e.key) || e.isComposing) return; var td = t.closest("td"); if (!td) return;
    var all = t.selectionStart === 0 && t.selectionEnd === t.value.length, to = null;
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") { if (!all && !(t.selectionStart === t.selectionEnd && t.selectionStart === (e.key === "ArrowLeft" ? 0 : t.value.length))) return; for (var s = td; (s = e.key === "ArrowLeft" ? s.previousElementSibling : s.nextElementSibling) && !to;) to = s.querySelector("input,select"); }
    else { var up = e.key === "ArrowUp" || e.shiftKey, i = td.cellIndex; for (var r = td.parentNode; (r = up ? r.previousElementSibling : r.nextElementSibling) && !to;) to = r.cells[i] && r.cells[i].querySelector("input,select"); }
    if (to) { e.preventDefault(); to.focus(); to.scrollIntoView({ block: "nearest", inline: "nearest" }); } else if (e.key === "Enter") e.preventDefault();
  });
  g.addEventListener("paste", function (e) {
    var t = e.target, text = (e.clipboardData || window.clipboardData).getData("text"); if (t.tagName !== "INPUT" || !t.closest("td") || !/[\t\n]/.test(text.replace(/\r?\n$/, ""))) return; e.preventDefault(); keep();
    var rows = text.replace(/\r/g, "").replace(/\n$/, "").split("\n").map(function (r) { return r.split("\t"); }), td = t.closest("td"), ci = td.cellIndex, tr = td.parentNode, wrong = 0, n = 0, out = 0;
    rows.forEach(function (r) { while (tr && !tr.querySelector("[data-p]")) tr = tr.nextElementSibling; if (!tr) { out++; return; } r.forEach(function (v, j) { var c = tr.cells[ci + j], x = c && c.querySelector("[data-p]"); if (!x) { if (v.trim() && !(c && c.hasAttribute("data-t"))) out++; return; } if (enter(x.getAttribute("data-p"), v.trim())) n++; else wrong++; }); tr = tr.nextElementSibling; });
    var at = t.getAttribute("data-p"); grid(); draw(); var back = g.querySelector('[data-p="' + at + '"]'); if (back) back.focus(); say(n + " cells pasted." + (wrong ? " " + wrong + " were not numbers, so they are empty." : "") + (out ? " Some cells did not fit in the table." : ""), wrong || out);
  });
  root.addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return; var go = b.getAttribute("data-tab") || b.getAttribute("data-go");
    if (go) { tab = go; side("in"); grid(); if (b.hasAttribute("data-go")) { var f = root.querySelector('[data-tab="' + go + '"]'); f.focus(); f.scrollIntoView({ block: "nearest", inline: "nearest" }); } return; } if (b.hasAttribute("data-side")) side(b.getAttribute("data-side"));
  });
  root.querySelector("[role=tablist]").addEventListener("keydown", function (e) { if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return; var l = [].slice.call(this.children), i = (l.indexOf(document.activeElement) + (e.key === "ArrowRight" ? 1 : l.length - 1)) % l.length; l[i].click(); l[i].focus(); });
  function side(s) { root.setAttribute("data-show", s); root.querySelectorAll("[data-side]").forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-side") === s); }); }
  $("bp-jump").addEventListener("change", function () { var li = $(this.value), box = $("bp-pack"); side("out"); if (box.scrollHeight > box.clientHeight + 4) box.scrollTop += li.getBoundingClientRect().top - box.getBoundingClientRect().top - box.querySelector(".bp-bar").offsetHeight - 2; else li.scrollIntoView(); });
  $("bp-undo").addEventListener("click", function () { var s = past.pop(); this.disabled = !past.length; if (s) { state = JSON.parse(s); grid(); draw(); say("The last change is undone."); } });
  $("bp-empty").addEventListener("click", function () { tab = "set"; load(blank(), "The table is empty. Start with Setup, or upload your Excel file. Undo brings the numbers back."); });
  $("bp-sample").addEventListener("click", function () { load(copy(SAMPLE), "The sample company is back. Undo brings your numbers back."); });

  /* ---------- Excel out ---------- */
  var NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main", xml = function (u8) { return new DOMParser().parseFromString(fflate.strFromU8(u8), "application/xml"); }, kids = function (n, t) { return [].slice.call(n.getElementsByTagNameNS("*", t)); };
  function sheets(zip) {
    var rel = {}, out = {}, wbf = zip["xl/workbook.xml"], rf = zip["xl/_rels/workbook.xml.rels"]; if (!wbf || !rf) return null;
    kids(xml(rf), "Relationship").forEach(function (r) { var t = r.getAttribute("Target"); rel[r.getAttribute("Id")] = t[0] === "/" ? t.slice(1) : "xl/" + t.replace(/^\.\//, ""); });
    kids(xml(wbf), "sheet").forEach(function (s) { var id = s.getAttribute("r:id"); if (!id) [].forEach.call(s.attributes, function (a) { if (a.localName === "id") id = a.value; }); out[s.getAttribute("name")] = rel[id]; }); return out;
  }
  var colN = function (a) { return a.replace(/\d/g, "").split("").reduce(function (t, c) { return t * 26 + c.charCodeAt(0) - 64; }, 0); }, colL = function (n) { var s = ""; while (n) { s = String.fromCharCode(65 + (n - 1) % 26) + s; n = Math.floor((n - 1) / 26); } return s; };
  function area(a, b) { var o = [], r0 = +a.replace(/\D/g, ""), r1 = +b.replace(/\D/g, ""); for (var r = r0; r <= r1; r++) for (var c = colN(a); c <= colN(b); c++) o.push(colL(c) + r); return o; }
  function excel() {
    return fetch(file("template")).then(function (r) { return r.arrayBuffer(); }).then(function (buf) {
      var zip = fflate.unzipSync(new Uint8Array(buf)), at = sheets(zip), val = {}; Object.keys(at).forEach(function (s) { val[s] = {}; }); Object.keys(MAP).forEach(function (p) { val[MAP[p][0]][MAP[p][1]] = get(p); });
      var num = function (s, a) { var v = value(s, a); return typeof v === "number" ? v : 0; };
      function value(s, a) { if (a in val[s]) return val[s][a]; var f = (D.forms[s] || {})[a], v; if (!f) return null; var add = function (sh, x, y) { return area(x, y); };
        if (f[0] === "sum") v = area(f[1], f[2]).reduce(function (t, c) { return t + num(s, c); }, 0); else if (f[0] === "lin") v = f[1].reduce(function (t, x) { return t + x[0] * num(s, x[1]); }, 0); else if (f[0] === "ref") v = String(show(val.Setup[f[1]])); else if (f[0] === "mon") v = mon(f[1]);
        else if (f[0] === "abs") v = add(0, f[2], f[3]).reduce(function (t, c) { return t + Math.abs(num(f[1], c)); }, 0); else if (f[0] === "neg") { v = 0; for (var i = 2; i < f.length; i += 2) area(f[i], f[i + 1]).forEach(function (c) { if (num(f[1], c) < 0) v++; }); } else if (f[0] === "ok") v = Math.abs(num(s, f[1])) <= .5 ? "OK" : "Look";
        return val[s][a] = v; }
      Object.keys(at).forEach(function (s) {
        var want = {}; Object.keys(MAP).forEach(function (p) { if (MAP[p][0] === s) want[MAP[p][1]] = 1; }); Object.keys(D.forms[s] || {}).forEach(function (a) { want[a] = 2; }); if (!Object.keys(want).length) return; var doc = xml(zip[at[s]]);
        kids(doc, "c").forEach(function (c) { var a = c.getAttribute("r"), w = want[a]; if (!w) return; var v = value(s, a), keepF = kids(c, "f")[0]; while (c.firstChild) c.removeChild(c.firstChild); c.removeAttribute("t"); if (w === 2 && keepF) c.appendChild(keepF); if (v === null || v === undefined || (v === "" && w === 1)) return;
          if (typeof v === "number") { var n = doc.createElementNS(NS, "v"); n.textContent = String(Math.round(v * 1e8) / 1e8); c.appendChild(n); } else if (w === 2) { c.setAttribute("t", "str"); n = doc.createElementNS(NS, "v"); n.textContent = v; c.appendChild(n); } else { c.setAttribute("t", "inlineStr"); var is = doc.createElementNS(NS, "is"), t = doc.createElementNS(NS, "t"); t.textContent = v.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, ""); t.setAttribute("xml:space", "preserve"); is.appendChild(t); c.appendChild(is); } });
        zip[at[s]] = fflate.strToU8(new XMLSerializer().serializeToString(doc));
      });
      return new Blob([fflate.zipSync(zip, { level: 6 })], { type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" });
    });
  }

  /* ---------- Excel in ---------- */
  var HELP = " Download our Excel file, put your numbers in its yellow cells and upload that file.";
  function readExcel(buf) {
    var u = new Uint8Array(buf), total = 0; if (u[0] === 0xD0 && u[1] === 0xCF) throw new Error("This file has a password or is in the old .xls format. Save it as .xlsx without a password, then upload it again."); if (u[0] !== 0x50 || u[1] !== 0x4B) throw new Error("This is not an Excel file (.xlsx)." + HELP);
    var zip; try { zip = fflate.unzipSync(u, { filter: function (f) { total += f.originalSize; if (total > 6e7) throw new Error("big"); return /^xl\/(workbook\.xml|_rels\/|sharedStrings|styles|worksheets\/)/.test(f.name); } }); } catch (e) { throw new Error(e.message === "big" ? "This file is too large." + HELP : "We could not open this file. It may be damaged." + HELP); }
    var at = sheets(zip); if (!at) throw new Error("This is not an Excel file (.xlsx)." + HELP); var need = Object.keys(D.labels), gone = need.filter(function (s) { return !at[s] || !zip[at[s]]; });
    if (gone.length > 2) throw new Error("This file does not use our layout." + HELP); if (gone.length) throw new Error("The sheet “" + gone[0] + "” is missing from your file." + HELP);
    var key = Object.keys(zip).filter(function (f) { return /sharedStrings/i.test(f); })[0], str = key ? kids(xml(zip[key]), "si").map(function (si) { return kids(si, "t").filter(function (t) { return t.parentNode.localName !== "rPh"; }).map(function (t) { return t.textContent; }).join(""); }) : [], V = {}, errs = [];
    need.forEach(function (s) { V[s] = {}; kids(xml(zip[at[s]]), "c").forEach(function (c) { var t = c.getAttribute("t"), v = kids(c, "v")[0], a = c.getAttribute("r"); if (t === "inlineStr") V[s][a] = kids(c, "t").map(function (x) { return x.textContent; }).join(""); else if (v && v.textContent !== "") V[s][a] = t === "s" ? str[+v.textContent] : t === "e" ? { err: v.textContent } : t === "str" ? v.textContent : t === "b" ? v.textContent === "1" : Number(v.textContent); }); });
    var plain = function (s) { return String(s === undefined ? "" : s).toLowerCase().replace(/[^a-z]/g, ""); }; need.forEach(function (s) { Object.keys(D.labels[s]).forEach(function (a) { if (plain(V[s][a]) !== plain(D.labels[s][a])) errs.push(s + " " + a + " should say “" + D.labels[s][a] + "”"); }); });
    if (errs.length) throw new Error("Rows or columns have moved in your file: " + errs[0] + (errs.length > 1 ? ", and " + (errs.length - 1) + " more places" : "") + "." + HELP);
    var o = blank(), wrong = [], got = 0;
    Object.keys(MAP).forEach(function (p) { var s = MAP[p][0], a = MAP[p][1], v = V[s][a]; if (v === undefined || v === "") return; if (v && v.err) { wrong.push(s + " " + a); return; }
      if (isText(p)) { if (typeof v === "number" && /^acts\.\d\.2$/.test(p) && v > 20000 && v < 80000) { var dt = new Date(Math.round((v - 25569) * 864e5)); v = dt.getUTCDate() + " " + MON[dt.getUTCMonth()]; } put(o, p, String(v).trim().slice(0, p.slice(0, 4) === "com." ? 400 : 200)); got++; }
      else { var x = typeof v === "number" ? v : read(v); if (x === undefined || !isFinite(x) && x !== null) wrong.push(s + " " + a); else { put(o, p, x); got++; } } });
    ["first", "n"].forEach(function (k) { var v = Math.round(o[k]); if (!(v >= 1 && v <= 12)) { wrong.push("Setup " + MAP[k][1]); v = 1; } o[k] = v; }); if (o.tol === null) o.tol = 3;
    return { data: o, wrong: wrong, got: got };
  }
  function take(f) {
    if (!f) return; say("Reading " + f.name + "…"); if (f.size > 8e6) { say("This file is too large. Our Excel file is under 1 MB." + HELP, 1); return; }
    f.arrayBuffer().then(function (b) { var r = readExcel(b); load(r.data, f.name + " is in. The board pack now shows its numbers." + (r.wrong.length ? " These cells are not numbers, so they are empty: " + r.wrong.slice(0, 6).join(", ") + (r.wrong.length > 6 ? " and " + (r.wrong.length - 6) + " more" : "") + "." : "")); if (r.wrong.length) $("bp-msg").classList.add("bad"); }).catch(function (e) { say(/Excel|file|sheet|Rows/.test(e.message) ? e.message : "We could not read this file." + HELP, 1); });
  }
  $("bp-file").addEventListener("change", function () { take(this.files[0]); this.value = ""; });
  root.addEventListener("dragover", function (e) { if (e.dataTransfer && [].indexOf.call(e.dataTransfer.types, "Files") > -1) { e.preventDefault(); root.classList.add("drop-on"); } }); root.addEventListener("dragleave", function (e) { if (!root.contains(e.relatedTarget)) root.classList.remove("drop-on"); });
  root.addEventListener("drop", function (e) { root.classList.remove("drop-on"); if (e.dataTransfer.files.length) { e.preventDefault(); take(e.dataTransfer.files[0]); } });

  /* ---------- logo ---------- */
  $("bp-logo").addEventListener("change", function () {
    var f = this.files[0], self = this; if (!f) return; var u = URL.createObjectURL(f), im = new Image();
    im.onload = function () { var w = im.naturalWidth || 600, h = im.naturalHeight || 200, k = Math.min(1, 700 / Math.max(w, h)), c = document.createElement("canvas"); if (/svg/.test(f.type)) k = 700 / Math.max(w, h); c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k)); c.getContext("2d").drawImage(im, 0, 0, c.width, c.height); URL.revokeObjectURL(u); logo = { src: c.toDataURL("image/png"), w: c.width, h: c.height }; $("bp-nologo").hidden = false; draw(); say("Your logo is on every page."); };
    im.onerror = function () { URL.revokeObjectURL(u); say("We could not open this picture. Use a PNG, JPG or SVG file.", 1); }; im.src = u; self.value = "";
  });
  $("bp-nologo").addEventListener("click", function () { logo = null; this.hidden = true; draw(); say("The logo is removed."); });

  /* ---------- downloads ---------- */
  function save(blob, name) { var a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name.replace(/[\\/:*?"<>|\u0000-\u001f]+/g, " ").slice(0, 120); document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 6e4); }
  var b64 = function (buf) { var u = new Uint8Array(buf), s = ""; for (var i = 0; i < u.length; i += 8192) s += String.fromCharCode.apply(null, u.subarray(i, i + 8192)); return btoa(s); };
  var busy = function (b, on) { b.disabled = on; b.setAttribute("aria-busy", on); };
  $("bp-xlsx").addEventListener("click", function () { var b = this; busy(b, true); excel().then(function (f) { save(f, (state.co.trim() || "My company") + " board pack numbers.xlsx"); say("The Excel file has your current numbers. Change the yellow cells, save it and upload it here."); }).catch(function () { say("The Excel file could not be made. Check your connection and try again.", 1); }).then(function () { busy(b, false); }); });
  var lib; function jspdf() { return lib || (lib = new Promise(function (ok, no) { var s = document.createElement("script"); s.src = file("jspdf"); s.onload = function () { ok(window.jspdf.jsPDF); }; s.onerror = function () { lib = null; no(); }; document.head.appendChild(s); })); }
  root.querySelectorAll("[data-pdf]").forEach(function (b) { b.addEventListener("click", function () { busy(b, true); clearTimeout(timer); draw(); say("Making your PDF…"); jspdf().then(function (J) { var f = {}; Object.keys(buffers).forEach(function (k) { f[k] = b64(buffers[k]); }); var bad = res.checks.filter(function (c) { return c.bad; }).length; save(BoardPack.pdf(res, f, D.chars, J), res.name + ".pdf"); say("Your PDF is ready: " + res.pages.length + " pages." + (bad ? " The checks still show " + bad + (bad === 1 ? " thing" : " things") + " to fix." : ""), bad); }).catch(function () { say("The PDF could not be made. Check your connection and try again.", 1); }).then(function () { busy(b, false); }); }); });

  /* ---------- start ---------- */
  var font = function (k) { return fetch(file(k)).then(function (r) { if (!r.ok) throw 0; return r.arrayBuffer(); }).then(function (b) { buffers[k] = b; var f = new FontFace("mnv-" + k, b.slice(0)); return f.load().then(function () { document.fonts.add(f); }); }); };
  Promise.all([fetch(file("data")).then(function (r) { return r.json(); })].concat(["h6", "h5", "b4", "b6"].map(font))).then(function (a) {
    D = a[0]; MAP = D.cells; SAMPLE = D.sample; state = copy(SAMPLE); try { var s = JSON.parse(sessionStorage.getItem(KEY)); if (s && s.s && s.s.act && s.s.kpi) { state = s.s; logo = s.l || null; $("bp-nologo").hidden = !logo; } } catch (e) {}
    grid(); draw(); root.setAttribute("data-ready", "");
  }).catch(function (e) { $("bp-wait").textContent = "The board pack maker could not load. Check your connection and refresh the page."; if (window.console) console.error(e); });
  if (location.hostname === "localhost") window.__bpm = { read: read, excel: function () { return excel(); }, readExcel: readExcel, state: function () { return state; }, set: function (s) { state = s; grid(); draw(); return res; }, blank: blank };
})();
