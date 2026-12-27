"""Builds the Excel files in ../downloads. Run: python _build/workbooks.py (needs openpyxl).
Open and save each file in Excel afterwards, or recalculate with LibreOffice, so previews show values."""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parent.parent / "downloads"
BLUE, SKY, GOLD, PALE = "12398F", "4F7DE0", "F0AE1B", "E9EFFD"
N, P, D1 = '#,##0;(#,##0);"-"', '0.0%;(0.0%);"-"', '#,##0.00;(#,##0.00);"-"'
fill = lambda c: PatternFill("solid", fgColor=c)
line = Side(style="thin", color=BLUE)


class Sheet:
    def __init__(self, wb, name, title, sub, widths, first=False):
        self.ws = ws = wb.active if first else wb.create_sheet()
        ws.title = name
        ws.sheet_view.showGridLines = False
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[L(i)].width = w
        self.span = len(widths)
        for c in range(1, self.span + 1):
            ws.cell(1, c).fill = ws.cell(2, c).fill = fill(BLUE)
        self.put(1, 1, title, bold=True, size=16, color="FFFFFF")
        self.put(2, 1, sub, color="FFFFFF")
        ws.row_dimensions[1].height = 28
        ws.row_dimensions[2].height = 20
        ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 1
        ws.sheet_properties.pageSetUpPr.fitToPage = True

    def put(self, r, c, v, fmt=None, kind=None, bold=False, size=10, color=None, wrap=False, align=None):
        x = self.ws.cell(r, c, v)
        color = color or {"in": "0000FF", "link": "008000"}.get(kind, "000000")
        x.font = Font(name="Arial", size=size, bold=bold, color=color)
        if kind == "in":
            x.fill = fill("FFF9E5")
        if fmt:
            x.number_format = fmt
        x.alignment = Alignment(wrap_text=wrap, vertical="top" if wrap else "center", horizontal=align)
        return x

    def head(self, r, names, start=1):
        for i, n in enumerate(names):
            x = self.put(r, start + i, n, bold=True, color=BLUE, align="left" if start + i == 1 else "right", wrap=True)
            x.fill, x.border = fill(PALE), Border(bottom=line)

    def total(self, r, last=None):
        for c in range(1, (last or self.span) + 1):
            x = self.ws.cell(r, c)
            x.font = Font(name="Arial", size=10, bold=True, color=x.font.color if x.value is not None else "000000")
            x.border = Border(top=line)


def readme(wb, title, use, sheets, notes):
    s = Sheet(wb, "Read me", title, "Marginova sample. The company and all figures are made up.", [30, 90], first=True)
    r = 4
    for head, rows in (("How to use it", [(f"Step {i}", t) for i, t in enumerate(use, 1)]), ("Sheets", sheets),
                       ("Colours", [("Blue on cream", "Inputs. Replace these with your own numbers."), ("Black", "Formulas. Leave these alone."), ("Green", "Values linked from another sheet.")]),
                       ("Notes", notes)):
        s.put(r, 1, head, bold=True, size=12, color=BLUE)
        for a, b in rows:
            r += 1
            s.put(r, 1, a, wrap=True)
            s.put(r, 2, b, wrap=True)
            if len(b) > 95:
                s.ws.row_dimensions[r].height = 27
        r += 2


def tidy(ch, title, w=24, h=9.5):
    ch.title, ch.width, ch.height, ch.roundedCorners = title, w, h, False
    ch.title.overlay = False
    ch.x_axis.delete = ch.y_axis.delete = False
    ch.y_axis.number_format = "#,##0"
    if ch.legend:
        ch.legend.position, ch.legend.overlay = "b", False
    return ch


def bridge_chart(ws, top, n, title, anchor, floor=None):
    """Stacked columns from helper columns: hidden base, total, up, down."""
    ch = BarChart()
    ch.type, ch.grouping, ch.overlap, ch.gapWidth = "col", "stacked", 100, 40
    c0 = 8
    ch.add_data(Reference(ws, min_col=c0, max_col=c0 + 3, min_row=top, max_row=top + n), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=top + 1, max_row=top + n))
    for s, col in zip(ch.series, (None, BLUE, GOLD, SKY)):
        if col:
            s.graphicalProperties.solidFill = col
        else:
            s.graphicalProperties.noFill = True
        s.graphicalProperties.line.noFill = True
    tidy(ch, title)
    ch.legend = None
    if floor is not None:
        ch.y_axis.scaling.min = floor
    ws.add_chart(ch, anchor)


