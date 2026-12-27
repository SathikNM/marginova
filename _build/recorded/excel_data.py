# 2026 actuals from the Excel course, for the courses that follow it
import re, os
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'excel.py')).read().split('LINES = ')[0]
_src = re.sub(r'from openpyxl.*\n', '', _src); _g = {}; exec(_src, _g)
ledger = _g['ledger']; budget26 = _g['budget']
orders = [2000, 2150, 2700, 3200, 3700, 4000, 3900, 3600, 3000, 3100, 3500, 3000]
def year(account): return [sum(v for a, _, _, v in ledger(m) if a == account) for m in range(1, 13)]
