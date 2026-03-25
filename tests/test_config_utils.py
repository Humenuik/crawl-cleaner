"""Tests for config_utils: loading and path validation."""

import os
import pytest
import yaml
from crawl_cleaner.config_utils import load_config, validate_config


class _FakeLogger:
    def __init__(self):
        self.errors = []

    def info(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): self.errors.append(msg)


def _write_config(path, data):
    with open(path, "w") as f:
        yaml.dump(data, f)
    return str(path)


def test_load_config_missing_file(tmp_path):
    with pytest.raises(SystemExit):
        load_config(str(tmp_path / "nonexistent.yaml"))


def test_load_config_invalid_yaml(tmp_path):
    bad = tmp_path / "config.yaml"
    bad.write_text("{bad: yaml: [\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        load_config(str(bad))


def test_load_config_valid(tmp_path):
    cfg_path = _write_config(tmp_path / "config.yaml", {
        "local_crawl_root_path": str(tmp_path),
        "nas_backup_root_path": str(tmp_path),
    })
    config = load_config(cfg_path)
    assert config["local_crawl_root_path"] == str(tmp_path)


def test_validate_config_missing_local_path(tmp_path):
    logger = _FakeLogger()
    config = {"nas_backup_root_path": str(tmp_path)}
    assert not validate_config(config, logger)
    assert any("local_crawl_root_path" in e for e in logger.errors)


def test_validate_config_local_path_nonexistent(tmp_path):
    logger = _FakeLogger()
    config = {
        "local_crawl_root_path": str(tmp_path / "does_not_exist"),
        "nas_backup_root_path": str(tmp_path),
    }
    assert not validate_config(config, logger)
    assert any("does not exist" in e for e in logger.errors)


def test_validate_config_valid(tmp_path):
    logger = _FakeLogger()
    config = {
        "local_crawl_root_path": str(tmp_path),
        "nas_backup_root_path": str(tmp_path / "nas"),
    }
    assert validate_config(config, logger)
    assert (tmp_path / "nas").is_dir()


def test_validate_config_db_enabled_missing_creds(tmp_path):
    logger = _FakeLogger()
    config = {
        "local_crawl_root_path": str(tmp_path),
        "nas_backup_root_path": str(tmp_path),
        "db_cleanup_enabled": True,
        "db_cleanup_config": {"user": None, "password": None},
    }
    assert not validate_config(config, logger)
    assert any("SF_DB_USER" in e or "SF_DB_PASSWORD" in e for e in logger.errors)
