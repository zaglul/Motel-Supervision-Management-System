"""Report generation service using ReportLab."""
from datetime import date, datetime
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from app.config import REPORTS_DIR

BRAND_BLUE = colors.HexColor("#1a56db")
BRAND_DARK = colors.HexColor("#1e293b")
LIGHT_GRAY = colors.HexColor("#f1f5f9")


def _base_doc(filename: str) -> tuple[SimpleDocTemplate, list]:
    path = REPORTS_DIR / filename
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )
    return doc, []


def _header(story: list, title: str, subtitle: str = ""):
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("title", fontSize=18, textColor=BRAND_BLUE,
                                  spaceAfter=4, alignment=TA_CENTER, fontName="Helvetica-Bold")
    sub_style = ParagraphStyle("sub", fontSize=10, textColor=BRAND_DARK,
                                spaceAfter=2, alignment=TA_CENTER)
    story.append(Paragraph("AI Applicant – Motel Management System", title_style))
    story.append(Paragraph(title, ParagraphStyle("t2", fontSize=14, spaceAfter=4,
                                                   alignment=TA_CENTER, fontName="Helvetica-Bold")))
    if subtitle:
        story.append(Paragraph(subtitle, sub_style))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", sub_style))
    story.append(HRFlowable(width="100%", thickness=2, color=BRAND_BLUE, spaceAfter=12))


def generate_reservations_report(reservations: list, filename: str = None) -> Path:
    filename = filename or f"reservations_{date.today()}.pdf"
    doc, story = _base_doc(filename)
    _header(story, "Reservations Report")

    headers = ["Res #", "Guest", "Room", "Check-in", "Check-out", "Nights", "Status", "Total"]
    data = [headers]
    for r in reservations:
        data.append([
            r.reservation_number,
            r.guest.full_name if r.guest else "—",
            r.room.room_number if r.room else "—",
            str(r.check_in_date),
            str(r.check_out_date),
            str(r.nights),
            r.status.replace("_", " ").title(),
            f"${float(r.total_amount):,.2f}",
        ])

    table = Table(data, repeatRows=1)
    table.setStyle(_base_table_style())
    story.append(table)
    doc.build(story)
    return REPORTS_DIR / filename


def generate_revenue_report(payments: list, filename: str = None) -> Path:
    filename = filename or f"revenue_{date.today()}.pdf"
    doc, story = _base_doc(filename)
    _header(story, "Revenue & Payments Report")

    total = sum(float(p.amount) for p in payments if p.payment_type != "refund")
    story.append(Paragraph(f"Total Revenue: ${total:,.2f}", ParagraphStyle(
        "total", fontSize=13, fontName="Helvetica-Bold", textColor=BRAND_BLUE, spaceAfter=10)))

    headers = ["Date", "Reservation", "Method", "Type", "Status", "Amount"]
    data = [headers]
    for p in payments:
        data.append([
            p.paid_at.strftime("%Y-%m-%d") if p.paid_at else "—",
            p.reservation.reservation_number if p.reservation else "—",
            p.payment_method.title(),
            p.payment_type.title(),
            p.status.title(),
            f"${float(p.amount):,.2f}",
        ])

    table = Table(data, repeatRows=1)
    table.setStyle(_base_table_style())
    story.append(table)
    doc.build(story)
    return REPORTS_DIR / filename


def generate_shortlist_report(candidates: list, position: str = "", filename: str = None) -> Path:
    filename = filename or f"shortlist_{date.today()}.pdf"
    doc, story = _base_doc(filename)
    _header(story, "Candidate Shortlist Report", f"Position: {position}" if position else "")

    styles = getSampleStyleSheet()
    body = ParagraphStyle("body", fontSize=9, spaceAfter=3)

    for idx, c in enumerate(candidates, 1):
        story.append(Paragraph(
            f"<b>{idx}. {c.full_name}</b> — Score: {c.ai_score:.1f}/100",
            ParagraphStyle("cname", fontSize=11, fontName="Helvetica-Bold",
                           textColor=BRAND_BLUE, spaceAfter=2)
        ))
        story.append(Paragraph(f"Position: {c.position_applied} | Email: {c.email} | Phone: {c.phone}", body))
        story.append(Paragraph(f"Skills: {c.skills}", body))
        story.append(Paragraph(f"Experience: {c.experience_years} years | Education: {c.education}", body))
        if c.ai_summary:
            story.append(Paragraph(f"<i>AI Summary: {c.ai_summary}</i>", body))
        story.append(Spacer(1, 6))
        story.append(HRFlowable(width="100%", thickness=0.5, color=LIGHT_GRAY))
        story.append(Spacer(1, 6))

    doc.build(story)
    return REPORTS_DIR / filename


def generate_maintenance_report(tasks: list, filename: str = None) -> Path:
    filename = filename or f"maintenance_{date.today()}.pdf"
    doc, story = _base_doc(filename)
    _header(story, "Maintenance Tasks Report")

    headers = ["Equipment", "Location", "Priority", "Status", "Assigned To", "Scheduled", "Cost"]
    data = [headers]
    for t in tasks:
        data.append([
            t.equipment_name[:30],
            t.equipment_location[:20],
            t.priority.title(),
            t.status.replace("_", " ").title(),
            t.staff.full_name if t.staff else "Unassigned",
            str(t.scheduled_date) if t.scheduled_date else "—",
            f"${float(t.cost):,.2f}",
        ])

    table = Table(data, repeatRows=1)
    table.setStyle(_base_table_style())
    story.append(table)
    doc.build(story)
    return REPORTS_DIR / filename


def _base_table_style() -> TableStyle:
    return TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BRAND_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ])
