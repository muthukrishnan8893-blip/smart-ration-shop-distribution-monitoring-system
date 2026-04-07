# ============================================================
#  models/db.py
#  Database connection helper using mysql-connector-python
# ============================================================

import mysql.connector
from mysql.connector import Error


# ── Database configuration ──────────────────────────────────
DB_CONFIG = {
    'host':     'localhost',
    'user':     'root',        # Change to your MySQL username
    'password': '12345678',    # MySQL password
    'database': 'smart_ration_db',
    'port':     3306,
    'autocommit': False
}


def get_connection():
    """Return a new MySQL connection."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        if conn.is_connected():
            return conn
    except Error as e:
        print(f"[DB ERROR] Could not connect to MySQL: {e}")
        return None


def execute_query(query, params=None, fetch=False, fetchone=False):
    """
    General-purpose query executor.
    - fetch=True    → returns all rows
    - fetchone=True → returns single row
    - otherwise     → executes INSERT/UPDATE/DELETE and returns lastrowid or rowcount
    """
    conn = get_connection()
    if conn is None:
        return None

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())

        if fetchone:
            result = cursor.fetchone()
            return result

        if fetch:
            result = cursor.fetchall()
            return result

        conn.commit()
        return cursor.lastrowid if cursor.lastrowid else cursor.rowcount

    except Error as e:
        conn.rollback()
        print(f"[QUERY ERROR] {e}\nQuery: {query}\nParams: {params}")
        return None
    finally:
        cursor.close()
        conn.close()


# ── Convenience helpers ──────────────────────────────────────

def db_fetchall(query, params=None):
    return execute_query(query, params, fetch=True)

def db_fetchone(query, params=None):
    return execute_query(query, params, fetchone=True)

def db_execute(query, params=None):
    return execute_query(query, params)
