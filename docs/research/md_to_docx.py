#!/usr/bin/env python3
"""Chuyển BAO_CAO_PSO.md sang .docx (Times New Roman, bảng, mục lục, số trang).

Chạy: python docs/research/md_to_docx.py
Không phụ thuộc pandoc; chỉ cần python-docx.
"""

import os
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "BAO_CAO_PSO.md")
DST = os.path.join(HERE, "BAO_CAO_PSO.docx")
FONT = "Times New Roman"


def set_font(run, name=FONT, size=None, bold=None, italic=None, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    for tag, attr, text in (("w:fldChar", "begin", None),
                            ("w:instrText", None, "PAGE"),
                            ("w:fldChar", "end", None)):
        el = OxmlElement(tag)
        if attr:
            el.set(qn("w:fldCharType"), attr)
        if text:
            el.set(qn("xml:space"), "preserve")
            el.text = text
        run._r.append(el)
    set_font(run, size=10)


def add_toc(paragraph):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, sep, end])
    set_font(run, size=11)


def shade(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


INLINE = re.compile(r"(\*\*.+?\*\*|`.+?`|\*[^*]+?\*)")
IMAGE = re.compile(r"^!\[(.*?)\]\((.+?)\)$")


def add_inline(paragraph, text, size=12, bold=False):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            set_font(run, size=size, bold=True)
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            set_font(run, name="Consolas", size=size - 1)
        elif part.startswith("*") and part.endswith("*"):
            run = paragraph.add_run(part[1:-1])
            set_font(run, size=size, italic=True, bold=bold)
        else:
            run = paragraph.add_run(part)
            set_font(run, size=size, bold=bold)


def add_formula(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(math_text(text))
    set_font(run, name="Cambria Math", size=12, italic=True)


def math_text(text):
    for source, replacement in (
        (r"\left", ""), (r"\right", ""), (r"\cdot", "·"),
        (r"\times", "×"), (r"\lambda", "λ"), (r"\alpha", "α"),
        (r"\beta", "β"), (r"\gamma", "γ"), (r"\Delta", "Δ"),
        (r"\leq", "≤"), (r"\geq", "≥"), (r"\in", "∈"),
        (r"\ldots", "…"), (r"\sum", "Σ"),
    ):
        text = text.replace(source, replacement)
    text = re.sub(r"\\text\{([^{}]*)\}", r"\1", text)
    text = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", text)
    text = re.sub(r"\\left\\lceil", "ceil(", text)
    text = re.sub(r"\\right\\rceil", ")", text)
    text = re.sub(r"\{([^{}]*)\}", r"\1", text)
    return text


def add_table(doc, rows):
    header, body = rows[0], rows[1:]
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, text in enumerate(header):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_inline(p, text, size=11, bold=True)
        shade(cell, "D9E2F3")
    for row in body:
        cells = table.add_row().cells
        for i, text in enumerate(row[:len(header)]):
            cells[i].text = ""
            add_inline(cells[i].paragraphs[0], text, size=11)
    doc.add_paragraph()


def main():
    with open(SRC, encoding="utf-8") as f:
        lines = f.read().splitlines()

    doc = Document()
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    doc.settings.element.append(update_fields)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin, sec.right_margin = Cm(3), Cm(2)
    sec.top_margin, sec.bottom_margin = Cm(2.5), Cm(2.5)
    add_page_number(sec.footer.paragraphs[0])

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.widow_control = True
    for name, size in (("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 13), ("Heading 4", 12)):
        st = doc.styles[name]
        st.font.name = FONT
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.space_before = Pt(12)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.keep_with_next = True

    in_title = True
    in_code = False
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()

        if line.startswith("```"):
            in_code = not in_code
            i += 1
            continue
        if in_code:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1)
            p.paragraph_format.line_spacing = 1.0
            run = p.add_run(line)
            set_font(run, name="Consolas", size=9)
            i += 1
            continue

        if not line.strip():
            i += 1
            continue

        if line.strip() == "---":
            if in_title:
                doc.add_page_break()
                in_title = False
            i += 1
            continue

        if line.strip() == "<!-- TOC -->":
            doc.add_page_break()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_font(p.add_run("MỤC LỤC"), size=16, bold=True)
            add_toc(doc.add_paragraph())
            doc.add_page_break()
            i += 1
            continue

        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                raw = lines[i].strip().strip("|")
                cells = [c.strip() for c in raw.split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                add_table(doc, rows)
            continue

        image = IMAGE.match(line.strip())
        if image:
            image_path = os.path.abspath(os.path.join(HERE, image.group(2)))
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(image_path, width=Cm(15.5))
            i += 1
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            level, text = len(m.group(1)), m.group(2)
            if level == 1 and (text.startswith("MỞ ĐẦU") or text.startswith("CHƯƠNG") or text.startswith("KẾT LUẬN")
                               or text.startswith("TÀI LIỆU") or text.startswith("PHỤ LỤC")):
                if not in_title:
                    doc.add_page_break()
            p = doc.add_paragraph() if in_title else doc.add_paragraph(style=f"Heading {level}")
            if in_title:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                size = 18 if text.startswith("NGHIÊN CỨU") else 16 if text.startswith("ĐỒ ÁN") else 14
                run = p.add_run(text)
                set_font(run, size=size, bold=True)
            else:
                add_inline(p, text, size={1: 16, 2: 14, 3: 13, 4: 12}[level], bold=True)
            i += 1
            continue

        if in_title:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.3
            text = line.strip()
            add_inline(p, text, size=14 if text.startswith(("TRƯỜNG", "KHOA")) else 12,
                       bold=text.startswith(("TRƯỜNG", "KHOA")))
            i += 1
            continue

        if line.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1)
            run = p.add_run(line[2:])
            set_font(run, size=11, italic=True, color=(80, 80, 80))
            i += 1
            continue

        if re.match(r"^Hình\s+\d+\.\d+\.", line):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_inline(p, line.strip(), size=10)
            i += 1
            continue

        if line.startswith("\\["):
            formula = line.strip()[2:]
            if formula.endswith("\\]"):
                formula = formula[:-2]
                i += 1
            else:
                parts = [formula.strip()] if formula.strip() else []
                i += 1
                while i < len(lines) and lines[i].strip() != "\\]":
                    if lines[i].strip():
                        parts.append(lines[i].strip())
                    i += 1
                if i == len(lines):
                    raise ValueError("Unclosed display formula starting near line %d" % i)
                formula = " ".join(parts)
                i += 1
            add_formula(doc, formula)
            continue

        if re.match(r"^\s*[-*]\s+", line):
            text = re.sub(r"^\s*[-*]\s+", "", line)
            p = doc.add_paragraph(style="List Bullet")
            add_inline(p, text)
            i += 1
            continue

        if re.match(r"^\s*\d+\.\s+", line):
            text = re.sub(r"^\s*\d+\.\s+", "", line)
            p = doc.add_paragraph(style="List Number")
            add_inline(p, text)
            i += 1
            continue

        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(1)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        text = math_text(line.replace("\\(", "").replace("\\)", ""))
        add_inline(p, text)
        i += 1

    doc.save(DST)
    print("saved:", DST)


if __name__ == "__main__":
    main()
