# Builds the annual report (PDF) and the workbook for Read Annual Reports with AI. Run: python aiannual.py OUTDIR
import sys, os, subprocess, tempfile, shutil
from book import *
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
NAME = 'Harrow & Finch'
IS = [('Sales', 412.0, 376.0), ('Cost of goods sold', -231.0, -207.0), ('Gross profit', 181.0, 169.0), ('Operating costs', -138.5, -128.0), ('One-off costs (note 5)', -9.5, -7.0), ('EBITDA', 33.0, 34.0), ('Depreciation (note 7)', -15.0, -13.0), ('Operating profit', 18.0, 21.0), ('Interest', -6.5, -4.2), ('Profit before tax', 11.5, 16.8), ('Tax', -2.9, -4.2), ('Profit for the year', 8.6, 12.6)]
BS = [('Property and equipment', 118.0, 121.5), ('Goodwill', 40.0, 40.0), ('Inventory (note 10)', 96.5, 82.0), ('Money from customers, not paid yet (note 9)', 67.0, 50.0), ('Cash', 12.0, 14.0), ('Total assets', 333.5, 307.5), ('Suppliers, not paid yet', 52.4, 46.0), ('Loans (note 12)', 96.0, 80.0), ('Equity', 185.1, 181.5), ('Total equity and liabilities', 333.5, 307.5)]
CF = [('Profit for the year', 8.6, 12.6), ('Depreciation', 15.0, 13.0), ('More money still with customers', -17.0, -4.0), ('More inventory', -14.5, -5.1), ('More money owed to suppliers', 6.4, 2.5), ('Cash from the business', -1.5, 19.0), ('New stores and equipment', -11.5, -10.0), ('Dividend', -5.0, -5.0), ('New loans, or loans paid back', 16.0, -3.0), ('Change in cash', -2.0, 1.0)]
for i in (1, 2):
    a = [r[i] for r in IS]; assert abs(a[0]+a[1]-a[2]) < .01 and abs(a[2]+a[3]+a[4]-a[5]) < .01 and abs(a[5]+a[6]-a[7]) < .01 and abs(a[7]+a[8]-a[9]) < .01 and abs(a[9]+a[10]-a[11]) < .01
    a = [r[i] for r in BS]; assert abs(sum(a[:5])-a[5]) < .01 and abs(sum(a[6:9])-a[9]) < .01
    a = [r[i] for r in CF]; assert abs(sum(a[:5])-a[5]) < .01 and abs(sum(a[5:9])-a[9]) < .01
