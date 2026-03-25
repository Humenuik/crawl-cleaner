"""Tests for backup_utils: HTML change detection and report backup."""

import os
import pytest
from crawl_cleaner.backup_utils import process_html_changes, backup_reports


class _FakeLogger:
    def info(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass
    def debug(self, msg): pass


def _make_html(directory, name, content="<html></html>"):
    path = os.path.join(directory, name)
    os.makedirs(directory, exist_ok=True)
    with open(path, "w") as f:
        f.write(content)
    return path


def test_no_html_source_dir_returns_empty(tmp_path):
    logger = _FakeLogger()
    crawl = tmp_path / "crawl"
    crawl.mkdir()
    backup = tmp_path / "backup"
    added, changed, removed = process_html_changes(
        str(crawl), None, str(backup), "page_source", logger
    )
    assert added == changed == removed == []


def test_all_files_added_on_first_backup(tmp_path):
    logger = _FakeLogger()
    crawl = tmp_path / "crawl" / "page_source"
    crawl.mkdir(parents=True)
    _make_html(str(crawl), "index.html")
    _make_html(str(crawl), "about.html")
    backup_dir = tmp_path / "backup"

    added, changed, removed = process_html_changes(
        str(tmp_path / "crawl"), None, str(backup_dir), "page_source", logger
    )
    assert set(added) == {"index.html", "about.html"}
    assert changed == []
    assert removed == []
    # Files should be copied to backup
    assert (backup_dir / "html_changes" / "index.html").exists()


def test_changed_file_detected(tmp_path):
    logger = _FakeLogger()
    # First backup
    crawl = tmp_path / "crawl" / "page_source"
    crawl.mkdir(parents=True)
    _make_html(str(crawl), "index.html", "<html>v1</html>")

    first_backup = tmp_path / "backup1"
    process_html_changes(
        str(tmp_path / "crawl"), None, str(first_backup), "page_source", logger
    )

    # Modify the file
    _make_html(str(crawl), "index.html", "<html>v2</html>")

    second_backup = tmp_path / "backup2"
    added, changed, removed = process_html_changes(
        str(tmp_path / "crawl"), str(first_backup), str(second_backup), "page_source", logger
    )
    assert "index.html" in changed
    assert added == []
    assert removed == []


def test_removed_file_detected(tmp_path):
    logger = _FakeLogger()
    crawl = tmp_path / "crawl" / "page_source"
    crawl.mkdir(parents=True)
    _make_html(str(crawl), "index.html")
    _make_html(str(crawl), "old.html")

    first_backup = tmp_path / "backup1"
    process_html_changes(
        str(tmp_path / "crawl"), None, str(first_backup), "page_source", logger
    )

    # Remove old.html from the crawl
    os.remove(str(crawl / "old.html"))

    second_backup = tmp_path / "backup2"
    added, changed, removed = process_html_changes(
        str(tmp_path / "crawl"), str(first_backup), str(second_backup), "page_source", logger
    )
    assert "old.html" in removed


def test_dry_run_does_not_copy_files(tmp_path):
    logger = _FakeLogger()
    crawl = tmp_path / "crawl" / "page_source"
    crawl.mkdir(parents=True)
    _make_html(str(crawl), "index.html")
    backup_dir = tmp_path / "backup"

    added, _, _ = process_html_changes(
        str(tmp_path / "crawl"), None, str(backup_dir), "page_source", logger,
        dry_run=True,
    )
    assert "index.html" in added
    assert not backup_dir.exists()


def test_backup_reports_copies_existing(tmp_path):
    logger = _FakeLogger()
    crawl = tmp_path / "crawl"
    crawl.mkdir()
    (crawl / "report.csv").write_text("data", encoding="utf-8")
    backup_dir = tmp_path / "backup"

    count = backup_reports(str(crawl), str(backup_dir), ["report.csv"], logger)
    assert count == 1
    assert (backup_dir / "reports" / "report.csv").exists()


def test_backup_reports_dry_run(tmp_path):
    logger = _FakeLogger()
    crawl = tmp_path / "crawl"
    crawl.mkdir()
    (crawl / "report.csv").write_text("data", encoding="utf-8")
    backup_dir = tmp_path / "backup"

    count = backup_reports(str(crawl), str(backup_dir), ["report.csv"], logger, dry_run=True)
    assert count == 1
    assert not backup_dir.exists()
