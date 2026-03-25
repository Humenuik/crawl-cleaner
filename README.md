# Crawl Cleaner 🕷️🧹

Automated management and cleanup of [Screaming Frog SEO Spider](https://www.screamingfrog.co.uk/seo-spider/) crawl data. This tool ensures your disk space is managed efficiently while preserving critical historical data (HTML changes and reports) on a remote NAS.

## Features

- **Differential HTML Backup** — Automatically detects added, changed, or removed HTML pages by comparing the current crawl against the previous backup using MD5 hashing.
- **Automated Changelog** — Maintains a per-client `changelog.md` tracking structural website changes (added/removed pages) over time.
- **Standardized Reporting** — Automatically archives a configurable set of CSV/XML reports for every backup.
- **Multi-Stage Cleanup** —
    - **6-Week Partial Cleanup**: Removes bulky crawl data but retains `page_source` and essential reports.
    - **3-Month Full Cleanup**: Completely removes local crawl directories to free up HDD space.
- **Optional DB Scrubbing** — Automatically removes old crawl entries from the Screaming Frog database (if using Database Storage mode).
- **Windows Long Path Support** — Robustly handles deep directory structures common in SEO crawls.
- **Dry Run Mode** — Safely preview all operations before any files are modified or deleted.

## Quick Start

### 1. Requirements
- Python 3.12 or higher.
- A network share (NAS) or local backup drive.

### 2. Installation
```bash
# Clone the repository
git clone https://github.com/your-org/crawl-cleaner.git
cd crawl-cleaner

# Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows

# Install the package
pip install -e .

# (Optional) Install with database support
pip install -e ".[db]"
```

### 3. Configuration
1. Copy `config.yaml.example` to `config.yaml` and configure your paths and retention policies.
2. (Optional) If using database cleanup, copy `.env.example` to `.env` and provide your credentials.

### 4. Basic Usage
```bash
# Run with default config (config.yaml)
crawl-cleaner

# Run a dry run to see what would happen
crawl-cleaner --dry-run
```

## Documentation

- [**Usage Instructions (USAGE.md)**](USAGE.md) — Detailed guide on configuration, scheduling, and CLI options.
- [**Code Guidance (GUIDANCE.md)**](GUIDANCE.md) — Architectural overview, technical decisions, and developer onboarding.

## Project Structure

```text
src/crawl_cleaner/
├── main.py           # CLI entry point and orchestration
├── backup_utils.py   # HTML diffing and NAS backup logic
├── changelog_utils.py # Idempotent changelog management
├── cleanup_utils.py  # Retention policy enforcement
├── db_utils.py       # Screaming Frog database cleanup
├── file_utils.py     # Hashing, long-path, and filesystem helpers
├── config_utils.py   # YAML & ENV configuration management
└── logging_utils.py  # Rotating file & console logging
```

## Development & Testing

We use `pytest` for testing. Ensure you install the `dev` dependencies first.
```bash
pip install -e ".[dev]"
pytest
```

## License
MIT
