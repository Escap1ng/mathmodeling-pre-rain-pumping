import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DOC = 'paper.docx'
TEXT_TABLES = {0, 1}  # 假设/符号：首列居中其余左对齐；其余数值表全居中


def is_code_run(run):
    name = run.style.name if run.style is not None else ''
    return name == 'Verbatim Char' or name.endswith('Tok')


def set_cjk_font(run, font_name='宋体', size=Pt(12), bold=None, latin='Times New Roman'):
    run.font.name = latin
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
    run.font.size = size
    if bold is not None:
        run.bold = bold


def set_three_line_table(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    if tblPr is None:
        tblPr = OxmlElement('w:tblPr')
        tbl.insert(0, tblPr)
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'bottom', 'left', 'right', 'insideV', 'insideH'):
        elem = OxmlElement('w:' + edge)
        elem.set(qn('w:val'), 'none')
        elem.set(qn('w:sz'), '0')
        elem.set(qn('w:space'), '0')
        elem.set(qn('w:color'), '000000')
        borders.append(elem)
    top = borders.find(qn('w:top'))
    top.set(qn('w:val'), 'single')
    top.set(qn('w:sz'), '12')
    bottom = borders.find(qn('w:bottom'))
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '12')
    tblPr.append(borders)
    if len(table.rows) > 1:
        for cell in table.rows[0].cells:
            tcPr = cell._tc.get_or_add_tcPr()
            cell_borders = OxmlElement('w:tcBorders')
            btm = OxmlElement('w:bottom')
            btm.set(qn('w:val'), 'single')
            btm.set(qn('w:sz'), '4')
            btm.set(qn('w:space'), '0')
            btm.set(qn('w:color'), '000000')
            cell_borders.append(btm)
            tcPr.append(cell_borders)


def has_display_math(p):
    return p._p.find('.//' + qn('m:oMathPara')) is not None


def number_display_math(doc):
    """display math -> inline math + center/right tab stops, append (N) at right."""
    n = 0
    for para in doc.paragraphs:
        omp = para._p.find(qn('m:oMathPara'))
        if omp is None:
            continue
        n += 1
        om = omp.find(qn('m:oMath'))
        para._p.replace(omp, om)
        r_pre = OxmlElement('w:r')
        r_pre.append(OxmlElement('w:tab'))
        om.addprevious(r_pre)
        r_post = OxmlElement('w:r')
        rpr = OxmlElement('w:rPr')
        rf = OxmlElement('w:rFonts')
        rf.set(qn('w:ascii'), 'Times New Roman')
        rf.set(qn('w:hAnsi'), 'Times New Roman')
        rpr.append(rf)
        sz = OxmlElement('w:sz')
        sz.set(qn('w:val'), '24')
        rpr.append(sz)
        r_post.append(rpr)
        r_post.append(OxmlElement('w:tab'))
        t = OxmlElement('w:t')
        t.text = '(%d)' % n
        r_post.append(t)
        om.addnext(r_post)
        pf = para.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.first_line_indent = Cm(0)
        pf.space_before = Pt(6)
        pf.space_after = Pt(6)
        pf.tab_stops.add_tab_stop(Cm(8.0), WD_TAB_ALIGNMENT.CENTER)
        pf.tab_stops.add_tab_stop(Cm(16.0), WD_TAB_ALIGNMENT.RIGHT)
    return n


