#!/usr/bin/env python3
"""
Configuration utilities for the Screaming Frog Data Management and Cleanup Script.

This module provides functions for loading and validating configuration.
"""

import os
import sys
import yaml
from dotenv import load_dotenv


def load_config(config_file: str = 'config.yaml') -> dict:
    """
    Load configuration from YAML file and merge in environment variables.

    Args:
        config_file: Path to the configuration file

    Returns:
        Configuration dictionary

    Raises:
        SystemExit: If the configuration file is not found or invalid
    """
    load_dotenv()

    try:
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"Error: Configuration file '{config_file}' not found.")
        sys.exit(1)
    except yaml.YAMLError as e:
        print(f"Error parsing configuration file: {e}")
        sys.exit(1)

    # Build db_cleanup_config from environment variables
    if config.get('db_cleanup_enabled', False):
        config['db_cleanup_config'] = {
            'host': os.environ.get('SF_DB_HOST', 'localhost'),
            'port': int(os.environ.get('SF_DB_PORT', '3306')),
            'user': os.environ.get('SF_DB_USER'),
            'password': os.environ.get('SF_DB_PASSWORD'),
            'database': os.environ.get('SF_DB_NAME'),
        }

    return config


def validate_config(config: dict, logger) -> bool:
    """
    Validate required configuration parameters and verify paths exist.

    Args:
        config: Configuration dictionary
        logger: Logger object

    Returns:
        True if configuration is valid, False otherwise
    """
    valid = True

    # Check required keys
    if not config.get('local_crawl_root_path'):
        logger.error("Missing required configuration: local_crawl_root_path")
        valid = False

    if not config.get('nas_backup_root_path'):
        logger.error("Missing required configuration: nas_backup_root_path")
        valid = False

    if not valid:
        return False

    # Validate local crawl root path exists
    local_path = config['local_crawl_root_path']
    if not os.path.isdir(local_path):
        logger.error(f"Local crawl root path does not exist: {local_path}")
        valid = False

    # Validate NAS backup root path is reachable (try to create if missing)
    nas_path = config['nas_backup_root_path']
    try:
        os.makedirs(nas_path, exist_ok=True)
    except (FileNotFoundError, PermissionError, OSError) as e:
        logger.error(f"NAS backup root path is not reachable: {nas_path} ({e})")
        valid = False

    # Validate db credentials if db cleanup is enabled
    if config.get('db_cleanup_enabled', False):
        db_config = config.get('db_cleanup_config', {})
        if not db_config.get('user') or not db_config.get('password'):
            logger.error(
                "Database cleanup enabled but SF_DB_USER/SF_DB_PASSWORD "
                "environment variables are not set. See .env.example"
            )
            valid = False

    return valid
