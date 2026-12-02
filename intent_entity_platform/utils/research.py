"""Registry access and freshness checks for 2026 third-party research claims.

The .yml registry uses a restricted subset parsed here without PyYAML.
Missing or unreadable file yields an empty registry. No network calls are made
unless head_check=True, and network failures are reported as unverified.
"""
import datetime
import json
import re
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

_CLAIMS_PATH = Path(__file__).parent.parent / "data" / "research_claims.yml"
_FIELDS = ("id", "claim", "source_url", "publisher", "published_at",
           "verified_at", "sample_size", "method", "caveats", "tag")
_KV = re.compile(r"^(\s*)(?:-\s*)?([A-Za-z_][A-Za-z0-9_]*)\s*:\s*(.*)$")
_UA = {"User-Agent": "ContentIntelligenceBot/3.0 (+https://example.com/bot)"}
_TIMEOUT = 5


def _unquote(text: str) -> str:
    value = text.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("\"", "'"):
        if value[0] == "\"":
            try:
                parsed = json.loads(value)
                return str(parsed) if isinstance(parsed, (str, int, float, bool)) else value[1:-1]
            except (ValueError, TypeError):
                return value[1:-1].replace("\\\"", "\"")
        return value[1:-1].replace("''", "'")
    return value


def _split_flow(text: str) -> List[str]:
    parts = []
    current = []
    quote = ""
    escaped = False
    for char in text:
        if escaped:
            current.append(char)
            escaped = False
        elif char == "\\" and quote == "\"":
            current.append(char)
            escaped = True
        elif quote:
            current.append(char)
            if char == quote:
                quote = ""
        elif char in ("\"", "'"):
            current.append(char)
            quote = char
        elif char == ",":
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    parts.append("".join(current).strip())
    return [part for part in parts if part]


def _parse_value(text: str) -> Any:
    value = text.strip()
    if value.startswith("[") and value.endswith("]"):
        return [_unquote(part) for part in _split_flow(value[1:-1])]
    return _unquote(value)


def _parse_yaml(text: str) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    current: Optional[Dict[str, Any]] = None
    last_key: Optional[str] = None
    last_indent = 0
    for raw in text.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = _KV.match(line)
        if not match:
            if current is not None and last_key and len(line) - len(line.lstrip()) > last_indent:
                current[last_key] = str(current.get(last_key, "")) + " " + stripped
            continue
        indent, key, value = match.group(1), match.group(2), match.group(3)
        if key not in _FIELDS:
            last_key = None
            continue
        if current is None or (key == "id" and stripped.startswith("- ")):
            current = {field: "" for field in _FIELDS}
            items.append(current)
        current[key] = _parse_value(value)
        last_key = key
        last_indent = len(indent)
    return items


def _normalize(item: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for field in _FIELDS:
        value = item.get(field, "")
        if field == "source_url":
            if isinstance(value, str):
                value = [value] if value.strip() else []
            else:
                value = [str(entry).strip() for entry in value if str(entry).strip()]
            out[field] = value
        else:
            out[field] = str(value).strip()
    return out


def load_claims() -> List[Dict[str, Any]]:
    """Load the research claim registry; empty list on missing or broken file."""
    try:
        text = _CLAIMS_PATH.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return []
    return [_normalize(item) for item in _parse_yaml(text) if item.get("id")]


def get_claim(claim_id: str) -> Optional[Dict[str, Any]]:
    """Return a copy of one claim by id, or None."""
    if not claim_id:
        return None
    for claim in load_claims():
        if claim["id"] == claim_id:
            return dict(claim)
    return None


def _verified_date(claim: Dict[str, Any]) -> Optional[datetime.date]:
    raw = claim.get("verified_at") or ""
    try:
        return datetime.date.fromisoformat(str(raw)[:10])
    except (TypeError, ValueError):
        return None


def _age_days(claim: Dict[str, Any], today: Optional[datetime.date] = None) -> Optional[int]:
    verified = _verified_date(claim)
    if verified is None:
        return None
    return max(0, ((today or datetime.date.today()) - verified).days)


def _sources(claim: Dict[str, Any]) -> List[str]:
    value = claim.get("source_url") or []
    if isinstance(value, str):
        value = [value]
    return [str(entry).strip() for entry in value if str(entry).strip()]


def _head_check(url: str) -> bool:
    try:
        request = urllib.request.Request(url, headers=_UA, method="HEAD")
        with urllib.request.urlopen(request, timeout=_TIMEOUT) as response:
            return 200 <= int(getattr(response, "status", 0) or 0) < 400
    except Exception:
        return False


def verify_claims(max_age_days: int = 180, head_check: bool = False) -> Dict[str, Any]:
    """Bucket claims into fresh / stale / missing_source / unverified."""
    try:
        max_age_days = int(max_age_days)
    except (TypeError, ValueError):
        max_age_days = 180
    result: Dict[str, Any] = {"total": 0, "fresh": 0, "stale": 0,
                              "missing_source": 0, "unverified": 0, "details": []}
    today = datetime.date.today()
    for claim in load_claims():
        result["total"] += 1
        sources = _sources(claim)
        age = _age_days(claim, today)
        head_ok = True
        if head_check and sources:
            head_ok = _head_check(sources[0])
        if not sources:
            status = "missing_source"
        elif age is None or not head_ok:
            status = "unverified"
        elif age > max_age_days:
            status = "stale"
        else:
            status = "fresh"
        result[status] += 1
        result["details"].append({
            "id": claim["id"],
            "status": status,
            "age_days": age,
            "verified_at": claim["verified_at"],
            "source_url": sources[0] if sources else "",
            "source_count": len(sources),
            "head_check_ok": head_ok if head_check and sources else None,
        })
    return result


def render_context(max_age_days: int = 180) -> Dict[str, Any]:
    """Compact, injection-ready claim view with honesty tags."""
    try:
        max_age_days = int(max_age_days)
    except (TypeError, ValueError):
        max_age_days = 180
    rendered = []
    for claim in load_claims():
        age = _age_days(claim)
        cited = bool(_sources(claim)) and age is not None and age <= max_age_days
        rendered.append({
            "id": claim["id"],
            "claim": claim["claim"],
            "source_url": claim["source_url"],
            "publisher": claim["publisher"],
            "verified_at": claim["verified_at"],
            "caveats": claim["caveats"],
            "tag": "cited_research" if cited else "unverified_context",
        })
    return {"total": len(rendered), "claims": rendered}