ONE = [(2021, 5.2, 'Closing two stores'), (2022, 6.1, 'New warehouse system'), (2023, 5.8, 'Closing one store, lawyers'), (2024, 7.0, 'New online shop'), (2025, 9.5, 'New online shop, change of management')]
P = {  # page: list of (kind, text)
 1: [('t', 'Annual Report 2025'), ('p', 'Outdoor clothing since 1968. This is a short version with 12 pages, made for a Marginova course. The company and all numbers are made up.'), ('h', 'The year at a glance'), ('b', 'Sales of 412 million dollars, up 9.6%'), ('b', 'Record adjusted EBITDA of 42.5 million dollars'), ('b', '14 new stores in three countries'), ('b', 'Dividend of 5 million dollars, as last year'), ('h', 'Contents'), ('p', 'Letter from the CEO 2. Our business 3. Income statement 4. Balance sheet 5. Cash flow 6. Report of the auditor 7. Notes 8 to 12.')],
 2: [('t', 'Letter from the CEO'), ('p', 'Dear shareholders,'), ('p', '2025 was a record year for Harrow & Finch. Our sales grew by 9.6% to 412 million dollars, in a market that hardly grew at all.'), ('p', 'Adjusted EBITDA reached a new high of 42.5 million dollars. This shows how strong our brand is, and how robust our model works.'), ('p', 'We opened 14 stores and started our new online shop. Our partners in wholesale trust us more than ever, and ordered more than ever.'), ('p', 'We invest for the long term. We have built up inventory, to be ready for a strong season in 2026.'), ('p', 'I would like to thank our 2,300 employees for their passion. The best is still ahead of us.'), ('p', 'Laura Penn, CEO')],
 3: [('t', 'Our business'), ('p', 'We sell jackets, shoes and bags in 96 own stores, online, and to other shops. We call this last part wholesale.'), ('T', [['Sales, million dollars', '2025', '2024'], ['Own stores', '178.0', '172.0'], ['Online', '61.0', '58.0'], ['Wholesale', '173.0', '146.0'], ['All', '412.0', '376.0']]), ('p', 'Wholesale grew by 18%. We offered our partners attractive terms for early orders.'), ('p', 'Sales in own stores that were open in both years fell by 2%.'), ('p', 'For 2026, we expect sales between 425 and 440 million dollars.')],
 4: [('t', 'Income statement'), ('p', 'Million dollars, 1 January to 31 December'), ('F', IS), ('p', 'Adjusted EBITDA is EBITDA before one-off costs: 42.5 million dollars in 2025, and 41.0 million in 2024.')],
 5: [('t', 'Balance sheet'), ('p', 'Million dollars, on 31 December'), ('F', BS)],
 6: [('t', 'Cash flow'), ('p', 'Million dollars, 1 January to 31 December'), ('F', CF), ('p', 'Cash at the end of the year: 12.0 million dollars. One year before: 14.0 million.')],
 7: [('t', 'Report of the auditor'), ('p', 'In our opinion, the financial statements give a true and fair view.'), ('h', 'What we looked at most closely'), ('p', 'The value of inventory. At the end of the year, 21 million dollars of goods were from earlier seasons. Management has to estimate at which price they can still be sold. We tested these estimates and found them at the optimistic end of an acceptable range.'), ('p', 'Money from customers. The amount that is overdue has grown. We compared it with payments received until the end of February 2026.'), ('p', 'Bramley Audit, 12 March 2026')],
 8: [('t', 'Notes'), ('h', 'Note 1: basis'), ('p', 'The statements follow the same rules as last year, except for the change in note 7.'), ('h', 'Note 4: customers'), ('p', 'One wholesale customer brought 31% of our sales (2024: 24%).'), ('p', 'No other customer brought more than 10%.')],
 9: [('t', 'Notes'), ('h', 'Note 5: one-off costs'), ('T', [['Year', 'Million dollars', 'What for']] + [[str(y), f'{v:.1f}', t] for y, v, t in ONE]), ('h', 'Note 7: depreciation'), ('p', 'Since 1 January 2025, we depreciate store furniture over 10 years, and no longer over 8. Without this change, depreciation would have been 1.8 million dollars higher.')],
 10: [('t', 'Notes'), ('h', 'Note 9: money from customers'), ('T', [['Million dollars', '2025', '2024'], ['Not due yet', '41.4', '38.6'], ['Up to 60 days late', '12.5', '7.0'], ['More than 60 days late', '14.0', '5.5'], ['Set aside for customers who may not pay', '-0.9', '-1.1'], ['All', '67.0', '50.0']]), ('h', 'Note 10: inventory'), ('p', 'Inventory is 96.5 million dollars. Of this, 21 million dollars are goods from earlier seasons (2024: 13 million).')],
 11: [('t', 'Notes'), ('h', 'Note 12: loans'), ('T', [['Due', 'Million dollars'], ['Until 30 June 2026', '60.0'], ['In 2027', '16.0'], ['Later', '20.0'], ['All', '96.0']]), ('p', 'The banks can ask for all loans at once if net debt is more than 2.0 times adjusted EBITDA. On 31 December 2025, it was 1.98 times (2024: 1.61 times).'), ('p', 'We are talking to our banks about a new loan, and are confident that we will sign it in time.')],
 12: [('t', 'Notes'), ('h', 'Note 15: related people'), ('p', 'We rent our main warehouse from a company that belongs to the family of our chairman. The rent was 2.4 million dollars (2024: 1.9 million).'), ('h', 'Note 17: after the end of the year'), ('p', 'In February 2026, our largest customer asked for 90 days to pay, and no longer 60. We are discussing this.'), ('p', 'Our CFO left the company on 28 February 2026.')]}
