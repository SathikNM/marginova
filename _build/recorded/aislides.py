# Builds the workbook and the PowerPoint files for Finance Slides with AI. Run: python aislides.py OUTDIR
import sys, os, subprocess, tempfile, glob, shutil
from openpyxl.formatting.rule import FormulaRule
from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.dml.color import RGBColor as C
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE as CT, XL_LABEL_POSITION as LP, XL_LEGEND_POSITION as LG
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from book import *
RED = dict(font=Font(color='B3261E', bold=True), fill=fill('FBE3E1')); GRN = dict(font=Font(color='1E6B3A', bold=True), fill=fill('DDF3E4'))
Q = {'Sales': [1760, 2180, 2300, 5900], 'Panels and material': [880, 1090, 1150, 2950], 'Our own crews': [250, 262, 268, 796.5], 'Subcontractors': [110, 215, 305, 324.5]}
OLD = ['Financial overview', 'Margin development', 'Cost analysis', 'Installation costs', 'Next steps']
NEW = ['We sold more than planned, and earned less on it', 'Our margin falls every quarter, from 29.5% to 25.1%', 'Subcontractors cost us almost twice the share that we planned', 'With a subcontractor, a roof costs twice as much', 'One more crew of our own saves about 340,000 dollars a year']
NOTES = ['We sold for 6.2 million dollars. That’s 6% more than planned. But of each 100 dollars, only 27 are left, and not 31. So we earned less with more work. In the next four minutes, I’ll show you why, and what we can do.', 'This isn’t one bad month. It was 29.5 in the first quarter, then 28.1, and now 25.1. If we do nothing, I expect it to go on.', 'Panels cost what we planned. Our own crews, too. The difference is the subcontractors. We planned 5.5% of our sales for them, and now it’s 10.1%. We had more roofs than people, so we asked others.', 'And here’s the reason why that hurts. If our own crew does a roof, it costs 3,500 dollars. A subcontractor takes 7,000. For the same roof.', 'So here’s our question. Can we hire one more crew, starting on 1 February? It costs about 350,000 a year, and 85,000 at the start, for a van and tools. It does the roofs that we pay others for today. So after its own cost, it still saves about 340,000 a year. The risk: we have to find four good people. If we haven’t found them by March, we come back to you.']
def book(path, done):
    b = Book('Sunfold Solar: numbers for five slides', 'A made-up company that puts solar panels on roofs, for the Marginova finance courses. No real company data.', [('Numbers', 'All lessons: January to September 2026'), ('Titles', 'Lesson 1: from a topic to a message'), ('Roofs', 'Lesson 2: what does one roof cost?'), ('Check', 'Lesson 4: twelve numbers from the slides'), ('Talk', 'Lesson 5: how long do you talk?')])
    ans = lambda w, c, v: w.__setitem__(c, v) if done else None
    w = b.sheet('Numbers', 'Sales up, margin down', 'Thousands of US dollars, January to September 2026', [28, 13, 13, 13, 13, 13, 15], 'B5'); head(w, 4, ['', 'January to March', 'April to June', 'July to September', 'All', 'Budget', 'Better (worse)'])
    for i, (k, v) in enumerate(Q.items()): r = 5 + i; put(w, r, [k, *v[:3], None, v[3]]); w[f'E{r}'] = f'=SUM(B{r}:D{r})'; w[f'G{r}'] = f'=E{r}-F{r}' if not i else f'=F{r}-E{r}'
    w['A9'] = 'What’s left (gross margin)'; [w.__setitem__(f'{c}9', f'={c}5-SUM({c}6:{c}8)') for c in 'BCDEF']; w['G9'] = '=E9-F9'; total(w, 9, 7); fmt(w, 'B5:G9', N)
    w['A11'] = 'Gross margin, %'; w['A12'] = 'Subcontractors, % of sales'; w['A13'] = 'Our own crews, % of sales'
    for c in 'BCDEF': ans(w, f'{c}11', f'={c}9/{c}5'); ans(w, f'{c}12', f'={c}8/{c}5'); ans(w, f'{c}13', f'={c}7/{c}5')
    todo(w, 'B11:F13', P)
    w = b.sheet('Titles', 'From a topic to a message', 'At most 12 words. If you read only the titles, you know the story', [7, 26, 62, 10, 12], 'A5'); head(w, 4, ['Slide', 'Topic', 'Message', 'Words', 'Short?'])
    for i, t in enumerate(OLD): r = 5 + i; put(w, r, [i + 1, t]); ans(w, f'C{r}', NEW[i]); ans(w, f'D{r}', f'=LEN(TRIM(C{r}))-LEN(SUBSTITUTE(TRIM(C{r})," ",""))+1'); ans(w, f'E{r}', f'=IF(D{r}<=12,"Yes","No")')
    todo(w, 'C5:C9', 'General'); todo(w, 'D5:D9', '0'); todo(w, 'E5:E9', 'General')
    w = b.sheet('Roofs', 'What does one roof cost?', 'January to September 2026', [46, 15, 15], 'B5'); head(w, 4, ['', 'Our own crews', 'Subcontractors']); put(w, 5, ['Roofs', 222, 90]); w['A6'] = 'Cost, thousands of dollars'; w['B6'] = '=Numbers!E7'; w['C6'] = '=Numbers!E8'; w['A7'] = 'One roof, dollars'; ans(w, 'B7', '=B6*1000/B5'); ans(w, 'C7', '=C6*1000/C5'); fmt(w, 'B5:C6', N); todo(w, 'B7:C7')
    for r, t, v, h in ((10, 'Crews that we have today', 3, 1), (11, 'Roofs of one crew in a year', '=B5/B10/9*12', 0), (12, 'One crew costs in a year, thousands', '=B6/B10/9*12', 0), (13, 'The same roofs with subcontractors, thousands', '=B11*C7/1000', 0), (14, 'One more crew saves in a year, thousands', '=B13-B12', 0), (15, 'A van and tools, once, thousands', 85, 1)): w[f'A{r}'] = t; (w.__setitem__(f'B{r}', v) if h else ans(w, f'B{r}', v)); (None if h else todo(w, f'B{r}:B{r}', N))
    w = b.sheet('Check', 'Twelve numbers from the slides', 'From the file sunfold-with-mistakes.pptx', [7, 48, 13, 15, 11], 'A5'); head(w, 4, ['Slide', 'What it says', 'Number', 'The workbook says', 'Same?'])
    for i, (s, t, v, x, z) in enumerate([(1, 'Sales, thousands', 6240, '=Numbers!E5', N), (1, 'Budget, thousands', 5900, '=Numbers!F5', N), (1, 'Gross margin', .274, '=ROUND(Numbers!E9/Numbers!E5,3)', P), (1, 'Planned margin', .31, '=ROUND(Numbers!F9/Numbers!F5,3)', P), (2, 'Margin, January to March', .295, '=ROUND(Numbers!B9/Numbers!B5,3)', P), (2, 'Margin, April to June', .281, '=ROUND(Numbers!C9/Numbers!C5,3)', P), (2, 'Margin, July to September', .261, '=ROUND(Numbers!D9/Numbers!D5,3)', P), (3, 'Subcontractors, planned share', .055, '=ROUND(Numbers!F8/Numbers!F5,3)', P), (3, 'Subcontractors, share now', .11, '=ROUND(Numbers!E8/Numbers!E5,3)', P), (4, 'One roof, our own crew, dollars', 3500, '=ROUND(Numbers!E7*1000/Roofs!B5,-2)', N), (4, 'One roof, subcontractor, dollars', 7000, '=ROUND(Numbers!E8*1000/Roofs!C5,-2)', N), (5, 'One more crew saves, thousands', 440, '=ROUND((Roofs!C6/Roofs!C5-Roofs!B6/Roofs!B5)*Roofs!B5/Roofs!B10/9*12,-1)', N)]):
        r = 5 + i; put(w, r, [s, t, v]); ans(w, f'D{r}', x); ans(w, f'E{r}', f'=IF(ROUND(C{r}-D{r},3)=0,"Yes","No")'); w[f'C{r}'].number_format = z; todo(w, f'D{r}:D{r}', z); todo(w, f'E{r}:E{r}', 'General'); w[f'E{r}'].alignment = Alignment(horizontal='center')
    for t, k in (('No', RED), ('Yes', GRN)): w.conditional_formatting.add('E5:E16', FormulaRule(formula=[f'E5="{t}"'], **k))
    w = b.sheet('Talk', 'How long do you talk?', 'Most people say about 130 words in a minute', [7, 58, 14, 12], 'A5'); head(w, 4, ['Slide', 'Title', 'Words in the notes', 'Minutes'])
    for i, t in enumerate(NOTES): r = 5 + i; put(w, r, [i + 1, NEW[i], len(t.split())]); ans(w, f'D{r}', f'=C{r}/$C$12')
    w['B10'] = 'All'; w['C10'] = '=SUM(C5:C9)'; ans(w, 'D10', '=SUM(D5:D9)'); total(w, 10, 4); w['B12'] = 'Words in a minute'; w['C12'] = 130; todo(w, 'D5:D9', '0.0'); w['D10'].number_format = '0.0'; b.save(path)
