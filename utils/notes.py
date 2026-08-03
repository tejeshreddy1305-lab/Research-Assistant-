import os
import io
from utils.ai_helper import ask_groq
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_research_notes(doc_title, doc_text):
    system_prompt = (
        "You are ResearchMind AI. Convert the research paper into a structured, highly aesthetic study notebook. "
        "Use Markdown with headers, bullet points, key equations/formulas, definitions, and action items."
    )
    user_prompt = f"""
Document Title: {doc_title}

--- PAPER TEXT ---
{doc_text[:15000]}
--- END PAPER TEXT ---

Generate a comprehensive Research Notebook entry with:
1. **Core Problem & Motivation**
2. **Key Concepts & Definitions**
3. **Core Equations / Methodological Formulas**
4. **Key Experimental Findings**
5. **Personal Takeaways & Critical Review Notes**
"""
    return ask_groq(user_prompt, system_instruction=system_prompt)

def export_to_pdf_bytes(title, content):
    """
    Renders content into a clean PDF binary buffer using ReportLab.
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
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#6366F1'),
        spaceAfter=15
    )
    
    h2_style = ParagraphStyle(
        'DocHeading2',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#8B5CF6'),
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['BodyText'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#1F2937'),
        spaceAfter=8
    )

    story = []
    story.append(Paragraph(title, title_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#E5E7EB'), spaceAfter=15))

    lines = content.split('\n')
    for line in lines:
        line_str = line.strip()
        if not line_str:
            story.append(Spacer(1, 6))
            continue
        
        # Escape special XML chars for reportlab Paragraph
        safe_line = line_str.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        
        if safe_line.startswith('# '):
            story.append(Paragraph(safe_line[2:], title_style))
        elif safe_line.startswith('## ') or safe_line.startswith('### '):
            clean_head = safe_line.lstrip('#').strip()
            story.append(Paragraph(clean_head, h2_style))
        else:
            story.append(Paragraph(safe_line, body_style))

    doc.build(story)
    pdf_data = buffer.getvalue()
    buffer.close()
    return pdf_data
