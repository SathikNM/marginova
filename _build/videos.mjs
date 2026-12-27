// The video library. To add your own recording:
//   put the .mp4 and a cover picture in /videos and set file: 'my-video', or set youtube: 'https://youtu.be/...' instead.
// "scenes" is the text of the video: [seconds, sentence]. It is drawn as captions and printed as the transcript.
export const videos = [
  { id: 'profit-bridge', file: 'profit-bridge', title: 'How to read a profit bridge', line: 'Profit moved by 3. Four separate things moved it, and each one has an owner.',
    next: [['article-sales-up-profit-flat.html', 'Read the full example'], ['reports.html#price-volume-mix', 'Get the Excel file']],
    scenes: [[3.5, ''], [6, 'Budget profit was 145. Actual profit was 148. Nothing to see?'], [4, 'A bridge opens up the gap between them.'], [4.5, 'Selling more units added 28.'], [4.5, 'Discounts took back 10.'], [4.5, 'Higher supplier prices took another 18.'], [5.5, 'Lower overheads added 3, and that brings us to 148.'], [6, 'The total moved by 3. Underneath, 59 went up or down.'], [7, 'Each bar has an owner, so someone can act on it.'], [4, '']] },
  { id: 'markup-and-margin', file: 'markup-and-margin', title: 'Markup is not margin', line: 'The same 25% gives two prices. On 10,000 units, the wrong one costs 66,667.',
    next: [['tools.html#price', 'Work out your own price'], ['article-markup-vs-margin.html', 'Read the guide']],
    scenes: [[3.5, ''], [5, 'An item costs 80, and the owner wants a 25% margin.'], [5.5, 'The team adds 25% to the cost and sells at 100.'], [6, 'Profit is 20 out of a price of 100. That is a 20% margin, not 25%.'], [5.5, 'To keep 25% of the price, divide the cost by 0.75.'], [5.5, 'The right price is 106.67, which leaves a profit of 26.67.'], [6.5, 'The gap is 6.67 a unit. On 10,000 units, that is 66,667.'], [6, 'Markup divides profit by cost. Margin divides profit by price.'], [4, '']] },
  { id: 'profit-without-cash', file: 'profit-without-cash', title: 'Profitable, and out of cash', line: 'Sales grow, every month makes a profit, and the bank balance still falls below zero.',
    next: [['reports.html#13-week-cash', 'Get the cash forecast file'], ['article-13-week-cash.html', 'Build a 13-week forecast']],
    scenes: [[3.5, ''], [5.5, 'A company sells 100 in month 1. Sales grow by 20 every month.'], [5.5, 'It earns 25% on each sale, so every month makes a profit.'], [6, 'But it pays its costs now, and customers pay two months later.'], [6.5, 'Cash starts at 200. By month 3 only 30 is left.'], [4.5, 'Now let customers pay just one month later than that.'], [6.5, 'Cash falls below zero in month 3, while profit keeps growing.'], [6.5, 'Profit tells you if the work pays. Cash tells you if you can carry on.'], [4, '']] }
];