BL, LB, GO, IN, GR = C(0x21, 0x58, 0xD9), C(0xA9, 0xC2, 0xFA), C(0xF0, 0xAE, 0x1B), C(0x0E, 0x1B, 0x3D), C(0x5B, 0x66, 0x8A)
def base(): p = Presentation(); p.slide_width, p.slide_height = Cm(33.867), Cm(19.05); return p
def text(s, x, y, w, h, t, z=18, col=IN, bold=False, al=None, anchor=None):
    f = s.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h)).text_frame; f.word_wrap = True
    if anchor: f.vertical_anchor = anchor
    for i, l in enumerate(t if isinstance(t, list) else [t]):
        q = f.paragraphs[0] if not i else f.add_paragraph(); q.space_after = Pt(8); r = q.add_run(); r.text = l; r.font.size = Pt(z); r.font.color.rgb = col; r.font.bold = bold; r.font.name = 'Calibri'
        if al: q.alignment = al
def slide(p, title, src, n, note=''):
    s = p.slides.add_slide(p.slide_layouts[5]); t = s.shapes.title; t.left, t.top, t.width, t.height = Cm(1.6), Cm(1), Cm(30.6), Cm(2.6); t.text = title; q = t.text_frame.paragraphs[0]; q.alignment = PP_ALIGN.LEFT; t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE; q.runs[0].font.size = Pt(32); q.runs[0].font.bold = True; q.runs[0].font.color.rgb = IN; q.runs[0].font.name = 'Calibri'
    b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Cm(.55), p.slide_height); b.fill.solid(); b.fill.fore_color.rgb = BL; b.line.fill.background()
    text(s, 1.6, 17.6, 26, 1, src, 12, GR); text(s, 30, 17.6, 2.4, 1, str(n), 12, GR, al=PP_ALIGN.RIGHT)
    if note: s.notes_slide.notes_text_frame.text = note
    return s
