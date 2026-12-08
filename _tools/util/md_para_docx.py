# -*- coding: utf-8 -*-
"""Converte o documento metodológico (Markdown) em .docx formatado para projeto científico.

Uso:  python md_para_docx.py <entrada.md> <saida.docx>
"""
import re
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

INLINE_RE = re.compile(r"(\*\*.+?\*\*|\*[^*\n]+?\*|\[[^\]\n]+\]\([^)\n]+\))")


def add_inline(par, text):
    for token in INLINE_RE.split(text):
        if not token:
            continue
        if token.startswith("**") and token.endswith("**") and len(token) > 4:
            run = par.add_run(token[2:-2])
            run.bold = True
        elif token.startswith("*") and token.endswith("*") and len(token) > 2:
            run = par.add_run(token[1:-1])
            run.italic = True
        elif token.startswith("[") and "](" in token:
            label, url = token[1:-1].split("](", 1)
            run = par.add_run(label)
            if url != label:
                run2 = par.add_run(" (" + url + ")")
                run2.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
                run2.underline = True
        else:
            par.add_run(token)


def strip_inline(text):
    """Versão sem formatação para células de tabela/link (mantém rótulo do link)."""
    text = re.sub(r"\[([^\]\n]+)\]\([^)\n]+\)", r"\1", text)
    text = re.sub(r"\*\*?", "", text)
    return text.strip()


def add_table(doc, rows):
    parsed = []
    for line in rows:
        cells = [strip_inline(c) for c in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r"\s*:?-{3,}:?\s*", c) for c in cells):
            continue  # linha separadora
        parsed.append(cells)
    if not parsed:
        return
    ncols = max(len(r) for r in parsed)
    table = doc.add_table(rows=len(parsed), cols=ncols)
    table.style = "Table Grid"
    for i, row in enumerate(parsed):
        for j in range(ncols):
            cell = table.cell(i, j)
            txt = row[j] if j < len(row) else ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(txt)
            run.font.size = Pt(9)
            if i == 0:
                run.bold = True
    doc.add_paragraph()


def configure(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(11)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    for name, size in (("Heading 1", 14), ("Heading 2", 12.5), ("Heading 3", 11.5), ("Heading 4", 11)):
        st = doc.styles[name]
        st.font.name = "Arial"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0x1A, 0x33, 0x4D)
    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)


def convert(src, dst):
    with open(src, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    doc = Document()
    configure(doc)
    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        if s.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            add_table(doc, block)
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            level = len(m.group(1))
            if m.group(1) == "#" and i == 0:
                head = doc.add_heading(strip_inline(m.group(2)), level=0)
                head.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                txt = strip_inline(m.group(2))
                txt = re.sub(r"^\*\*\d+(\.\d+)*[-– ]*", "", txt)  # rótulos "**1.3.2 ...**"
                doc.add_heading(txt, level=level)
            i += 1
            continue
        if s == "---":
            i += 1
            continue
        if s.startswith("- "):
            p = doc.add_paragraph(style="List Bullet 2")
            add_inline(p, s[2:])
            p.paragraph_format.space_after = Pt(3)
            i += 1
            continue
        m = re.match(r"^(\d+)\.\s+(.*)$", s)
        if m:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            p.paragraph_format.space_after = Pt(3)
            p.add_run(m.group(1) + ".  ")
            add_inline(p, m.group(2))
            i += 1
            continue
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_inline(p, s)
        i += 1
    doc.save(dst)
    print("OK:", dst)


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
