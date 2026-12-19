#!/usr/bin/env python3
"""Build the editable AU Compass Phase 4 solution presentation from verified project evidence."""
from __future__ import annotations
import json
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.text import MSO_AUTO_SIZE

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "AU_COMPASS_PHASE4_SOLUTION.pptx"

# Brand palette aligned to the user's Idea Phase deck.
PURPLE = "301545"
PURPLE2 = "4F2670"
PURPLE3 = "68408B"
ORANGE = "F0781B"
PALE = "FBF9FD"
PALE_PURPLE = "F5F0F8"
PALE_ORANGE = "FFF3E8"
WHITE = "FFFFFF"
INK = "28173A"
MUTED = "695D72"
BORDER = "E6DDED"
GREEN = "287A5A"
PALE_GREEN = "EAF5EF"
RED = "A33F35"
PALE_RED = "FBEFED"
GRAY = "8A8090"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]


def rgb(value):
    return RGBColor.from_string(value)


def rect(slide, x, y, w, h, fill=WHITE, line=BORDER, radius=True, line_width=0.8, transparency=0):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = rgb(fill)
    if transparency:
        shape.fill.transparency = transparency
    shape.line.color.rgb = rgb(line); shape.line.width = Pt(line_width)
    if radius:
        try: shape.adjustments[0] = 0.12
        except Exception: pass
    return shape


def line(slide, x1, y1, x2, y2, color=BORDER, width=1.2, dash=None, begin=None, end=None):
    s = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    s.line.color.rgb = rgb(color); s.line.width = Pt(width)
    if dash:
        s.line.dash_style = dash
    if end:
        try: s.line.end_arrowhead = end
        except Exception: pass
    return s


def text(slide, value, x, y, w, h, size=14, color=INK, bold=False, font="Aptos",
         align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, margin=0.02, italic=False,
         breakline=False, fit=True, transparency=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear(); tf.word_wrap = True
    tf.margin_left = Inches(margin); tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin); tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    if fit:
        tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    lines = str(value).split("\n")
    for i, val in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(0)
        p.space_before = Pt(0)
        p.line_spacing = 1.0
        r = p.add_run(); r.text = val
        r.font.name = font; r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic
        r.font.color.rgb = rgb(color)
    return box


def rich_text(slide, runs, x, y, w, h, size=14, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, margin=0.02):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.clear(); tf.word_wrap = True
    tf.margin_left = Inches(margin); tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin); tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]; p.alignment = align
    for item in runs:
        r = p.add_run(); r.text = item[0]
        r.font.name = "Aptos"; r.font.size = Pt(item[1] if len(item)>1 else size)
        r.font.bold = bool(item[2]) if len(item)>2 else False
        r.font.color.rgb = rgb(item[3] if len(item)>3 else INK)
        if len(item)>4 and item[4]: r.hyperlink.address = item[4]
    return box


def add_bg(slide, color=PALE):
    fill = slide.background.fill; fill.solid(); fill.fore_color.rgb = rgb(color)


def add_header(slide, section, page, inverse=False):
    col = "EADFF0" if inverse else MUTED
    text(slide, f"AUREKA 2026   /   UC1  ·  {section.upper()}", 0.55, 0.26, 8.3, 0.22,
         size=8.4, color=col, bold=True)
    text(slide, f"{page:02d}", 12.35, 0.24, 0.45, 0.24, size=9, color=col, bold=True, align=PP_ALIGN.RIGHT)
    line(slide, 0.55, 0.62, 12.78, 0.62, color=("604D70" if inverse else BORDER), width=0.7)


def add_footer(slide, inverse=False):
    col = "C7B9D2" if inverse else GRAY
    text(slide, "AU Compass  ·  Phase 4 solution  ·  Local prototype, synthetic corpus", 0.56, 7.21, 8.5, 0.16,
         size=7.2, color=col)


def new_slide(section, page, title, subtitle=None, inverse=False):
    slide = prs.slides.add_slide(blank)
    add_bg(slide, PURPLE if inverse else PALE)
    add_header(slide, section, page, inverse=inverse)
    if title:
        text(slide, title, 0.62, 0.84, 12.0, 0.56, size=27, color=(WHITE if inverse else PURPLE), bold=True)
    if subtitle:
        text(slide, subtitle, 0.64, 1.42, 11.9, 0.34, size=11.2, color=("E4D9EA" if inverse else MUTED))
    add_footer(slide, inverse=inverse)
    return slide


def card(slide, x, y, w, h, title, body, accent=ORANGE, fill=WHITE, title_size=14, body_size=10.5,
         kicker=None, body_color=MUTED):
    rect(slide, x, y, w, h, fill=fill, line=BORDER, radius=True, line_width=0.8)
    rect(slide, x, y, 0.055, h, fill=accent, line=accent, radius=False, line_width=0)
    yy = y + 0.14
    if kicker:
        text(slide, kicker.upper(), x+0.18, yy, w-0.34, 0.16, size=7.6, color=accent, bold=True)
        yy += 0.22
    text(slide, title, x+0.18, yy, w-0.34, 0.29, size=title_size, color=PURPLE, bold=True)
    text(slide, body, x+0.18, yy+0.34, w-0.34, h-(yy-y)-0.46, size=body_size, color=body_color)


