"""Makes the CV template of the job-ready kit. Usage: python3 _build/cv-template.py (needs python-docx)"""
import pathlib
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
d = Document(); s = d.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2); s.top_margin = Cm(1.6); s.bottom_margin = Cm(1.4)
BLUE, SOFT = RGBColor(0x12, 0x39, 0x8F), RGBColor(0x46, 0x52, 0x7A)
def style(n, size, **k):
    st = d.styles[n]; st.font.name = 'Calibri'; st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), 'Calibri')
    for a in ('asciiTheme', 'hAnsiTheme', 'eastAsiaTheme', 'cstheme'):
        f = st.element.rPr.rFonts; f.attrib.pop(qn('w:' + a), None)
    st.font.size = Pt(size); st.font.bold = k.get('bold'); st.font.color.rgb = k.get('color'); p = st.paragraph_format; p.space_before = Pt(k.get('before', 0)); p.space_after = Pt(k.get('after', 0)); p.line_spacing = k.get('lines', 1.05); return st
style('Normal', 10.5, after=2); style('Title', 24, bold=True, color=BLUE, after=0); style('Heading 1', 12.5, bold=True, color=BLUE, before=9, after=3); style('Heading 2', 10.5, bold=True, color=RGBColor(0x0E, 0x1B, 0x3D), before=4, after=1); style('List Bullet', 10.5, after=1)
b = d.styles['Title'].element.pPr.find(qn('w:pBdr'))
if b is not None: d.styles['Title'].element.pPr.remove(b)
def head(t):
    p = d.add_paragraph(t, 'Heading 1'); bd = OxmlElement('w:pBdr'); e = OxmlElement('w:bottom')
    for k, v in (('val', 'single'), ('sz', '6'), ('space', '2'), ('color', 'F0AE1B')): e.set(qn('w:' + k), v)
    bd.append(e); pr = p._p.get_or_add_pPr(); at = pr.find(qn('w:pStyle')); at.addnext(bd)
def job(a, when):
    p = d.add_paragraph(style='Heading 2'); p.paragraph_format.tab_stops.add_tab_stop(Cm(17), WD_TAB_ALIGNMENT.RIGHT); p.add_run(a); r = p.add_run('\t' + when); r.font.bold = False; r.font.color.rgb = SOFT
def dots(*l):
    for t in l: d.add_paragraph(t, 'List Bullet')
d.add_paragraph('[Your full name]', 'Title')
p = d.add_paragraph(); r = p.add_run('[City, Country]  |  [Phone]  |  [Email]  |  [linkedin.com/in/your-name]'); r.font.color.rgb = SOFT
head('Profile')
d.add_paragraph('[Finance student / graduate] who can [build a budget in Excel, explain a variance, check a model]. Looking for [a junior FP&A or analyst role] where I can [the one thing you want to do].')
head('Education')
job('[Degree, for example BSc Accounting and Finance], [University]', '[Start year] to [End year]')
dots('[Grade or class, if it helps you]', '[Two or three relevant subjects: financial accounting, corporate finance, statistics]')
head('Finance projects')
job('[Project name, for example: Which products lose money?] (practice project)', '[Month, year]')
dots('[What you did, for example: Ranked 14 products in Excel by profit after delivery, returns and adverts.]', '[What you found, for example: Found two products that lost money despite a healthy gross margin.]', '[What you advised, for example: Advised the owner to stop two adverts, and showed the best and worst result.]')
job('[Second project] (practice project)', '[Month, year]')
dots('[Action verb] [what you built] from [size of the data], which showed [the result, with a number].')
head('Experience')
job('[Job title], [Company], [City]', '[Month, year] to [Month, year]')
dots('[Action verb: built, checked, reduced, explained] [what] so that [result, with a number].', '[Handled cash, stock, customers or reports? Say how much and how often.]')
job('[Volunteer role, club or part-time job]', '[Month, year] to [Month, year]')
dots('[Managed a budget of X for Y people, and finished Z under budget.]')
head('Skills')
for a, t in (('Excel: ', '[XLOOKUP, SUMIFS, PivotTables, charts]'), ('Finance: ', '[variance analysis, budgeting, cash forecasting]'), ('Other tools: ', '[SQL, Power BI, Python, an accounting system]'), ('Languages: ', '[Language, level]')):
    p = d.add_paragraph(); p.add_run(a).bold = True; p.add_run(t)
head('Certificates')
dots('[Course name], Marginova, certificate of completion, [Month, year]')
d.core_properties.title = 'Finance CV template'; d.core_properties.author = 'Marginova'; d.core_properties.comments = ''
o = pathlib.Path(__file__).resolve().parent.parent / 'downloads/job-kit'; o.mkdir(parents=True, exist_ok=True); d.save(o / 'marginova-finance-cv-template.docx')
