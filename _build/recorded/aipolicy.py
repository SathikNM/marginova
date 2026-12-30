# Builds the workbook for AI Policy and Controls for Finance Teams: Halvorsen Logistics. Run: python aipolicy.py OUTDIR
import sys, os, random
from datetime import date, timedelta
from book import *
from openpyxl.formatting.rule import FormulaRule
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); YEL = dict(font=Font(color='8A5A00', bold=True), fill=fill('FFE7B8')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
TOOLS = ['Company AI', 'Private chatbot', 'Translator on the web', 'AI in the phone', 'None']
JOBS = [('Write e-mails to customers', 'Private chatbot', 'Names'), ('Explain formulas', 'Company AI', 'Nothing'), ('Sum up contracts', 'Private chatbot', 'Contracts'), ('Translate invoices', 'Translator on the web', 'Names'), ('Comments for the monthly report', 'Company AI', 'Our numbers'), ('Notes from meetings', 'AI in the phone', 'Names'), ('I don’t use it', 'None', 'Nothing'), ('Check a budget', 'Private chatbot', 'Our numbers')]
N = [6, 5, 3, 4, 5, 2, 4, 3]
R = random.Random(12); SV = [j for j, n in zip(JOBS, N) for _ in range(n)]; R.shuffle(SV); assert len(SV) == 32
# use, data 1-3, decision 1-3 (who feels it if it's wrong), who sees the result 1-3
US = [('Explain an Excel formula', 1, 1, 1), ('Comments for the monthly report', 2, 2, 2), ('E-mail to a customer who pays late', 2, 2, 3), ('Sort the mails', 2, 1, 1), ('Sum up a contract', 3, 2, 1), ('Translate an invoice', 2, 1, 1), ('Decide who gets a credit limit', 3, 3, 3), ('Choose who gets an interview', 3, 3, 3), ('Text for the annual report', 2, 3, 3), ('Ideas for a slide', 1, 1, 1)]
def col(d, e, s): return 'Red' if d + e + s >= 9 or (d == 3 and e == 3) else 'Yellow' if d + e + s >= 5 or 3 in (d, e, s) else 'Green'
CHK = [('January', 41, 41, 38), ('February', 52, 52, 40), ('March', 66, 64, 31), ('April', 83, 83, 22), ('May', 97, 95, 11), ('June', 118, 118, 4)]
INC = [('A customer got the name of another customer', 'E-mail from a private chatbot', 'No rule about private accounts'), ('A wrong tax rate in the monthly report', 'Nobody opened the source', 'The checkbox is enough'), ('An offer with a price from 2024', 'An old file in the project', 'Nobody owns the files')]
def book(path, done):
    b = Book('Halvorsen Logistics', 'A made-up transport company, for the Marginova finance courses. 32 people in finance.', [('Survey', 'Lesson 1: what do people really do?'), ('Tools', 'Lesson 1: which tool, and which data?'), ('Uses', 'Lesson 2: green, yellow, red'), ('Rules', 'Lesson 3: 14 rules, or six?'), ('Checks', 'Lesson 4: is the control real?'), ('Log', 'Lesson 5: what went wrong')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Survey', 'What do you do with AI?', '32 answers, without names. The company has only paid for “Company AI”', [8, 36, 26, 18], 'A5'); head(w, 4, ['Person', 'What for?', 'Which tool?', 'What goes in?'])
    for i, r in enumerate(SV): put(w, 5 + i, [i + 1, *r])
    w = b.sheet('Tools', 'Which tool, and which data?', 'Count the answers from the survey', [26, 12, 14, 12, 14, 12], 'A5'); D_ = ['Nothing', 'Our numbers', 'Names', 'Contracts']; head(w, 4, ['Tool', *D_, 'Together'])
    for i, t in enumerate(TOOLS):
        k = 5 + i; w[f'A{k}'] = t
        for c in 'BCDE': ans(w, f'{c}{k}', f'=COUNTIFS(Survey!$C$5:$C$36,$A{k},Survey!$D$5:$D$36,{c}$4)')
        ans(w, f'F{k}', f'=SUM(B{k}:E{k})')
    w['A10'] = 'Together'; [ans(w, f'{c}10', f'=SUM({c}5:{c}9)') for c in 'BCDEF']; w['A12'] = 'People who work with AI'; ans(w, 'B12', '=F10-F9'); w['A13'] = 'Not with the company tool'; ans(w, 'B13', '=F6+F7+F8'); w['A14'] = 'Share'; ans(w, 'B14', '=B13/B12')
    todo(w, 'B5:F10', '0;-0;-'); todo(w, 'B12:B13', '0'); todo(w, 'B14:B14', '0%'); total(w, 10, 6)
    w = b.sheet('Uses', 'Green, yellow, red', '1 is harmless, and 3 is serious. Red: 9 points, or data and decision are both 3. Yellow: 5 points or more, or one 3', [38, 10, 12, 14, 10, 12, 44], 'A5'); head(w, 4, ['What for?', 'Data', 'Decision', 'Who sees it?', 'Points', 'Colour', 'What do we ask for?'])
    ASK = {'Green': 'Company AI, and nobody has to ask', 'Yellow': 'The same, and a person checks and signs', 'Red': 'Ask first. A person decides, and not the AI'}
    for i, r in enumerate(US):
        k = 5 + i; put(w, k, list(r)); ans(w, f'E{k}', f'=SUM(B{k}:D{k})'); ans(w, f'F{k}', f'=IF(OR(E{k}=9,AND(B{k}=3,C{k}=3)),"Red",IF(OR(E{k}>=5,MAX(B{k}:D{k})=3),"Yellow","Green"))'); ans(w, f'G{k}', ASK[col(*r[1:])])
    fmt(w, 'B5:D14', '0'); todo(w, 'E5:E14', '0'); todo(w, 'F5:G14', 'General')
    for t, z in (('Red', RED), ('Yellow', YEL), ('Green', GRN)): w.conditional_formatting.add('F5:F14', FormulaRule(formula=[f'F5="{t}"'], **z))
    w = b.sheet('Rules', 'The first draft: 14 rules', 'From the internet, and from a meeting. Can somebody check each one?', [6, 80, 16, 20], 'A5'); head(w, 4, ['No.', 'Rule', 'Can we check it?', 'Keep it?'])
    for i, (t, c, z) in enumerate([('AI shall be used responsibly and ethically at all times.', 'no', 'no'), ('Only work with “Company AI” if company data is in it.', 'yes', 'yes'), ('Employees must be aware of risks.', 'no', 'no'), ('No names of customers or staff. Take a code.', 'yes', 'yes'), ('AI is forbidden, except where it is allowed.', 'no', 'no'), ('A person checks each number that leaves finance, and signs.', 'yes', 'yes'), ('Outputs should be of high quality.', 'no', 'no'), ('AI never decides about people, credit, or payments.', 'yes', 'yes'), ('All prompts must be approved by the head of department.', 'yes', 'no. Nobody will do it'), ('Say it, if a text to customers is written by AI alone.', 'yes', 'yes'), ('Hallucinations must be avoided.', 'no', 'no'), ('Something went wrong? Tell Inger on the same day. Nobody gets into trouble.', 'yes', 'yes'), ('The policy is reviewed regularly.', 'no', 'no. Write a date'), ('Employees sign that they have read the 19 pages.', 'yes', 'no. Signing isn’t reading')]): put(w, 5 + i, [i + 1, t]); ans(w, f'C{5+i}', c); ans(w, f'D{5+i}', z)
    w['B19'] = 'Rules that stay'; ans(w, 'D19', '=COUNTIF(D5:D18,"yes")'); todo(w, 'C5:D19', 'General')
    w = b.sheet('Checks', 'Is the control real?', 'Texts from AI in the monthly reports. “Changed” means that somebody has corrected at least one word or number', [14, 12, 14, 14, 14, 14], 'A5'); head(w, 4, ['Month', 'Texts', 'Box ticked', 'Changed', 'Ticked, %', 'Changed, %'])
    for i, r in enumerate(CHK): k = 5 + i; put(w, k, list(r)); ans(w, f'E{k}', f'=C{k}/B{k}'); ans(w, f'F{k}', f'=D{k}/B{k}')
    w['A12'] = 'We’ve put five mistakes into the texts for June'; w['A13'] = 'Found'; w['B13'] = 1; w['A14'] = 'Share'; ans(w, 'B14', '=B13/5'); todo(w, 'E5:F10', '0%'); todo(w, 'B14:B14', '0%')
    w = b.sheet('Log', 'What went wrong', 'January to June. No names in this list', [46, 34, 36, 40], 'A5'); head(w, 4, ['What happened?', 'How?', 'What was missing?', 'What do we change?'])
    for i, (r, z) in enumerate(zip(INC, ['Company AI for all 32 people, and the private ones are blocked', 'Five test mistakes, each month', 'Each project has an owner, and a date'])): put(w, 5 + i, list(r)); ans(w, f'D{5+i}', z)
    todo(w, 'D5:D7', 'General'); b.save(path)
if __name__ == '__main__': o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/halvorsen.xlsx', False); book(f'{o}/halvorsen-finished.xlsx', True); show(f'{o}/halvorsen-finished.xlsx')