def bridge_helpers(s, top, n):
    """Column B holds values; first and last rows are totals. Helpers sit in H:K."""
    s.head(top, ["Base", "Total", "Adds", "Takes away"], 8)
    for i in range(1, n + 1):
        r = top + i
        if i in (1, n):
            f = ["=0", f"=B{r}", "=0", "=0"]
        else:
            run = f"SUM(B${top + 1}:B{r})"
            f = [f"=MIN({run},{run}-B{r})", "=0", f"=MAX(B{r},0)", f"=MAX(-B{r},0)"]
        for j, x in enumerate(f):
            s.put(r, 8 + j, x, N)


# ---------- figures shared with the website ----------
BUD_UNITS = [105, 106, 108.5, 110, 111, 113, 115, 116.5, 118, 119.5, 121, 123]
MKT = [55, 55, 56, 57, 58, 59, 60, 60, 60, 60, 60, 60]
ACT = {"Revenue": [1032, 1071, 1090, 1118, 1125, 1160, 1172, 1205, 1240], "Cost of sales": [621, 646, 660, 679, 684, 707, 722, 743, 768],
       "Payroll": [181] * 8 + [182], "Marketing": [55, 54, 56, 56, 55, 56, 56, 56, 54], "Rent and admin": [87, 88, 88, 88, 87, 88, 88, 88, 88]}
PL = ["Revenue", "Cost of sales", "Gross profit", "Payroll", "Marketing", "Rent and admin", "EBITDA"]


def management_report():
    wb = Workbook()
    readme(wb, "Monthly management report", ["Enter actual and budget figures on the Data sheet.", "Enter the three reasons for the gross profit change on the same sheet.", "Read the finished report on the Report sheet and rewrite the headline in your own words."],
           [("Data", "Month and year to date, actual and budget, plus the bridge inputs"), ("Report", "Measures, profit against budget, and the EBITDA bridge")],
           [("Units", "Thousands, any currency"), ("Effect on profit", "Positive helps profit and negative hurts it, on every line")])
    d = Sheet(wb, "Data", "Data", "Enter your figures here, in thousands", [34, 14, 14, 14, 14])
    d.head(4, ["Line", "Month actual", "Month budget", "YTD actual", "YTD budget"])
    vals = {"Revenue": (1240, 1180, 10213, 10030), "Cost of sales": (768, 708, 6230, 6018), "Payroll": (182, 180, 1630, 1620), "Marketing": (54, 60, 498, 520), "Rent and admin": (88, 87, 790, 783)}
    for i, (k, v) in enumerate(vals.items(), 5):
        d.put(i, 1, k)
        for j, x in enumerate(v, 2):
            d.put(i, j, x, N, "in")
    d.head(12, ["Why gross profit moved this month", "Amount"])
    for i, (k, v) in enumerate((("Volume", 28), ("Discounts", -10), ("Supplier prices", -18)), 13):
        d.put(i, 1, k); d.put(i, 2, v, N, "in")
    d.put(16, 1, "Check: explained less actual change"); d.put(16, 2, "=SUM(B13:B15)-((B5-B6)-(C5-C6))", N); d.total(16, 2)
    d.put(17, 1, '=IF(ABS(B16)<0.5,"The bridge explains the full change.","The bridge does not explain the full change. Review rows 13 to 15.")')
    d.head(19, ["Cash", "Amount"]); d.put(20, 1, "Cash at month end"); d.put(20, 2, 610, N, "in")

    s = Sheet(wb, "Report", "Management report, month 9", "Sample trading company, in thousands", [24, 13, 13, 13, 13, 13, 13, 11, 11, 11, 11])
    s.put(4, 1, "Sales beat budget by 60, but the extra sales added nothing to gross profit", bold=True, size=13, color=BLUE)
    s.head(6, ["Measure", "Actual", "Budget"])
    for r, (k, a, b, f) in enumerate((("Gross margin", "=B14/B12", "=C14/C12", P), ("EBITDA margin", "=B18/B12", "=C18/C12", P), ("Cash", "=Data!B20", None, N)), 7):
        s.put(r, 1, k); s.put(r, 2, a, f, "link" if "Data!" in a else None)
        if b: s.put(r, 3, b, f)
    s.head(11, ["Profit against budget", "Month actual", "Month budget", "Effect on profit", "YTD actual", "YTD budget", "Effect on profit"])
    src = {"Revenue": 5, "Cost of sales": 6, "Payroll": 7, "Marketing": 8, "Rent and admin": 9}
    for i, k in enumerate(PL):
        r = 12 + i
        s.put(r, 1, k)
        for c, dc in ((2, "B"), (3, "C"), (5, "D"), (6, "E")):
            q = L(c)
            f = f"=Data!{dc}{src[k]}" if k in src else (f"={q}12-{q}13" if k == "Gross profit" else f"={q}14-SUM({q}15:{q}17)")
            s.put(r, c, f, N, "link" if k in src else None)
        sign = ("B{0}-C{0}", "E{0}-F{0}") if k in ("Revenue", "Gross profit", "EBITDA") else ("C{0}-B{0}", "F{0}-E{0}")
        s.put(r, 4, "=" + sign[0].format(r), N); s.put(r, 7, "=" + sign[1].format(r), N)
        if k in ("Gross profit", "EBITDA"): s.total(r, 7)
    s.head(21, ["What moved EBITDA", "Amount"])
    for r, (k, f, kind) in enumerate((("Budget", "=C18", None), ("Volume", "=Data!B13", "link"), ("Discounts", "=Data!B14", "link"), ("Supplier prices", "=Data!B15", "link"), ("Overheads", "=SUM(D15:D17)", None), ("Actual", "=B18", None)), 22):
        s.put(r, 1, k); s.put(r, 2, f, N, kind)
    s.total(27, 2)
    s.put(28, 1, "Check: bridge less actual"); s.put(28, 2, "=SUM(B22:B26)-B27", N)
    bridge_helpers(s, 21, 6)
    bridge_chart(s.ws, 21, 6, "EBITDA, budget to actual (axis starts at 100)", "A30", 100)
    s.ws.freeze_panes = "B4"
    wb.active = 0; wb.save(OUT / "marginova-management-report.xlsx")


