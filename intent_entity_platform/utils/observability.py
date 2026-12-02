import contextvars
import json
import logging
import math
import os
import sys
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Dict, Optional

_CONTEXT: contextvars.ContextVar[Dict[str, Any]] = contextvars.ContextVar(
    "observability_context", default={}
)
_LOG_LOCK = threading.RLock()


def _escape(value: Any) -> str:
    return str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _label_string(items) -> str:
    items = tuple(sorted((str(k), _escape(v)) for k, v in items))
    if not items:
        return ""
    return "{" + ",".join('%s="%s"' % (k, v) for k, v in items) + "}"


def _fmt(value: float) -> str:
    value = float(value)
    if math.isfinite(value) and value == int(value) and abs(value) < 1e16:
        return str(int(value))
    return repr(value)


def _percentile(values, q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return float(ordered[0])
    rank = (len(ordered) - 1) * q
    low = math.floor(rank)
    high = math.ceil(rank)
    if low == high:
        return float(ordered[int(rank)])
    return float(ordered[low] * (high - rank) + ordered[high] * (rank - low))


class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": datetime.fromtimestamp(record.created, tz=timezone.utc)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key, value in _CONTEXT.get().items():
            if key not in payload:
                payload[key] = value
        for key, value in getattr(record, "_observability_context", {}).items():
            payload[key] = value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        if record.stack_info:
            payload["stack"] = self.formatStack(record.stack_info)
        return json.dumps(payload, default=str)


def configure_logging(level=None) -> logging.Logger:
    with _LOG_LOCK:
        if level is None:
            level = os.environ.get("LOG_LEVEL", "INFO")
        if isinstance(level, str):
            resolved = logging.getLevelName(level.upper())
            level = resolved if isinstance(resolved, int) else logging.INFO
        level = int(level)
        root = logging.getLogger()
        root.setLevel(level)
        for handler in list(root.handlers):
            if getattr(handler, "_observability_json", False):
                root.removeHandler(handler)
                handler.close()
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(JSONFormatter())
        setattr(handler, "_observability_json", True)
        root.addHandler(handler)
        return root


def bind_context(**kwargs) -> contextvars.Token:
    ctx = dict(_CONTEXT.get())
    ctx.update(kwargs)
    return _CONTEXT.set(ctx)


def reset_context(token: Optional[contextvars.Token] = None) -> None:
    if token is None:
        _CONTEXT.set({})
        return
    try:
        _CONTEXT.reset(token)
    except (ValueError, RuntimeError):
        _CONTEXT.set({})


class Metrics:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._series: Dict[tuple, Dict[str, Any]] = {}

    @staticmethod
    def _key(name: str, labels: Optional[Dict[str, Any]]) -> tuple:
        items = tuple(sorted((str(k), str(v)) for k, v in (labels or {}).items()))
        return str(name), items

    def _add(self, name: str, value: float, labels: Optional[Dict[str, Any]], kind: str) -> None:
        key = self._key(name, labels)
        value = float(value)
        with self._lock:
            series = self._series.get(key)
            if series is None:
                series = {"count": 0, "sum": 0.0, "values": [], "kind": kind}
                self._series[key] = series
            series["count"] += 1
            series["sum"] += value
            series["values"].append(value)
            if kind == "summary":
                series["kind"] = "summary"

    def inc(self, name: str, labels: Optional[Dict[str, Any]] = None, value: float = 1.0) -> None:
        self._add(name, value, labels, "counter")

    def observe(self, name: str, value: float, labels: Optional[Dict[str, Any]] = None) -> None:
        self._add(name, value, labels, "summary")

    def snapshot(self) -> Dict[str, Dict[str, Any]]:
        with self._lock:
            items = [(key, dict(value), list(value["values"])) for key, value in self._series.items()]
        out: Dict[str, Dict[str, Any]] = {}
        for (name, labels), series, values in items:
            display = name if not labels else "%s%s" % (name, _label_string(labels))
            out[display] = {
                "name": name,
                "labels": dict(labels),
                "count": series["count"],
                "sum": series["sum"],
                "min": min(values) if values else 0.0,
                "max": max(values) if values else 0.0,
                "p95": _percentile(values, 0.95),
                "kind": series["kind"],
            }
        return out

    def prometheus_text(self) -> str:
        with self._lock:
            items = [(key, dict(value), list(value["values"])) for key, value in self._series.items()]
        kinds: Dict[str, str] = {}
        for (name, _), series, _ in items:
            if kinds.get(name) == "summary" or series["kind"] == "summary":
                kinds[name] = "summary"
            else:
                kinds[name] = "counter"
        help_seen = set()
        extra_seen = set()
        lines = []
        for (name, labels), series, values in items:
            label_str = _label_string(labels)
            count = series["count"]
            total = series["sum"]
            low = min(values) if values else 0.0
            high = max(values) if values else 0.0
            p95 = _percentile(values, 0.95)
            if name not in help_seen:
                lines.append("# HELP %s observability metric" % name)
                lines.append("# TYPE %s %s" % (name, kinds[name]))
                help_seen.add(name)
            if kinds[name] == "counter":
                lines.append("%s%s %s" % (name, label_str, _fmt(total)))
            else:
                lines.append("%s_count%s %s" % (name, label_str, _fmt(count)))
                lines.append("%s_sum%s %s" % (name, label_str, _fmt(total)))
                quantile_labels = tuple(labels) + (("quantile", "0.95"),)
                lines.append(
                    "%s%s %s" % (name, _label_string(quantile_labels), _fmt(p95))
                )
            for suffix, number in (("_min", low), ("_max", high)):
                type_name = name + suffix
                if type_name not in extra_seen:
                    lines.append("# TYPE %s gauge" % type_name)
                    extra_seen.add(type_name)
                lines.append("%s%s %s" % (type_name, label_str, _fmt(number)))
        return "\n".join(lines) + ("\n" if lines else "")


metrics = Metrics()


@contextmanager
def timer(name: str, labels: Optional[Dict[str, Any]] = None):
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        metrics.observe(name, elapsed_ms, labels)


def prometheus_text() -> str:
    return metrics.prometheus_text()
