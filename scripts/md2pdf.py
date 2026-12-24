#!/usr/bin/env python3
"""Minimal Markdown to PDF converter using reportlab.

Renders ```mermaid fenced blocks to PNG via the kroki.io public API and
embeds them as images. A failed Mermaid render stops the PDF build so a
submission cannot silently contain raw diagram source.
"""
import base64
import hashlib
import html
import json
import os
import re
import struct
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus.tableofcontents import TableOfContents

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docset  # noqa: E402

TOC_MIN_SECTIONS = 5
HEADING = re.compile(r'^(#{1,6})\s+(.*?)\s*#*$')


class TocDoc(SimpleDocTemplate):
    """Feeds every level-2/3 heading into the table of contents with its page number."""

    def afterFlowable(self, flowable):
        level = getattr(flowable, 'toc_level', None)
        if level is not None:
            self.notify('TOCEntry', (level, flowable.getPlainText(), self.page))


def source_digest(src):
    with open(src, 'rb') as f:
        return 'sha256:' + hashlib.sha256(f.read()).hexdigest()

KROKI_MERMAID_URL = "https://kroki.io/mermaid/png/"

def document_fonts():
    """Use an embeddable Unicode font when available for Vietnamese text."""
    font_sets = [
        (
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Italic.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf",
        ),
        (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",
        ),
    ]
    for paths in font_sets:
        if all(os.path.isfile(path) for path in paths):
            names = ("MentoraSans", "MentoraSans-Bold", "MentoraSans-Italic", "MentoraSans-BoldItalic")
            for name, path in zip(names, paths):
                if name not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont(name, path))
            pdfmetrics.registerFontFamily(names[0], normal=names[0], bold=names[1], italic=names[2], boldItalic=names[3])
            return names
    return ("Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-BoldOblique")

def render_mermaid_png(source):
    """Render mermaid source to PNG bytes (via mermaid.ink or kroki.io), or None on failure."""
    source = source.strip()
    cache_dir = os.path.join(tempfile.gettempdir(), "mentora-mermaid-cache")
    os.makedirs(cache_dir, exist_ok=True)
    h = hashlib.sha256(source.encode("utf-8")).hexdigest()
    cache_path = os.path.join(cache_dir, h + ".png")
    if os.path.exists(cache_path):
        with open(cache_path, "rb") as cached:
            data = cached.read()
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return data

    # 1. Try mermaid.ink first (fast, edge-accelerated CDN)
    try:
        encoded = base64.b64encode(json.dumps({"code": source, "mermaid": {"theme": "default"}}).encode()).decode()
        url = f"https://mermaid.ink/img/{urllib.parse.quote(encoded)}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = resp.read()
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            with open(cache_path, "wb") as cached:
                cached.write(data)
            return data
    except Exception as e:
        print(f"  [info] mermaid.ink fallback to kroki: {e}")

    # 2. Fallback to kroki.io
    payload = base64.urlsafe_b64encode(
        zlib.compress(source.encode("utf-8"), 9)
    ).decode("ascii")
    for attempt in range(2):
        req = urllib.request.Request(
            KROKI_MERMAID_URL + payload,
            headers={"User-Agent": "mentora-md2pdf"},
        )
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = resp.read()
            if data[:8] != b"\x89PNG\r\n\x1a\n":
                raise ValueError("renderer did not return a PNG")
            with open(cache_path, "wb") as cached:
                cached.write(data)
            return data
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            print(f"  [warn] kroki render attempt {attempt + 1}/2 failed: {e}")
            if attempt < 1:
                time.sleep(1)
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

