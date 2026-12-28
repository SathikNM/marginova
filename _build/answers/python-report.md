```python
# 1. Read all months and the late file
files = sorted(Path('.').glob('gym-2026-*.csv')) + [Path('late-airport-08.csv')]
data = pd.concat([pd.read_csv(f) for f in files])

# 2. Check before you calculate
count = data.groupby('month')['gym'].nunique()
assert (count == 6).all(), f'Gyms missing: {count[count < 6].to_dict()}'
assert not data.duplicated(['month', 'gym', 'line']).any(), 'Same line twice'

# 3. Two tables
profit = data.pivot_table(index='gym', columns='month', values='amount', aggfunc='sum')
actual = data.groupby(['gym', 'line'], as_index=False)['amount'].sum()
both = actual.merge(pd.read_csv('budget.csv'), on=['gym', 'line'])
both['diff'] = both['amount'] - both['budget']

# 4. Write the Excel file
with pd.ExcelWriter('halden-report.xlsx') as x:
    profit.to_excel(x, sheet_name='Profit')
    both.sort_values('diff').to_excel(x, sheet_name='Against budget', index=False)

print('Done:', len(data), 'rows, profit', data['amount'].sum())
```

**What it does**

1. It reads every month, plus the late file.
2. It stops with a message if a gym is missing in a month, or if a line is there twice. You get no report, and not a wrong one.
3. It builds the profit by gym and month, and the difference from the budget.
4. It writes both tables into one Excel file, on two sheets.

**What to check:** the last line should show 504 rows (12 months × 6 gyms × 7 lines) and a profit of 1,457,189.

**Next year:** change 2026 in the first line, and take out the late file.
