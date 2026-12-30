# Builds the Variance Commentary with AI files. Run: python aivariance.py OUTDIR
import sys
from openpyxl.formatting.rule import FormulaRule
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='7A5200', bold=True), fill=fill('FFE9B0'))
DET = [('Toy shops', 'Toy shops', 286000, 310000, 1), ('Online', 'Online', 142500, 120000, 1), ('Export', 'Export', 64000, 70000, 1), ('Materials', 'Wood', 76800, 68000, -1), ('Materials', 'Plastic', 54100, 52000, -1), ('Materials', 'Packaging', 56500, 55000, -1), ('Freight', 'Road', 14600, 14000, -1), ('Freight', 'Sea', 9400, 9000, -1), ('Freight', 'Air', 7900, 2000, -1),
       ('Payroll', 'Factory', 64300, 62000, -1), ('Payroll', 'Office', 54300, 58000, -1), ('Marketing', 'Online ads', 27600, 18000, -1), ('Marketing', 'Trade fair', 5600, 14000, -1), ('Marketing', 'Catalogue', 8000, 8000, -1), ('Warehouse', 'Rent', 12000, 12000, -1), ('Warehouse', 'Temporary staff', 6300, 2000, -1), ('Warehouse', 'Outside storage', 4500, 4000, -1), ('Office and IT', 'Office and IT', 14300, 14000, -1), ('Travel', 'Travel', 3100, 6000, -1)]
