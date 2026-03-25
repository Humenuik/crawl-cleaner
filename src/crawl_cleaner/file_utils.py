#!/usr/bin/env python3
"""
File utilities for the Screaming Frog Data Management and Cleanup Script.

This module provides functions for file operations such as hashing files
and finding the latest crawl directories.
"""

import os
import re
import hashlib
import platform

def get_file_hash(file_path):
    """
    Calculate MD5 hash of a file.

    Args:
        file_path (str): Path to the file

    Returns:
        str: MD5 hash of the file

    Raises:
        IOError: If the file cannot be read
    """
    # Convert to long path format if needed
    long_path = get_long_path(file_path)

    try:
        with open(long_path, 'rb') as f:
            file_hash = hashlib.md5()
            chunk = f.read(8192)
            while chunk:
                file_hash.update(chunk)
                chunk = f.read(8192)
        return file_hash.hexdigest()
    except IOError as e:
        raise IOError(f"Error reading file {file_path}: {e}")

def get_latest_local_crawl(client_dir, logger):
    """
    Find the latest crawl directory for a client/competitor.

    Args:
        client_dir (str): Path to the client/competitor directory
        logger (logging.Logger): Logger object

    Returns:
        str or None: Path to the latest crawl directory, or None if no crawl directories found
    """
    # Convert to long path format if needed
    long_client_dir = get_long_path(client_dir)

    try:
        # Get all subdirectories in the client directory
        subdirs = [os.path.join(client_dir, d) for d in os.listdir(long_client_dir) 
                  if os.path.isdir(get_long_path(os.path.join(client_dir, d)))]

        if not subdirs:
            logger.warning(f"No crawl directories found in {client_dir}")
            return None

        # Sort by modification time (newest first)
        latest_dir = max(subdirs, key=lambda d: os.path.getmtime(get_long_path(d)))
        logger.info(f"Latest crawl directory for {os.path.basename(client_dir)}: {os.path.basename(latest_dir)}")
        return latest_dir
    except (FileNotFoundError, PermissionError) as e:
        logger.error(f"Error accessing directory {client_dir}: {e}")
        return None

def get_long_path(path):
    """
    Convert a path to a long path format on Windows to handle paths exceeding 260 characters.

    Args:
        path (str): The original file or directory path

    Returns:
        str: The path with "\\\\?\\" prefix on Windows if it's an absolute path,
             or the original path on non-Windows systems or for relative paths
    """
    # If path is empty or None, return it as is
    if not path:
        return path

    if platform.system() == 'Windows':
        # Check if the path already has the prefix
        if not path.startswith('\\\\?\\'):
            # Normalize path separators (convert forward slashes to backslashes)
            normalized_path = path.replace('/', '\\')

            # Handle UNC paths (network shares)
            if normalized_path.startswith('\\\\'):
                # UNC paths should use the format \\?\UNC\server\share\...
                # Remove the first two backslashes and add the UNC prefix
                return '\\\\?\\UNC\\' + normalized_path[2:]
            elif os.path.isabs(normalized_path):
                # Regular absolute paths
                return '\\\\?\\' + normalized_path
    return path

def get_latest_nas_backup(client_nas_dir, logger):
    """
    Find the latest backup directory for a client/competitor on the NAS.

    Args:
        client_nas_dir (str): Path to the client/competitor directory on the NAS
        logger (logging.Logger): Logger object

    Returns:
        str or None: Path to the latest backup directory, or None if no backup directories found
    """
    # Convert to long path format if needed
    long_client_nas_dir = get_long_path(client_nas_dir)

    try:
        # Create client NAS directory if it doesn't exist
        os.makedirs(long_client_nas_dir, exist_ok=True)

        # Get all backup directories (format: YYYY-MM-DD_HH-MM-SS_Backup)
        backup_dirs = [os.path.join(client_nas_dir, d) for d in os.listdir(long_client_nas_dir) 
                      if os.path.isdir(get_long_path(os.path.join(client_nas_dir, d))) and re.match(r'\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}_Backup', d)]

        if not backup_dirs:
            logger.info(f"No previous backup directories found in {client_nas_dir}")
            return None

        # Sort by directory name (which contains timestamp)
        latest_backup = sorted(backup_dirs, reverse=True)[0]
        logger.info(f"Latest backup directory: {os.path.basename(latest_backup)}")
        return latest_backup
    except (FileNotFoundError, PermissionError) as e:
        logger.error(f"Error accessing NAS directory {client_nas_dir}: {e}")
        return None
