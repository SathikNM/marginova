"""Makes the files that the free board pack maker (board-pack-maker.html) loads, in assets/js/pack:
  template.xlsx  the Excel file visitors download. The page writes their numbers into it
  data.json      the sample company, which cell holds which number, and how each formula is worked out
  *.ttf          the fonts of the pages and the PDF, with digits of equal width
  python3 _build/boardpack/maker.py      needs openpyxl, fonttools and brotli
The page reads an uploaded file by these cell positions, so a change here changes the layout visitors must use."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from workbooks import Sheet, readme, fill, L, N
from model import *

OUT = HERE.parent.parent / 'assets' / 'js' / 'pack'; OUT.mkdir(exist_ok=True)
M = model(); NP, NO, NK, NR, ND, NT = 5, 6, 6, 6, 4, 8

# ---------- sample ----------
pad = lambda rows, k: rows + [[None] * 12 for _ in range(k - len(rows))]
side_ = lambda s: dict(u=pad(s['units'], NP), r=pad(s['drev'], NP), c=pad(s['dcos'], NP), o=pad(s['dopex'], NO), da=s['da'], int=s['int'], tax=s['tax'])
ab, bb = M['ab'], M['bb']; B13 = lambda k, src=ab: [OPEN[k]] + src[k]
SAMPLE = dict(co='Tarnwick Medical Supplies', cur='US$ thousands', year='2026', first=1, n=9, minc=MINCASH, lev=COV, tol=3,
  prod=DIV + [''] * (NP - 3), ovh=OPEX + [''] * (NO - 5), act=side_(M['ac']), bud=side_(M['bu']), ly=side_(M['py']),
  bal=dict(fa=B13('fa'), inv=B13('inv'), ar=B13('ar'), cash=B13('cash'), ap=B13('ap'), oth=B13('accr'), debt=B13('debt'), eq=B13('eq')),
  bb={k: [None] + bb[k] for k in ('inv', 'ar', 'cash', 'ap', 'debt')},
  kpi=[['Deliveries on time', '%', 91.6, 95, 95.3, 'Higher'], ['Service contracts renewed', '%', 92.3, 92, 91.5, 'Higher'], ['Staff leaving, yearly rate', '%', 9, 12, 13, 'Lower'], ['Headcount', '', 46, 47, 44, '']] + [['', '', None, None, None, '']] * 2,
  risk=[['Consumables suppliers raise prices again', 'High', 'High', 'Raise our prices by 4% and test a second supplier', 'Operations'], ['Large customers pay even later', 'High', 'High', 'Credit limits, and a stop on new orders after 60 days late', 'CFO'],
        ['We break the bank limit', 'Medium', 'High', 'Hold stage 2 of the warehouse and meet the bank in October', 'CFO'], ['A large customer leaves', 'Low', 'High', 'Agree two-year terms with the two largest groups', 'Sales'], ['Service engineer post stays empty', 'Medium', 'Medium', 'Offer made, start expected in November', 'Operations'], ['', '', '', '', '']],
  dec=[['Raise Consumables prices by 4% from 1 November', 'Supplier costs rose by about 5% and we did not pass them on.', 'We gain as long as we lose less than 11% of volume.', 'Sales'], ['Adopt the new credit policy', 'Customers pay nine days later than we planned.', 'Releases about 340 of cash by March 2027.', 'CFO'],
       ['Hold stage 2 of the warehouse project', 'Cash is at the minimum and the bank limit is close.', 'Keeps 420 in the bank and delays a yearly saving of 140.', 'Operations'], ['', '', '', '']],
  acts=[['Get quotes from two more suppliers', 'Operations', '31 Aug', 'Done'], ['Move credit control into Finance', 'CFO', '31 Aug', 'Done'], ['Finish stage 1 of the warehouse', 'Operations', '30 Sep', 'Done'], ['Put one person in charge of discounts', 'Sales', '31 Aug', 'Late'], ['Bring overdue accounts below 1,000', 'CFO', '30 Sep', 'Late'], ['Hire a service engineer', 'Operations', '31 Oct', 'On track']] + [['', '', '', '']] * 2,
  com=dict(sum='Consumables suppliers raised prices from April and we did not pass it on. Two hospital groups are paying late.', kpi='', pl='', prod='Equipment won two hospital orders. Consumables sold on plan, but each case costs more.', bridge='The gap is not a one-off. Suppliers have raised Consumables prices by about 5% since April, and three people can still approve a discount.', ovh='Late supplier loads force us to split orders, so delivery costs more. Two trade fairs moved to the fourth quarter.', cash='', bal='Two hospital groups owe half of everything that is overdue. One person now owns collections.', fc='The forecast assumes today’s prices and supplier costs, before any board decision.', room='', risk='', dec=''))

# ---------- workbook ----------
wb = Workbook(); cells, forms = {}, {}     # cells: path in the data -> [sheet, cell]; forms: sheet -> cell -> how to work it out
def inp(sh, r_, c, path, fmt=None, wrap=False, align=None): sh.put(r_, c, None, fmt, 'in', wrap=wrap, align=align); cells[path] = [sh.ws.title, f'{L(c)}{r_}']
def form(sh, r_, c, f, spec, fmt=N, **k): x = sh.put(r_, c, f, fmt, **k); forms.setdefault(sh.ws.title, {})[x.coordinate] = spec; return x
def ssum(sh, r_, c, a, b, **k): form(sh, r_, c, f'=SUM({a}:{b})', ['sum', a, b], **k)
def lin(sh, r_, c, terms, **k): form(sh, r_, c, '=' + ''.join(('+' if s > 0 else '-') + a for s, a in terms).lstrip('+'), ['lin', terms], **k)
def name(sh, r_, c, a): form(sh, r_, c, f'=Setup!${a[0]}${a[1:]}&""', ['ref', a], None)
def months(sh, r_, c0, lead, tail):
    sh.head(r_, [''] + lead + [''] * 12 + tail)
    for m in range(12): x = form(sh, r_, c0 + m, '=INDEX({"Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"},MOD(Setup!$B$8-1+%d,12)+1)' % m, ['mon', m], None, bold=True, color='12398F', align='right'); x.fill = fill('E9EFFD')
readme(wb, 'Board pack maker', ['Type over the yellow cells, sheet by sheet. Start with “Setup”. Leave what you do not have empty.', 'Look at “Checks”. Every line should say OK.', 'Save the file as .xlsx and upload it at marginovaai.com/board-pack-maker.html. Your board pack follows at once.'],
       [('Setup', 'Company, currency, year, bank limits, and the names of your products and overheads'), ('Actual', 'Your results by month. Months after the last actual month are your forecast'), ('Budget and Last year', 'The same lines. “Last year” is optional'), ('Balance sheet', 'Optional. It adds the cash, balance sheet and bank pages'), ('Measures', 'Optional. Up to six measures of your own, such as customers won or staff turnover'), ('Board', 'Optional. Risks, decisions and actions'), ('Comments', 'Optional. Your reasons, page by page'), ('Checks', 'Tests that compare the sheets')],
       [('Keep the layout', 'Do not add, delete or move rows, columns or sheets. The website reads each number from its place.'), ('Signs', 'Type costs as positive numbers.'), ('Your file', 'The website reads it inside your browser. It is not sent to Marginova.')])
wb['Read me']['A2'] = 'Free from Marginova, marginovaai.com'

su = Sheet(wb, 'Setup', 'Setup', 'Start here. Every sheet uses these names.', [40, 34, 66]); su.head(4, ['', 'Your answer', '']); 
for i, (k, lbl, note, f) in enumerate([('co', 'Company name', '', None), ('cur', 'Currency and unit', 'For example: US$ thousands', None), ('year', 'Financial year', 'For example: 2026', None), ('first', 'First month of the year (1 to 12)', 'January is 1 and April is 4', '0'), ('n', 'Months with actual results (1 to 12)', 'If September is month 9 and closed, type 9', '0'), ('minc', 'Minimum cash', 'Optional', '#,##0.##'), ('lev', 'Net debt to EBITDA, at most', 'Optional. Your bank limit, for example 2.25', '0.00'), ('tol', 'Show “Watch” up to this far from budget, %', 'A larger gap shows “Off track”', '0.0')]):
    su.put(5 + i, 1, lbl); inp(su, 5 + i, 2, k, f, align='left'); su.put(5 + i, 3, '   ' + note, color='666666')
dv = DataValidation(type='whole', operator='between', formula1='1', formula2='12', showErrorMessage=True, error='Type a whole number from 1 to 12'); su.ws.add_data_validation(dv); dv.add('B8:B9')
su.head(14, ['Products or services', 'Name', '']); su.head(21, ['Overheads', 'Name', ''])
for i in range(NP): su.put(15 + i, 1, f'Line {i + 1}'); inp(su, 15 + i, 2, f'prod.{i}')
for i in range(NO): su.put(22 + i, 1, f'Line {i + 1}'); inp(su, 22 + i, 2, f'ovh.{i}')

def pl_sheet(key, title, sub):
    sh = Sheet(wb, title, title, sub, [30] + [10] * 12 + [12]); sh.ws.freeze_panes = 'B5'; months(sh, 4, 2, [], ['Year'])
    def block(head, r_, k, cnt, ref):
        sh.put(r_, 1, head, bold=True, color='2158D9')
        for i in range(cnt):
            name(sh, r_ + 1 + i, 1, f'B{ref + i}')
            for m in range(12): inp(sh, r_ + 1 + i, 2 + m, f'{key}.{k}.{i}.{m}', '#,##0.##;-#,##0.##;0')
            ssum(sh, r_ + 1 + i, 14, f'B{r_ + 1 + i}', f'M{r_ + 1 + i}')
    def tot(r_, lbl, g):
        sh.put(r_, 1, lbl)
        for c in range(2, 15): g(c, L(c))
        sh.total(r_)
    block('Units sold (optional)', 5, 'u', NP, 15); block('Revenue', 11, 'r', NP, 15); tot(17, 'Total revenue', lambda c, x: ssum(sh, 17, c, f'{x}12', f'{x}16'))
    block('Cost of sales', 18, 'c', NP, 15); tot(24, 'Total cost of sales', lambda c, x: ssum(sh, 24, c, f'{x}19', f'{x}23')); tot(25, 'Gross profit', lambda c, x: lin(sh, 25, c, [[1, f'{x}17'], [-1, f'{x}24']]))
    block('Overheads', 26, 'o', NO, 22); tot(33, 'Total overheads', lambda c, x: ssum(sh, 33, c, f'{x}27', f'{x}32')); tot(34, 'EBITDA', lambda c, x: lin(sh, 34, c, [[1, f'{x}25'], [-1, f'{x}33']]))
    for r_, k, lbl in ((35, 'da', 'Depreciation'), (36, 'int', 'Interest'), (37, 'tax', 'Tax')):
        sh.put(r_, 1, lbl)
        for m in range(12): inp(sh, r_, 2 + m, f'{key}.{k}.{m}', '#,##0.##;-#,##0.##;0')
        ssum(sh, r_, 14, f'B{r_}', f'M{r_}')
    tot(38, 'Net profit', lambda c, x: lin(sh, 38, c, [[1, f'{x}34'], [-1, f'{x}35'], [-1, f'{x}36'], [-1, f'{x}37']]))
pl_sheet('act', 'Actual', 'Results by month, then your forecast for the rest of the year'); pl_sheet('bud', 'Budget', 'The budget the board approved'); pl_sheet('ly', 'Last year', 'Optional')

bs = Sheet(wb, 'Balance sheet', 'Balance sheet', 'Optional. “Opening” is the last day of last year. Months after the last actual month are your forecast', [34, 11] + [10] * 12); bs.ws.freeze_panes = 'C5'; months(bs, 4, 3, ['Opening'], [])
BAL = [('fa', 'Fixed and other assets'), ('inv', 'Stock'), ('ar', 'Owed by customers'), ('cash', 'Cash'), ('ap', 'Owed to suppliers'), ('oth', 'Other amounts owed'), ('debt', 'Bank loans'), ('eq', 'Shareholders’ equity')]
for i, (k, lbl) in enumerate(BAL):
    bs.put(5 + i, 1, lbl)
    for m in range(13): inp(bs, 5 + i, 2 + m, f'bal.{k}.{m}', '#,##0.##;-#,##0.##;0')
bs.put(13, 1, 'Check: must be zero')
for m in range(13): x = L(2 + m); lin(bs, 13, 2 + m, [[1, f'{x}5'], [1, f'{x}6'], [1, f'{x}7'], [1, f'{x}8'], [-1, f'{x}9'], [-1, f'{x}10'], [-1, f'{x}11'], [-1, f'{x}12']], fmt='#,##0.##;-#,##0.##;0')
bs.total(13); months(bs, 15, 3, [''], []); bs.put(15, 1, 'Budget', bold=True, color='12398F')
for i, (k, lbl) in enumerate([('inv', 'Stock'), ('ar', 'Owed by customers'), ('cash', 'Cash'), ('ap', 'Owed to suppliers'), ('debt', 'Bank loans')]):
    bs.put(16 + i, 1, lbl)
    for m in range(12): inp(bs, 16 + i, 3 + m, f'bb.{k}.{m + 1}', '#,##0.##;-#,##0.##;0')
bs.ws.conditional_formatting.add('B13:N13', CellIsRule(operator='notBetween', formula=['-0.5', '0.5'], fill=fill('F4C9CA')))

def listing(sh, r_, heads, key, cnt, drop={}):
    sh.head(r_, heads)
    for i in range(cnt):
        for j in range(len(heads)): inp(sh, r_ + 1 + i, 1 + j, f'{key}.{i}.{j}', wrap=True)
    for j, opts in drop.items(): d_ = DataValidation(type='list', formula1=f'"{opts}"', allow_blank=True); sh.ws.add_data_validation(d_); d_.add(f'{L(1 + j)}{r_ + 1}:{L(1 + j)}{r_ + cnt}')
ms = Sheet(wb, 'Measures', 'Your own measures', 'Optional. They join the key measures page. Use the year to date', [40, 12, 13, 13, 13, 16]); listing(ms, 4, ['Measure', 'Unit, such as %', 'Actual', 'Budget', 'Last year', 'Better when'], 'kpi', NK, {5: 'Higher,Lower'})
bo = Sheet(wb, 'Board', 'Risks, decisions and actions', 'Optional. Keep each text short', [46, 40, 42, 50, 16])
listing(bo, 4, ['Risk', 'How likely: High, Medium or Low', 'How much it would hurt', 'What we do about it', 'Owner'], 'risk', NR, {1: 'High,Medium,Low', 2: 'High,Medium,Low'})
listing(bo, 13, ['Decision for the board', 'Why now', 'What it brings', 'Owner'], 'dec', ND); listing(bo, 20, ['Action', 'Owner', 'Due', 'Status'], 'acts', NT, {3: 'Done,On track,Late'})
cm = Sheet(wb, 'Comments', 'Comments', 'Optional. The pack describes the numbers on its own. Write the reasons here', [34, 110]); cm.head(4, ['Page', 'Your comment'])
COM = [('sum', 'Summary'), ('kpi', 'Key measures'), ('pl', 'Profit against budget'), ('prod', 'Products and services'), ('bridge', 'What moved EBITDA'), ('ovh', 'Overheads'), ('cash', 'Cash'), ('bal', 'Balance sheet'), ('fc', 'Full-year forecast'), ('room', 'Limits and what-if'), ('risk', 'Risks'), ('dec', 'Decisions and actions')]
for i, (k, lbl) in enumerate(COM): cm.put(5 + i, 1, lbl); inp(cm, 5 + i, 2, f'com.{k}', wrap=True); cm.ws.row_dimensions[5 + i].height = 32

ck = Sheet(wb, 'Checks', 'Checks', 'Every line should say OK', [70, 14, 10]); ck.head(4, ['', 'Difference', 'Result'])
CK = [('The balance sheet balances in every month', "=SUMPRODUCT(ABS('Balance sheet'!B13:N13))", ['abs', 'Balance sheet', 'B13', 'N13']), ('Actual has no revenue typed as a negative number', '=COUNTIF(Actual!B12:M16,"<0")', ['neg', 'Actual', 'B12', 'M16']), ('Actual has no cost typed as a negative number', '=COUNTIF(Actual!B19:M23,"<0")+COUNTIF(Actual!B27:M32,"<0")', ['neg', 'Actual', 'B19', 'M23', 'B27', 'M32']), ('Budget has no cost typed as a negative number', '=COUNTIF(Budget!B19:M23,"<0")+COUNTIF(Budget!B27:M32,"<0")', ['neg', 'Budget', 'B19', 'M23', 'B27', 'M32'])]
for i, (a, f_, s_) in enumerate(CK): ck.put(5 + i, 1, a); form(ck, 5 + i, 2, f_, s_, '#,##0.##'); form(ck, 5 + i, 3, f'=IF(ABS(B{5 + i})<=0.5,"OK","Look")', ['ok', f'B{5 + i}'], None, bold=True, align='right')
for w, c in (('"OK"', 'CFE8DE'), ('"Look"', 'F4C9CA')): ck.ws.conditional_formatting.add('C5:C8', CellIsRule(operator='equal', formula=[w], fill=fill(c)))
wb.active = 1
for ws in wb: ws.sheet_view.tabSelected = ws.title == 'Setup'
from openpyxl.workbook.properties import CalcProperties
wb.calculation = CalcProperties(fullCalcOnLoad=True); wb.properties.creator = 'Marginova'; wb.properties.title = 'Board pack maker'
wb.save(OUT / 'template.xlsx')

# labels that must be in their place, so that a changed layout is noticed before any number is read
LABELS = {s: {c: wb[s][c].value for c in cs} for s, cs in {'Setup': ['A5', 'A9', 'A14', 'A21'], **{k: ['A5', 'A11', 'A17', 'A18', 'A24', 'A25', 'A26', 'A33', 'A34', 'A35', 'A38'] for k in ('Actual', 'Budget', 'Last year')}, 'Balance sheet': ['A5', 'A8', 'A12', 'A13', 'A15', 'A16', 'A20'], 'Measures': ['A4', 'C4', 'F4'], 'Board': ['A4', 'D4', 'A13', 'A20', 'D20'], 'Comments': ['A5', 'A16']}.items()}
(OUT / 'data.json').write_text(json.dumps(dict(sample=SAMPLE, cells=cells, forms=forms, labels=LABELS), ensure_ascii=False, separators=(',', ':')))

# ---------- fonts ----------
have = None
for nm, src, w in (('h6', 'outfit', 600), ('h5', 'outfit', 500), ('b4', 'figtree', 400), ('b6', 'figtree', 600)):
    f = instantiateVariableFont(TTFont(HERE.parent.parent / 'assets' / 'fonts' / f'{src}.woff2'), {'wght': w}); f.flavor = None
    sub = {}
    for fr in f['GSUB'].table.FeatureList.FeatureRecord:
        if fr.FeatureTag == 'tnum':
            for i in fr.Feature.LookupListIndex:
                for st in f['GSUB'].table.LookupList.Lookup[i].SubTable: sub.update(getattr(getattr(st, 'ExtSubTable', st), 'mapping', {}))
    for t_ in f['cmap'].tables:
        if t_.isUnicode(): t_.cmap = {c: sub.get(g, g) if 48 <= c <= 57 else g for c, g in t_.cmap.items()}
    wd = {f['hmtx'][f.getBestCmap()[c]][0] for c in range(48, 58)}; assert len(wd) == 1, (nm, wd)
    have = set(f.getBestCmap()) if have is None else have & set(f.getBestCmap())
    del f['GSUB']
    for k in ('STAT', 'GDEF'):
        if k in f: del f[k]
    f.save(OUT / f'{nm}.ttf')
d = json.loads((OUT / 'data.json').read_text()); d['chars'] = ''.join(map(chr, sorted(c for c in have if c >= 32 and not 0x300 <= c < 0x370))); (OUT / 'data.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')))
print(len(cells), 'cells,', sum(map(len, forms.values())), 'formulas,', len(d['chars']), 'characters')
