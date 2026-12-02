import inspect
import json
import sqlite3
import threading
import time
import traceback
import uuid
from typing import Any, Callable, Dict, List, Optional

try:
    from .persistence import _con
except ImportError:
    from persistence import _con

QUEUED = "QUEUED"
RUNNING = "RUNNING"
DONE = "DONE"
FAILED = "FAILED"
CANCELLED = "CANCELLED"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs(
  id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL, result TEXT, error TEXT, created REAL NOT NULL,
  started REAL, finished REAL, workspace TEXT NOT NULL DEFAULT 'default');
CREATE INDEX IF NOT EXISTS idx_jobs_status_created ON jobs(status, created);
CREATE INDEX IF NOT EXISTS idx_jobs_workspace ON jobs(workspace, created);
"""

handlers: Dict[str, Callable] = {}
_REGISTRY_LOCK = threading.RLock()
_COLUMNS = "id, kind, payload, status, result, error, created, started, finished, workspace"


def _connect() -> sqlite3.Connection:
    con = _con()
    con.executescript(_SCHEMA)
    return con


def _row_to_dict(row) -> Dict[str, Any]:
    job = dict(zip(_COLUMNS.split(", "), row))
    for field in ("payload", "result"):
        value = job.get(field)
        if value is not None:
            try:
                job[field] = json.loads(value)
            except (TypeError, ValueError):
                pass
    return job


def register(kind: str) -> Callable:
    def decorator(fn: Callable) -> Callable:
        with _REGISTRY_LOCK:
            handlers[str(kind)] = fn
        return fn
    return decorator


def enqueue(kind: str, payload: Any, workspace: str = "default", worker: Optional[Callable] = None) -> str:
    if callable(worker):
        with _REGISTRY_LOCK:
            handlers[str(kind)] = worker
    job_id = uuid.uuid4().hex
    con = _connect()
    try:
        con.execute(
            "INSERT INTO jobs(id, kind, payload, status, created, workspace) "
            "VALUES(?,?,?,?,?,?)",
            (
                job_id,
                str(kind),
                json.dumps(payload, default=str),
                QUEUED,
                time.time(),
                str(workspace or "default"),
            ),
        )
        con.commit()
        return job_id
    finally:
        con.close()


def get_job(job_id: str) -> Optional[Dict[str, Any]]:
    con = _connect()
    try:
        row = con.execute(
            "SELECT %s FROM jobs WHERE id=?" % _COLUMNS, (str(job_id),)
        ).fetchone()
        return _row_to_dict(row) if row else None
    finally:
        con.close()


def list_jobs(workspace: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
    limit = max(1, min(int(limit), 1000))
    con = _connect()
    try:
        if workspace is None:
            rows = con.execute(
                "SELECT %s FROM jobs ORDER BY created DESC LIMIT ?" % _COLUMNS,
                (limit,),
            ).fetchall()
        else:
            rows = con.execute(
                "SELECT %s FROM jobs WHERE workspace=? ORDER BY created DESC LIMIT ?" % _COLUMNS,
                (str(workspace), limit),
            ).fetchall()
        return [_row_to_dict(row) for row in rows]
    finally:
        con.close()


def cancel(job_id: str) -> bool:
    con = _connect()
    try:
        con.execute("BEGIN IMMEDIATE")
        cur = con.execute(
            "UPDATE jobs SET status=?, finished=? WHERE id=? AND status=?",
            (CANCELLED, time.time(), str(job_id), QUEUED),
        )
        changed = cur.rowcount > 0
        con.commit()
        return changed
    except sqlite3.Error:
        try:
            con.rollback()
        except sqlite3.Error:
            pass
        return False
    finally:
        con.close()


def _claim() -> Optional[Dict[str, Any]]:
    con = _connect()
    try:
        con.execute("BEGIN IMMEDIATE")
        row = con.execute(
            "SELECT %s FROM jobs WHERE status=? ORDER BY created ASC, id ASC LIMIT 1"
            % _COLUMNS,
            (QUEUED,),
        ).fetchone()
        if row is None:
            con.commit()
            return None
        job = _row_to_dict(row)
        cur = con.execute(
            "UPDATE jobs SET status=?, started=? WHERE id=? AND status=?",
            (RUNNING, time.time(), job["id"], QUEUED),
        )
        if cur.rowcount != 1:
            con.rollback()
            return None
        con.commit()
        return job
    except sqlite3.Error:
        try:
            con.rollback()
        except sqlite3.Error:
            pass
        return None
    finally:
        con.close()


def _call_handler(handler: Callable, payload: Any, job: Dict[str, Any]) -> Any:
    try:
        signature = inspect.signature(handler)
    except (TypeError, ValueError):
        return handler(payload)
    positional = [
        p
        for p in signature.parameters.values()
        if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)
    ]
    if len(positional) >= 2 or any(
        p.kind is inspect.Parameter.VAR_POSITIONAL for p in signature.parameters.values()
    ):
        return handler(payload, job)
    return handler(payload)


def run_worker(poll_interval: float = 0.5, once: bool = False) -> Optional[Dict[str, Any]]:
    while True:
        job = _claim()
        if job is None:
            if once:
                return None
            time.sleep(max(0.01, float(poll_interval)))
            continue
        job_id = job["id"]
        with _REGISTRY_LOCK:
            handler = handlers.get(job["kind"])
        try:
            if handler is None:
                raise LookupError("No handler registered for kind: %s" % job["kind"])
            result = _call_handler(handler, job["payload"], job)
            status = DONE
            error = None
        except Exception:
            result = None
            error = traceback.format_exc()
            status = FAILED
        con = _connect()
        try:
            con.execute(
                "UPDATE jobs SET status=?, result=?, error=?, finished=? WHERE id=?",
                (status, json.dumps(result, default=str) if result is not None else None,
                 error, time.time(), job_id),
            )
            con.commit()
        except sqlite3.Error:
            try:
                con.rollback()
            except sqlite3.Error:
                pass
        finally:
            con.close()
        record = get_job(job_id)
        if once:
            return record
