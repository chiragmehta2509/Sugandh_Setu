"""
Submissions API endpoints.

Provides endpoints for waste submission with classification, points, and recommendations.
"""

from flask import Blueprint, request, jsonify, make_response, g, current_app
from datetime import datetime
import logging
import uuid
from typing import Optional

from core_module.api.middleware import require_auth


logger = logging.getLogger(__name__)
submissions_bp = Blueprint('submissions', __name__)

# Global service instances (will be set by init functions)
_waste_classifier = None
_product_recommender = None
_points_engine = None
_notification_service = None


def init_submission_services(waste_classifier, product_recommender, points_engine, notification_service):
    """
    Initialize services for submission endpoints.
    
    Args:
        waste_classifier: WasteClassifier instance
        product_recommender: ProductRecommender instance
        points_engine: PointsEngine instance
        notification_service: NotificationService instance
    """
    global _waste_classifier, _product_recommender, _points_engine, _notification_service
    _waste_classifier = waste_classifier
    _product_recommender = product_recommender
    _points_engine = points_engine
    _notification_service = notification_service
    logger.info("Submission services initialized for submissions blueprint")


def get_waste_classifier():
    """Get the waste classifier instance."""
    if _waste_classifier is None:
        raise RuntimeError("Waste classifier not initialized")
    return _waste_classifier


def get_product_recommender():
    """Get the product recommender instance."""
    if _product_recommender is None:
        raise RuntimeError("Product recommender not initialized")
    return _product_recommender


def get_points_engine():
    """Get the points engine instance."""
    if _points_engine is None:
        raise RuntimeError("Points engine not initialized")
    return _points_engine


def get_notification_service():
    """Get the notification service instance."""
    if _notification_service is None:
        raise RuntimeError("Notification service not initialized")
    return _notification_service


