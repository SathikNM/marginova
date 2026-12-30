# GST numbers for made-up companies. The four digits of the PAN are 0000, which is never given out, so none of them can belong to a real business.
C = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def check(s):
    t = 0
    for i, c in enumerate(s): p = C.index(c) * (1 + i % 2); t += p // 36 + p % 36
    return C[(36 - t % 36) % 36]
def gst(state, five, last='K'): s = f'{state}{five}0000{last}1Z'; return s + check(s)
FORMULA = '=MID("{c}",MOD(36-MOD(SUMPRODUCT(INT((FIND(MID({x},ROW($1:$14),1),"{c}")-1)*(2-MOD(ROW($1:$14),2))/36)+MOD((FIND(MID({x},ROW($1:$14),1),"{c}")-1)*(2-MOD(ROW($1:$14),2)),36)),36),36)+1,1)'
