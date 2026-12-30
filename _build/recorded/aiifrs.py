# Builds the workbooks for IFRS and GAAP Research with AI. Run: python aiifrs.py OUTDIR
import sys, os
from datetime import date
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4')); YEL = dict(font=Font(color='8A6100', bold=True), fill=fill('FFF1CC')); D = lambda d, m, y=2026: date(y, m, d); Z = '#,##0;-#,##0;0'
MO = 'January February March April May June July August September October November December'.split()
ENG = [12000] * 5 + [16000] * 7; MAT = [2000, 3000, 3000, 6000, 6000] + [4000] * 7; TR = [0] * 9 + [5000, 5000, 0]; OV = [0, 0] + [1000] * 10
FACT = [(D(12, 1), 'We looked at five kinds of light, and had no idea yet which one would work'), (D(20, 4), 'The first lamp worked for 100 hours'), (D(4, 5), 'Two shops told us in writing that they want to buy 6,000 lamps'), (D(15, 5), 'The board said: we’ll finish it, and we’ll sell it'), (D(1, 6), 'The bank loan arrived. Now there’s enough money to finish it'), (D(1, 6), 'From today, each hour is written down for this project'), (D(18, 12), 'The lamp is ready for sale. The first one goes out in January')]
CLAIM = [('IAS 38', 57, 'All six conditions have to be true at the same time', 'Yes', 'Six conditions, a to f. All of them'), ('IAS 38', 54, 'Research is never an asset', 'Yes', 'Research is always a cost of the year'), ('IAS 38', 65, 'Once the six are true, you can also add the costs of earlier months', 'No', 'Only from that day on. Paragraph 71 says it again'), ('IAS 38', 67, 'Training for the team is part of the asset', 'No', 'Training is on the list of costs that stay out'), ('IAS 38', 140, 'Small companies can skip the conditions', 'No', 'The standard ends at paragraph 133. It’s invented')]
RULES = [('IFRS 18', 'IFRS', 'New income statement, with a fixed line for operating profit. Replaces IAS 1', D(1, 1, 2027), 'Yes. And 2026 is needed again, for comparison'), ('ASU 2025-06', 'US GAAP', 'Software for our own use: no more project stages', D(16, 12, 2027), 'Only the app, and only for the US numbers')]
def book(path, done):
    b = Book('Juniper Lamps: one lamp, two sets of rules', 'A made-up company, for the Marginova finance courses. The rules are real, as of December 2026. Read the original before you decide.', [('Facts', 'Lesson 1: what happened, and when'), ('Costs', 'Lessons 1 and 3: what the new lamp cost in 2026'), ('Check', 'Lesson 2: five sentences from a chatbot. Which ones are true?'), ('Compare', 'Lesson 3: the profit with IFRS, and with US GAAP'), ('Rules', 'Lesson 4: from when does a new rule count?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Facts', 'What happened in 2026?', 'The project is called Dusk. It’s a lamp that gets warmer in the evening', [14, 78, 34], 'A5'); head(w, 4, ['Date', 'What happened', 'Which condition does it help?'])
    for i, r in enumerate(FACT): put(w, 5 + i, list(r)); ans(w, f'C{5+i}', ['Still research', 'It can be finished (a)', 'Somebody will buy it (d)', 'We want to, and we can (b, c)', 'Enough money (e)', 'We can measure it (f)', 'Ready'][i])
    fmt(w, 'A5:A11', DT); [setattr(w[f'A{k}'], 'alignment', Alignment(horizontal='left')) for k in range(5, 12)]; todo(w, 'C5:C11', 'General')
    w = b.sheet('Costs', 'What did the new lamp cost?', 'Dollars, 2026', [16, 13, 13, 13, 16, 13, 14, 4, 30, 14], 'B5'); head(w, 4, ['Month', 'Engineers', 'Material', 'Training', 'General office', 'Together', 'Asset, IFRS'])
    for i, m in enumerate(MO): k = 5 + i; put(w, k, [m, ENG[i], MAT[i], TR[i], OV[i], f'=SUM(B{k}:E{k})']); ans(w, f'G{k}', f'=IF(ROW()>=10,B{k}+C{k},0)')
    w['A17'] = '2026'; [w.__setitem__(f'{c}17', f'=SUM({c}5:{c}16)') for c in 'BCDEFG']; total(w, 17, 7); fmt(w, 'B5:G17', Z); todo(w, 'G5:G16', Z); w['I5'] = 'All six true from'; w['J5'] = D(1, 6); w['J5'].number_format = DT; w['I6'] = 'Cost of the year, IFRS'; ans(w, 'J6', '=F17-G17'); w['I7'] = 'Cost of the year, US GAAP'; ans(w, 'J7', '=F17'); todo(w, 'J6:J7', Z)
    if done:
        for i in range(12): w[f'G{5+i}'] = f'=IF({i+1}>=MONTH($J$5),B{5+i}+C{5+i},0)'
    w = b.sheet('Check', 'Five sentences from a chatbot', 'Made up for this lesson. Open the original for each one', [12, 13, 62, 12, 56], 'A5'); head(w, 4, ['Standard', 'Paragraph', 'What the chatbot says', 'Is it true?', 'What’s really there'])
    for i, r in enumerate(CLAIM): k = 5 + i; put(w, k, list(r[:3])); ans(w, f'D{k}', r[3]); ans(w, f'E{k}', r[4])
    w['C11'] = 'True'; w['C12'] = 'Wrong, or invented'; ans(w, 'D11', '=COUNTIFS(D5:D9,"Yes")'); ans(w, 'D12', '=COUNTIFS(D5:D9,"No")'); fmt(w, 'B5:B9', '0'); todo(w, 'D5:E9', 'General'); todo(w, 'D11:D12', '0'); w['C14'] = 'Read the originals for free: ifrs.org (you may have to sign up) and asc.fasb.org'
    for t, s in (('Yes', GRN), ('No', RED)): w.conditional_formatting.add('D5:D9', FormulaRule(formula=[f'D5="{t}"'], **s))
    w = b.sheet('Compare', 'One company, two profits', 'Before tax, 2026, dollars', [52, 14, 14, 62], 'B5'); head(w, 4, ['', 'IFRS', 'US GAAP', 'Why?'])
    rows = [('Profit without the lamp and without the old stock', 400000, 400000, 'The same'), ('Costs of the new lamp', '=-Costs!J6', '=-Costs!J7', 'IAS 38: from 1 June, it’s an asset. ASC 730: always a cost of the year'), ('Old lamps are worth more again', '=MIN(B12,B13)-B11', 0, 'IAS 2: back up, but never above what they cost. ASC 330: stays down')]
    for i, r in enumerate(rows):
        k = 5 + i; w[f'A{k}'] = r[0]
        if i == 0: w[f'B{k}'] = r[1]; w[f'C{k}'] = r[2]; w[f'D{k}'] = r[3]
        else: ans(w, f'B{k}', r[1]); ans(w, f'C{k}', r[2]); ans(w, f'D{k}', r[3])
    w['A8'] = 'Profit before tax'; ans(w, 'B8', '=SUM(B5:B7)'); ans(w, 'C8', '=SUM(C5:C7)'); total(w, 8, 4)
    for k, t, v in ((10, 'The old lamps', None), (11, 'In the books since 2025, after a write-down of 30,000', 50000), (12, 'What they cost', 80000), (13, 'What we could sell them for today', 70000)):
        w[f'A{k}'] = t
        if v: w[f'B{k}'] = v
    w['A10'].font = Font(bold=True); fmt(w, 'B5:C5', Z); fmt(w, 'B11:B13', Z); todo(w, 'B6:C7', Z); todo(w, 'D6:D7', 'General'); todo(w, 'B8:C8', Z)
    w = b.sheet('Rules', 'From when does a new rule count?', 'Checked in December 2026. Check it again, when you read this', [15, 11, 66, 16, 13, 13, 13, 46], 'B5'); head(w, 4, ['New rule', 'For', 'What’s new?', 'Years that start from', D(1, 1, 2026), D(1, 1, 2027), D(1, 1, 2028), 'Do we need it?'])
    for i, r in enumerate(RULES):
        k = 5 + i; put(w, k, list(r[:4])); ans(w, f'H{k}', r[4])
        for c in 'EFG': ans(w, f'{c}{k}', f'=IF({c}$4>=$D{k},"Yes","Not yet")')
    fmt(w, 'D5:D6', DT); fmt(w, 'E4:G4', DT); todo(w, 'E5:H6', 'General'); w.conditional_formatting.add('E5:G6', FormulaRule(formula=['E5="Yes"'], **GRN)); w['A8'] = 'Both can be used earlier, if you want to. Our years start on 1 January.'; b.save(path)
o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/juniper.xlsx', False); book(f'{o}/juniper-finished.xlsx', True); show(f'{o}/juniper-finished.xlsx')
