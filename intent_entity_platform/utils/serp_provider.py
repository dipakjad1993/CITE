"""
SERP provider abstraction + 30-day SQLite cache.
Providers: serper | dataforseo | searlo | ddg_fallback (default, stdlib, no key).
Env: SERP_PROVIDER, SERPER_API_KEY, DATAFORSEO_LOGIN, DATAFORSEO_PASSWORD, SEARLO_API_KEY.
Stdlib only (sqlite3 + urllib).
"""
import hashlib
import json
import os
import sqlite3
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Any

_CACHE_DB = Path(__file__).parent.parent / "data" / "serp_cache.sqlite3"
_CACHE_TTL_S = 30 * 24 * 3600


def _locale_parts(locale: str = "en-US") -> tuple:
    parts = str(locale or "en-US").replace("_", "-").split("-")
    language = parts[0].lower() if parts else "en"
    country = parts[-1].upper() if len(parts) > 1 and len(parts[-1]) == 2 else "US"
    return language, country


def _df_location_code(country: str) -> tuple:
    codes = {"US": 2840, "GB": 2826, "CA": 2124, "IN": 2036,
             "DE": 2276, "FR": 2250, "JP": 2392, "BR": 2076}
    code = codes.get(country)
    return (code, "US" if code is None else country)


def _db():
    _CACHE_DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(_CACHE_DB), timeout=10)
    con.execute("""CREATE TABLE IF NOT EXISTS serp_cache(
        key TEXT PRIMARY KEY, provider TEXT, query TEXT, payload TEXT, created REAL)""")
    return con


def _cache_key(provider: str, query: str, num: int, locale: str = "") -> str:
    return hashlib.sha256(
        f"{provider}|{locale.lower().strip()}|{query.lower().strip()}|{num}".encode()).hexdigest()


def cache_get(provider: str, query: str, num: int, locale: str = ""):
    try:
        con = _db()
        row = con.execute("SELECT payload, created FROM serp_cache WHERE key=?",
                          (_cache_key(provider, query, num, locale),)).fetchone()
        con.close()
        if not row:
            return None
        payload, created = row
        if time.time() - created > _CACHE_TTL_S:
            return None
        data = json.loads(payload)
        data["_cached"] = True
        return data
    except Exception:
        return None


def cache_put(provider: str, query: str, num: int, payload: Dict, locale: str = ""):
    try:
        con = _db()
        con.execute("REPLACE INTO serp_cache(key,provider,query,payload,created) VALUES(?,?,?,?,?)",
                    (_cache_key(provider, query, num, locale), provider, query,
                     json.dumps(payload)[:200000], time.time()))
        con.commit()
        con.close()
    except Exception:
        pass


