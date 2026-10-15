#!/usr/bin/env python3
"""Minimal Markdown to PDF converter using reportlab.

Renders ```mermaid fenced blocks to PNG via the kroki.io public API and
embeds them as images. If rendering fails (e.g. offline), the mermaid
source is printed as a code block instead.
"""
import base64
import os
import re
import struct
import sys
import tempfile
import urllib.error
import urllib.request
import zlib
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

KROKI_MERMAID_URL = "https://kroki.io/mermaid/png/"

def render_mermaid_png(source):
    """POST mermaid source to kroki.io and return PNG bytes, or None on failure."""
    try:
        payload = base64.urlsafe_b64encode(
            zlib.compress(source.encode("utf-8"), 9)
        ).decode("ascii")
        req = urllib.request.Request(
            KROKI_MERMAID_URL + payload,
            headers={"User-Agent": "mentora-md2pdf"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        return data
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, ValueError) as e:
        print(f"  [warn] mermaid render failed: {e}")
        return None

def mermaid_to_image(png_bytes, tmp_dir, max_w, max_h):
    """Scale PNG to fit (max_w, max_h) and return a reportlab Image flowable."""
    w, h = struct.unpack(">II", png_bytes[16:24])
    scale = min(max_w / w, max_h / h)
    fd, path = tempfile.mkstemp(suffix=".png", dir=tmp_dir)
    with os.fdopen(fd, "wb") as f:
        f.write(png_bytes)
    return Image(path, width=w * scale, height=h * scale), path

def escape_code(lines):
    return "<br/>".join(
        l.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace(' ', '&nbsp;')
        for l in lines
    )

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

    story, in_code, code_buf, code_lang = [], False, [], None
    in_table, tbl_buf = False, []
    tmp_files = []
    page_w, page_h = letter
    max_img_w = page_w - 1.5 * inch
    max_img_h = min(500, page_h - 2.5 * inch)

    for line in lines:
        raw = line.rstrip('\r\n')
        s = raw.strip()

        if s.startswith('```'):
            if in_code:
                in_code = False
                if code_lang == 'mermaid':
                    png = render_mermaid_png("\n".join(code_buf))
                    if png:
                        img, img_path = mermaid_to_image(png, tempfile.gettempdir(), max_img_w, max_img_h)
                        tmp_files.append(img_path)
                        story.append(img)
                        story.append(Spacer(1, 6))
                    else:
                        story.append(Paragraph(escape_code(code_buf), code_s))
                else:
                    story.append(Paragraph(escape_code(code_buf), code_s))
                code_buf = []
                code_lang = None
            else:
                in_code = True
                code_lang = s[3:].strip().lower()
                code_buf = []
            continue

        if in_code:
            code_buf.append(raw)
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

        img_match = re.match(r'^!\[(.*?)\]\((.*?)\)$', s)
        if img_match:
            alt_text, img_rel_path = img_match.group(1), img_match.group(2)
            img_full_path = os.path.normpath(os.path.join(os.path.dirname(src), img_rel_path))
            if os.path.exists(img_full_path):
                try:
                    from PIL import Image as PILImage
                    with PILImage.open(img_full_path) as im:
                        w, h = im.size
                    scale = min(max_img_w / w, max_img_h / h, 1.0)
                    story.append(Image(img_full_path, width=w * scale, height=h * scale))
                    if alt_text:
                        story.append(Paragraph(f"<i>Figure: {alt_text}</i>", meta_s))
                    story.append(Spacer(1, 6))
                    continue
                except Exception as e:
                    print(f"Warning: could not process image {img_full_path}: {e}")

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

    for path in tmp_files:
        try:
            os.unlink(path)
        except OSError:
            pass

def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            src = os.path.abspath(arg)
            dst = os.path.splitext(src)[0] + '.pdf'
            convert_file(src, dst)
        return
    docs_dir = os.path.join(root, 'docs')
    for dirpath, _, filenames in os.walk(docs_dir):
        for f in filenames:
            if f.endswith('.md'):
                src = os.path.join(dirpath, f)
                dst = os.path.splitext(src)[0] + '.pdf'
                convert_file(src, dst)

if __name__ == '__main__':
    main()
