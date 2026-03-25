## **Product Requirements Document: Screaming Frog Data Management and Cleanup Script**

**Version:** 1.0 **Date:** June 5, 2025 **Author:** Gemini AI Assistant

---

### **1\. Introduction 📜**

This document outlines the requirements for a Python script designed to automate the management and cleanup of Screaming Frog SEO Spider crawl data. The script will back up critical changes in website HTML content to a Network Attached Storage (NAS), manage a changelog for added or removed pages, save specific reporting files, and perform periodic cleanup of old crawl data from the local hard drive (HDD) and potentially the Screaming Frog application database to optimize storage.

---

### **2\. Goals 🎯**

* **Automate Backup:** Streamline the process of backing up important Screaming Frog crawl data, focusing on HTML changes and key reports.  
* **Storage Optimization:** Significantly reduce storage footprint on the local HDD by archiving and deleting old crawl data.  
* **Change Tracking:** Maintain a historical changelog of added or removed HTML pages for each client and competitor.  
* **Data Consistency:** Ensure a standardized set of reporting files are backed up for all entities.  
* **Efficiency:** Reduce manual effort involved in managing and cleaning up crawl data.

---

### **3\. Target User 🧑‍💻**

The primary user is an individual or team using Screaming Frog SEO Spider for website crawling and analysis, needing an automated solution for data backup and retention.

---

### **4\. User Stories 🗣️**

* As a user, I want the script to identify `.html` files that have changed since the last NAS backup, so I only store differential updates.  
* As a user, I want a changelog automatically updated in the client's NAS directory when `.html` pages are added or removed between the current crawl and the last NAS backup, so I can track website structural changes.  
* As a user, I want to define a standard set of report files (e.g., `issues_overview_report.csv`) to be backed up to the NAS for all clients and competitors, so reporting data is consistently archived.  
* As a user, I want the script to automatically clean up local crawl data older than 6 weeks by removing most files but keeping `page_source` directories and the `issues_overview_report.csv`, so I save space while retaining essential data.  
* As a user, I want the script to automatically delete all local crawl data directories older than 3 months, so I can free up significant HDD space.  
* As a user, I want the script to remove crawls older than 3 months from the Screaming Frog crawl database (if applicable, e.g., when using Database Storage mode, or by deleting `.seospider` project files), so overall storage overhead is reduced.

---

### **5\. Proposed Solution Overview 🛠️**

The proposed solution is a Python script that will:

1. Scan configured local directories containing Screaming Frog crawls for various clients and competitors.  
2. For each client/competitor, identify the latest crawl.  
3. Compare `.html` files in the `page_source` directory of the current crawl against the latest backup on the NAS. Changed/new HTML files are copied to a new timestamped backup directory on the NAS.  
4. Update a `changelog.md` file on the NAS for the client/competitor, noting any added or removed HTML pages.  
5. Copy a predefined list of standard reporting files from the current crawl to the new NAS backup directory.  
6. Perform a partial cleanup of local crawl data older than 6 weeks.  
7. Perform a full cleanup of local crawl data older than 3 months.  
8. Optionally, if Screaming Frog's "Database Storage" mode is used, connect to the database and remove entries for crawls older than 3 months. Otherwise, ensure `.seospider` project files are removed as part of the 3-month directory cleanup.

---

### **6\. Functional Requirements (FR) ⚙️**

**FR1: Configuration**

* The script must be configurable via an external file (e.g., `config.ini` or `config.yaml`).  
* Configurable parameters must include:  
  * `local_crawl_root_path`: Absolute path to the main directory on the HDD containing all client/competitor crawl folders.  
  * `nas_backup_root_path`: Absolute path to the root directory on the NAS for storing backups.  
  * `reports_to_save`: A list of filenames for standard reports to be backed up (e.g., `["issues_overview_report.csv", "sitemap.xml"]`).  
  * `html_source_dirname`: Name of the directory within each crawl containing the HTML files (e.g., "page\_source").  
  * `db_cleanup_config` (Optional): Parameters for connecting to Screaming Frog's central database if "Database Storage" mode is used (host, port, user, password, database name).