def bars(s, cats, vals, x, y, w, h, z, cols, lo=0, hi=None):
    d = CategoryChartData(); d.categories = cats; d.add_series('Series', vals); c = s.shapes.add_chart(CT.COLUMN_CLUSTERED, Cm(x), Cm(y), Cm(w), Cm(h), d).chart; c.has_legend = False; c.has_title = False; v = c.value_axis; v.visible = False; v.has_major_gridlines = False; v.minimum_scale = lo
    if hi: v.maximum_scale = hi
    c.category_axis.tick_labels.font.size = Pt(16); c.category_axis.tick_labels.font.color.rgb = IN; c.category_axis.format.line.color.rgb = LB; pl = c.plots[0]; pl.gap_width = 70; pl.has_data_labels = True; l = pl.data_labels; l.number_format = z; l.number_format_is_linked = False; l.font.size = Pt(20); l.font.bold = True; l.font.color.rgb = IN; l.position = LP.OUTSIDE_END
    for i, k in enumerate(cols): pt = pl.series[0].points[i].format.fill; pt.solid(); pt.fore_color.rgb = k
def deck(path, wrong=False):
    p = base(); src = 'Source: Sunfold ledger, January to September 2026'
    s = slide(p, NEW[0], src, 1, NOTES[0])
    for i, (a, v, c, g) in enumerate([('Sales', '6.2 million', 'Budget: 5.9 million', BL), ('Of each 100 dollars, left', '27.4', 'Planned: 31.0', GO)]):
        x = 1.6 + i * 15.6; bx = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Cm(x), Cm(5), Cm(14.6), Cm(10)); bx.adjustments[0] = .06; bx.fill.solid(); bx.fill.fore_color.rgb = C(0xE9, 0xEF, 0xFD); bx.line.fill.background(); text(s, x + 1, 5.8, 12.6, 1.5, a, 20, GR); text(s, x + 1, 7.6, 12.6, 3.4, v, 60, g if g == BL else C(0xB9, 0x7E, 0x00), True); text(s, x + 1, 12.2, 12.6, 1.5, c, 20)
    s = slide(p, NEW[1] if not wrong else 'Our margin falls every quarter, from 29.5% to 26.1%', src, 2, NOTES[1]); bars(s, ['January to March', 'April to June', 'July to September'], [.295, .281, .261 if wrong else .251], 2, 4.2, 29, 12.8, '0.0%', [LB, LB, GO], .24 if wrong else 0, .31 if wrong else .36)
    s = slide(p, NEW[2], src + ', and budget 2026', 3, NOTES[2]); bars(s, ['Planned', 'Now'], [.055, .11 if wrong else .101], 2, 4.2, 14.5, 12.8, '0.0%', [LB, GO], 0, .13); text(s, 18, 6.2, 13.6, 9, ['Panels cost what we planned: 50% of sales', 'Our own crews are a little below plan', 'We had more roofs than people, so we asked others'], 22)
    s = slide(p, NEW[3], src + '. 222 roofs by our own crews, 90 by subcontractors', 4, NOTES[3]); bars(s, ['Our own crew', 'Subcontractor'], [3500, 7000], 2, 4.2, 14.5, 12.8, '"$"#,##0', [LB, GO], 0, 8200); text(s, 18, 6.2, 13.6, 9, ['Cost of the people for one roof, without the panels', '90 roofs went to subcontractors, nearly one in three'], 22)
    s = slide(p, NEW[4] if not wrong else NEW[4].replace('340', '440'), 'Source: workbook, sheet Roofs', 5, NOTES[4])
    for i, (h, t) in enumerate([('What we ask for', ['One more crew, four people, from 1 February', 'About 350,000 dollars a year, and 85,000 once']), ('What it brings', ['About 100 roofs a year that we do ourselves', f'About {"440" if wrong else "340"},000 dollars a year, after the cost of the crew']), ('The risk', ['We don’t find four good people', 'If not by March, we come back to you'])]):
        x = 1.6 + i * 10.4; bx = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Cm(x), Cm(5), Cm(9.7), Cm(10.4)); bx.adjustments[0] = .06; bx.fill.solid(); bx.fill.fore_color.rgb = GO if not i else C(0xE9, 0xEF, 0xFD); bx.line.fill.background(); text(s, x + .7, 5.7, 8.4, 1.4, h, 22, IN, True); text(s, x + .7, 7.7, 8.4, 7, t, 20)
    p.save(path)
