"""
Report generation API endpoints.

Provides endpoints for generating analysis, activity, and environmental reports.
"""

from flask import Blueprint, request, jsonify, make_response, g, current_app, send_file
from datetime import datetime
import logging
import gzip
import os

from core_module.api.middleware import require_auth
from core_module.reports.models import ReportFormat, TimePeriod, GeographicLevel


logger = logging.getLogger(__name__)
reports_bp = Blueprint('reports', __name__)

# In-memory report storage for MVP (in production, use file storage or S3)
_report_storage = {}

# Global service instance for enhanced report generator
_enhanced_report_generator = None


def init_enhanced_report_service(enhanced_report_generator):
    """
    Initialize the enhanced report generator for this blueprint.
    
    Args:
        enhanced_report_generator: EnhancedReportGenerator instance
    """
    global _enhanced_report_generator
    _enhanced_report_generator = enhanced_report_generator
    logger.info("Enhanced report generator initialized for reports blueprint")


def get_enhanced_report_generator():
    """
    Get the enhanced report generator instance.
    
    Returns:
        EnhancedReportGenerator instance
        
    Raises:
        RuntimeError: If enhanced report generator not initialized
    """
    if _enhanced_report_generator is None:
        raise RuntimeError("Enhanced report generator not initialized")
    return _enhanced_report_generator


