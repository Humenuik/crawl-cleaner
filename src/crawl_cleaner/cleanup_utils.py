#!/usr/bin/env python3
"""
Cleanup utilities for the Screaming Frog Data Management and Cleanup Script.

This module provides functions for cleaning up old crawl data.
"""

import os
import shutil
import datetime
from crawl_cleaner.file_utils import get_long_path


def perform_partial_cleanup(
    client_dir: str,
    partial_cleanup_weeks: int,
    html_source_dirname: str,
    files_to_keep: list[str],
    logger,
    *,
    dry_run: bool = False,
) -> int:
    """
    Perform partial cleanup of crawl directories older than the specified number of weeks.

    Keeps html_source_dirname and any files listed in files_to_keep; removes everything else.

    Returns:
        Number of crawl directories partially cleaned up.
    """
    cutoff_date = datetime.datetime.now() - datetime.timedelta(weeks=partial_cleanup_weeks)
    long_client_dir = get_long_path(client_dir)

    try:
        crawl_dirs = [
            os.path.join(client_dir, d)
            for d in os.listdir(long_client_dir)
            if os.path.isdir(get_long_path(os.path.join(client_dir, d)))
        ]
    except (FileNotFoundError, PermissionError) as e:
        logger.error(f"Error accessing directory {client_dir}: {e}")
        return 0

    cleaned_dirs = 0

    for crawl_dir in crawl_dirs:
        long_crawl_dir = get_long_path(crawl_dir)

        try:
            mod_time = datetime.datetime.fromtimestamp(os.path.getmtime(long_crawl_dir))
        except (FileNotFoundError, PermissionError) as e:
            logger.error(f"Error getting modification time for {crawl_dir}: {e}")
            continue

        if mod_time > cutoff_date:
            continue

        # Skip if already fully cleaned (html dir gone)
        if not os.path.exists(get_long_path(os.path.join(crawl_dir, html_source_dirname))):
            continue

        items_to_keep = {html_source_dirname} | set(files_to_keep)

        try:
            for item in os.listdir(long_crawl_dir):
                if item in items_to_keep:
                    continue
                item_path = os.path.join(crawl_dir, item)
                long_item_path = get_long_path(item_path)

                if dry_run:
                    logger.debug(f"[DRY RUN] Would remove: {item_path}")
                elif os.path.isfile(long_item_path):
                    os.remove(long_item_path)
                    logger.debug(f"Removed file: {item_path}")
                elif os.path.isdir(long_item_path):
                    shutil.rmtree(long_item_path)
                    logger.debug(f"Removed directory: {item_path}")

            cleaned_dirs += 1
            verb = "Would partially clean" if dry_run else "Partially cleaned up"
            logger.info(f"{verb} crawl directory: {os.path.basename(crawl_dir)}")
        except (FileNotFoundError, PermissionError, OSError) as e:
            logger.error(f"Error during partial cleanup of {crawl_dir}: {e}")

    verb = "Would partially clean" if dry_run else "Partially cleaned up"
    logger.info(f"{verb} {cleaned_dirs} crawl directories")
    return cleaned_dirs


def perform_full_cleanup(
    client_dir: str,
    full_cleanup_months: int,
    logger,
    *,
    dry_run: bool = False,
) -> int:
    """
    Perform full cleanup of crawl directories older than the specified number of months.

    Returns:
        Number of crawl directories fully cleaned up.
    """
    cutoff_date = datetime.datetime.now() - datetime.timedelta(days=full_cleanup_months * 30)
    long_client_dir = get_long_path(client_dir)

    try:
        crawl_dirs = [
            os.path.join(client_dir, d)
            for d in os.listdir(long_client_dir)
            if os.path.isdir(get_long_path(os.path.join(client_dir, d)))
        ]
    except (FileNotFoundError, PermissionError) as e:
        logger.error(f"Error accessing directory {client_dir}: {e}")
        return 0

    cleaned_dirs = 0

    for crawl_dir in crawl_dirs:
        long_crawl_dir = get_long_path(crawl_dir)

        try:
            mod_time = datetime.datetime.fromtimestamp(os.path.getmtime(long_crawl_dir))
        except (FileNotFoundError, PermissionError) as e:
            logger.error(f"Error getting modification time for {crawl_dir}: {e}")
            continue

        if mod_time > cutoff_date:
            continue

        if dry_run:
            logger.info(f"[DRY RUN] Would fully remove: {os.path.basename(crawl_dir)}")
            cleaned_dirs += 1
            continue

        try:
            shutil.rmtree(long_crawl_dir)
            cleaned_dirs += 1
            logger.info(f"Fully cleaned up crawl directory: {os.path.basename(crawl_dir)}")
        except (FileNotFoundError, PermissionError, OSError) as e:
            logger.error(f"Error during full cleanup of {crawl_dir}: {e}")

    verb = "Would fully clean" if dry_run else "Fully cleaned up"
    logger.info(f"{verb} {cleaned_dirs} crawl directories")
    return cleaned_dirs
