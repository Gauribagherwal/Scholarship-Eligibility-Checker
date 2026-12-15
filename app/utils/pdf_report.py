
# app/utils/pdf_report.py
# Builds the PDF eligibility report with ReportLab.

from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
)

from app.eligibility.engine import inr

# ---------- Colours ----------
BRAND_DARK = colors.HexColor("#1e3a8a")
BRAND_MAIN = colors.HexColor("#2563eb")
GREEN = colors.HexColor("#16a34a")
RED = colors.HexColor("#dc2626")
GREY_LIGHT = colors.HexColor("#f3f4f6")
GREY_LINE = colors.HexColor("#d1d5db")
AMBER_BG = colors.HexColor("#fef3c7")
AMBER_LINE = colors.HexColor("#f59e0b")

PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN = 18 * mm
CONTENT_WIDTH = PAGE_WIDTH - 2 * MARGIN

# ---------- Text styles ----------
S_TITLE = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=20,
                         textColor=colors.white, leading=24)
S_SUBTITLE = ParagraphStyle("subtitle", fontName="Helvetica", fontSize=10,
                            textColor=colors.white, leading=14)
S_H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=13,
                      textColor=BRAND_DARK, spaceBefore=10, spaceAfter=6)
S_BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=9.5, leading=13)
S_SMALL = ParagraphStyle("small", fontName="Helvetica", fontSize=8.5,
                         leading=11, textColor=colors.HexColor("#4b5563"))
S_LABEL = ParagraphStyle("label", fontName="Helvetica", fontSize=8.5,
                         leading=11, textColor=colors.HexColor("#6b7280"))
S_VALUE = ParagraphStyle("value", fontName="Helvetica-Bold", fontSize=9.5, leading=12)
S_CARD_TITLE = ParagraphStyle("cardtitle", fontName="Helvetica-Bold",
                              fontSize=11, leading=14)
S_STATUS = ParagraphStyle("status", fontName="Helvetica-Bold", fontSize=9.5,
                          alignment=2, leading=14)
S_NUMBER = ParagraphStyle("number", fontName="Helvetica-Bold", fontSize=16,
                          alignment=1, leading=20)
S_NUMBER_LABEL = ParagraphStyle("numlabel", fontName="Helvetica", fontSize=8,
                                alignment=1, leading=10,
                                textColor=colors.HexColor("#6b7280"))


def pdf_text(value):
    """Make text safe for ReportLab."""
    text = "" if value is None else str(value)
    text = text.replace("₹", "Rs. ")
    return escape(text)


def rs(value):
    """Format money for the PDF."""
    return pdf_text(inr(value))


def P(text, style=S_BODY):
    """Shortcut: a safe paragraph."""
    return Paragraph(pdf_text(text), style)


# ---------------------------------------------------------------
# Page footer
# ---------------------------------------------------------------
def _footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(GREY_LINE)
    canvas.line(MARGIN, 16 * mm, PAGE_WIDTH - MARGIN, 16 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(colors.HexColor("#6b7280"))
    canvas.drawString(
        MARGIN, 11 * mm,
        "ScholarCheck - BCA Minor Project. Scholarship data is SAMPLE data. "
        "Confirm all details on the official website.")
    canvas.drawRightString(PAGE_WIDTH - MARGIN, 11 * mm, f"Page {doc.page}")
    canvas.restoreState()


# ---------------------------------------------------------------
# Building blocks
# ---------------------------------------------------------------
def _header_banner(generated_on):
    cell = [
        Paragraph("Scholarship Eligibility Report", S_TITLE),
        Paragraph(f"Generated on {generated_on}", S_SUBTITLE),
    ]
    table = Table([[cell]], colWidths=[CONTENT_WIDTH])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BRAND_DARK),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (-1, -1), 14),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
    ]))
    return table


def _profile_table(user, profile):
    try:
        dob = datetime.strptime(profile["date_of_birth"], "%Y-%m-%d").strftime("%d %b %Y")
    except (ValueError, TypeError):
        dob = profile["date_of_birth"]

    pairs = [
        ("Name", user["full_name"], "Email", user["email"]),
        ("Date of birth", dob, "Gender", profile.get("gender") or "Not given"),
        ("State", profile["state"], "Category", profile["category"]),
        ("Annual family income", inr(profile["annual_family_income"]),
         "Latest marks", f"{float(profile['marks_percentage']):g} %"),
        ("Course", profile["course_name"], "Course level", profile["course_level"]),
        ("College", profile["college_name"], "University",
         profile.get("university_name") or "Not given"),
    ]
    rows = [[P(a, S_LABEL), P(b, S_VALUE), P(c, S_LABEL), P(d, S_VALUE)]
            for a, b, c, d in pairs]

    table = Table(rows, colWidths=[32 * mm, 55 * mm, 28 * mm, CONTENT_WIDTH - 115 * mm])
    table.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.6, GREY_LINE),
        ("LINEBELOW", (0, 0), (-1, -2), 0.3, GREY_LINE),
        ("BACKGROUND", (0, 0), (-1, -1), GREY_LIGHT),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return table