def before(path):
    p = base(); s = p.slides.add_slide(p.slide_layouts[5]); s.shapes.title.text = 'Financial Overview Q1-Q3 2026'
    rows = [['kUSD', 'Q1', 'Q2', 'Q3', 'YTD', 'BUD', 'VAR', 'VAR %']] + [[k, *[f'{x:,.1f}' for x in v[:3]], f'{sum(v[:3]):,.1f}', f'{v[3]:,.1f}', f'{sum(v[:3])-v[3]:,.1f}', f'{(sum(v[:3])/v[3]-1)*100:.2f}%'] for k, v in Q.items()]
    gm = [Q['Sales'][i] - sum(Q[k][i] for k in list(Q)[1:]) for i in range(4)]; y = sum(gm[:3]); rows += [['Gross margin', *[f'{x:,.1f}' for x in gm[:3]], f'{y:,.1f}', f'{gm[3]:,.1f}', f'{y-gm[3]:,.1f}', f'{(y/gm[3]-1)*100:.2f}%']]
    t = s.shapes.add_table(6, 8, Cm(1.6), Cm(4), Cm(20), Cm(8)).table
    for i, r in enumerate(rows):
        for j, v in enumerate(r): c = t.cell(i, j); c.text = v; c.text_frame.paragraphs[0].runs[0].font.size = Pt(11)
    text(s, 22.4, 4, 10.6, 13, ['• Revenue performance exceeded expectations YTD, driven by strong market momentum', '• Gross margin was impacted by various cost headwinds', '• Subcontractor utilization increased significantly', '• Own crew efficiency remained broadly in line', '• Seasonality effects to be considered', '• Further initiatives are being evaluated going forward', '• Management continues to monitor the situation closely'], 14)
    d = CategoryChartData(); d.categories = list(Q)[1:] + ['Margin']; d.add_series('YTD', [sum(Q[k][:3]) for k in list(Q)[1:]] + [y])
    c = s.shapes.add_chart(CT.PIE, Cm(1.6), Cm(12.4), Cm(20), Cm(6.4), d).chart; c.has_legend = True; c.legend.position = LG.RIGHT; c.legend.include_in_layout = False; p.save(path)
