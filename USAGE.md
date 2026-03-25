# Usage Instructions: Crawl Cleaner 🕷️🧹

This guide provides detailed instructions on how to use and configure the Crawl Cleaner tool for Screaming Frog SEO Spider data.

## Configuration

The tool uses a YAML configuration file (`config.yaml`) for general settings and environment variables (`.env`) for sensitive database credentials.

### 1. `config.yaml`
Copy `config.yaml.example` to `config.yaml` and modify it:

- `local_crawl_root_path`: The path where your Screaming Frog crawl data is stored on your local HDD.
- `nas_backup_root_path`: The remote path on your NAS for storing backups.
- `html_source_dirname`: The name of the directory containing HTML files (default: `page_source`).
- `reports_to_save`: A list of CSV/XML report names you want to archive alongside HTML backups.
- `partial_cleanup_weeks`: How long to keep full crawl data before a partial cleanup (default: 6 weeks).
- `full_cleanup_months`: How long to keep a crawl directory before fully deleting it (default: 3 months).
- `db_cleanup_enabled`: Set to `true` if you use Screaming Frog's "Database Storage" mode and want to clean up old database entries.

### 2. Environment Variables (`.env`)
If `db_cleanup_enabled` is set to `true`, copy `.env.example` to `.env` and provide your database credentials:

```
SF_DB_HOST=localhost
SF_DB_PORT=3306
SF_DB_USER=sf_user
SF_DB_PASSWORD=your_password
SF_DB_NAME=screaming_frog_db
```

## Running the Tool

### CLI Options
You can run the tool directly from your command line:

- `crawl-cleaner` (Normal run using `config.yaml`)
- `crawl-cleaner --config custom_config.yaml` (Use a specific configuration file)
- `crawl-cleaner --dry-run` (Preview all actions without making any changes)

### Recommendation: Dry Run First
Always perform a dry run before running the tool for the first time or after changing your configuration. This will log all intended file copies and deletions, helping you verify your paths and retention policies.

## Scheduling with Windows Task Scheduler

To automate the cleanup, you can use Windows Task Scheduler:

1. Create a new "Basic Task."
2. **Trigger**: Weekly or Daily (depending on your crawl frequency).
3. **Action**: Start a Program.
4. **Program/script**: Path to your `.venv\Scripts\crawl-cleaner.exe` (e.g., `E:\Projects\Crawl Cleaner\.venv\Scripts\crawl-cleaner.exe`).
5. **Start in**: The root directory of the project (where `config.yaml` is located).

## Logging

Logs are stored in the `logs/` directory (configurable in `config.yaml`).
- `sf_data_manager_modular.log`: The main log file.
- Logs rotate daily and are kept for 30 days by default.

## Troubleshooting

### Long Path Issues
The tool is designed to handle Windows paths exceeding the 260-character limit. If you encounter errors, ensure your paths are absolute and use the standard Windows format.

### Permission Errors
Ensure the account running the script has:
1. **Read/Write/Delete** access to `local_crawl_root_path`.
2. **Read/Write** access to `nas_backup_root_path`.
3. (If DB cleanup enabled) Database **DELETE** permissions.

### NAS Reachability
If the NAS is unreachable, the script will log an error and exit gracefully without performing any cleanup to prevent data loss.
