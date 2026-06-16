"""
ASHA Healthcare Platform - Professional Proposal PDF Generator
Uses ReportLab to create a corporate-style proposal document
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, 
    PageBreak, Image, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_JUSTIFY, TA_LEFT
from reportlab.pdfgen import canvas
from datetime import datetime
import os

# ASHA Brand Colors
ASHA_BLUE = colors.HexColor('#00B5E2')
ASHA_DARK = colors.HexColor('#080808')
ASHA_GRAY = colors.HexColor('#666666')
ASHA_LIGHT_GRAY = colors.HexColor('#F5F5F5')

class NumberedCanvas(canvas.Canvas):
    """Custom canvas for page numbering and headers/footers"""
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont('Helvetica', 9)
        
        # Page number at bottom
        page_num = self._pageNumber
        if page_num > 1:  # Skip page 1 (cover)
            self.setFillColor(ASHA_GRAY)
            self.drawRightString(
                A4[0] - 1*cm, 1*cm,
                f"Page {page_num - 1} of {page_count - 1}"
            )
            
            # Footer line
            self.setStrokeColor(ASHA_BLUE)
            self.setLineWidth(0.5)
            self.line(2*cm, 1.5*cm, A4[0] - 2*cm, 1.5*cm)
            
            # Header on pages after cover
            self.setFillColor(ASHA_DARK)
            self.setFont('Helvetica-Bold', 10)
            self.drawString(2*cm, A4[1] - 1.5*cm, "ASHA Health Care")
            self.setFont('Helvetica', 8)
            self.setFillColor(ASHA_GRAY)
            self.drawRightString(A4[0] - 2*cm, A4[1] - 1.5*cm, 
                               "Healthcare Platform Proposal")
        
        self.restoreState()


def create_styles():
    """Create custom paragraph styles for the proposal"""
    styles = getSampleStyleSheet()
    
    # Cover page title
    styles.add(ParagraphStyle(
        name='CoverTitle',
        parent=styles['Heading1'],
        fontSize=32,
        textColor=ASHA_BLUE,
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    ))
    
    # Cover subtitle
    styles.add(ParagraphStyle(
        name='CoverSubtitle',
        parent=styles['Normal'],
        fontSize=16,
        textColor=ASHA_DARK,
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica'
    ))
    
    # Section heading
    styles.add(ParagraphStyle(
        name='SectionHeading',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=ASHA_BLUE,
        spaceAfter=16,
        spaceBefore=20,
        fontName='Helvetica-Bold',
        borderWidth=0,
        borderColor=ASHA_BLUE,
        borderPadding=0,
    ))
    
    # Subsection heading
    styles.add(ParagraphStyle(
        name='SubHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=ASHA_DARK,
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    ))
    
    # Body text
    styles.add(ParagraphStyle(
        name='ASHABodyText',
        parent=styles['Normal'],
        fontSize=11,
        textColor=ASHA_DARK,
        spaceAfter=12,
        alignment=TA_JUSTIFY,
        leading=16
    ))
    
    # Bullet points
    styles.add(ParagraphStyle(
        name='ASHABulletText',
        parent=styles['Normal'],
        fontSize=10,
        textColor=ASHA_DARK,
        spaceAfter=6,
        leftIndent=20,
        bulletIndent=10,
        leading=14
    ))
    
    return styles


def create_cover_page(styles):
    """Create the cover page content"""
    story = []
    
    # Add space from top
    story.append(Spacer(1, 2*inch))
    
    # Main title
    story.append(Paragraph(
        "ASHA HEALTH CARE",
        styles['CoverTitle']
    ))
    
    story.append(Spacer(1, 0.2*inch))
    
    # Subtitle
    story.append(Paragraph(
        "Healthcare Platform<br/>Technical Proposal",
        styles['CoverSubtitle']
    ))
    
    story.append(Spacer(1, 0.5*inch))
    
    # Blue box with tagline
    tagline_data = [[Paragraph(
        "<b>Complete Health Care Services at Home's Comfort</b>",
        ParagraphStyle(
            'tagline',
            parent=styles['Normal'],
            fontSize=14,
            textColor=colors.white,
            alignment=TA_CENTER
        )
    )]]
    
    tagline_table = Table(tagline_data, colWidths=[5*inch])
    tagline_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), ASHA_BLUE),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 20),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
    ]))
    story.append(tagline_table)
    
    story.append(Spacer(1, 1.5*inch))
    
    # Document info table
    today = datetime.now().strftime("%B %d, %Y")
    info_data = [
        ['Prepared for:', 'ASHA Health Care'],
        ['Date:', today],
        ['Prepared by:', '[Your Name/Company]'],
        ['Contact:', '+91-9168603447'],
        ['Validity:', '30 Days'],
    ]
    
    info_table = Table(info_data, colWidths=[1.5*inch, 3*inch])
    info_table.setStyle(TableStyle([
        ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
        ('FONT', (1, 0), (1, -1), 'Helvetica', 10),
        ('TEXTCOLOR', (0, 0), (-1, -1), ASHA_DARK),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LINEABOVE', (0, 0), (-1, 0), 1, ASHA_BLUE),
        ('LINEBELOW', (0, -1), (-1, -1), 1, ASHA_BLUE),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(info_table)
    
    story.append(Spacer(1, 0.5*inch))
    
    # Confidential notice
    story.append(Paragraph(
        "<i>CONFIDENTIAL - This proposal contains proprietary information</i>",
        ParagraphStyle(
            'confidential',
            parent=styles['Normal'],
            fontSize=9,
            textColor=ASHA_GRAY,
            alignment=TA_CENTER
        )
    ))
    
    story.append(PageBreak())
    return story


def create_executive_summary(styles):
    """Create executive summary section"""
    story = []
    
    story.append(Paragraph("EXECUTIVE SUMMARY", styles['SectionHeading']))
    
    story.append(Paragraph(
        """ASHA Health Care is pioneering comprehensive home healthcare services across India, 
        bringing hospital-grade medical care to patients' homes. This proposal outlines a scalable 
        digital platform to support your operations, from basic online presence to a complete 
        patient management ecosystem.""",
        styles['ASHABodyText']
    ))
    
    story.append(Paragraph(
        """We recommend a phased approach with three implementation tiers, allowing you to start 
        with essential features and scale as your business grows. Each tier is designed to deliver 
        immediate value while building toward a comprehensive digital health platform.""",
        styles['ASHABodyText']
    ))
    
    # Key highlights box
    highlights_data = [
        [Paragraph("<b>Key Highlights</b>", styles['Normal'])],
        [Paragraph("• 10+ comprehensive home healthcare services", styles['ASHABulletText'])],
        [Paragraph("• Three scalable implementation tiers (₹50K to ₹1.5L+)", styles['ASHABulletText'])],
        [Paragraph("• DPDP Act 2023 compliant architecture", styles['ASHABulletText'])],
        [Paragraph("• NABL-approved diagnostic integration", styles['ASHABulletText'])],
        [Paragraph("• 24/7 booking and patient management capabilities", styles['ASHABulletText'])],
        [Paragraph("• 2-8 weeks implementation timeline", styles['ASHABulletText'])],
    ]
    
    highlights_table = Table(highlights_data, colWidths=[6*inch])
    highlights_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ASHA_LIGHT_GRAY),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('BOX', (0, 0), (-1, -1), 1, ASHA_BLUE),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 15),
    ]))
    
    story.append(Spacer(1, 0.2*inch))
    story.append(highlights_table)
    
    return story


def create_services_overview(styles):
    """Create services overview section"""
    story = []
    
    story.append(PageBreak())
    story.append(Paragraph("COMPANY OVERVIEW", styles['SectionHeading']))
    story.append(Paragraph("About ASHA Health Care", styles['SubHeading']))
    
    story.append(Paragraph(
        """ASHA Health Care provides complete medical services at home, eliminating the need for 
        hospital visits while maintaining professional healthcare standards. Our services span 
        critical care to wellness therapies, all delivered with NABL-approved quality and 
        certified professionals.""",
        styles['ASHABodyText']
    ))
    
    story.append(Paragraph("Service Portfolio", styles['SubHeading']))
    
    # Services table
    services_data = [
        [Paragraph("<b>Service</b>", styles['Normal']), 
         Paragraph("<b>Description</b>", styles['Normal'])],
        ['ICU at Home', 'Critical care with ventilator support, 24/7 monitoring'],
        ['Physiotherapy at Home', 'Post-surgery rehab, pain management, mobility restoration'],
        ['Step Down Care', 'Post-hospital discharge and post-surgery recovery care'],
        ['Equipment Services', 'Medical equipment rental and purchase (beds, oxygen, etc.)'],
        ['Nursing Care (12/24 hrs)', 'Trained nurses for medication, wound care, monitoring'],
        ['Critical Patient Care', 'Palliative care, BIPAP/CPAP therapy, cancer care'],
        ['Elderly Care', 'Companion care, dementia care, daily living assistance'],
        ['Diagnostic at Home', 'NABL-approved lab tests, ECG, X-Ray, EEG, Sleep Study'],
        ['Panchakarma Therapy', 'Traditional Ayurvedic treatments and detoxification'],
        ['Second Opinion', 'Expert consultations for cancer, diabetes, heart, neurological'],
    ]
    
    services_table = Table(services_data, colWidths=[2*inch, 4*inch])
    services_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ASHA_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, ASHA_GRAY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, ASHA_LIGHT_GRAY]),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
    ]))
    
    story.append(services_table)
    
    return story


def create_tier_comparison(styles):
    """Create tier comparison table"""
    story = []
    
    story.append(PageBreak())
    story.append(Paragraph("SOLUTION ARCHITECTURE", styles['SectionHeading']))
    story.append(Paragraph("Three-Tier Implementation Approach", styles['SubHeading']))
    
    story.append(Paragraph(
        """We offer three implementation tiers to match your current needs and growth trajectory. 
        Each tier builds upon the previous, ensuring smooth scalability.""",
        styles['ASHABodyText']
    ))
    
    # Comparison table
    comparison_data = [
        [Paragraph("<b>Feature</b>", styles['Normal']),
         Paragraph("<b>Tier 1<br/>Informational</b>", styles['Normal']),
         Paragraph("<b>Tier 2<br/>Interactive</b>", styles['Normal']),
         Paragraph("<b>Tier 3<br/>Advanced Portal</b>", styles['Normal'])],
        ['Responsive Website', '✓', '✓', '✓'],
        ['Service Showcase', '✓', '✓', '✓'],
        ['Lead Capture Forms', '✓', '✓', '✓'],
        ['SEO Optimization', '✓', '✓', '✓'],
        ['Real-Time Booking', '✗', '✓', '✓'],
        ['Payment Gateway', '✗', '✓', '✓'],
        ['SMS/Email Notifications', '✗', '✓', '✓'],
        ['Admin Dashboard', '✗', '✓', '✓'],
        ['Patient Portal/Login', '✗', '✗', '✓'],
        ['Medical Records Storage', '✗', '✗', '✓'],
        ['Video Consultations', '✗', '✗', '✓'],
        ['Professional Portal', '✗', '✗', '✓'],
        ['', '', '', ''],
        [Paragraph("<b>Investment</b>", styles['Normal']),
         '₹50K - ₹80K', '₹80K - ₹1.2L', '₹1.5L+'],
        [Paragraph("<b>Timeline</b>", styles['Normal']),
         '2-3 weeks', '4-5 weeks', '6-8 weeks'],
    ]
    
    comparison_table = Table(comparison_data, 
                            colWidths=[2*inch, 1.3*inch, 1.3*inch, 1.4*inch])
    comparison_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ASHA_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 9),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -3), 0.5, ASHA_GRAY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -3), [colors.white, ASHA_LIGHT_GRAY]),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, -2), (-1, -1), ASHA_LIGHT_GRAY),
        ('FONT', (0, -2), (0, -1), 'Helvetica-Bold', 9),
    ]))
    
    story.append(comparison_table)
    
    return story


def create_detailed_scope(styles):
    """Create detailed scope for each tier"""
    story = []
    
    story.append(PageBreak())
    story.append(Paragraph("DETAILED SCOPE OF WORK", styles['SectionHeading']))
    
    # TIER 1
    story.append(Paragraph("Tier 1: Informational & Branding Platform", styles['SubHeading']))
    story.append(Paragraph("<b>Investment:</b> ₹50,000 - ₹80,000 | <b>Timeline:</b> 2-3 weeks", 
                          styles['ASHABodyText']))
    
    tier1_features = [
        "5-7 responsive web pages (Home, About, Services, Contact, Testimonials)",
        "Individual landing pages for all 10 services",
        "Contact form with validation and email notifications",
        "Google Maps integration with office location",
        "SEO optimization (meta tags, schema markup, XML sitemap)",
        "Mobile-responsive design (all devices)",
        "Google Analytics integration",
        "15 days post-launch support",
    ]
    
    for feature in tier1_features:
        story.append(Paragraph(f"• {feature}", styles['ASHABulletText']))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Best For:</b> Establishing online presence and capturing leads", 
                          styles['ASHABodyText']))
    
    story.append(Spacer(1, 0.3*inch))
    
    # TIER 2
    story.append(Paragraph("Tier 2: Interactive Booking & Payment Platform", styles['SubHeading']))
    story.append(Paragraph("<b>Investment:</b> ₹80,000 - ₹1,20,000 | <b>Timeline:</b> 4-5 weeks", 
                          styles['ASHABodyText']))
    
    tier2_features = [
        "All Tier 1 features included",
        "Real-time booking calendar with slot management",
        "Professional profiles with ratings and availability",
        "Razorpay/Cashfree payment gateway integration",
        "Automated SMS/Email notifications (booking confirmation, reminders)",
        "Admin dashboard for appointment management",
        "PostgreSQL database with Redis caching",
        "Concurrent booking prevention system",
        "Automated invoice generation",
        "Cancellation and refund workflow",
        "15 days post-launch support",
    ]
    
    for feature in tier2_features:
        story.append(Paragraph(f"• {feature}", styles['ASHABulletText']))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Best For:</b> Automating bookings and reducing manual coordination", 
                          styles['ASHABodyText']))
    
    story.append(Spacer(1, 0.3*inch))
    
    # TIER 3
    story.append(Paragraph("Tier 3: Advanced Patient Portal & HealthTech MVP", styles['SubHeading']))
    story.append(Paragraph("<b>Investment:</b> ₹1,50,000+ | <b>Timeline:</b> 6-8 weeks", 
                          styles['ASHABodyText']))
    
    tier3_features = [
        "All Tier 2 features included",
        "OTP-based passwordless authentication system",
        "Patient portal (medical records, appointment history, profile management)",
        "Professional portal (schedule management, patient records, earnings)",
        "Role-based access control (RBAC) for security",
        "AWS S3 encrypted medical file storage",
        "Pre-signed URL document access (secure, temporary links)",
        "WebRTC video consultation integration (browser-based)",
        "Advanced admin analytics dashboard",
        "DPDP Act 2023 compliance features (data export, deletion, consent tracking)",
        "Complete audit logging system",
        "30 days post-launch support",
        "Security audit included",
    ]
    
    for feature in tier3_features:
        story.append(Paragraph(f"• {feature}", styles['ASHABulletText']))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph(
        "<b>Best For:</b> Complete digital health ecosystem with telehealth and patient records", 
        styles['ASHABodyText']))
    
    return story


def create_security_compliance(styles):
    """Create security and compliance section"""
    story = []
    
    story.append(PageBreak())
    story.append(Paragraph("SECURITY & COMPLIANCE", styles['SectionHeading']))
    
    story.append(Paragraph(
        """Healthcare data security and regulatory compliance are paramount. Our platform 
        architecture adheres to Indian data protection regulations and industry best practices.""",
        styles['ASHABodyText']
    ))
    
    story.append(Paragraph("DPDP Act 2023 Compliance", styles['SubHeading']))
    
    dpdp_features = [
        "Explicit user consent collection and tracking",
        "Encrypted data storage (AES-256 encryption)",
        "Secure data transmission (TLS 1.3)",
        "User data export functionality (data portability)",
        "Account deletion and data erasure (right to be forgotten)",
        "Audit logs for all data access",
        "Privacy policy and terms clearly displayed",
    ]
    
    for feature in dpdp_features:
        story.append(Paragraph(f"• {feature}", styles['ASHABulletText']))
    
    story.append(Spacer(1, 0.2*inch))
    story.append(Paragraph("Technical Security Measures", styles['SubHeading']))
    
    security_data = [
        [Paragraph("<b>Security Layer</b>", styles['Normal']), 
         Paragraph("<b>Implementation</b>", styles['Normal'])],
        ['Authentication', 'OTP-based passwordless login, JWT tokens, session management'],
        ['Data Encryption', 'AES-256 for data at rest, TLS 1.3 for data in transit'],
        ['Access Control', 'Role-based permissions, principle of least privilege'],
        ['Payment Security', 'PCI-DSS compliant gateways, no card data stored'],
        ['File Storage', 'AWS S3 with server-side encryption, pre-signed URLs'],
        ['Infrastructure', 'AWS WAF, DDoS protection, regular security audits'],
    ]
    
    security_table = Table(security_data, colWidths=[1.8*inch, 4.2*inch])
    security_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ASHA_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, ASHA_GRAY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, ASHA_LIGHT_GRAY]),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
    ]))
    
    story.append(security_table)
    
    return story


def create_pricing(styles):
    """Create pricing and payment terms section"""
    story = []
    
    story.append(PageBreak())
    story.append(Paragraph("INVESTMENT & PRICING", styles['SectionHeading']))
    
    story.append(Paragraph("Development Costs", styles['SubHeading']))
    
    # Pricing table
    pricing_data = [
        [Paragraph("<b>Tier</b>", styles['Normal']),
         Paragraph("<b>Description</b>", styles['Normal']),
         Paragraph("<b>Timeline</b>", styles['Normal']),
         Paragraph("<b>Investment</b>", styles['Normal'])],
        ['Tier 1', 'Informational & Branding Platform', '2-3 weeks', '₹50,000 - ₹80,000'],
        ['Tier 2', 'Interactive Booking & Payment', '4-5 weeks', '₹80,000 - ₹1,20,000'],
        ['Tier 3', 'Advanced Patient Portal & HealthTech', '6-8 weeks', '₹1,50,000+'],
    ]
    
    pricing_table = Table(pricing_data, colWidths=[0.8*inch, 2.2*inch, 1*inch, 1.5*inch])
    pricing_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ASHA_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 1, ASHA_GRAY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, ASHA_LIGHT_GRAY]),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))
    
    story.append(pricing_table)
    
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("Payment Milestones", styles['SubHeading']))
    
    milestone_data = [
        [Paragraph("<b>Stage</b>", styles['Normal']),
         Paragraph("<b>Percentage</b>", styles['Normal']),
         Paragraph("<b>Trigger</b>", styles['Normal'])],
        ['Advance Payment', '40%', 'Project initiation and kickoff'],
        ['Mid-Project', '40%', 'Design approval and core features completion'],
        ['Final Payment', '20%', 'Testing complete and go-live'],
    ]
    
    milestone_table = Table(milestone_data, colWidths=[1.5*inch, 1.2*inch, 3*inch])
    milestone_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ASHA_LIGHT_GRAY),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 10),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, ASHA_GRAY),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
    ]))
    
    story.append(milestone_table)
    
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("Annual Recurring Costs", styles['SubHeading']))
    story.append(Paragraph(
        """The following infrastructure costs are payable directly by the client to respective 
        service providers. These are NOT included in development fees:""",
        styles['ASHABodyText']
    ))
    
    recurring_data = [
        [Paragraph("<b>Cost Item</b>", styles['Normal']),
         Paragraph("<b>Annual Cost (INR)</b>", styles['Normal']),
         Paragraph("<b>Purpose</b>", styles['Normal'])],
        ['Domain Registration', '₹800 - ₹1,500', 'Website address (.in or .com)'],
        ['Web Hosting', '₹4,000 - ₹12,000', 'Server space (varies by tier)'],
        ['SSL Certificate', '₹0 (Free)', 'HTTPS encryption (Let\'s Encrypt)'],
        ['SMS Gateway', '₹2,000 - ₹5,000', 'OTP and notifications (usage-based)'],
        ['Email Service', '₹1,000 - ₹3,000', 'Transactional emails'],
        ['AWS S3 Storage (T3)', '₹2,000 - ₹6,000', 'Document storage (Tier 3 only)'],
        ['Video Service (T3)', '₹5,000 - ₹15,000', 'Teleconsultation (Tier 3, usage-based)'],
        [Paragraph("<b>Total Range</b>", styles['Normal']), 
         Paragraph("<b>₹6,800 - ₹50,000/year</b>", styles['Normal']), 
         'Depends on tier and usage'],
    ]
    
    recurring_table = Table(recurring_data, colWidths=[2*inch, 1.8*inch, 2.2*inch])
    recurring_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ASHA_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 9),
        ('FONT', (0, 1), (-1, -2), 'Helvetica', 9),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, ASHA_GRAY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, ASHA_LIGHT_GRAY]),
        ('BACKGROUND', (0, -1), (-1, -1), ASHA_LIGHT_GRAY),
        ('FONT', (0, -1), (-1, -1), 'Helvetica-Bold', 9),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
    ]))
    
    story.append(recurring_table)
    
    return story


def create_timeline(styles):
    """Create implementation timeline section"""
    story = []
    
    story.append(PageBreak())
    story.append(Paragraph("IMPLEMENTATION TIMELINE", styles['SectionHeading']))
    
    story.append(Paragraph(
        """Below is a detailed breakdown of project phases for each tier. Timelines may vary 
        based on content availability and feedback turnaround.""",
        styles['ASHABodyText']
    ))
    
    # Timeline for each tier
    timeline_data = [
        [Paragraph("<b>Phase</b>", styles['Normal']),
         Paragraph("<b>Tier 1<br/>(2-3 weeks)</b>", styles['Normal']),
         Paragraph("<b>Tier 2<br/>(4-5 weeks)</b>", styles['Normal']),
         Paragraph("<b>Tier 3<br/>(6-8 weeks)</b>", styles['Normal'])],
        ['Requirements & Planning', 'Days 1-2', 'Week 1', 'Week 1'],
        ['Design & Wireframes', 'Days 3-7', 'Week 1-2', 'Week 1-2'],
        ['Development', 'Week 2', 'Week 2-4', 'Week 3-6'],
        ['Integration & Testing', 'Days 15-17', 'Week 4-5', 'Week 6-7'],
        ['Client UAT', 'Days 18-19', 'Week 5', 'Week 7-8'],
        ['Deployment', 'Days 20-21', 'Week 5', 'Week 8'],
    ]
    
    timeline_table = Table(timeline_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
    timeline_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ASHA_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 9),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, ASHA_GRAY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, ASHA_LIGHT_GRAY]),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
    ]))
    
    story.append(Spacer(1, 0.2*inch))
    story.append(timeline_table)
    
    return story


def create_terms_conditions(styles):
    """Create terms and conditions section"""
    story = []
    
    story.append(PageBreak())
    story.append(Paragraph("TERMS & CONDITIONS", styles['SectionHeading']))
    
    terms = [
        ("Payment Terms", 
         "40% advance payment required to start. 40% after design/development milestone. "
         "20% before final deployment. All payments via bank transfer or online payment."),
        
        ("Content Responsibility", 
         "Client must provide all text content, images, logos, and certifications. "
         "Content writing services available at additional cost."),
        
        ("Scope Changes", 
         "Any changes beyond agreed scope will be quoted separately. Change requests must "
         "be in writing and will affect timeline and cost."),
        
        ("Support Policy", 
         "15-30 days post-launch support included (varies by tier) for bug fixes only. "
         "Extended maintenance contracts available separately."),
        
        ("Intellectual Property", 
         "Upon full payment, client owns all code and designs. Development tools and "
         "frameworks remain under their respective licenses."),
        
        ("Infrastructure Ownership", 
         "Client purchases and owns all hosting, domain, and third-party service accounts. "
         "We provide setup assistance."),
        
        ("Project Timeline", 
         "Timelines contingent on timely feedback and content provision from client. "
         "Delays in client inputs will extend delivery dates."),
        
        ("Confidentiality", 
         "Both parties agree to maintain confidentiality of proprietary information shared "
         "during the project."),
        
        ("Proposal Validity", 
         "This proposal is valid for 30 days from the date of issue. Pricing subject to "
         "revision after validity period."),
    ]
    
    for title, description in terms:
        story.append(Paragraph(f"<b>{title}:</b> {description}", styles['ASHABodyText']))
        story.append(Spacer(1, 0.1*inch))
    
    return story


def create_next_steps(styles):
    """Create next steps section"""
    story = []
    
    story.append(PageBreak())
    story.append(Paragraph("NEXT STEPS", styles['SectionHeading']))
    
    story.append(Paragraph(
        """We're excited to partner with ASHA Health Care in building your digital platform. 
        To proceed, please follow these steps:""",
        styles['ASHABodyText']
    ))
    
    steps_data = [
        ['1', 'Review this proposal and select your preferred tier'],
        ['2', 'Schedule a call to discuss requirements and answer questions'],
        ['3', 'Sign the agreement and make the advance payment'],
        ['4', 'Kickoff meeting to finalize scope and timeline'],
        ['5', 'Project begins as per agreed timeline'],
    ]
    
    for num, step in steps_data:
        story.append(Spacer(1, 0.1*inch))
        story.append(Paragraph(
            f"<b>{num}.</b> {step}",
            ParagraphStyle(
                'step',
                parent=styles['ASHABodyText'],
                fontSize=12,
                leftIndent=20
            )
        ))
    
    story.append(Spacer(1, 0.4*inch))
    
    # Contact info box
    contact_data = [[
        Paragraph(
            "<b>Contact Information</b><br/><br/>"
            "Phone: +91-9168603447<br/>"
            "Email: [your-email@example.com]<br/>"
            "Website: [your-website.com]<br/><br/>"
            "<i>We look forward to working with you!</i>",
            ParagraphStyle(
                'contact',
                parent=styles['Normal'],
                fontSize=11,
                textColor=colors.white,
                alignment=TA_CENTER,
                leading=18
            )
        )
    ]]
    
    contact_table = Table(contact_data, colWidths=[5*inch])
    contact_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), ASHA_BLUE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 20),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
    ]))
    
    story.append(contact_table)
    
    story.append(Spacer(1, 0.5*inch))
    
    # Signature section
    story.append(Paragraph("CLIENT APPROVAL & SIGN-OFF", styles['SubHeading']))
    
    signature_data = [
        ['Client Name:', '_' * 50],
        ['Signature:', '_' * 50],
        ['Date:', '_' * 50],
        ['Selected Tier:', '_' * 50],
    ]
    
    signature_table = Table(signature_data, colWidths=[1.5*inch, 4*inch])
    signature_table.setStyle(TableStyle([
        ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
        ('FONT', (1, 0), (1, -1), 'Helvetica', 10),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
    ]))
    
    story.append(Spacer(1, 0.2*inch))
    story.append(signature_table)
    
    return story


def generate_proposal_pdf(output_filename="ASHA_Healthcare_Proposal.pdf"):
    """Main function to generate the complete proposal PDF"""
    
    print("🚀 Generating ASHA Healthcare Proposal PDF...")
    
    # Create PDF document
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2.5*cm,
        bottomMargin=2.5*cm,
    )
    
    # Get styles
    styles = create_styles()
    
    # Build the story (content)
    story = []
    
    print("  ✓ Creating cover page...")
    story.extend(create_cover_page(styles))
    
    print("  ✓ Adding executive summary...")
    story.extend(create_executive_summary(styles))
    
    print("  ✓ Adding company overview...")
    story.extend(create_services_overview(styles))
    
    print("  ✓ Creating tier comparison...")
    story.extend(create_tier_comparison(styles))
    
    print("  ✓ Adding detailed scope...")
    story.extend(create_detailed_scope(styles))
    
    print("  ✓ Adding security & compliance...")
    story.extend(create_security_compliance(styles))
    
    print("  ✓ Creating pricing section...")
    story.extend(create_pricing(styles))
    
    print("  ✓ Adding timeline...")
    story.extend(create_timeline(styles))
    
    print("  ✓ Adding terms & conditions...")
    story.extend(create_terms_conditions(styles))
    
    print("  ✓ Creating next steps...")
    story.extend(create_next_steps(styles))
    
    # Build PDF with custom canvas for page numbers
    print("  ✓ Building PDF document...")
    doc.build(story, canvasmaker=NumberedCanvas)
    
    print(f"\n✅ Success! PDF generated: {output_filename}")
    print(f"📄 File location: {os.path.abspath(output_filename)}")
    
    return output_filename


if __name__ == "__main__":
    try:
        # Check if reportlab is installed
        import reportlab
        print("📦 ReportLab version:", reportlab.Version)
        print()
        
        # Generate the PDF
        output_file = generate_proposal_pdf()
        
        print("\n" + "="*60)
        print("🎉 ASHA Healthcare Proposal PDF Ready!")
        print("="*60)
        
    except ImportError:
        print("\n❌ Error: ReportLab not installed!")
        print("\n📥 Please install ReportLab using:")
        print("   pip install reportlab")
        print("\nThen run this script again.")
    except Exception as e:
        print(f"\n❌ Error generating PDF: {str(e)}")
        import traceback
        traceback.print_exc()
