#!/usr/bin/env python3
"""Minimal Markdown to PDF converter using reportlab."""
import os
import re
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def convert_file(src, dst):
    print(f"Converting: {src} -> {dst}")
    doc = SimpleDocTemplate(
        dst, pagesize=letter,
        leftMargin=0.75*inch, rightMargin=0.75*inch,
        topMargin=0.75*inch, bottomMargin=0.75*inch
    )
    styles = getSampleStyleSheet()

    title_s = ParagraphStyle('T', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=20, leading=24, textColor=colors.HexColor('#0f172a'), spaceAfter=8)
    h1_s = ParagraphStyle('H1', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=14, leading=18, textColor=colors.HexColor('#1e3a8a'), spaceBefore=12, spaceAfter=4, keepWithNext=True)
    h2_s = ParagraphStyle('H2', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=11, leading=15, textColor=colors.HexColor('#0369a1'), spaceBefore=8, spaceAfter=3, keepWithNext=True)
    body_s = ParagraphStyle('B', parent=styles['Normal'], fontName='Helvetica', fontSize=9, leading=13, textColor=colors.HexColor('#1e293b'), spaceAfter=5)
    meta_s = ParagraphStyle('M', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=8, leading=11, textColor=colors.HexColor('#64748b'), spaceAfter=4)
    code_s = ParagraphStyle('C', parent=styles['Normal'], fontName='Courier', fontSize=7.5, leading=10, textColor=colors.HexColor('#0f172a'), backColor=colors.HexColor('#f8fafc'), borderPadding=4, spaceAfter=6)
    cell_s = ParagraphStyle('TC', parent=styles['Normal'], fontName='Helvetica', fontSize=7.5, leading=10, textColor=colors.HexColor('#1e293b'))
    head_s = ParagraphStyle('TH', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8, leading=10.5, textColor=colors.whitesmoke)

    with open(src, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    story, in_code, code_buf, in_table, tbl_buf = [], False, [], False, []

    for line in lines:
        raw = line.rstrip('\r\n')
        s = raw.strip()

        if s.startswith('```'):
            if in_code:
                in_code = False
                story.append(Paragraph("<br/>".join(code_buf), code_s))
                code_buf = []
            else:
                in_code = True
                code_buf = []
            continue

        if in_code:
            code_buf.append(raw.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace(' ', '&nbsp;'))
            continue

        if s.startswith('|') and s.endswith('|'):
            if re.match(r'^\|[\s\-:]+\|$', s):
                continue
            cells = [c.strip() for c in s.split('|')[1:-1]]
            if not in_table:
                in_table = True
                tbl_buf = []
            tbl_buf.append(cells)
            continue
        elif in_table:
            in_table = False
            if tbl_buf:
                rows = []
                for idx, r in enumerate(tbl_buf):
                    row = []
                    for c in r:
                        fmt = c.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                        fmt = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', fmt)
                        fmt = re.sub(r'\*(.*?)\*', r'<i>\1</i>', fmt)
                        style = head_s if idx == 0 else cell_s
                        row.append(Paragraph(fmt, style))
                    rows.append(row)
                t = Table(rows, colWidths=None)
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e3a8a')),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
                    ('TOPPADDING', (0, 0), (-1, -1), 3),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')])
                ]))
                story.append(t)
                story.append(Spacer(1, 6))
            tbl_buf = []

        if not s:
            continue
        if s in ('---', '***', '___'):
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cbd5e1'), spaceBefore=6, spaceAfter=6))
            continue

        if s.startswith('# '):
            story.append(Paragraph(s[2:].strip(), title_s))
        elif s.startswith('## '):
            story.append(Paragraph(s[3:].strip(), h1_s))
        elif s.startswith('### '):
            story.append(Paragraph(s[4:].strip(), h2_s))
        elif s.startswith('*Authors:') or s.startswith('*Date:') or s.startswith('**Course:'):
            txt = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))
            story.append(Paragraph(txt, meta_s))
        else:
            prefix = ""
            content = s
            if s.startswith('* ') or s.startswith('- '):
                prefix = "&bull;&nbsp;&nbsp;"
                content = s[2:].strip()
            elif re.match(r'^\d+\.\s', s):
                m = re.match(r'^(\d+\.)\s(.*)$', s)
                prefix = f"<b>{m.group(1)}</b>&nbsp;&nbsp;"
                content = m.group(2).strip()

            content = content.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            content = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', content)
            content = re.sub(r'\*(.*?)\*', r'<i>\1</i>', content)
            content = re.sub(r'`(.*?)`', r'<font face="Courier" color="#0369a1">\1</font>', content)
            story.append(Paragraph(prefix + content, body_s))

    doc.build(story)

def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    docs_dir = os.path.join(root, 'docs')
    for dirpath, _, filenames in os.walk(docs_dir):
        for f in filenames:
            if f.endswith('.md'):
                src = os.path.join(dirpath, f)
                dst = os.path.splitext(src)[0] + '.pdf'
                convert_file(src, dst)

if __name__ == '__main__':
    main()