def _summary_table(total, eligible, not_eligible, potential):
    items = [
        (str(total), "Scholarships checked", colors.black),
        (str(eligible), "Eligible", GREEN),
        (str(not_eligible), "Not eligible", RED),
        (rs(potential), "Per year, eligible and still open", BRAND_MAIN),
    ]
    cells = []
    for number, label, color in items:
        style = ParagraphStyle("n", parent=S_NUMBER, textColor=color)
        cells.append([Paragraph(number, style), Paragraph(pdf_text(label), S_NUMBER_LABEL)])

    width = CONTENT_WIDTH / 4
    table = Table([[c for c in cells]], colWidths=[width] * 4)
    table.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.6, GREY_LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, GREY_LINE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return table


def _disclaimer_box():
    text = ("<b>Important:</b> The scholarships in this project are <b>SAMPLE DATA for "
            "testing</b>. They are not verified government information. This report only "
            "shows how the eligibility engine works. Always confirm eligibility, amount, "
            "deadline and required documents on the official scholarship website before "
            "applying.")
    table = Table([[Paragraph(text, S_BODY)]], colWidths=[CONTENT_WIDTH])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AMBER_BG),
        ("BOX", (0, 0), (-1, -1), 0.8, AMBER_LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return table


def _scholarship_block(item):
    """One scholarship: title, status, amount, deadline and every rule."""
    result = item["result"]
    eligible = result["eligible"]
    color = GREEN if eligible else RED
    status_hex = "#16a34a" if eligible else "#dc2626"
    status_text = "ELIGIBLE" if eligible else "NOT ELIGIBLE"

    title_row = Table(
        [[P(item["name"], S_CARD_TITLE),
          Paragraph(f'<font color="{status_hex}">{status_text}</font>', S_STATUS)]],
        colWidths=[CONTENT_WIDTH - 40 * mm, 34 * mm],
    )
    title_row.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))

    if item.get("amount"):
        amount = f"{inr(item['amount'])} per year"
    else:
        amount = item.get("amount_note") or "Amount not given"

    sample = " | SAMPLE DATA" if item.get("is_sample_data") else ""
    meta = P(f"{item['provider']}{sample}", S_SMALL)
    facts = P(f"Amount: {amount}    Deadline: {item['dl']['display']} ({item['dl']['label']})",
              S_SMALL)

    check_rows = []
    for check in result["checks"]:
        if check["ok"]:
            mark = '<font color="#16a34a"><b>PASS</b></font>'
        else:
            mark = '<font color="#dc2626"><b>FAIL</b></font>'
        check_rows.append([
            Paragraph(mark, S_BODY),
            P(f"{check['rule']}: {check['text']}", S_BODY),
        ])

    checks_table = Table(check_rows, colWidths=[12 * mm, CONTENT_WIDTH - 12 * mm - 20])
    checks_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))

    rows = [[title_row], [meta], [facts]]
    if eligible and item["dl"]["expired"]:
        rows.append([P("You meet the rules, but the deadline has already passed.", S_SMALL)])
    rows.append([checks_table])

    card = Table(rows, colWidths=[CONTENT_WIDTH])
    card.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.6, GREY_LINE),
        ("LINEBEFORE", (0, 0), (0, -1), 4, color),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (0, 0), 8),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
    ]))
    return KeepTogether([card, Spacer(1, 8)])


# ---------------------------------------------------------------
# MAIN FUNCTION
# ---------------------------------------------------------------
def build_eligibility_report(user, profile, results):
    """
    user    : dict-like with full_name and email
    profile : dict with the student's profile
    results : list of scholarship dicts, each with a "result" and a "dl" key
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=MARGIN, bottomMargin=22 * mm,
        title="Scholarship Eligibility Report",
        author="ScholarCheck",
    )

    def sort_key(r):
        failed = sum(1 for c in r["result"]["checks"] if not c["ok"])
        return (failed, r["name"].lower())

    eligible = sorted([r for r in results if r["result"]["eligible"]], key=sort_key)
    not_eligible = sorted([r for r in results if not r["result"]["eligible"]], key=sort_key)
    potential = sum(r["amount"] for r in eligible
                    if r.get("amount") and not r["dl"]["expired"])

    generated_on = datetime.now().strftime("%d %B %Y, %I:%M %p")

    story = [
        _header_banner(generated_on),
        Spacer(1, 10),
        Paragraph("Student Profile", S_H2),
        _profile_table(user, profile),
        Paragraph("Summary", S_H2),
        _summary_table(len(results), len(eligible), len(not_eligible), potential),
        Spacer(1, 10),
        _disclaimer_box(),
        Paragraph(f"Eligible Scholarships ({len(eligible)})", S_H2),
    ]

    if eligible:
        story.extend(_scholarship_block(r) for r in eligible)
    else:
        story.append(P("You are not eligible for any scholarship in the current data.", S_BODY))

    story.append(Paragraph(f"Not Eligible Scholarships ({len(not_eligible)})", S_H2))
    if not_eligible:
        story.extend(_scholarship_block(r) for r in not_eligible)
    else:
        story.append(P("There are no scholarships that you are not eligible for.", S_BODY))

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    buffer.seek(0)
    return buffer
