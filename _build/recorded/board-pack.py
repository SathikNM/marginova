# Builds the finished board pack as a PowerPoint file. Run: python board-pack.py OUTDIR
import sys
from pptx import Presentation
from pptx.util import Inches as I, Pt
from pptx.dml.color import RGBColor as C
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE as T, XL_LABEL_POSITION as LP
from pptx.enum.text import MSO_ANCHOR
INK, BLUE, PALE, SOFT, GOLD, GREY = [C.from_string(x) for x in ('0E1B3D', '2158D9', 'E9EFFD', 'A9C2FA', 'F0AE1B', '46527A')]
p = Presentation(); p.slide_width, p.slide_height = I(13.333), I(7.5)
def text(s, x, y, w, h, paras, size=20, color=INK, bold=False, fill=None, anchor=None):
    b = s.shapes.add_textbox(I(x), I(y), I(w), I(h)); f = b.text_frame; f.word_wrap = True
    if fill is not None: b.fill.solid(); b.fill.fore_color.rgb = fill; f.margin_left = f.margin_right = I(.25); f.margin_top = f.margin_bottom = I(.15)
    if anchor: f.vertical_anchor = anchor
    for i, t in enumerate(paras if isinstance(paras, list) else [paras]):
        q = f.paragraphs[0] if i == 0 else f.add_paragraph(); q.space_after = Pt(8); t = t if isinstance(t, tuple) else (t, size, color, bold); r = q.add_run(); r.text = t[0]; r.font.size = Pt(t[1]); r.font.color.rgb = t[2]; r.font.bold = t[3]; r.font.name = 'Calibri'
def slide(head, n):
    s = p.slides.add_slide(p.slide_layouts[5]); t = s.shapes.title; t.left, t.top, t.width, t.height = I(.7), I(.45), I(11.9), I(1.15); t.text_frame.word_wrap = True; t.text_frame.vertical_anchor = MSO_ANCHOR.TOP; t.text = head
    r = t.text_frame.paragraphs[0]; r.alignment = 1; r.runs[0].font.size = Pt(32); r.runs[0].font.bold = True; r.runs[0].font.color.rgb = INK; r.runs[0].font.name = 'Calibri'
    text(s, .7, 6.95, 9, .4, 'Pellwick Outdoor, board pack, first quarter 2028. US dollars. A made-up company.', 12, GREY); text(s, 12.1, 6.95, .6, .4, str(n), 12, GREY); return s
def clean(ch, size=14):
    ch.has_legend = False; ch.has_title = False; ch.font.size = Pt(size); ch.font.name = 'Calibri'; v = ch.value_axis; v.visible = False; v.has_major_gridlines = False; ch.category_axis.format.line.color.rgb = SOFT; ch.category_axis.has_major_gridlines = False
def table(s, rows, x, y, w, widths, size=16, rh=.5):
    t = s.shapes.add_table(len(rows), len(rows[0]), I(x), I(y), I(w), I(rh * len(rows))).table
    for i, k in enumerate(widths): t.columns[i].width = I(k)
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            c = t.cell(i, j); c.text = v; c.fill.solid(); c.fill.fore_color.rgb = PALE if i == 0 else C(255, 255, 255); c.vertical_anchor = MSO_ANCHOR.MIDDLE; q = c.text_frame.paragraphs[0]; q.alignment = 3 if v in ('Actual', 'Budget') or v[:1].isdigit() else 1
            if q.runs: q.runs[0].font.size = Pt(size); q.runs[0].font.name = 'Calibri'; q.runs[0].font.bold = i == 0 or 'both' in r[0].lower(); q.runs[0].font.color.rgb = INK