def _fetch_serper(query: str, num: int, locale: str = "en-US") -> Dict:
    key = os.environ.get("SERPER_API_KEY", "")
    if not key:
        return {"ok": False, "error": "SERPER_API_KEY not configured"}
    try:
        language, country = _locale_parts(locale)
        body = json.dumps({"q": query, "num": num, "hl": language, "gl": country}).encode()
        req = urllib.request.Request("https://google.serper.dev/search",
                                     data=body,
                                     headers={"X-API-KEY": key, "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        results = []
        for i, r in enumerate((data.get("organic") or [])[:num]):
            results.append({"title": r.get("title", "")[:120], "url": r.get("link", ""),
                            "snippet": r.get("snippet", "")[:300], "position": i + 1})
        return {"ok": bool(results), "backend": "serper", "query": query,
                "requested_locale": locale, "effective_locale": f"{language}-{country}",
                "results": results, "raw_top10_html": "",
                "meta": {"ai_overview": bool(data.get("aiOverview")),
                         "paa": [x.get("question", "") for x in (data.get("peopleAlsoAsk") or [])[:8]],
                         "serp_features": list((data.get("searchParameters") or {}).keys())},
                "error": None if results else "serper returned no organic results"}
    except Exception as e:
        return {"ok": False, "backend": "serper", "query": query, "results": [], "error": str(e)[:300]}


def _fetch_dataforseo(query: str, num: int, locale: str = "en-US") -> Dict:
    import base64
    login = os.environ.get("DATAFORSEO_LOGIN", "")
    pwd = os.environ.get("DATAFORSEO_PASSWORD", "")
    if not login or not pwd:
        return {"ok": False, "error": "DATAFORSEO_LOGIN/PASSWORD not configured"}
    try:
        cred = base64.b64encode(f"{login}:{pwd}".encode()).decode()
        language, country = _locale_parts(locale)
        location_code, effective_country = _df_location_code(country)
        body = json.dumps([{"keyword": query, "location_code": location_code,
                              "language_code": language, "depth": num}]).encode()
        req = urllib.request.Request("https://api.dataforseo.com/v3/serp/google/organic/live/advanced",
                                     data=body,
                                     headers={"Authorization": f"Basic {cred}",
                                              "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        tasks = (data.get("tasks") or [{}])[0]
        items = ((tasks.get("result") or [{}])[0].get("items")) or []
        results = []
        for it in items:
            if it.get("type") == "organic":
                results.append({"title": (it.get("title") or "")[:120],
                                "url": it.get("url", "") or it.get("link", ""),
                                "snippet": (it.get("description") or it.get("snippet") or "")[:300],
                                "position": it.get("rank_group") or len(results) + 1})
            if len(results) >= num:
                break
        return {"ok": bool(results), "backend": "dataforseo", "query": query,
                "requested_locale": locale, "effective_locale": f"{language}-{effective_country}",
                "results": results, "error": None if results else "dataforseo returned no organic items"}
    except Exception as e:
        return {"ok": False, "backend": "dataforseo", "query": query, "results": [], "error": str(e)[:300]}


def _fetch_ddg(query: str, num: int, locale: str = "en-US") -> Dict:
    from .web_data import web_search as _ddg
    r = _ddg(query, num=num)
    r["raw_top10_html"] = ""
    r["requested_locale"] = locale
    r["effective_locale"] = "global/undisclosed"
    r["locale_note"] = ("DuckDuckGo fallback does not support locale targeting; "
                        "results are global. Use SERPER_API_KEY or DataForSEO for locale-specific SERPs.")
    return r


def serp_fetch(query: str, num: int = 10, provider: str = None,
               locale: str = "en-US") -> Dict[str, Any]:
    """Main entry: provider abstraction with SQLite 30d cache + ddg fallback.

    Always returns {"ok", "backend", "query", "results": [...], "error", "_cached"}.
    Raw top-10 HTML is stored only when provider supplies it; parsed signals always stored.
    """
    provider = (provider or os.environ.get("SERP_PROVIDER", "ddg_fallback")).lower().strip()
    locale = str(locale or "en-US")
    cached = cache_get(provider, query, num, locale)
    if cached:
        cached["requested_locale"] = locale
        return cached
    fetchers = {"serper": _fetch_serper, "dataforseo": _fetch_dataforseo,
                "searlo": _fetch_ddg, "ddg_fallback": _fetch_ddg, "ddg": _fetch_ddg}
    fn = fetchers.get(provider, _fetch_ddg)
    res = fn(query, num, locale)
    if not res.get("ok") and provider not in ("ddg_fallback", "ddg"):
        fb = _fetch_ddg(query, num, locale)
        fb["fallback_from"] = provider
        res = fb
    try:
        cache_put(res.get("backend", provider), query, num,
                   {"ok": res.get("ok"), "backend": res.get("backend"),
                    "query": query, "results": res.get("results", [])[:num],
                    "meta": res.get("meta", {}), "error": res.get("error"),
                    "effective_locale": res.get("effective_locale", ""),
                    "locale_note": res.get("locale_note", "")}, locale)
    except Exception:
        pass
    res["_cached"] = False
    return res
