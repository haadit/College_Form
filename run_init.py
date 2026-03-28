"""
Create database (if needed), apply init.sql (enquiries), optional seed, admin user.
Run from project root: python run_init.py
"""
import os
import sys

import psycopg2
from psycopg2 import sql as psql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv

_ROOT = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_ROOT, ".env"))

sys.path.insert(0, os.path.join(_ROOT, "flask_admin_panel"))
from db_init import apply_enquiries_schema, apply_seed_if_empty

DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASS = os.environ.get("DB_PASSWORD", "Aa@12345")
DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "svce_admissions")


def ensure_database():
    conn = psycopg2.connect(
        dbname="postgres",
        user=DB_USER,
        password=DB_PASS,
        host=DB_HOST,
        port=DB_PORT,
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,))
    if not cur.fetchone():
        cur.execute(psql.SQL("CREATE DATABASE {}").format(psql.Identifier(DB_NAME)))
        print(f"Created database '{DB_NAME}'.")
    else:
        print(f"Database '{DB_NAME}' already exists.")
    cur.close()
    conn.close()


def main():
    print(f"Connecting to Postgres at {DB_HOST}:{DB_PORT} as {DB_USER}...")
    ensure_database()

    print(f"Connecting to '{DB_NAME}'...")
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        host=DB_HOST,
        port=DB_PORT,
    )
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS admin_users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                role VARCHAR(20) NOT NULL
            );
            """
        )
        cur.execute("SELECT 1 FROM admin_users WHERE username = 'admin'")
        if not cur.fetchone():
            cur.execute(
                "INSERT INTO admin_users (username, password, role) VALUES ('admin', 'admin123', 'admin')"
            )
            print("Default admin user created (admin / admin123).")
        cur.close()

        apply_enquiries_schema(conn)
        print("Applied init.sql (enquiries table).")
        apply_seed_if_empty(conn)
        print("Seed check complete (sample rows only if table was empty).")

        conn.commit()
        print("Done.")
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
