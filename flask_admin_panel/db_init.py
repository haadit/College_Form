import os

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read_sql(filename: str) -> str:
    path = os.path.join(_PROJECT_ROOT, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def apply_enquiries_schema(conn) -> None:
    """Create enquiries table from repo root init.sql (single statement)."""
    ddl = _read_sql("init.sql")
    cur = conn.cursor()
    cur.execute(ddl)
    cur.close()


def apply_seed_if_empty(conn) -> None:
    """Load seed_enquiries.sql only when the table has no rows."""
    seed_path = os.path.join(_PROJECT_ROOT, "seed_enquiries.sql")
    if not os.path.isfile(seed_path):
        return
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM enquiries")
    count = cur.fetchone()[0]
    if count and count > 0:
        cur.close()
        return
    with open(seed_path, "r", encoding="utf-8") as f:
        cur.execute(f.read().strip())
    cur.close()
