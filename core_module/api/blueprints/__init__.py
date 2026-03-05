"""
API blueprints for SugandhSetu Core Module.
"""

from core_module.api.blueprints.auth import auth_bp, init_auth_service
from core_module.api.blueprints.reports import reports_bp
from core_module.api.blueprints.validation import validation_bp
from core_module.api.blueprints.health import health_bp
from core_module.api.blueprints.points import points_bp, init_points_services

__all__ = [
    'auth_bp',
    'init_auth_service',
    'reports_bp',
    'validation_bp',
    'health_bp',
    'points_bp',
    'init_points_services'
]
