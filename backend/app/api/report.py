# app/api/report.py - STR PDF Generation
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from io import BytesIO
from datetime import datetime
from app.api.ingest import get_cached_risk_score
from app.graph.neo4j_client import neo4j
import os

router = APIRouter()

class STRRequest(BaseModel):
    account_id: str

def generate_str_pdf(account_id: str, risk_data: dict) -> BytesIO:
    """Generate STR PDF with AI analysis"""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=72, bottomMargin=72)
    styles = getSampleStyleSheet()
    story = []
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        textColor=colors.darkblue,
        alignment=1  # Center
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceAfter=12,
        textColor=colors.black
    )
    
    # Header
    story.append(Paragraph("SUSPICIOUS TRANSACTION REPORT", title_style))
    story.append(Spacer(1, 12))
    
    # FIU-IND Header
    story.append(Paragraph("FIU-IND Suspicious Transaction Report", heading_style))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}", styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Account Information
    account_data = [
        ['Account ID:', account_id],
        ['Risk Score:', f"{risk_data.get('score', 0)}/100"],
        ['Alert Level:', risk_data.get('alert_level', 'UNKNOWN')],
        ['Report Date:', datetime.now().strftime('%d %B %Y')],
        ['Reporting Institution:', 'Union Bank of India'],
        ['Branch:', 'Mumbai Main Branch']
    ]
    
    account_table = Table(account_data, colWidths=[2*inch, 3*inch])
    account_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('BACKGROUND', (0, 0), (0, -1), colors.grey),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
    ]))
    
    story.append(account_table)
    story.append(Spacer(1, 20))
    
    # AI Analysis Section
    if risk_data.get('ai_summary'):
        story.append(Paragraph("AI ANALYSIS SUMMARY", heading_style))
        story.append(Paragraph(risk_data['ai_summary'], styles['Normal']))
        story.append(Spacer(1, 20))
    
    # Fraud Patterns Detected
    if risk_data.get('detectors_fired'):
        story.append(Paragraph("FRAUD PATTERNS DETECTED", heading_style))
        
        detector_data = [['Pattern', 'Confidence', 'Evidence']]
        for detector in risk_data['detectors_fired']:
            detector_data.append([
                detector.get('detector_name', 'Unknown'),
                f"{detector.get('confidence', 0):.0%}",
                detector.get('evidence', 'No evidence')
            ])
        
        detector_table = Table(detector_data, colWidths=[2*inch, 1*inch, 3.5*inch])
        detector_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(detector_table)
        story.append(Spacer(1, 20))
    
    # Recent Transactions
    try:
        txns = neo4j.run("""
            MATCH (a:Account {id: $id})-[r:TRANSFERRED]->(b:Account)
            RETURN r.txn_id as txn_id, b.id as to_account, r.amount as amount, 
                   r.timestamp as timestamp, r.channel as channel
            ORDER BY r.timestamp DESC
            LIMIT 10
        """, id=account_id, timeout=3)
        
        if txns:
            story.append(Paragraph("RECENT TRANSACTIONS", heading_style))
            
            txn_data = [['Txn ID', 'To Account', 'Amount (Rs.)', 'Date', 'Channel']]
            for txn in txns:
                txn_data.append([
                    txn['txn_id'],
                    txn['to_account'],
                    f"{txn['amount']:,.0f}",
                    txn['timestamp'][:10],  # Just date part
                    txn.get('channel', 'Unknown')  # Fix undefined variable
                ])
            
            txn_table = Table(txn_data, colWidths=[1.5*inch, 1.5*inch, 1.2*inch, 1*inch, 1*inch])
            txn_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 8)
            ]))
            
            story.append(txn_table)
            story.append(Spacer(1, 20))
    except Exception:
        pass
    
    # Footer
    story.append(Spacer(1, 30))
    story.append(Paragraph("This report was generated automatically by GraphShield AI Fraud Detection System", styles['Normal']))
    story.append(Paragraph("For internal use only - CONFIDENTIAL", styles['Normal']))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer

@router.post("/str")
async def generate_str_report(request: STRRequest):
    """Generate STR PDF for a high-risk account"""
    
    # Get risk data (from cache or fresh)
    risk_data = await get_cached_risk_score(request.account_id)
    
    if not risk_data:
        # Generate fresh score if not cached
        from app.detectors.scorer import run_all_detectors
        try:
            risk_score = run_all_detectors(request.account_id)
            risk_data = risk_score.dict()
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Account {request.account_id} not found or error generating score")
    
    # Only generate STR for HIGH risk accounts
    if risk_data.get('alert_level') != 'HIGH':
        raise HTTPException(status_code=400, detail=f"STR only generated for HIGH risk accounts. Current level: {risk_data.get('alert_level')}")
    
    try:
        pdf_buffer = generate_str_pdf(request.account_id, risk_data)
        
        # Return PDF as response
        from fastapi.responses import StreamingResponse
        filename = f"STR_{request.account_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        return StreamingResponse(
            BytesIO(pdf_buffer.read()),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")

@router.get("/str/{account_id}")
async def get_str_report(account_id: str):
    """GET endpoint for STR generation (alternative to POST)"""
    request = STRRequest(account_id=account_id)
    return await generate_str_report(request)