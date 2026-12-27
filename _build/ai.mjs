// AI agents, readiness questions, prompts and short projects.
export const agents = [
  { name: 'Close checker', tryId: 'bank-matcher', when: 'Days 1 to 3', does: 'Compares ledger, bank and supplier statements, and lists what does not match.', never: 'Posts a journal', signs: 'Your accountant', first: 'Bank and supplier matching' },
  { name: 'Bill reader', tryId: 'duplicate-finder', when: 'Every day', does: 'Reads supplier invoices, suggests the account and flags duplicates or changed bank details.', never: 'Pays a bill', signs: 'Whoever approves payments', first: 'Supplier invoices' },
  { name: 'Commentary writer', tryId: 'commentary-writer', when: 'Days 5 to 7', does: 'Drafts the reasons behind each variance, with a source for every number.', never: 'Sends a report', signs: 'The finance lead', first: 'Monthly commentary' },
  { name: 'Cash forecaster', tryId: 'cash-forecaster', when: 'Every Monday', does: 'Rolls the 13-week forecast forward and explains each large miss.', never: 'Moves money', signs: 'The owner or finance lead', first: 'Weekly cash forecast' },
  { name: 'Collections assistant', tryId: 'overdue-ranker', when: 'Every week', does: 'Ranks overdue invoices and drafts a polite reminder that fits each customer.', never: 'Emails a customer by itself', signs: 'The account manager', first: 'Overdue invoices' },
  { name: 'Board question finder', tryId: 'board-questions', when: 'Before each meeting', does: 'Reads the pack as a director would, and lists the hard questions and weak answers.', never: 'Shares the pack', signs: 'The CEO', first: 'Board pack review' }
];

// [area, question, [answers worth 0, 1, 2]]
export const readiness = [
  ['Data', 'Do your monthly numbers live in one accounting system?', ['Several files', 'Mostly', 'Yes, all of them']],
  ['Data', 'Can you export a clean ledger without fixing it by hand?', ['No', 'With some work', 'Yes']],
  ['Data', 'Do the same names for customers, products and accounts appear everywhere?', ['No', 'Mostly', 'Yes']],
  ['Routine', 'Do you close the month by a fixed working day?', ['No fixed day', 'Usually', 'Every month']],
  ['Routine', 'Are the steps written down, so someone else could do them?', ['In one person’s head', 'Partly', 'Yes']],
  ['Routine', 'Do the same reports go out in the same format each month?', ['No', 'Some do', 'Yes']],
  ['Control', 'Does a second person approve payments and journals?', ['No', 'Large ones only', 'Always']],
  ['Control', 'Have you written down which AI tools staff may use with company data?', ['No', 'Informally', 'Yes']],
  ['People', 'Has someone in finance used AI on real work in the last month?', ['No', 'A little', 'Often']],
  ['People', 'Is there one person who would own an AI project?', ['No', 'Maybe', 'Yes']]
];

// [name, when to use it, prompt, what to check afterwards]
export const prompts = [
  ['Explain a variance', 'After the month closes', 'You are helping me write monthly management commentary. Below is a profit and loss table with actual, budget and variance.\n\n1. State the result in one sentence.\n2. Name the three largest causes, each with its amount.\n3. For every number you write, give the row and column it came from.\n4. If the table does not show the cause, write "cause not in the data" and list the question I should ask.\n\nDo not guess a reason.\n\n[paste table]', 'Add up the causes. They should equal the total variance.'],
  ['Find what is wrong with my forecast', 'Before you share it', 'Act as a sceptical finance director. Here are the assumptions behind my forecast and the last 12 months of actual results.\n\nList the five assumptions that look least consistent with history. For each one, quote my number, quote the historical number, and say what would have to change for mine to be right. Order them by effect on profit.\n\n[paste assumptions and history]', 'Check each historical number it quotes against your own file.'],
  ['Prepare for board questions', 'The day before the pack goes out', 'Read this board summary as an independent director with ten minutes to spare.\n\nWrite the eight questions you would ask, hardest first. After each one, say whether the summary answers it, partly answers it or does not answer it. Do not suggest answers.\n\n[paste summary with names removed]', 'Fix every "does not answer" before you send the pack.'],
  ['Turn numbers into plain words', 'When readers are not finance people', 'Rewrite the text below for a business owner who has no finance training.\n\nKeep every number exactly as it is. Use short sentences. Replace each finance term with everyday words, or explain it in a few words the first time. Do not add any fact that is not in the text.\n\n[paste text]', 'Compare the numbers before and after, one by one.'],
  ['Draft a payment reminder', 'Once a week', 'Draft a short, polite email asking a customer to pay an overdue invoice.\n\nInvoice: [number], amount [amount], due [date], [n] days late. History: [usually on time / often late]. Goal: get a payment date, not an argument.\n\nGive me two versions: one for a good customer who slipped, one for a customer who is often late.', 'Read it aloud, then send it yourself from your own account.'],
  ['Check a spreadsheet formula', 'When you inherit a file', 'Explain this spreadsheet formula step by step in plain words. Then list any input that would make it return a wrong answer without showing an error, and suggest a simple test for each.\n\n[paste formula and say what each cell contains]', 'Run the tests it suggests in a copy of the file.'],
  ['Build a low case', 'Before a big commitment', 'Here is my base case for next year. Build a low case that could really happen, not a disaster.\n\nChange no more than four assumptions, and make them fit together. For example, if sales fall, say what happens to stock and to customer payment days. Show old value, new value and the reason in a table. Ask me for anything you need before you start.\n\n[paste base case]', 'Put the new inputs in your own model. Do not use totals the AI calculated.'],
  ['Learn a concept', 'For students', 'I am studying finance and want to understand [concept].\n\nGive me one small example with numbers. Then ask me a question about it and wait for my answer. If I am wrong, show me where my thinking went off and ask a new one. Stop after three correct answers in a row.', 'Do the same sum by hand, or compare it with our glossary.']
];

// [name, what you send, what you get, working days, service id]
export const projects = [
  ['Model review', 'Your financial model', 'A list of errors ranked by how much they change the answer, and a repaired copy', 5, 'financial-modelling'],
  ['13-week cash set-up', 'Bank balances, open invoices and payment dates', 'A working cash forecast and a one-hour handover', 5, 'cash-flow-planning'],
  ['Pricing check', 'Sales by product, with prices, discounts and costs', 'Margin by product and customer, and the prices to look at first', 7, 'pricing-profitability'],
  ['Board pack redesign', 'Your last pack', 'A shorter pack in a format you can refill every month', 7, 'board-investor-reporting'],
  ['KPI starter set', 'Your goals and current reports', 'Five to ten measures with written definitions, owners and targets', 5, 'variance-analysis'],
  ['Budget second opinion', 'Your draft budget and last year’s results', 'The assumptions most likely to fail, and a low case', 5, 'budgeting-forecasting'],
  ['Funding rehearsal', 'Your forecast and pitch or loan request', 'A practice session with hard questions, and notes on every weak answer', 3, 'strategic-planning'],
  ['AI starting plan', 'A list of monthly tasks and the systems you use', 'Which task to automate first, the controls it needs and what to leave alone', 5, 'ai-finance'],
  ['Close tune-up', 'Your month-end steps and dates', 'A day-by-day calendar with the bottleneck removed', 7, 'management-reporting']
];
