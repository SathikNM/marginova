# Builds the workbook and the three versions of the app for Build a Finance App without Code: Kestrel Kitchens. Run: python aiapp.py OUTDIR
import sys, os, random
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))
YOU, LEAD, FIN, NO, BAD = 'You', 'Nora', 'Finance', 'Below cost', 'Check the input'
Q = [(10000, 6500, 0), (10000, 6500, 5), (10000, 6500, 10), (10000, 7000, 0), (10000, 7000, .1), (14500, 10300, 10), (8200, 6100, 8), (12000, 9360, 0), (6000, 5400, 12), (9000, 5200, 120)]
WHY = ['No discount', 'A small one', 'A normal one', 'Exactly 30%', 'Just below 30%', 'A big kitchen', 'A small kitchen', 'Exactly 22%', 'Cheaper than our cost', 'Somebody typed 120']
def rule(p, c, d, v):
    if v > 1 and not (0 <= d < 100 and p > 0 and c > 0): return None, None, BAD
    net = p * (1 - d / 100); m = round((net - c) / (c if v == 1 else net), 9)
    return net, m, (NO if v > 1 and m < 0 else YOU if m >= .3 else LEAD if m >= .22 else FIN)
# the month: 24 quotes from the app. Many land just above 30%
R = random.Random(42); M = []
for i in range(24):
    p = R.randrange(7200, 16800, 100); c = round(p * R.uniform(.595, .64) / 10) * 10
    if i in (1, 3, 4, 7, 9, 10, 13, 15, 16, 19, 21): d = int((1 - c / (.7 * p)) * 1000) / 10  # the most that they can give without asking
    elif i in (5, 12, 18, 22): d = R.choice([14, 15, 16])
    elif i in (8,): d = 25
    else: d = R.choice([0, 0, 3, 5])
    M.append((f'K-{401+i}', p, c, d))
