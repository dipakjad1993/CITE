"""Calibration feedback loop for heuristic module scores (stdlib only).

Predictions are logged per analysis; observed outcomes are recorded later.
`fit()` returns a simple least-squares linear mapping from predicted to
observed so a "GEO readiness 82" can be checked against reality instead of
being decoration. Never invents outcomes: with <3 pairs it returns identity.
"""
import os
import sqlite3
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from .persistence import _con
except ImportError:
    from persistence import _con

_SCHEMA = """
CREATE TABLE IF NOT EXISTS calibration_predictions(
  id TEXT PRIMARY KEY, module TEXT NOT NULL, score REAL NOT NULL,
  context TEXT NOT NULL DEFAULT '{}', analysis_id TEXT NOT NULL DEFAULT '',
  created REAL NOT NULL);
CREATE TABLE IF NOT EXISTS calibration_outcomes(
  prediction_id TEXT PRIMARY KEY, metric TEXT NOT NULL, observed REAL NOT NULL,
  note TEXT NOT NULL DEFAULT '', created REAL NOT NULL);
CREATE INDEX IF NOT EXISTS idx_cal_module ON calibration_predictions(module, created);
"""

MIN_PAIRS = 3


def _connect() -> sqlite3.Connection:
    con = _con()
    con.executescript(_SCHEMA)
    return con


def record_prediction(module: str, score: float, analysis_id: str = "",
                      context: Optional[Dict[str, Any]] = None) -> str:
    import json
    pid = uuid.uuid4().hex
    con = _connect()
    try:
        con.execute(
            "INSERT INTO calibration_predictions(id,module,score,context,analysis_id,created) "
            "VALUES(?,?,?,?,?,?)",
            (pid, str(module)[:16], float(score),
             json.dumps(context or {}, default=str)[:20000],
             str(analysis_id)[:120], time.time()))
        con.commit()
        return pid
    finally:
        con.close()


def record_outcome(prediction_id: str, observed: float, metric: str = "citation_rate",
                   note: str = "") -> bool:
    con = _connect()
    try:
        cur = con.execute(
            "INSERT OR REPLACE INTO calibration_outcomes"
            "(prediction_id,metric,observed,note,created) VALUES(?,?,?,?,?)",
            (str(prediction_id)[:64], str(metric)[:80], float(observed),
             str(note)[:1000], time.time()))
        con.commit()
        return cur.rowcount > 0
    finally:
        con.close()


def pairs(module: str) -> List[Dict[str, Any]]:
    con = _connect()
    try:
        rows = con.execute(
            "SELECT p.id, p.score, o.observed, o.metric, p.created "
            "FROM calibration_predictions p JOIN calibration_outcomes o "
            "ON o.prediction_id=p.id WHERE p.module=? ORDER BY p.created",
            (str(module)[:16],)).fetchall()
        return [{"id": r[0], "predicted": float(r[1]), "observed": float(r[2]),
                 "metric": r[3], "created": r[4]} for r in rows]
    finally:
        con.close()


def fit(module: str) -> Dict[str, Any]:
    """Least-squares observed = slope * predicted + intercept."""
    data = pairs(module)
    n = len(data)
    result: Dict[str, Any] = {
        "module": str(module), "pairs": n, "slope": 1.0, "intercept": 0.0,
        "status": "INSUFFICIENT_DATA" if n < MIN_PAIRS else "CALIBRATED",
        "min_pairs": MIN_PAIRS,
    }
    if n >= MIN_PAIRS:
        xs = [d["predicted"] for d in data]
        ys = [d["observed"] for d in data]
        mx, my = sum(xs) / n, sum(ys) / n
        den = sum((x - mx) ** 2 for x in xs)
        if den > 1e-12:
            slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den
            result["slope"] = round(slope, 5)
            result["intercept"] = round(my - slope * mx, 5)
        else:
            result["status"] = "INSUFFICIENT_VARIANCE"
    return result


def apply_calibration(module: str, score: float) -> Dict[str, Any]:
    model = fit(module)
    raw = float(score)
    adjusted = model["slope"] * raw + model["intercept"]
    return {
        "raw_score": raw,
        "calibrated_score": round(adjusted, 3) if model["status"] == "CALIBRATED" else raw,
        "status": model["status"],
        "pairs": model["pairs"],
    }
