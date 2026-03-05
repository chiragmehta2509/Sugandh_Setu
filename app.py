"""
Application entry point for SugandhSetu Core Module API.

This module provides a simple entry point for running the Flask application
in development mode.
"""

from core_module.api import create_app
from config import get_config


if __name__ == '__main__':
    # Get configuration based on environment
    config = get_config()
    
    # Create Flask application
    app = create_app(config)
    
    # Run the application
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=config.DEBUG
    )
