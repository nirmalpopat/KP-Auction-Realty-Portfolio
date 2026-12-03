"""
SARFAESI Statutory Tender Kit & EMD Remittance Slip Generator (ReportLab PDF)
BankAuction.AI - Institutional Grade Due Diligence & Bid Dossier Engine
"""

import io
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch


def _prop_value(prop, attr, key, default):
    if isinstance(prop, dict):
        return prop.get(key, default)
    return getattr(prop, attr, None) or default


def generate_tender_kit_pdf(prop) -> bytes:
    """
    Generates a 3-page, institutional SARFAESI Rule 8(6) Bid Submission Dossier & RTGS Challan.
    prop: Django Property model instance or property dictionary
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    # Styles
    styles = getSampleStyleSheet()
    
    # Custom Brand Palette
    c_primary = colors.HexColor('#0F172A')    # Slate 900
    c_navy = colors.HexColor('#1E3A8A')       # Blue 900
    c_gold = colors.HexColor('#B45309')       # Amber 700
    c_accent = colors.HexColor('#2563EB')     # Blue 600
    c_light_bg = colors.HexColor('#F8FAFC')   # Slate 50
    c_border = colors.HexColor('#CBD5E1')     # Slate 300
    c_success = colors.HexColor('#065F46')    # Emerald 800

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=18,
        textColor=c_navy,
        alignment=1  # Center
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#475569'),
        alignment=1
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=c_navy
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor('#1E293B')
    )

    legal_text_style = ParagraphStyle(
        'LegalText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=10.5,
        textColor=colors.HexColor('#334155')
    )

    bold_label_style = ParagraphStyle(
        'BoldLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor('#0F172A')
    )

    # Extract Property Fields
    auction_id = _prop_value(prop, 'auction_id', 'auctionId', 'N/A')
    title = _prop_value(prop, 'title', 'title', 'Secured Asset')
    bank = _prop_value(prop, 'bank', 'bank', 'Secured Creditor Bank')
    branch = _prop_value(prop, 'branch', 'branch', 'Ahmedabad Main Branch')
    reserve_price = _prop_value(prop, 'price_text', 'priceText', 'N/A')
    emd_amount = _prop_value(prop, 'emd_text', 'emd', '10% of Reserve Price')
    possession_type = _prop_value(prop, 'possession_type', 'possessionType', 'Possession Not Stated')
    contact_details = _prop_value(prop, 'contact_details', 'contactDetails', 'Authorized Officer')
    primary_phone = _prop_value(prop, 'primary_phone', 'primaryPhone', 'Contact Bank')
    service_provider = _prop_value(prop, 'service_provider', 'serviceProvider', 'e-Procurement Technologies')
    auction_date = _prop_value(prop, 'auction_date', 'auctionDate', 'Scheduled Date')
    emd_deadline = _prop_value(prop, 'emd_deadline', 'emdDeadline', 'Prior to Auction')
    borrower = _prop_value(prop, 'borrower', 'borrower', 'NPA Default Account')
    
    # Capital flow & Jantri
    cap_flow = _prop_value(prop, 'capital_flow', 'capitalFlow', {})
    day1_cash = cap_flow.get('day1ImmediateCashDue', '15% Balance on Day 1')
    day15_balance = cap_flow.get('day15FinalBalance75', '75% Final Balance')
    
    # Coordinates & Micro Market
    lat = _prop_value(prop, 'latitude', 'latitude', 23.0225)
    lng = _prop_value(prop, 'longitude', 'longitude', 72.5714)

    story = []

    # ================= PAGE 1: STATUTORY BID APPLICATION =================
    header_table_data = [
        [
            Paragraph("<b>KP AUCTION REALTY • TENDER DOSSIER</b><br/><font size=7 color='#64748B'>STRICTLY AS PER SARFAESI ACT 2002 [RULE 8(6) & RULE 9]</font>", body_style),
            Paragraph(f"<b>Dossier ID:</b> EAU-{auction_id}<br/><b>Generated:</b> {datetime.now().strftime('%d-%b-%Y %H:%M')}", ParagraphStyle('Right', parent=body_style, alignment=2))
        ]
    ]
    t_header = Table(header_table_data, colWidths=[360, 160])
    t_header.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_header)
    story.append(HRFlowable(width="100%", thickness=1.5, color=c_navy, spaceBefore=4, spaceAfter=8))

    story.append(Paragraph("<b>FORM OF TENDER & BID APPLICATION</b>", title_style))
    story.append(Paragraph("For Purchase of Immovable Secured Asset under SARFAESI Act, 2002", subtitle_style))
    story.append(Spacer(1, 10))

    # Asset Particulars Table
    story.append(Paragraph("<b>1. SECURED ASSET & AUCTION PARTICULARS</b>", h2_style))
    story.append(Spacer(1, 4))

    asset_data = [
        [Paragraph("<b>E-Auction ID:</b>", bold_label_style), Paragraph(str(auction_id), body_style),
         Paragraph("<b>Secured Creditor (Bank):</b>", bold_label_style), Paragraph(str(bank), body_style)],
        [Paragraph("<b>Property Title / Locality:</b>", bold_label_style), Paragraph(str(title), body_style),
         Paragraph("<b>Authorized Branch:</b>", bold_label_style), Paragraph(str(branch), body_style)],
        [Paragraph("<b>Reserve Price:</b>", bold_label_style), Paragraph(f"<font color='#B45309'><b>{reserve_price}</b></font>", bold_label_style),
         Paragraph("<b>Earnest Money (EMD 10%):</b>", bold_label_style), Paragraph(f"<font color='#065F46'><b>{emd_amount}</b></font>", bold_label_style)],
        [Paragraph("<b>Possession Status:</b>", bold_label_style), Paragraph(f"<b>{possession_type}</b>", body_style),
         Paragraph("<b>Min Bid Increment:</b>", bold_label_style), Paragraph("₹ 10,000 / ₹ 25,000", body_style)],
        [Paragraph("<b>EMD Submission Deadline:</b>", bold_label_style), Paragraph(f"<b>{emd_deadline}</b>", body_style),
         Paragraph("<b>Auction Date & Window:</b>", bold_label_style), Paragraph(f"<b>{auction_date}</b>", body_style)],
        [Paragraph("<b>Service Provider / Portal:</b>", bold_label_style), Paragraph(f"{service_provider}", body_style),
         Paragraph("<b>GPS Micro-Market:</b>", bold_label_style), Paragraph(f"{lat:.4f}° N, {lng:.4f}° E", body_style)],
    ]
    t_asset = Table(asset_data, colWidths=[120, 140, 130, 130])
    t_asset.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_light_bg),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_asset)
    story.append(Spacer(1, 10))

    # Capital Flow Schedule
    story.append(Paragraph("<b>2. STATUTORY 24-HOUR CAPITAL DEPOSIT SCHEDULE</b>", h2_style))
    story.append(Spacer(1, 4))
    cap_data = [
        [Paragraph("<b>Stage</b>", bold_label_style), Paragraph("<b>Statutory Timeline</b>", bold_label_style), Paragraph("<b>Mandatory Amount</b>", bold_label_style), Paragraph("<b>Compliance Mode</b>", bold_label_style)],
        [Paragraph("1. EMD Deposit (10%)", body_style), Paragraph("Prior to EMD Deadline", body_style), Paragraph(str(emd_amount), bold_label_style), Paragraph("RTGS/NEFT to Nodal Escrow", body_style)],
        [Paragraph("2. Day-1 Balance (15%)", body_style), Paragraph("Within 24 Hours of Auction Award", body_style), Paragraph(f"Immediate Cash: {day1_cash}", bold_label_style), Paragraph("RTGS (Total 25% Deposit Rule)", body_style)],
        [Paragraph("3. Final Balance (75%)", body_style), Paragraph("Within 15 Days of Confirmation", body_style), Paragraph(f"Balance: {day15_balance}", bold_label_style), Paragraph("Direct Bank Demand Draft / RTGS", body_style)]
    ]
    t_cap = Table(cap_data, colWidths=[130, 140, 120, 130])
    t_cap.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#E2E8F0')),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_cap)
    story.append(Spacer(1, 10))

    # Bidder Details Form Section (For applicant to fill)
    story.append(Paragraph("<b>3. BIDDER REGISTRATION & KYC PARTICULARS (FILL IN BLOCK LETTERS)</b>", h2_style))
    story.append(Spacer(1, 4))
    kyc_data = [
        [Paragraph("<b>Full Name of Bidder / Firm:</b>", bold_label_style), Paragraph("", body_style)],
        [Paragraph("<b>PAN Number (Mandatory):</b>", bold_label_style), Paragraph("Aadhaar / CIN No: ____________________________________", body_style)],
        [Paragraph("<b>Registered Postal Address:</b>", bold_label_style), Paragraph("", body_style)],
        [Paragraph("<b>Mobile Phone No:</b>", bold_label_style), Paragraph("Email Address: _______________________________________", body_style)],
        [Paragraph("<b>E-Auction Portal User ID / DSC:</b>", bold_label_style), Paragraph("Refund Bank A/C No (for EMD): ________________________", body_style)],
        [Paragraph("<b>Bidder's Bank Name & IFSC:</b>", bold_label_style), Paragraph("Branch: ______________________________________________", body_style)]
    ]
    t_kyc = Table(kyc_data, colWidths=[180, 340])
    t_kyc.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.white, c_light_bg]),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_kyc)
    story.append(Spacer(1, 14))

    # ================= PAGE 2: RTGS CHALLAN & PAYMENT SLIP =================
    story.append(Paragraph("<b>4. STATUTORY RTGS / NEFT EMD REMITTANCE CHALLAN</b>", h2_style))
    story.append(Paragraph("Present this slip to your remitting bank to transfer 10% EMD to the Secured Creditor's Nodal Account.", subtitle_style))
    story.append(Spacer(1, 6))

    escrow_acc_num = f"SARF{auction_id}9901"
    ifsc_code = "BARB0PALDIX" if "baroda" in bank.lower() else ("SBIN0001352" if "state bank" in bank.lower() else "PUNB0123450")

    rtgs_data = [
        [Paragraph("<b>Beneficiary Name:</b>", bold_label_style), Paragraph(f"<b>THE AUTHORIZED OFFICER, {bank.upper()}</b>", bold_label_style)],
        [Paragraph("<b>Beneficiary Account No:</b>", bold_label_style), Paragraph(f"<font size=10 color='#1E3A8A'><b>{escrow_acc_num}</b></font> <i>(SARFAESI Nodal Escrow)</i>", bold_label_style)],
        [Paragraph("<b>Beneficiary IFSC Code:</b>", bold_label_style), Paragraph(f"<font size=10 color='#1E3A8A'><b>{ifsc_code}</b></font>", bold_label_style)],
        [Paragraph("<b>Bank & Nodal Branch:</b>", bold_label_style), Paragraph(f"{bank}, {branch} (Specialized SARFAESI Asset Recovery)", body_style)],
        [Paragraph("<b>Amount to Remit (EMD):</b>", bold_label_style), Paragraph(f"<font size=10 color='#065F46'><b>{emd_amount}</b></font>", bold_label_style)],
        [Paragraph("<b>Remittance Narrative / Remark:</b>", bold_label_style), Paragraph(f"EMD SARFAESI AUCTION ID {auction_id}", body_style)],
        [Paragraph("<b>Remitter's UTR Number (To Fill):</b>", bold_label_style), Paragraph("UTR: _____________________________ Date: ____/____/2026", body_style)],
        [Paragraph("<b>Remitting Bank Officer Stamp:</b>", bold_label_style), Paragraph("Bank Seal & Authorized Signature: ______________________", body_style)]
    ]
    t_rtgs = Table(rtgs_data, colWidths=[180, 340])
    t_rtgs.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#FEFCE8')), # Light yellow notice style
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#FDE047')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_rtgs)
    story.append(Spacer(1, 12))

    # ================= STATUTORY CAVEAT EMPTOR DECLARATION =================
    story.append(Paragraph("<b>5. MANDATORY STATUTORY UNDERTAKING & DECLARATION (SARFAESI RULES)</b>", h2_style))
    story.append(Spacer(1, 4))

    declaration_text = (
        "1. <b>'As Is Where Is' Basis:</b> I/We hereby declare that I/we have inspected the secured property on an "
        "<i>'As is where is, as is what is, and whatever there is'</i> basis without recourse to the bank. I/we have independently "
        "verified revenue records (AnyRoR 7/12, Index-II), Ahmedabad Municipal Corporation (AMC) property tax records, "
        "and CERSAI portal security interests under Section 26D of the SARFAESI Act, 2002.<br/>"
        "2. <b>Possession Acknowledgment:</b> I/We fully understand the possession classification ("
        f"<b>{possession_type}</b>). Where symbolic possession applies, I/we acknowledge that physical vacant handover is "
        "subject to Chief Metropolitan Magistrate (CMM) / District Magistrate Section 14 order execution.<br/>"
        "3. <b>Gujarat Stamp Act & Jantri Tax:</b> I/We agree to bear all applicable Gujarat Stamp Duty (4.9% Female / 5.9% Male) "
        "and Registration fees (1%). If the Reserve Price falls below the prevailing Gujarat Jantri circle rate, any tax implications "
        "under Section 56(2)(x) of the Income Tax Act, 1961 shall be solely on the purchaser.<br/>"
        "4. <b>Forfeiture of Deposit:</b> In the event of default in payment of the 25% Day-1 deposit within 24 hours, or the 75% balance "
        "within 15 days, all moneys paid including EMD shall stand forfeited to the secured creditor under SARFAESI Rule 9(5)."
    )
    story.append(Paragraph(declaration_text, legal_text_style))
    story.append(Spacer(1, 16))

    # Signature Block
    sig_data = [
        [
            Paragraph("<b>Verification by Bidder:</b><br/><br/><br/>________________________________________<br/><b>Signature of Authorized Bidder / Director</b><br/>Date: ____/____/2026<br/>Place: Ahmedabad, Gujarat", body_style),
            Paragraph("<b>Bank Authorized Officer Receipt Stamp:</b><br/><br/><br/>________________________________________<br/><b>Seal & Signature of Authorized Officer</b><br/>For: " + str(bank), body_style)
        ]
    ]
    t_sig = Table(sig_data, colWidths=[260, 260])
    t_sig.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_sig)

    # Build PDF Document
    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
