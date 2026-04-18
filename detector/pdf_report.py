from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_CENTER
import io
from datetime import datetime

def generate_pdf(report, code):

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    # COLORS (UNCHANGED)
    PURPLE = colors.HexColor("#7c3aed")
    ERROR_RED = colors.HexColor("#ef4444")
    WARN_YELLOW = colors.HexColor("#fbbf24")
    SUCCESS = colors.HexColor("#10b981")
    GRAY = colors.HexColor("#6b7280")
    LIGHT_PURPLE = colors.HexColor("#f5f3ff")
    WHITE = colors.white

    styles = getSampleStyleSheet()

    # STYLES
    section_style = ParagraphStyle(
        "section",
        fontSize=14,
        fontName="Helvetica-Bold",
        textColor=PURPLE,
        spaceAfter=10,
        spaceBefore=18
    )

    bug_msg_style = ParagraphStyle(
        "bug_msg",
        fontSize=10,
        fontName="Helvetica",
        textColor=GRAY,
        spaceAfter=3,
        leftIndent=10
    )

    suggestion_style = ParagraphStyle(
        "suggestion",
        fontSize=10,
        fontName="Helvetica-Oblique",
        textColor=PURPLE,
        spaceAfter=10,
        leftIndent=10
    )

    code_style = ParagraphStyle(
        "code",
        fontSize=8,
        fontName="Courier",
        textColor=colors.HexColor("#374151"),
        spaceAfter=3,
        leading=12
    )

    footer_style = ParagraphStyle(
        "footer",
        fontSize=9,
        fontName="Helvetica",
        textColor=GRAY,
        alignment=TA_CENTER
    )

    content = []

    # =========================
    # ✅ HEADER (FINAL FIX)
    # =========================
    content.append(Spacer(1, 1.5*cm))

    content.append(Paragraph("BugDetect AI", ParagraphStyle(
        "title_fixed",
        fontSize=30,
        fontName="Helvetica-Bold",
        textColor=PURPLE,
        alignment=TA_CENTER,
        leading=36
    )))

    content.append(Spacer(1, 0.3*cm))

    content.append(Paragraph("Python Code Analysis Report", ParagraphStyle(
        "subtitle_fixed",
        fontSize=12,
        fontName="Helvetica",
        textColor=GRAY,
        alignment=TA_CENTER,
        leading=16
    )))

    content.append(Spacer(1, 0.15*cm))

    content.append(Paragraph(
        f"Generated on {datetime.now().strftime('%d %B %Y at %I:%M %p')}",
        ParagraphStyle(
            "date_fixed",
            fontSize=11,
            fontName="Helvetica",
            textColor=GRAY,
            alignment=TA_CENTER,
            leading=14
        )
    ))

    content.append(Spacer(1, 1*cm))
    content.append(HRFlowable(width="80%", thickness=2, color=PURPLE))
    content.append(Spacer(1, 1*cm))

    # =========================
    # SCORE
    # =========================
    grade_color = (
        SUCCESS if report["score"] >= 90 else
        WARN_YELLOW if report["score"] >= 70 else
        colors.HexColor("#f97316") if report["score"] >= 50 else
        ERROR_RED
    )

    score_data = [
        ["Code Quality Score", "Total Bugs", "Errors", "Warnings"],
        [
            str(report["score"]) + " / 100",
            str(report["total"]),
            str(report["errors"]),
            str(report["warnings"])
        ]
    ]

    score_table = Table(score_data, colWidths=[5*cm, 3.5*cm, 3.5*cm, 3.5*cm])

    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), PURPLE),
        ("TEXTCOLOR", (0,0), (-1,0), WHITE),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),

        ("BACKGROUND", (0,1), (-1,1), LIGHT_PURPLE),
        ("TEXTCOLOR", (0,1), (0,1), grade_color),
        ("TEXTCOLOR", (1,1), (-1,1), colors.HexColor("#1f2937")),
        ("FONTNAME", (0,1), (-1,1), "Helvetica-Bold"),
        ("FONTSIZE", (0,1), (-1,1), 16),

        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#e5e7eb")),
        ("TOPPADDING", (0,0), (-1,-1), 12),
        ("BOTTOMPADDING", (0,0), (-1,-1), 12),
    ]))

    content.append(Paragraph("Analysis Summary", section_style))
    content.append(score_table)

    # =========================
    # BUG REPORT
    # =========================
    if report["total"] == 0:
        content.append(Paragraph("Bug Report", section_style))
        content.append(Paragraph("No bugs found!", section_style))
    else:
        content.append(Paragraph(
            f"Bug Report ({report['total']} bugs found)",
            section_style
        ))

        for i, bug in enumerate(report["bugs"], 1):

            bug_color = ERROR_RED if bug["severity"] == "ERROR" else WARN_YELLOW

            bug_data = [[
                f"{i}. {bug['type']}",
                f"Line {bug['line']}",
                bug["severity"]
            ]]

            bug_table = Table(bug_data, colWidths=[8*cm, 3*cm, 3.5*cm])

            bug_table.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#f9fafb")),
                ("TEXTCOLOR", (2,0), (2,0), bug_color),
                ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
                ("ALIGN", (1,0), (-1,0), "CENTER"),
                ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#e5e7eb")),
            ]))

            content.append(bug_table)
            content.append(Paragraph(bug["message"], bug_msg_style))
            content.append(Paragraph(f"Fix: {bug['suggestion']}", suggestion_style))

    # =========================
    # CODE
    # =========================
    content.append(Spacer(1, 0.5*cm))
    content.append(HRFlowable(width="100%", thickness=0.5, color=GRAY))
    content.append(Paragraph("Submitted Code", section_style))

    for line in code.split("\n"):
        safe = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        content.append(Paragraph(safe or " ", code_style))

    # =========================
    # FOOTER
    # =========================
    content.append(Spacer(1, 0.8*cm))
    content.append(HRFlowable(width="100%", thickness=0.5, color=PURPLE))
    content.append(Spacer(1, 0.3*cm))
    content.append(Paragraph(
        "Generated by BugDetect AI — Python Code Analyzer",
        footer_style
    ))

    doc.build(content)
    buffer.seek(0)
    return buffer