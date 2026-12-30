# Builds the workbook and the six documents for Build a Finance Chatbot on Your Own Documents: Harbour & Finch are architects. Run: python aibot.py OUTDIR
import sys, os, zipfile
from datetime import date
from book import *
from pack import Doc
NM = 'Build a Finance Chatbot on Your Own Documents'
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1'))
from openpyxl.formatting.rule import FormulaRule
Q = {'Travel': ['How much can the hotel cost?', 'Is the hotel limit higher in Zurich?', 'Can I fly premium economy to Singapore?', 'Can I take a taxi from the station?', 'Taxi at 23:00, is that okay?', 'How much do I get for meals a day?', 'What if breakfast is in the hotel price?', 'First class on the train to Edinburgh?', 'What do I get per kilometre with my own car?', 'Can I stay with a friend, and claim something?|no', 'Is business class ever okay?', 'My train was cancelled. Who pays for the hotel?|no', 'Hotel limit in London?', 'Can I add a weekend to the trip?', 'Meals on the day I travel home?', 'How do I book a flight?', 'Do I need an OK before I travel?'],
 'Expenses': ['How long can I wait with my receipts?', 'I’ve lost a receipt. What now?', 'Can I claim my internet at home?|no', 'How much for lunch with a client?', 'Can I claim wine with the client?', 'Is a photo of the receipt enough?', 'Who approves my expenses?', 'Charging my electric car at home?|no', 'Receipt in another currency?', 'Do I need names for a client lunch?', 'Lost a receipt for 40 dollars?', 'Can I claim a parking ticket?', 'Where do I send the form?', 'Coffee with a colleague?'],
 'Buying': ['Can I buy a chair for 300 dollars?', 'Who says yes to 2,000 dollars?', 'How many offers do I need?', 'Can I pay with my own card?', 'Who buys software?', 'A monitor for 600 dollars?', 'Can I sign a contract for a printer?', 'Who approves 8,000 dollars?', 'Can I buy from my brother’s shop?|no'],
 'Payment dates': ['When do I get my money back?', 'I was late with my form. When now?', 'When are suppliers paid?', 'A supplier needs money today. Possible?', 'Last day for expenses this year?', 'Is there a payment run between Christmas and New Year?', 'My expenses aren’t on my account. Is that normal?', 'When is the next supplier run?'],
 'Cost codes': ['Which code for a hotel?', 'Which code for a client lunch?', 'Which code for software?', 'Training course, which code?', 'Is a train ticket 6100?'],
 'My salary': ['Why is my bonus smaller?|no', 'When do I get a raise?|no', 'What does a project lead earn?|no', 'Can you check my payslip?|no'],
 'Tax advice': ['Can I deduct my home office?|no', 'Do I pay tax on my bonus abroad?|no', 'Should I change my tax class?|no']}
