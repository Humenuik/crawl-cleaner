# Code Guidance & Architecture: Crawl Cleaner 🕷️🧹

This document provides technical guidance for developers working on the Crawl Cleaner project.

## Architecture Overview

Crawl Cleaner is designed as a modular CLI tool. Each utility module handles a specific concern, making the system easy to test and extend.

### Core Lifecycle (`main.py`)
The script follows a structured execution flow for each client/competitor directory found in the `local_crawl_root_path`:

1. **Discovery**: Identifies the latest local crawl and the most recent NAS backup.
2. **Analysis**: Compares HTML files between local and NAS using MD5 hashing.
3. **Backup**: Copies new/changed HTML files and specified reports to a timestamped NAS directory.
4. **Documentation**: Appends added/removed page entries to a per-client `changelog.md`.
5. **Retention**: Executes partial and full cleanup based on directory modification timestamps.
6. **Maintenance**: (Optional) Triggers database record cleanup.

## Module Responsibilities

### `backup_utils.py`
- Handles differential file processing.
- Uses `shutil.copy2` to preserve file metadata during backup.
- Isolates HTML changes into a dedicated `html_changes/` folder on the NAS.

### `changelog_utils.py`
- Implements an idempotent changelog writer.
- Ensures only one entry is added per day, even if the script is run multiple times.

### `cleanup_utils.py`
- Enforces data retention policies.
- **Partial Cleanup**: Deletes everything in a crawl directory *except* `page_source` and essential reports.
- **Full Cleanup**: Removes the entire directory.
- Relies on `os.path.getmtime` to determine crawl age.

### `file_utils.py`
- Provides the `get_long_path` helper, which prefixes Windows absolute paths with `\\?\` to bypass the 260-character limit.
- Implements MD5 hashing for robust file comparison (faster than SHA-256 for large crawls while remaining reliable).

## Coding Standards

### 1. Pythonic Principles
- Follow **PEP 8** for style.
- Use **f-strings** for all string formatting.
- Use **Context Managers** (`with` statements) for all file and database operations.
- Leverage **Type Hinting** for all function signatures.

### 2. Error Handling
- Never crash silently. Use `try-except` blocks around file and network operations.
- Log all errors with sufficient context (file paths, error messages).
- Use `sys.exit(1)` for critical configuration failures.

### 3. Dry Run Support
- All functions that modify the filesystem or database **MUST** support a `dry_run` parameter.
- Log actions instead of performing them when `dry_run=True`.

### 4. Testing
- Maintain high test coverage in the `tests/` directory.
- Use `pytest` and its `tmp_path` fixture for filesystem tests.
- Always include a test case for `dry_run` behavior.

## Future Extensibility

- **S3 Support**: The current backup logic can be extended to support Amazon S3 or Google Cloud Storage by adding a new storage backend in `backup_utils.py`.
- **Enhanced Diffing**: While MD5 detects changes, a future update could implement semantic HTML diffing to highlight specific content updates.
- **Notification System**: Integration with Slack/Email to report success/failure of scheduled runs.
