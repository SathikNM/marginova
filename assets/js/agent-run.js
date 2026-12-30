/* The agent library filter and the agent workspace. Everything stays in the visitor's browser. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var el = function (tag, at, kids) {
    var e = document.createElement(tag); at = at || {};
    Object.keys(at).forEach(function (k) { if (k === "text") e.textContent = at[k]; else if (k === "on") Object.keys(at.on).forEach(function (n) { e.addEventListener(n, at.on[n]); }); else if (at[k] != null && at[k] !== false) e.setAttribute(k, at[k] === true ? "" : at[k]); });
    (kids || []).forEach(function (c) { if (c) e.appendChild(c); }); return e;
  };

  /* ---------- library: search and team filter ---------- */
  var lib = $("#lib");
  if (lib) {
    var find = $("#lib-find"), say = $("#lib-say"), none = $("#lib-none"), chips = $$("[data-team-pick]"), pick = "";
    var words = function (s) { return s.toLowerCase().replace(/[^a-z0-9 ]+/g, " ").split(" ").filter(function (w) { return w.length > 1 && !/^(the|and|for|my|our|is|to|of|do|how|what|we|an|in|it|can|me)$/.test(w); }).map(function (w) { return w.length > 4 ? w.replace(/(ies|ing|es|ed|s|e)$/, "") : w; }); };
    var cards = $$("[data-agent]", lib).map(function (c) { return { e: c, t: (c.textContent + " " + c.getAttribute("data-more")).toLowerCase(), team: c.getAttribute("data-agent") }; });
    var go = function () {
      var q = words(find.value), n = 0;
      cards.forEach(function (c) { var ok = (!pick || c.team === pick) && q.every(function (w) { return c.t.indexOf(w) > -1; }); c.e.hidden = !ok; if (ok) n++; });
      $$("[data-group]", lib).forEach(function (s) { s.hidden = !$$("[data-agent]", s).some(function (c) { return !c.hidden; }); });
      say.textContent = n === cards.length ? "Showing all " + n + " agents" : "Showing " + n + (n === 1 ? " agent" : " agents"); none.hidden = n > 0;
    };
    find.addEventListener("input", go);
    find.form.addEventListener("submit", function (e) { e.preventDefault(); go(); });
    chips.forEach(function (b) { b.addEventListener("click", function () { pick = b.getAttribute("data-team-pick"); chips.forEach(function (c) { c.setAttribute("aria-pressed", String(c === b)); }); go(); }); });
  }

  /* ---------- workspace ---------- */
  var ws = $("#ws"); if (!ws || !window.MNV_AGENTS) return;
  var A = window.MNV_AGENTS, MAX = 500, cur = null, get = {}, last = null, form = $("#ws-form"), out = $("#ws-out"), uid = 0;

  var number = function (s, where) {
    s = String(s).trim(); if (!s) return null;
    if (/,\d{1,2}$/.test(s) || /,\d{4,}/.test(s)) fail(where + ": use a dot for decimals, such as 1250.50.");
    var x = A.num(s); if (isNaN(x)) fail(where + ": \u201c" + s.slice(0, 20) + "\u201d is not a number."); return x;
  };
  var fail = function (m) { var e = new Error(m); e.friendly = true; throw e; };
  var clean = function (c) { return c.replace(/#$/, "").replace(/ \(yes\/no\)$/, ""); };

  var splitRows = function (text) {
    var d = text.indexOf("\t") > -1 ? "\t" : text.split("\n")[0].indexOf(";") > -1 ? ";" : ",", rows = [], row = [], c = "", q = false; text = text.replace(/^\ufeff/, "").replace(/\r\n?/g, "\n");
    for (var i = 0; i < text.length; i++) { var x = text[i]; if (q) { if (x === '"') { if (text[i + 1] === '"') { c += x; i++; } else q = false; } else c += x; } else if (x === '"' && !c) q = true; else if (x === d) { row.push(c); c = ""; } else if (x === "\n") { row.push(c); rows.push(row); row = []; c = ""; } else c += x; }
    if (c || row.length) { row.push(c); rows.push(row); } return rows.filter(function (r) { return r.some(function (y) { return y.trim(); }); });
  };

  var grid = function (inp) {
    var sets = [["Yes", "No"], ["Income", "Cost"], ["Higher", "Lower"]], id = "g" + (++uid), body = el("tbody"), note = el("p", { "class": "tag", role: "status" });
    var kind = inp.cols.map(function (c, i) { if (/#$/.test(c)) return "n"; return i && sets.filter(function (s) { return inp.v.every(function (r) { return s.indexOf(r[i]) > -1; }); })[0] || "t"; });
    var renum = function () { $$("tr", body).forEach(function (tr, r) { $$("[data-c]", tr).forEach(function (x, i) { x.setAttribute("aria-label", clean(inp.cols[i]) + ", row " + (r + 1)); }); $("button", tr).setAttribute("aria-label", "Remove row " + (r + 1)); }); };
    var set = function (x, v) { v = v == null ? "" : String(v).trim(); if (x.tagName === "SELECT") { var m = Array.prototype.filter.call(x.options, function (o) { return v && o.value.charAt(0).toLowerCase() === v.charAt(0).toLowerCase(); })[0]; x.value = m ? m.value : x.options[x.options.length - 1].value; } else x.value = v; };
    var row = function (vals) {
      var tr = el("tr", {}, inp.cols.map(function (c, i) {
        var x = Array.isArray(kind[i]) ? el("select", { "data-c": true }, kind[i].map(function (o) { return el("option", { text: o }); })) : el("input", { "data-c": true, type: "text", inputmode: kind[i] === "n" ? "decimal" : null, autocomplete: "off", "class": kind[i] === "n" ? "nr" : null });
        if (vals) set(x, vals[i]); return el("td", { "data-l": clean(c) }, [x]);
      }).concat(el("td", { "class": "cut" }, [el("button", { type: "button", text: "\u00d7", on: { click: function () { if ($$("tr", body).length > 1) tr.remove(); else $$("[data-c]", tr).forEach(function (x) { if (x.tagName === "INPUT") x.value = ""; }); renum(); stale(); } } })])));
      body.appendChild(tr); return tr;
    };
    var fill = function (rows, r0, c0) {
      var nc = kind.indexOf("n"), skip = 0; if (rows.length > 1 && nc - c0 >= 0 && rows[0][nc - c0] && isNaN(A.num(rows[0][nc - c0])) && !isNaN(A.num(rows[1][nc - c0]))) { rows = rows.slice(1); skip = 1; }
      var cut2 = rows.length + r0 > MAX; rows = rows.slice(0, MAX - r0);
      rows.forEach(function (r, i) { var tr = $$("tr", body)[r0 + i] || row(); var x = $$("[data-c]", tr); r.forEach(function (v, j) { if (x[c0 + j]) set(x[c0 + j], v); }); });
      renum(); stale(); note.textContent = "Added " + rows.length + " rows." + (skip ? " I left out the heading row." : "") + (cut2 ? " This page takes up to " + MAX + " rows, so the rest was left out." : "");
    };
    body.addEventListener("paste", function (e) {
      var t = (e.clipboardData || window.clipboardData).getData("text"); if (!/[\t\n]/.test(t.replace(/\s+$/, ""))) return; e.preventDefault();
      var td = e.target.closest("td"), tr = e.target.closest("tr"), r0 = $$("tr", body).indexOf(tr), c0 = Array.prototype.indexOf.call(tr.children, td), rows = splitRows(t);
      if (!r0 && !c0 && rows.length > 1) body.textContent = ""; /* a paste into the first cell replaces the example rows */
      fill(rows, r0, c0);
    });
    inp.v.forEach(row); renum();
    var file = el("input", { type: "file", accept: ".csv,.tsv,.txt", id: id, "class": "filein", on: { change: function () { var f = file.files[0]; if (!f) return; if (f.size > 2e6) { note.textContent = "That file is too large. Use one below 2 MB."; return; } var r = new FileReader(); r.onload = function () { body.textContent = ""; fill(splitRows(String(r.result)), 0, 0); file.value = ""; }; r.readAsText(f); } } });
    get[inp.k] = function () {
      var rows = []; $$("tr", body).forEach(function (tr, r) {
        var x = $$("[data-c]", tr), raw = x.map(function (i) { return i.value.trim(); }); if (!x.some(function (i, j) { return i.tagName === "INPUT" && raw[j]; })) return;
        rows.push(raw.map(function (v, j) { return kind[j] === "n" ? number(v, inp.label + ", row " + (r + 1) + ", " + clean(inp.cols[j])) || 0 : v || (j ? "" : "Row " + (r + 1)); }));
      });
      if (!rows.length) fail("Add at least one row to \u201c" + inp.label + "\u201d."); return rows;
    };
    return el("fieldset", { "class": "gridin" }, [el("legend", { text: inp.label }), el("table", { "class": "stack" }, [el("thead", {}, [el("tr", {}, inp.cols.map(function (c) { return el("th", { scope: "col", text: clean(c) }); }).concat(el("td")))]), body]),
      el("div", { "class": "gridbtns" }, [el("button", { type: "button", "class": "mini", text: "Add a row", on: { click: function () { if ($$("tr", body).length >= MAX) return; var tr = row(); renum(); $("[data-c]", tr).focus(); } } }),
        el("button", { type: "button", "class": "mini", text: "Clear the table", on: { click: function () { body.textContent = ""; row(); renum(); stale(); $("[data-c]", body).focus(); } } }), el("label", { "class": "mini", "for": id, text: "Open a CSV file" }), file]), note]);
  };

  var field = function (i) {
    var id = "f-" + i.k, x;
    if (i.type === "g") return grid(i);
    if (i.type === "o") { x = el("select", { id: id }, i.opts.map(function (o) { return el("option", { text: o }); })); x.value = i.v; }
    else if (i.type === "tx") { x = el("textarea", { id: id, rows: 7, maxlength: 6000 }); x.value = i.v; }
    else { x = el("input", { id: id, type: "text", autocomplete: "off", inputmode: i.type === "n" ? "decimal" : null, maxlength: i.type === "n" ? 24 : 300 }); x.value = i.v; }
    get[i.k] = function () {
      var s = x.value.trim(); if (i.type === "o") return s; if (i.type !== "n") { if (!s) { x.focus(); fail("Fill in \u201c" + i.label + "\u201d."); } return i.type === "t" ? s.replace(/[.]+$/, "") : s; }
      var v = number(s, i.label); if (v == null) { if (i.opt) return null; x.focus(); fail("Fill in \u201c" + i.label + "\u201d."); }
      if (i.min != null && v < i.min) fail(i.label + ": use " + i.min + " or more."); if (i.max != null && v > i.max) fail(i.label + ": use " + i.max + " or less."); if (i.step === 1 && v % 1) fail(i.label + ": use a whole number."); return v;
    };
    return el("label", { "for": id, "class": i.type === "tx" || i.type === "t" && i.v.length > 24 ? "full" : null, text: i.label }, [x]);
  };

  var stale = function () { if (!last) return; out.classList.add("old"); $("#ws-go").textContent = "Run again"; };
  form.addEventListener("input", stale); form.addEventListener("change", stale);

  var isNum = function (s) { return /^[+\u2212]?[\d,.]+[%x]?$/.test(s) || s === ""; };
  var table = function (t) {
    return el("div", { "class": "scroll" }, [el("table", { "class": t.cols.length > 3 ? "stack" : "plain" }, [el("caption", { text: t.cap }), el("thead", {}, [el("tr", {}, t.cols.map(function (c, i) { return el("th", { scope: "col", text: c, "class": i && !t.rows.every(function (r) { return isNum(r[i]); }) ? "tx" : null }); }))]),
      el("tbody", {}, t.rows.map(function (r) { return el("tr", {}, r.map(function (c, i) { return el(i ? "td" : "th", { scope: i ? null : "row", text: c, "data-l": t.cols[i], "class": i && !t.rows.every(function (q) { return isNum(q[i]); }) ? "tx" : null }); })); }))])]);
  };
  var bars = function (b) {
    var hi = Math.max.apply(0, b.map(function (x) { return x[1]; }).concat(0)), lo = Math.min.apply(0, b.map(function (x) { return x[1]; }).concat(0)), sp = hi - lo || 1, min = Math.min.apply(0, b.map(function (x) { return x[1]; }));
    return el("div", { "class": "minibars", "aria-hidden": "true" }, b.map(function (x) { var h = Math.abs(x[1]) / sp * 100, base = -lo / sp * 100; return el("div", { "class": x[1] === min ? "lowest" : null }, [el("p", {}, [el("i", { style: "height:" + Math.max(1, h) + "%;bottom:" + (x[1] < 0 ? base - h : base) + "%" })]), el("span", { text: x[0] })]); }));
  };
  var items = function (h, l, cls) { return l && l.length ? el("section", { "class": cls }, [el("h3", { text: h }), el("ul", {}, l.map(function (x) { return el("li", { text: x }); }))]) : null; };

  var plain = function (mine) {
    var r = last.r, d = $("#ws-draft"), a = []; if (mine) a.push("Marginova agent: " + cur.name, "");
    a.push(r.h, ""); (r.t || []).forEach(function (t) { a.push(t.cap, t.cols.join("\t")); t.rows.forEach(function (x) { a.push(x.join("\t")); }); a.push(""); });
    if (r.f && r.f.length) a = a.concat("What I noticed", r.f.map(function (x) { return "- " + x; }), ""); if (d) a.push("Draft", d.value, ""); if (r.q && r.q.length) a = a.concat("Questions for you", r.q.map(function (x) { return "- " + x; }), "");
    if (mine) a.push(last.ok || "Not approved yet."); return a.join("\n");
  };
  var brief = function () {
    var v = last.v, a = ["Task: " + cur.name + ". " + cur.line, "", "Rules", "1. Use only the figures below. Do not change or recalculate them.", "2. For every number you write, name the row it came from.", "3. If the figures do not show a cause, write \u201cnot in the data\u201d and ask me.", "4. Use short sentences and everyday words.", "", "My figures"];
    cur.inputs.forEach(function (i) { if (i.type === "g") { a.push(i.label, i.cols.map(clean).join("\t")); v[i.k].forEach(function (r) { a.push(r.join("\t")); }); } else a.push(i.label + ": " + (v[i.k] == null ? "" : v[i.k])); });
    return a.concat("", "Checked result", plain(false), "What I want from you", "First ask me up to three questions. Then explain in five sentences what this means, improve the draft if there is one, and list three actions I could consider with the effect of each.").join("\n");
  };
  var copy = function (text, b, back) {
    var done = function (y) { b.textContent = y ? "Copied" : "Copying is blocked here"; setTimeout(function () { b.textContent = back; }, 2500); };
    var old = function () { var t = el("textarea", { style: "position:fixed;top:0;left:0;opacity:0" }), y = false; t.value = text; document.body.appendChild(t); t.select(); try { y = document.execCommand("copy"); } catch (e) {} t.remove(); b.focus(); done(y); };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(function () { done(true); }, old); else old();
  };
  var btn = function (text, cls, fn) { var b = el("button", { type: "button", "class": cls, text: text }); b.addEventListener("click", function () { fn(b); }); return b; };

  /* quiet: used by the chat, so the page does not jump */
  var run = function (first, quiet) {
    var err = $("#ws-err"), v = {}, r; err.textContent = "";
    try { cur.inputs.forEach(function (i) { v[i.k] = get[i.k](); }); r = cur.run(v); if (/NaN|Infinity|undefined/.test(JSON.stringify(r))) fail("These figures do not give an answer. Check for zeros."); }
    catch (e) { err.textContent = e.friendly ? e.message : "I could not work with these figures. Check for empty or zero values."; out.classList.add("old"); return false; }
    last = { v: v, r: r, ok: "" }; out.classList.remove("old"); out.textContent = "";
    var lines = cur.inputs.reduce(function (a, i) { return a + (i.type === "g" ? v[i.k].length : 0); }, 0);
    var log = [[true, "Read " + (lines ? lines + (lines === 1 ? " line" : " lines") : cur.inputs.length + " answers")]].concat((r.c || []).map(function (c) { return [c[1], c[0]]; }));
    var draft = r.d ? el("textarea", { id: "ws-draft", "aria-label": "Draft, you can edit it" }) : null, pr = r.d ? el("pre", { "class": "onlyprint" }) : null;
    if (draft) { draft.value = pr.textContent = r.d; draft.addEventListener("input", function () { pr.textContent = draft.value; last.ok = ""; sign.textContent = ""; }); }
    var name = el("input", { type: "text", id: "ws-name", autocomplete: "name", maxlength: 60 }), sign = el("p", { "class": "status", role: "status" });
    [el("p", { "class": "tag", text: first ? "Example result. Put your own figures in and run it again." : "Your result" }), el("h2", { text: r.h, tabindex: "-1", id: "ws-h" }),
      el("ul", { "class": "log" }, log.map(function (l) { return el("li", { "class": l[0] ? "yes" : "no", text: (l[0] ? "" : "Check failed: ") + l[1] }); }))].forEach(function (x) { out.appendChild(x); });
    if (r.bars) out.appendChild(bars(r.bars)); (r.t || []).forEach(function (t) { out.appendChild(table(t)); });
    [items("What I noticed", r.f, "notes"), draft ? el("section", { "class": "draft" }, [el("h3", { text: "Draft" }), draft, pr]) : null, items("What I need you to answer", r.q, "asks2"),
      el("section", { "class": "sign" }, [el("h3", { text: "Your approval" }), el("p", { text: "Nothing has been sent, paid or posted. This one belongs with: " + cur.sign.charAt(0).toLowerCase() + cur.sign.slice(1) + "." }),
        el("div", { "class": "signrow noprint" }, [el("label", { "for": "ws-name", text: "Your name" }, [name]), btn("Approve", "btn", function () { if (!name.value.trim()) { sign.textContent = "Add your name first."; name.focus(); return; } last.ok = "Approved by " + name.value.trim() + " on " + new Date().toLocaleString("en-GB", { day: "numeric", month: "long", year: "numeric", hour: "2-digit", minute: "2-digit" }) + "."; sign.textContent = last.ok + " This line goes into your copy."; })]), sign]),
      el("div", { "class": "btns noprint" }, [btn("Copy the result", "btn line", function (b) { copy(plain(true), b, "Copy the result"); }), btn("Print or save as PDF", "btn line", function () { window.print(); }), btn("Copy a brief for your own AI", "btn line", function (b) { copy(brief(), b, "Copy a brief for your own AI"); })]),
      el("p", { "class": "tag noprint", text: "The brief holds your figures, the checked result and rules for any AI tool you use. Take out names and confidential figures before you paste it anywhere." })].forEach(function (x) { if (x) out.appendChild(x); });
    if (draft) { draft.style.height = "auto"; draft.style.height = draft.scrollHeight + 4 + "px"; }
    $("#ws-go").textContent = "Run the agent"; chat.sync(first); if (!first && !quiet) { $("#ws-h").focus({ preventScroll: true }); var y = out.getBoundingClientRect(); if (y.top < 90 || y.top > innerHeight * 0.6) out.scrollIntoView(); } return true;
  };

  /* builds the form, from the example or from figures the chat worked out */
  var build = function (v) {
    get = {}; var f = $("#ws-fields"); f.textContent = ""; var simple = el("div", { "class": "fields two" });
    cur.inputs.forEach(function (i) { if (v) i = Object.assign({}, i, { v: v[i.k] == null ? "" : v[i.k] }); if (i.type !== "g") simple.appendChild(field(i)); else { if (simple.children.length) { f.appendChild(simple); simple = el("div", { "class": "fields two" }); } f.appendChild(field(i)); } }); if (simple.children.length) f.appendChild(simple);
  };

  /* ---------- the chat ---------- */
  var chat = (function () {
    var box = $("#chat"), logEl = $("#chat-log"), ask = $("#chat-q"), opener = $("#chat-open"), brain = null, busy = 0, used = false, back = null;
    var calm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    var down = function (e) { logEl.scrollTop = e && e.offsetHeight > logEl.clientHeight - 60 ? e.offsetTop - 12 : logEl.scrollHeight; };
    var bubble = function (who, kids) { var b = el("div", { "class": "msg " + who }, [el("span", { "class": "sr", text: who === "me" ? "You said" : "The agent said" })].concat(kids)); logEl.appendChild(b); return b; };
    var chips = function (list) { $$(".chat-chips", logEl).forEach(function (x) { x.remove(); }); if (list && list.length) logEl.appendChild(el("div", { "class": "ideas chat-chips" }, list.slice(0, 4).map(function (c) { return el("button", { type: "button", text: c, on: { click: function () { send(c); ask.focus({ preventScroll: true }); } } }); }))); };
    var answer = function (r) {
      var k = (r.p || []).map(function (p) { return el("p", { text: p }); });
      if (r.list) k.push(el("ul", {}, r.list.map(function (x) { return el("li", { text: x }); })));
      if (r.t) { k.push(el("table", { "class": r.t.text ? "words" : null }, [el("thead", {}, [el("tr", {}, r.t.cols.map(function (c) { return el("th", { scope: "col", text: c }); }))]), el("tbody", {}, r.t.rows.map(function (x) { return el("tr", {}, x.map(function (c, i) { return el(i ? "td" : "th", { scope: i ? null : "row", text: c, "class": i && !isNum(c) ? "tx" : null }); })); }))])); if (r.t.more > 0) k.push(el("p", { "class": "tag", text: r.t.more === 1 ? "One more line is in the full result." : r.t.more + " more lines are in the full result." })); }
      if (r.after) k.push(el("p", { text: r.after })); if (r.quote) k.push(el("pre", { text: r.quote }));
      if (r.links && r.links.length) k.push(el("ul", { "class": "chat-links" }, r.links.map(function (l) { return el("li", {}, [el("a", { href: l[1], text: l[0] })]); })));
      var b = []; if (r.quote) b.push(btn("Copy this text", "mini", function (x) { copy(r.quote, x, "Copy this text"); }));
      if (r.use) b.push(btn("Put this in my figures", "mini", function (x) { x.disabled = true; build(r.use); run(false, true); bubble("it", [el("p", { text: "Done. The form and the result now use these figures. \u201cBring back the example\u201d resets them." })]); down(); }));
      if (r.ask) { k.push(el("p", { text: "I can copy your question with these figures and the checked result, so you can paste it into an AI tool you already use. Take out names and confidential figures first." })); b.push(btn("Copy my question and figures", "mini", function (x) { copy("My question: " + r.ask + "\n\n" + brief(), x, "Copy my question and figures"); })); }
      if (b.length) k.push(el("div", { "class": "chat-do" }, b)); return k;
    };
    var hello = function () { logEl.textContent = ""; used = false; bubble("it", [el("p", { text: "Hello. I am the " + cur.name.charAt(0).toLowerCase() + cur.name.slice(1) + ", and I can see your figures and the result. Ask me what it means, try a \u201cwhat if\u201d, or ask any finance question." })]); if (brain) chips(brain.starters()); };
    var send = function (q) {
      q = q.trim(); if (!q || busy) return; used = true; chips(); bubble("me", [el("p", { text: q })]); down(); ask.value = ""; ask.style.height = "";
      var bad = last && !out.classList.contains("old") ? "" : run(false, true) ? "" : $("#ws-err").textContent || "Something in the figures needs fixing first.", r;
      if (bad) r = { p: ["I can't read the figures yet. " + bad] }; else { try { r = brain.reply(q); } catch (e) { r = { p: ["I lost my way with that one. Could you ask it another way?"], ask: q }; } }
      var show = function () { busy = 0; if (wait) wait.remove(); var m = bubble("it", answer(r)); chips(r.chips); down(m); }, wait = null;
      if (calm) show(); else { wait = el("div", { "class": "msg it wait", "aria-hidden": "true" }, [el("i"), el("i"), el("i")]); logEl.appendChild(wait); down(); busy = setTimeout(show, 450); }
    };
    var show = function (from) { back = from || opener; box.hidden = false; document.body.classList.add("chatting"); opener.setAttribute("aria-expanded", "true"); ask.focus({ preventScroll: true }); down(); };
    var hide = function () { box.hidden = true; document.body.classList.remove("chatting"); opener.setAttribute("aria-expanded", "false"); (back || opener).focus({ preventScroll: true }); };
    opener.addEventListener("click", function () { show(opener); }); $("#chat-top").addEventListener("click", function () { show($("#chat-top")); });
    $("#chat-close").addEventListener("click", hide); $("#chat-new").addEventListener("click", function () { clearTimeout(busy); busy = 0; hello(); ask.focus(); });
    box.addEventListener("keydown", function (e) { if (e.key === "Escape") { e.stopPropagation(); hide(); } });
    logEl.addEventListener("click", function (e) { var a = e.target.closest("a"); if (a && innerWidth < 760 && a.getAttribute("href").charAt(0) === "#") hide(); });
    $("#chat-form").addEventListener("submit", function (e) { e.preventDefault(); send(ask.value); });
    ask.addEventListener("keydown", function (e) { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); send(ask.value); } });
    ask.addEventListener("input", function () { ask.style.height = "auto"; ask.style.height = Math.min(ask.scrollHeight + 3, 130) + "px"; });
    return { sync: function (first) { brain = window.MNV_CHAT ? window.MNV_CHAT.make(cur, last.v, last.r) : null; if (first || !used) { clearTimeout(busy); busy = 0; hello(); } }, name: function (n) { $("#chat-name").textContent = n; } };
  })();

  var load = function () {
    var own = ws.getAttribute("data-id"), id = decodeURIComponent(location.hash.slice(1)), a = A.list.filter(function (x) { return x.id === id; })[0]; if (id === "main" && cur) return; if (a && a.id !== own) { location.replace("agent-" + a.id + ".html" + location.search); return; } a = a || cur || A.list.filter(function (x) { return x.id === own; })[0] || A.list.filter(function (x) { return x.id === "commentary-writer"; })[0];
    cur = a; last = null; var team = A.teams.filter(function (t) { return t.id === a.team; })[0];
    if (!own) document.title = a.name + " | Marginova"; $("#ws-name-h").textContent = a.name; $("#ws-line").textContent = a.line; $("#ws-team").textContent = team.name;
    build(); chat.name(a.name);
    $("#ws-hint").hidden = !a.inputs.some(function (i) { return i.type === "g"; });
    var near = A.list.filter(function (x) { return x.team === a.team; }), k = near.indexOf(a), more = $("#ws-more"); more.textContent = "";
    [1, 2, 3].forEach(function (j) { var x = near[(k + j) % near.length]; if (x !== a) more.appendChild(el("a", { href: "agent-" + x.id + ".html" }, [el("h3", { text: x.name }), el("p", { text: x.line })])); });
    run(true);
  };
  form.addEventListener("submit", function (e) { e.preventDefault(); run(false); });
  $("#ws-reset").addEventListener("click", load);
  addEventListener("hashchange", function () { load(); scrollTo(0, 0); });
  load();
})();
