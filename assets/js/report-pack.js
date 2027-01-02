// The 50 report packs, part 2: the table, the Excel file, the words and the PDF. The numbers and pages are made in packs/lib.js.
// Everything happens in the visitor's browser. Figures, words and the logo are never sent anywhere. They stay in this tab only.
(function () {
  "use strict";
  const $ = i => document.getElementById(i), root = $("bpm"); if (!root || !window.Packs) return;
  const slug = root.getAttribute("data-pack"), KEY = "mnv-pack-" + slug, A = "assets/", OK = "\u2062", file = k => root.querySelector('a[data-file-of="' + k + '"]').href;
  const B0 = Packs.build(slug, {}, A), M0 = PackDefs[slug].meta, KIT = PackKit(), fresh = () => ({ v: {}, n: {}, m: {}, w: {}, l: {}, keep: false });
  let st = fresh(), logo = null, tab = "about", b, secs = [], units = [], labels = [], T0 = null, T0cur, old = [], past = [], timer, wrong = [], over = 0;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])), all = (e, q) => [...e.querySelectorAll(q)];
  const at = id => { const i = id.lastIndexOf("!"); return [id.slice(0, i), id.slice(i + 1)]; }, cellOf = (bk, id) => { const [s, a] = at(id); return bk.cells[s][a]; }, isText = id => cellOf(B0, id).fmt === "t", isPct = f => /^e?p0?$/.test(f);

  /* ---------- numbers ---------- */
  // reads 1,234.5 and (1,234) and −5 and 12%. Returns null when empty and undefined when it isn't a number
  function read(s) {
    s = String(s).replace(/[\s\u00a0\u202f']/g, ""); if (!s || s === "-" || s === "–") return null; const neg = /^\(.*\)$/.test(s); s = s.replace(/^\(|\)$/g, "").replace(/[−–]/g, "-").replace(/^(-?)[^\d.,-]{1,3}/, "$1").replace(/%$/, "");
    if (/^-?\d{1,3}(,\d{2,3})+(\.\d+)?$/.test(s)) s = s.replace(/,/g, ""); else if (/^-?\d{1,3}(\.\d{3}){2,}(,\d+)?$/.test(s) || /^-?\d{1,3}(\.\d{3})+,\d+$/.test(s)) s = s.replace(/\./g, "").replace(",", "."); else if (/^-?\d+,\d{1,2}$/.test(s)) s = s.replace(",", ".");
    if (!/^-?(\d+\.?\d*|\.\d+)$/.test(s)) return undefined; const v = Number(s); return Math.abs(v) < 1e13 ? (neg ? -v : v) : undefined;
  }
  const round = (v, d) => Math.round(v * 10 ** d) / 10 ** d;
  const show = (v, f) => v === null || v === undefined || v === "" ? "" : typeof v !== "number" ? String(v) : isPct(f) ? round(v * 100, 4).toLocaleString("en-US", { maximumFractionDigits: 4 }) + "%" : (v < 0 ? "-" : "") + Math.abs(v).toLocaleString("en-US", { maximumFractionDigits: 4, useGrouping: f !== "y" });
  const val = id => id in st.v ? st.v[id] : cellOf(B0, id).v, name = id => id in st.n ? st.n[id] : cellOf(B0, id).v;
  const putV = (id, v) => { if (v === cellOf(B0, id).v) delete st.v[id]; else st.v[id] = v; }, putN = (id, v) => { if (v === cellOf(B0, id).v) delete st.n[id]; else st.n[id] = v; };
  // false when the text is not a number. The cell is then empty
  function enter(p, text) {
    const k = p.slice(0, 2), id = p.slice(2); text = String(text);
    if (k === "n:") { putN(id, text.slice(0, 120)); return true; }
    if (k === "m:") { if (text === M0[id]) delete st.m[id]; else st.m[id] = text.slice(0, 120); return true; }
    if (k === "w:") { if (text.trim()) st.w[id] = text.slice(0, 600); else delete st.w[id]; return true; }
    if (k === "l:") { if (text.trim() && text !== id) st.l[id] = text.slice(0, 200); else delete st.l[id]; return true; }
    if (isText(id)) { putV(id, text.slice(0, 200)); return true; }
    const s0 = cellOf(B0, id).v; if (typeof s0 === "string" && s0 && text.trim().toLowerCase() === s0.toLowerCase()) { putV(id, s0); return true; } let v = read(text); if (v === undefined) { putV(id, null); return false; } if (v !== null && isPct(cellOf(B0, id).fmt)) v = round(v / 100, 8); putV(id, v); return true;
  }

  /* ---------- the table ---------- */
  const SH = B0.sheets.filter(s => Object.values(B0.cells[s.name]).some(c => c.inp || c.nm === 2)), cur = s => b && b.cur ? b.cur(s) : s;
  const inp = (p, v, lab, more) => '<input data-p="' + esc(p) + '" value="' + esc(v) + '" aria-label="' + esc(lab) + '" autocomplete="off"' + (more || "") + ">";
  const txt = (w, p, v, more) => '<label class="wd' + (more || "") + '"><span>' + esc(w) + '</span><textarea rows="1" maxlength="600" data-p="' + esc(p) + '">' + esc(v) + "</textarea></label>";
  function cell(s, a, lab) {
    if (!a) return "<td></td>"; const c = B0.cells[s][a], id = s + "!" + a; if (c.f !== undefined) return '<td class="tt' + (c.fmt === "t" ? " l" : "") + '" data-a="' + esc(id) + '"></td>'; if (!c.inp) return "<td></td>";
    return "<td>" + inp("v:" + id, show(val(id), c.fmt), lab, c.fmt === "t" ? ' maxlength="200" class="tx"' : ' inputmode="decimal"') + "</td>";
  }
  const nameIn = (s, a, lab, tag) => { const c = B0.cells[s][a], id = s + "!" + a; return c.nm === 2 ? "<th scope=" + tag + ' class="nm">' + inp("n:" + id, name(id), "Name: " + lab) + "</th>" : "<th scope=" + tag + ' data-a="' + esc(id) + '"></th>'; };
  const lbl = s => esc(cur(st.l[s] || s));
  function block(s, t) {
    const ed = t.rows.some(r => r.a && [].concat(r.a).some(a => a && B0.cells[s][a].inp)); let h = "<h3>" + lbl(t.title) + (ed ? "" : " <small>calculated</small>") + '</h3><div class="scroll"><table class="gt rp">';
    if (t.k === "inputs") h += "<tbody>" + t.rows.map(r => "<tr>" + (r.nm ? nameIn(s, r.nm.a, r.label, "row") : '<th scope="row">' + lbl(r.label) + "</th>") + cell(s, r.a, r.label) + (r.note ? '<td class="tt l">' + esc(r.note) + "</td>" : "") + "</tr>").join("") + "</tbody>";
    else if (t.k === "across") h += "<thead><tr><td></td>" + t.heads.map(z => nameIn(s, z.a, z.s, "col")).join("") + (t.tot ? "<th>" + t.tot + "</th>" : "") + "</tr></thead><tbody>" + t.rows.map(r => "<tr" + (/[sk]/.test(r.style) ? ' class="tot"' : "") + ">" + (r.nm ? nameIn(s, r.nm.a, r.label, "row") : '<th scope="row">' + lbl(r.label) + "</th>") + r.a.map((a, i) => cell(s, a, r.label + ", " + (t.heads[i] ? t.heads[i].s : ""))).join("") + (t.tot ? cell(s, r.t) : "") + "</tr>").join("") + "</tbody>";
    else h += "<thead><tr><th>" + esc(t.head) + "</th>" + t.cols.map(c => "<th" + (c.fmt === "t" ? ' class="l"' : "") + ">" + lbl(c.h) + "</th>").join("") + "</tr></thead><tbody>" + t.rows.map(r => "<tr" + (r.sum ? ' class="tot"' : "") + ">" + (r.nm ? nameIn(s, r.nm.a, r.label, "row") : '<th scope="row">' + lbl(r.label) + "</th>") + r.a.map((a, i) => cell(s, a, r.label + ", " + t.cols[i].h)).join("") + "</tr>").join("") + "</tbody>";
    return h + "</table></div>";
  }
  const VIEW = {
    about: () => { const q = (k, l, n) => "<label>" + l + inp("m:" + k, k in st.m ? st.m[k] : M0[k], l) + (n ? "<small>" + n + "</small>" : "") + "</label>"; return '<div class="set">' + q("company", "Company name") + q("sector", "Business") + q("period", "Period of the report") + q("unit", "Money", "For example: US$ thousands. The sign on the pages changes with it") + '</div><p class="hint" style="margin-top:22px">Now open the other tabs and type over the numbers on cream. Grey numbers are calculated for you.</p><label class="chk"><input type="checkbox" id="bp-keep"' + (st.keep ? " checked" : "") + "> Keep the sample comments in the report, also with other numbers</label>"; },
    words: () => {
      let page = 0, h = '<p class="hint">Write your own words in any field. An empty field keeps the words you see in grey. Titles and comments in the report follow your numbers. Comments marked “sample” tell the story of the made-up company, so they leave the PDF when you change numbers.</p>';
      units.forEach(u => { if (u.page !== page) { page = u.page; h += "<h3>Page " + page + ": " + esc(u.part) + "</h3>"; } h += '<div class="wr" data-k="' + esc(u.key) + '">' + txt(u.key.replace(/^Page \d+ /, "") + (u.off ? " (sample)" : ""), "w:" + u.key, st.w[u.key] || "", u.off ? " off" : "") + (u.off ? '<button type="button" class="lnk" data-keep="' + esc(u.key) + '">Use these words</button>' : "") + "</div>"; });
      return h + '<h3 id="bp-labels">Headings and labels</h3><p class="hint">These words stand above tables and charts. Change one here and it changes everywhere in the report.</p>' + labels.map(l => '<div class="wr" data-l="' + esc(l) + '">' + txt(l, "l:" + l, st.l[l] || "", DATED.test(l) && b.changed ? " off" : "") + "</div>").join("");
    }
  };
  const DATED = /\b(January|February|March|April|May|June|July|August|September|October|November|December|20[2-4]\d|[Ww]eek \d+)\b/;
  function calc() {
    all($("bp-grid"), "[data-a]").forEach(td => { const [s, a] = at(td.getAttribute("data-a")), c = b.cells[s][a]; let v = b.get(s, a); if (v instanceof Packs.Err) v = "–"; td.textContent = c.fmt === "t" ? v || "" : cur(KIT.show(v === null ? 0 : v, c.fmt)); });
    if (tab === "words") all($("bp-grid"), ".wr").forEach(d => { const k = d.getAttribute("data-k"), t = d.querySelector("textarea"), u = k && units.find(z => z.key === k), w = k ? u ? u.say : "" : cur(d.getAttribute("data-l")); if (t.placeholder !== w) t.placeholder = w; t.style.height = "auto"; if (t.value === "") { t.value = w; t.style.height = t.scrollHeight + 2 + "px"; t.value = ""; } else t.style.height = t.scrollHeight + 2 + "px"; });
  }
  function grid() {
    const g = $("bp-grid"), s = SH.find(z => z.name === tab); g.innerHTML = s ? '<p class="hint">' + esc(s.note) + "</p>" + s.blocks.map(t => block(s.name, t)).join("") : VIEW[tab](); g.scrollTop = 0;
    all(root, "[role=tab]").forEach(t => { const on = t.getAttribute("data-tab") === tab; t.setAttribute("aria-selected", on); t.tabIndex = on ? 0 : -1; if (on) g.setAttribute("aria-labelledby", t.id); }); calc();
  }

  /* ---------- the pages and their words ---------- */
  const UNIT = "h2,main>p:not(.key),.note,.say,.cap,.box h3,.box p,.box li,.box dd,.steps b,.steps p,.gr>b,.gr>span,.gr .wks,.txt tbody th,.txt tbody td,td.l", NOT = ".tick,.key,.mini p,.mini b,.mini span", HEAD = "h2,h3,.steps b,.gr>b,th", own = e => e.matches(HEAD);
  const textNodes = e => { const o = [], w = document.createTreeWalker(e, 4); while (w.nextNode()) o.push(w.currentNode); return o; };
  const left = e => { const c = e.cloneNode(true); all(c, ".off,.tick,.subh,dt,.gh").forEach(z => z.remove()); return c; };
  // gives the sections of the report with the visitor's words in place, and the list of words
  function prepare(bk, s, pdf) {
    const t = document.createElement("template"), U = [], L = new Set(), known = new Set(); t.innerHTML = bk.html; const S = [...t.content.querySelectorAll("section")]; for (const k in bk.byName) { known.add(k); bk.byName[k].forEach(q => { if (q.w) known.add(q.w.replace(/\u2061/g, "")); }); }
    S.forEach((sec, i) => {
      const page = i + 1, cov = sec.matches(".cover"), img = sec.querySelector("img"), co = s.m.company != null ? s.m.company || "My company" : M0.company, unit = s.m.unit != null ? s.m.unit : M0.unit;
      if (logo) { img.src = logo; img.alt = co; img.className = "lg"; } else if (bk.own) { if (cov) img.remove(); else { const n = document.createElement("span"); n.className = "nm"; n.textContent = co.length > 36 ? co.slice(0, 35) + "…" : co; img.replaceWith(n); } }
      if (cov) { const ps = all(sec, ".tx>p"); ps[ps.length - 1].textContent = ["sector", "period"].map(k => s.m[k] != null ? s.m[k] : M0[k]).filter(Boolean).join(". "); if (bk.own) { sec.querySelector(".smp").remove(); sec.querySelector(".lic").textContent = (unit ? unit + ". " : "") + "Made with the free report packs at marginovaai.com"; if (!img.isConnected && !logo) sec.classList.add("nolg"); } return; }
      if (bk.own) { const f = all(sec, "footer>span"); f[0].textContent = ""; f[1].textContent = co + (unit ? ". " + unit : ""); }
      const main = sec.querySelector("main"), part = (sec.querySelector("nav .on") || {}).lastChild, no = new Map(), count = (e, q, root) => { let k = no.get(root); if (!k) no.set(root, k = new Map()); if (!k.has(e)) k.set(e, [...root.querySelectorAll(q)].indexOf(e) + 1); return k.get(e); };
      const seen = new Map(), nth = k => { const v = (seen.get(k) || 0) + 1; seen.set(k, v); return v; }, mine = [];
      for (const e of all(sec, UNIT)) {
        if (e.closest(NOT) || e.parentElement.closest("p,.box li,dd") || e.querySelector("svg") && !e.matches("h3") || e.matches(".box *") && e.querySelector("table,ul,ol,dl")) continue; const live = e.innerHTML.includes(OK), tr = e.closest("tr"), tbl = e.closest("table");
        if (e.matches("td.l") && !tbl.matches(".txt") && !(e.querySelector(".smp") || e.matches(".smp"))) continue; if (e.matches(".txt td,.txt th") && tr.matches(".sum")) continue;
        const box = e.closest(".box"), li = e.closest(".steps li"), gr = e.closest(".gr"), p = "Page " + page + " ", wks = e.matches(".wks"); let key;
        if (e.matches("h2")) key = p + "title"; else if (tr) key = p + "table " + count(tbl, "table", main) + " row " + count(tr, "tbody tr", tbl) + " cell " + (e.cellIndex + 1); else if (gr) key = p + "action " + count(gr, ".gr", main) + " " + (e.matches("b") ? "name" : wks ? "time" : e === gr.lastElementChild ? "result" : "owner"); else if (li) key = p + "step " + count(li, ".steps li", main) + (e.matches("b") ? " heading" : " text");
        else if (box) { const k = p + "box " + count(box, ".box", main); key = k + (e.matches("h3") ? " heading" : e.matches("dd") ? [" worth", " other option", " owner"][nth(k + "d") - 1] || " line" : " line " + nth(k)); } else { const k = p + (e.matches(".note") ? "note" : "text"), v = nth(k); key = k + (v > 1 ? " " + v : ""); }
        const g = wks ? e.querySelector(".g") : null, c = g && /(\d+)\s*\/\s*(\d+)/.exec(g.style.gridColumn), icon = e.querySelector(".st"); let say = wks ? c ? c[1] + " to " + (c[2] - 1) : "" : textNodes(e).filter(z => !icon || !icon.contains(z)).map(z => z.data).join("").replace(/[\u2061-\u2064]/g, "").trim();
        const mineW = s.w[key]; if (mineW) { if (wks) { const q = /(\d+)\D+(\d+)|(\d+)/.exec(mineW); if (q && g) g.style.gridColumn = (q[1] || q[3]) + "/" + (Math.max(+(q[2] || q[3]), +(q[1] || q[3])) + 1); } else { e.textContent = mineW; if (icon) e.append(icon); } } else if (!say) continue;
        const u = { key, page, part: part ? part.data.replace(/[\u2061-\u2064]/g, "") : "", el: e, say, live, mine: !!mineW, head: own(e), grp: tr || gr || li || box }; e.setAttribute("data-u", U.length); U.push(u); mine.push(u);
      }
      // comments of the sample stay behind when the numbers are the visitor's
      if (bk.changed && !s.keep) {
        for (const u of mine) if (!u.head && !u.live && !u.mine) { u.off = 1; u.el.classList.add("off"); }
        const groups = [...new Set(mine.map(u => u.grp).filter(Boolean))].sort((x, y) => x.contains(y) ? 1 : y.contains(x) ? -1 : 0);
        for (const g of groups) { const z = mine.filter(u => u.grp === g), body = z.filter(u => !u.head); if (!body.length || body.some(u => !u.off) || z.some(u => u.head && u.mine)) continue; const c = left(g); z.filter(u => u.head).forEach((u, i) => { const q = c.querySelector('[data-u="' + u.el.getAttribute("data-u") + '"]'); if (q) q.remove(); }); all(c, ".box>i").forEach(q => q.remove()); if (c.querySelector("svg") || c.querySelector("td:not(:empty)") && !g.matches("tr") || g.matches("tr") && [...c.cells].some(q => q.textContent.trim()) || !g.matches("tr") && c.textContent.trim()) continue; g.classList.add("off"); z.forEach(u => { u.off = 1; }); }
        all(main, "table.txt,.gantt,.steps,.dec").forEach(z => { const r = all(z, z.matches("table") ? "tbody tr" : z.matches(".gantt") ? ".gr" : z.matches(".steps") ? "li" : ".box"); if (r.length && r.every(q => q.matches(".off"))) z.classList.add("off"); });
        all(main, ".subh").forEach(z => { const n = z.nextElementSibling; if (n && (n.matches(".off") || n.querySelector(".off") && !left(n).querySelector("svg") && !left(n).textContent.replace(/[\s\u2061-\u2064]/g, ""))) z.classList.add("off"); });
        const c = left(main); if (!c.querySelector("svg") && !c.textContent.replace(/[\s\u2061-\u2064]/g, "")) sec.setAttribute("data-empty", "");
      }
      for (const z of all(main, "th,td,.subh,.tile p,.tile span,.key span,.gh b,.gh span,.mini p,.mini span")) if (!z.closest("[data-u]") && !z.closest("svg")) for (const q of textNodes(z)) { const w = q.data.replace(/[\u2061-\u2064]/g, "").trim(); if (!/[A-Za-z]{2}/.test(w) || known.has(w) || z.closest(".st")) continue; if (T0 && T0.has(w) && (!/\d/.test(w) || DATED.test(w))) { L.add(w); if (s.l[w]) q.data = s.l[w]; } else if (!T0) L.add(w); }
      for (const q of textNodes(sec)) if (/[\u2061-\u2064]/.test(q.data)) q.data = q.data.replace(/[\u2061-\u2064]/g, "");
    });
    if (!pdf) return { S, U, L: [...L] };
    // the PDF: without the comments of the sample, and without pages that held nothing else
    const keep = S.filter(z => !z.hasAttribute("data-empty")), parts = keep.slice(1).map(z => [...z.querySelectorAll("nav a")].findIndex(a => a.matches(".on")));
    keep.forEach((z, i) => { all(z, ".off").forEach(e => { if (e.matches("td,th")) e.textContent = ""; else e.remove(); }); if (!i) return; z.querySelector("footer>b").textContent = i + 1; let k = 0; [...z.querySelectorAll("nav a")].forEach((a, j) => { if (!parts.includes(j)) a.remove(); else a.querySelector("i").textContent = ++k; }); });
    return { S: keep, out: S.length - keep.length };
  }
  // tables use the free space of their page, and a full page gets a little smaller
  function fit(sec) {
    const main = sec.querySelector("main"); if (!main) return; const k = sec.getBoundingClientRect().width / 1280, free = () => (sec.querySelector("footer").getBoundingClientRect().top - main.getBoundingClientRect().bottom) / k; if (!k) return;
    const c = all(main, "table:not(.fix) th, table:not(.fix) td"), pad = c.map(e => parseFloat(getComputedStyle(e).paddingTop)), set = j => c.forEach((e, i) => { e.style.paddingTop = e.style.paddingBottom = pad[i] + j + "px"; });
    if (c.length && free() > 22) { let j = 1; for (; j <= 11; j++) { set(j); if (free() < 22) break; } set(j > 11 ? 11 : j - 1); }
    let z = 1; while (free() < 5 && z > .5) { z -= .03; main.style.transformOrigin = "0 0"; main.style.width = 100 / z + "%"; main.style.transform = "scale(" + z + ")"; } sec.setAttribute("data-z", z);
  }

  /* ---------- the report beside the table ---------- */
  const host = document.createElement("div"), sh = host.attachShadow({ mode: "open" }), CSS = '<link rel="stylesheet" href="' + esc(file("css")) + '">';
  const MORE = ".doc{margin:0}section{transform-origin:0 0}header .lg{height:34px;max-width:220px;object-fit:contain}.cover>img.lg{width:auto;height:84px;max-width:340px;object-fit:contain;background:#fff;border-radius:10px;padding:12px 16px;margin-left:0}.nolg .tx{margin-top:150px!important}.pg{position:relative;width:100%;aspect-ratio:16/9;overflow:hidden;border:1px solid #D5DEF3;border-radius:10px;box-shadow:0 8px 24px #1a3f991a;background:#fff}.pg section{transform:scale(var(--k,.5))}.pg [data-u]{cursor:pointer;border-radius:3px}.pg [data-u]:hover{outline:2px solid #A9BDEB;outline-offset:2px}.pg .off:not(.off .off){opacity:.36}.li{scroll-margin-top:70px;margin-bottom:22px}.li>p{font:400 15px/1.4 Figtree,sans-serif;color:#46527A;margin-top:8px}.smp{text-decoration:none}main svg{overflow:visible}@media(prefers-reduced-motion:no-preference){.hit{animation:h 1.1s ease-out}@keyframes h{0%{border-color:#F0AE1B;box-shadow:0 0 0 4px #F0AE1B}}}";
  const doc_ = document.createElement("div"); doc_.className = "doc"; sh.innerHTML = CSS + "<style>" + MORE + "</style>"; sh.append(doc_);
  const visible = () => host.clientWidth > 0, fitAll = () => { if (!visible() || !root.hasAttribute("data-css")) return; doc_.style.setProperty("--k", host.clientWidth / 1280); all(doc_, "section:not([data-z]):not(.cover)").forEach(fit); };
  function draw() {
    b = Packs.build(slug, st, A); const unit = st.m.unit || "", key = "u" + unit; if (T0cur !== key) { T0 = null; T0 = new Set(prepare(Packs.build(slug, { m: unit ? { unit } : {} }, A), fresh()).L); T0cur = key; }
    const r = prepare(b, st); secs = r.S; units = r.U; labels = r.L; const art = secs.map(s => s.outerHTML), same = old.length === art.length;
    if (!same) { doc_.innerHTML = art.map((a, i) => '<div class="li" id="p' + i + '"><div class="pg">' + a + "</div><p hidden>This page holds only comments of the sample, so your PDF leaves it out. Click a comment to write your own.</p></div>").join(""); $("bp-jump").innerHTML = b.pages.reduce((h, p, i) => h + '<option value="' + (i + 1) + '">' + (i + 2) + ". " + esc(p[0].replace(/[\u2061-\u2064]/g, "").replace(/&amp;/g, "&")) + "</option>", '<option value="0">1. Cover</option>'); }
    else art.forEach((a, i) => { if (a === old[i]) return; const g = doc_.children[i].firstChild; g.innerHTML = a; g.classList.remove("hit"); void g.offsetWidth; g.classList.add("hit"); });
    secs.forEach((s, i) => { doc_.children[i].lastChild.hidden = !s.hasAttribute("data-empty"); }); old = art; fitAll(); checks(); calc(); $("bp-count").textContent = secs.length + " pages"; try { sessionStorage.setItem(KEY, JSON.stringify({ s: st, l: logo })); } catch (e) {}
  }
  function checks() {
    const bad = b.result.filter(r => !r[1]).map(r => ["Look at this: " + r[0], sheetOf(r[0])]), tips = [], n = Object.values(B0.cells).reduce((t, c) => t + Object.values(c).filter(q => q.inp).length, 0), k = Object.keys(st.v).length; if (b.fail) bad.push(["A page needs more numbers before it can be drawn", "about"]);
    if (k && k < n) tips.push([n - k + " of " + n + " numbers are still from the sample", SH[0].name]); const off = units.filter(u => u.off && !u.head).length; if (off) tips.push([off + (off === 1 ? " comment belongs" : " comments belong") + " to the sample and " + (off === 1 ? "is" : "are") + " not in your PDF", "words"]);
    const dated = st.m.period != null ? labels.filter(l => DATED.test(l) && !st.l[l]) : []; if (dated.length) tips.push([dated.length + (dated.length === 1 ? " heading names" : " headings name") + " a month or year of the sample, such as “" + dated[0] + "”", "labels"]);
    const c = $("bp-check"); c.className = "bp-check" + (bad.length ? " bad" : ""); $("bp-say").textContent = bad.length ? bad.length + (bad.length === 1 ? " thing to look at" : " things to look at") : b.changed ? "All checks passed" + (tips.length ? ". " + tips.length + (tips.length === 1 ? " tip" : " tips") : "") : "This is the sample. Change any number on cream";
    $("bp-list").innerHTML = bad.concat(tips).map(x => '<li><button type="button" class="lnk" data-go="' + esc(x[1]) + '">' + esc(x[0]) + "</button></li>").join(""); $("bp-list").hidden = !(bad.length + tips.length); if (bad.length && !c.hasAttribute("data-seen")) { c.open = true; c.setAttribute("data-seen", ""); } if (!bad.length) c.removeAttribute("data-seen");
  }
  const sheetOf = t => { const f = (B0.checks.find(c => c[0] === t) || [])[1] || "", k = (/\[(\w+?)(?:_t)?[\]:@#!]/.exec(f) || [])[1], v = B0.reg[k]; return v && SH.some(s => s.name === v.sheet) ? v.sheet : SH[0].name; };
  const later = () => { clearTimeout(timer); timer = setTimeout(draw, 160); }, remember = s => { past.push(s); if (past.length > 60) past.shift(); $("bp-undo").disabled = false; }, keep = () => remember(JSON.stringify(st));
  function say(t, bad) { const m = $("bp-msg"); m.textContent = t; m.className = "bp-msg" + (bad ? " bad" : ""); m.hidden = !t; }
  function load(s, msg, bad) { keep(); st = s; draw(); grid(); say(msg, bad); }

  /* ---------- typing, arrows and pasting from Excel ---------- */
  const g = $("bp-grid");
  root.addEventListener("focusin", e => { const p = e.target.getAttribute && e.target.getAttribute("data-p"); if (!p) return; e.target.was = JSON.stringify(st); if (p.slice(0, 2) === "v:" && !isText(p.slice(2))) e.target.select(); });
  root.addEventListener("input", e => { const t = e.target, p = t.getAttribute("data-p"); if (!p) return; if (t.was) { remember(t.was); t.was = null; } const ok = enter(p, t.value); t.setAttribute("aria-invalid", !ok); t.title = ok ? "" : "This is not a number"; later(); });
  root.addEventListener("change", e => { const t = e.target, p = t.getAttribute("data-p"); if (t.id === "bp-keep") { keep(); st.keep = t.checked; draw(); return; } if (p && p.slice(0, 2) === "v:" && !isText(p.slice(2)) && t.getAttribute("aria-invalid") !== "true") t.value = show(val(p.slice(2)), cellOf(B0, p.slice(2)).fmt); });
  g.addEventListener("keydown", e => {
    const t = e.target; if (t.tagName !== "INPUT" || !/^(Enter|ArrowUp|ArrowDown|ArrowLeft|ArrowRight)$/.test(e.key) || e.isComposing) return; const td = t.closest("td,th"); if (!td) return; const full = t.selectionStart === 0 && t.selectionEnd === t.value.length; let to = null;
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") { const l = e.key === "ArrowLeft"; if (!full && !(t.selectionStart === t.selectionEnd && t.selectionStart === (l ? 0 : t.value.length))) return; for (let s = td; (s = l ? s.previousElementSibling : s.nextElementSibling) && !to;) to = s.querySelector("input"); }
    else { const up = e.key === "ArrowUp" || e.shiftKey, rows = [...td.closest("table").rows]; for (let i = rows.indexOf(td.parentNode) + (up ? -1 : 1); rows[i] && !to; i += up ? -1 : 1) to = rows[i].cells[td.cellIndex] && rows[i].cells[td.cellIndex].querySelector("input"); }
    if (to) { e.preventDefault(); to.focus(); to.scrollIntoView({ block: "nearest", inline: "nearest" }); } else if (e.key === "Enter") e.preventDefault();
  });
  g.addEventListener("paste", e => {
    const t = e.target, text = (e.clipboardData || window.clipboardData).getData("text"); if (t.tagName !== "INPUT" || !t.closest("td,th") || !/[\t\n]/.test(text.replace(/\r?\n$/, ""))) return; e.preventDefault(); keep();
    const rows = text.replace(/\r/g, "").replace(/\n$/, "").split("\n").map(r => r.split("\t")), td = t.closest("td,th"), tr = [...td.closest("table").rows], r0 = tr.indexOf(td.parentNode); let bad = 0, n = 0, out = 0;
    rows.forEach((r, i) => r.forEach((v, j) => { const c = tr[r0 + i] && tr[r0 + i].cells[td.cellIndex + j], x = c && c.querySelector("[data-p]"); if (!x) { if (v.trim() && !(c && c.hasAttribute("data-a"))) out++; return; } if (enter(x.getAttribute("data-p"), v.trim())) n++; else bad++; }));
    const p = t.getAttribute("data-p"), y = g.scrollTop; draw(); grid(); g.scrollTop = y; const back = all(g, "[data-p]").find(z => z.getAttribute("data-p") === p); if (back) back.focus(); say(n + " cells pasted." + (bad ? " " + bad + " were not numbers, so they are empty." : "") + (out ? " Some cells did not fit in the table." : ""), bad || out);
  });
  const side = s => { root.setAttribute("data-show", s); all(root, "[data-side]").forEach(x => x.setAttribute("aria-pressed", x.getAttribute("data-side") === s)); fitAll(); };
  root.addEventListener("click", e => {
    const x = e.target.closest("button"); if (!x) return; const go = x.getAttribute("data-tab") || x.getAttribute("data-go"), kp = x.getAttribute("data-keep");
    if (kp) { const u = units.find(z => z.key === kp); keep(); if (u) st.w[kp] = u.say; draw(); const y = g.scrollTop; grid(); g.scrollTop = y; return; }
    if (go) { tab = go === "labels" ? "words" : go; side("in"); grid(); if (x.hasAttribute("data-go")) { const f = all(root, "[role=tab]").find(z => z.getAttribute("data-tab") === tab); f.focus(); f.scrollIntoView({ block: "nearest", inline: "nearest" }); if (go === "labels") $("bp-labels").scrollIntoView(); } return; } if (x.hasAttribute("data-side")) side(x.getAttribute("data-side"));
  });
  root.querySelector("[role=tablist]").addEventListener("keydown", function (e) { if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return; const l = [...this.children], i = (l.indexOf(document.activeElement) + (e.key === "ArrowRight" ? 1 : l.length - 1)) % l.length; l[i].click(); l[i].focus(); });
  doc_.addEventListener("click", e => { const x = e.target.closest("[data-u]"); if (!x) return; const u = units[+x.getAttribute("data-u")]; if (!u) return; tab = "words"; side("in"); grid(); const t = all(g, "textarea").find(z => z.getAttribute("data-p") === "w:" + u.key); if (t) { t.scrollIntoView({ block: "center" }); t.focus(); } });
  $("bp-jump").addEventListener("change", function () { const li = doc_.children[+this.value], box = $("bp-pack"); side("out"); if (box.scrollHeight > box.clientHeight + 4) box.scrollTop += li.getBoundingClientRect().top - box.getBoundingClientRect().top - box.querySelector(".bp-bar").offsetHeight - 2; else window.scrollTo(0, window.scrollY + li.getBoundingClientRect().top - 150); });
  $("bp-undo").addEventListener("click", function () { const s = past.pop(); this.disabled = !past.length; if (s) { st = JSON.parse(s); draw(); grid(); say("The last change is undone."); } });
  $("bp-empty").addEventListener("click", () => { const s = fresh(); s.m = { company: "My company", sector: "", period: "" }; for (const sh_ in B0.cells) for (const a in B0.cells[sh_]) { const c = B0.cells[sh_][a]; if (c.inp && c.v !== null && c.v !== "") s.v[sh_ + "!" + a] = c.fmt === "t" ? "" : null; } tab = "about"; load(s, "The table is empty. Start with About, or upload your Excel file. Undo brings the numbers back."); });
  $("bp-sample").addEventListener("click", () => load(fresh(), "The sample is back. Undo brings your numbers back."));

  /* ---------- Excel out ---------- */
  let libs = {}; const script = (k, get) => libs[k] || (libs[k] = new Promise((ok, no) => { const s = document.createElement("script"); s.src = file(k); s.onload = () => ok(get()); s.onerror = () => { delete libs[k]; no(); }; document.head.appendChild(s); })), zipper = () => script("zip", () => window.fflate);
  const NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main", xml = u8 => new DOMParser().parseFromString(fflate.strFromU8(u8), "application/xml"), kids = (n, t) => [...n.getElementsByTagNameNS("*", t)];
  function sheets(zip) {
    const rel = {}, out = {}, wb = zip["xl/workbook.xml"], rf = zip["xl/_rels/workbook.xml.rels"]; if (!wb || !rf) return null;
    kids(xml(rf), "Relationship").forEach(r => { const t = r.getAttribute("Target"); rel[r.getAttribute("Id")] = t[0] === "/" ? t.slice(1) : "xl/" + t.replace(/^\.\//, ""); });
    kids(xml(wb), "sheet").forEach(s => { let id = s.getAttribute("r:id"); if (!id) for (const a of s.attributes) if (a.localName === "id") id = a.value; out[s.getAttribute("name")] = rel[id]; }); return out;
  }
  const META = { C4: "company", C5: "sector", C6: "period", C7: "unit" };
  async function excel() {
    const [, buf] = await Promise.all([zipper(), fetch(file("xlsx"), { cache: "no-cache" }).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); })]), zip = fflate.unzipSync(new Uint8Array(buf)), at_ = sheets(zip), W = {};
    for (const s in at_) W[s] = {}; for (const s in b.cells) for (const a in b.cells[s]) { const c = b.cells[s][a]; if (c.f !== undefined) { const v = b.get(s, a); W[s][a] = { f: 1, v: v instanceof Packs.Err ? { err: v.t } : v }; } else if (c.inp || c.nm === 2) W[s][a] = { v: c.v }; else if (c.fix && b.cur && typeof c.v === "string") W[s][a] = { v: b.cur(c.v) }; }
    b.result.forEach((r, i) => { W.Checks["C" + (6 + i)] = { f: 1, v: r[1] ? "OK" : "CHECK" }; }); const good = b.result.every(r => r[1]) ? "OK" : "CHECK"; W.Checks["C" + (6 + b.result.length)] = { f: 1, v: good };
    for (const a in META) W["Read me"][a] = { v: META[a] in st.m ? st.m[META[a]] : M0[META[a]] }; if (b.own) { W["Read me"].B9 = { v: "Your report" }; W["Read me"].C9 = { v: "You changed the sample. Look for numbers that still belong to it." }; }
    let r = 5; const line = (p, c, d) => { if (r > 204) return; W.Words["B" + r] = { v: p }; W.Words["C" + r] = { v: c }; W.Words["D" + r] = { v: d || "" }; r++; }; units.forEach(u => line(u.key + (u.off ? " (sample)" : ""), u.say, st.w[u.key])); labels.forEach(l => line("Label", l, st.l[l]));
    for (const s in at_) { const doc = xml(zip[at_[s]]); for (const c of kids(doc, "c")) {
      const w = W[s][c.getAttribute("r")] || (s === "Read me" && kids(c, "f")[0] ? { f: 1, v: good } : null); if (!w) continue; const f = kids(c, "f")[0], v = w.v; while (c.firstChild) c.removeChild(c.firstChild); c.removeAttribute("t"); if (w.f && f) c.appendChild(f); if (v === null || v === undefined || v === "" && !w.f) continue;
      const put = t => { const n = doc.createElementNS(NS, "v"); n.textContent = t; c.appendChild(n); };
      if (typeof v === "number") put(String(v)); else if (v && v.err) { c.setAttribute("t", "e"); put(v.err); } else if (w.f) { c.setAttribute("t", "str"); put(String(v)); } else { c.setAttribute("t", "inlineStr"); const is = doc.createElementNS(NS, "is"), t = doc.createElementNS(NS, "t"); t.textContent = String(v).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, ""); t.setAttribute("xml:space", "preserve"); is.appendChild(t); c.appendChild(is); } }
      zip[at_[s]] = fflate.strToU8(new XMLSerializer().serializeToString(doc)); }
    return new Blob([fflate.zipSync(zip, { level: 6 })], { type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" });
  }

  /* ---------- Excel in ---------- */
  const HELP = " Download the Excel file of this pack, type in its yellow cells and upload that file.", MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");
  function readExcel(buf) {
    const u = new Uint8Array(buf), stop = t => { const e = new Error(t); e.ours = 1; throw e; }; let total = 0, zip; if (u[0] === 0xD0 && u[1] === 0xCF) stop("This file has a password or is in the old .xls format. Save it as .xlsx without a password, then upload it again."); if (u[0] !== 0x50 || u[1] !== 0x4B) stop("This is not an Excel file (.xlsx)." + HELP);
    try { zip = fflate.unzipSync(u, { filter: f => { total += f.originalSize; if (total > 6e7) throw new Error("big"); return /^xl\/(workbook\.xml|_rels\/|sharedStrings|worksheets\/)/.test(f.name); } }); } catch (e) { stop(e.message === "big" ? "This file is too large." + HELP : "We could not open this file. It may be damaged." + HELP); }
    const at_ = sheets(zip); if (!at_) stop("This is not an Excel file (.xlsx)." + HELP); const key = Object.keys(zip).find(f => /sharedStrings/i.test(f)), str = key ? kids(xml(zip[key]), "si").map(si => kids(si, "t").filter(t => t.parentNode.localName !== "rPh").map(t => t.textContent).join("")) : [], V = {}, F = {};
    const open = s => { V[s] = {}; F[s] = {}; if (at_[s] && zip[at_[s]]) kids(xml(zip[at_[s]]), "c").forEach(c => { const t = c.getAttribute("t"), v = kids(c, "v")[0], a = c.getAttribute("r"); if (kids(c, "f")[0]) F[s][a] = 1; if (t === "inlineStr") V[s][a] = kids(c, "t").map(x => x.textContent).join(""); else if (v && v.textContent !== "") V[s][a] = t === "s" ? str[+v.textContent] : t === "e" ? { err: v.textContent } : t === "str" ? v.textContent : t === "b" ? v.textContent === "1" : Number(v.textContent); }); };
    open("Read me"); const title = V["Read me"].B1, need = Object.keys(B0.cells); if (title && title !== M0.name) { const o = all(document, "#bp-others option").find(z => z.textContent === title); if (o) { const e = new Error("This is the file of another pack: " + title + "."); e.ours = 1; e.link = o.value; throw e; } }
    const gone = need.filter(s => !at_[s] || !zip[at_[s]]); if (gone.length === need.length) stop("This file does not use the layout of this pack." + HELP); if (gone.length) stop("The sheet “" + gone[0] + "” is missing from your file." + HELP); need.forEach(open); open("Words");
    const s1 = fresh(), bad = [], errs = []; let typed = 0; for (const a in META) { const k = META[a], v = V["Read me"][a]; if (v === undefined || v && v.err) { if (k !== "company") s1.m[k] = ""; } else if (dateText(v, M0[k]) !== M0[k]) s1.m[k] = dateText(v, M0[k]).slice(0, 120); }
    const c0 = Packs.money(M0.unit, s1.m.unit != null ? s1.m.unit : M0.unit) || (x => x), plain = x => String(x === undefined ? "" : x).toLowerCase().replace(/[^a-z]/g, "");
    need.forEach(s => { for (const a in B0.cells[s]) { const c = B0.cells[s][a]; if (c.fix && plain(V[s][a]) !== plain(c.v) && plain(V[s][a]) !== plain(c0(c.v))) errs.push(s + " " + a + " should say “" + c.v + "”"); } });
    if (errs.length) stop("Rows or columns have moved in your file: " + errs[0] + (errs.length > 1 ? ", and " + (errs.length - 1) + " more places" : "") + "." + HELP);
    need.forEach(s => { for (const a in B0.cells[s]) { const c = B0.cells[s][a], id = s + "!" + a, v = V[s][a]; if (c.f !== undefined) { if (c.nm) continue; if (v !== undefined && !F[s][a]) typed++; continue; }
      if (c.nm === 2) { const w = v === undefined || v && v.err ? "" : dateText(v, c.v); if (w !== String(c.v)) s1.n[id] = w.slice(0, 120); continue; } if (!c.inp) continue; if (v && v.err) { bad.push(s + " " + a); s1.v[id] = null; continue; }
      if (c.fmt === "t") { const w = v === undefined ? "" : dateText(v, c.v); if (w !== String(c.v)) s1.v[id] = w.slice(0, 200); continue; }
      if (typeof v === "string" && v && v === c.v) continue; let x = v === undefined || v === "" ? null : typeof v === "number" ? v : read(v); if (typeof v === "string" && typeof x === "number" && /%\s*$/.test(v)) x = round(x / 100, 8); if (x === undefined || typeof v === "boolean") { bad.push(s + " " + a); x = null; } if (x !== c.v && !(typeof x === "number" && typeof c.v === "number" && Math.abs(x - c.v) <= 1e-12 * Math.abs(x))) s1.v[id] = x; } });
    for (let r = 5; r < 400; r++) { const p = V.Words["B" + r], d = V.Words["D" + r]; if (p === undefined || d === undefined || d && d.err || !String(d).trim()) continue; if (p === "Label") s1.l[String(V.Words["C" + r])] = String(d).slice(0, 200); else s1.w[String(p).replace(/ \(sample\)$/, "")] = String(d).slice(0, 600); }
    return { st: s1, bad, typed };
  }
  // Excel turns “Jan 28” into a date
  function dateText(v, like) { if (typeof v === "number" && v > 20000 && v < 80000 && Number.isInteger(v) && !/^[\d.]+$/.test(String(like))) { const d = new Date(Math.round((v - 25569) * 864e5)); return /^\d/.test(String(like)) ? d.getUTCDate() + " " + MON[d.getUTCMonth()] : MON[d.getUTCMonth()] + " " + String(d.getUTCFullYear()).slice(2); } return String(v).trim(); }
  async function take(f) {
    if (!f) return; say("Reading " + f.name + "…"); if (f.size > 8e6) { say("This file is too large. The Excel file of this pack is under 1 MB." + HELP, 1); return; }
    try { await zipper(); const r = readExcel(await f.arrayBuffer()), some = a => a.slice(0, 6).join(", ") + (a.length > 6 ? " and " + (a.length - 6) + " more" : ""); st.keep && (r.st.keep = true); if (r.st.l && Object.keys(r.st.l).length) T0cur = null; load(r.st, f.name + " is in. The report now shows its numbers." + (r.bad.length ? " These cells are not numbers, so they are empty: " + some(r.bad) + "." : "") + (r.typed ? " You typed over " + r.typed + (r.typed === 1 ? " formula" : " formulas") + ". The report calculates those cells itself." : ""), r.bad.length); }
    catch (e) { say(e.ours ? e.message : "We could not read this file." + HELP, 1); if (e.link) { const a = document.createElement("a"); a.href = e.link; a.textContent = "Open that pack"; $("bp-msg").append(" ", a, " and upload the file there."); } }
  }
  $("bp-file").addEventListener("change", function () { take(this.files[0]); this.value = ""; });
  root.addEventListener("dragover", e => { if (e.dataTransfer && [...e.dataTransfer.types].includes("Files")) { e.preventDefault(); root.classList.add("drop-on"); } }); root.addEventListener("dragleave", e => { if (!root.contains(e.relatedTarget)) root.classList.remove("drop-on"); });
  root.addEventListener("drop", e => { root.classList.remove("drop-on"); if (e.dataTransfer.files.length) { e.preventDefault(); take(e.dataTransfer.files[0]); } });

  /* ---------- logo ---------- */
  $("bp-logo").addEventListener("change", function () {
    const f = this.files[0], self = this; if (!f) return; const u = URL.createObjectURL(f), im = new Image();
    im.onload = () => { const w = im.naturalWidth || 600, h = im.naturalHeight || 200, k = /svg/.test(f.type) ? 700 / Math.max(w, h) : Math.min(1, 700 / Math.max(w, h)), c = document.createElement("canvas"); c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k)); c.getContext("2d").drawImage(im, 0, 0, c.width, c.height); URL.revokeObjectURL(u); logo = c.toDataURL("image/png"); $("bp-nologo").hidden = false; draw(); say("Your logo is on every page."); };
    im.onerror = () => { URL.revokeObjectURL(u); say("We could not open this picture. Use a PNG, JPG or SVG file.", 1); }; im.src = u; self.value = "";
  });
  $("bp-nologo").addEventListener("click", function () { logo = null; this.hidden = true; draw(); say("The logo is removed."); });

  /* ---------- PDF: draws the pages as the browser shows them ---------- */
  const rgba = c => { const m = /rgba?\(([^)]+)\)/.exec(c || ""); if (!m) return null; const q = m[1].split(/[ ,/]+/).filter(Boolean).map(Number); if (q.length < 4) q.push(1); return q[3] ? q : null; };
  async function makePdf() {
    const [J, ...F] = await Promise.all([script("jspdf", () => window.jspdf.jsPDF)].concat(["h6", "h5", "b4", "b6"].map(k => fetch(file(k)).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }))));
    const d = new J({ unit: "pt", format: [960, 540], orientation: "landscape", compress: true, putOnlyUsedFonts: true }), K = .75; ["h6", "h5", "b4", "b6"].forEach((k, i) => { const u = new Uint8Array(F[i]); let s = ""; for (let j = 0; j < u.length; j += 8192) s += String.fromCharCode.apply(null, u.subarray(j, j + 8192)); d.addFileToVFS(k + ".ttf", btoa(s)); d.addFont(k + ".ttf", k, "normal"); });
    const r = prepare(b, st, true), paper = document.createElement("div"), ps = paper.attachShadow({ mode: "open" }); paper.style.cssText = "position:absolute;left:-20000px;top:0;width:1280px;height:0;overflow:hidden"; paper.setAttribute("aria-hidden", "true"); ps.innerHTML = CSS + "<style>" + MORE + "</style><div class='doc' style='width:1280px'></div>"; document.body.append(paper);
    try {
      const link = ps.querySelector("link"); if (!link.sheet) await new Promise(ok => { link.onload = link.onerror = ok; }); const D = ps.querySelector(".doc"); D.append(...r.S); await Promise.all(all(D, "img").map(i => i.decode().catch(() => 0))); await document.fonts.ready; all(D, "section").forEach(fit);
      const pics = {}; all(D, "section").forEach((s, i) => { if (i) d.addPage([960, 540], "landscape"); paint(d, s, K, pics); d.outline.add(null, (s.querySelector("h1,h2") || s).textContent, { pageNumber: i + 1 }); });
    } finally { paper.remove(); }
    const co = st.m.company != null ? st.m.company || "My company" : M0.company; d.setProperties({ title: M0.name + ", " + co, author: co, creator: "marginovaai.com" }); d.setLanguage("en"); return { blob: d.output("blob"), pages: r.S.length, out: r.out };
  }
  function paint(d, sec, K, pics) {
    const o = sec.getBoundingClientRect(), z = +sec.getAttribute("data-z") || 1, w = s => d.internal.write(s), N = v => (Math.round(v * 1000) / 1000).toString(), X = x => N((x - o.left) * K), Y = y => N(540 - (y - o.top) * K); let ga = 1;
    const op = a => { if (a !== ga) { d.setGState(new d.GState({ opacity: a, "stroke-opacity": a })); ga = a; } }, col = (c, s) => { w(c.slice(0, 3).map(v => N(v / 255)).join(" ") + (s ? " RG" : " rg")); };
    const box = (l, t, W, H, r) => { r = Math.min(r, W / 2, H / 2); if (r < .3) { w(X(l) + " " + Y(t + H) + " " + N(W * K) + " " + N(H * K) + " re"); return; } const k = r * .4477, R = l + W, Bt = t + H, c = (...q) => w(q.map((v, i) => i % 2 ? Y(v) : X(v)).join(" ") + " c"), ln = (x, y) => w(X(x) + " " + Y(y) + " l"); w(X(l + r) + " " + Y(t) + " m"); ln(R - r, t); c(R - k, t, R, t + k, R, t + r); ln(R, Bt - r); c(R, Bt - k, R - k, Bt, R - r, Bt); ln(l + r, Bt); c(l + k, Bt, l, Bt - k, l, Bt - r); ln(l, t + r); c(l, t + k, l + k, t, l + r, t); w("h"); };
    const width = (v, cap, join, dash) => { w(N(v * K) + " w"); w((cap || 0) + " J"); w((join || 0) + " j"); w("[" + (dash || []).map(q => N(q * K)).join(" ") + "] 0 d"); };
    // one run of words on one line
    function put(s, l, base, W, fs, fam, wt, c, more) {
      more = more || {}; const f = /Outfit/.test(fam) ? wt >= 580 ? "h6" : "h5" : wt >= 560 ? "b6" : "b4"; d.setFont(f, "normal"); d.setFontSize(fs * K); d.setCharSpace(0); const md = d.internal.getFont().metadata; op(c[3]);
      if ([...s].some(q => q !== "\u00a0" && !md.characterToGlyph(q.codePointAt(0)))) { const k = 4, cv = document.createElement("canvas"); cv.width = Math.ceil((W + 4) * k); cv.height = Math.ceil(fs * 1.7 * k); const x = cv.getContext("2d"); x.scale(k, k); x.font = wt + " " + fs + "px " + fam; x.fillStyle = "rgb(" + c.slice(0, 3) + ")"; const mw = x.measureText(s).width; x.translate(2, fs * 1.2); if (mw && W) x.scale(W / mw, 1); x.fillText(s, 0, 0); d.addImage(cv.toDataURL("image/png"), "PNG", (l - 2 - o.left) * K, (base - fs * 1.2 - o.top) * K, cv.width / k * K, cv.height / k * K); return; }
      const tw = d.getTextWidth(s), n = [...s].length; d.setCharSpace(W > 0 ? (W * K - tw) / n : 0); const px = (l - o.left) * K, py = (base - o.top) * K, opt = more.angle ? { angle: more.angle } : {};
      if (more.halo) { const h = rgba(more.halo); d.setDrawColor(h[0], h[1], h[2]); w("[] 0 d"); d.setLineWidth(more.hw * K); d.setLineJoin("round"); d.text(s, px, py, { ...opt, renderingMode: "stroke" }); } d.setTextColor(c[0], c[1], c[2]); d.text(s, px, py, { ...opt, renderingMode: "fill" }); d.setCharSpace(0);
    }
    const ASC = f => /Outfit/.test(f) ? [1, .26] : [.95, .25];
    function words(t, cs, sc) {
      const re = /[^\s\u200b]+/g, rg = document.createRange(), runs = []; let m; while ((m = re.exec(t.data))) { const parts = []; rg.setStart(t, m.index); rg.setEnd(t, m.index + m[0].length); let q = [...rg.getClientRects()].filter(v => v.width); if (!q.length) continue; if (new Set(q.map(v => Math.round(v.top))).size === 1) parts.push([m[0], q[0].left, q[q.length - 1].right, q[0].top, q[0].height]); else for (let i = 0; i < m[0].length; i++) { rg.setStart(t, m.index + i); rg.setEnd(t, m.index + i + 1); const v = rg.getBoundingClientRect(), e = parts[parts.length - 1]; if (e && Math.abs(e[3] - v.top) < 2) { e[0] += m[0][i]; e[2] = v.right; } else parts.push([m[0][i], v.left, v.right, v.top, v.height]); }
        parts.forEach((p, i) => { const e = runs[runs.length - 1]; if (e && !i && Math.abs(e[3] - p[3]) < 2) { e[0] += " " + p[0]; e[1] = Math.min(e[1], p[1]); e[2] = Math.max(e[2], p[2]); } else runs.push(p); }); }
      const c = rgba(cs.color); if (!c) return; const fs = parseFloat(cs.fontSize) * sc, [a, de] = ASC(cs.fontFamily); runs.forEach(p => put(p[0], p[1], p[3] + (p[4] - (a + de) * fs) / 2 + a * fs, p[2] - p[1], fs, cs.fontFamily, +cs.fontWeight, c));
    }
    function shape(e, op0) {
      const cs = getComputedStyle(e), m = e.getScreenCTM(), k = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)), P = (x, y) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f], at1 = n => parseFloat(e.getAttribute(n)) || 0, q = op0 * +cs.opacity, tg = e.tagName;
      if (tg === "g") { [...e.children].forEach(c => shape(c, q)); return; }
      if (tg === "text") { const s = e.textContent; if (!s.trim()) return; const c = rgba(cs.fill); if (!c) return; c[3] *= q; const fs = parseFloat(cs.fontSize) * k, W = e.getComputedTextLength() * k, an = { middle: .5, end: 1 }[cs.textAnchor] || 0, [x, y] = P(at1("x"), at1("y")), ux = m.a / k, uy = m.b / k; put(s.trim(), x - ux * W * an, y - uy * W * an, W, fs, cs.fontFamily, +cs.fontWeight, c, { angle: -Math.atan2(uy, ux) * 180 / Math.PI, halo: cs.stroke !== "none" && rgba(cs.stroke) ? cs.stroke : null, hw: parseFloat(cs.strokeWidth) * k }); return; }
      const fl = rgba(cs.fill), sk = rgba(cs.stroke), sw = parseFloat(cs.strokeWidth) * k, draw1 = () => {
        if (tg === "rect") { const [x, y] = P(at1("x"), at1("y")), W = at1("width") * k, H = at1("height") * k; if (W <= 0 || H <= 0) return false; box(x, y, W, H, at1("rx") * k); }
        else if (tg === "circle") { const [x, y] = P(at1("cx"), at1("cy")), r = at1("r") * k; if (!(r > 0)) return false; box(x - r, y - r, 2 * r, 2 * r, r); }
        else if (tg === "line") { const a = P(at1("x1"), at1("y1")), c = P(at1("x2"), at1("y2")); w(X(a[0]) + " " + Y(a[1]) + " m"); w(X(c[0]) + " " + Y(c[1]) + " l"); }
        else if (tg === "path") { const tk = (e.getAttribute("d") || "").match(/[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?/g) || []; let i = 0, cmd = "", x = 0, y = 0, sx = 0, sy = 0, any = false; while (i < tk.length) { if (/[A-Za-z]/.test(tk[i])) cmd = tk[i++]; const C = cmd.toUpperCase(), rel = cmd !== C; if (C === "Z") { w("h"); x = sx; y = sy; continue; } const n = () => +tk[i++]; if (C === "H") x = n() + (rel ? x : 0); else if (C === "V") y = n() + (rel ? y : 0); else if (C === "M" || C === "L") { const a = n(), c = n(); x = a + (rel ? x : 0); y = c + (rel ? y : 0); } else return false; if (isNaN(x + y)) return false; const p = P(x, y); w(X(p[0]) + " " + Y(p[1]) + (C === "M" ? " m" : " l")); any = true; if (C === "M") { sx = x; sy = y; cmd = rel ? "l" : "L"; } } return any; } else return false; return true; };
      if (fl) { const a = fl[3] * q * +cs.fillOpacity; if (a > 0) { op(a); col(fl); if (draw1()) w("f"); } } if (sk && sw > 0) { const a = sk[3] * q * +cs.strokeOpacity; if (a > 0) { op(a); col(sk, 1); width(sw, { round: 1, square: 2 }[cs.strokeLinecap], { round: 1, bevel: 2 }[cs.strokeLinejoin], cs.strokeDasharray === "none" ? [] : cs.strokeDasharray.split(/[ ,]+/).map(v => parseFloat(v) * k)); if (draw1()) w("S"); else w("n"); } }
    }
    (function walk(e, sc) {
      const cs = getComputedStyle(e); if (cs.display === "none" || cs.visibility === "hidden") return; const r = e.getBoundingClientRect(), tg = e.tagName.toLowerCase(), rad = Math.min(/%/.test(cs.borderTopLeftRadius) ? r.width : (parseFloat(cs.borderTopLeftRadius) || 0) * sc, r.width / 2, r.height / 2), bg = rgba(cs.backgroundColor), side_ = ["Top", "Right", "Bottom", "Left"].map(s => [parseFloat(cs["border" + s + "Width"]) * sc, rgba(cs["border" + s + "Color"])]);
      if (bg) { op(bg[3]); col(bg); box(r.left, r.top, r.width, r.height, rad); w("f"); }
      if (/repeating-linear/.test(cs.backgroundImage)) { const n = cs.gridTemplateColumns.split(" ").length; op(1); col([220, 228, 246]); for (let i = 0; i < n; i++) { box(r.left + r.width * i / n, r.top, sc, r.height, 0); w("f"); } }
      if (side_.every(s => s[0] > 0 && s[1])) { const bw = side_[0][0]; op(side_[0][1][3]); col(side_[0][1], 1); width(bw); box(r.left + bw / 2, r.top + bw / 2, r.width - bw, r.height - bw, rad ? rad - bw / 2 : 0); w("S"); }
      else side_.forEach(([bw, c], i) => { if (!(bw > 0) || !c) return; op(c[3]); col(c); if (i === 0) box(r.left, r.top, r.width, bw, 0); else if (i === 1) box(r.right - bw, r.top, bw, r.height, 0); else if (i === 2) box(r.left, r.bottom - bw, r.width, bw, 0); else box(r.left, r.top, bw, r.height, 0); w("f"); });
      if (tg === "svg") { [...e.children].forEach(c => shape(c, 1)); return; }
      if (tg === "img") { if (!e.naturalWidth && !/svg/.test(e.src)) return; const pl = parseFloat(cs.paddingLeft) || 0, pt = parseFloat(cs.paddingTop) || 0, W = r.width - 2 * pl, H = r.height - 2 * pt, k = e.src + Math.round(W); if (!pics[k]) { const cv = document.createElement("canvas"); cv.width = Math.ceil(W * 3); cv.height = Math.ceil(H * 3); const q = Math.min(cv.width / e.naturalWidth, cv.height / e.naturalHeight), iw = e.naturalWidth * q, ih = e.naturalHeight * q; cv.getContext("2d").drawImage(e, cov() ? (cv.width - iw) / 2 : 0, (cv.height - ih) / 2, iw, ih); pics[k] = cv.toDataURL("image/png"); } op(1); d.addImage(pics[k], "PNG", (r.left + pl - o.left) * K, (r.top + pt - o.top) * K, W * K, H * K, "i" + Object.keys(pics).indexOf(k), "FAST"); return; }
      if (cs.display === "list-item" && cs.listStyleType !== "none") { const mk = getComputedStyle(e, "::marker"), c = rgba(mk.color) || [33, 88, 217, 1], fs = parseFloat(cs.fontSize) * sc, lh = parseFloat(cs.lineHeight) * sc || fs * 1.45, y = r.top + lh / 2; if (cs.listStyleType === "decimal") { const s = [...e.parentNode.children].indexOf(e) + 1 + "."; d.setFont("b6", "normal"); d.setFontSize(fs * K); d.setCharSpace(0); const W = d.getTextWidth(s) / K; put(s, r.left - W - 5 * sc, y + fs * .35, W, fs, "Figtree", 600, c); } else { op(c[3]); col(c); box(r.left - 13 * sc, y - 2.4 * sc, 4.8 * sc, 4.8 * sc, 3); w("f"); } }
      for (const c of e.childNodes) if (c.nodeType === 3) { if (c.data.trim()) words(c, cs, sc); } else if (c.nodeType === 1) walk(c, c.tagName === "MAIN" ? sc * z : sc);
    })(sec, 1); op(1); function cov() { return sec.matches(".cover"); }
  }

  /* ---------- downloads ---------- */
  function save(blob, name) { const a = document.createElement("a"); a.href = typeof blob === "string" ? blob : URL.createObjectURL(blob); a.download = name.replace(/[\\/:*?"<>|\u0000-\u001f]+/g, " ").slice(0, 120); document.body.appendChild(a); a.click(); a.remove(); if (typeof blob !== "string") setTimeout(() => URL.revokeObjectURL(a.href), 6e4); }
  const busy = (x, on) => { x.disabled = on; x.setAttribute("aria-busy", on); }, co = () => st.m.company || M0.company, mineNow = () => b.changed || logo || Object.keys(st.w).length || Object.keys(st.l).length, flush = () => { clearTimeout(timer); draw(); };
  $("bp-xlsx").addEventListener("click", async function () { busy(this, true); flush(); try { save(await excel(), co() + " " + M0.name.toLowerCase() + ".xlsx"); say("The Excel file has the numbers and words you see here. Change the yellow cells, save it and upload it here."); } catch (e) { if (window.console) console.error(e); say("The Excel file could not be made. Check your connection and try again.", 1); } busy(this, false); });
  all(root, "[data-pdf]").forEach(x => x.addEventListener("click", async () => {
    busy(x, true); flush(); say("Making your PDF…"); try { if (!mineNow()) { save(file("pdf"), "marginova-" + slug + ".pdf"); say("The PDF of the sample is ready. Change a number and the next PDF shows it."); } else { const r = await makePdf(), bad = b.result.filter(q => !q[1]).length, off = units.filter(u => u.off && !u.head).length; save(r.blob, co() + " " + M0.name.toLowerCase() + ".pdf"); say("Your PDF is ready: " + r.pages + " pages." + (off ? " It leaves out the comments of the sample" + (r.out ? " and " + (r.out === 1 ? "one page that holds" : r.out + " pages that hold") + " nothing else" : "") + ". Write your own in Words, or keep them in About." : "") + (bad ? " The checks still show " + bad + (bad === 1 ? " thing" : " things") + " to look at." : ""), bad); } } catch (e) { if (window.console) console.error(e); say("The PDF could not be made. Check your connection and try again.", 1); } busy(x, false);
  }));

  const others = $("bp-others"); if (others) others.addEventListener("change", function () { if (this.value) location.href = this.value; });

  /* ---------- start ---------- */
  try { const s = JSON.parse(sessionStorage.getItem(KEY)); if (s && s.s && s.s.v && s.s.w) { st = s.s; logo = s.l || null; $("bp-nologo").hidden = !logo; } } catch (e) {}
  root.querySelector("[role=tablist]").innerHTML = [["about", "About"]].concat(SH.map(s => [s.name, s.name]), [["words", "Words"]]).map(([k, t], i) => '<button type="button" role="tab" id="tab-' + i + '" data-tab="' + esc(k) + '" aria-controls="bp-grid" aria-selected="' + !i + '">' + esc(t) + "</button>").join("");
  tab = SH[0].name; const start = () => { $("bp-pages").replaceWith(host); host.id = "bp-pages"; draw(); grid(); root.setAttribute("data-ready", ""); new ResizeObserver(fitAll).observe(host); };
  try { start(); } catch (e) { if (window.console) console.error(e); st = fresh(); try { start(); } catch (e2) { say("The table could not load. The pages and files of the sample are still here.", 1); } }
  const css = sh.querySelector("link"), ready = () => document.fonts.ready.then(() => { root.setAttribute("data-css", ""); fitAll(); }); if (css.sheet) ready(); else css.onload = ready;
  if (location.hostname === "localhost") window.__rp = { get b() { return b; }, get st() { return st; }, get units() { return units; }, get labels() { return labels; }, set(s) { st = Object.assign(fresh(), s); draw(); grid(); }, excel, readExcel, makePdf, pdfPages: () => prepare(b, st, true).S, fresh, read, zipper, doc: doc_ };
})();