@submissions_bp.route('', methods=['POST'])
@require_auth
def create_submission():
    """
    Create new waste submission with classification, points, and recommendations.
    
    Request Headers:
        Authorization: Bearer {session_token}
        Content-Type: multipart/form-data
    
    Request Body:
        - image: Image file (required)
        - weight_kg: Weight in kilograms (required)
        - latitude: GPS latitude (optional)
        - longitude: GPS longitude (optional)
    
    Response (200 OK):
        {
            "submission_id": "uuid",
            "classification": {
                "waste_type": "citrus_fruit" | "non_citrus_fruit",
                "confidence": 0.85,
                "needs_review": false
            },
            "points": {
                "points_awarded": 40,
                "new_balance": 750
            },
            "recommendations": [
                {
                    "product_name": "Essential Oil Extraction",
                    "description": "Extract aromatic oils...",
                    "economic_value_inr": 150.00,
                    "processing_method": "Steam distillation..."
                }
            ],
            "milestone_achieved": {
                "milestone_id": "uuid",
                "points_threshold": 500,
                "reward_type": "certificate"
            },
            "submitted_at": "2024-01-15T10:30:00Z"
        }
    
    Processing Time: <10 seconds
    Rate Limit: 10 submissions per hour
    """
    try:
        user_id = g.get('user_id')
        
        if not user_id:
            return make_response(jsonify({
                'error': 'User ID not found in session',
                'error_code': 'AUTH-004'
            }), 401)
        
        # Validate required fields
        if 'image' not in request.files:
            return make_response(jsonify({
                'error': 'Image file is required',
                'error_code': 'MISSING_FILE'
            }), 400)
        
        if 'weight_kg' not in request.form:
            return make_response(jsonify({
                'error': 'weight_kg is required',
                'error_code': 'MISSING_PARAMETER'
            }), 400)
        
        image_file = request.files['image']
        weight_kg = float(request.form['weight_kg'])
        latitude = request.form.get('latitude', type=float)
        longitude = request.form.get('longitude', type=float)
        
        # Validate weight
        if weight_kg <= 0 or weight_kg > 1000:
            return make_response(jsonify({
                'error': 'weight_kg must be between 0.01 and 1000',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        # Generate submission ID
        submission_id = str(uuid.uuid4())
        
        # Save image file (in production, use proper storage service)
        import os
        upload_dir = current_app.config.get('UPLOAD_FOLDER', 'uploads')
        os.makedirs(upload_dir, exist_ok=True)
        
        image_filename = f"{submission_id}_{image_file.filename}"
        image_path = os.path.join(upload_dir, image_filename)
        image_file.save(image_path)
        
        logger.info(f"Processing submission {submission_id} for user {user_id}")
        
        # Step 1: Classify waste
        classifier = get_waste_classifier()
        classification_result = classifier.classify_waste(image_path)
        
        logger.info(
            f"Classified submission {submission_id}: "
            f"{classification_result.waste_type.value} "
            f"(confidence: {classification_result.confidence:.2f})"
        )
        
        # Step 2: Get product recommendations
        recommender = get_product_recommender()
        recommendations = recommender.get_recommendations(classification_result.waste_type)
        
        # Step 3: Award points
        points_engine = get_points_engine()
        points_transaction = points_engine.award_points(
            user_id=user_id,
            submission_id=submission_id,
            weight_kg=weight_kg
        )
        
        logger.info(
            f"Awarded {points_transaction.points_awarded} points to user {user_id} "
            f"(new balance: {points_transaction.balance_after})"
        )
        
        # Step 4: Check for milestone achievement
        milestone_achieved = points_engine.check_milestone(
            user_id=user_id,
            new_balance=points_transaction.balance_after
        )
        
        # Step 5: Trigger milestone notification if achieved
        milestone_data = None
        if milestone_achieved:
            notification_service = get_notification_service()
            
            if milestone_achieved.reward_type == 'certificate':
                from core_module.notifications.service import NotificationType
                notification_service.create_notification(
                    user_id=user_id,
                    notification_type=NotificationType.CERTIFICATE_READY,
                    message=f"Congratulations! You've reached {milestone_achieved.points_threshold} points! Your certificate is ready.",
                    metadata={
                        'milestone_id': milestone_achieved.milestone_id,
                        'points_threshold': milestone_achieved.points_threshold
                    }
                )
            elif milestone_achieved.reward_type == 'gift_hamper':
                from core_module.notifications.service import NotificationType
                notification_service.create_notification(
                    user_id=user_id,
                    notification_type=NotificationType.GIFT_HAMPER_ELIGIBLE,
                    message=f"Amazing! You've reached {milestone_achieved.points_threshold} points! You're eligible for a gift hamper.",
                    metadata={
                        'milestone_id': milestone_achieved.milestone_id,
                        'points_threshold': milestone_achieved.points_threshold
                    }
                )
            
            milestone_data = {
                'milestone_id': milestone_achieved.milestone_id,
                'points_threshold': milestone_achieved.points_threshold,
                'reward_type': milestone_achieved.reward_type
            }
            
            logger.info(
                f"User {user_id} achieved milestone: {milestone_achieved.reward_type} "
                f"at {milestone_achieved.points_threshold} points"
            )
        
        # Step 6: Store submission in database
        db_manager = points_engine.db_manager
        
        insert_query = """
            INSERT INTO submissions (
                submission_id, user_id, image_path, weight_kg,
                latitude, longitude, waste_type, classification_confidence,
                needs_review, points_awarded, created_at
            ) VALUES (
                %(submission_id)s, %(user_id)s, %(image_path)s, %(weight_kg)s,
                %(latitude)s, %(longitude)s, %(waste_type)s, %(confidence)s,
                %(needs_review)s, %(points_awarded)s, NOW()
            )
        """
        
        db_manager.execute_query(insert_query, {
            'submission_id': submission_id,
            'user_id': user_id,
            'image_path': image_path,
            'weight_kg': weight_kg,
            'latitude': latitude,
            'longitude': longitude,
            'waste_type': classification_result.waste_type.value,
            'confidence': classification_result.confidence,
            'needs_review': classification_result.needs_review,
            'points_awarded': points_transaction.points_awarded
        })
        
        # Build response
        response_data = {
            'submission_id': submission_id,
            'classification': {
                'waste_type': classification_result.waste_type.value,
                'confidence': classification_result.confidence,
                'needs_review': classification_result.needs_review
            },
            'points': {
                'points_awarded': points_transaction.points_awarded,
                'new_balance': points_transaction.balance_after
            },
            'recommendations': [
                {
                    'product_name': rec.product_name,
                    'description': rec.description,
                    'economic_value_inr': float(rec.economic_value_inr) if rec.economic_value_inr else None,
                    'processing_method': rec.processing_method
                }
                for rec in recommendations
            ],
            'submitted_at': datetime.utcnow().isoformat() + 'Z'
        }
        
        if milestone_data:
            response_data['milestone_achieved'] = milestone_data
        
        logger.info(f"Submission {submission_id} completed successfully")
        
        return make_response(jsonify(response_data), 200)
        
    except ValueError as e:
        logger.warning(f"Invalid submission parameter: {str(e)}")
        return make_response(jsonify({
            'error': str(e),
            'error_code': 'INVALID_PARAMETER'
        }), 400)
    except Exception as e:
        logger.error(f"Submission creation error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while processing submission',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@submissions_bp.route('/<submission_id>', methods=['GET'])
@require_auth
def get_submission(submission_id):
    """
    Get submission details with classification.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (200 OK):
        {
            "submission_id": "uuid",
            "user_id": "uuid",
            "image_path": "/path/to/image.jpg",
            "weight_kg": 2.0,
            "latitude": 28.6139,
            "longitude": 77.2090,
            "classification": {
                "waste_type": "citrus_fruit",
                "confidence": 0.85,
                "needs_review": false
            },
            "points_awarded": 40,
            "submitted_at": "2024-01-15T10:30:00Z"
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
        db_manager = points_engine.db_manager
        
        # Query submission
        query = """
            SELECT 
                submission_id, user_id, image_path, weight_kg,
                latitude, longitude, waste_type, classification_confidence,
                needs_review, points_awarded, created_at
            FROM submissions
            WHERE submission_id = %(submission_id)s
        """
        
        result = db_manager.execute_query(query, {'submission_id': submission_id})
        
        if not result.rows:
            return make_response(jsonify({
                'error': 'Submission not found',
                'error_code': 'SUBMISSION-001'
            }), 404)
        
        row = result.rows[0]
        
        # Verify ownership (or admin access)
        if str(row['user_id']) != user_id and 'admin' not in g.get('roles', []):
            logger.warning(
                f"User {user_id} attempted to access submission {submission_id} "
                f"belonging to user {row['user_id']}"
            )
            return make_response(jsonify({
                'error': 'Access denied',
                'error_code': 'SUBMISSION-002'
            }), 403)
        
        response_data = {
            'submission_id': str(row['submission_id']),
            'user_id': str(row['user_id']),
            'image_path': row['image_path'],
            'weight_kg': float(row['weight_kg']),
            'points_awarded': row['points_awarded'],
            'submitted_at': row['created_at'].isoformat() + 'Z'
        }
        
        if row['latitude']:
            response_data['latitude'] = float(row['latitude'])
        if row['longitude']:
            response_data['longitude'] = float(row['longitude'])
        
        if row['waste_type']:
            response_data['classification'] = {
                'waste_type': row['waste_type'],
                'confidence': float(row['classification_confidence']) if row['classification_confidence'] else None,
                'needs_review': row['needs_review']
            }
        
        logger.info(f"Retrieved submission {submission_id}")
        
        return make_response(jsonify(response_data), 200)
        
    except Exception as e:
        logger.error(f"Submission retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving submission',
            'error_code': 'INTERNAL_ERROR'
        }), 500)
