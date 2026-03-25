#!/usr/bin/env python3
"""
Backup utilities for the Screaming Frog Data Management and Cleanup Script.

This module provides functions for backing up HTML changes and reports.
"""

import os
import shutil
from crawl_cleaner.file_utils import get_file_hash, get_long_path


def process_html_changes(
    local_crawl_dir: str,
    latest_nas_backup: str | None,
    new_backup_dir: str,
    html_source_dirname: str,
    logger,
    *,
    dry_run: bool = False,
) -> tuple[list[str], list[str], list[str]]:
    """
    Detect changes in HTML files and back them up to the NAS.

    Returns:
        Tuple of (added_files, changed_files, removed_files) as relative paths.
    """
    local_html_dir = os.path.join(local_crawl_dir, html_source_dirname)
    long_local_html_dir = get_long_path(local_html_dir)

    if not os.path.isdir(long_local_html_dir):
        logger.warning(f"HTML source directory '{html_source_dirname}' not found in {local_crawl_dir}")
        return [], [], []

    new_backup_html_dir = os.path.join(new_backup_dir, 'html_changes')

    if not dry_run:
        os.makedirs(get_long_path(new_backup_html_dir), exist_ok=True)

    # Collect local HTML files
    local_html_files = []
    for root, _, files in os.walk(long_local_html_dir):
        for file in files:
            if file.lower().endswith('.html'):
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, long_local_html_dir)
                local_html_files.append(rel_path)

    # Collect NAS HTML files from last backup
    nas_html_files = []
    if latest_nas_backup:
        nas_html_dir = os.path.join(latest_nas_backup, 'html_changes')
        long_nas_html_dir = get_long_path(nas_html_dir)
        if os.path.isdir(long_nas_html_dir):
            for root, _, files in os.walk(long_nas_html_dir):
                for file in files:
                    if file.lower().endswith('.html'):
                        full_path = os.path.join(root, file)
                        rel_path = os.path.relpath(full_path, long_nas_html_dir)
                        nas_html_files.append(rel_path)

    added_files = [f for f in local_html_files if f not in nas_html_files]
    removed_files = [f for f in nas_html_files if f not in local_html_files]

    # Detect changed files via content hashing
    changed_files = []
    for html_file in local_html_files:
        if html_file in nas_html_files:
            local_file_path = os.path.join(local_html_dir, html_file)
            nas_file_path = os.path.join(latest_nas_backup, 'html_changes', html_file)
            try:
                if get_file_hash(local_file_path) != get_file_hash(nas_file_path):
                    changed_files.append(html_file)
            except IOError as e:
                logger.error(f"Error comparing files: {e}")

    # Copy added and changed files
    files_to_copy = added_files + changed_files
    prefix = "[DRY RUN] Would copy" if dry_run else "Copied"

    for html_file in files_to_copy:
        if dry_run:
            logger.debug(f"[DRY RUN] Would copy {html_file} to backup")
            continue

        src_path = os.path.join(local_html_dir, html_file)
        dst_path = os.path.join(new_backup_html_dir, html_file)

        os.makedirs(get_long_path(os.path.dirname(dst_path)), exist_ok=True)
        try:
            shutil.copy2(get_long_path(src_path), get_long_path(dst_path))
            logger.debug(f"Copied {html_file} to backup")
        except (IOError, shutil.Error) as e:
            logger.error(f"Error copying {html_file}: {e}")

    verb = "would be copied" if dry_run else "copied"
    logger.info(
        f"HTML files processed: {len(files_to_copy)} {verb} "
        f"(Added: {len(added_files)}, Changed: {len(changed_files)}), "
        f"{len(removed_files)} removed"
    )

    return added_files, changed_files, removed_files


def backup_reports(
    local_crawl_dir: str,
    new_backup_dir: str,
    reports_to_save: list[str],
    logger,
    *,
    dry_run: bool = False,
) -> int:
    """Back up standard reporting files to the NAS."""
    backup_reports_dir = os.path.join(new_backup_dir, 'reports')

    if not dry_run:
        os.makedirs(get_long_path(backup_reports_dir), exist_ok=True)

    reports_backed_up = 0

    for report in reports_to_save:
        local_report_path = os.path.join(local_crawl_dir, report)
        long_local_report_path = get_long_path(local_report_path)

        if os.path.exists(long_local_report_path):
            if dry_run:
                logger.debug(f"[DRY RUN] Would back up report: {report}")
            else:
                backup_report_path = os.path.join(backup_reports_dir, report)
                try:
                    shutil.copy2(long_local_report_path, get_long_path(backup_report_path))
                    logger.debug(f"Backed up report: {report}")
                except (IOError, shutil.Error) as e:
                    logger.error(f"Error backing up report {report}: {e}")
                    continue
            reports_backed_up += 1
        else:
            logger.warning(f"Report {report} not found in {local_crawl_dir}")

    verb = "Would back up" if dry_run else "Backed up"
    logger.info(f"{verb} {reports_backed_up} out of {len(reports_to_save)} reports")
    return reports_backed_up
