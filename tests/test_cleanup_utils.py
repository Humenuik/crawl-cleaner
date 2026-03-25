"""Tests for cleanup_utils: partial and full cleanup with dry-run support."""

import os
import time
import datetime
import pytest
from crawl_cleaner.cleanup_utils import perform_partial_cleanup, perform_full_cleanup


class _FakeLogger:
    def info(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass
    def debug(self, msg): pass


def _make_old_crawl(client_dir, name, weeks_old=8):
    """Create a crawl directory with an mtime set in the past."""
    crawl = os.path.join(client_dir, name)
    page_source = os.path.join(crawl, "page_source")
    os.makedirs(page_source, exist_ok=True)
    # Add some extra files to be cleaned
    with open(os.path.join(crawl, "big_export.csv"), "w") as f:
        f.write("data")
    # Set mtime to the past
    past = (datetime.datetime.now() - datetime.timedelta(weeks=weeks_old)).timestamp()
    os.utime(crawl, (past, past))
    return crawl


def test_partial_cleanup_removes_non_keeplist_files(tmp_path):
    logger = _FakeLogger()
    client_dir = str(tmp_path / "client")
    os.makedirs(client_dir)
    crawl = _make_old_crawl(client_dir, "crawl_2025-01-01", weeks_old=10)

    count = perform_partial_cleanup(
        client_dir, partial_cleanup_weeks=6,
        html_source_dirname="page_source",
        files_to_keep=[], logger=logger,
    )
    assert count == 1
    assert os.path.isdir(os.path.join(crawl, "page_source"))
    assert not os.path.exists(os.path.join(crawl, "big_export.csv"))


def test_partial_cleanup_keeps_listed_files(tmp_path):
    logger = _FakeLogger()
    client_dir = str(tmp_path / "client")
    os.makedirs(client_dir)
    crawl = _make_old_crawl(client_dir, "crawl_2025-01-01", weeks_old=10)

    count = perform_partial_cleanup(
        client_dir, partial_cleanup_weeks=6,
        html_source_dirname="page_source",
        files_to_keep=["big_export.csv"], logger=logger,
    )
    assert count == 1
    assert os.path.exists(os.path.join(crawl, "big_export.csv"))


def test_partial_cleanup_skips_recent_dirs(tmp_path):
    logger = _FakeLogger()
    client_dir = str(tmp_path / "client")
    os.makedirs(client_dir)
    _make_old_crawl(client_dir, "crawl_recent", weeks_old=2)  # newer than 6-week cutoff

    count = perform_partial_cleanup(
        client_dir, partial_cleanup_weeks=6,
        html_source_dirname="page_source",
        files_to_keep=[], logger=logger,
    )
    assert count == 0


def test_partial_cleanup_dry_run_no_deletion(tmp_path):
    logger = _FakeLogger()
    client_dir = str(tmp_path / "client")
    os.makedirs(client_dir)
    crawl = _make_old_crawl(client_dir, "crawl_old", weeks_old=10)

    perform_partial_cleanup(
        client_dir, partial_cleanup_weeks=6,
        html_source_dirname="page_source",
        files_to_keep=[], logger=logger, dry_run=True,
    )
    assert os.path.exists(os.path.join(crawl, "big_export.csv"))


def test_full_cleanup_removes_old_dir(tmp_path):
    logger = _FakeLogger()
    client_dir = str(tmp_path / "client")
    os.makedirs(client_dir)
    crawl = _make_old_crawl(client_dir, "crawl_2024-01-01", weeks_old=20)

    count = perform_full_cleanup(client_dir, full_cleanup_months=3, logger=logger)
    assert count == 1
    assert not os.path.exists(crawl)


def test_full_cleanup_dry_run_no_deletion(tmp_path):
    logger = _FakeLogger()
    client_dir = str(tmp_path / "client")
    os.makedirs(client_dir)
    crawl = _make_old_crawl(client_dir, "crawl_2024-01-01", weeks_old=20)

    perform_full_cleanup(client_dir, full_cleanup_months=3, logger=logger, dry_run=True)
    assert os.path.exists(crawl)