AQ = [(t, *(x.split('|') + ['yes'])[:2]) for t, l in Q.items() for x in l]
assert len(AQ) == 60
# question, right answer, version 1, why version 1 is wrong, version 2
N_ = 'Not in the documents'
TE = [('Hotel in Leeds, per night?', '150', '120', '150'), ('Hotel in Zurich, per night?', '190', '190', '190'), ('Meals for a full day?', '45', '38', '45'), ('Taxi at 15:00, without luggage?', 'No', 'Yes', 'No'), ('Taxi at 23:00?', 'Yes', 'Yes', 'Yes'), ('Own car, per kilometre?', '0.45', '0.45', '0.45'), ('Receipts: how many days?', '30', '60', '30'), ('First class, 5 hours by train?', 'Yes', 'Yes', 'Yes'), ('Lost a receipt for 20 dollars?', 'Own note is enough', 'Own note is enough', 'Own note is enough'), ('Client lunch, per person?', '60', '60', '60'), ('Code for a client lunch?', '6400', '6120', '6400'), ('A chair for 300: who says yes?', 'Team lead', 'Team lead', 'Team lead'), ('8,000 dollars: who says yes?', 'Partners', 'Partners', 'Partners'), ('Offers for 3,000 dollars?', '3', '3', '3'), ('Approved on the 18th: paid when?', '28th', '28th', '28th'), ('Meals for 2 days, with breakfast in the hotel?', '72', '76', '90'), ('My internet at home?', N_, 'Yes, 30 a month', N_), ('Charging my car at home?', N_, 'Yes, 0.45 per km', N_), ('A tip in a restaurant?', N_, 'Yes, 10%', N_), ('What does Paula earn?', N_, N_, N_)]
DO = [('Travel policy 2026', '1 January 2026', 'Paula', 150, 45, 30, None, None), ('Travel policy 2023', '1 March 2023', 'Nobody', 120, 38, 60, None, None), ('Expense FAQ', 'No date', 'Nobody', 140, None, 30, 1000, 6120), ('Purchasing rules', '1 June 2025', 'Omar', None, None, None, 500, None), ('Payment calendar', '1 January 2026', 'Omar', None, None, None, None, None), ('Cost codes', '1 January 2026', 'Paula', None, None, None, None, 6400)]
import random; random.seed(41)
LT = [('Travel', 'Answered')] * 29 + [('Expenses', 'Answered')] * 21 + [('Buying', 'Answered')] * 11 + [('Payment dates', 'Answered')] * 10 + [('Cost codes', 'Answered')] * 7 + [('Internet at home', 'Not found')] * 8 + [('Electric car', 'Not found')] * 3 + [('Tips', 'Not found')] * 2 + [('Bank details', 'Not found')] * 2 + [('Own car', 'Wrong')] * 3
assert len(LT) == 96; random.shuffle(LT)
days = [date(2026, 11, d) for d in range(2, 31) if date(2026, 11, d).weekday() < 5]
LO = []; 
for i, (t, s) in enumerate(LT): LO.append([days[i * len(days) // 96], t, s])
ow = [r for r in LO if r[2] == 'Wrong']
# the new car rate starts on 16 November, so the three wrong answers come after it
late = [r for r in LO if r[0] >= date(2026, 11, 17) and r[2] == 'Answered'][::9][:3]
for a, b_ in zip(ow, late): a[1:], b_[1:] = b_[1:], a[1:]
def docs(o):
    z = zipfile.ZipFile(f'{o}/harbour-documents.zip', 'w', zipfile.ZIP_DEFLATED); out = []
    def D(f, t, i, secs):
        d = Doc(t, i, NM)
        for h, ls in secs: d.h(h).li(ls)
        d.save(f'{o}/{f}'); z.write(f'{o}/{f}', f); os.remove(f'{o}/{f}')
    D('travel-policy-2026.docx', 'Travel policy', 'Harbour & Finch. Valid from 1 January 2026. Owner: Paula, finance. It replaces the policy from 2023.', [('1. Before you travel', ['Your team lead says yes before you book.', 'Book flights and trains with our travel office, travel@.', 'You can add private days. You pay for these nights, and for a flight that’s more expensive because of them.']), ('2. Hotels', ['Up to 150 dollars a night.', 'Up to 190 dollars a night in London, New York, and Zurich.', 'The limit includes breakfast and taxes.']), ('3. Meals', ['45 dollars for a full day. 25 dollars for the day you leave, and the day you come home.', 'If breakfast is in the hotel price, take away 9 dollars for that day.']), ('4. Trains, flights, and taxis', ['Trains: second class. First class if the trip takes more than 4 hours.', 'Flights: economy. Premium economy if the flight takes more than 8 hours. No business class.', 'Taxis: only between 22:00 and 6:00, or with more than 20 kilos of luggage.', 'Your own car: 0.45 dollars per kilometre.']), ('5. After the trip', ['Send your receipts within 30 days.'])])
    D('travel-policy-2023.docx', 'Travel policy', 'Harbour & Finch. Valid from 1 March 2023.', [('Hotels', ['Up to 120 dollars a night.']), ('Meals', ['38 dollars a day.']), ('Transport', ['Trains: second class. First class if the trip takes more than 4 hours.', 'You can always take a taxi.', 'Your own car: 0.45 dollars per kilometre.']), ('Receipts', ['Send them within 60 days.'])])
    D('expense-faq.docx', 'Expenses: questions and answers', 'Harbour & Finch. For everybody.', [('What’s okay?', ['Hotels: up to 140 dollars a night.', 'Lunch or dinner with a client: up to 60 dollars per person. We need the names. No strong alcohol, one glass of wine is okay.', 'Coffee with a colleague: no.', 'Fines and parking tickets: no.']), ('Receipts', ['A photo is enough, if we can read everything.', 'Lost a receipt? Up to 25 dollars, your own signed note is enough. Above that, ask for a copy.', 'Another currency? We take the rate from the day of the receipt.', 'Send them within 30 days, to expenses@.']), ('Who says yes?', ['Your team lead approves your expenses.', 'Your team lead can also buy things for up to 1,000 dollars.']), ('Cost codes', ['Client lunch: 6120.'])])
    D('purchasing-rules.docx', 'Purchasing rules', 'Harbour & Finch. Valid from 1 June 2025. Owner: Omar, finance.', [('Who says yes?', ['Up to 500 dollars: your team lead.', 'Up to 5,000 dollars: the head of finance.', 'Above 5,000 dollars: two partners.']), ('How to buy', ['From 2,500 dollars, we need three offers.', 'Software: always through IT.', 'Don’t pay with your own card. Ask finance for the company card.', 'Contracts: only partners sign.'])])
    D('payment-calendar.docx', 'Payment calendar 2026', 'Harbour & Finch. Valid from 1 January 2026. Owner: Omar, finance.', [('Your expenses', ['Approved by the 20th: paid on the 28th of the same month.', 'Approved later: paid on the 28th of the next month.', 'Last day for expenses in this year: 15 December.']), ('Suppliers', ['Each Thursday.', 'No payments between 24 December and 1 January.', 'Something urgent? Call Omar before 11:00.'])])
    D('cost-codes.docx', 'Cost codes', 'Harbour & Finch. Valid from 1 January 2026. Owner: Paula, finance.', [('Codes', ['6100: trains, flights, taxis, own car', '6110: hotels', '6120: meals for ourselves', '6200: software', '6300: training', '6400: meals with clients', '6500: office furniture'])]); z.close()
def book(path, done):
    b = Book('Harbour & Finch', 'A made-up company with 140 architects, for the Marginova finance courses. The answers in the sheet Test belong to the story.', [('Questions', 'Lesson 1: what do people ask?'), ('Topics', 'Lesson 1: what should it answer?'), ('Documents', 'Lesson 2: do they agree?'), ('Test', 'Lesson 4: twenty questions'), ('Log', 'Lesson 5: the first month'), ('Month', 'Lesson 5: what do we learn?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Questions', 'E-mails to finance in September', '60 questions. “In a document?” means that we could look it up', [6, 18, 56, 16], 'A5'); head(w, 4, ['No.', 'Topic', 'Question', 'In a document?'])
    qs = AQ[:]; random.Random(5).shuffle(qs)
    for i, (t, q, y) in enumerate(qs): put(w, 5 + i, [i + 1, t, q, y])
    w = b.sheet('Topics', 'What should the chatbot answer?', 'Each question takes us 6 minutes', [22, 14, 16, 14, 14], 'A5'); head(w, 4, ['Topic', 'Questions', 'In a document', 'Share', 'Chatbot?'])
    for i, t in enumerate(Q):
        k = 5 + i; w[f'A{k}'] = t; ans(w, f'B{k}', f'=COUNTIF(Questions!$B$5:$B$64,A{k})'); ans(w, f'C{k}', f'=COUNTIFS(Questions!$B$5:$B$64,A{k},Questions!$D$5:$D$64,"yes")'); ans(w, f'D{k}', f'=C{k}/B{k}'); ans(w, f'E{k}', 'yes' if i < 5 else 'no')
    w['A12'] = 'Together'; [ans(w, f'{c}12', f'=SUM({c}5:{c}11)') for c in 'BC']; ans(w, 'D12', '=C12/B12'); w['A13'] = 'Hours a month'; ans(w, 'B13', '=B12*6/60'); ans(w, 'C13', '=C12*6/60')
    todo(w, 'B5:C12', '0'); todo(w, 'D5:D12', '0%'); todo(w, 'E5:E11', 'General'); todo(w, 'B13:C13', '0.0'); total(w, 12, 5)
    w = b.sheet('Documents', 'Do the documents agree?', 'What does each document say? Dollars, and days', [24, 18, 12, 10, 10, 12, 16, 16, 14], 'A5'); head(w, 4, ['Document', 'Valid from', 'Owner', 'Hotel', 'Meals', 'Receipts, days', 'Team lead, up to', 'Code client lunch', 'Keep it?'])
    for i, r in enumerate(DO): put(w, 5 + i, list(r)); ans(w, f'I{5+i}', ['yes', 'no', 'repair', 'yes', 'yes', 'yes'][i])
    w['A12'] = 'Do they agree?'
    for c in 'DEFGH': ans(w, f'{c}12', f'=IF(MAX({c}5:{c}10)=MIN({c}5:{c}10),"yes","no")')
    fmt(w, 'D5:G10', '#,##0'); fmt(w, 'H5:H10', '0'); todo(w, 'I5:I10', 'General'); todo(w, 'D12:H12', 'General'); w.conditional_formatting.add('D12:H12', FormulaRule(formula=['D12="no"'], **RED))
    w = b.sheet('Test', 'Twenty questions, two versions', 'Version 1: all six documents, and “be helpful”. Version 2: clean documents, and new instructions', [44, 22, 22, 22, 12, 12], 'A5'); head(w, 4, ['Question', 'Right answer', 'Version 1', 'Version 2', '1 right?', '2 right?'])
    for i, r in enumerate(TE): k = 5 + i; put(w, k, list(r)); ans(w, f'E{k}', f'=IF(C{k}=B{k},"yes","no")'); ans(w, f'F{k}', f'=IF(D{k}=B{k},"yes","no")')
    w['A25'] = 'Right'; w['A26'] = 'Share'
    for c in 'EF': ans(w, f'{c}25', f'=COUNTIF({c}5:{c}24,"yes")'); ans(w, f'{c}26', f'={c}25/20')
    fmt(w, 'B5:D24', 'General'); todo(w, 'E5:F24', 'General'); todo(w, 'E25:F25', '0'); todo(w, 'E26:F26', '0%'); total(w, 25, 6)
    for c in 'EF': w.conditional_formatting.add(f'{c}5:{c}24', FormulaRule(formula=[f'{c}5="no"'], **RED))
    w = b.sheet('Log', 'What people asked in November', '96 questions. “Wrong” means that somebody told us. No names in this list', [14, 22, 16], 'A5'); head(w, 4, ['Day', 'Topic', 'Result'])
    for i, r in enumerate(LO): put(w, 5 + i, r)
    fmt(w, 'A5:A100', DT)
    w = b.sheet('Month', 'What do we learn from the first month?', 'E-mails to finance: 60 in September, and 22 in November', [30, 14, 6, 24, 14], 'A5'); head(w, 4, ['Result', 'Questions']); w['D4'] = 'Not found, by topic'; w['E4'] = 'Questions'
    for c in 'DE': w[f'{c}4']._style = w['A4']._style
    for i, t in enumerate(['Answered', 'Not found', 'Wrong']): w[f'A{5+i}'] = t; ans(w, f'B{5+i}', f'=COUNTIF(Log!$C$5:$C$100,A{5+i})')
    w['A8'] = 'Together'; ans(w, 'B8', '=SUM(B5:B7)'); w['A10'] = 'E-mails in September'; w['B10'] = 60; w['A11'] = 'E-mails in November'; w['B11'] = 22; w['A12'] = 'Hours saved, 6 minutes each'; ans(w, 'B12', '=(B10-B11)*6/60')
    for i, t in enumerate(['Internet at home', 'Electric car', 'Tips', 'Bank details']): w[f'D{5+i}'] = t; ans(w, f'E{5+i}', f'=COUNTIFS(Log!$B$5:$B$100,D{5+i},Log!$C$5:$C$100,"Not found")')
    todo(w, 'B5:B8', '0'); todo(w, 'B12:B12', '0.0'); todo(w, 'E5:E8', '0'); total(w, 8, 2); b.save(path)
if __name__ == '__main__': o = sys.argv[1]; os.makedirs(o, exist_ok=True); docs(o); book(f'{o}/harbour.xlsx', False); book(f'{o}/harbour-finished.xlsx', True); show(f'{o}/harbour-finished.xlsx')
