#!/usr/bin/env python3
"""
Screaming Frog Data Management and Cleanup Script

Automates backup and cleanup of Screaming Frog SEO Spider crawl data.

Usage:
    crawl-cleaner [--config CONFIG_FILE] [--dry-run]
"""

import os
import sys
import argparse
import datetime

from crawl_cleaner.logging_utils import setup_logging
from crawl_cleaner.config_utils import load_config, validate_config
from crawl_cleaner.file_utils import get_latest_local_crawl, get_latest_nas_backup, get_long_path
from crawl_cleaner.backup_utils import process_html_changes, backup_reports
from crawl_cleaner.changelog_utils import update_changelog
from crawl_cleaner.cleanup_utils import perform_partial_cleanup, perform_full_cleanup
from crawl_cleaner.db_utils import cleanup_database


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Screaming Frog Data Management and Cleanup Script'
    )
    parser.add_argument(
        '--config', default='config.yaml',
        help='Path to the configuration file'
    )
    parser.add_argument(
        '--dry-run', action='store_true',
        help='Preview operations without making any changes'
    )
    args = parser.parse_args()

    config = load_config(args.config)
    logger = setup_logging(config)
    dry_run = args.dry_run

    if dry_run:
        logger.info("DRY RUN MODE - no files will be modified")

    logger.info("Starting Screaming Frog Data Management and Cleanup Script")

    if not validate_config(config, logger):
        sys.exit(1)

    local_crawl_root_path = get_long_path(config['local_crawl_root_path'])
    nas_backup_root_path = get_long_path(config['nas_backup_root_path'])
    html_source_dirname = config.get('html_source_dirname', 'page_source')
    reports_to_save = config.get('reports_to_save', [])
    partial_cleanup_weeks = config.get('partial_cleanup_weeks', 6)
    full_cleanup_months = config.get('full_cleanup_months', 3)
    files_to_keep_partial_cleanup = config.get('files_to_keep_partial_cleanup', [])
    db_cleanup_enabled = config.get('db_cleanup_enabled', False)
    db_cleanup_config = config.get('db_cleanup_config', {})

    try:
        client_dirs = [
            os.path.join(local_crawl_root_path, d)
            for d in os.listdir(local_crawl_root_path)
            if os.path.isdir(get_long_path(os.path.join(local_crawl_root_path, d)))
        ]
    except (FileNotFoundError, PermissionError) as e:
        logger.error(f"Error accessing local crawl root path: {e}")
        sys.exit(1)

    if not client_dirs:
        logger.warning(f"No client/competitor directories found in {local_crawl_root_path}")
        sys.exit(0)

    logger.info(f"Found {len(client_dirs)} client/competitor directories")

    for client_dir in client_dirs:
        client_name = os.path.basename(client_dir)
        logger.info(f"Processing client/competitor: {client_name}")

        latest_crawl_dir = get_latest_local_crawl(client_dir, logger)
        if not latest_crawl_dir:
            logger.warning(f"No crawl directories found for {client_name}, skipping")
            continue

        client_nas_dir = os.path.join(nas_backup_root_path, client_name)
        latest_nas_backup = get_latest_nas_backup(client_nas_dir, logger)

        timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        new_backup_dir = os.path.join(client_nas_dir, f"{timestamp}_Backup")

        if not dry_run:
            os.makedirs(get_long_path(new_backup_dir), exist_ok=True)

        added_files, changed_files, removed_files = process_html_changes(
            latest_crawl_dir,
            latest_nas_backup,
            new_backup_dir,
            html_source_dirname,
            logger,
            dry_run=dry_run,
        )

        if not dry_run:
            update_changelog(client_nas_dir, added_files, removed_files, logger)
        else:
            logger.info(
                f"[DRY RUN] Would update changelog: "
                f"{len(added_files)} added, {len(removed_files)} removed"
            )

        backup_reports(
            latest_crawl_dir, new_backup_dir, reports_to_save, logger,
            dry_run=dry_run,
        )

        perform_partial_cleanup(
            client_dir,
            partial_cleanup_weeks,
            html_source_dirname,
            files_to_keep_partial_cleanup,
            logger,
            dry_run=dry_run,
        )

        perform_full_cleanup(
            client_dir, full_cleanup_months, logger,
            dry_run=dry_run,
        )

    if db_cleanup_enabled and db_cleanup_config:
        if not dry_run:
            logger.info("Performing database cleanup")
            cleanup_database(db_cleanup_config, full_cleanup_months, logger)
        else:
            logger.info("[DRY RUN] Would perform database cleanup")

    logger.info("Screaming Frog Data Management and Cleanup Script completed successfully")


if __name__ == "__main__":
    main()
