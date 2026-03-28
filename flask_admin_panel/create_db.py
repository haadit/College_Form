import os
import sys

import psycopg2
from psycopg2 import sql as psql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(_ROOT, ".env"))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db_init import apply_enquiries_schema, apply_seed_if_empty

DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASS = os.environ.get("DB_PASSWORD", "Aa@12345")
DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "svce_admissions")

out_path = os.path.join(os.path.dirname(__file__), "out.txt")
with open(out_path, "w", encoding="utf-8") as f:
    try:
        f.write(f"Connecting to postgres on {DB_HOST}:{DB_PORT} as {DB_USER}...\n")
        conn = psycopg2.connect(
            dbname="postgres",
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT,
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,))
        if not cursor.fetchone():
            f.write(f"Database {DB_NAME} does not exist. Creating it...\n")
            cursor.execute(psql.SQL("CREATE DATABASE {}").format(psql.Identifier(DB_NAME)))
            f.write("Database created successfully!\n")
        else:
            f.write(f"Database {DB_NAME} already exists.\n")

        cursor.close()
        conn.close()
        f.write("Connection closed.\n")

        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT,
        )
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
        cur.close()
        apply_enquiries_schema(conn)
        apply_seed_if_empty(conn)
        conn.commit()
        conn.close()
        f.write("Applied admin_users, init.sql, and seed (if empty).\n")
    except Exception as e:
        f.write(f"Error: {e}\n")
