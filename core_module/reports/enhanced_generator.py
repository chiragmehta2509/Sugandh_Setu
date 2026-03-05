"""
Enhanced Report Generator for creating comprehensive PDF reports for waste submissions.

This module extends the existing report generator with features for:
- Embedding waste images in PDF reports with Pillow optimization
- Including user details (name, contact, location)
- Including waste classification and confidence score
- Including all product recommendations
- Including points earned and total balance
- Including submission timestamp and unique ID
- Including SugandhSetu logo and branding
- Formatting for A4 paper size
- Generating within 5 seconds
"""

import logging
import os
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path
from io import BytesIO

# Try to import ReportLab for PDF generation
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
    from reportlab.lib import colors
    PDF_LIBRARY = "reportlab"
except ImportError:
    PDF_LIBRARY = None

# Try to import Pillow for image optimization
try:
    from PIL import Image as PILImage
    IMAGE_LIBRARY = "pillow"
except ImportError:
    IMAGE_LIBRARY = None

from core_module.reports.generator import ReportGenerator
from core_module.reports.models import Report, ReportFormat


logger = logging.getLogger(__name__)


@dataclass
class SubmissionReportData:
    """Data structure for submission report generation."""
    submission_id: str
    user_name: str
    user_contact: str
    user_location: str
    image_path: str
    waste_type: str
    classification_confidence: float
    product_recommendations: List[Dict[str, Any]]
    points_earned: int
    total_balance: int
    submission_timestamp: datetime
    weight_kg: float