**FR2: HTML Change Detection and Backup to NAS**

* For each client/competitor sub-directory in `local_crawl_root_path`:  
  * Identify the chronologically latest crawl directory locally.  
  * Identify the latest timestamped backup directory for this client/competitor on the NAS. If none exists, all HTML files from the current crawl are considered new.  
  * Compare each `.html` file in the configured `html_source_dirname` of the current local crawl with its counterpart in the latest NAS backup (if one exists). Comparison should ideally use file content hashing (e.g., MD5 or SHA256).  
  * If an `.html` file is new or its content has changed, copy it to the NAS: `[nas_backup_root_path]/[Client_Competitor_Name]/[YYYY-MM-DD_HH-MM-SS_Backup]/html_changes/[original_relative_path]/[file.html]`. The timestamp is for the backup event.

**FR3: Changelog Management**

* For each client/competitor:  
  * A changelog file (e.g., `changelog.md`) shall be maintained at `[nas_backup_root_path]/[Client_Competitor_Name]/changelog.md`.  
  * Compare the list of `.html` files (from `html_source_dirname`) in the current local crawl against the list of `.html` files in the `html_changes` directory of the latest NAS backup for that client/competitor.  
  * If an `.html` file is in the current crawl but not in the last NAS backup, append an entry to the changelog: `YYYY-MM-DD - ADDED: [relative_path_to_file.html]`.  
  * If an `.html` file was in the last NAS backup but is not in the current crawl, append an entry to the changelog: `YYYY-MM-DD - REMOVED: [relative_path_to_file.html]`.  
  * The changelog must be appended to, not overwritten.

**FR4: Standard Reporting File Backup to NAS**

* For each processed local crawl that is being backed up:  
  * Copy the files specified in the `reports_to_save` configuration from the local crawl directory to the NAS: `[nas_backup_root_path]/[Client_Competitor_Name]/[YYYY-MM-DD_HH-MM-SS_Backup]/reports/[report_file_name]`.

**FR5: 6-Week Local HDD Cleanup**

* Scan all crawl directories within each client/competitor folder under `local_crawl_root_path`.  
* Identify crawl directories based on their creation/modification date or a date embedded in their name.  
* For crawl directories older than 6 weeks:  
  * Delete all files and subdirectories **except**:  
    * The entire directory specified by `html_source_dirname` (e.g., `page_source/`).  
    * The `issues_overview_report.csv` file (or a configurable list of essential reports to keep locally for this interim period).

**FR6: 3-Month Local HDD Cleanup**

* Scan all crawl directories within each client/competitor folder under `local_crawl_root_path`.  
* Identify crawl directories older than 3 months.  
* For each such crawl directory:  
  * Delete the entire crawl directory and all its contents from the local HDD. This includes any `.seospider` project files.

**FR7: Screaming Frog Database Scrubbing (Conditional)**

* If Screaming Frog's "Database Storage" mode is actively used and configured in the script:  
  * Connect to the configured Screaming Frog database.  
  * Identify and delete crawl records/data older than 3 months.  
* If "Database Storage" mode is not used, this requirement is primarily met by FR6 deleting the `.seospider` project files (which are individual databases for each crawl). The script should ensure these files are indeed removed.

**FR8: Logging**

* The script must generate logs of its operations, including:  
  * Script start and end times.  
  * Files/directories backed up.  
  * Files/directories deleted.  
  * Changelog updates.  
  * Errors encountered (e.g., NAS connection failure, file access issues).  
* Logs should be stored in a configurable location and ideally rotated.

---

### **7\. Non-Functional Requirements (NFR) 🌟**

* **NFR1: Reliability:** The script should handle common errors gracefully (e.g., network issues, file permissions, missing files/directories) and log them appropriately without crashing.  
* **NFR2: Usability:**  
  * Clear and straightforward configuration.  
  * Informative console output indicating progress and actions taken.  
