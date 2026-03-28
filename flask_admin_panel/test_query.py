import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

DB_USER = os.environ.get('DB_USER', 'postgres')
DB_PASS = os.environ.get('DB_PASSWORD', 'password')
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_PORT = os.environ.get('DB_PORT', '5432')
DB_NAME = os.environ.get('DB_NAME', 'svce_admissions')

try:
    conn = psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        port=DB_PORT
    )
    print("Connected")
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM enquiries ORDER BY created_at DESC;")
    enquiries = cur.fetchall()
    print("Success, fetched", len(enquiries))
    cur.close()
    conn.close()
except Exception as e:
    print(f"ERROR: {e}")