CSS = '''*{box-sizing:border-box}body{margin:0;background:#EEF3FF;font:17px/1.45 Figtree,Calibri,Arial,sans-serif;color:#0E1B3D}main{max-width:1060px;margin:0 auto;padding:22px 26px}header{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:14px}h1{font-size:30px;margin:0}header span{color:#46527A;font-size:15px}.two{display:grid;grid-template-columns:400px 1fr;gap:20px}.card{background:#fff;border-radius:14px;padding:18px 22px}label{display:block;font-weight:600;margin-bottom:12px}input{display:block;width:100%;font:600 22px Figtree,Calibri,Arial,sans-serif;padding:8px 14px;margin-top:4px;border:2px solid #C9D9FD;border-radius:9px;color:#0E1B3D}input:focus{outline:0;border-color:#2158D9}.nums{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:14px}.nums p{margin:0;color:#46527A}.nums b{display:block;font-size:32px;color:#0E1B3D}.who{border-radius:12px;padding:15px 20px;font-size:26px;font-weight:700}.who small{display:block;font-weight:400;font-size:17px}.g{background:#DDF3E4;color:#1E6B3A}.y{background:#FFE7B8;color:#704A00}.r{background:#FBE3E1;color:#B3261E}.costs{margin:12px 0 0;font-size:19px}button{font:600 17px Figtree,Calibri,Arial,sans-serif;background:#2158D9;color:#fff;border:0;border-radius:9px;padding:10px 18px;margin-right:8px}button.l{background:#E1EAFF;color:#1A47B3}table{width:100%;border-collapse:collapse;margin-top:10px}td,th{text-align:right;padding:5px 8px;border-bottom:1px solid #DCE5FB}td:first-child,th:first-child,td:last-child,th:last-child{text-align:left}footer{color:#46527A;font-size:14px;margin-top:12px}'''
def app(v):
    f = lambda i, t, x: f'<label for="{i}">{t}<input id="{i}" value="{x}" inputmode="decimal"></label>'
    extra = '<p class="costs" id="costs"></p>' if v == 3 else ''
    lst = '<div class="card" style="margin-top:16px"><button id="add">Add to my list</button><button id="copy" class="l">Copy for Excel</button><table id="list"><tr><th>Quote</th><th>List price</th><th>Discount</th><th>New price</th><th>Margin</th><th>Who says yes?</th></tr></table></div>' if v == 3 else ''
    foot = {1: '', 2: '<footer>Version 2, 1 October 2026. Rules from finance: 30% and 22% margin on the new price. Questions: Lina.</footer>', 3: '<footer id="foot">Version 3, 1 December 2026. Rules from finance: 30% and 22% margin on the new price. Nothing leaves this computer. Questions: Lina.</footer>'}[v]
    num = 'parseFloat(q(i).value)||0' if v == 1 else "Number(q(i).value.trim().replace(',','.')||NaN)"
    js = f'''const q=i=>document.getElementById(i),num=i=>{num},money=x=>Math.round(x).toLocaleString('en-US');
function check(){{const p=num('price'),c=num('cost'),d=num('disc');let net=p*(1-d/100),profit=net-c;'''
    if v == 1: js += '''let m=profit/c;let r=m>=.3?['g','You can say yes','No need to ask anybody']:m>=.22?['y','Ask Nora','The sales lead decides']:['r','Ask finance','The margin is too low'];'''
    else: js += '''let m=Math.round(profit/net*1e9)/1e9;let bad=!(p>0&&c>0&&d>=0&&d<100);let r=bad?['r','Check the input','The discount is between 0 and 100, and the prices are above 0']:m<0?['r','No. That’s below our cost','We’d pay the customer to take it']:m>=.3?['g','You can say yes','No need to ask anybody']:m>=.22?['y','Ask Nora','The sales lead decides']:['r','Ask finance','The margin is too low'];'''
    js += ('''if(bad)net=profit=m=NaN;const s=x=>Number.isNaN(x)?'–':x;''' if v > 1 else 'const s=x=>x;')
    js += '''q('net').textContent=Number.isNaN(net)?'–':money(net);q('profit').textContent=Number.isNaN(profit)?'–':money(profit);q('margin').textContent=Number.isNaN(m)?'–':(m*100).toFixed(1)+'%';q('who').className='who '+r[0];q('who').innerHTML=r[1]+'<small>'+r[2]+'</small>';'''
    if v == 3: js += '''const lost=p-net,share=lost/(p-c)*100;q('costs').innerHTML=bad||!lost?'No discount. Well done!':'This discount costs us <b>'+money(lost)+' dollars</b>. That’s '+Math.round(share)+'% of the profit.';return{p,d,net,m,bad,who:r[1]};'''
    js += '}for(const i of["price","cost","disc"])q(i).addEventListener("input",check);check();'
    if v == 3: js += '''let n=425;const rows=[];q('add').onclick=()=>{const x=check();if(x.bad)return;const r=['K-'+n++,money(x.p),x.d+'%',money(x.net),(x.m*100).toFixed(1)+'%',x.who];rows.push(r);const t=q('list').insertRow();for(const c of r)t.insertCell().textContent=c};q('copy').onclick=()=>{navigator.clipboard?.writeText(rows.map(r=>r.join('\\t').replace(/,/g,'')).join('\\n')).catch(()=>{});q('copy').textContent='Copied: '+rows.length+(rows.length===1?' quote':' quotes')};'''
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Discount check</title><style>{CSS}@media(max-width:800px){{.two{{grid-template-columns:1fr}}}}</style><main><header><h1>Discount check</h1><span>Kestrel Kitchens</span></header><div class="two"><div class="card">{f("price","List price","10000")}{f("cost","Our cost","6500")}{f("disc","Discount in %","0")}</div><div class="card"><div class="nums"><p>New price<b id="net"></b></p><p>Profit<b id="profit"></b></p><p>Margin<b id="margin"></b></p></div><div id="who" class="who"></div>{extra}</div></div>{lst}{foot}</main><script>{js}</script></html>'
def book(path, done):
    b = Book('Kestrel Kitchens', 'A made-up company that sells kitchens, for the Marginova finance courses. Prices in dollars, without tax.', [('Test', 'Lessons 1 and 3: ten quotes'), ('Ideas', 'Lesson 1: app, sheet, or neither?'), ('November', 'Lesson 5: 24 quotes from the app'), ('Results', 'Lesson 5: what do people do with it?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Test', 'Ten quotes', 'Margin 30% or more: you. From 22%: Nora, the sales lead. Below that: finance. Below cost: no. The margin is on the new price', [6, 12, 12, 12, 12, 11, 18, 18, 10, 26], 'A5'); head(w, 4, ['No.', 'List price', 'Our cost', 'Discount %', 'New price', 'Margin', 'Right answer', 'App, version 1', 'OK?', 'Why this one?'])
    for i, (p, c, d) in enumerate(Q):
        k = 5 + i; put(w, k, [i + 1, p, c, d]); w[f'J{k}'] = WHY[i]; ans(w, f'E{k}', f'=B{k}*(1-D{k}/100)'); ans(w, f'F{k}', f'=ROUND((E{k}-C{k})/E{k},9)')
        ans(w, f'G{k}', f'=IF(D{k}>=100,"{BAD}",IF(F{k}<0,"{NO}",IF(F{k}>=0.3,"{YOU}",IF(F{k}>=0.22,"{LEAD}","{FIN}"))))'); w[f'H{k}'] = rule(p, c, d, 1)[2]; ans(w, f'I{k}', f'=IF(H{k}=G{k},"yes","no")')
    w['H15'] = 'Right'; ans(w, 'I15', '=COUNTIF(I5:I14,"yes")'); fmt(w, 'B5:C14', N); fmt(w, 'D5:D14', '0.0'); todo(w, 'E5:E14', N); todo(w, 'F5:F14', '0.0%'); todo(w, 'G5:G14', 'General'); todo(w, 'I5:I15', 'General'); w.conditional_formatting.add('I5:I14', FormulaRule(formula=['I5="no"'], **RED))
    w = b.sheet('Ideas', 'Six ideas for an app', 'More than one person, a clear rule, and no secrets: then an app is a good idea', [40, 16, 14, 14, 24], 'A5'); head(w, 4, ['Idea', 'Who needs it?', 'Clear rule?', 'Secret data?', 'App, sheet, or neither?'])
    for i, r in enumerate([('Can I give this discount?', '9 salespeople', 'yes', 'no', 'App'), ('The budget for next year', 'Finance only', 'yes', 'yes', 'Sheet'), ('What does a loan cost each month?', 'Everybody', 'yes', 'no', 'App'), ('Who gets a raise?', 'The boss', 'no', 'yes', 'Neither'), ('Trip costs in other currencies', '30 people', 'yes', 'no', 'App'), ('Pay the suppliers', 'Finance only', 'yes', 'yes', 'Neither. The bank has one')]): k = 5 + i; put(w, k, list(r[:4])); ans(w, f'E{k}', r[4])
    todo(w, 'E5:E10', 'General')
    w = b.sheet('November', '24 quotes from November', 'Copied from version 2 of the app', [12, 12, 12, 12, 14, 12, 16], 'A5'); head(w, 4, ['Quote', 'List price', 'Our cost', 'Discount %', 'Discount', 'Margin', 'Who says yes?'])
    for i, (q, p, c, d) in enumerate(M): k = 5 + i; put(w, k, [q, p, c, d]); ans(w, f'E{k}', f'=B{k}*D{k}/100'); ans(w, f'F{k}', f'=ROUND((B{k}-E{k}-C{k})/(B{k}-E{k}),9)'); w[f'G{k}'] = rule(p, c, d, 2)[2]
    fmt(w, 'B5:C28', N); fmt(w, 'D5:D28', '0.0'); todo(w, 'E5:E28', N); todo(w, 'F5:F28', '0.0%')
    w = b.sheet('Results', 'What do people do with the app?', 'Before the app, in September: 24 quotes, average discount 6.1%, and 9 calls to finance a day. Now it’s 2 calls', [44, 16], 'A5'); head(w, 4, ['Question', 'November'])
    for i, (t, f, z) in enumerate([('Quotes', '=COUNTA(November!A5:A28)', '0'), ('Discount, dollars', '=SUM(November!E5:E28)', N), ('Discount, % of the list price', '=B6/SUM(November!B5:B28)', '0.0%'), ('Margin between 30% and 30.5%', '=COUNTIFS(November!F5:F28,">=0.3",November!F5:F28,"<0.305")', '0'), ('Discount in September, % of the list price', '=0.061', '0.0%'), ('More discount than in September, dollars', '=B6-B9*SUM(November!B5:B28)', N)]): k = 5 + i; w[f'A{k}'] = t; ans(w, f'B{k}', f); todo(w, f'B{k}:B{k}', z)
    if not done: w['B9'] = .061
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for v in (1, 2, 3): open(f'{o}/discount-check-{v}.html', 'w').write(app(v))
    book(f'{o}/kestrel.xlsx', False); book(f'{o}/kestrel-finished.xlsx', True); show(f'{o}/kestrel-finished.xlsx')
