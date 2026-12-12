import io
from typing import Dict, Any, List
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_pdf_report(analysis_data: Dict[str, Any]) -> io.BytesIO:
    """
    Generates an academic-grade, publication-quality PDF report using ReportLab.
    Includes health score, metrics breakdown, prioritized findings, ML risk,
    SHAP explainability, failure paths, and engineering recommendations.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=24,
        leading=28,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#64748b"),
        spaceAfter=15
    )

    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Heading2'],
        fontSize=15,
        leading=18,
        textColor=colors.HexColor("#1e293b"),
        spaceBefore=14,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#334155")
    )

    bold_body = ParagraphStyle(
        'BoldBody',
        parent=styles['Normal'],
        fontSize=9,
        leading=12,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor("#1e293b")
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=11,
        fontName='Helvetica-Bold',
        textColor=colors.white
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#1e293b")
    )

    disclaimer_style = ParagraphStyle(
        'Disclaimer',
        parent=styles['Normal'],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#64748b"),
        fontName='Helvetica-Oblique'
    )

    story = []

    # Title & Metadata
    repo_name = analysis_data.get("repository_name", "Python Repository")
    created_at = str(analysis_data.get("created_at", ""))[:19]
    health_score = analysis_data.get("health_score", 100.0)

    story.append(Paragraph("CodeLens Analysis Report", title_style))
    story.append(Paragraph(f"Repository: <b>{repo_name}</b> | Generated: {created_at} | Platform: CodeLens v1.0", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2563eb"), spaceAfter=15))

    # Executive Summary & Key KPIs
    story.append(Paragraph("1. Executive Summary & Health Score", h2_style))
    
    kpi_data = [
        [
            Paragraph(f"<b>Overall Health Score</b><br/><font size=16 color='#2563eb'>{health_score}/100</font>", body_style),
            Paragraph(f"<b>Files / Total LOC</b><br/><font size=14 color='#1e293b'>{analysis_data.get('total_files', 0)} files / {analysis_data.get('total_loc', 0):,} LOC</font>", body_style),
            Paragraph(f"<b>Average Complexity</b><br/><font size=14 color='#1e293b'>{analysis_data.get('avg_complexity', 0.0)}</font>", body_style)
        ],
        [
            Paragraph(f"<b>Critical Severity</b><br/><font size=14 color='#dc2626'>{analysis_data.get('critical_issues', 0)} issues</font>", body_style),
            Paragraph(f"<b>High Severity</b><br/><font size=14 color='#ea580c'>{analysis_data.get('high_issues', 0)} issues</font>", body_style),
            Paragraph(f"<b>ML Predicted Risk</b><br/><font size=14 color='#2563eb'>{analysis_data.get('overall_predicted_risk', 'LOW')}</font>", body_style)
        ]
    ]
    
    kpi_table = Table(kpi_data, colWidths=[175, 175, 180])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#e2e8f0")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 15))

    # Prioritized Findings Table
    story.append(Paragraph("2. Prioritized Static & Security Findings", h2_style))
    findings = analysis_data.get("findings", [])
    
    if findings:
        findings_table_data = [[
            Paragraph("Sev", table_header_style),
            Paragraph("Location", table_header_style),
            Paragraph("Category", table_header_style),
            Paragraph("Issue Title & Description", table_header_style),
            Paragraph("Recommendation", table_header_style)
        ]]

        for f in findings[:20]:  # Top 20 findings in summary report
            sev = f.get("severity", "LOW")
            sev_color = "#dc2626" if sev == "CRITICAL" else ("#ea580c" if sev == "HIGH" else ("#ca8a04" if sev == "MEDIUM" else "#16a34a"))
            
            loc_str = f"{f.get('file_path', '')}:L{f.get('line', 1)}"
            title_text = f"<b>{f.get('title', '')}</b><br/>{f.get('description', '')}"
            rec_text = f.get("recommendation", "")

            findings_table_data.append([
                Paragraph(f"<font color='{sev_color}'><b>{sev}</b></font>", table_cell_style),
                Paragraph(loc_str, table_cell_style),
                Paragraph(f.get("category", ""), table_cell_style),
                Paragraph(title_text, table_cell_style),
                Paragraph(rec_text, table_cell_style)
            ])

        findings_table = Table(findings_table_data, colWidths=[45, 105, 65, 175, 140])
        findings_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e293b")),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ]))
        story.append(findings_table)
    else:
        story.append(Paragraph("No critical, high, or medium code issues detected.", body_style))

    story.append(Spacer(1, 15))

    # Machine Learning & SHAP Section
    story.append(Paragraph("3. Machine Learning Defect Prediction & SHAP Explainability", h2_style))
    ml_model = analysis_data.get("ml_model_used", "Baseline Model")
    ml_intro = (
        f"<b>Active Model:</b> {ml_model}. "
        "Defect risk is estimated across 18 structural and complexity dimensions. "
        "Explainable AI feature attributions identify the specific metrics that drive risk scores."
    )
    story.append(Paragraph(ml_intro, body_style))
    story.append(Spacer(1, 8))

    risk_predictions = analysis_data.get("risk_predictions", [])
    if risk_predictions:
        ml_table_data = [[
            Paragraph("Module / File", table_header_style),
            Paragraph("Risk Score", table_header_style),
            Paragraph("Risk Tier", table_header_style),
            Paragraph("Confidence", table_header_style),
            Paragraph("Top Driving Metric (SHAP Attribution)", table_header_style)
        ]]

        for r in risk_predictions[:8]:
            shap_info = r.get("shap_explanation", {}) or {}
            top_pos = shap_info.get("top_positive", [])
            driver = top_pos[0].get("explanation", "Standard baseline variance") if top_pos else "Within baseline"
            
            tier = r.get("risk_category", "LOW")
            tier_color = "#dc2626" if tier in ("CRITICAL", "HIGH") else ("#ca8a04" if tier == "MEDIUM" else "#16a34a")

            ml_table_data.append([
                Paragraph(r.get("file_path", ""), table_cell_style),
                Paragraph(f"{r.get('risk_score', 0.0):.2f}", table_cell_style),
                Paragraph(f"<font color='{tier_color}'><b>{tier}</b></font>", table_cell_style),
                Paragraph(f"{r.get('confidence', 0.0) * 100:.0f}%", table_cell_style),
                Paragraph(driver, table_cell_style)
            ])

        ml_table = Table(ml_table_data, colWidths=[140, 55, 65, 55, 215])
        ml_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0f766e")),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0fdfa")]),
        ]))
        story.append(ml_table)

    story.append(Spacer(1, 15))

    # Scalability & Failure Propagation Section
    story.append(Paragraph("4. Workload Scalability & Potential Failure Paths", h2_style))
    story.append(Paragraph(
        "<b>Heuristic Scalability Simulation (100 to 100,000 requests):</b> Projections model discrete operation expansion "
        "when synchronous iterative database queries or blocking I/O calls execute inside request cycles.",
        body_style
    ))
    story.append(Spacer(1, 8))

    failure_paths = analysis_data.get("failure_paths", [])
    if failure_paths:
        for fp in failure_paths[:2]:
            story.append(Paragraph(f"<b>• Failure Scenario: {fp.get('title', '')}</b>", bold_body))
            story.append(Paragraph(f"Trigger: {fp.get('trigger_component', '')} | Risk Level: {fp.get('risk_level', '')} | Bottleneck: {fp.get('bottleneck_type', '')}", body_style))
            story.append(Paragraph(f"Impact: {fp.get('description', '')}", body_style))
            story.append(Spacer(1, 6))

    # Architecture Recommendation Section
    story.append(Spacer(1, 8))
    story.append(Paragraph("5. Scalable Architecture Recommendations", h2_style))
    recs = analysis_data.get("architecture_recommendations", [])
    if recs:
        for rec in recs[:2]:
            story.append(Paragraph(f"<b>Proposed Pattern: {rec.get('title', '')}</b>", bold_body))
            story.append(Paragraph(f"<b>Engineering Principle:</b> {rec.get('engineering_principle', '')}", body_style))
            story.append(Paragraph(f"<b>Rationale:</b> {rec.get('why_it_matters', '')}", body_style))
            story.append(Paragraph(f"<b>Actionable Blueprint:</b><br/>{rec.get('recommendation_text', '').replace(chr(10), '<br/>')}", body_style))
            story.append(Spacer(1, 8))

    # Disclaimer & Academic Methodology
    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceAfter=10))
    story.append(Paragraph("6. Academic Methodology & Governance Disclaimer", h2_style))
    disclaimer_text = (
        "CodeLens is a final-year AI & Data Science capstone platform designed to explore the intersection of static program analysis, "
        "machine learning defect prediction, and heuristic scalability simulation. "
        "CodeLens provides static analysis, predictive risk assessment, and heuristic engineering guidance. "
        "Results should be reviewed by qualified developers and are not guarantees of future software failure. "
        "User code is analyzed statically and is never executed during analysis."
    )
    story.append(Paragraph(disclaimer_text, disclaimer_style))

    doc.build(story)
    buffer.seek(0)
    return buffer
