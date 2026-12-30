# The skill, the safety card, the prompt pack and the practice cases for Copilot in Excel for Finance. Run: python copilotxl_pack.py OUTDIR
import sys
from datetime import date
from book import *; from pack import *
K, NM = 'copilotxl', 'Copilot in Excel for Finance'; o = sys.argv[1]; f = lambda x: f'{x:,.0f}'.replace('-', '−')
# case 1: the clean list, then the nine problems
D = ['Kitchen', 'Rooms', 'Reception', 'Garden']
CL = [(2, 'Kitchen', 'Fruit and vegetables', 640), (2, 'Rooms', 'Towels', 1180), (3, 'Garden', 'Plants', 310), (3, 'Reception', 'Printer paper', 85), (4, 'Kitchen', 'Fish', 520), (5, 'Rooms', 'Laundry', 960), (6, 'Kitchen', 'Meat', 890), (6, 'Garden', 'Fuel for the mower', 45), (9, 'Rooms', 'Soap and shampoo', 430), (9, 'Kitchen', 'Fruit and vegetables', 610), (10, 'Reception', 'Key cards', 240), (11, 'Kitchen', 'Dairy', 375), (12, 'Rooms', 'Laundry', 980), (12, 'Garden', 'Repair of the fence', 720), (13, 'Kitchen', 'Wine', 1340), (16, 'Rooms', 'Lamps', 560), (16, 'Kitchen', 'Fruit and vegetables', 655), (17, 'Reception', 'Flowers', 120), (18, 'Kitchen', 'Wine, two boxes sent back', -180), (19, 'Rooms', 'Laundry', 940), (20, 'Kitchen', 'Meat', 910), (23, 'Garden', 'Plants', 150), (23, 'Kitchen', 'Fruit and vegetables', 630), (24, 'Reception', 'Flowers', 120), (25, 'Rooms', 'Laundry', 970), (26, 'Kitchen', 'Fish', 540), (27, 'Rooms', 'Bed sheets', 1450), (30, 'Kitchen', 'Dairy', 390)]
RAW = [[date(2026, 11, d), *r] for d, *r in CL]; RAW[4][1] = 'kitchen'; RAW[8][1] = 'Room'; RAW[12][1] = 'Rooms '; RAW[14][3] = '1,340 USD'; RAW[21][3] = '150 USD'; RAW[10][0] = '10 Nov 26'; RAW[19][0] = '19.11.2026'
RAW.insert(27, list(RAW[26])); RAW.insert(10, list(RAW[9])); assert len(RAW) == 30
tot = sum(r[3] for r in CL); raw = sum(r[3] for r in RAW if not isinstance(r[3], str)); dup = 1450 + 610; txt = 1340 + 150; assert raw + txt - dup == tot
by = {d: sum(r[3] for r in CL if r[1] == d) for d in D}; print(raw, tot, by)
# case 2
W = [('North', 40000, 42500, 31000), ('South', 52000, 49400, 36100), ('West', 28000, 30800, 21900), ('East', 60000, 57600, 45500)]
S26 = sum(x[2] for x in W); S25 = sum(x[1] for x in W); C26 = sum(x[3] for x in W); g = [x[2] / x[1] - 1 for x in W]; print(S25, S26, C26, S26 / S25 - 1, sum(g) / 4, 1 - C26 / S26, S26 - 49400)
b = Book('Data for the three practice cases', 'Made-up data for the Marginova finance courses. No real company data.', [('Expenses', 'Case 1: 30 lines, nine problems'), ('Formulas', 'Case 2: six formulas from an AI'), ('Notes', 'Case 3: how somebody does a report')])
w = b.sheet('Expenses', 'Hotel Belmar: expenses in November 2026', 'US dollars. Nobody has touched it yet', [14, 14, 30, 13], 'A5'); head(w, 4, ['Date', 'Team', 'What', 'Amount'])
for i, r in enumerate(RAW):
    put(w, 5 + i, r); w[f'A{5+i}'].number_format = 'd mmm yyyy'; w[f'D{5+i}'].number_format = '#,##0;-#,##0'
    if isinstance(r[0], date): w[f'A{5+i}'].alignment = Alignment(horizontal='right')