def template(path):
    p = base(); s = slide(p, '[The message, as a sentence with a number, at most 12 words]', 'Source: [where, and which months]', 1, '[What you say. About 60 words.]'); bars(s, ['Before', 'Now'], [1, 2], 2, 4.2, 14.5, 12.8, '0', [LB, GO], 0, 2.4); text(s, 18, 6.2, 13.6, 9, ['[One fact that explains it]', '[One more, at most three]'], 22)
    s = slide(p, '[What we ask for, in one sentence]', 'Source: [where]', 2, '[The question. Then stop talking.]')
    for i, h in enumerate(('What we ask for', 'What it brings', 'The risk')): x = 1.6 + i * 10.4; bx = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Cm(x), Cm(5), Cm(9.7), Cm(10.4)); bx.adjustments[0] = .06; bx.fill.solid(); bx.fill.fore_color.rgb = GO if not i else C(0xE9, 0xEF, 0xFD); bx.line.fill.background(); text(s, x + .7, 5.7, 8.4, 1.4, h, 22, IN, True); text(s, x + .7, 7.7, 8.4, 7, ['[…]'], 20)
    p.save(path)
def pictures(o, out):  # the slides as pictures, for the lessons
    os.makedirs(out, exist_ok=True)
    for k in ('before', 'with-mistakes', 'finished'):
        t = tempfile.mkdtemp(); subprocess.run(['soffice', f'-env:UserInstallation=file://{t}/p', '--headless', '--convert-to', 'pdf', '--outdir', t, f'{o}/sunfold-{k}.pptx'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); subprocess.run(['pdftoppm', '-r', '110', '-jpeg', '-jpegopt', 'quality=88', f'{t}/sunfold-{k}.pdf', f'{out}/{k}'], check=True); shutil.rmtree(t)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); book(f'{o}/sunfold.xlsx', False); book(f'{o}/sunfold-finished.xlsx', True); deck(f'{o}/sunfold-finished.pptx'); deck(f'{o}/sunfold-with-mistakes.pptx', True); before(f'{o}/sunfold-before.pptx'); template(f'{o}/slide-template.pptx'); pictures(o, 'aislides'); show(f'{o}/sunfold-finished.xlsx')
