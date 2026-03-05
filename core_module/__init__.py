"""
SugandhSetu Core Module

Foundational infrastructure for AI-powered agricultural waste analysis platform.
Provides database connectivity, user authentication, report generation, and input validation.
"""

__version__ = "1.0.0"
__author__ = "SugandhSetu Team"

from core_module.database import DatabaseManager, DatabaseConfig
from core_module.auth import AuthenticationService, SessionStore
from core_module.reports import ReportGenerator
from core_module.validation import Validator

__all__ = [
    "DatabaseManager",
    "DatabaseConfig",
    "AuthenticationService",
    "SessionStore",
    "ReportGenerator",
    "Validator",
]
