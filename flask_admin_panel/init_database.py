import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import os
from dotenv import load_dotenv

load_dotenv()
DB_USER = os.environ.get('DB_USER', 'postgres')
DB_PASS = os.environ.get('DB_PASSWORD', 'Aa@12345')
DB_HOST = os.environ.get('DB_HOST', '127.0.0.1')
DB_PORT = os.environ.get('DB_PORT', '5432')

print(f"Connecting to Postgres with user={DB_USER}, host={DB_HOST}:{DB_PORT}...")
try:
    conn = psycopg2.connect(dbname='postgres', user=DB_USER, password=DB_PASS, host=DB_HOST, port=DB_PORT)
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    
    cursor.execute("SELECT 1 FROM pg_database WHERE datname='svce_admissions'")
    if not cursor.fetchone():
        print("Database 'svce_admissions' does not exist. Creating it now...")
        cursor.execute("CREATE DATABASE svce_admissions;")
        print("SUCCESS: Database 'svce_admissions' created.")
    else:
        print("Database 'svce_admissions' already exists.")
        
    cursor.close()
    conn.close()
except Exception as e:
    print(f"FAILED: {e}")
