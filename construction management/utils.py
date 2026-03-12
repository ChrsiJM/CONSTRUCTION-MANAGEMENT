# utils.py
# Utility functions for the application

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from io import BytesIO
import base64
from datetime import datetime

# Try to import matplotlib, but provide fallback if not available
try:
    import matplotlib

    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np

    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("⚠️ matplotlib not installed. Install with: pip install matplotlib numpy")


def generate_comparison_chart( estimated, actual, labels ):
    """
    Generate a bar chart comparing estimated vs actual costs
    Returns base64 encoded image or None if matplotlib not available
    """
    if not MATPLOTLIB_AVAILABLE:
        # Return a simple placeholder or None
        return None

    try:
        plt.figure(figsize=(10, 6))

        x = np.arange(len(labels))
        width = 0.35

        fig, ax = plt.subplots(figsize=(12, 6))
        rects1 = ax.bar(x - width / 2, estimated, width, label='Estimated', color='#3498db')
        rects2 = ax.bar(x + width / 2, actual, width, label='Actual', color='#e74c3c')

        ax.set_xlabel('Cost Categories')
        ax.set_ylabel('Cost (KES)')
        ax.set_title('Estimated vs Actual Cost Comparison')
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=45, ha='right')
        ax.legend()

        # Add value labels on bars
        def autolabel( rects ):
            for rect in rects:
                height = rect.get_height()
                ax.annotate(f'{height:,.0f}',
                            xy=(rect.get_x() + rect.get_width() / 2, height),
                            xytext=(0, 3),
                            textcoords="offset points",
                            ha='center', va='bottom', fontsize=8)

        autolabel(rects1)
        autolabel(rects2)

        plt.tight_layout()

        # Save to bytes buffer
        buffer = BytesIO()
        plt.savefig(buffer, format='png', dpi=100)
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        plt.close()

        return base64.b64encode(image_png).decode('utf-8')
    except Exception as e:
        print(f"Error generating chart: {e}")
        return None


def generate_pdf_report( project, stages_data, summary ):
    """
    Generate PDF report for a project
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        textColor=colors.HexColor('#2c3e50')
    )
    story.append(Paragraph(f"Construction Project Report: {project.project_name}", title_style))
    story.append(Spacer(1, 12))

    # Project Information
    info_style = ParagraphStyle(
        'InfoStyle',
        parent=styles['Normal'],
        fontSize=12,
        spaceAfter=6
    )

    story.append(Paragraph(f"<b>Building Type:</b> {project.building_type}", info_style))
    story.append(
        Paragraph(f"<b>Dimensions:</b> {project.length}m x {project.width}m x {project.floors} floor(s)", info_style))
    story.append(
        Paragraph(f"<b>Floor Area:</b> {project.length * project.width * project.floors:,.0f} sqm", info_style))
    story.append(Paragraph(f"<b>Location:</b> {project.location or 'Not specified'}", info_style))
    story.append(Paragraph(f"<b>Report Date:</b> {datetime.now().strftime('%d/%m/%Y')}", info_style))
    story.append(Spacer(1, 20))

    # Cost Summary
    story.append(Paragraph("<b>COST SUMMARY</b>", styles['Heading2']))
    story.append(Spacer(1, 12))

    summary_data = [
        ['Category', 'Estimated (KES)', 'Actual (KES)', 'Variance (KES)'],
        ['Materials', f"{summary['material_estimated']:,.0f}", f"{summary['material_actual']:,.0f}",
         f"{summary['material_estimated'] - summary['material_actual']:,.0f}"],
        ['Labour', f"{summary['labour_estimated']:,.0f}", f"{summary['labour_actual']:,.0f}",
         f"{summary['labour_estimated'] - summary['labour_actual']:,.0f}"],
        ['Transport', f"{summary['transport_estimated']:,.0f}", f"{summary['transport_actual']:,.0f}",
         f"{summary['transport_estimated'] - summary['transport_actual']:,.0f}"],
        ['Contingency (10%)', f"{summary['contingency_estimated']:,.0f}", 'N/A', 'N/A'],
        ['TOTAL', f"{summary['total_estimated']:,.0f}", f"{summary['total_actual']:,.0f}",
         f"{summary['total_estimated'] - summary['total_actual']:,.0f}"]
    ]

    table = Table(summary_data, colWidths=[120, 100, 100, 100])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(table)
    story.append(Spacer(1, 20))

    # Stage Breakdown
    story.append(Paragraph("<b>STAGE BY STAGE BREAKDOWN</b>", styles['Heading2']))
    story.append(Spacer(1, 12))

    stage_data = [['Stage', 'Estimated (KES)', 'Actual (KES)', 'Status']]
    for stage in stages_data:
        stage_data.append([
            stage['name'],
            f"{stage['estimated']:,.0f}",
            f"{stage['actual']:,.0f}",
            stage['status']
        ])

    stage_table = Table(stage_data, colWidths=[150, 100, 100, 80])
    stage_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(stage_table)
    story.append(Spacer(1, 30))

    # Footer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.gray,
        alignment=1  # Center alignment
    )
    story.append(Paragraph("This report was generated by the Kenyan Construction Cost Estimation System", footer_style))
    story.append(Paragraph("© 2024 All estimates are based on current Kenyan market rates", footer_style))

    doc.build(story)
    pdf = buffer.getvalue()
    buffer.close()

    return pdf


def format_currency( amount ):
    """Format amount as Kenyan Shillings"""
    return f"KES {amount:,.0f}"


def calculate_variance( estimated, actual ):
    """Calculate variance percentage"""
    if estimated == 0:
        return 0
    return ((actual - estimated) / estimated) * 100


def validate_project_inputs( length, width, floors ):
    """Validate project dimension inputs"""
    errors = []

    if length <= 0 or length > 100:
        errors.append("Length must be between 1 and 100 meters")

    if width <= 0 or width > 50:
        errors.append("Width must be between 1 and 50 meters")

    if floors <= 0 or floors > 10:
        errors.append("Number of floors must be between 1 and 10")

    return errors