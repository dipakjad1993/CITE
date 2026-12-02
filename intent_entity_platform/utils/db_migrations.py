"""Small versioned schema runner for CITE's SQLite stores (stdlib only).

Tables are created idempotently by their owning modules; migrations record
which schema generation a database has reached and add anything introduced
after generation 1.
"""
from pathlib import Path
from typing import List, Tuple

try:
    from .persistence import _con, _DB_PATH
except ImportError:
    from persistence import _con, _DB_PATH

SCHEMA_VERSION = 1
_META = "CREATE TABLE IF NOT EXISTS schema_meta(version INTEGER NOT NULL, applied REAL NOT NULL)"
MIGRATIONS: List[Tuple[int, str]] = [
    (1, _META),
]


def current_version() -> int:
    con = _con()
    try:
        con.execute(_META)
        row = con.execute("SELECT MAX(version) FROM schema_meta").fetchone()
        return int(row[0] or 0)
    finally:
        con.close()


def migrate() -> int:
    import time
    con = _con()
    try:
        con.execute(_META)
        for version, sql in MIGRATIONS:
            if version <= current_version():
                continue
            con.executescript(sql)
            con.execute("INSERT INTO schema_meta(version,applied) VALUES(?,?)",
                        (version, time.time()))
        con.commit()
        return current_version()
    finally:
        con.close()


def reset() -> None:
    """Delete the primary database and its WAL/SHM sidecars."""
    path = Path(_DB_PATH)
    for suffix in ("", "-wal", "-shm", "-journal"):
        candidate = Path(str(path) + suffix)
        if candidate.exists():
            candidate.unlink()


def status() -> dict:
    return {"db_path": str(_DB_PATH), "schema_version": current_version(),
            "expected_version": SCHEMA_VERSION,
            "ok": current_version() >= SCHEMA_VERSION}
