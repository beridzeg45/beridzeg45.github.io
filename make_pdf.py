"""Builds Giorgi_Beridze_CV_EN.pdf from the CV data inside index.html (the const CV = {...} block)."""
import json5
from html import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, FrameBreak, KeepTogether, Table, TableStyle)

OUT = "Giorgi_Beridze_CV_EN.pdf"
text = open("index.html", encoding="utf-8").read()
start = text.index("const CV = ") + len("const CV = ")
end = text.index("\n};", start) + 2
cv = json5.loads(text[start:end])
esc = lambda s: escape(s, quote=False)   # turns & into &amp; for reportlab

# ---------- colors ----------
SIDE = HexColor("#12343B")
ACCENT = HexColor("#2A9D8F")
ACCENT_LIGHT = HexColor("#58C1B2")
INK = HexColor("#1B2A2F")
MUTED = HexColor("#5D6F74")
LINE = HexColor("#DDE6E4")
CHIP_BG = HexColor("#E4F4F1")
SIDE_MUTED = HexColor("#9CC3BF")

# ---------- layout ----------
W, H = A4
SIDE_W = 195
PAD = 22
MAIN_X = SIDE_W + 26
MAIN_W = W - MAIN_X - PAD

# ---------- styles ----------
def S(name, **kw):
    base = dict(fontName="Helvetica", fontSize=9, leading=12.5, textColor=INK)
    base.update(kw)
    return ParagraphStyle(name, **base)

s_name = S("name", fontName="Helvetica-Bold", fontSize=22, leading=25, textColor=white)
s_role = S("role", fontName="Helvetica-Bold", fontSize=10.5, textColor=ACCENT_LIGHT, spaceAfter=6)
s_sh = S("sh", fontName="Helvetica-Bold", fontSize=7.5, leading=10, textColor=SIDE_MUTED, spaceBefore=18, spaceAfter=6)
s_lbl = S("lbl", fontSize=6.5, leading=8, textColor=SIDE_MUTED)
s_side = S("side", fontSize=8.5, leading=11, textColor=white, spaceAfter=5)
s_link = S("link", fontSize=8.5, leading=11, textColor=white, spaceAfter=4)
s_chip = S("chip", fontSize=8, leading=10.5, textColor=white)
s_h = S("h", fontName="Helvetica-Bold", fontSize=8.5, leading=10, textColor=ACCENT, spaceBefore=10, spaceAfter=3)
s_about = S("about", fontSize=9.2, leading=13)
s_title = S("title", fontName="Helvetica-Bold", fontSize=9.6, leading=12)
s_org = S("org", fontSize=8.5, leading=11, textColor=MUTED)
s_date = S("date", fontSize=8, leading=11, textColor=MUTED, alignment=2)
s_bul = S("bul", fontSize=8.7, leading=11.5, leftIndent=10, bulletIndent=0, spaceAfter=0.5)
s_proj = S("proj", fontName="Helvetica-Bold", fontSize=8.6, leading=11)
s_cert = S("cert", fontName="Helvetica-Bold", fontSize=9.2, leading=12)

# ---------- helpers ----------
def side_header(t):
    return Paragraph(t.upper(), s_sh)

def contact(label, value, href=None):
    v = f'<a href="{href}" color="white">{esc(value)}</a>' if href else esc(value)
    return [Paragraph(label.upper(), s_lbl), Paragraph(v, s_side)]

def chips(items, width):
    cols = 2
    cells = [Paragraph(esc(i), s_chip) for i in items]
    if len(cells) % cols:
        cells.append("")
    rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
    t = Table(rows, colWidths=[width / cols] * cols)
    t.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
    ]))
    return t

def section(t):
    t = Table([[Paragraph(t.upper(), s_h)]], colWidths=[MAIN_W])
    t.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2), ("TOPPADDING", (0, 0), (-1, -1), 0),
    ]))
    return [Spacer(1, 12), t, Spacer(1, 7)]

