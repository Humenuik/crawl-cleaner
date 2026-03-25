"""Tests for changelog_utils: idempotency and basic write behaviour."""

import os
import pytest
from crawl_cleaner.changelog_utils import update_changelog


class _FakeLogger:
    def __init__(self):
        self.messages = []

    def info(self, msg):
        self.messages.append(("info", msg))

    def warning(self, msg):
        self.messages.append(("warning", msg))

    def error(self, msg):
        self.messages.append(("error", msg))


def test_no_changes_skips_write(tmp_path):
    logger = _FakeLogger()
    update_changelog(str(tmp_path), [], [], logger)
    assert not (tmp_path / "changelog.md").exists()
    assert any("No changes" in m for _, m in logger.messages)


def test_creates_changelog_with_added_files(tmp_path):
    logger = _FakeLogger()
    update_changelog(str(tmp_path), ["page1.html", "page2.html"], [], logger)
    content = (tmp_path / "changelog.md").read_text(encoding="utf-8")
    assert "### Added" in content
    assert "page1.html" in content
    assert "page2.html" in content


def test_creates_changelog_with_removed_files(tmp_path):
    logger = _FakeLogger()
    update_changelog(str(tmp_path), [], ["old.html"], logger)
    content = (tmp_path / "changelog.md").read_text(encoding="utf-8")
    assert "### Removed" in content
    assert "old.html" in content


def test_idempotent_on_second_run(tmp_path):
    """Running update_changelog twice on the same day should not duplicate the entry."""
    logger = _FakeLogger()
    update_changelog(str(tmp_path), ["page1.html"], [], logger)
    update_changelog(str(tmp_path), ["page1.html"], [], logger)

    content = (tmp_path / "changelog.md").read_text(encoding="utf-8")
    # Heading should appear exactly once
    import datetime
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    assert content.count(f"## {today}") == 1


def test_added_and_removed_in_same_entry(tmp_path):
    logger = _FakeLogger()
    update_changelog(str(tmp_path), ["new.html"], ["old.html"], logger)
    content = (tmp_path / "changelog.md").read_text(encoding="utf-8")
    assert "### Added" in content
    assert "### Removed" in content