* **NFR3: Maintainability:** Code should be well-structured, commented, and follow Python best practices to allow for easy understanding and future modifications.  
* **NFR4: Performance:** The script should perform file operations (hashing, copying, deletion) efficiently. While not a real-time system, it should complete its tasks within a reasonable timeframe for typical crawl sizes.  
* **NFR5: Security:** If NAS or database credentials are required, they should not be hardcoded directly in the script. Preference for environment variables or a secure configuration method.  
* **NFR6: Idempotency (for backup):** Re-running the script on the same up-to-date local crawl should not result in duplicate data on the NAS or erroneous changelog entries.

---

### **8\. Data Management 💾**

* **Crawl Identification:** Local crawls are expected to be in directories. The age of a crawl will be determined by the directory's modification timestamp or a timestamp in its name (e.g., `YYYY-MM-DD_CrawlName`).  
* **Previous Update State:** The "previous update" for HTML diffing and changelog generation will be determined by the content of the latest timestamped backup directory for that specific client/competitor on the NAS.  
* **NAS Structure:**  
  * `[nas_backup_root_path]/`  
    * `[Client_Competitor_Name]/`  
      * `changelog.md`  
      * `[YYYY-MM-DD_HH-MM-SS_Backup]/` (Timestamp of the backup operation)  
        * `html_changes/` (Contains only new/changed HTML files, preserving relative paths)  
        * `reports/` (Contains standard reports)

---

### **9\. Assumptions 🤔**

* Screaming Frog crawls are organized locally into a main directory, with subdirectories for each client/competitor. Each client/competitor directory contains individual crawl folders.  
* Crawl directory names or metadata allow for reliable determination of their creation date.  
* The script will have necessary read/write permissions for local crawl directories and the NAS backup location.  
* The specified `html_source_dirname` (e.g., `page_source`) exists within crawl directories and contains the `.html` files to be monitored.  
* The user is responsible for ensuring Screaming Frog is configured to export/save the necessary files (HTML in `page_source`, specified reports) that the script expects to find.  
* "Changed" HTML means content difference, detectable by file hashing.  
* If Screaming Frog's "Database Storage" feature is not used, the term "Screaming Frog crawl database" refers to the individual `.seospider` project files located within each crawl's directory.

---

### **10\. Questions & Clarifications Needed ❓**

* How are crawl dates precisely determined? (Directory name pattern, file metadata?)  
* What is the exact structure of a Screaming Frog crawl output directory, specifically the location of `.html` files and standard reports? (Confirming `page_source` is standard).  
* Regarding FR7: Is the user utilizing Screaming Frog's "Database Storage" feature (connecting to an external like MySQL/PostgreSQL or built-in HSQLDB)? If so, details of this database will be required. If not, FR6 (deleting crawl directories including `.seospider` files) covers the primary aspect of "database" cleanup.

---

### **11\. Success Metrics 📈**

* Reduction in local HDD space used by Screaming Frog data over time.  
* Successful and verifiable backup of HTML changes and specified reports to the NAS.  
* Accurate and up-to-date changelogs for website page additions/removals.  
* Reduction in manual time spent managing and cleaning up crawl data.  
* Script runs reliably on a scheduled basis without frequent errors.

---

### **12\. Future Considerations (Optional Enhancements) 🚀**

* GUI for configuration and triggering the script.  
* Email notifications for script completion or errors.  
* More sophisticated diffing for HTML (e.g., highlighting specific changes within files).  
* Integration with task schedulers (e.g., cron, Windows Task Scheduler).  
* Dry-run mode to simulate actions without making changes.  
* Support for cloud storage (S3, Google Cloud Storage) in addition to NAS.

---

### **13\. Out of Scope ❌**

* Modifying Screaming Frog's internal application settings or `screamingfrog.config` file. The script consumes outputs based on existing configurations.  
* Real-time monitoring; the script is intended to be run periodically.  
* Performing the actual Screaming Frog crawls. This script manages data *after* crawls are completed.  
* Recovering data from backups; this script focuses on backup and cleanup.

