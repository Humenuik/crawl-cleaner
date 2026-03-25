#!/usr/bin/env python3
"""
Logging utilities for the Screaming Frog Data Management and Cleanup Script.

This module provides functions for setting up logging with rotation.
"""

import os
import logging
from logging.handlers import TimedRotatingFileHandler
from crawl_cleaner.file_utils import get_long_path

def setup_logging(config):
    """
    Set up logging with rotation based on configuration.

    Args:
        config (dict): Configuration dictionary containing logging settings

    Returns:
        logging.Logger: Configured logger object
    """
    log_dir = config.get('log_directory', 'logs')
    log_level = getattr(logging, config.get('log_level', 'INFO'))
    log_rotation_days = config.get('log_rotation_days', 30)

    # Create log directory if it doesn't exist
    long_log_dir = get_long_path(log_dir)
    os.makedirs(long_log_dir, exist_ok=True)

    # Set up logger
    logger = logging.getLogger('sf_data_manager_modular')
    logger.setLevel(log_level)

    # Clear existing handlers if any
    if logger.handlers:
        logger.handlers.clear()

    # Create console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)

    # Create file handler with rotation
    log_file = os.path.join(log_dir, 'sf_data_manager_modular.log')
    long_log_file = get_long_path(log_file)
    file_handler = TimedRotatingFileHandler(
        long_log_file, 
        when='D',
        interval=1,
        backupCount=log_rotation_days
    )
    file_handler.setLevel(log_level)

    # Create formatter and add it to the handlers
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)

    # Add handlers to logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