def restyle():
    doc = Document(DOC)
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)
        for p in section.header.paragraphs:
            p.text = ''
        footer = section.footer
        footer.is_linked_to_previous = False
        fp = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        fp.text = ''
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = fp.add_run()
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        fld_begin = OxmlElement('w:fldChar')
        fld_begin.set(qn('w:fldCharType'), 'begin')
        instr = OxmlElement('w:instrText')
        instr.set(qn('xml:space'), 'preserve')
        instr.text = 'PAGE'
        fld_end = OxmlElement('w:fldChar')
        fld_end.set(qn('w:fldCharType'), 'end')
        for el in (fld_begin, instr, fld_end):
            run._element.append(el)

    in_abstract = False
    for para in doc.paragraphs:
        text = para.text.strip()
        style = para.style.name if para.style is not None else ''
        if style == 'Title':
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.space_after = Pt(12)
            for r in para.runs:
                set_cjk_font(r, '黑体', Pt(16), bold=False)
                r.font.color.rgb = RGBColor(0, 0, 0)
        elif style == 'Heading 1':
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.space_before = Pt(14)
            para.paragraph_format.space_after = Pt(8)
            for r in para.runs:
                set_cjk_font(r, '黑体', Pt(14), bold=False)
                r.font.color.rgb = RGBColor(0, 0, 0)
            if text.startswith(('一、', '参考文献', '附录')):
                para.paragraph_format.page_break_before = True
        elif style in ('Heading 2', 'Heading 3'):
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            para.paragraph_format.space_before = Pt(10 if style == 'Heading 2' else 8)
            para.paragraph_format.space_after = Pt(5 if style == 'Heading 2' else 4)
            for r in para.runs:
                set_cjk_font(r, '黑体', Pt(12), bold=False)
                r.font.color.rgb = RGBColor(0, 0, 0)
        elif style in ('Image Caption', 'Table Caption', 'Caption'):
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.space_before = Pt(6)
            para.paragraph_format.space_after = Pt(6)
            for r in para.runs:
                set_cjk_font(r, '宋体', Pt(10.5))
                r.italic = False
                r.font.color.rgb = RGBColor(0, 0, 0)
        elif style == 'Captioned Figure':
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.first_line_indent = Cm(0)
        elif style == 'Source Code':
            para.paragraph_format.first_line_indent = Cm(0)
            for r in para.runs:
                r.font.size = Pt(9)
                r._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), '宋体')
        elif (para._p.find(qn('m:oMath')) is not None
              and len(para.paragraph_format.tab_stops) > 0):
            pass  # 已编号的独立公式段，格式已在 number_display_math 设定
        elif has_display_math(para):
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.first_line_indent = Cm(0)
            para.paragraph_format.line_spacing = 1
        elif text == '摘　要':
            in_abstract = True
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.first_line_indent = Cm(0)
            para.paragraph_format.space_after = Pt(6)
            for r in para.runs:
                set_cjk_font(r, '黑体', Pt(14), bold=False)
        elif text.startswith('关键词：'):
            in_abstract = False
            para.paragraph_format.first_line_indent = Cm(0)
            for r in list(para.runs):
                r._element.getparent().remove(r._element)
            r1 = para.add_run('关键词：')
            set_cjk_font(r1, '黑体', Pt(12), bold=False)
            r2 = para.add_run(text[len('关键词：'):])
            set_cjk_font(r2, '宋体', Pt(12))
        elif re.match(r'^\[\d+\]\s', text):
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            para.paragraph_format.line_spacing = 1.25
            para.paragraph_format.space_after = Pt(3)
            para.paragraph_format.left_indent = Cm(0.85)
            para.paragraph_format.first_line_indent = Cm(-0.85)
            for r in para.runs:
                if is_code_run(r):
                    continue
                set_cjk_font(r, '宋体', Pt(12))
        elif text:
            para.paragraph_format.line_spacing = 1.25
            para.paragraph_format.space_after = Pt(6 if in_abstract else 3)
            para.paragraph_format.first_line_indent = Cm(0.85)
            for r in para.runs:
                if is_code_run(r):
                    r.font.size = Pt(12)
                    continue
                set_cjk_font(r, '宋体', Pt(12))

    n_eq = number_display_math(doc)
    for ti, table in enumerate(doc.tables):
        set_three_line_table(table)
        for row in table.rows:
            for idx, cell in enumerate(row.cells):
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                for p in cell.paragraphs:
                    if ti in TEXT_TABLES:
                        p.alignment = (WD_ALIGN_PARAGRAPH.CENTER if idx == 0
                                       else WD_ALIGN_PARAGRAPH.LEFT)
                    else:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.first_line_indent = Cm(0)
                    for r in p.runs:
                        if is_code_run(r):
                            r.font.size = Pt(10.5)
                            continue
                        set_cjk_font(r, '宋体', Pt(10.5))
    doc.save(DOC)
    print('restyle done:', DOC, '| numbered equations:', n_eq)


restyle()