def format_inline(source):
    """Convert the small Markdown subset used by the documents to ReportLab XML."""
    replacements = []

    def save_link(match):
        label = html.escape(match.group(1))
        target = html.escape(match.group(2), quote=True)
        replacements.append(f'<link href="{target}" color="#0369a1">{label}</link>')
        return f"LINKTOKEN{len(replacements) - 1}END"

    codes = []

    def save_code(match):
        codes.append(f'<font face="Courier" color="#0369a1">{html.escape(match.group(1))}</font>')
        return f"CODETOKEN{len(codes) - 1}END"

    # Code spans first, so '*' or '_' inside backticks is never read as emphasis.
    source = re.sub(r'`([^`]+)`', save_code, source)
    source = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', save_link, source)
    source = re.sub(r'<br\s*/?>', 'BREAKTOKENEND', source, flags=re.IGNORECASE)
    result = html.escape(re.sub(r'\\([<>|])', r'\1', source))
    result = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', result)
    result = re.sub(r'\*(.*?)\*', r'<i>\1</i>', result)
    result = result.replace('BREAKTOKENEND', '<br/>')
    for index, code in enumerate(codes):
        result = result.replace(f'CODETOKEN{index}END', code)
    for index, link in enumerate(replacements):
        result = result.replace(f'LINKTOKEN{index}END', link)
    return result

def column_widths(cells, total):
    """Share the page width by content, so an ID column does not take as much as a sentence."""
    columns = max(len(row) for row in cells)
    weights, floors = [], []
    for i in range(columns):
        texts = [re.sub(r'\]\([^)]*\)|[`*\[\]]', '', row[i]) for row in cells if i < len(row)]
        words = [len(word) for text in texts for word in text.split()] or [1]
        average = sum(len(text) for text in texts) / len(texts)
        weights.append(max(min(average, 60), 1))
        # Short words such as TC-01-01 stay on one line: about 4.6 pt per character plus padding.
        floors.append(min(max(words), 12) * 4.6 + 14)
    if sum(floors) >= total:
        return [total * floor / sum(floors) for floor in floors]
    spare = total - sum(floors)
    return [floor + spare * weight / sum(weights) for floor, weight in zip(floors, weights)]


