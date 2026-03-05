"""
API module for SugandhSetu Core Module.

This module provides REST API endpoints for authentication, reports,
validation, and health monitoring.
"""

from flask import Flask
from flask_cors import CORS
import logging

from core_module.api.middleware import setup_middleware
from core_module.api.blueprints.auth import auth_bp
from core_module.api.blueprints.reports import reports_bp
from core_module.api.blueprints.validation import validation_bp
from core_module.api.blueprints.health import health_bp


def create_app(config=None):
    """
    Create and configure the Flask application.
    
    Args:
        config: Configuration object (defaults to development config)
        
    Returns:
        Configured Flask application
    """
    app = Flask(__name__)
    
    # Load configuration
    if config is None:
        from config import get_config
        config = get_config()
    
    app.config.from_object(config)
    
    # Configure CORS
    CORS(app, 
         origins=["*"],  # Configure appropriately for production
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
         allow_headers=["Content-Type", "Authorization"],
         expose_headers=["Content-Length", "X-Request-ID"],
         supports_credentials=True,
         max_age=3600)
    
    # Set up security headers and middleware
    setup_middleware(app)
    
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/v1/auth')
    app.register_blueprint(reports_bp, url_prefix='/api/v1/reports')
    app.register_blueprint(validation_bp, url_prefix='/api/v1/validate')
    app.register_blueprint(health_bp, url_prefix='/api/v1/health')
    
    # Configure logging
    if not app.debug:
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    return app