PROD = [('Blocks', 5000, 24, 4600, 24), ('Puzzles', 6000, 12, 7400, 11.5), ('Trains', 1500, 48, 900, 49), ('Games', 2300, 20, 2320, 20)]
REP = [('Rosa, factory', 'wood went up on 1 october, 340 to 384 a cubic metre. we used 200, same as planned. supplier says the price stays till january at least. overtime was bc the new machine came 2 weeks late, its running now'), ('Ben, sales', 'Trains arent lost!! PlayWorld took 500 pieces on 2 november instead of october. online was great, no idea why, ask Lea'), ('Lea, marketing', 'Everything as planned in October :)'), ('Omar, logistics', 'air freight: 3 shipments to PlayWorld and export, the factory was late so sea was too slow. temp staff for christmas started 2 weeks early'), ('Jana, HR', 'two open jobs in the office, one starts 1 december, the other one we are still looking')]
CLAIM = [('EBITDA was 28,800 below budget', 28800, "=-'P&L'!D16", 'Yes'), ('Wood cost 8,800 more', 8800, '=-Details!E8', 'Yes, Rosa'), ('We sold 420 more toys to shops', 420, '=Shops!D9-Shops!B9', 'Yes'), ('Air freight was 6,900 over', 6900, '=-Details!E13', 'Yes, Omar'), ('Online grew because of more ads', None, None, 'No. Nobody said so'), ('500 trains moved to November', None, None, 'Yes, Ben')]
LAST = [('Freight', 'Back on budget in October', 'Omar', "='P&L'!D9", 'No'), ('Office payroll', 'Both jobs filled by November', 'Jana', '=Details!E15', 'Open'), ('Travel', 'Stays under budget', 'Ben', "='P&L'!D15", 'Yes'), ('Outside storage', 'Ends on 30 September', 'Omar', '=Details!E21', 'No')]
def make(path, done):
    b = Book('Pinecrest Toys: October 2026', 'A made-up toy maker for the Marginova finance courses. No real company data.', [('P&L', 'October against budget'), ('Details', 'The lines behind the lines'), ('Shops', 'Four products: volume, mix and price'), ('Replies', 'What the managers wrote'), ('Evidence', 'Which reason has a proof?'), ('Claims', 'Every sentence in the comment, checked'), ('Promises', 'What we said last month')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None; mid = lambda w, r, cs: [w[f'{c}{r}'].__setattr__('alignment', Alignment(horizontal='center')) for c in cs]
    w = b.sheet('P&L', 'Pinecrest Toys: October 2026', 'US dollars. Worse than budget is in brackets', [24, 13, 13, 15, 12, 13], 'B5'); head(w, 4, ['Line', 'Actual', 'Budget', 'Better (worse)', '% of budget', 'Explain it?'])
    names = ['Toy shops', 'Online', 'Export', 'Revenue', 'Materials', 'Freight', 'Gross profit', 'Payroll', 'Marketing', 'Warehouse', 'Office and IT', 'Travel']
    rows = ['Toy shops', 'Online', 'Export', ('Revenue', '=SUM(#5:#7)'), 'Materials', ('x',)]; r = 5
    lay = [('Toy shops', None), ('Online', None), ('Export', None), ('Revenue', '=SUM(#5:#7)'), ('Freight', None), ('Materials', None), ('Payroll', None), ('Marketing', None), ('Warehouse', None), ('Office and IT', None), ('Travel', None), ('EBITDA', '=#8-SUM(#9:#15)')]
    for i, (n, f) in enumerate(lay):
        r = 5 + i; w[f'A{r}'] = n
        for c, d in (('B', 'C'), ('C', 'D')): w[f'{c}{r}'] = f.replace('#', c) if f else f'=SUMIF(Details!$A$5:$A$23,$A{r},Details!{d}$5:{d}$23)'
        s = f'=B{r}-C{r}' if i < 4 or n == 'EBITDA' else f'=C{r}-B{r}'; w[f'D{r}'] = s; w[f'E{r}'] = f'=D{r}/C{r}'
        if f: total(w, r, 6)
        else: ans(w, f'F{r}', f'=IF(AND(ABS(D{r})>=3000,ABS(E{r})>=5%),"Yes","")'); mid(w, r, 'F'); todo(w, f'F{r}:F{r}', 'General')
    fmt(w, 'B5:D16', N); fmt(w, 'E5:E16', '0.0%;(0.0%);-'); w.conditional_formatting.add('F5:F15', FormulaRule(formula=['F5="Yes"'], **YEL))
    w = b.sheet('Details', 'The lines behind the lines', 'US dollars. Look here before you say “on budget”', [18, 20, 13, 13, 15, 13], 'A5'); head(w, 4, ['Line', 'Part', 'Actual', 'Budget', 'Better (worse)', 'Hidden?'])
    for i, (l, p, a, c, s) in enumerate(DET):
        r = 5 + i; put(w, r, [l, p, a, c]); w[f'E{r}'] = f'=C{r}-D{r}' if s > 0 else f'=D{r}-C{r}'
        ans(w, f'F{r}', f'=IF(AND(ABS(E{r})>=3000,INDEX(\'P&L\'!$F$5:$F$16,MATCH(A{r},\'P&L\'!$A$5:$A$16,0))<>"Yes"),"Look","")'); mid(w, r, 'F')
    fmt(w, 'C5:E23', N); todo(w, 'F5:F23', 'General'); w.conditional_formatting.add('F5:F23', FormulaRule(formula=['F5="Look"'], **YEL))
    w = b.sheet('Shops', 'Toy shops: more toys, less money', 'Pieces and US dollars', [16, 13, 12, 13, 12, 15, 15, 4, 30, 13], 'B5'); head(w, 4, ['Product', 'Budget pieces', 'Budget price', 'Actual pieces', 'Actual price', 'Budget sales', 'Actual sales'])
    for i, x in enumerate(PROD): r = 5 + i; put(w, r, x); w[f'F{r}'] = f'=B{r}*C{r}'; w[f'G{r}'] = f'=D{r}*E{r}'
    w['A9'] = 'All'
    for c in 'BDFG': w[f'{c}9'] = f'=SUM({c}5:{c}8)'
    w['C9'] = '=F9/B9'; w['E9'] = '=G9/D9'; total(w, 9, 7); fmt(w, 'B5:G9', N); fmt(w, 'C5:C9', '0.00'); fmt(w, 'E5:E9', '0.00')
    head(w, 4, ['Why did sales change?', 'US$'], 9)
    for r, (t, f) in enumerate([('Volume: more or fewer toys', '=(D9-B9)*C9'), ('Mix: other toys than planned', '=SUMPRODUCT(D5:D8,C5:C8)-D9*C9'), ('Price: another price than planned', '=G9-SUMPRODUCT(D5:D8,C5:C8)'), ('All three', '=SUM(J5:J7)'), ('Real change', '=G9-F9')], 5): w[f'I{r}'] = t; ans(w, f'J{r}', f)
    todo(w, 'J5:J9'); w['A12'] = 'If PlayWorld had taken its 500 trains in October'; ans(w, 'G12', '=G9+500*E7'); todo(w, 'G12:G12')
    w = b.sheet('Replies', 'What the managers wrote', 'Copied from the chat, with all the mistakes', [20, 130], None); head(w, 4, ['Who', 'Message'])
    for i, x in enumerate(REP): put(w, 5 + i, x); w[f'A{5+i}'].font = Font(bold=True); w[f'B{5+i}'].alignment = Alignment(wrap_text=True, vertical='top'); w.row_dimensions[5 + i].height = 32
    w = b.sheet('Evidence', 'Which reason has a proof?', 'US dollars. Proof means: the number and the reason fit together', [24, 14, 44, 18, 22, 13], 'A5'); head(w, 4, ['Line', 'Better (worse)', 'Reason', 'Who said it', 'The proof in dollars', 'Not explained'])
    ev = [('Wood', '=Details!E8', 'Price 340 to 384 from 1 October', 'Rosa', '=-(384-340)*200'), ('Air freight', '=Details!E13', 'Three shipments, the factory was late', 'Omar', None), ('Trains to shops', '=Shops!G7-Shops!F7', 'PlayWorld took 500 trains on 2 November', 'Ben', '=-500*49'), ('Online ads', '=Details!E16', 'Lea says “as planned”', 'Nobody', None), ('Trade fair', '=Details!E17', 'Lea says “as planned”', 'Nobody', None), ('Temporary staff', '=Details!E20', 'Christmas staff started 2 weeks early', 'Omar', None), ('Office payroll', '=Details!E15', 'Two open jobs', 'Jana', None)]
    for i, x in enumerate(ev):
        r = 5 + i; w[f'A{r}'] = x[0]; w[f'B{r}'] = x[1]
        for c, v in zip('CDE', x[2:]): ans(w, f'{c}{r}', v)
        if x[4]: ans(w, f'F{r}', f'=B{r}-E{r}')
        else: ans(w, f'E{r}', 'Ask for the bill or number' if x[3] != 'Nobody' else 'None. Ask again')
    todo(w, 'C5:F11'); fmt(w, 'B5:B11', N); fmt(w, 'F5:F11', '#,##0;(#,##0);0')
    w = b.sheet('Claims', 'Check every sentence', 'One row for each number and each reason in the comment', [36, 16, 16, 12, 28, 14], 'A5'); head(w, 4, ['The comment says', 'Number in the text', 'Number in the file', 'Same?', 'Did somebody confirm it?', 'Keep it?'])
    for i, (t, a, f, y) in enumerate(CLAIM):
        r = 5 + i; w[f'A{r}'] = t; w[f'B{r}'] = a; ans(w, f'C{r}', f); ans(w, f'E{r}', y); mid(w, r, 'DF')
        if a: ans(w, f'D{r}', f'=IF(ROUND(B{r}-C{r},0)=0,"Yes","No")')
        ans(w, f'F{r}', f'=IF(AND(D{r}<>"No",LEFT(E{r},3)="Yes"),"Keep","Change")')
    todo(w, 'C5:F10'); fmt(w, 'B5:C10', N)
    for t, k in (('No', RED), ('Yes', GRN)): w.conditional_formatting.add('D5:D10', FormulaRule(formula=[f'D5="{t}"'], **k))
    for t, k in (('Change', RED), ('Keep', GRN)): w.conditional_formatting.add('F5:F10', FormulaRule(formula=[f'F5="{t}"'], **k))
    w = b.sheet('Promises', 'What did we say last month?', 'From the September comment', [20, 34, 12, 16, 12, 44], 'A5'); head(w, 4, ['Line', 'We said', 'Who', 'October, better (worse)', 'Kept?', 'What we write now'])
    now = ['Sea is too slow when the factory is late. The machine is running now', 'One person starts on 1 December', 'Nothing to say', 'Omar: when does it really end?']
    for i, (l, t, who, f, k) in enumerate(LAST): r = 5 + i; put(w, r, [l, t, who]); w[f'D{r}'] = f; ans(w, f'E{r}', k); ans(w, f'F{r}', now[i]); mid(w, r, 'E')
    fmt(w, 'D5:D8', N); todo(w, 'E5:F8', 'General')
    for t, k in (('No', RED), ('Yes', GRN), ('Open', YEL)): w.conditional_formatting.add('E5:E8', FormulaRule(formula=[f'E5="{t}"'], **k))
    b.save(path)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); make(f'{o}/pinecrest.xlsx', False); make(f'{o}/pinecrest-finished.xlsx', True); show(f'{o}/pinecrest-finished.xlsx')