s = slide('We sell more and earn less. If we do nothing, we break our promise to the bank in December.', 1)
for i, (n, l) in enumerate([('$3,505k', 'Revenue, first quarter. Budget: $3,420k'), ('$31k', 'EBITDA, first quarter. Budget: $96k'), ('$606k', 'EBITDA for the year, if we do nothing. The bank wants $750k'), ('$450k', 'Cash today. The bank wants $200k')]): text(s, .7 + i * 3.02, 1.9, 2.82, 1.75, [(n, 34, BLUE, True), (l, 15, GREY, False)], fill=PALE)
text(s, .7, 4, 5.85, 2.5, [('What happened', 20, BLUE, True), 'Our tent supplier raised prices by 9% in January. That cost us $96k in three months, and it will cost $360k more by December.'], 19); text(s, 6.75, 4, 5.85, 2.5, [('What we need from you today', 20, INK, True), '1. Raise tent prices by $20 from 1 June', '2. Buy from a second supplier from September', 'Together they bring EBITDA back to $804k.'], 19, fill=C(255, 245, 219))
# The bars that go up come first, so no bar crosses zero
s = slide('Tents now cost us $24 more each. That took $96k out of the first quarter.', 2)
cd = CategoryChartData(); cd.categories = ['Budget', 'More packs', 'Parts and repairs', 'We spent less', 'Fewer tents', 'Tents cost more', 'Actual']
cd.add_series('Hidden', (0, 96, 125, 132, 127, 31, 0)); cd.add_series('EBITDA', (96, 29, 7, 9, 14, 96, 31))
ch = s.shapes.add_chart(T.COLUMN_STACKED, I(.7), I(1.7), I(11.9), I(4.4), cd).chart; clean(ch, 16); pl = ch.plots[0]; pl.gap_width = 45; pl.overlap = 100; ch.value_axis.minimum_scale = 0; ch.value_axis.maximum_scale = 150
pl.series[0].format.fill.background()
for i, (col, t) in enumerate([(BLUE, '96'), (SOFT, '+29'), (SOFT, '+7'), (SOFT, '+9'), (GOLD, '−14'), (GOLD, '−96'), (BLUE, '31')]):
    f = pl.series[1].points[i].format.fill; f.solid(); f.fore_color.rgb = col
    d = pl.series[1].points[i].data_label; d.has_text_frame = True; d.text_frame.text = t; r = d.text_frame.paragraphs[0].runs[0].font; r.size = Pt(18); r.bold = True; r.color.rgb = C(255, 255, 255) if i in (0, 6) else INK; d.position = LP.CENTER
text(s, .7, 6.2, 11.9, .6, 'EBITDA, first quarter, $ thousands. Packs sold well, but one pack earns us far less than one tent.', 16, GREY)
s = slide('If we do nothing, we end the year $144k below what we promised the bank.', 3)
cd = CategoryChartData(); cd.categories = ['Budget', 'Do nothing', 'Only the price rise', 'Only the second supplier', 'Both']; cd.add_series('EBITDA 2028', (1031, 606, 739, 671, 804))
ch = s.shapes.add_chart(T.COLUMN_CLUSTERED, I(.7), I(1.7), I(11.9), I(4.4), cd).chart; clean(ch, 16); pl = ch.plots[0]; pl.gap_width = 60; ch.value_axis.minimum_scale = 0; ch.value_axis.maximum_scale = 1150; pl.has_data_labels = True; pl.data_labels.font.size = Pt(20); pl.data_labels.font.bold = True; pl.data_labels.number_format = '#,##0'; pl.data_labels.number_format_is_linked = False; pl.data_labels.position = LP.OUTSIDE_END
for i, col in enumerate((SOFT, GOLD, GOLD, GOLD, BLUE)): f = pl.series[0].points[i].format.fill; f.solid(); f.fore_color.rgb = col
text(s, .7, 6.2, 11.9, .6, 'EBITDA for 2028, $ thousands. The bank wants at least 750. Yellow bars are below it. Neither step is enough alone.', 16, GREY)
s = slide('We ask you to approve both steps today.', 4)
table(s, [['', 'What it brings in 2028', 'What could go wrong', 'Who, and when'], ['A. Raise tent prices by $20', '+$133k', 'We expect to lose 6% of buyers. At 10%, we miss the bank’s limit.', 'Head of sales, 1 June'], ['B. Second tent supplier', '+$65k, after $25k of one-off cost', 'Quality. We test 50 tents before we sign.', 'Head of buying, September'], ['Both', '+$198k. EBITDA of $804k', 'We come back in July with the first results.', 'CFO']], .7, 1.8, 11.9, (2.9, 2.9, 3.6, 2.5), 17, .85)
text(s, .7, 5.55, 11.9, 1, [('We also looked at cutting marketing. That would bring $40k this year, and cost us more than that next spring.', 17, INK, False)], fill=PALE)
s = slide('Costs and cash are on track. The problem is tents.', 5)
table(s, [['First quarter, $ thousands', 'Actual', 'Budget', 'Comment'], ['Revenue', '3,505', '3,420', 'Packs are 15% above budget'], ['Gross profit', '1,355', '1,429', 'Tents, see page 2'], ['Operating costs', '1,324', '1,333', 'As planned'], ['EBITDA', '31', '96', 'Tents, see page 2'], ['Cash at the end of March', '450', '430', 'More than twice the bank’s limit of 200'], ['Tent margin', '28%', '34%', 'New supplier price since January']], .7, 1.8, 11.9, (3.6, 1.7, 1.7, 4.9), 17, .62)
p.core_properties.author = 'Marginova'; p.core_properties.title = 'Pellwick Outdoor board pack, first quarter 2028'
p.save(f'{sys.argv[1]}/pellwick-board-pack.pptx')