@reports_bp.route('/analysis', methods=['POST'])
@require_auth
def generate_analysis_report():
    """
    Generate analysis results report.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Request:
        {
            "analysis_id": "uuid",
            "format": "pdf|json|csv",
            "language": "en|hi|ta|te|bn|mr|gu|kn|ml|pa"
        }
    
    Response (200 OK):
        {
            "report_id": "uuid",
            "format": "pdf",
            "size_bytes": 245678,
            "download_url": "/api/v1/reports/download/{report_id}",
            "generated_at": "2024-01-15T10:30:00Z",
            "version": "1.0"
        }
    """
    try:
        data = request.get_json()
        
        if not data:
            return make_response(jsonify({
                'error': 'Request body must be JSON',
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        analysis_id = data.get('analysis_id')
        report_format = data.get('format', 'json')
        language = data.get('language', 'en')
        
        if not analysis_id:
            return make_response(jsonify({
                'error': 'analysis_id is required',
                'error_code': 'MISSING_PARAMETER'
            }), 400)
        
        if report_format not in ['pdf', 'json', 'csv']:
            return make_response(jsonify({
                'error': 'format must be one of: pdf, json, csv',
                'error_code': 'INVALID_FORMAT'
            }), 400)
        
        # Get report generator from app context
        report_generator = current_app.config.get('report_generator')
        if not report_generator:
            logger.error("ReportGenerator not configured in app")
            return make_response(jsonify({
                'error': 'Report generation service not available',
                'error_code': 'SERVICE_UNAVAILABLE'
            }), 503)
        
        # Generate report
        try:
            format_enum = ReportFormat(report_format)
            report = report_generator.generate_analysis_report(
                analysis_id=analysis_id,
                format=format_enum,
                language=language
            )
        except ValueError as e:
            logger.warning(f"Invalid analysis report request: {str(e)}")
            return make_response(jsonify({
                'error': str(e),
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        # Store report for download
        _report_storage[report.report_id] = report
        
        logger.info(f"Generated analysis report: {report.report_id}, format: {report_format}")
        
        return make_response(jsonify({
            'report_id': report.report_id,
            'format': report.format.value,
            'size_bytes': report.size_bytes,
            'download_url': f'/api/v1/reports/download/{report.report_id}',
            'generated_at': report.generated_at.isoformat() + 'Z',
            'version': report.version
        }), 200)
        
    except Exception as e:
        logger.error(f"Analysis report error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred during report generation',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@reports_bp.route('/activity', methods=['POST'])
@require_auth
def generate_activity_report():
    """
    Generate user activity report.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Request:
        {
            "user_id": "uuid",
            "time_period": "daily|weekly|monthly|custom",
            "start_date": "2024-01-01",
            "end_date": "2024-01-31",
            "format": "pdf|json|csv",
            "page": 1,
            "page_size": 1000
        }
    
    Response (200 OK):
        {
            "report_id": "uuid",
            "format": "json",
            "total_records": 5432,
            "page": 1,
            "page_size": 1000,
            "total_pages": 6,
            "download_url": "/api/v1/reports/download/{report_id}",
            "generated_at": "2024-01-15T10:30:00Z"
        }
    """
    try:
        data = request.get_json()
        
        if not data:
            return make_response(jsonify({
                'error': 'Request body must be JSON',
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        user_id = data.get('user_id')
        time_period = data.get('time_period', 'monthly')
        report_format = data.get('format', 'json')
        page = data.get('page', 1)
        page_size = data.get('page_size', 1000)
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        if not user_id:
            return make_response(jsonify({
                'error': 'user_id is required',
                'error_code': 'MISSING_PARAMETER'
            }), 400)
        
        if time_period not in ['daily', 'weekly', 'monthly', 'custom']:
            return make_response(jsonify({
                'error': 'time_period must be one of: daily, weekly, monthly, custom',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        if page_size > 1000:
            return make_response(jsonify({
                'error': 'page_size cannot exceed 1000',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        # Get report generator from app context
        report_generator = current_app.config.get('report_generator')
        if not report_generator:
            logger.error("ReportGenerator not configured in app")
            return make_response(jsonify({
                'error': 'Report generation service not available',
                'error_code': 'SERVICE_UNAVAILABLE'
            }), 503)
        
        # Generate report
        try:
            format_enum = ReportFormat(report_format)
            period_enum = TimePeriod(time_period)
            report = report_generator.generate_activity_report(
                user_id=user_id,
                time_period=period_enum,
                format=format_enum,
                start_date=start_date,
                end_date=end_date,
                page=page,
                page_size=page_size
            )
        except ValueError as e:
            logger.warning(f"Invalid activity report request: {str(e)}")
            return make_response(jsonify({
                'error': str(e),
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        # Store report for download
        _report_storage[report.report_id] = report
        
        logger.info(f"Generated activity report: {report.report_id}, user: {user_id}")
        
        return make_response(jsonify({
            'report_id': report.report_id,
            'format': report.format.value,
            'total_records': report.metadata.get('total_records', 0),
            'page': report.metadata.get('page', 1),
            'page_size': report.metadata.get('page_size', 1000),
            'total_pages': report.metadata.get('total_pages', 1),
            'download_url': f'/api/v1/reports/download/{report.report_id}',
            'generated_at': report.generated_at.isoformat() + 'Z'
        }), 200)
        
    except Exception as e:
        logger.error(f"Activity report error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred during report generation',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@reports_bp.route('/environmental', methods=['POST'])
@require_auth
def generate_environmental_report():
    """
    Generate environmental impact report.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Request:
        {
            "geographic_level": "region|district|state",
            "region_id": "string",
            "time_period": "daily|weekly|monthly|custom",
            "start_date": "2024-01-01",
            "end_date": "2024-01-31",
            "format": "pdf|json|csv"
        }
    
    Response (200 OK):
        {
            "report_id": "uuid",
            "format": "pdf",
            "size_bytes": 387654,
            "download_url": "/api/v1/reports/download/{report_id}",
            "generated_at": "2024-01-15T10:30:00Z",
            "metrics": {
                "total_waste_processed_kg": 125000,
                "co2_reduction_kg": 31250,
                "resource_conservation_score": 8.5
            }
        }
    """
    try:
        data = request.get_json()
        
        if not data:
            return make_response(jsonify({
                'error': 'Request body must be JSON',
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        geographic_level = data.get('geographic_level')
        region_id = data.get('region_id')
        time_period = data.get('time_period', 'monthly')
        report_format = data.get('format', 'json')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        if not geographic_level:
            return make_response(jsonify({
                'error': 'geographic_level is required',
                'error_code': 'MISSING_PARAMETER'
            }), 400)
        
        if geographic_level not in ['region', 'district', 'state']:
            return make_response(jsonify({
                'error': 'geographic_level must be one of: region, district, state',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        if not region_id:
            return make_response(jsonify({
                'error': 'region_id is required',
                'error_code': 'MISSING_PARAMETER'
            }), 400)
        
        # Get report generator from app context
        report_generator = current_app.config.get('report_generator')
        if not report_generator:
            logger.error("ReportGenerator not configured in app")
            return make_response(jsonify({
                'error': 'Report generation service not available',
                'error_code': 'SERVICE_UNAVAILABLE'
            }), 503)
        
        # Generate report
        try:
            format_enum = ReportFormat(report_format)
            level_enum = GeographicLevel(geographic_level)
            period_enum = TimePeriod(time_period)
            report = report_generator.generate_environmental_report(
                geographic_level=level_enum,
                region_id=region_id,
                time_period=period_enum,
                format=format_enum,
                start_date=start_date,
                end_date=end_date
            )
        except ValueError as e:
            logger.warning(f"Invalid environmental report request: {str(e)}")
            return make_response(jsonify({
                'error': str(e),
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        # Store report for download
        _report_storage[report.report_id] = report
        
        logger.info(f"Generated environmental report: {report.report_id}, level: {geographic_level}")
        
        return make_response(jsonify({
            'report_id': report.report_id,
            'format': report.format.value,
            'size_bytes': report.size_bytes,
            'download_url': f'/api/v1/reports/download/{report.report_id}',
            'generated_at': report.generated_at.isoformat() + 'Z',
            'metrics': report.metadata.get('metrics', {})
        }), 200)
        
    except Exception as e:
        logger.error(f"Environmental report error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred during report generation',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@reports_bp.route('/download/<report_id>', methods=['GET'])
@require_auth
def download_report(report_id):
    """
    Download a generated report.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (200 OK):
        Binary report data with appropriate Content-Type header
    """
    try:
        # Retrieve report from storage
        report = _report_storage.get(report_id)
        
        if not report:
            return make_response(jsonify({
                'error': 'Report not found',
                'error_code': 'REPORT_NOT_FOUND'
            }), 404)
        
        logger.info(f"Report download: {report_id}")
        
        # Determine content type based on format
        content_types = {
            ReportFormat.JSON: 'application/json',
            ReportFormat.CSV: 'text/csv',
            ReportFormat.PDF: 'application/pdf'
        }
        
        content_type = content_types.get(report.format, 'application/octet-stream')
        
        # Create response with compressed content
        response = make_response(report.content)
        response.headers['Content-Type'] = content_type
        response.headers['Content-Encoding'] = 'gzip'
        response.headers['Content-Disposition'] = f'attachment; filename="{report_id}.{report.format.value}.gz"'
        response.headers['Content-Length'] = str(len(report.content))
        
        return response
        
    except Exception as e:
        logger.error(f"Report download error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred during report download',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@reports_bp.route('/submission/<submission_id>', methods=['GET'])
@require_auth
def generate_submission_report(submission_id):
    """
    Generate comprehensive PDF report for submission with embedded image.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Query Parameters:
        - include_image (optional): Include image in PDF (default: true)
    
    Response (200 OK):
        Content-Type: application/pdf
        Content-Disposition: attachment; filename="submission_{submission_id}.pdf"
        
        [PDF binary data]
    
    Response (404 Not Found):
        {
            "error": "Submission not found",
            "error_code": "SUBMISSION-001"
        }
    
    Generation Time: <5 seconds
    Rate Limit: 20 reports per hour
    """
    try:
        user_id = g.get('user_id')
        
        if not user_id:
            return make_response(jsonify({
                'error': 'User ID not found in session',
                'error_code': 'AUTH-004'
            }), 401)
        
        # Parse query parameters
        include_image = request.args.get('include_image', 'true').lower() == 'true'
        
        # Get enhanced report generator
        report_generator = get_enhanced_report_generator()
        
        # Generate report
        try:
            report_path = report_generator.generate_submission_report(
                submission_id=submission_id,
                include_image=include_image
            )
            
            if not report_path:
                return make_response(jsonify({
                    'error': 'Submission not found',
                    'error_code': 'SUBMISSION-001'
                }), 404)
            
            # Verify file exists
            if not os.path.exists(report_path):
                logger.error(f"Generated report file not found: {report_path}")
                return make_response(jsonify({
                    'error': 'Report file not found',
                    'error_code': 'REPORT-003'
                }), 500)
            
            logger.info(
                f"Generated submission report for {submission_id} "
                f"(include_image={include_image})"
            )
            
            # Send PDF file
            return send_file(
                report_path,
                mimetype='application/pdf',
                as_attachment=True,
                download_name=f"submission_{submission_id}.pdf"
            )
            
        except PermissionError:
            logger.warning(
                f"User {user_id} attempted to access submission {submission_id} "
                "without permission"
            )
            return make_response(jsonify({
                'error': 'Access denied',
                'error_code': 'SUBMISSION-002'
            }), 403)
        except ValueError as e:
            logger.warning(f"Invalid submission report request: {str(e)}")
            return make_response(jsonify({
                'error': str(e),
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
    except FileNotFoundError:
        logger.error(f"Report file not found for submission: {submission_id}")
        return make_response(jsonify({
            'error': 'Report file not found',
            'error_code': 'REPORT-003'
        }), 404)
    except Exception as e:
        logger.error(f"Submission report generation error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred during report generation',
            'error_code': 'INTERNAL_ERROR'
        }), 500)
