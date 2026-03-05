"""
Certificate Generator for creating PDF certificates for milestone achievements.

This module handles:
- PDF certificate generation at 500 points milestone
- Certificate template with SugandhSetu branding
- Unique certificate ID for verification
- Certificate storage and retrieval
- Generation within 5 seconds
"""

import logging
import os
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from pathlib import Path

# Try to import ReportLab, fall back to WeasyPrint if not available
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
    from reportlab.lib import colors
    PDF_LIBRARY = "reportlab"
except ImportError:
    PDF_LIBRARY = None


logger = logging.getLogger(__name__)


@dataclass
class Milestone:
    """Represents a milestone reward threshold."""
    milestone_id: str
    points_threshold: int
    reward_type: str  # 'certificate', 'gift_hamper'
    description: str


@dataclass
class Certificate:
    """Represents a generated certificate."""
    certificate_id: str
    user_id: str
    milestone_points: int
    achievement_date: datetime
    pdf_path: str
    generated_at: datetime


class CertificateGenerator:
    """
    Certificate Generator for creating PDF certificates for milestone achievements.
    
    Responsibilities:
    - Generate PDF certificate at 500 points milestone
    - Include user name, achievement date, points milestone
    - Include unique certificate identifier for verification
    - Make certificate available within 5 seconds
    - Store certificate PDF for future access
    """
    
    def __init__(self, storage_path: str = "storage/certificates", db_manager=None):
        """
        Initialize certificate generator.
        
        Args:
            storage_path: Directory path for storing certificate PDFs
            db_manager: DatabaseManager instance for database operations (optional)
        """
        self.storage_path = Path(storage_path)
        self.db_manager = db_manager
        
        # Create storage directory if it doesn't exist
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        if PDF_LIBRARY is None:
            logger.warning(
                "ReportLab not available. Install with: pip install reportlab"
            )
        
        logger.info(f"CertificateGenerator initialized with storage path: {self.storage_path}")
    
    def generate_certificate(
        self,
        user_id: str,
        user_name: str,
        milestone: Milestone,
        achievement_date: datetime
    ) -> Certificate:
        """
        Generate PDF certificate for milestone achievement.
        
        Args:
            user_id: User UUID
            user_name: User's full name for certificate
            milestone: Milestone object with threshold and description
            achievement_date: Date when milestone was achieved
            
        Returns:
            Certificate object with PDF path and metadata
            
        Raises:
            RuntimeError: If PDF library is not available
            IOError: If certificate file cannot be written
        """
        if PDF_LIBRARY is None:
            raise RuntimeError(
                "PDF library not available. Install ReportLab: pip install reportlab"
            )
        
        # Generate unique certificate ID
        certificate_id = str(uuid.uuid4())
        
        # Create filename
        filename = f"certificate_{certificate_id}.pdf"
        pdf_path = self.storage_path / filename
        
        # Generate PDF
        self._create_certificate_pdf(
            pdf_path=str(pdf_path),
            certificate_id=certificate_id,
            user_name=user_name,
            milestone_points=milestone.points_threshold,
            achievement_date=achievement_date
        )
        
        # Store certificate record in database if db_manager is available
        if self.db_manager:
            self._store_certificate_record(
                certificate_id=certificate_id,
                user_id=user_id,
                milestone_points=milestone.points_threshold,
                achievement_date=achievement_date,
                pdf_path=str(pdf_path)
            )
        
        logger.info(
            f"Generated certificate {certificate_id} for user {user_id} "
            f"at {milestone.points_threshold} points"
        )
        
        return Certificate(
            certificate_id=certificate_id,
            user_id=user_id,
            milestone_points=milestone.points_threshold,
            achievement_date=achievement_date,
            pdf_path=str(pdf_path),
            generated_at=datetime.utcnow()
        )
    
    def get_certificate(self, certificate_id: str) -> Optional[Certificate]:
        """
        Retrieve existing certificate.
        
        Args:
            certificate_id: Certificate UUID
            
        Returns:
            Certificate object if found, None otherwise
        """
        if not self.db_manager:
            # Without database, try to find file
            filename = f"certificate_{certificate_id}.pdf"
            pdf_path = self.storage_path / filename
            
            if pdf_path.exists():
                return Certificate(
                    certificate_id=certificate_id,
                    user_id="unknown",
                    milestone_points=0,
                    achievement_date=datetime.utcnow(),
                    pdf_path=str(pdf_path),
                    generated_at=datetime.utcnow()
                )
            return None
        
        # Query from database
        query = """
            SELECT 
                certificate_id,
                user_id,
                milestone_points,
                achievement_date,
                pdf_path,
                generated_at
            FROM certificates
            WHERE certificate_id = %(certificate_id)s
        """
        
        result = self.db_manager.execute_query(
            query,
            {'certificate_id': certificate_id}
        )
        
        if not result.rows:
            logger.warning(f"Certificate {certificate_id} not found")
            return None
        
        row = result.rows[0]
        
        return Certificate(
            certificate_id=str(row['certificate_id']),
            user_id=str(row['user_id']),
            milestone_points=row['milestone_points'],
            achievement_date=row['achievement_date'],
            pdf_path=row['pdf_path'],
            generated_at=row['generated_at']
        )
    
    def _create_certificate_pdf(
        self,
        pdf_path: str,
        certificate_id: str,
        user_name: str,
        milestone_points: int,
        achievement_date: datetime
    ) -> None:
        """
        Create certificate PDF using ReportLab.
        
        Args:
            pdf_path: Path where PDF should be saved
            certificate_id: Unique certificate identifier
            user_name: User's full name
            milestone_points: Points milestone achieved
            achievement_date: Date of achievement
        """
        # Create PDF document
        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # Container for PDF elements
        story = []
        
        # Get styles
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=32,
            textColor=colors.HexColor('#2E7D32'),  # Green color for SugandhSetu
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Heading2'],
            fontSize=20,
            textColor=colors.HexColor('#1B5E20'),
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontSize=14,
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica'
        )
        
        name_style = ParagraphStyle(
            'CustomName',
            parent=styles['Heading2'],
            fontSize=24,
            textColor=colors.HexColor('#1565C0'),  # Blue for emphasis
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        footer_style = ParagraphStyle(
            'CustomFooter',
            parent=styles['BodyText'],
            fontSize=10,
            textColor=colors.grey,
            alignment=TA_CENTER,
            fontName='Helvetica'
        )
        
        # Add spacing from top
        story.append(Spacer(1, 0.5 * inch))
        
        # Title
        title = Paragraph("SugandhSetu", title_style)
        story.append(title)
        
        # Certificate heading
        cert_heading = Paragraph("Certificate of Achievement", subtitle_style)
        story.append(cert_heading)
        
        story.append(Spacer(1, 0.3 * inch))
        
        # Certificate text
        cert_text = Paragraph("This is to certify that", body_style)
        story.append(cert_text)
        
        story.append(Spacer(1, 0.2 * inch))
        
        # User name (prominent)
        name = Paragraph(user_name, name_style)
        story.append(name)
        
        story.append(Spacer(1, 0.2 * inch))
        
        # Achievement description
        achievement_text = Paragraph(
            f"has successfully achieved the milestone of <b>{milestone_points} points</b> "
            f"in the SugandhSetu Agro-Waste Management Platform, demonstrating outstanding "
            f"commitment to environmental sustainability and waste reduction.",
            body_style
        )
        story.append(achievement_text)
        
        story.append(Spacer(1, 0.3 * inch))
        
        # Achievement date
        date_text = Paragraph(
            f"Achievement Date: <b>{achievement_date.strftime('%B %d, %Y')}</b>",
            body_style
        )
        story.append(date_text)
        
        story.append(Spacer(1, 0.5 * inch))
        
        # Certificate ID (for verification)
        cert_id_text = Paragraph(
            f"Certificate ID: {certificate_id}",
            footer_style
        )
        story.append(cert_id_text)
        
        # Generated date
        generated_text = Paragraph(
            f"Generated on: {datetime.utcnow().strftime('%B %d, %Y')}",
            footer_style
        )
        story.append(generated_text)
        
        # Build PDF
        doc.build(story)
        
        logger.debug(f"Created certificate PDF at {pdf_path}")
    
    def _store_certificate_record(
        self,
        certificate_id: str,
        user_id: str,
        milestone_points: int,
        achievement_date: datetime,
        pdf_path: str
    ) -> None:
        """
        Store certificate record in database.
        
        Args:
            certificate_id: Certificate UUID
            user_id: User UUID
            milestone_points: Points milestone achieved
            achievement_date: Date of achievement
            pdf_path: Path to PDF file
        """
        query = """
            INSERT INTO certificates 
                (certificate_id, user_id, milestone_points, achievement_date, pdf_path)
            VALUES 
                (%(certificate_id)s, %(user_id)s, %(milestone_points)s, 
                 %(achievement_date)s, %(pdf_path)s)
        """
        
        self.db_manager.execute_query(
            query,
            {
                'certificate_id': certificate_id,
                'user_id': user_id,
                'milestone_points': milestone_points,
                'achievement_date': achievement_date,
                'pdf_path': pdf_path
            }
        )
        
        logger.debug(f"Stored certificate record {certificate_id} in database")