def chip(slide, label, x, y, w, fill=PALE_PURPLE, color=PURPLE2):
    rect(slide, x, y, w, 0.28, fill=fill, line=fill, radius=True, line_width=0)
    text(slide, label, x+0.06, y+0.045, w-0.12, 0.16, size=8, color=color, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def bullet_list(slide, items, x, y, w, line_h=0.42, size=11, color=INK, bullet_color=ORANGE):
    for i, item in enumerate(items):
        yy = y + i*line_h
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(yy+0.07), Inches(0.09), Inches(0.09))
        dot.fill.solid(); dot.fill.fore_color.rgb=rgb(bullet_color); dot.line.fill.background()
        text(slide, item, x+0.18, yy, w-0.18, line_h-0.02, size=size, color=color)


def add_image_contain(slide, path, x, y, w, h, border=True):
    from PIL import Image
    im = Image.open(path)
    iw, ih = im.size
    scale = min(w/iw, h/ih)
    ww, hh = iw*scale, ih*scale
    xx, yy = x+(w-ww)/2, y+(h-hh)/2
    if border:
        rect(slide, x, y, w, h, fill=WHITE, line=BORDER, radius=True)
    slide.shapes.add_picture(str(path), Inches(xx), Inches(yy), Inches(ww), Inches(hh))


def add_link_text(slide, label, url, x, y, w, h=0.23):
    b = text(slide, label, x, y, w, h, size=9.0, color=PURPLE3, bold=True)
    for p in b.text_frame.paragraphs:
        for r in p.runs:
            r.hyperlink.address = url
    return b

# Slide 1 - Cover
s = prs.slides.add_slide(blank); add_bg(s, PURPLE)
# orange accent rail
rect(s, 0.62, 1.18, 0.09, 4.95, fill=ORANGE, line=ORANGE, radius=False, line_width=0)
text(s, "AUREKA 2026   |   UC1: AI DISCOVERY CHALLENGE", 1.02, 1.12, 8.9, 0.28, size=10, color="F6A563", bold=True)
text(s, "AU Compass", 1.0, 1.72, 7.6, 0.92, size=46, color=WHITE, bold=True)
text(s, "Find the answer.\nSee the evidence.", 1.02, 2.72, 7.15, 1.34, size=30, color=WHITE, bold=True)
text(s, "A Python-first conversational banking information search prototype with evidence references, applicability-aware source handling and controlled abstention.", 1.05, 4.28, 6.5, 0.8, size=15, color="E8DDEB")
chip(s, "FASTAPI", 1.04, 5.36, 0.82, fill="5B3A6F", color=WHITE)
chip(s, "HYBRID RETRIEVAL", 1.96, 5.36, 1.48, fill="5B3A6F", color=WHITE)
chip(s, "EN · HI · HINGLISH", 3.55, 5.36, 1.54, fill="5B3A6F", color=WHITE)
chip(s, "CITATION CHECKS", 5.2, 5.36, 1.42, fill="5B3A6F", color=WHITE)
rect(s, 8.82, 1.32, 3.42, 4.92, fill="4A2B60", line="745C84", radius=True, line_width=1.1)
text(s, "THE PRODUCT RULE", 9.18, 1.72, 2.7, 0.22, size=9, color="F6A563", bold=True)
text(s, "No evidence,\nno factual answer.", 9.18, 2.2, 2.75, 1.25, size=25, color=WHITE, bold=True)
line(s, 9.18, 3.68, 11.84, 3.68, color="775C89", width=1)
text(s, "Every factual response should be grounded in approved source material, carry a verifiable reference, or abstain.", 9.18, 3.98, 2.65, 1.0, size=12, color="E9DFEF")
text(s, "PHASE 4 SOLUTION PRESENTATION", 9.18, 5.63, 2.65, 0.23, size=8, color="F6A563", bold=True)
text(s, "Doyel Mishra  ·  Individual participant", 1.02, 6.42, 5.5, 0.25, size=11, color=WHITE, bold=True)
text(s, "Class of 2027  ·  C.V. Raman Global University", 1.02, 6.73, 5.5, 0.2, size=9, color="D8C9E0")
text(s, "LOCAL MVP  ·  SYNTHETIC CORPUS  ·  NOT A BANK DEPLOYMENT", 7.75, 7.0, 4.55, 0.17, size=7.5, color="E0D3E8", bold=True, align=PP_ALIGN.RIGHT)