def budget_forecast():
    wb = Workbook()
    readme(wb, "Driver-based budget and rolling forecast", ["Set prices, units, people and other costs on the Drivers sheet.", "Each month, type the actual results into the Actual rows on the Forecast sheet and raise the month number.", "Read the landing point on the Summary sheet."],
           [("Drivers", "Every assumption behind the budget and the forecast"), ("Budget", "Twelve months of profit, calculated from the drivers"), ("Forecast", "Actual months, then forecast months"), ("Summary", "Full-year landing against budget, with a chart")],
           [("Units", "Thousands, any currency. Sales units are in thousands of items at a price of 10."), ("How the switch works", "Months up to the number on the Drivers sheet use actual results. Later months use the forecast drivers.")])
    M = [f"M{i}" for i in range(1, 13)]
    d = Sheet(wb, "Drivers", "Drivers", "Change the blue numbers", [34] + [9] * 12)
    d.put(4, 1, "Last month with actual results"); d.put(4, 2, 9, "0", "in")
    dv = DataValidation(type="whole", operator="between", formula1="0", formula2="12"); d.ws.add_data_validation(dv); dv.add("B4")
    rows = [("Units sold", BUD_UNITS, "#,##0.0"), ("Price per unit", [10] * 12, D1), ("Cost per unit", [6] * 12, D1), ("Headcount", [45] * 12, N), ("Average monthly pay", [4] * 12, D1), ("Marketing", MKT, N), ("Rent and admin", [87] * 12, N)]
    fc = [("Units sold", BUD_UNITS[:9] + [125, 126.2, 128.5]), ("Price per unit", [10] * 12), ("Cost per unit", [6.0] * 9 + [6.2] * 3), ("Headcount", [45] * 9 + [46] * 3), ("Average monthly pay", [4] * 12), ("Marketing", MKT), ("Rent and admin", [87] * 9 + [88] * 3)]
    for top, name, block in ((6, "Budget drivers", rows), (16, "Forecast drivers", [(a, b, rows[i][2]) for i, (a, b) in enumerate(fc)])):
        d.head(top, [name] + M)
        for i, (k, v, f) in enumerate(block, top + 1):
            d.put(i, 1, k)
            for j, x in enumerate(v, 2): d.put(i, j, x, f, "in")
    d.ws.freeze_panes = "B4"

    def pl(s, top, src):
        for i, k in enumerate(PL):
            r = top + 1 + i
            s.put(r, 1, k)
            for c in range(2, 14):
                q = L(c)
                g = {"Revenue": f"=Drivers!{q}{src}*Drivers!{q}{src+1}", "Cost of sales": f"=Drivers!{q}{src}*Drivers!{q}{src+2}", "Gross profit": f"={q}{top+1}-{q}{top+2}",
                     "Payroll": f"=Drivers!{q}{src+3}*Drivers!{q}{src+4}", "Marketing": f"=Drivers!{q}{src+5}", "Rent and admin": f"=Drivers!{q}{src+6}", "EBITDA": f"={q}{top+3}-SUM({q}{top+4}:{q}{top+6})"}[k]
                s.put(r, c, g, N, "link" if "Drivers!" in g else None)
            s.put(r, 14, f"=SUM(B{r}:M{r})", N, bold=True)
            if k in ("Gross profit", "EBITDA"): s.total(r, 14)

    b = Sheet(wb, "Budget", "Budget", "Calculated from the budget drivers, in thousands", [22] + [9] * 12 + [11])
    b.head(4, ["Line"] + M + ["Year"]); pl(b, 4, 7)
    b.put(12, 1, "Gross margin")
    for c in range(2, 15): b.put(12, c, f"=IF({L(c)}5=0,0,{L(c)}7/{L(c)}5)", P)
    b.ws.freeze_panes = "B5"

    f = Sheet(wb, "Forecast", "Rolling forecast", "Actual results replace forecast months as the year goes on, in thousands", [30] + [9] * 12 + [11])
    f.head(4, ["Actual results (enter)"] + M)
    for i, (k, v) in enumerate(ACT.items(), 5):
        f.put(i, 1, k)
        for c in range(2, 14): f.put(i, c, v[c - 2] if c - 2 < len(v) else None, N, "in")
    f.head(11, ["Forecast from drivers"] + M + ["Year"]); pl(f, 11, 17)
    f.head(20, ["Latest view"] + M + ["Year"])
    f.put(21, 1, "Source")
    for c in range(2, 14): f.put(21, c, f'=IF(COLUMN()-1<=Drivers!$B$4,"Actual","Forecast")', align="right")
    act_row = {"Revenue": 5, "Cost of sales": 6, "Payroll": 7, "Marketing": 8, "Rent and admin": 9}
    for i, k in enumerate(PL):
        r = 22 + i; f.put(r, 1, k)
        for c in range(2, 14):
            q = L(c)
            f.put(r, c, f'=IF({q}$21="Actual",{q}{act_row[k]},{q}{12+i})' if k in act_row else (f"={q}22-{q}23" if k == "Gross profit" else f"={q}24-SUM({q}25:{q}27)"), N)
        f.put(r, 14, f"=SUM(B{r}:M{r})", N, bold=True)
        if k in ("Gross profit", "EBITDA"): f.total(r, 14)
    f.ws.freeze_panes = "B5"

    s = Sheet(wb, "Summary", "Where will the year land?", "Actual months plus forecast, against budget, in thousands", [24, 13, 13, 16, 11] + [9] * 9)
    s.head(4, ["Full year", "Latest view", "Budget", "Effect on profit", "Change"])
    for i, k in enumerate(PL):
        r = 5 + i; s.put(r, 1, k); s.put(r, 2, f"=Forecast!N{22+i}", N, "link"); s.put(r, 3, f"=Budget!N{5+i}", N, "link")
        s.put(r, 4, f"=B{r}-C{r}" if k in ("Revenue", "Gross profit", "EBITDA") else f"=C{r}-B{r}", N); s.put(r, 5, f"=IF(C{r}=0,0,B{r}/C{r}-1)", P)
        if k in ("Gross profit", "EBITDA"): s.total(r, 5)
    s.put(12, 1, "Gross margin"); s.put(12, 2, "=B7/B5", P); s.put(12, 3, "=C7/C5", P)
    s.head(15, ["Revenue by month"] + M)
    for r, k, src in ((16, "Latest view", "Forecast!{}22"), (17, "Budget", "Budget!{}5")):
        s.put(r, 1, k)
        for c in range(2, 14): s.put(r, c, "=" + src.format(L(c)), N, "link")
    ch = LineChart(); ch.add_data(Reference(s.ws, min_col=1, max_col=13, min_row=16, max_row=17), from_rows=True, titles_from_data=True)
    ch.set_categories(Reference(s.ws, min_col=2, max_col=13, min_row=15))
    for q, c in zip(ch.series, (BLUE, GOLD)): q.graphicalProperties.line.solidFill, q.graphicalProperties.line.width, q.smooth = c, 28000, False
    tidy(ch, "Revenue by month (axis starts at 900)"); ch.y_axis.scaling.min = 900; s.ws.add_chart(ch, "A19")
    wb.save(OUT / "marginova-budget-and-forecast.xlsx")


