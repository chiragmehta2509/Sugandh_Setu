"""
Points and Rewards API endpoints.

Provides endpoints for points balance, history, milestone progress,
and certificate downloads.
"""

from flask import Blueprint, request, jsonify, make_response, g, send_file
from datetime import datetime
import logging
from typing import Optional

from core_module.api.middleware import require_auth


logger = logging.getLogger(__name__)
points_bp = Blueprint('points', __name__)

# Global service instances (will be set by init functions)
_points_engine = None
_certificate_generator = None


def init_points_services(points_engine, certificate_generator):
    """
    Initialize the points engine and certificate generator for this blueprint.
    
    Args:
        points_engine: PointsEngine instance
        certificate_generator: CertificateGenerator instance
    """
    global _points_engine, _certificate_generator
    _points_engine = points_engine
    _certificate_generator = certificate_generator
    logger.info("Points services initialized for points blueprint")


def get_points_engine():
    """
    Get the points engine instance.
    
    Returns:
        PointsEngine instance
        
    Raises:
        RuntimeError: If points engine not initialized
    """
    if _points_engine is None:
        raise RuntimeError("Points engine not initialized")
    return _points_engine


def get_certificate_generator():
    """
    Get the certificate generator instance.
    
    Returns:
        CertificateGenerator instance
        
    Raises:
        RuntimeError: If certificate generator not initialized
    """
    if _certificate_generator is None:
        raise RuntimeError("Certificate generator not initialized")
    return _certificate_generator