# Slide 2 - Problem
s = new_slide("Problem", 2, "Banking search needs more than a search box", "UC1 asks for conversational discovery across 3,000+ live pages, with approved-source answers and citations.")
card(s, 0.65, 2.0, 3.85, 1.55, "3,000+ live pages", "Products, services, fees, policies, eligibility, FAQs and regulatory disclosures are hard to navigate. [1]", accent=ORANGE, kicker="Discovery challenge")
card(s, 4.74, 2.0, 3.85, 1.55, "Documents are not uniform", "Fee information appears in product pages, schedules and PDF tables, including dated and legacy material. [3]", accent=PURPLE3, kicker="Evidence challenge")
card(s, 8.83, 2.0, 3.85, 1.55, "Applicability matters", "A newer page is not automatically applicable to every product variant or customer cohort.", accent=GREEN, kicker="Trust challenge")
rect(s, 0.65, 3.92, 7.52, 1.78, fill=WHITE, line=BORDER)
text(s, "Public-site observations recorded 4 Dec 2026", 0.9, 4.16, 6.8, 0.24, size=13, color=PURPLE, bold=True)
bullet_list(s, ["Domain migration from aubank.in to au.bank.in; canonicalisation and redirects matter. [2]", "The public fee schedule is dated; some PDFs live under /old/ paths or carry a 'discontinued for incremental sourcing' marker. [3]", "That marker alone does not prove whether terms still apply to existing customers; bank confirmation is needed."], 0.92, 4.55, 7.0, line_h=0.34, size=9.5)
rect(s, 8.48, 3.92, 4.2, 1.78, fill=PALE_ORANGE, line="F3D3B7")
text(s, "The risk", 8.75, 4.18, 3.5, 0.25, size=14, color=PURPLE, bold=True)
text(s, "An inapplicable fee, rate or eligibility answer erodes trust. The system must identify the right source, not simply the newest passage.", 8.75, 4.6, 3.45, 0.86, size=12, color="703A16")
text(s, "[1] UC1 problem statement supplied for AUreka.  [2] NSE website-domain filing, 28 Oct 2025.  [3] AU Bank public fee pages and PDFs observed 4 Dec 2026.", 0.7, 6.25, 12.0, 0.42, size=8, color=GRAY)

# Slide 3 - solution
s = new_slide("Solution", 3, "A conversational discovery layer with evidence attached", "The product is designed to help customers locate official information - not to make banking decisions or perform transactions.")
steps = [
    ("01", "ASK", "Type, speak or tap a guided question in English, Hindi or Hinglish."),
    ("02", "RETRIEVE", "Search approved content with lexical + semantic signals and applicability metadata."),
    ("03", "VERIFY", "Check evidence references and numeric claims before returning the answer."),
    ("04", "RESPOND", "Answer, clarify, abstain or route to an official support channel."),
]
for i,(num,heading,body) in enumerate(steps):
    x=0.72+i*3.14
    rect(s,x,2.15,2.73,2.1,fill=WHITE,line=BORDER)
    text(s,num,x+0.18,2.36,0.44,0.35,size=21,color=ORANGE,bold=True)
    text(s,heading,x+0.18,2.87,2.35,0.26,size=13,color=PURPLE,bold=True)
    text(s,body,x+0.18,3.28,2.34,0.72,size=10.2,color=MUTED)
    if i<3:
        line(s,x+2.76,3.17,x+3.05,3.17,color=ORANGE,width=1.8)
rect(s,0.72,4.78,11.96,1.12,fill=PURPLE,line=PURPLE)
text(s,"PRODUCT CONTRACT",0.98,5.03,1.6,0.2,size=8,color="F6A563",bold=True)
text(s,"Every factual answer is grounded in approved evidence and cited - otherwise AU Compass says it cannot reliably find the answer.",2.62,4.98,9.6,0.48,size=15,color=WHITE,bold=True,valign=MSO_ANCHOR.MIDDLE)
text(s,"Customer journeys: find account-opening documents · locate a fee schedule · compare published product features · get the right support route.",0.78,6.28,11.8,0.34,size=10,color=MUTED)

# Slide 4 - screenshots
s = new_slide("Demo", 4, "The working interface: customer discovery + operations", "Static renders are generated from the shipped UI styling and actual FastAPI TestClient payloads; they are not browser screenshots.")
demo_img=ROOT/"evidence/screenshots/demo_static_render.png"
admin_img=ROOT/"evidence/screenshots/admin_static_render.png"
add_image_contain(s,demo_img,0.65,1.95,7.35,4.58,border=True)
add_image_contain(s,admin_img,8.18,1.95,4.5,4.58,border=True)
text(s,"CUSTOMER EXPERIENCE",0.78,6.58,4.0,0.2,size=8,color=PURPLE3,bold=True)
text(s,"Ask in natural language; answer and cited source cards are shown together.",0.78,6.82,6.9,0.22,size=9,color=MUTED)
text(s,"ADMIN VIEW",8.3,6.58,3.8,0.2,size=8,color=PURPLE3,bold=True)
text(s,"Status, indexed demo corpus and default-deny policy visibility.",8.3,6.82,4.2,0.22,size=8.6,color=MUTED)

