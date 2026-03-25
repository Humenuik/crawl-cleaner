#!/usr/bin/env python3
"""
Changelog utilities for the Screaming Frog Data Management and Cleanup Script.

This module provides functions for managing the changelog of HTML changes.
"""

import os
import datetime
from crawl_cleaner.file_utils import get_long_path


def update_changelog(
    client_nas_dir: str,
    added_files: list[str],
    removed_files: list[str],
    logger,
) -> None:
    """
    Update the changelog file with added and removed HTML files.

    Idempotent: if today's entry already exists in the changelog it is not
    duplicated; the existing entry is left unchanged.
    """
    if not added_files and not removed_files:
        logger.info("No changes to record in changelog")
        return

    changelog_path = os.path.join(client_nas_dir, 'changelog.md')
    long_changelog_path = get_long_path(changelog_path)
    today = datetime.datetime.now().strftime('%Y-%m-%d')
    today_heading = f"## {today}"

    # Create changelog file if it doesn't exist
    if not os.path.exists(long_changelog_path):
        with open(long_changelog_path, 'w', encoding='utf-8') as f:
            f.write("# HTML Page Changes Changelog\n\n")

    # Idempotency check: skip if today's entry already present
    try:
        with open(long_changelog_path, 'r', encoding='utf-8') as f:
            existing_content = f.read()
    except IOError as e:
        logger.error(f"Error reading changelog: {e}")
        return

    if today_heading in existing_content:
        logger.info(f"Changelog entry for {today} already exists, skipping")
        return

    try:
        with open(long_changelog_path, 'a', encoding='utf-8') as f:
            f.write(f"\n{today_heading}\n\n")

            if added_files:
                f.write("### Added\n\n")
                for file in sorted(added_files):
                    f.write(f"- {file}\n")
                f.write("\n")

            if removed_files:
                f.write("### Removed\n\n")
                for file in sorted(removed_files):
                    f.write(f"- {file}\n")
                f.write("\n")

        logger.info(
            f"Updated changelog with {len(added_files)} added "
            f"and {len(removed_files)} removed files"
        )
    except IOError as e:
        logger.error(f"Error updating changelog: {e}")