def cash13():
    wb = Workbook()
    readme(wb, "13-week cash forecast", ["Enter opening cash and the minimum balance you agreed.", "Place each receipt and payment in the week it will reach the bank.", "Test a delay: change the late share to 20% and see what happens to the lowest week.", "Each week, compare the forecast with the bank and roll it forward."],
           [("Cash", "Inputs, forecast, minimum test and chart on one page")],
           [("Units", "Thousands, any currency"), ("Late receipts", "The late share moves that part of each week’s receipts into the next week. Week 13 late receipts fall outside the forecast.")])
    s = Sheet(wb, "Cash", "13-week cash forecast", "In thousands", [30] + [9] * 13 + [10])
    for r, (k, v, f) in enumerate((("Opening cash", 600, N), ("Agreed minimum", 350, N), ("Share of receipts one week late", 0, "0%")), 4):
        s.put(r, 1, k); s.put(r, 2, v, f, "in")
    s.head(8, ["Week"] + [str(i) for i in range(1, 14)] + ["Total"])
    rec = [240, 236, 268, 230, 238, 252, 245, 236, 214, 241, 262, 258, 330]
    out = [230, 262, 212, 272, 202, 206, 213, 290, 120, 198, 191, 212, 106]
    a, b = [round(x * .4) for x in rec], [round(x * .25) for x in rec]
    tax = [60 if i == 7 else 0 for i in range(13)]; loan = [12 if i in (3, 7, 11) else 0 for i in range(13)]
    pay = [150 if i in (4, 8, 12) else 0 for i in range(13)]; rent = [32 if i in (4, 8, 12) else 0 for i in range(13)]
    inp = [("Customer A", a), ("Customer B", b), ("Other customers", [r - x - y for r, x, y in zip(rec, a, b)])]
    outs = [("Payroll", pay), ("Rent", rent), ("Suppliers", [o - t - l for o, t, l in zip(out, tax, loan)]), ("Tax", tax), ("Loan payments", loan)]
    s.put(9, 1, "Opening cash")
    for i, (k, v) in enumerate(inp, 10):
        s.put(i, 1, k); [s.put(i, c, x, N, "in") for c, x in enumerate(v, 2)]
    s.put(13, 1, "Receipts after delay")
    for i, (k, v) in enumerate(outs, 14):
        s.put(i, 1, k); [s.put(i, c, x, N, "in") for c, x in enumerate(v, 2)]
    for r, k in ((19, "Total payments"), (20, "Net movement"), (21, "Closing cash"), (22, "Room above minimum"), (24, "Agreed minimum")): s.put(r, 1, k)
    for c in range(2, 15):
        q, p = L(c), L(c - 1)
        s.put(9, c, "=$B$4" if c == 2 else f"={p}21", N)
        s.put(13, c, f"=SUM({q}10:{q}12)*(1-$B$6)" + ("" if c == 2 else f"+SUM({p}10:{p}12)*$B$6"), N)
        s.put(19, c, f"=SUM({q}14:{q}18)", N); s.put(20, c, f"={q}13-{q}19", N); s.put(21, c, f"={q}9+{q}20", N)
        s.put(22, c, f"={q}21-$B$5", N); s.put(24, c, "=$B$5", N)
    for r in list(range(10, 21)): s.put(r, 15, f"=SUM(B{r}:N{r})", N, bold=True)
    for r in (13, 19, 21): s.total(r)
    s.ws.conditional_formatting.add("B22:N22", CellIsRule(operator="lessThan", formula=["0"], font=Font(name="Arial", color="A3231F", bold=True), fill=fill("FBE3E1")))
    s.put(4, 5, "Lowest cash"); s.put(4, 8, "=MIN(B21:N21)", N, bold=True); s.put(5, 5, "Lowest week"); s.put(5, 8, "=MATCH(H4,B21:N21,0)", "0", bold=True)
    s.put(6, 5, "Result"); s.put(6, 8, '=IF(H4<B5,"Below the minimum by "&TEXT(B5-H4,"#,##0"),"Above the minimum all the way")', bold=True)
    ch = BarChart(); ch.type, ch.gapWidth = "col", 40
    ch.add_data(Reference(s.ws, min_col=1, max_col=14, min_row=21), from_rows=True, titles_from_data=True); ch.series[0].graphicalProperties.solidFill = BLUE
    ln = LineChart(); ln.add_data(Reference(s.ws, min_col=1, max_col=14, min_row=24), from_rows=True, titles_from_data=True); ln.series[0].graphicalProperties.line.solidFill = GOLD; ln.series[0].smooth = False
    ch.set_categories(Reference(s.ws, min_col=2, max_col=14, min_row=8)); tidy(ch, "Closing cash by week", 28); ch += ln
    s.ws.add_chart(ch, "A26"); s.ws.freeze_panes = "B9"
    wb.save(OUT / "marginova-13-week-cash-forecast.xlsx")