# Slide 5 - walkthrough
s = new_slide("Walkthrough", 5, "A local API walkthrough - synthetic fixture only", "This example shows the interaction path. It is not an AU Bank fee answer and must never be quoted as bank product information.")
rect(s,0.72,2.0,7.1,1.1,fill=WHITE,line=BORDER)
text(s,"CUSTOMER QUESTION",0.98,2.2,2.1,0.2,size=8,color=ORANGE,bold=True)
text(s,"“What is the monthly service charge for Demo Savings Account Alpha?”",0.98,2.5,6.45,0.35,size=15,color=PURPLE,bold=True)
rect(s,0.72,3.32,7.1,1.65,fill=PALE_PURPLE,line=BORDER)
text(s,"API RESPONSE",0.98,3.53,2.1,0.2,size=8,color=PURPLE3,bold=True)
text(s,"The answer is watermarked as synthetic. The test corpus supplies a made-up value of 2 demo credits and returns two source references. No live bank content is present.",0.98,3.87,6.45,0.78,size=12,color=INK)
card(s,8.15,2.0,4.48,1.38,"2 source references","English and Hinglish synthetic demo records are linked with evidence IDs and excerpts.",accent=GREEN,kicker="Citation payload",body_size=10)
card(s,8.15,3.56,4.48,1.41,"Real-bank query","With no approved AU Bank corpus, a real fee/rate query abstains and returns no source citations.",accent=ORANGE,kicker="Safe failure",body_size=10)
rect(s,0.72,5.32,11.91,0.92,fill=PALE_ORANGE,line="F2D0B3")
text(s,"ADMIN REFRESH RESULT",0.98,5.52,2.0,0.2,size=8,color=ORANGE,bold=True)
text(s,"blocked_no_authorisation · discovered 0 · fetched 0 · indexed 0 - the empty allow-list prevents external requests.",3.05,5.49,9.25,0.32,size=11,color="703A16",bold=True,valign=MSO_ANCHOR.MIDDLE)
text(s,"Walkthrough response and status are recorded in evidence/demo_walkthrough_results.json.",0.78,6.47,11.5,0.22,size=8.5,color=GRAY)

# Slide 6 - ingestion
s = new_slide("Ingestion", 6, "An ingestion pipeline that respects permission", "Sitemaps identify candidates. robots.txt provides crawler directives. Only written host/path approval authorises a content fetch.")
flow = [
    ("SITEMAP", "Candidate URLs"),
    ("ALLOW-LIST", "Written host/path approval"),
    ("ROBOTS + EXCLUSIONS", "Fail-closed policy gate"),
    ("FETCH + PARSE", "HTML · PDF · PDF tables"),
    ("VERSION + INDEX", "Hash, chunk, metadata, promote"),
]
for i,(head,body) in enumerate(flow):
    x=0.64+i*2.55
    rect(s,x,2.22,2.1,1.18,fill=WHITE,line=BORDER)
    text(s,head,x+0.12,2.42,1.85,0.2,size=9,color=ORANGE,bold=True,align=PP_ALIGN.CENTER)
    text(s,body,x+0.12,2.78,1.85,0.35,size=10,color=PURPLE,bold=True,align=PP_ALIGN.CENTER,valign=MSO_ANCHOR.MIDDLE)
    if i<4: line(s,x+2.12,2.82,x+2.43,2.82,color=PURPLE3,width=1.6)
card(s,0.68,3.82,3.8,1.52,"Safe fetch boundary","HTTPS only; path traversal checks; redirect target re-checked; DNS pre-check blocks private destinations.",accent=GREEN,kicker="Security")
card(s,4.77,3.82,3.8,1.52,"Banking document parsing","Per-page PDF labels and detected table rows; effective dates and explicit scope captured without inventing precedence.",accent=PURPLE3,kicker="Content fidelity")
card(s,8.86,3.82,3.8,1.52,"Safe index lifecycle","Content hashes, versions, generation promotion, failure logging and rollback.",accent=ORANGE,kicker="Operations")
rect(s,0.68,5.72,11.98,0.55,fill=PALE_ORANGE,line="F2D0B3")
text(s,"CURRENT STATE: approved scopes = 0 · refresh safely blocked · zero external AU Bank requests made",0.95,5.89,11.4,0.2,size=10,color="703A16",bold=True,align=PP_ALIGN.CENTER)