w = b.sheet('Formulas', 'Baxter Wholesale: sales by region, October', 'US dollars. An AI wrote the six formulas below the table', [30, 14, 14, 14, 46], 'A5'); head(w, 4, ['Region', 'Sales 2025', 'Sales 2026', 'Cost 2026'])
for i, r in enumerate(W): put(w, 5 + i, list(r))
fmt(w, 'B5:D8', N); head(w, 11, ['Question', 'Result', 'Right?', 'Should be', 'What’s wrong?'])
for i, (t, v, z) in enumerate([('All sales in 2026', '=SUM(C5:C8)', N), ('Growth of all sales', '=AVERAGE(C5/B5-1,C6/B6-1,C7/B7-1,C8/B8-1)', P), ('Margin in 2026, dollars', '=SUM(C5:C8)-SUM(D5:D8)', N), ('Margin in 2026, percent', '=(SUM(C5:C8)-SUM(D5:D8))/SUM(D5:D8)', P), ('Sales in the region South', '=SUMIFS(C5:C8,A5:A8,"South")', N), ('Sales without East', '=SUM(C5:C7)-C6', N)]): r = 12 + i; w[f'A{r}'] = t; w[f'B{r}'] = v; w[f'B{r}'].number_format = w[f'D{r}'].number_format = z
todo(w, 'C12:C17', 'General'); todo(w, 'D12:D14', N); todo(w, 'D15:D17', N); todo(w, 'E12:E17', 'General'); w['D13'].number_format = w['D15'].number_format = P
w = b.sheet('Notes', 'Pilot Desk, a software company: how Maya does the report', 'Maya wrote this down before going on holiday', [100], 'A4')
for i, t in enumerate(['“I get the file from the billing system, usually on the 3rd. Sometimes there are test customers in it. Their names start with TEST. I take them out.”', '“Then I add up the invoices for each plan: Start, Team and Company. Customers who left have a minus. That’s okay, that stays.”', '“I compare the total with the billing system. The number’s on the first page of the PDF. If it’s different, I call Leo.”', '“I write a few sentences for the boss. Last time I wrote that Team is lower because of the price increase. But that was only my idea, and it was wrong.”', '“Oh, and if a customer has no plan, I ask Sales. Don’t guess.”']): w[f'A{4+i}'] = t; w[f'A{4+i}'].alignment = Alignment(wrap_text=True, vertical='top'); w.row_dimensions[4 + i].height = 36
b.save(f'{o}/practice-cases.xlsx')
SKILL = '''---
name: monthly-sales-report
description: Use this when the monthly sales export is in the sheet Export, and the user wants the report, the checks and three sentences about the month.
---

# Monthly sales report

## Before you start
- The workbook needs the sheets Export, Prices, Report and Checks. If one is missing, stop and ask.
- Never change the sheet Export.

## Steps
1. Copy Export to a new sheet called Clean. In the copy:
   - one name for each shop: New York, Boston, Chicago, Online
   - real dates, and real numbers in the column Sales
   - delete the second line if the same order number is there twice, with the same amount
   - keep lines with a minus, because they are returns
2. Fill in Report with formulas, not numbers. The percent margin is margin divided by sales. Never use an average of percentages.
3. Fill in Checks: lines before and after, sales before and after, and the difference with a reason.
4. Write three sentences: the result, the shop that is furthest from the budget, and one question for that shop.

## Stop and ask if
- one check says No. Say which one, and do not repair it.
- a shop has no budget.
- two lines have the same order number, but different amounts.
- a name could be two shops.

## Never
- write a reason that is not in the file
- delete a line without telling the user which one
- hide a line, a column or a sheet

## At the end, show
| What | Number |
|---|---|
| Lines before and after | |
| Sales before and after | |
| Cells that you changed | |
| Checks with a No | |
'''
open(f'{o}/SKILL.md', 'w').write(SKILL)
d = Doc('Three practice cases', 'Work on these like you would at your job. The data is in practice-cases.xlsx. You can do them with Copilot, with another AI, or by hand. Plan 30 minutes for each case.', NM)
d.h('Case 1: the hotel’s expense list').p('Hotel Belmar has four teams: Kitchen, Rooms, Reception and Garden. The owner wants to know what each team spent in November.').p('Sheet Expenses: 30 lines, with nine problems.', 'What you have:').p('', 'What to hand in:').li(['Your first prompt. It only looks, and doesn’t change anything.', 'The nine problems, with their cells.', 'The total before and after, and the explanation for the difference, to the last dollar.', 'The amount for each team.', 'Two lines that look like a mistake, but are fine.'])
d.h('Case 2: formulas that lie').p('Baxter sells to shops in four regions. A colleague asked an AI for six formulas. There’s no error message, so the numbers went into a report.').p('Sheet Formulas: a table and six formulas.', 'What you have:').p('', 'What to hand in:').li(['Three formulas that are right, and how you know.', 'Three that are wrong, with the correct formula and the correct number.', 'For each wrong one: which sentence in the prompt would have stopped it?', 'Which of the three would hurt most in a talk with the owner, and why?'])
d.h('Case 3: write a skill').p('Maya makes the billing report at Pilot Desk. She’s going on holiday, and she left five notes.').p('Sheet Notes, and the file SKILL.md from this course as an example.', 'What you have:').p('', 'What to hand in:').li(['A file SKILL.md with a name, a description, steps, and a part called “Stop and ask if”.', 'At least three moments when the skill has to stop.', 'One rule that prevents Maya’s mistake from last month.', 'Two tests that you’d do before somebody else uses it.']); d.save(f'{o}/practice-cases.docx')
d = Doc('Answers to the practice cases', 'Try the cases first. Your words will be different, and that is fine. The numbers should be the same.', NM)
d.h('Case 1: the hotel’s expense list')
r_ = lambda c: ', '.join(f'{c}{5+i}' for i, r in enumerate(RAW) if ((c == 'B' and r[1] not in D) or (c == 'D' and isinstance(r[3], str)) or (c == 'A' and isinstance(r[0], str)))); du = [i for i in range(1, 30) if RAW[i] == RAW[i - 1]]
d.table(['Problem', 'How many', 'Where'], [['Team names', '3', r_('B')], ['Amounts that are text', '2', r_('D')], ['Dates that are text', '2', r_('A')], ['Lines that are there twice', '2', ', '.join(f'row {5+i}' for i in du)]], [6, 3, 7])
d.table(['Total', 'Dollars'], [['Excel adds up', f(raw)], ['Plus two amounts that are text', f(txt)], ['Minus two double lines', f(-dup)], ['The right total', f(tot)]], [8, 3]).table(['Team', 'Dollars'], [[k, f(v)] for k, v in by.items()] + [['All', f(tot)]], [8, 3])
d.p('The two boxes of wine that went back, −180. And flowers for 120, two times. The dates are different, 17 and 24 November, so it’s a bill for each week.', 'Fine, but they look strange:')
d.h('Case 2: formulas that lie').table(['Question', 'It says', 'Should be', 'Correct formula'], [['Growth of all sales', f'{sum(g)/4:.1%}', f'{S26/S25-1:.1%}', '=SUM(C5:C8)/SUM(B5:B8)-1'], ['Margin, percent', f'{(S26-C26)/C26:.1%}', f'{(S26-C26)/S26:.1%}', '=(SUM(C5:C8)-SUM(D5:D8))/SUM(C5:C8)'], ['Sales without East', f(42500 + 30800), f(S26 - 57600), '=SUM(C5:C7)']], [4.2, 2.5, 2.5, 7.5])
d.p(f'All sales, the margin in dollars ({f(S26-C26)}) and the region South. Test them with a zero, or add them up on paper.', 'Right:').p('“All sales this year, divided by all sales last year.” “Margin divided by sales, not by cost.” “Leave out East, and nothing else.”', 'The sentences that were missing:').p('It divides by cost, and that’s a markup, not a margin. The owner may give a discount because of it. The other two are wrong as well, but somebody notices them sooner.', 'The margin hurts most:')
d.h('Case 3: write a skill').box('---\nname: monthly-billing-report\ndescription: Use this when the billing export for a month is in the workbook, and the user wants sales by plan.\n---\n1. Copy the export. Never change the original.\n2. Take out customers whose name starts with TEST. Show their names and the amount.\n3. Add up the invoices by plan: Start, Team, Company. Use formulas. Keep lines with a minus.\n4. Ask the user for the total on page one of the billing PDF, and compare.\n5. Write three sentences: the total, the plan that changed most, one question.\n\nStop and ask if:\n- a customer has no plan\n- the total is different from the PDF (Leo knows more)\n- a name has “test” in it, but doesn’t start with TEST\n\nNever write a reason that isn’t in the file. Write it as a question.')
d.p('Take away the plan of one customer. Does it stop? Then change one amount, so that the total doesn’t match the PDF. Does it name the difference, and not repair it?', 'Two tests:'); d.save(f'{o}/practice-answers.docx')
d = Doc('Before, during, after', 'One page for your desk. Checked with Microsoft’s pages in December 2026. Buttons move, so look around if something isn’t there.', NM)
d.h('Before').li(['Make a copy of the file. Turn AutoSave off if you only want to try something.', 'Look who else is in the file. They see each change.', 'Is this a work account, and may Copilot see this data?', 'Save as .xlsx, and set the calculation to Automatic (Formulas, Calculation Options). Copilot needs that to edit.', 'Look at the mode. Allow editing changes the workbook right away.'])
d.table(['Mode', 'What it does', 'Good for'], [['Chat only', 'Reads and answers', 'New files, questions'], ['Plan', 'Shows a plan, and waits', 'Cleaning, many steps'], ['Allow editing', 'Changes the workbook right away', 'Small jobs that you can check']], [3.5, 6, 6.5])
d.h('During').li(['Name the sheet, the range and the columns.', 'Write: “formulas, not numbers”.', 'Write the formula in words if there’s a percent: “margin divided by sales, for all products together”.', 'Say what it must not touch.', 'Press Stop if it goes in the wrong direction.'])
d.h('After').li(['Look at each change with Review edits. If you don’t have it yet, take the Review tab, Show Changes.', 'Compare lines and totals, before and after. Explain the difference.', 'Read one formula in each column.', 'Set one line to zero. Does the right cell change?', 'Compare one number in each chart with the table.', 'Something’s wrong? Undo this edit, Undo all, or Version History.'])
d.h('Don’t use it alone for').p('Numbers for a bank, an auditor, the tax office or a contract. Microsoft says in its own help pages that you shouldn’t rely on it for financial decisions. It’s a helper, and you sign.'); d.save(f'{o}/copilot-safety-card.docx')
prompt_pack(f'{o}/copilot-prompt-pack.docx', K, NM, 'Twelve prompts for Copilot in Excel. Change the parts in [brackets].', ['Start with Chat only, then Plan, then Allow editing.', 'Name your sheets and columns. “This table” isn’t clear if there are three.', 'Work in a copy until you trust a prompt.', 'If a prompt works three months in a row, make a skill out of it.'],
 ['Look at two of the cells yourself.', 'Lines and totals, before and after. Can you explain the difference?', 'Set one line to zero in Clean, and look at the report.', 'Divide all margins by all sales, on your calculator.', 'Break one check on purpose. Does it stop?'],
 [('Formulas', [('Explain a formula', 'somebody left you a monster.', 'Explain the formula in [cell], step by step, from the inside to the outside. Use the numbers that are there now.\nThen tell me when it would give a wrong result without an error message. Can you write it in two or three shorter steps? Don’t change anything.', 'Follow the numbers for one row.'), ('Find typed numbers', 'you get a model from somebody else.', 'Look at the sheet [name], range [range]. Which cells have a typed number, although the cells next to them have a formula?\nShow the cell, the number, and what the formula would give. Don’t change anything.', 'Click on three of the cells.'), ('Why is there an error?', 'you see #N/A, #REF! or #DIV/0!.', 'The cell [cell] shows [error]. Go back to the first cell where it starts, and tell me the reason in one sentence.\nCorrect the reason. Don’t hide the error with IFERROR.', 'Is the error gone, and is there a real number?')]),
  ('Analysis', [('A PivotTable with a check', 'you want to see a list from different sides.', 'Make a PivotTable from the sheet [name] on a new sheet: [rows] down, months across, sum of [column].\nCompare the grand total with the sum of the column in the list. Tell me both numbers.', 'Are both numbers the same?'), ('What changed most?', 'you have two months or two years.', 'Compare [column] and [column] in the sheet [name]. Which five lines explain most of the change in the total?\nShow dollars first, then percent. Write formulas. If the file doesn’t say why, write a question and not a reason.', 'Do the five lines and the rest add up to the total change?')]),
  ('Before you send a file', [('A last look', 'the file goes to your boss or a client.', 'Look at the whole workbook before I send it. Are there hidden sheets, columns or lines, comments, links to other files, names of people, or totals that don’t match?\nMake a list with the cells. Don’t change anything.', 'Open the hidden sheets yourself.'), ('A page to read it', 'nobody knows how your file works.', 'Add a sheet called Read me at the front. In simple words: what’s this file for, what’s in each sheet, which cells do I type into, which checks have to say Yes, and what do I do each month?\nAt most 15 lines.', 'Let a colleague do one step with it.')])])
