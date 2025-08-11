"""
Logging configuration
"""

import logging
import sys
from app.config import settings

def setup_logging():
    """Setup application logging - optimized for fast startup"""
    
    # Set log level (avoid expensive getattr lookup)
    log_level = logging.INFO
    if hasattr(settings, 'log_level'):
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        log_level = level_map.get(settings.log_level.upper(), logging.INFO)
    
    # Configure basic logging with minimal overhead
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        stream=sys.stdout
    )
    
    # Set specific log levels for external libraries (only if needed)
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("razorpay").setLevel(logging.INFO)
    
    # Skip expensive logger creation and info message during startup
    return logging.getLogger(__name__)