class EnhancedReportGenerator(ReportGenerator):
    """
    Enhanced Report Generator extending the existing report generator.
    
    Provides comprehensive PDF reports for waste submissions with:
    - Embedded waste images (optimized with Pillow)
    - User details and location
    - Classification results
    - Product recommendations
    - Points information
    - SugandhSetu branding
    """
    
    def __init__(self, db_manager, template_engine=None, storage_path: str = "storage/reports"):
        """
        Initialize enhanced report generator.
        
        Args:
            db_manager: DatabaseManager instance
            template_engine: TemplateEngine for rendering reports (optional)
            storage_path: Directory path for storing report PDFs
        """
        super().__init__(db_manager, template_engine)
        self.storage_path = Path(storage_path)
        
        # Create storage directory if it doesn't exist
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        if PDF_LIBRARY is None:
            logger.warning(
                "ReportLab not available. Install with: pip install reportlab"
            )
        
        if IMAGE_LIBRARY is None:
            logger.warning(
                "Pillow not available. Install with: pip install Pillow"
            )
        
        logger.info(f"EnhancedReportGenerator initialized with storage path: {self.storage_path}")
    
    def generate_submission_report(
        self,
        submission_id: str,
        include_image: bool = True
    ) -> Report:
        """
        Generate comprehensive PDF report for submission.
        
        Args:
            submission_id: Submission UUID to generate report for
            include_image: Whether to include waste image in report
            
        Returns:
            Report object with PDF content and metadata
            
        Raises:
            ValueError: If submission not found
            RuntimeError: If PDF library not available
        """
        if PDF_LIBRARY is None:
            raise RuntimeError(
                "PDF library not available. Install ReportLab: pip install reportlab"
            )
        
        # Fetch submission data from database
        report_data = self._fetch_submission_data(submission_id)
        
        # Generate unique report ID
        report_id = str(uuid.uuid4())
        
        # Create filename
        filename = f"submission_report_{submission_id}.pdf"
        pdf_path = self.storage_path / filename
        
        # Generate PDF
        self._create_submission_pdf(
            pdf_path=str(pdf_path),
            report_data=report_data,
            include_image=include_image
        )
        
        # Read PDF content
        with open(pdf_path, 'rb') as f:
            content = f.read()
        
        logger.info(
            f"Generated submission report {report_id} for submission {submission_id}"
        )
        
        return Report(
            report_id=report_id,
            report_type='submission',
            format=ReportFormat.PDF,
            content=content,
            size_bytes=len(content),
            generated_at=datetime.utcnow(),
            version=self.version,
            metadata={
                'submission_id': submission_id,
                'include_image': include_image,
                'pdf_path': str(pdf_path)
            }
        )
    
    def embed_image(self, image_path: str, max_size_mb: float = 1.0) -> Optional[str]:
        """
        Embed and optimize image for PDF.
        
        Resizes images larger than max_size_mb while maintaining aspect ratio.
        
        Args:
            image_path: Path to image file
            max_size_mb: Maximum size in MB before optimization
            
        Returns:
            Path to optimized image, or None if image processing fails
        """
        if IMAGE_LIBRARY is None:
            logger.warning("Pillow not available, returning original image path")
            return image_path
        
        try:
            # Check if file exists
            if not os.path.exists(image_path):
                logger.error(f"Image file not found: {image_path}")
                return None
            
            # Check file size
            file_size_mb = os.path.getsize(image_path) / (1024 * 1024)
            
            if file_size_mb <= max_size_mb:
                # Image is small enough, return original path
                return image_path
            
            # Open and optimize image
            img = PILImage.open(image_path)
            
            # Calculate new dimensions to reduce file size
            # Aim for approximately max_size_mb by scaling dimensions
            scale_factor = (max_size_mb / file_size_mb) ** 0.5
            new_width = int(img.width * scale_factor)
            new_height = int(img.height * scale_factor)
            
            # Resize image maintaining aspect ratio
            img_resized = img.resize((new_width, new_height), PILImage.Resampling.LANCZOS)
            
            # Create optimized filename
            path_obj = Path(image_path)
            optimized_path = path_obj.parent / f"{path_obj.stem}_optimized{path_obj.suffix}"
            
            # Save optimized image
            img_resized.save(optimized_path, optimize=True, quality=85)
            
            optimized_size_mb = os.path.getsize(optimized_path) / (1024 * 1024)
            logger.info(
                f"Optimized image from {file_size_mb:.2f}MB to {optimized_size_mb:.2f}MB"
            )
            
            return str(optimized_path)
            
        except Exception as e:
            logger.error(f"Failed to optimize image: {e}")
            return image_path
    
    def _fetch_submission_data(self, submission_id: str) -> SubmissionReportData:
        """
        Fetch submission data from database.
        
        Args:
            submission_id: Submission UUID
            
        Returns:
            SubmissionReportData object
            
        Raises:
            ValueError: If submission not found
        """
        # Query submission with user details and classification
        query = """
            SELECT 
                s.submission_id,
                u.username,
                u.contact_number,
                s.latitude,
                s.longitude,
                s.image_path,
                s.waste_type,
                s.classification_confidence,
                s.points_awarded,
                s.weight_kg,
                s.created_at,
                COALESCE(
                    (SELECT SUM(points_awarded) 
                     FROM points_transactions 
                     WHERE user_id = s.user_id 
                     AND created_at <= s.created_at),
                    0
                ) as total_balance
            FROM submissions s
            JOIN users u ON s.user_id = u.user_id
            WHERE s.submission_id = %(submission_id)s
        """
        
        result = self.db_manager.execute_query(query, {'submission_id': submission_id})
        
        if not result.rows:
            raise ValueError(f"Submission {submission_id} not found")
        
        row = result.rows[0]
        
        # Format location
        if row[3] and row[4]:  # latitude and longitude
            location = f"Lat: {row[3]:.6f}, Lon: {row[4]:.6f}"
        else:
            location = "Location not provided"
        
        # Fetch product recommendations
        recommendations = self._fetch_product_recommendations(row[6])  # waste_type
        
        return SubmissionReportData(
            submission_id=str(row[0]),
            user_name=row[1],
            user_contact=row[2] or "Not provided",
            user_location=location,
            image_path=row[5],
            waste_type=row[6] or "Unknown",
            classification_confidence=float(row[7]) if row[7] else 0.0,
            product_recommendations=recommendations,
            points_earned=row[8] or 0,
            total_balance=row[11] or 0,
            submission_timestamp=row[10],
            weight_kg=float(row[9]) if row[9] else 0.0
        )
    
    def _fetch_product_recommendations(self, waste_type: str) -> List[Dict[str, Any]]:
        """
        Fetch product recommendations for waste type.
        
        Args:
            waste_type: Type of waste (citrus_fruit, non_citrus_fruit)
            
        Returns:
            List of product recommendation dictionaries
        """
        query = """
            SELECT 
                product_name,
                description,
                economic_value_inr,
                processing_method
            FROM product_recommendations
            WHERE waste_type = %(waste_type)s
        """
        
        result = self.db_manager.execute_query(query, {'waste_type': waste_type})
        
        recommendations = []
        for row in result.rows:
            recommendations.append({
                'product_name': row[0],
                'description': row[1],
                'economic_value_inr': float(row[2]) if row[2] else None,
                'processing_method': row[3]
            })
        
        return recommendations
    
    def _create_submission_pdf(
        self,
        pdf_path: str,
        report_data: SubmissionReportData,
        include_image: bool
    ) -> None:
        """
        Create submission PDF using ReportLab.
        
        Args:
            pdf_path: Path where PDF should be saved
            report_data: Submission data for report
            include_image: Whether to include waste image
        """
        # Create PDF document
        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=50,
            bottomMargin=50
        )
        
        # Container for PDF elements
        story = []
        
        # Get styles
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=28,
            textColor=colors.HexColor('#2E7D32'),  # Green color for SugandhSetu
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1B5E20'),
            spaceAfter=10,
            spaceBefore=15,
            fontName='Helvetica-Bold'
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontSize=11,
            spaceAfter=8,
            fontName='Helvetica'
        )
        
        footer_style = ParagraphStyle(
            'CustomFooter',
            parent=styles['BodyText'],
            fontSize=9,
            textColor=colors.grey,
            alignment=TA_CENTER,
            fontName='Helvetica'
        )
        
        # Add SugandhSetu branding
        title = Paragraph("SugandhSetu", title_style)
        story.append(title)
        
        subtitle = Paragraph("Agro-Waste Management Platform", body_style)
        subtitle.alignment = TA_CENTER
        story.append(subtitle)
        
        story.append(Spacer(1, 0.3 * inch))
        
        # Report title
        report_title = Paragraph("Waste Submission Report", heading_style)
        report_title.alignment = TA_CENTER
        story.append(report_title)
        
        story.append(Spacer(1, 0.2 * inch))
        
        # Submission details section
        story.append(Paragraph("Submission Details", heading_style))
        
        submission_data = [
            ['Submission ID:', report_data.submission_id],
            ['Submission Date:', report_data.submission_timestamp.strftime('%B %d, %Y at %I:%M %p')],
            ['Weight:', f"{report_data.weight_kg} kg"]
        ]
        
        submission_table = Table(submission_data, colWidths=[2*inch, 4*inch])
        submission_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#1B5E20')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        story.append(submission_table)
        
        story.append(Spacer(1, 0.15 * inch))
        
        # User details section
        story.append(Paragraph("User Information", heading_style))
        
        user_data = [
            ['Name:', report_data.user_name],
            ['Contact:', report_data.user_contact],
            ['Location:', report_data.user_location]
        ]
        
        user_table = Table(user_data, colWidths=[2*inch, 4*inch])
        user_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#1B5E20')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        story.append(user_table)
        
        story.append(Spacer(1, 0.15 * inch))
        
        # Waste image section
        if include_image and report_data.image_path:
            story.append(Paragraph("Waste Image", heading_style))
            
            # Optimize and embed image
            optimized_image_path = self.embed_image(report_data.image_path, max_size_mb=1.0)
            
            if optimized_image_path and os.path.exists(optimized_image_path):
                try:
                    img = Image(optimized_image_path)
                    
                    # Scale image to fit page width (max 4 inches)
                    max_width = 4 * inch
                    max_height = 3 * inch
                    
                    # Calculate aspect ratio
                    aspect = img.imageWidth / img.imageHeight
                    
                    if img.imageWidth > max_width:
                        img.drawWidth = max_width
                        img.drawHeight = max_width / aspect
                    
                    if img.drawHeight > max_height:
                        img.drawHeight = max_height
                        img.drawWidth = max_height * aspect
                    
                    story.append(img)
                    story.append(Spacer(1, 0.1 * inch))
                except Exception as e:
                    logger.error(f"Failed to embed image: {e}")
                    story.append(Paragraph(
                        f"<i>Image unavailable: {os.path.basename(report_data.image_path)}</i>",
                        body_style
                    ))
            else:
                story.append(Paragraph(
                    f"<i>Image unavailable: {os.path.basename(report_data.image_path)}</i>",
                    body_style
                ))
            
            story.append(Spacer(1, 0.15 * inch))
        
        # Classification results section
        story.append(Paragraph("Classification Results", heading_style))
        
        waste_type_display = report_data.waste_type.replace('_', ' ').title()
        confidence_percent = report_data.classification_confidence * 100
        
        classification_data = [
            ['Waste Type:', waste_type_display],
            ['Confidence Score:', f"{confidence_percent:.1f}%"]
        ]
        
        classification_table = Table(classification_data, colWidths=[2*inch, 4*inch])
        classification_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#1B5E20')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        story.append(classification_table)
        
        story.append(Spacer(1, 0.15 * inch))
        
        # Product recommendations section
        if report_data.product_recommendations:
            story.append(Paragraph("Product Recommendations", heading_style))
            
            for i, rec in enumerate(report_data.product_recommendations, 1):
                rec_text = f"<b>{i}. {rec['product_name']}</b><br/>"
                rec_text += f"{rec['description']}<br/>"
                
                if rec.get('economic_value_inr'):
                    rec_text += f"<i>Economic Value: ₹{rec['economic_value_inr']:.2f} per kg</i><br/>"
                
                if rec.get('processing_method'):
                    rec_text += f"<i>Processing: {rec['processing_method']}</i>"
                
                story.append(Paragraph(rec_text, body_style))
                story.append(Spacer(1, 0.1 * inch))
            
            story.append(Spacer(1, 0.1 * inch))
        
        # Points information section
        story.append(Paragraph("Points Information", heading_style))
        
        points_data = [
            ['Points Earned:', f"{report_data.points_earned} points"],
            ['Total Balance:', f"{report_data.total_balance} points"]
        ]
        
        points_table = Table(points_data, colWidths=[2*inch, 4*inch])
        points_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#1B5E20')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        story.append(points_table)
        
        story.append(Spacer(1, 0.3 * inch))
        
        # Footer
        footer_text = Paragraph(
            f"Generated on: {datetime.utcnow().strftime('%B %d, %Y at %I:%M %p UTC')}<br/>"
            f"Report ID: {report_data.submission_id}",
            footer_style
        )
        story.append(footer_text)
        
        # Build PDF
        doc.build(story)
        
        logger.debug(f"Created submission PDF at {pdf_path}")
