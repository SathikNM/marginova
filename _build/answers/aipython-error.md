**This error is good news. Python tells you exactly where the problem is:** `'1,023.95'`. For you, it’s a number. For Python, the comma makes it a text.

**The quick fix that you’ll find everywhere is dangerous:**

| | Dollars | Rows without a number |
|---|---|---|
| Quick fix, errors='coerce' | 43,902.40 | 49 |
| Clean first, then convert | **117,249.38** | 0 |

It doesn’t repair the 49 rows. It throws their amounts away, and then the red text is gone. So 73,346.98 dollars are gone, too.

**What’s really in the column:** 46 amounts with a comma, and 3 refunds in brackets, like (120.50). In accounting, brackets mean minus.

```
sales = pd.read_csv('agency-sales.csv')

def clean(text):
    text = text.replace(',', '')
    if text.startswith('('):
        return -float(text.strip('()'))
    return float(text)

sales['amount'] = sales['amount'].apply(clean)
print(round(sales['amount'].sum(), 2))
print(sales['amount'].isna().sum(), 'rows are empty')
```

**Check it:** 135 invoices, no empty rows, and 117,249.38 dollars. Please compare that with the list of your agencies.
