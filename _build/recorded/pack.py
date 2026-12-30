# Word files that come with a course: a prompt pack, practice cases and their answers. Each course has a KEY_pack.py that calls these.
import json, subprocess, os
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
BLUE, INK, GREY = RGBColor(0x21, 0x58, 0xD9), RGBColor(0x0E, 0x1B, 0x3D), RGBColor(0x46, 0x52, 0x7A)
def shade(el, c): x = OxmlElement('w:shd'); x.set(qn('w:val'), 'clear'); x.set(qn('w:color'), 'auto'); x.set(qn('w:fill'), c); el.append(x)
class Doc:
    def __init__(s, title, intro, course):
        d = s.d = Document(); sec = d.sections[0]; sec.page_width, sec.page_height = Cm(21), Cm(29.7); sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = sec.bottom_margin = Cm(2)
        n = d.styles['Normal']; n.font.name = 'Calibri'; n.font.size = Pt(11); n.font.color.rgb = INK; n.paragraph_format.space_after = Pt(6)
        for i, z in ((1, 17), (2, 13)): h = d.styles[f'Heading {i}']; h.font.name = 'Calibri'; h.font.size = Pt(z); h.font.bold = True; h.font.color.rgb = BLUE if i == 1 else INK; h.paragraph_format.space_before = Pt(18 if i == 1 else 10); h.paragraph_format.space_after = Pt(4); h.element.rPr.rFonts.set(qn('w:asciiTheme'), ''); [h.element.rPr.rFonts.attrib.pop(k) for k in list(h.element.rPr.rFonts.attrib) if 'Theme' in k]
        t = d.add_paragraph(); r = t.add_run(title); r.bold = True; r.font.size = Pt(24); r.font.color.rgb = BLUE; d.core_properties.title = title; d.core_properties.author = 'Marginova'
        s.p(intro); f = sec.footer.paragraphs[0]; r = f.add_run(f'Marginova, {course}. The companies and numbers are made up.'); r.font.size = Pt(9); r.font.color.rgb = GREY
    def h(s, t, l=1): s.d.add_heading(t, l); return s
    def p(s, t, bold=None):
        x = s.d.add_paragraph()
        if bold: x.add_run(bold + ' ').bold = True
        x.add_run(t); return s
    def li(s, items, num=False):
        for i, t in enumerate(items): x = s.d.add_paragraph(style=None if num else 'List Bullet'); x.add_run((f'{i+1}.  ' if num else '') + t); x.paragraph_format.space_after = Pt(3)
        return s
    def box(s, text):  # a prompt to copy
        t = s.d.add_table(1, 1); c = t.cell(0, 0); shade(c._tc.get_or_add_tcPr(), 'E9EFFD'); c.text = ''
        for i, l in enumerate(text.split('\n')): x = c.paragraphs[0] if not i else c.add_paragraph(); x.paragraph_format.space_after = Pt(3); r = x.add_run(l); r.font.size = Pt(10.5)
        s.d.add_paragraph().paragraph_format.space_after = Pt(2); return s
    def table(s, head, rows, w=None):
        t = s.d.add_table(1, len(head)); t.style = 'Table Grid'; t.autofit = not w
        if w:
            for i, x in enumerate(w): t.columns[i].width = Cm(x)
        for r, vals in enumerate([head] + rows):
            cs = t.rows[0].cells if not r else t.add_row().cells
            for i, v in enumerate(vals):
                if isinstance(v, (int, float)): v = f'{v:,.0f}' if abs(v) >= 100 or float(v).is_integer() else f'{v:,.2f}'
                q = cs[i].paragraphs[0]; q.paragraph_format.space_after = Pt(1); x = q.add_run(str(v)); x.font.size = Pt(10); x.bold = not r; q.alignment = 2 if i and str(v).strip('()-−%$').replace(',', '').replace('.', '').isdigit() else 0
                if not r: shade(cs[i]._tc.get_or_add_tcPr(), 'C9D9FD')
                if w: cs[i].width = Cm(w[i])
        s.d.add_paragraph().paragraph_format.space_after = Pt(2); return s
    def save(s, f): s.d.save(f)
def lesson_prompts(key):  # [(lesson, name, text)] from KEY.mjs
    here = os.path.dirname(os.path.abspath(__file__)); return json.loads(subprocess.run(['node', '-e', f"import('{here}/{key}.mjs').then(m=>console.log(JSON.stringify(m.lessons.flatMap(l=>(l.prompts||[]).map(p=>[l.id,...p])))))"], capture_output=True, text=True, check=True).stdout)
def prompt_pack(out, key, course, intro, how, checks, extra):
    # checks: one line per lesson prompt. extra: [(group, [(name, when, prompt, check)])]
    d = Doc(f'{course}: prompt pack', intro, course); d.h('How to use it').li(how, True); d.h('The prompts from the lessons')
    P = lesson_prompts(key); assert len(P) == len(checks), (len(P), len(checks))
    for (l, n, t), c in zip(P, checks): d.h(f'Lesson {l}: {n}', 2).box(t).p(c, 'How to check it:')
    for g, items in extra:
        d.h(g)
        for n, when, t, c in items: d.h(n, 2).p(when, 'Use it when').box(t).p(c, 'How to check it:')
    d.save(out)