def entry(e):
    head = Table([[Paragraph(esc(e["title"]), s_title), Paragraph(esc(e["date"]), s_date)]],
                 colWidths=[MAIN_W - 95, 95])
    head.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    parts = [head]
    if e.get("org"):
        parts.append(Paragraph(esc(e["org"]), s_org))
    for b in e.get("points", []):
        parts.append(Paragraph(esc(b), s_bul, bulletText="\u2022"))
    parts.append(Spacer(1, 10))
    return KeepTogether(parts)

def project_grid(projects):
    cells = [Paragraph(f'<a href="{u}" color="#14594F">{esc(t)}</a>', s_proj) for t, u in projects]
    if len(cells) % 2:
        cells.append("")
    rows = [cells[i:i + 2] for i in range(0, len(cells), 2)]
    t = Table(rows, colWidths=[MAIN_W / 2] * 2)
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0, white), ("INNERGRID", (0, 0), (-1, -1), 4, white),
        ("BACKGROUND", (0, 0), (-1, -1), CHIP_BG),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return t

# ---------- page background ----------
initials = "".join(w[0] for w in cv["name"].split()[:2]).upper()
gh = cv["links"]["github"]
gh_text = gh.replace("https://", "")

def draw_page(c, doc):
    c.saveState()
    c.setFillColor(SIDE)
    c.rect(0, 0, SIDE_W, H, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(SIDE_W, H - 5, W - SIDE_W, 5, stroke=0, fill=1)
    c.setFillColor(ACCENT_LIGHT)
    c.circle(PAD + 28, H - 62, 28, stroke=0, fill=1)
    c.setFillColor(SIDE)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(PAD + 28, H - 69, initials)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 7)
    msg = "This CV was created using Python. Source code and related projects: "
    c.drawString(MAIN_X, 18, msg)
    x = MAIN_X + stringWidth(msg, "Helvetica", 7)
    c.setFillColor(ACCENT)
    c.drawString(x, 18, gh_text)
    c.linkURL(gh, (x, 14, x + stringWidth(gh_text, "Helvetica", 7), 26), relative=0)
    c.restoreState()

# ---------- content ----------
L = cv["links"]
first, last = cv["name"].split(" ", 1)
all_skills = [s for group in cv["skills"].values() for s in group]

side = [
    Spacer(1, 100),
    Paragraph(f"{esc(first)}<br/>{esc(last)}", s_name),
    Spacer(1, 4),
    Paragraph(esc(cv["roles"][0]), s_role),

    side_header("Contact"),
    *contact("Location", cv["location"]),
    *contact("Phone", L["phone"], "tel:" + L["phone"].replace(" ", "")),
    *contact("Email", L["email"], "mailto:" + L["email"]),
    *([*contact("Born", cv["born"])] if cv.get("born") else []),

    side_header("Links"),
    Paragraph(f'<a href="{L["github"]}" color="white">GitHub</a>', s_link),
    Paragraph(f'<a href="{L["kaggle"]}" color="white">Kaggle</a>', s_link),
    Paragraph(f'<a href="{L["linkedin"]}" color="white">LinkedIn</a>', s_link),

    side_header("Skills"),
    chips(all_skills, SIDE_W - 2 * PAD),

    side_header("Languages"),
    *[Paragraph(esc(l), s_side) for l in cv.get("languages", [])],
    FrameBreak(),
]

main = [
    *section("About"),
    Paragraph(esc(cv["about"]), s_about),

    *section("Experience"),
    *[entry(e) for e in cv["experience"]],

    *section("Education"),
    *[entry(e) for e in cv["education"]],

    *section("Certification"),
    Paragraph(f'<a href="{cv["certification"]["url"]}" color="#14594F">{esc(cv["certification"]["title"])}</a>', s_cert),

    *section("Projects"),
    project_grid(cv["projects"]),
]

# ---------- build ----------
doc = BaseDocTemplate(OUT, pagesize=A4, title=f'{cv["name"]} - CV', author=cv["name"],
                      leftMargin=0, rightMargin=0, topMargin=0, bottomMargin=0)
frames = [
    Frame(PAD, 20, SIDE_W - 2 * PAD, H - 40, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="side"),
    Frame(MAIN_X, 34, MAIN_W, H - 54, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="main"),
]
doc.addPageTemplates([PageTemplate(id="cv", frames=frames, onPage=draw_page)])
doc.build(side + main)
print("Saved", OUT)
