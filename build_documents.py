#!/usr/bin/env python3
"""Builds decision-memo.pdf from decision-memo.md (reportlab) and presentation.pdf from presentation.html (Chromium via Playwright)."""
import re
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent
INK, BLUE, GREY, LINE = "#1A1A1A", "#1F4E9E", "#6B7280", "#D9DEE7"
H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=colors.HexColor(INK), spaceAfter=8)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=colors.HexColor(BLUE), spaceBefore=12, spaceAfter=5)
BODY = ParagraphStyle("b", fontName="Helvetica", fontSize=10, leading=14.5, textColor=colors.HexColor(INK), spaceAfter=5)
BUL = ParagraphStyle("u", parent=BODY, leftIndent=14, bulletIndent=2, spaceAfter=3)
CELL = ParagraphStyle("c", fontName="Helvetica", fontSize=9, leading=12)
CELLB = ParagraphStyle("cb", parent=CELL, fontName="Helvetica-Bold")
def inline(t): return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t.replace("&", "&amp;").replace("<", "&lt;"))
def memo():
    lines = (ROOT / "decision-memo.md").read_text().splitlines(); s, i = [], 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("# "): s.append(Paragraph(inline(l[2:]), H1))
        elif l.startswith("## "): s.append(Paragraph(inline(l[3:]), H2))
        elif l.startswith("- "): s.append(Paragraph(inline(l[2:]), BUL, bulletText="\u2022"))
        elif re.match(r"\d+\. ", l): s.append(Paragraph(inline(l.split(". ", 1)[1]), BUL, bulletText=l.split(".")[0] + "."))
        elif l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not set(lines[i]) <= set("|- "): rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            data = [[Paragraph(inline(c), CELLB if r == 0 else CELL) for c in row] for r, row in enumerate(rows)]
            t = Table(data, colWidths=[1.2 * cm, 4.6 * cm, 5.6 * cm, 2.9 * cm, 2.7 * cm], repeatRows=1)
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EEF2F8")), ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor(LINE)), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
            s += [t, Spacer(1, 6)]; continue
        elif l.strip(): s.append(Paragraph(inline(l), BODY))
        i += 1
    def foot(c, d):
        c.saveState(); c.setFont("Helvetica", 8.5); c.setFillColor(colors.HexColor(GREY))
        c.drawString(2 * cm, 1.2 * cm, "SWYNEX Data Analyst Internship | Task 4: Present quantified recommendations | Synthetic practice data"); c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {d.page}"); c.restoreState()
    SimpleDocTemplate(str(ROOT / "decision-memo.pdf"), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm, title="Decision Memo: Three Margin Improvements", author="Oluwaferanmi Adebanjo").build(s, onFirstPage=foot, onLaterPages=foot)
def deck():
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); pg.goto((ROOT / "presentation.html").as_uri())
        pg.pdf(path=str(ROOT / "presentation.pdf"), width="1920px", height="1080px", print_background=True); b.close()
if __name__ == "__main__": memo(); deck(); print("built decision-memo.pdf and presentation.pdf")
