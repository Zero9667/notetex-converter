"""
Logging configuration
"""

import logging
import sys
from pathlib import Path


def setup_logger(
    level: str = "INFO",
    log_file: Path = None,
    console: bool = True
) -> logging.Logger:
    """
    Setup application-wide logging
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Optional file to write logs
        console: Whether to log to console
        
    Returns:
        Configured logger instance
    """
    
    # Get root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, level.upper()))
    
    # Clear existing handlers
    logger.handlers = []
    
    # Format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    if console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    logger.info(f"Logger initialized (level: {level})")
    return logger


class LogCapture:
    """Captures log messages for GUI display"""
    
    def __init__(self):
        self.messages = []
    
    def emit(self, record):
        """Capture log record"""
        self.messages.append({
            'level': record.levelname,
            'message': record.getMessage(),
            'time': record.created
        })
    
    def get_messages(self):
        """Get captured messages"""
        return self.messages
    
    def clear(self):
        """Clear captured messages"""
        self.messages = []