def model():
    wb = Workbook()
    readme(wb, "Three-statement model", ["Pick a scenario on the Inputs sheet: 1 is base, 2 is high, 3 is low.", "Change any blue assumption for that scenario.", "Look at the Checks sheet first. If a check fails, do not use the results."],
           [("Inputs", "Scenario switch, assumptions and opening balance sheet"), ("Model", "Profit and loss, balance sheet and cash flow, linked"), ("Checks", "Five tests that must pass")],
           [("Units", "Thousands, any currency"), ("Interest", "Charged on the opening loan balance, which avoids a circular formula"), ("Tax", "Paid in the year it is charged. No credit is taken for losses.")])
    Y = [f"Year {i}" for i in range(1, 6)]
    s = Sheet(wb, "Inputs", "Inputs", "Change the blue numbers", [36] + [11] * 6)
    s.put(4, 1, "Scenario (1 base, 2 high, 3 low)", bold=True); s.put(4, 2, 1, "0", "in"); s.ws["B4"].fill = fill("FFFF00")
    dv = DataValidation(type="list", formula1='"1,2,3"', allow_blank=False); s.ws.add_data_validation(dv); dv.add("B4")
    s.put(4, 3, '=INDEX({"Base case","High case","Low case"},B4)', bold=True)
    A = [("Revenue growth", P, [.08, .08, .07, .06, .06], [.12, .13, .12, .10, .09], [-.05, .01, .03, .03, .03]),
         ("Gross margin", P, [.385, .387, .39, .392, .395], [.392, .398, .403, .408, .41], [.365, .36, .36, .362, .365]),
         ("Overheads, % of revenue", P, [.285, .28, .278, .276, .275], [.28, .272, .266, .262, .26], [.305, .305, .302, .30, .298]),
         ("Capital spending", N, [420, 440, 460, 480, 500], [520, 560, 600, 640, 660], [300, 300, 320, 330, 340]),
         ("Days to collect", "0", [43] * 5, [41] * 5, [55, 56, 56, 55, 55]), ("Days of stock", "0", [40] * 5, [39] * 5, [46] * 5), ("Days to pay suppliers", "0", [42] * 5, [42] * 5, [42] * 5)]
    row = {}
    for b, (name, idx) in enumerate((("Base case", 2), ("High case", 3), ("Low case", 4))):
        top = 16 + b * 9; s.head(top, [name] + Y)
        for i, a in enumerate(A, top + 1):
            s.put(i, 1, a[0]); [s.put(i, c, x, a[1], "in") for c, x in enumerate(a[idx], 2)]
    s.head(6, ["Live case (used by the model)"] + Y)
    for i, a in enumerate(A):
        r = 7 + i; row[a[0]] = r; s.put(r, 1, a[0])
        for c in range(2, 7): s.put(r, c, f"=CHOOSE($B$4,{L(c)}{17+i},{L(c)}{26+i},{L(c)}{35+i})", a[1])
    s.head(44, ["Fixed assumptions", "Value"])
    fixed = [("Revenue, year 0", 14010, N), ("Depreciation, % of opening fixed assets", .15, P), ("Interest rate", .07, P), ("Tax rate", .20, P), ("Loan repaid each year", 200, N), ("Dividends, % of net profit", .30, P)]
    for i, (k, v, f) in enumerate(fixed, 45): s.put(i, 1, k); s.put(i, 2, v, f, "in")
    s.head(53, ["Opening balance sheet", "Value"])
    for i, (k, v) in enumerate((("Cash", 610), ("Receivables", 1650), ("Stock", 950), ("Fixed assets", 2200), ("Payables", 1000), ("Loan", 1200), ("Share capital", 1000), ("Retained profit", 2210)), 54): s.put(i, 1, k); s.put(i, 2, v, N, "in")
    s.ws.freeze_panes = "B7"

    m = Sheet(wb, "Model", "Three-statement model", "In thousands. Year 0 is the opening position.", [34] + [12] * 6)
    m.put(3, 1, '="Scenario: "&Inputs!C4', bold=True, color=BLUE)
    h = ["Year 0"] + Y
    R = dict(rev=5, cos=6, gp=7, oh=8, ebitda=9, dep=10, ebit=11, int=12, pbt=13, tax=14, np=15, cash=18, ar=19, inv=20, fa=21, ta=22, ap=23, loan=24, cap=25, re=26, tl=27, c1=30, c2=31, c3=32, c4=33, c5=34, cfo=35, capex=36, rep=37, div=38, net=39, open=40, close=41)
    names = dict(rev="Revenue", cos="Cost of sales", gp="Gross profit", oh="Overheads", ebitda="EBITDA", dep="Depreciation", ebit="Operating profit", int="Interest", pbt="Profit before tax", tax="Tax", np="Net profit", cash="Cash", ar="Receivables", inv="Stock", fa="Fixed assets", ta="Total assets", ap="Payables", loan="Loan", cap="Share capital", re="Retained profit", tl="Total funding", c1="Net profit", c2="Add back depreciation", c3="Change in receivables", c4="Change in stock", c5="Change in payables", cfo="Cash from operations", capex="Capital spending", rep="Loan repaid", div="Dividends paid", net="Net cash movement", open="Opening cash", close="Closing cash")
    m.head(4, ["Profit and loss"] + h); m.head(17, ["Balance sheet"] + h); m.head(29, ["Cash flow"] + h)
    for k, r in R.items(): m.put(r, 1, names[k])
    I = lambda k, q: f"Inputs!{q}${row[k]}"
    m.put(R["rev"], 2, "=Inputs!B45", N, "link")
    for k, r in zip(("cash", "ar", "inv", "fa", "ap", "loan", "cap", "re"), range(54, 62)): m.put(R[k], 2, f"=Inputs!B{r}", N, "link")
    for c in range(2, 8):
        q, p, i = L(c), L(c - 1), L(c - 1)
        if c > 2:
            F = dict(rev=f"={p}5*(1+{I('Revenue growth', i)})", cos=f"={q}5*(1-{I('Gross margin', i)})", gp=f"={q}5-{q}6", oh=f"={q}5*{I('Overheads, % of revenue', i)}", ebitda=f"={q}7-{q}8", dep=f"={p}21*Inputs!$B$46", ebit=f"={q}9-{q}10",
                     int=f"={p}24*Inputs!$B$47", pbt=f"={q}11-{q}12", tax=f"=MAX({q}13,0)*Inputs!$B$48", np=f"={q}13-{q}14", cash=f"={q}41", ar=f"={q}5*{I('Days to collect', i)}/365", inv=f"={q}6*{I('Days of stock', i)}/365", fa=f"={p}21+{I('Capital spending', i)}-{q}10",
                     ap=f"={q}6*{I('Days to pay suppliers', i)}/365", loan=f"={p}24-MIN({p}24,Inputs!$B$49)", cap=f"={p}25", re=f"={p}26+{q}15+{q}38", c1=f"={q}15", c2=f"={q}10", c3=f"={p}19-{q}19", c4=f"={p}20-{q}20", c5=f"={q}23-{p}23",
                     cfo=f"=SUM({q}30:{q}34)", capex=f"=-{I('Capital spending', i)}", rep=f"={q}24-{p}24", div=f"=-MAX({q}15,0)*Inputs!$B$50", net=f"=SUM({q}35:{q}38)", open=f"={p}18", close=f"={q}40+{q}39")
            for k, f in F.items(): m.put(R[k], c, f, N)
        m.put(R["ta"], c, f"=SUM({q}18:{q}21)", N); m.put(R["tl"], c, f"=SUM({q}23:{q}26)", N)
    for k in ("gp", "ebitda", "ebit", "np", "ta", "tl", "cfo", "close"): m.total(R[k])
    ch = LineChart(); ch.add_data(Reference(m.ws, min_col=1, max_col=7, min_row=18), from_rows=True, titles_from_data=True); ch.add_data(Reference(m.ws, min_col=1, max_col=7, min_row=9), from_rows=True, titles_from_data=True)
    ch.set_categories(Reference(m.ws, min_col=2, max_col=7, min_row=4))
    for q, c in zip(ch.series, (BLUE, GOLD)): q.graphicalProperties.line.solidFill, q.smooth = c, False
    m.ws.add_chart(tidy(ch, "Cash and EBITDA"), "A44"); m.ws.freeze_panes = "B5"
    k = Sheet(wb, "Checks", "Checks", "All five should say OK", [52] + [12] * 6)
    k.head(4, ["Check"] + h)
    T = [("Balance sheet balances", "ABS(Model!{q}22-Model!{q}27)<0.01", 2), ("Closing cash agrees with cash flow", "ABS(Model!{q}18-Model!{q}41)<0.01", 3), ("Retained profit moves only by profit less dividends", "ABS(Model!{q}26-Model!{p}26-Model!{q}15-Model!{q}38)<0.01", 3), ("Loan is never negative", "Model!{q}24>=0", 2), ("Cash stays above zero", "Model!{q}18>=0", 2)]
    for r, (n, f, st) in enumerate(T, 5):
        k.put(r, 1, n)
        for c in range(st, 8): k.put(r, c, f'=IF({f.format(q=L(c), p=L(c-1))},"OK","FAIL")', align="right")
    k.ws.conditional_formatting.add("B5:G9", CellIsRule(operator="equal", formula=['"FAIL"'], font=Font(name="Arial", color="A3231F", bold=True), fill=fill("FBE3E1")))
    k.put(11, 1, '=IF(COUNTIF(B5:G9,"FAIL")=0,"All checks pass.","At least one check fails. If only the cash check fails, the plan needs more funding.")', bold=True)
    wb.save(OUT / "marginova-three-statement-model.xlsx")