def convert_file(src, dst):
    print(f"Converting: {src} -> {dst}")
    regular_font, bold_font, italic_font, _ = document_fonts()
    # The subject carries the Markdown digest so doccheck can prove the PDF is current.
    doc = TocDoc(
        dst, pagesize=letter,
        leftMargin=0.75*inch, rightMargin=0.75*inch,
        topMargin=0.75*inch, bottomMargin=0.75*inch,
        pageCompression=1, subject=source_digest(src), creator='scripts/md2pdf.py'
    )
    styles = getSampleStyleSheet()

    title_s = ParagraphStyle('T', parent=styles['Normal'], fontName=bold_font, fontSize=20, leading=24, textColor=colors.HexColor('#0f172a'), spaceAfter=8)
    h1_s = ParagraphStyle('H1', parent=styles['Heading1'], fontName=bold_font, fontSize=14, leading=18, textColor=colors.HexColor('#1e3a8a'), spaceBefore=12, spaceAfter=4, keepWithNext=True)
    h2_s = ParagraphStyle('H2', parent=styles['Heading2'], fontName=bold_font, fontSize=11, leading=15, textColor=colors.HexColor('#0369a1'), spaceBefore=8, spaceAfter=3, keepWithNext=True)
    body_s = ParagraphStyle('B', parent=styles['Normal'], fontName=regular_font, fontSize=9, leading=13, textColor=colors.HexColor('#1e293b'), spaceAfter=5)
    meta_s = ParagraphStyle('M', parent=styles['Normal'], fontName=italic_font, fontSize=8, leading=11, textColor=colors.HexColor('#64748b'), spaceAfter=4, keepWithNext=True)
    code_s = ParagraphStyle('C', parent=styles['Normal'], fontName='Courier', fontSize=7.5, leading=10, textColor=colors.HexColor('#0f172a'), backColor=colors.HexColor('#f8fafc'), borderPadding=4, spaceAfter=6)
    cell_s = ParagraphStyle('TC', parent=styles['Normal'], fontName=regular_font, fontSize=7.5, leading=10, textColor=colors.HexColor('#1e293b'))
    head_s = ParagraphStyle('TH', parent=styles['Normal'], fontName=bold_font, fontSize=8, leading=10.5, textColor=colors.whitesmoke)
    h3_s = ParagraphStyle('H3', parent=h2_s, fontSize=9.5, leading=13, textColor=colors.HexColor('#0f172a'), spaceBefore=6)
    heading_styles = {1: title_s, 2: h1_s, 3: h2_s}

    with open(src, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    sections = sum(1 for line in lines if line.startswith('## '))

    story, in_code, code_buf, code_lang = [], False, [], None
    in_table, tbl_buf = False, []
    tmp_files = []
    page_w, page_h = letter
    max_img_w = page_w - 1.5 * inch
    # Leave room for the document frame's padding as well as page margins.
    max_img_h = page_h - 1.5 * inch - 70

    # A blank sentinel flushes a table that ends at the end of the file.
    for line in lines + ["\n"]:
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
                        raise RuntimeError(f"Mermaid rendering failed for {src}; PDF not generated")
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

        if s.startswith('<!--') and s.endswith('-->'):
            continue

        if s.startswith('|') and s.endswith('|'):
            if re.fullmatch(r'\|[\s|:-]+\|', s):
                continue
            cells = [c.strip().replace(r'\|', '|') for c in re.split(r'(?<!\\)\|', s)[1:-1]]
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
                        fmt = format_inline(c)
                        style = head_s if idx == 0 else cell_s
                        row.append(Paragraph(fmt, style))
                    rows.append(row)
                t = Table(rows, colWidths=column_widths(tbl_buf, max_img_w), repeatRows=1)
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
        image_match = re.fullmatch(r'!\[([^\]]*)\]\(([^)]+)\)', s)
        if image_match:
            image_path = os.path.normpath(os.path.join(os.path.dirname(src), image_match.group(2)))
            if not os.path.isfile(image_path):
                raise FileNotFoundError(f"Markdown image not found: {image_path}")
            image_w, image_h = ImageReader(image_path).getSize()
            image_scale = min(1, max_img_w / image_w, max_img_h / image_h)
            story.append(Image(image_path, width=image_w * image_scale, height=image_h * image_scale))
            story.append(Spacer(1, 6))
            continue
        if s in ('---', '***', '___'):
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cbd5e1'), spaceBefore=6, spaceAfter=6))
            continue

        heading = HEADING.match(s)
        if heading:
            level = len(heading.group(1))
            # The contents go before the first section, after the title and its attribution line.
            if level == 2 and sections >= TOC_MIN_SECTIONS and not any(isinstance(f, TableOfContents) for f in story):
                toc = TableOfContents()
                toc.dotsMinLevel = 0
                toc.levelStyles = [
                    ParagraphStyle('TOC1', parent=body_s, fontName=bold_font, leftIndent=0, spaceAfter=1),
                    ParagraphStyle('TOC2', parent=body_s, leftIndent=14, spaceAfter=0),
                ]
                story.extend([Paragraph('Contents', h1_s), toc, Spacer(1, 8)])
            para = Paragraph(format_inline(heading.group(2)), heading_styles.get(level, h3_s))
            if level in (2, 3):
                para.toc_level = level - 2
            story.append(para)
        elif s.startswith(('Performed:', 'Author:', '*Author:', '*Authors:', '*Performed:', '*Date:', '**Course:')):
            story.append(Paragraph(format_inline(s.strip('*')), meta_s))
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

            content = format_inline(content)
            story.append(Paragraph(prefix + content, body_s))

    doc.multiBuild(story)

    for path in tmp_files:
        try:
            os.unlink(path)
        except OSError:
            pass

def main():
    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            src = os.path.abspath(arg)
            dst = os.path.splitext(src)[0] + '.pdf'
            convert_file(src, dst)
        return
    failed = []
    for doc in docset.docs():
        try:
            convert_file(str(doc.path), str(doc.pdf))
        except Exception as error:  # one broken document must not stop the others
            failed.append(f"{doc.rel}: {error}")
    for line in failed:
        print(f"FAILED {line}", file=sys.stderr)
    sys.exit(1 if failed else 0)

if __name__ == '__main__':
    main()