@points_bp.route('/balance', methods=['GET'])
@require_auth
def get_balance():
    """
    Get current points balance for authenticated user.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (200 OK):
        {
            "user_id": "uuid",
            "total_points": 750,
            "transaction_count": 15,
            "last_transaction_at": "2024-01-15T10:30:00Z"
        }
    
    Performance: <50ms (cached via materialized view)
    """
    try:
        user_id = g.get('user_id')
        
        if not user_id:
            return make_response(jsonify({
                'error': 'User ID not found in session',
                'error_code': 'AUTH-004'
            }), 401)
        
        points_engine = get_points_engine()
        
        # Get balance from materialized view
        balance = points_engine.get_user_balance(user_id)
        
        # Get transaction count and last transaction
        history = points_engine.get_points_history(user_id, page=1, page_size=1)
        transaction_count_query = """
            SELECT COUNT(*) as count
            FROM points_transactions
            WHERE user_id = %(user_id)s
        """
        
        result = points_engine.db_manager.execute_query(
            transaction_count_query,
            {'user_id': user_id}
        )
        
        transaction_count = result.rows[0]['count'] if result.rows else 0
        last_transaction_at = history[0].created_at if history else None
        
        logger.info(f"Retrieved balance for user {user_id}: {balance} points")
        
        response_data = {
            'user_id': user_id,
            'total_points': balance,
            'transaction_count': transaction_count
        }
        
        if last_transaction_at:
            response_data['last_transaction_at'] = last_transaction_at.isoformat() + 'Z'
        
        return make_response(jsonify(response_data), 200)
        
    except Exception as e:
        logger.error(f"Balance retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving balance',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@points_bp.route('/history', methods=['GET'])
@require_auth
def get_history():
    """
    Get paginated points transaction history.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Query Parameters:
        - page (optional): Page number (default: 1)
        - page_size (optional): Items per page (default: 50, max: 100)
        - start_date (optional): Filter from date (ISO 8601)
        - end_date (optional): Filter to date (ISO 8601)
    
    Response (200 OK):
        {
            "transactions": [
                {
                    "transaction_id": "uuid",
                    "submission_id": "uuid",
                    "points_awarded": 40,
                    "balance_after": 750,
                    "created_at": "2024-01-15T10:30:00Z"
                }
            ],
            "page": 1,
            "page_size": 50,
            "total_count": 15,
            "total_pages": 1
        }
    """
    try:
        user_id = g.get('user_id')
        
        if not user_id:
            return make_response(jsonify({
                'error': 'User ID not found in session',
                'error_code': 'AUTH-004'
            }), 401)
        
        # Parse query parameters
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 50, type=int)
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Validate parameters
        if page < 1:
            return make_response(jsonify({
                'error': 'Page must be >= 1',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        if page_size < 1 or page_size > 100:
            return make_response(jsonify({
                'error': 'Page size must be between 1 and 100',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        points_engine = get_points_engine()
        
        # Build query with date filtering
        offset = (page - 1) * page_size
        
        query = """
            SELECT 
                transaction_id,
                user_id,
                submission_id,
                points_awarded,
                balance_after,
                created_at
            FROM points_transactions
            WHERE user_id = %(user_id)s
        """
        
        params = {'user_id': user_id, 'limit': page_size, 'offset': offset}
        
        # Add date filters if provided
        if start_date:
            try:
                datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                query += " AND created_at >= %(start_date)s"
                params['start_date'] = start_date
            except ValueError:
                return make_response(jsonify({
                    'error': 'Invalid start_date format. Use ISO 8601 format.',
                    'error_code': 'INVALID_PARAMETER'
                }), 400)
        
        if end_date:
            try:
                datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                query += " AND created_at <= %(end_date)s"
                params['end_date'] = end_date
            except ValueError:
                return make_response(jsonify({
                    'error': 'Invalid end_date format. Use ISO 8601 format.',
                    'error_code': 'INVALID_PARAMETER'
                }), 400)
        
        query += " ORDER BY created_at DESC LIMIT %(limit)s OFFSET %(offset)s"
        
        # Get transactions
        result = points_engine.db_manager.execute_query(query, params)
        
        transactions = [
            {
                'transaction_id': str(row['transaction_id']),
                'submission_id': str(row['submission_id']),
                'points_awarded': row['points_awarded'],
                'balance_after': row['balance_after'],
                'created_at': row['created_at'].isoformat() + 'Z'
            }
            for row in result.rows
        ]
        
        # Get total count for pagination
        count_query = """
            SELECT COUNT(*) as count
            FROM points_transactions
            WHERE user_id = %(user_id)s
        """
        
        count_params = {'user_id': user_id}
        
        if start_date:
            count_query += " AND created_at >= %(start_date)s"
            count_params['start_date'] = start_date
        
        if end_date:
            count_query += " AND created_at <= %(end_date)s"
            count_params['end_date'] = end_date
        
        count_result = points_engine.db_manager.execute_query(count_query, count_params)
        total_count = count_result.rows[0]['count'] if count_result.rows else 0
        total_pages = (total_count + page_size - 1) // page_size
        
        logger.info(
            f"Retrieved {len(transactions)} transactions for user {user_id} "
            f"(page {page}/{total_pages})"
        )
        
        return make_response(jsonify({
            'transactions': transactions,
            'page': page,
            'page_size': page_size,
            'total_count': total_count,
            'total_pages': total_pages
        }), 200)
        
    except Exception as e:
        logger.error(f"History retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving history',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@points_bp.route('/milestone-progress', methods=['GET'])
@require_auth
def get_milestone_progress():
    """
    Get progress toward next milestone.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (200 OK):
        {
            "current_points": 750,
            "next_milestone": 1000,
            "points_needed": 250,
            "progress_percentage": 75.0,
            "achieved_milestones": [
                {
                    "milestone_id": "uuid",
                    "points_threshold": 500,
                    "reward_type": "certificate",
                    "achieved_at": "2024-01-10T14:20:00Z"
                }
            ]
        }
    """
    try:
        user_id = g.get('user_id')
        
        if not user_id:
            return make_response(jsonify({
                'error': 'User ID not found in session',
                'error_code': 'AUTH-004'
            }), 401)
        
        points_engine = get_points_engine()
        
        # Get milestone progress
        progress = points_engine.get_milestone_progress(user_id)
        
        # Get achievement dates for achieved milestones
        achieved_milestones = []
        for milestone in progress.achieved_milestones:
            # Query achievement date
            achievement_query = """
                SELECT achieved_at
                FROM user_milestones
                WHERE user_id = %(user_id)s AND milestone_id = %(milestone_id)s
            """
            
            achievement_result = points_engine.db_manager.execute_query(
                achievement_query,
                {
                    'user_id': user_id,
                    'milestone_id': milestone.milestone_id
                }
            )
            
            achieved_at = None
            if achievement_result.rows:
                achieved_at = achievement_result.rows[0]['achieved_at'].isoformat() + 'Z'
            
            achieved_milestones.append({
                'milestone_id': milestone.milestone_id,
                'points_threshold': milestone.points_threshold,
                'reward_type': milestone.reward_type,
                'achieved_at': achieved_at
            })
        
        logger.info(
            f"Retrieved milestone progress for user {user_id}: "
            f"{progress.current_points}/{progress.next_milestone} points"
        )
        
        return make_response(jsonify({
            'current_points': progress.current_points,
            'next_milestone': progress.next_milestone,
            'points_needed': progress.points_needed,
            'progress_percentage': progress.progress_percentage,
            'achieved_milestones': achieved_milestones
        }), 200)
        
    except Exception as e:
        logger.error(f"Milestone progress retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving milestone progress',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@points_bp.route('/certificates/download/<certificate_id>', methods=['POST'])
@require_auth
def download_certificate(certificate_id):
    """
    Download certificate PDF.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (200 OK):
        Content-Type: application/pdf
        Content-Disposition: attachment; filename="certificate_500pts.pdf"
        
        [PDF binary data]
    
    Response (404 Not Found):
        {
            "error_code": "CERT-001",
            "message": "Certificate not found"
        }
    """
    try:
        user_id = g.get('user_id')
        
        if not user_id:
            return make_response(jsonify({
                'error': 'User ID not found in session',
                'error_code': 'AUTH-004'
            }), 401)
        
        certificate_generator = get_certificate_generator()
        
        # Retrieve certificate
        certificate = certificate_generator.get_certificate(certificate_id)
        
        if not certificate:
            logger.warning(f"Certificate {certificate_id} not found")
            return make_response(jsonify({
                'error_code': 'CERT-001',
                'message': 'Certificate not found'
            }), 404)
        
        # Verify certificate belongs to user
        if certificate.user_id != user_id:
            logger.warning(
                f"User {user_id} attempted to access certificate {certificate_id} "
                f"belonging to user {certificate.user_id}"
            )
            return make_response(jsonify({
                'error_code': 'CERT-002',
                'message': 'Access denied'
            }), 403)
        
        # Send PDF file
        logger.info(f"Sending certificate {certificate_id} to user {user_id}")
        
        return send_file(
            certificate.pdf_path,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"certificate_{certificate.milestone_points}pts.pdf"
        )
        
    except FileNotFoundError:
        logger.error(f"Certificate file not found: {certificate_id}")
        return make_response(jsonify({
            'error_code': 'CERT-003',
            'message': 'Certificate file not found'
        }), 404)
    except Exception as e:
        logger.error(f"Certificate download error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while downloading certificate',
            'error_code': 'INTERNAL_ERROR'
        }), 500)