def pvm():
    wb = Workbook()
    readme(wb, "Price, volume, mix and cost analysis", ["Enter units, price and unit cost for each product, budget and actual.", "Read the four effects by product.", "Check that the bridge explains the full change in gross profit."],
           [("Data", "Products, units, prices and costs"), ("Analysis", "The four effects by product, and the bridge")],
           [("Units", "Units and unit prices in any currency"), ("Volume", "Change in total units, at the budget mix and budget margin"), ("Mix", "Selling relatively more or less of each product, at budget margin"), ("Price and cost", "Change per unit, multiplied by actual units")])
    d = Sheet(wb, "Data", "Data", "Enter your products here", [24] + [13] * 6)
    d.head(4, ["Product", "Budget units", "Budget price", "Budget unit cost", "Actual units", "Actual price", "Actual unit cost"])
    X = [("Product A", 4000, 50, 28, 4600, 48.5, 28.9), ("Product B", 2500, 80, 46, 2400, 80, 47.2), ("Product C", 1800, 120, 66, 1550, 121, 67), ("Product D", 3200, 30, 21, 4100, 29.2, 21.6), ("Product E", 900, 210, 120, 940, 208, 121)]
    for r, q in enumerate(X, 5):
        d.put(r, 1, q[0], kind="in"); [d.put(r, c, v, N if c in (2, 5) else D1, "in") for c, v in enumerate(q[1:], 2)]
    d.put(10, 1, "Total units"); d.put(10, 2, "=SUM(B5:B9)", N); d.put(10, 5, "=SUM(E5:E9)", N); d.total(10)
    s = Sheet(wb, "Analysis", "Why gross profit moved", "Budget to actual", [24, 14, 13, 13, 13, 13, 14, 11, 11, 11, 11])
    s.head(4, ["Product", "Budget gross profit", "Volume", "Mix", "Price", "Unit cost", "Actual gross profit"])
    for r in range(5, 10):
        t = f"Data!B{r}/Data!B$10"; g = f"(Data!C{r}-Data!D{r})"
        s.put(r, 1, f"=Data!A{r}", kind="link")
        for c, f in enumerate((f"=Data!B{r}*{g}", f"=(Data!E$10-Data!B$10)*{t}*{g}", f"=(Data!E{r}-Data!E$10*{t})*{g}", f"=(Data!F{r}-Data!C{r})*Data!E{r}", f"=-(Data!G{r}-Data!D{r})*Data!E{r}", f"=SUM(B{r}:F{r})"), 2): s.put(r, c, f, N)
    s.put(10, 1, "Total"); [s.put(10, c, f"=SUM({L(c)}5:{L(c)}9)", N) for c in range(2, 8)]; s.total(10, 7)
    s.put(11, 1, "Check against data"); s.put(11, 7, "=G10-SUMPRODUCT(Data!E5:E9,Data!F5:F9-Data!G5:G9)", N)
    s.head(14, ["Bridge", "Amount"])
    for r, (k, c) in enumerate((("Budget", "B"), ("Volume", "C"), ("Mix", "D"), ("Price", "E"), ("Unit cost", "F"), ("Actual", "G")), 15): s.put(r, 1, k); s.put(r, 2, f"={c}10", N)
    s.total(20, 2); bridge_helpers(s, 14, 6); bridge_chart(s.ws, 14, 6, "Gross profit, budget to actual (axis starts at 300,000)", "A22", 300000)
    wb.save(OUT / "marginova-price-volume-mix.xlsx")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in (management_report, budget_forecast, cash13, model, pvm): f()
