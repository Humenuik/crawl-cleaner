#!/usr/bin/env python3
"""
Database utilities for the Screaming Frog Data Management and Cleanup Script.

This module provides functions for database operations, specifically for
cleaning up old crawl data from the Screaming Frog database.
"""

import datetime
import mysql.connector

def cleanup_database(db_config, full_cleanup_months, logger):
    """
    Clean up Screaming Frog database entries older than the specified number of months.
    
    Args:
        db_config (dict): Database configuration
        full_cleanup_months (int): Age in months for cleanup
        logger (logging.Logger): Logger object
    
    Returns:
        bool: True if cleanup was successful, False otherwise
    """
    # Calculate cutoff date for database cleanup
    cutoff_date = datetime.datetime.now() - datetime.timedelta(days=full_cleanup_months * 30)
    cutoff_str = cutoff_date.strftime('%Y-%m-%d')
    
    try:
        # Connect to the database
        conn = mysql.connector.connect(
            host=db_config.get('host', 'localhost'),
            port=db_config.get('port', 3306),
            user=db_config.get('user'),
            password=db_config.get('password'),
            database=db_config.get('database')
        )
        
        cursor = conn.cursor()
        
        # Execute cleanup query (this is a placeholder - actual query depends on Screaming Frog's database schema)
        # The actual query would need to be adjusted based on the specific database schema used by Screaming Frog
        query = f"DELETE FROM crawls WHERE crawl_date < '{cutoff_str}'"
        cursor.execute(query)
        
        rows_affected = cursor.rowcount
        conn.commit()
        
        logger.info(f"Cleaned up {rows_affected} crawl entries from the database")
        
        cursor.close()
        conn.close()
        
        return True
    except mysql.connector.Error as e:
        logger.error(f"Database error: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error during database cleanup: {e}")
        return False