f1 = lambda x: f'{x:,.1f}' if x >= 0 else f'({-x:,.1f})'
def report(out):
    d = Document(); s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(18.6); s.left_margin = s.right_margin = Cm(2.4); s.top_margin = Cm(1.3); s.bottom_margin = Cm(1.1); st = d.styles['Normal']; st.font.name = 'Carlito'; st.font.size = Pt(12.5); st.paragraph_format.space_after = Pt(9); NV = RGBColor(0x1F, 0x4D, 0x3A)
    def par(t, z=None, b=False, c=None, style=None, al=None):
        p = d.add_paragraph(style=style); r = p.add_run(t); r.bold = b
        if z: r.font.size = Pt(z)
        if c: r.font.color.rgb = c
        if al is not None: p.alignment = al
        return p
    def tab(rows, bold=()):
        t = d.add_table(len(rows), len(rows[0])); t.style = 'Light List Accent 3' if 0 else 'Table Grid'
        for i, r in enumerate(rows):
            for j, v in enumerate(r):
                c = t.cell(i, j); p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(3); q = p.add_run(v); q.font.size = Pt(11.5); q.bold = not i or i in bold
                if j and (v[:1].isdigit() or v[:1] in '(-'): p.alignment = AL.RIGHT
        d.add_paragraph()
    for n, blocks in P.items():
        if n > 1: d.add_page_break()
        par(f'{NAME}   |   Annual Report 2025   |   page {n}', 9.5, c=RGBColor(0x77, 0x77, 0x77))
        for k, t in blocks:
            if k == 't': par(t, 26, True, NV)
            elif k == 'h': par(t, 15, True, NV)
            elif k == 'b': par(t, style='List Bullet')
            elif k == 'p': par(t)
            elif k == 'T': tab(t, (len(t) - 1,) if t[-1][0] == 'All' else ())
            else: tab([['', '2025', '2024']] + [[a, f1(x), f1(y)] for a, x, y in t], [i + 1 for i, r in enumerate(t) if r[0] in ('Gross profit', 'EBITDA', 'Operating profit', 'Profit for the year', 'Total assets', 'Total equity and liabilities', 'Cash from the business', 'Change in cash') and not (t is CF and i == 0)])
    t = tempfile.mkdtemp(); d.save(f'{t}/finch-annual-report.docx'); subprocess.run(['soffice', f'-env:UserInstallation=file://{t}/p', '--headless', '--convert-to', 'pdf', '--outdir', t, f'{t}/finch-annual-report.docx'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    n = subprocess.run(['pdfinfo', f'{t}/finch-annual-report.pdf'], capture_output=True, text=True).stdout; assert 'Pages:           12' in n, n
    shutil.copy(f'{t}/finch-annual-report.pdf', out); os.makedirs('aiannual', exist_ok=True); subprocess.run(['pdftoppm', '-r', '150', '-jpeg', '-jpegopt', 'quality=88', out, 'aiannual/p'], check=True)
    for x in os.listdir('aiannual'): subprocess.run(['mogrify', '-fuzz', '4%', '-trim', '+repage', '-bordercolor', 'white', '-border', '45', '-quality', '86', f'aiannual/{x}'], check=True)
QUOTES = [('Profit was good, but no cash came in', 6, 'Cash from the business'), ('One customer is nearly a third of all sales', 8, 'One wholesale customer brought 31% of our sales'), ('One-off costs come every year', 9, 'Closing two stores'), ('60 million have to be paid back by June', 11, 'Until 30 June 2026'), ('They are close to the limit of the banks', 11, 'it was 1.98 times'), ('The new loan is not signed yet', 11, 'the new loan was signed'), ('The CFO is gone', 12, 'Our CFO left the company on 28 February 2026'), ('The auditor calls the inventory optimistic', 7, 'at the optimistic end of an acceptable range')]
def lines():
    for n, bl in P.items():
        for k, t in bl:
            if k in 'thpb': yield n, t
            elif k == 'T': yield from ((n, ' | '.join(r)) for r in t)
            else: yield from ((n, f'{a} | {f1(x)} | {f1(y)}') for a, x, y in t)
def book(path, done):
    b = Book('Harrow & Finch: the numbers behind the report', 'A made-up company that sells outdoor clothes, for the Marginova finance courses. No real company data.', [('Cash', 'Lesson 2: profit, and money'), ('Adjusted', 'Lesson 3: what do they leave out?'), ('Limit', 'Lesson 4: how close are they to the edge?'), ('Quotes', 'Lesson 5: is it really in the report?'), ('Text', 'The text of all 12 pages, line by line')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Cash', 'Profit, and money', 'Million US dollars', [50, 13, 13, 10], 'B5'); head(w, 4, ['', '2025', '2024', 'Page'])
    for r, x in ((5, ['Sales', 412, 376, 4]), (6, ['Cost of goods sold', 231, 207, 4]), (7, ['Profit for the year', 8.6, 12.6, 4]), (8, ['Cash from the business', -1.5, 19, 6]), (9, ['Money from customers, not paid yet', 67, 50, 5]), (10, ['Inventory', 96.5, 82, 5])): put(w, r, x)
    for r, t, f, z in ((12, 'Cash for each dollar of profit', '={c}8/{c}7', '0.00'), (13, 'Customers pay after … days', '={c}9/{c}5*365', '0'), (14, 'Goods stay in the warehouse for … days', '={c}10/{c}6*365', '0')):
        w[f'A{r}'] = t; [ans(w, f'{c}{r}', f.format(c=c)) for c in 'BC']; todo(w, f'B{r}:C{r}', z)
    w['A16'] = 'If customers still paid as fast as in 2024, more cash:'; ans(w, 'B16', '=B9-B5*C9/C5'); todo(w, 'B16:B16', '0.0'); fmt(w, 'B5:C10', '#,##0.0;-#,##0.0')
    w = b.sheet('Adjusted', 'What do they leave out?', 'Million US dollars', [44, 13, 44], 'B5'); head(w, 4, ['One-off costs', 'Amount', 'What for'])
    for i, (y, v, t) in enumerate(ONE): put(w, 5 + i, [y, v, t]); w[f'A{5+i}'].alignment = Alignment(horizontal='left')
    w['A10'] = 'Five years together'; ans(w, 'B10', '=SUM(B5:B9)'); w['A11'] = 'Average of a year'; ans(w, 'B11', '=AVERAGE(B5:B9)'); w['A13'] = 'EBITDA 2025, as adjusted by the company'; w['B13'] = 42.5; w['A14'] = 'EBITDA 2025, with all costs'; ans(w, 'B14', '=B13-B9'); w['A15'] = 'EBITDA 2024, with all costs'; ans(w, 'B15', '=41-B8'); w['A16'] = 'Change, adjusted'; ans(w, 'B16', '=B13/41-1'); w['A17'] = 'Change, with all costs'; ans(w, 'B17', '=B14/B15-1'); fmt(w, 'B5:B13', '0.0'); todo(w, 'B10:B11', '0.0'); todo(w, 'B14:B15', '0.0'); todo(w, 'B16:B17', '0.0%')
    w = b.sheet('Limit', 'How close are they to the edge?', 'Million US dollars. The banks allow 2.0 times', [52, 15, 15], 'B5'); head(w, 4, ['', 'Adjusted', 'With all costs'])
    put(w, 5, ['Loans', 96, 96]); put(w, 6, ['Cash', 12, 12]); w['A7'] = 'Net debt'; ans(w, 'B7', '=B5-B6'); ans(w, 'C7', '=C5-C6'); put(w, 8, ['EBITDA', 42.5, 33]); w['A9'] = 'Net debt, times EBITDA'; ans(w, 'B9', '=B7/B8'); ans(w, 'C9', '=C7/C8'); w['A11'] = 'EBITDA at the limit of 2.0'; ans(w, 'B11', '=B7/2'); w['A12'] = 'So it may fall by'; ans(w, 'B12', '=B8-B11'); w['A13'] = 'So it may fall by, %'; ans(w, 'B13', '=B12/B8'); w['A15'] = 'Loans to pay back until 30 June 2026'; w['B15'] = 60; w['A16'] = 'Cash today'; w['B16'] = 12; w['A17'] = 'Missing, without a new loan'; ans(w, 'B17', '=B15-B16'); fmt(w, 'B5:C16', '0.0'); todo(w, 'B7:C7', '0.0'); todo(w, 'B9:C9', '0.00'); todo(w, 'B11:B12', '0.0'); todo(w, 'B13:B13', '0.0%'); todo(w, 'B17:B17', '0.0')
    w = b.sheet('Quotes', 'Is it really in the report?', 'Eight sentences for our boss. The third column is what should be on the page', [46, 8, 56, 12], 'A5'); head(w, 4, ['We write', 'Page', 'Words from the report', 'Found?'])
    for i, (a, n, q) in enumerate(QUOTES): put(w, 5 + i, [a, n, q]); ans(w, f'D{5+i}', f'=IF(COUNTIF(Text!B$5:B$200,"*"&C{5+i}&"*")>0,"Found","No")')
    todo(w, 'D5:D12', 'General')
    from openpyxl.formatting.rule import FormulaRule
    for t, c, g in (('No', 'B3261E', 'FBE3E1'), ('Found', '1E6B3A', 'DDF3E4')): w.conditional_formatting.add('D5:D12', FormulaRule(formula=[f'D5="{t}"'], font=Font(color=c, bold=True), fill=fill(g)))
    w = b.sheet('Text', 'The text of all 12 pages', 'So that you can search it', [8, 130], 'A5'); head(w, 4, ['Page', 'Text'])
    for i, (n, t) in enumerate(lines()): put(w, 5 + i, [n, t])
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); report(f'{o}/finch-annual-report.pdf'); book(f'{o}/finch.xlsx', False); book(f'{o}/finch-finished.xlsx', True); show(f'{o}/finch-finished.xlsx')