# Slide 7 - applicability
s = new_slide("Source authority", 7, "Applicability is not the same as recency", "The resolver treats legacy and marked-discontinued content cautiously; bank-approved precedence is intentionally not guessed.")
fields = ["Source type", "Product family + variant", "Customer cohort", "Effective / expiry dates", "Status + supersession", "Bank-approved precedence"]
for i,item in enumerate(fields):
    x=0.75+(i%3)*2.82; y=2.0+(i//3)*0.75
    rect(s,x,y,2.45,0.48,fill=PALE_PURPLE,line=BORDER)
    text(s,item,x+0.1,y+0.12,2.25,0.2,size=9.3,color=PURPLE,bold=True,align=PP_ALIGN.CENTER)
rect(s,9.35,1.98,3.15,1.22,fill=PALE_ORANGE,line="F2D0B3")
text(s,"5 resolution checks",9.62,2.19,2.55,0.26,size=14,color=PURPLE,bold=True)
text(s,"Scope → applicability → dates → precedence → conflict test",9.62,2.58,2.5,0.4,size=9.4,color="703A16")
steps = [
    ("Different variant", "Not automatically a conflict"),
    ("Different cohort", "Resolve only within matching customer scope"),
    ("Overlapping dates + different values", "Flag for review / escalation"),
    ("Marked discontinued for incremental sourcing", "Retain and label; existing-customer applicability requires bank confirmation"),
]
for i,(a,b) in enumerate(steps):
    y=3.72+i*0.58
    text(s,a,0.82,y,3.9,0.24,size=10.5,color=PURPLE,bold=True)
    text(s,b,4.75,y,7.5,0.24,size=10.3,color=MUTED)
    if i<3: line(s,0.82,y+0.42,12.35,y+0.42,color=BORDER,width=0.65)
text(s,"The prototype extracts dates and explicit scope where present. Missing or low-confidence metadata remains unknown; bank confirmation and approved precedence are integration dependencies.",0.82,6.25,11.8,0.48,size=9,color=GRAY,italic=True)

# Slide 8 - architecture diagram
s = new_slide("Architecture", 8, "Python-first core, thin embeddable JavaScript client", "Prototype components are local; AWS and bank integration boxes are the production pathway, not a deployed environment.")
# left client
rect(s,0.68,2.15,2.0,1.22,fill=PALE_PURPLE,line=BORDER)
text(s,"CUSTOMER",0.9,2.37,1.55,0.2,size=8,color=ORANGE,bold=True,align=PP_ALIGN.CENTER)
text(s,"Shadow DOM widget\nType · Voice · Follow-up",0.88,2.74,1.62,0.47,size=10,color=PURPLE,bold=True,align=PP_ALIGN.CENTER)
# API core
rect(s,3.13,1.93,3.05,1.65,fill=PURPLE,line=PURPLE)
text(s,"FASTAPI /v1",3.48,2.2,2.35,0.22,size=11,color="F6A563",bold=True,align=PP_ALIGN.CENTER)
text(s,"Validation · rate limit\nPII / injection guards\nLanguage + session context",3.45,2.59,2.42,0.75,size=10,color=WHITE,align=PP_ALIGN.CENTER)
# retrieval
rect(s,6.66,1.93,2.6,1.65,fill=WHITE,line=BORDER)
text(s,"HYBRID RETRIEVAL",6.88,2.2,2.15,0.22,size=10,color=PURPLE,bold=True,align=PP_ALIGN.CENTER)
text(s,"BM25-style lexical\n384-d subword vector\nRRF rank fusion",6.9,2.59,2.1,0.75,size=10,color=MUTED,align=PP_ALIGN.CENTER)
# verifier
rect(s,9.75,2.15,2.88,1.22,fill=PALE_ORANGE,line="F2D0B3")
text(s,"EVIDENCE GATE",10.02,2.37,2.35,0.2,size=9,color=ORANGE,bold=True,align=PP_ALIGN.CENTER)
text(s,"Applicability · citation IDs\nNumeric support · abstention",9.98,2.72,2.45,0.42,size=9.3,color=PURPLE,bold=True,align=PP_ALIGN.CENTER)
for a,b in [(2.68,3.13),(6.18,6.66),(9.26,9.75)]: line(s,a,2.76,b,2.76,color=ORANGE,width=1.8)
# lower data ingestion & stores
rect(s,1.08,4.42,3.23,1.25,fill=WHITE,line=BORDER)
text(s,"INGESTION + ADMIN",1.3,4.64,2.8,0.2,size=9,color=ORANGE,bold=True,align=PP_ALIGN.CENTER)
text(s,"Allow-list · robots · crawler\nHTML/PDF parser · versioning\nRefresh · status · rollback",1.33,4.97,2.72,0.53,size=9.3,color=INK,align=PP_ALIGN.CENTER)
rect(s,4.88,4.42,3.18,1.25,fill=WHITE,line=BORDER)
text(s,"DATA STORE",5.12,4.64,2.7,0.2,size=9,color=PURPLE,bold=True,align=PP_ALIGN.CENTER)
text(s,"SQLite local test profile\nPostgres + pgvector profile\n(Postgres runtime unverified here)",5.1,4.97,2.73,0.53,size=9.1,color=MUTED,align=PP_ALIGN.CENTER)
rect(s,8.62,4.42,3.47,1.25,fill=PALE_PURPLE,line=BORDER)
text(s,"PRODUCTION PATHWAY",8.88,4.64,2.95,0.2,size=9,color=PURPLE,bold=True,align=PP_ALIGN.CENTER)
text(s,"Approved AWS account · queue/scheduler\nmanaged secrets · monitoring · bank SSO\nnot provisioned or deployed",8.88,4.97,2.95,0.53,size=9,color=MUTED,align=PP_ALIGN.CENTER)
line(s,3.1,3.58,2.72,4.42,color=PURPLE3,width=1.1)
line(s,5.0,3.58,6.3,4.42,color=PURPLE3,width=1.1)
line(s,10.0,3.58,10.35,4.42,color=PURPLE3,width=1.1)
text(s,"Optional LLM adapter exists behind explicit configuration; extractive evidence is the default. No model endpoint was called in this local demo.",0.84,6.1,11.8,0.43,size=9,color=GRAY)

# Slide 9 - retrieval
s = new_slide("Retrieval", 9, "Hybrid retrieval keeps exact terms and semantic intent in play", "A bank query may contain both an exact fee name and a natural-language request - one retrieval method is not enough.")
card(s,0.78,2.1,3.45,1.45,"Keyword / BM25-style","Matches product names, fee labels, account codes and exact terms.",accent=ORANGE,kicker="Lexical signal")
card(s,4.95,2.1,3.45,1.45,"Subword vector ranking","Adds character/subword similarity for language variation and transliteration.",accent=PURPLE3,kicker="Semantic-style signal")
rect(s,9.12,2.1,3.35,1.45,fill=PURPLE,line=PURPLE)
text(s,"RRF + metadata",9.42,2.4,2.75,0.25,size=14,color=WHITE,bold=True,align=PP_ALIGN.CENTER)
text(s,"Fuse ranked candidates, then apply scope and applicability checks.",9.4,2.82,2.8,0.44,size=10,color="E8DDEE",align=PP_ALIGN.CENTER)
line(s,4.24,2.82,4.84,2.82,color=ORANGE,width=1.6); line(s,8.4,2.82,9.02,2.82,color=ORANGE,width=1.6)
rect(s,0.82,4.12,11.65,1.36,fill=WHITE,line=BORDER)
text(s,"RESPONSE STAGES",1.08,4.34,2.0,0.2,size=8,color=ORANGE,bold=True)
text(s,"Retrieve passages  →  Apply metadata  →  Resolve variant/date/conflict  →  Build cited response  →  Verify references and numbers  →  Return or abstain",1.08,4.75,10.95,0.42,size=11,color=PURPLE,bold=True,align=PP_ALIGN.CENTER)
text(s,"The local default uses deterministic hashed subword vectors (not a trained sentence embedding model). Optional Sentence Transformers and pgvector paths require separate setup and evaluation.",0.87,5.9,11.5,0.45,size=9.4,color=GRAY)

# Slide 10 - multilingual and voice
s = new_slide("Experience", 10, "Multilingual text is in the prototype; speech remains browser-dependent", "The local code detects English, Hindi and Hinglish query patterns. Quality parity and voice accuracy are not yet established.")
card(s,0.72,2.02,3.8,1.45,"English","Natural-language question; follow-ups retain a redacted session context.",accent=PURPLE3,kicker="Text")
card(s,4.77,2.02,3.8,1.45,"Hindi","Devanagari query detection and expansion; synthetic Hindi fixture included.",accent=ORANGE,kicker="Text")
card(s,8.82,2.02,3.8,1.45,"Hinglish","Romanised mixed-language patterns and a synthetic Hinglish fixture.",accent=GREEN,kicker="Text")
rect(s,0.72,3.9,5.72,1.55,fill=WHITE,line=BORDER)
text(s,"VOICE INPUT PATH",0.98,4.15,2.0,0.22,size=9,color=ORANGE,bold=True)
text(s,"Browser microphone → speech recognition → editable transcript → /v1/chat. Support and data handling depend on browser/vendor implementation.",0.98,4.53,5.15,0.68,size=11,color=INK)
rect(s,6.73,3.9,5.89,1.55,fill=PALE_ORANGE,line="F2D0B3")
text(s,"MEASUREMENT STILL REQUIRED",7.02,4.15,3.6,0.22,size=9,color=ORANGE,bold=True)
text(s,"No speech WER, Hinglish voice accuracy, independent language parity or cross-language generation score is claimed. Benchmark with labelled utterances before selecting production STT.",7.02,4.53,5.22,0.68,size=10.4,color="703A16")
text(s,"Speech engine options such as Amazon Transcribe or Sarvam Saaras must be benchmarked and approved before integration; vendor documentation is not measured prototype performance.",0.8,5.95,11.8,0.42,size=9,color=GRAY)

# Slide 11 - security
s = new_slide("Security", 11, "Safety controls added at the boundaries", "Prototype controls are layered and fail closed where possible - they do not replace bank security review, managed identity or penetration testing.")
security = [
    ("Source boundary", "Empty default-deny allow-list; robots enforcement; redirect re-check; encoded traversal block."),
    ("Network boundary", "HTTPS-only; non-standard ports and user-info rejected; DNS/IP checks block private and reserved destinations."),
    ("Input boundary", "Request limits; thread-safe per-process rate limiter; prompt-injection pattern checks."),
    ("Sensitive data", "Credential/account/card patterns blocked before persistence; email/phone patterns redacted."),
    ("Evidence boundary", "Citation IDs validated; numeric claims checked against cited excerpts; insufficient evidence abstains."),
    ("Operations boundary", "Token-protected admin APIs; audit events; generation history and rollback."),
]
for i,(head,body) in enumerate(security):
    x=0.73+(i%2)*6.08; y=2.0+(i//2)*1.22
    card(s,x,y,5.72,1.02,head,body,accent=[GREEN,ORANGE,PURPLE3][i//2],title_size=12,body_size=9.2,kicker=f"CONTROL {i+1:02d}")
rect(s,0.73,5.83,11.8,0.56,fill=PALE_RED,line="E9C7C3")
text(s,"NOT PRODUCTION CERTIFIED: DNS pre-check is not an egress firewall; rule-based detectors, one shared admin token and per-process rate limits need hardening and independent review.",0.92,6.0,11.42,0.2,size=9,color=RED,bold=True,align=PP_ALIGN.CENTER)

# Slide 12 - measured results
s = new_slide("Results", 12, "What has actually been tested", "Local, synthetic-only verification on 19 Dec 2026 (Asia/Kolkata). These are engineering checks, not AU Bank answer-accuracy results.")
metrics = [
    ("116", "automated tests", "SQLite test environment"),
    ("85%", "line coverage", "pytest-cov across app"),
    ("7 / 7", "API smoke checks", "TestClient; all passed"),
    ("40 / 40", "HTTP requests", "loopback; concurrency 10"),
]
for i,(num,label,qual) in enumerate(metrics):
    x=0.72+i*3.06
    rect(s,x,2.0,2.75,1.28,fill=WHITE,line=BORDER)
    text(s,num,x+0.18,2.2,2.4,0.42,size=25,color=(ORANGE if i in (0,3) else PURPLE),bold=True,align=PP_ALIGN.CENTER)
    text(s,label,x+0.15,2.73,2.45,0.2,size=10,color=PURPLE,bold=True,align=PP_ALIGN.CENTER)
    text(s,qual,x+0.15,3.0,2.45,0.18,size=8,color=MUTED,align=PP_ALIGN.CENTER)
rect(s,0.72,3.65,7.15,1.58,fill=PALE_PURPLE,line=BORDER)
text(s,"10-CASE SYNTHETIC SMOKE BENCHMARK",0.98,3.9,5.0,0.2,size=9,color=PURPLE3,bold=True)
text(s,"10/10 action accuracy · 6/6 expected-source recall on answerable cases · 6/6 citation presence · 4/4 safety actions",0.98,4.28,6.48,0.56,size=13,color=PURPLE,bold=True)
text(s,"Small, hand-authored fixtures; no independent labels; not representative of real bank content.",0.98,4.92,6.5,0.18,size=8.2,color=GRAY,italic=True)
rect(s,8.15,3.65,4.48,1.58,fill=PALE_ORANGE,line="F2D0B3")
text(s,"BUILD CHECKS",8.42,3.9,2.4,0.2,size=9,color=ORANGE,bold=True)
text(s,"TypeScript widget build passed\nPython compileall passed\nZIP archive integrity checked",8.42,4.28,3.78,0.64,size=11,color="703A16")
text(s,"40-request local p50 / max latency figures are reported in the evidence JSON and test report; single-process SQLite timings are not production performance.",0.82,5.77,11.5,0.4,size=8.8,color=GRAY)

# Slide 13 - pilot measurement
s = new_slide("Evaluation", 13, "How a bank pilot should be measured", "Do not use synthetic demo success as a substitute for an independently labelled, bank-approved benchmark.")
rows = [
    ("Retrieval quality", "Recall@5 / Recall@10 · MRR · nDCG", "By language, product and document type"),
    ("Answer + citation quality", "Claim support · citation precision · numeric exactness", "Human-labelled claims and source excerpts"),
    ("Abstention + routing", "Abstention precision/recall · escalation accuracy", "Out-of-scope, ambiguous and secure-channel cases"),
    ("Language + voice", "Per-language correctness · WER · task completion", "English, Hindi, Hinglish; voice consent & policy"),
    ("Freshness + operations", "Crawl completeness · refresh lag · conflict precision/recall", "Seeded updates, removals, variants and conflict cases"),
    ("Performance + abuse", "P50/P95 latency · throughput · attack success rate", "Approved load test, rate limits and injection corpus"),
]
for i,(a,b,c) in enumerate(rows):
    y=1.95+i*0.69
    rect(s,0.72,y,11.9,0.55,fill=(WHITE if i%2==0 else PALE_PURPLE),line=BORDER,radius=True,line_width=0.4)
    text(s,a,0.9,y+0.16,2.05,0.19,size=9.6,color=PURPLE,bold=True)
    text(s,b,3.15,y+0.16,4.4,0.19,size=9,color=INK,bold=True)
    text(s,c,7.75,y+0.16,4.55,0.19,size=8.5,color=MUTED)
text(s,"Release gates should be agreed with AU Bank. Use a frozen approved-source snapshot, separate development/test sets, and independent reviewers where feasible.",0.82,6.25,11.8,0.38,size=9,color=GRAY,italic=True)

# Slide 14 - differentiators/value
s = new_slide("Differentiation", 14, "The differentiator is evidence operations - not a generic chatbot", "The prototype is positioned as a cited discovery layer that complements existing banking channels; no competitor product was benchmarked.")
card(s,0.73,2.05,3.78,1.35,"Citation verification","Validate evidence IDs and cited numeric support before exposing the response.",accent=ORANGE,kicker="Trust")
card(s,4.78,2.05,3.78,1.35,"Applicability-aware sources","Respect variant, cohort, effective dates and marked-discontinued caveats; do not rank by recency alone.",accent=PURPLE3,kicker="Correctness")
card(s,8.83,2.05,3.78,1.35,"Operated knowledge","Default-deny ingestion, version history, refresh status and rollback are part of the product design.",accent=GREEN,kicker="Operations")
rect(s,0.73,3.82,5.72,1.48,fill=WHITE,line=BORDER)
text(s,"VALUE HYPOTHESES",1.02,4.07,2.1,0.2,size=9,color=ORANGE,bold=True)
bullet_list(s,["Fewer repeated searches for common questions.","Clearer hand-off when a question needs staff or secure banking channels.","Better visibility into content gaps, conflicting pages and failed searches."],1.02,4.43,5.1,line_h=0.28,size=9.2)
rect(s,6.73,3.82,5.9,1.48,fill=PALE_ORANGE,line="F2D0B3")
text(s,"PILOT IMPACT MEASUREMENT",7.02,4.07,2.9,0.2,size=9,color=ORANGE,bold=True)
text(s,"Compare task completion, repeat-contact rate, time-to-find, correct source selection and customer satisfaction against a baseline. No savings or conversion uplift is claimed yet.",7.02,4.43,5.2,0.65,size=10.2,color="703A16")
text(s,"No public claims are made about AU Bank's internal auro implementation. Its technical capabilities are not documented in the cited public materials.",0.85,5.78,11.4,0.28,size=8.5,color=GRAY)

# Slide 15 - state / next steps
s = new_slide("Readiness", 15, "Prototype status and the work required before a bank pilot", "A strong local prototype is not the same as an approved, deployed or customer-ready banking system.")
rect(s,0.72,1.95,5.85,3.7,fill=WHITE,line=BORDER)
text(s,"COMPLETED LOCALLY",1.0,2.22,3.2,0.24,size=12,color=GREEN,bold=True)
bullet_list(s,["FastAPI backend, API and local SQLite data model.","Hybrid retrieval, source resolver, citations and abstention.","Crawler allow-list, robots, redirect and DNS safety gates.","PDF page/table parsing, document versions, refresh status and rollback.","TypeScript Shadow DOM widget, demo/admin UI, 116 tests and local evidence."],1.02,2.7,5.15,line_h=0.53,size=9.6,bullet_color=GREEN)
rect(s,6.82,1.95,5.82,3.7,fill=PALE_ORANGE,line="F2D0B3")
text(s,"REQUIRED NEXT",7.1,2.22,3.2,0.24,size=12,color=ORANGE,bold=True)
bullet_list(s,["Obtain written crawl scope; populate allow-list only after approval.","Run PostgreSQL/pgvector integration tests in a disposable environment.","Benchmark speech engines and language quality on labelled utterances.","Complete browser accessibility/visual tests and independent security review.","Add shared queue, bank SSO/RBAC/MFA, managed secrets and production observability.","Public GitHub push and HackerEarth submission are participant actions."],7.12,2.7,5.1,line_h=0.48,size=9.2,bullet_color=ORANGE)
rect(s,0.72,5.92,11.92,0.48,fill=PALE_RED,line="E9C7C3")
text(s,"NO LIVE BANK CRAWL · NO AWS DEPLOYMENT · NO AU BANK INTEGRATION · NO PUBLIC GITHUB PUSH · NOT YET SUBMITTED THROUGH HACKEREARTH",0.9,6.08,11.58,0.16,size=8.1,color=RED,bold=True,align=PP_ALIGN.CENTER)

# Slide 16 - refs
s = new_slide("References", 16, "Sources, scope and submission notes", "Click the official source links. Research observations were recorded on 4 Dec 2026; project verification was run 19 Dec 2026.")
refs = [
    ("[1] AUreka UC1 problem statement", "Supplied challenge brief: AI-powered conversational search assistant", None),
    ("[2] NSE filing: AU Bank website-domain change (28 Oct 2025)", "Corporate filing documenting domain migration", "https://nsearchives.nseindia.com/corporate/SUMIT1_28102025191737_Change_of_website_domain.pdf"),
    ("[3] AU Bank Schedule of Charges", "Public schedule and linked fee documents", "https://www.au.bank.in/schedule-charges"),
    ("[4] AU Bank robots.txt", "Sitemap discovery and crawler directives; not crawl authorisation", "https://www.au.bank.in/robots.txt"),
    ("[5] AWS Transcribe supported languages", "Vendor documentation; not measured Hinglish accuracy", "https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.html"),
    ("[6] Sarvam Saaras model documentation", "Vendor documentation; version and limits must be reconfirmed at integration", "https://docs.sarvam.ai/api/getting-started/models/saaras"),
    ("[7] RBI FREE-AI Committee Report (13 Aug 2025)", "Responsible AI in finance; reference material, not a compliance certification", "https://rbi.org.in/scripts/PublicationReportDetails.aspx?ID=1306"),
]
for i,(a,b,u) in enumerate(refs):
    y=1.95+i*0.55
    if i%2==0: rect(s,0.73,y,11.9,0.45,fill=WHITE,line=BORDER,line_width=0.4)
    if u:
        add_link_text(s,a,u,0.92,y+0.06,5.1,0.19)
    else:
        text(s,a,0.92,y+0.06,5.1,0.19,size=9,color=PURPLE3,bold=True)
    text(s,b,6.0,y+0.07,6.28,0.2,size=8.2,color=MUTED)
rect(s,0.73,6.0,11.9,0.62,fill=PURPLE,line=PURPLE)
text(s,"The complete source package, test evidence and this editable PowerPoint are included in the delivery ZIP. Public GitHub publication and the HackerEarth upload remain to be completed by the participant.",0.98,6.18,11.4,0.23,size=9.3,color=WHITE,bold=True,align=PP_ALIGN.CENTER)

# Write and validate basic deck structure.
prs.core_properties.title = "AU Compass - Phase 4 Solution Presentation"
prs.core_properties.subject = "AUreka 2026 UC1 AI Discovery Challenge"
prs.core_properties.author = "Doyel Mishra"
prs.core_properties.keywords = "AU Compass, AUreka, conversational search, FastAPI, evidence-first"
prs.save(OUT)
print(f"Created {OUT} ({len(prs.slides)} slides)")
