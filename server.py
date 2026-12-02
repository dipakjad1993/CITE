"""
Full Web Server with all 22 module outputs + 5 blueprint outputs.
Real-time data integration. Run: python server.py
"""
import sys,os,json,traceback,urllib.request,urllib.parse,re,secrets,threading,logging
from pathlib import Path
from flask import Flask,Blueprint,request,jsonify,Response,g
from werkzeug.middleware.proxy_fix import ProxyFix
from functools import wraps
sys.path.insert(0,str(Path(__file__).parent))
from intent_entity_platform.constants import (
    PRODUCT_NAME, PRODUCT_LONG_NAME, PRODUCT_TAGLINE, APP_VERSION, TOTAL_MODULES)
from intent_entity_platform.core.engine import PlatformEngine
from intent_entity_platform.core.input_framework import (
    InputFramework,SeedKeywordInput,FirstPartyData,SMEAsset,
    BrandConstraints,AudienceProfile,TechnicalCredentials
)
from intent_entity_platform.utils.web_data import web_search as _real_web_search
from intent_entity_platform.utils.web_data import extract_page as _extract_page_shared
from intent_entity_platform.utils.security import (
    is_url_allowed, safe_fetch, check_rate_limit, validate_json_dict)
from intent_entity_platform.utils.serp_provider import serp_fetch
from intent_entity_platform.utils.content_scorer import score_content
from intent_entity_platform.utils.gsc_quickwins import parse_gsc_csv, quick_wins
from intent_entity_platform.utils.brief_generator import generate_brief
from intent_entity_platform.utils.observability import (
    configure_logging, bind_context, reset_context, metrics, prometheus_text)
from intent_entity_platform.utils import jobs as _jobs
from intent_entity_platform.utils.calibration import (
    fit as _calibration_fit, apply_calibration as _apply_calibration,
    record_prediction as _record_prediction, record_outcome as _record_outcome)
from intent_entity_platform.utils import research as _research
from intent_entity_platform.utils.auth import require_key, workspace_rate_limit, resolve_workspace
from intent_entity_platform.utils import persistence as _pst
from intent_entity_platform.services.mail import _send_email
from intent_entity_platform.services.pdf import build_report_pdf
from intent_entity_platform.ui.index_template import INDEX_HTML

configure_logging()

APP_DEBUG = os.environ.get("APP_DEBUG", "false").lower() in ("1","true","yes")
MAX_JSON_BYTES = 6 * 1024 * 1024
TRUSTED_PROXIES = int(os.environ.get("TRUSTED_PROXIES", "0"))
CORS_ORIGINS = [o.strip() for o in os.environ.get(
    "CORS_ALLOWED_ORIGINS", "http://127.0.0.1:5000,http://localhost:5000").split(",") if o.strip()]

app = Flask(__name__)
api_bp = Blueprint('api', __name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_JSON_BYTES
if TRUSTED_PROXIES:
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=TRUSTED_PROXIES,
                            x_proto=TRUSTED_PROXIES, x_host=TRUSTED_PROXIES)


def _client_ip():
    return (request.remote_addr or "unknown")[:64]

def _safe_error(public_msg, exc=None, code=500):
    try:
        logging.getLogger("content-platform").exception(
            "api_error: %s", str(exc)[:500] if exc else public_msg)
    except Exception:
        pass
    if APP_DEBUG and exc is not None:
        return jsonify({"error": public_msg, "trace": traceback.format_exc()}), code
    return jsonify({"error": public_msg}), code

def _apply_security_headers(resp):
    try:
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "SAMEORIGIN"
        resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        resp.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        nonce = getattr(g, "csp_nonce", "")
        script_src = "script-src 'self'" + (f" 'nonce-{nonce}'" if nonce else "")
        resp.headers["Content-Security-Policy"] = (
            "default-src 'self'; " + script_src + "; "
            "script-src-attr 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; "
            "connect-src 'self'; frame-ancestors 'self'; base-uri 'self'; "
            "object-src 'none'")
        if request.url.startswith("https://"):
            resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    except Exception:
        pass
    return resp

import time,io,datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

_OTP_TTL=600
_OTP_MAX_TRIES=5
_OTP_MAX_REQUESTS=3
_OTP_WINDOW=600
_EMAIL_RE=re.compile(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')

# ---------------------------------------------------------------------------
# Real-time analysis progress tracking (polled by the browser)
# ---------------------------------------------------------------------------
_PROGRESS_STORE={}
_PROGRESS_TTL=900   # 15 minutes; stale entries are garbage-collected
_TOTAL_MODULES=22

def _progress_gc():
    """Drop progress entries older than the TTL (bounded memory)."""
    now=time.time()
    stale=[k for k,v in _PROGRESS_STORE.items() if now-v.get('started_at',0)>_PROGRESS_TTL]
    for k in stale:
        _PROGRESS_STORE.pop(k,None)

def _make_progress_recorder(analysis_id):
    """Return a progress_callback wired to the shared progress store."""
    _progress_gc()
    _PROGRESS_STORE[analysis_id]={
        "analysis_id": analysis_id,
        "phase": "Starting",
        "phase_label": "Preparing analysis engine...",
        "current_module": None,
        "current_module_name": "",
        "module_status": {},      # M01..M22 -> running/completed/error
        "completed_modules": [],
        "errors": [],
        "phases_done": [],
        "percent": 0,
        "done": False,
        "started_at": time.time(),
        "updated_at": time.time(),
    }

    def _rec(step, name, status):
        rec=_PROGRESS_STORE.get(analysis_id)
        if rec is None:
            return
        now=time.time()
        rec["updated_at"]=now
        if step in ("SETUP","FETCH"):
            rec["phase"]=name
            rec["phase_label"]=name
            if status=="running":
                rec["phase_status"]="running"
            elif status=="completed":
                rec["phase_status"]="completed"
                if name not in rec["phases_done"]:
                    rec["phases_done"].append(name)
        elif step.startswith("M"):
            if status=="running":
                rec["current_module"]=step
                rec["current_module_name"]=name
                rec["module_status"][step]="running"
            elif status=="completed":
                rec["module_status"][step]="completed"
                if step not in rec["completed_modules"]:
                    rec["completed_modules"].append(step)
                if rec.get("current_module")==step:
                    rec["current_module"]=None
                    rec["current_module_name"]=""
            elif str(status).startswith("error"):
                rec["module_status"][step]="error"
                rec["errors"].append(f"{step} ({name}): {status}")
                if rec.get("current_module")==step:
                    rec["current_module"]=None
                    rec["current_module_name"]=""
        completed=len(rec.get("completed_modules",[]))
        base=round(completed/_TOTAL_MODULES*100)
        rec["percent"]=min(100, base)
        rec["done"]=rec.get("done",False) or completed>=_TOTAL_MODULES
        if rec["done"]:
            rec["percent"]=100
            rec["current_module"]=None
            rec["current_module_name"]=""
            rec["phase"]="Complete"
            rec["phase_label"]="All 22 modules completed"
        try:
            from intent_entity_platform.utils import persistence as _pstp
            _pstp.progress_put(analysis_id, rec)
        except Exception:
            pass
    return _rec

def _mark_progress_done(analysis_id, errors=None):
    rec=_PROGRESS_STORE.get(analysis_id)
    if not rec:
        return
    rec["done"]=True
    rec["percent"]=100
    rec["current_module"]=None
    rec["current_module_name"]=""
    rec["phase"]="Complete"
    rec["phase_label"]="All 22 modules completed"
    if errors:
        rec["errors"]=list(errors)
    rec["updated_at"]=time.time()
    try:
        from intent_entity_platform.utils import persistence as _pstq
        _pstq.progress_put(analysis_id, rec)
    except Exception:
        pass

@app.after_request
def add_cors_headers(response):
    metrics.inc("http_requests_total", {"endpoint": request.endpoint or "unknown",
                                         "status": str(response.status_code)})
    token = getattr(g, "obs_token", None)
    if token is not None:
        reset_context(token)
    origin = request.headers.get("Origin", "")
    if origin and (origin in CORS_ORIGINS or "*" in CORS_ORIGINS):
        response.headers['Access-Control-Allow-Origin'] = origin
        response.headers['Vary'] = 'Origin'
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Accept, X-API-Key'
        response.headers['Access-Control-Max-Age'] = '3600'
    try:
        return _apply_security_headers(response)
    except Exception:
        return response

@app.before_request
def handle_preflight():
    if request.method == 'OPTIONS':
        response = app.make_default_options_response()
        return response


PUBLIC_PATHS = frozenset({'/', '/api/health', '/api/auth/status', '/api/docs',
                          '/api/serp_status', '/api/serp_status/'})


@app.before_request
def enforce_workspace_auth():
    path = request.path
    g.obs_token = bind_context(request_id=secrets.token_hex(8), path=path,
                               workspace='default')
    if path in PUBLIC_PATHS or path.startswith('/api/share/'):
        return None
    workspace, ok, err = resolve_workspace()
    if not ok:
        try:
            _pst.audit_add('unknown', 'auth_denied', err)
        except Exception:
            pass
        return jsonify({'error': err}), 401
    request.environ['workspace'] = workspace
    if workspace != 'default':
        allowed, msg = workspace_rate_limit(
            workspace, request.endpoint or 'api', 1000, 3600)
        if not allowed:
            return jsonify({'error': msg}), 429
    return None

def web_search(query,num=5):
    """Real SERP retrieval (DuckDuckGo HTML). Returns list of result dicts."""
    res=_real_web_search(query,num)
    return res.get("results",[])

@api_bp.route('/')
def index():
    g.csp_nonce = secrets.token_urlsafe(18)
    html = INDEX_HTML.replace('__CITE_NONCE__', g.csp_nonce)
    html = html.replace('__CITE_NAME__', PRODUCT_NAME).replace('__CITE_LONG_NAME__', PRODUCT_LONG_NAME)
    return Response(html, mimetype='text/html',
                    headers={'Cache-Control': 'no-store'})

@api_bp.route('/api/progress/<analysis_id>',methods=['GET','OPTIONS'])
def api_progress(analysis_id):
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    rec=_PROGRESS_STORE.get(analysis_id)
    if not rec:
        try:
            from intent_entity_platform.utils import persistence as _pstg
            rec = _pstg.progress_get(analysis_id)
        except Exception:
            rec = None
    if not rec:
        return jsonify({'ok':False,'error':'Unknown or expired analysis session. Please run a new analysis.'}),404
    # Return a copy so callers can't mutate the live store
    return jsonify({
        'ok':True,
        'analysis_id':analysis_id,
        'phase':rec.get('phase',''),
        'phase_label':rec.get('phase_label',''),
        'current_module':rec.get('current_module'),
        'current_module_name':rec.get('current_module_name',''),
        'module_status':dict(rec.get('module_status',{})),
        'completed_modules':list(rec.get('completed_modules',[])),
        'errors':list(rec.get('errors',[])),
        'percent':rec.get('percent',0),
        'done':rec.get('done',False),
        'started_at':rec.get('started_at'),
        'updated_at':rec.get('updated_at'),
    })

def _build_framework(data):
    """Build a validated InputFramework from a request payload."""
    fw=InputFramework()
    fw.seed=SeedKeywordInput(
        seed_phrase=str(data.get('seed',''))[:200],
        primary_entity=str(data.get('entity',''))[:200],
        target_locale=str(data.get('locale','en-US'))[:12],
        target_device=str(data.get('device','desktop'))[:12],
        secondary_keywords=[k.strip()[:80] for k in str(data.get('secondary',''))[:1000].split(',') if k.strip()][:20],
    )
    fw.brand=BrandConstraints(
        brand_name=str(data.get('brand','Default'))[:120],
        voice_profile=data.get('voice','authoritative'),
        do_not_say_terms=[t.strip()[:80] for t in str(data.get('blacklist',''))[:1000].split(',') if t.strip()][:30],
    )
    fw.audience=AudienceProfile(
        funnel_stage=data.get('funnel','middle'),
        knowledge_floor=data.get('knowledge','intermediate'),
    )
    fw.technical=TechnicalCredentials(render_mode='ssr',js_framework='',cdn_provider='')
    fw.seed.brand_website=str(data.get('website',''))[:2048]
    if fw.seed.brand_website:
        allowed, reason = is_url_allowed(fw.seed.brand_website)
        if not allowed:
            return None, f"Brand website blocked: {reason}"
    sme=str(data.get('sme',''))[:8000]
    if sme:
        for n in sme.split('|')[:10]:
            n=n.strip()[:2000]
            if n: fw.first_party.sme_assets.append(SMEAsset(content=n,expert_name="SME",expert_title="Expert"))
    errs=fw.validate_all()
    if errs:
        return None, errs
    return fw, None


@api_bp.route('/api/analyze',methods=['POST','OPTIONS'])
def api_analyze():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    ok_rl, msg_rl = check_rate_limit(_client_ip(), "analyze", 20, 3600)
    if not ok_rl:
        return jsonify({"error": msg_rl}), 429
    try:
        data=request.get_json(silent=True)
        valid, vmsg = validate_json_dict(data)
        if not valid:
            return jsonify({"error": vmsg}),400
        analysis_id=str(data.get('analysis_id') or ('an_%06d' % secrets.randbelow(10**6)))
        progress=_make_progress_recorder(analysis_id)
        fw, err = _build_framework(data)
        if err:
            return jsonify({"error": err}), 400
        engine=PlatformEngine()
        results=engine.run_analysis(fw, progress_callback=progress)
        _mark_progress_done(analysis_id, results.get('errors',{}))
        results['analysis_id']=analysis_id
        results['server_version']=APP_VERSION
        try:
            from intent_entity_platform.utils import persistence as _psth
            _key = str(data.get('entity') or data.get('seed') or '')[:240].lower() or 'manual'
            _psth.history_add("tracker_snapshot", _key, {
                "analysis_id": analysis_id,
                "modules": len((results.get('module_results') or {})),
                "errors": len((results.get('errors') or {}))})
        except Exception:
            pass
        return jsonify(results)
    except Exception as e:
        if 'analysis_id' in locals():
            _mark_progress_done(analysis_id, {'server':str(e)[:300]})
        return _safe_error("Analysis failed", e, 500)

@api_bp.route('/api/analyze-url',methods=['POST','OPTIONS'])
def api_analyze_url():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    ok_rl, msg_rl = check_rate_limit(_client_ip(), "analyze-url", 20, 3600)
    if not ok_rl:
        return jsonify({"error": msg_rl}), 429
    try:
        data=request.get_json(silent=True)
        valid, vmsg = validate_json_dict(data)
        if not valid:
            return jsonify({"error": vmsg}),400
        url=str(data.get('url',''))[:2048]
        brand=str(data.get('brand',''))[:120]
        if not url: return jsonify({"error":"URL is required"}),400
        allowed, reason = is_url_allowed(url)
        if not allowed:
            return jsonify({"error": f"URL blocked by SSRF guard: {reason}"}),400
        analysis_id=str(data.get('analysis_id') or ('url_%06d' % secrets.randbelow(10**6)))
        progress=_make_progress_recorder(analysis_id)
        # Deduplicated parser: single shared extractor (web_data.extract_page).
        fetched = safe_fetch(url, timeout=15, max_bytes=2000000)
        if not fetched.get("ok"):
            return jsonify({"error": f"Failed to fetch URL: {fetched.get('error','unknown')}"}),400
        html_content = fetched.get("html", "")
        meta = _extract_page_shared(html_content, url)
        page_text = meta.get("page_text", "") or ""
        if len(page_text)<100:
            page_text=page_text+' (Minimal content extracted from URL. Analysis based on available text.)'
        seed_words=(meta.get("title","") or "").split()[:5] if meta.get("title") else page_text.split()[:5]
        seed_phrase=' '.join(seed_words)[:200]
        entity=(meta.get("h1") or "") if meta.get("h1") else (meta.get("title") or 'the content')
        fw=InputFramework()
        fw.seed=SeedKeywordInput(
            seed_phrase=seed_phrase,
            primary_entity=str(entity)[:200],
            target_locale=data.get('locale','en-US'),
            target_device=data.get('device','desktop'),
            secondary_keywords=[],
        )
        fw.seed.brand_website=url
        fw.brand=BrandConstraints(
            brand_name=brand or 'Unknown Brand',
            voice_profile='authoritative',
            do_not_say_terms=[],
        )
        fw.audience=AudienceProfile(funnel_stage='middle',knowledge_floor='intermediate')
        fw.technical=TechnicalCredentials(render_mode='ssr',js_framework='',cdn_provider='')
        engine=PlatformEngine()
        fw._url_mode=True
        _links = meta.get("links", []) or []
        _link_strs = []
        for l in _links[:30]:
            if isinstance(l, dict):
                _link_strs.append((l.get("href") or "")[:200])
            elif isinstance(l, str):
                _link_strs.append(l[:200])
        fw._url_data={
            'url': url,
            'title': str(meta.get("title",""))[:300],
            'meta_description': str(meta.get("meta_description",""))[:500],
            'meta_keywords': str(meta.get("meta_keywords",""))[:300],
            'h1': str(meta.get("h1",""))[:300],
            'h2s': [str(x)[:200] for x in (meta.get("h2s") or [])[:20]],
            'word_count': meta.get("word_count", 0),
            'link_count': meta.get("link_count", 0),
            'image_count': meta.get("image_count", 0),
            'images': meta.get("images", [])[:20],
            'links': [x for x in _link_strs if x],
            'has_schema': bool(meta.get("has_schema")),
            'page_text': page_text[:5000],
            'raw_html': html_content[:200000],
            'fetched_status': fetched.get("status", 200),
            'fetched_final_url': (fetched.get("final_url") or url)[:500],
        }
        results=engine.run_analysis(fw, progress_callback=progress)
        _mark_progress_done(analysis_id, results.get('errors',{}))
        results['_url_mode']=True
        results['_url_data']=fw._url_data
        results['analysis_id']=analysis_id
        results['server_version']=APP_VERSION
        return jsonify(results)
    except Exception as e:
        if 'analysis_id' in locals():
            _mark_progress_done(analysis_id, {'server':str(e)[:300]})
        return _safe_error("URL analysis failed", e, 500)
@api_bp.route('/api/send_otp',methods=['POST','OPTIONS'])
def api_send_otp():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    ok_rl, msg_rl = check_rate_limit(_client_ip(), "send_otp", 5, 3600)
    if not ok_rl:
        return jsonify({"error": msg_rl}), 429
    data=request.get_json(silent=True) or {}
    email=str(data.get('email') or '').strip().lower()
    if not _EMAIL_RE.match(email):
        return jsonify({'error':'Please enter a valid email address.'}),400
    otp='%06d' % secrets.randbelow(10**6)
    stored = _pst.otp_request(email, otp, ttl=_OTP_TTL,
                              max_requests=_OTP_MAX_REQUESTS, window=_OTP_WINDOW)
    if not stored.get('ok'):
        return jsonify({'error': stored.get('error', 'Too many OTP requests.')}), 429
    html=("<div style='font-family:Arial,sans-serif;padding:24px;background:#f5f7ff;border-radius:12px'>"
           f"<h2 style='color:#1e1b4b'>{PRODUCT_NAME} Intelligence Platform</h2>"
          "<p>Your one-time password (OTP) is:</p>"
          "<div style='font-size:30px;font-weight:bold;letter-spacing:6px;color:#5b21b6'>%s</div>"
          "<p>This code is valid for 10 minutes and can be used only once.</p>"
          "<p style='color:#6b7280;font-size:12px'>If you did not request this, please ignore this email.</p></div>")%otp
    try:
        _send_email(email,f'{PRODUCT_NAME} - Your OTP Code',html)
    except Exception as e:
        _pst.otp_clear(email)
        return _safe_error("Could not send the OTP email", e, 500)
    return jsonify({'ok':True,'message':'OTP sent to %s'%email})

@api_bp.route('/api/verify_and_send_report',methods=['POST','OPTIONS'])
def api_verify_and_send_report():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    data=request.get_json(silent=True) or {}
    email=str(data.get('email') or '').strip().lower()
    otp=str(data.get('otp') or '').strip()
    rec=_pst.otp_get(email)
    if not rec:
        return jsonify({'error':'No active OTP for this email. Please request a new OTP first.'}),400
    if time.time()>rec['exp']:
        _pst.otp_clear(email)
        return jsonify({'error':'OTP has expired. Please request a new one.'}),400
    if rec['tries']>=_OTP_MAX_TRIES:
        _pst.otp_clear(email)
        return jsonify({'error':'Too many incorrect attempts. Please request a new OTP.'}),400
    if rec['otp']!=otp:
        _pst.otp_consume_try(email)
        left=max(0,_OTP_MAX_TRIES-rec['tries']-1)
        return jsonify({'error':'Incorrect OTP. %d attempt(s) remaining.'%left}),400
    _pst.otp_clear(email)
    results=data.get('report') or {}
    if isinstance(results, dict) and len(json.dumps(results, default=str)) > 5_000_000:
        return jsonify({"error": "Report payload too large (max ~5MB)"}), 413
    try:
        pdf=build_report_pdf(results)
    except Exception as e:
        return _safe_error("Could not generate the PDF report", e, 500)
    ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    fname='content_intelligence_report_%s.pdf'%ts
    html=("<div style='font-family:Arial,sans-serif;padding:24px;background:#f5f7ff;border-radius:12px'>"
          "<h2 style='color:#1e1b4b'>Your Content Intelligence Report</h2>"
          "<p>Please find attached the full 22-module analysis report (PDF) you requested.</p>"
          "<p style='color:#6b7280;font-size:12px'>Generated by the Intent, Entity &amp; Semantic Intelligence Platform.</p></div>")
    try:
        _send_email(email,'Your Content Intelligence Report - %s'%ts,html,fname,pdf)
    except Exception as e:
        return _safe_error("Could not email the report", e, 500)
    return jsonify({'ok':True,'message':'Report sent to %s'%email})

@api_bp.route('/api/download_pdf',methods=['POST','OPTIONS'])
def api_download_pdf():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    ok_rl, msg_rl = check_rate_limit(_client_ip(), "download_pdf", 10, 3600)
    if not ok_rl:
        return jsonify({"error": msg_rl}), 429
    data=request.get_json(silent=True) or {}
    results=data.get('report') or {}
    if isinstance(results, dict) and len(json.dumps(results, default=str)) > 5_000_000:
        return jsonify({"error": "Report payload too large (max ~5MB)"}), 413
    slim = bool(data.get('narrative_only') or request.args.get('narrative_only') == '1')
    try:
        pdf=build_report_pdf(results, narrative_only=slim)
    except Exception as e:
        return _safe_error("Could not generate the PDF report", e, 500)
    ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    fname='content_intelligence_report_%s.pdf'%ts
    return Response(pdf,mimetype='application/pdf',headers={'Content-Disposition':'attachment; filename=%s'%fname})

# ---------------------------------------------------------------------------
# Enterprise P0/P1 APIs: content score, brief, GSC quick wins, share links
# ---------------------------------------------------------------------------
_REPORT_STORE = {}
_REPORT_LOCK = threading.Lock()

@api_bp.route('/api/score', methods=['POST', 'OPTIONS'])
def api_score():
    """Dual SEO+GEO content score (heuristic TF-IDF; no ML deps)."""
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    ok_rl, msg_rl = check_rate_limit(_client_ip(), "score", 60, 3600)
    if not ok_rl:
        return jsonify({"error": msg_rl}), 429
    data = request.get_json(silent=True) or {}
    draft = str(data.get("draft", ""))[:100000]
    competitors = data.get("competitor_texts", []) or []
    competitors = [str(c)[:50000] for c in competitors[:5]]
    terms = [str(t)[:80] for t in (data.get("must_include_terms", []) or [])[:60]]
    targets = data.get("targets", {}) or {}
    if not draft.strip():
        return jsonify({"error": "draft text is required"}), 400
    try:
        return jsonify(score_content(draft, competitors, terms, targets))
    except Exception as e:
        return _safe_error("Scoring failed", e, 500)

@api_bp.route('/api/brief', methods=['POST', 'OPTIONS'])
def api_brief():
    """SERP-driven brief generator from a prior analysis result."""
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    ok_rl, msg_rl = check_rate_limit(_client_ip(), "brief", 60, 3600)
    if not ok_rl:
        return jsonify({"error": msg_rl}), 429
    data = request.get_json(silent=True) or {}
    seed = str(data.get("seed", ""))[:200]
    entity = str(data.get("entity", ""))[:200]
    mr = data.get("module_results", {}) or {}
    comp = data.get("competitive_intelligence", {}) or {}
    serp_results = comp.get("raw_serp_results", []) or (mr.get("M01", {}) or {}).get("serp_results", [])
    try:
        brief = generate_brief(seed, entity, serp_results,
                               comp.get("content_headings", {}),
                               comp.get("content_gaps", {}),
                               comp.get("competitor_entities", {}),
                               comp.get("serp_features", {}),
                               int(data.get("word_target", 0) or 0))
        return jsonify(brief)
    except Exception as e:
        return _safe_error("Brief generation failed", e, 500)

@api_bp.route('/api/gsc_quick_wins', methods=['POST', 'OPTIONS'])
def api_gsc_quick_wins():
    """CSV-upload fallback for GSC Performance data -> striking distance/decay/cannibalization."""
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    ok_rl, msg_rl = check_rate_limit(_client_ip(), "gsc", 30, 3600)
    if not ok_rl:
        return jsonify({"error": msg_rl}), 429
    try:
        csv_text = ""
        if "file" in request.files:
            csv_text = request.files["file"].read(5_000_000).decode("utf-8", errors="ignore")
        else:
            data = request.get_json(silent=True) or {}
            csv_text = str(data.get("csv", ""))[:5_000_000]
        if not csv_text.strip():
            return jsonify({"error": "Upload a GSC Performance CSV (query,page,clicks,impressions,ctr,position)"}), 400
        rows = parse_gsc_csv(csv_text)
        if not rows:
            return jsonify({"error": "No parseable rows. Expected header: query,page,clicks,impressions,ctr,position"}), 400
        return jsonify(quick_wins(rows))
    except Exception as e:
        return _safe_error("GSC analysis failed", e, 500)

@api_bp.route('/api/share', methods=['POST', 'OPTIONS'])
def api_share():
    """Versioned share-link store (replaces OTP-email delivery for enterprise sharing)."""
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    data = request.get_json(silent=True) or {}
    report = data.get("report") or {}
    if not isinstance(report, dict) or not report:
        return jsonify({"error": "report payload required"}), 400
    sid = secrets.token_urlsafe(12)
    with _REPORT_LOCK:
        _REPORT_STORE[sid] = {"report": report, "created": time.time(),
                              "label": str(data.get("label", ""))[:120]}
        if len(_REPORT_STORE) > 200:
            oldest = sorted(_REPORT_STORE.items(), key=lambda kv: kv[1]["created"])[:50]
            for k, _ in oldest:
                _REPORT_STORE.pop(k, None)
    try:
        from intent_entity_platform.utils import persistence as _pst2
        _pst2.share_put(sid, report, str(data.get("label", ""))[:120])
    except Exception:
        pass
    return jsonify({"ok": True, "share_id": sid, "share_url": f"/api/share/{sid}"})

@api_bp.route('/api/share/<sid>', methods=['GET'])
def api_share_get(sid):
    rec = _REPORT_STORE.get(str(sid)[:32])
    if not rec:
        try:
            from intent_entity_platform.utils import persistence as _pst3
            srec = _pst3.share_get(str(sid)[:32])
            if srec:
                return jsonify({"ok": True, "label": srec.get("label", ""),
                                "report": srec.get("report")})
        except Exception:
            pass
        return jsonify({"error": "Unknown or expired share link"}), 404
    return jsonify({"ok": True, "label": rec.get("label", ""), "report": rec.get("report")})

@api_bp.route('/api/health', methods=['GET'])
def api_health():
    import intent_entity_platform as _pkg
    return jsonify({"ok": True, "version": APP_VERSION, "debug": APP_DEBUG,
                    "serp_provider": os.environ.get("SERP_PROVIDER", "ddg_fallback"),
                    "modules": 22,
                    "time": datetime.datetime.now().isoformat()})

# ---------------------------------------------------------------------------
# v3.0.0-enterprise routes: persistence-backed shares, slim PDF/JSON, P0/P1 APIs
# In-memory _OTP/_PROGRESS/_REPORT stores kept for backward compat; every
# write is mirrored to SQLite (utils.persistence) so multi-worker prod works.
# ---------------------------------------------------------------------------
try:
    from intent_entity_platform.utils import persistence as _pst
    from intent_entity_platform.utils import auth as _auth
    from intent_entity_platform.utils.ai_crawler_audit import audit_ai_crawlers
    from intent_entity_platform.utils.pagespeed import full_vitals
    from intent_entity_platform.utils.gsc_oauth import oauth_status as _gsc_status
    from intent_entity_platform.utils.extractability import validate_extractability
    from intent_entity_platform.utils.offsite_authority import authority_graph
    from intent_entity_platform.utils.multimodal_video import audit_multimodal
    from intent_entity_platform.utils.action_center import (
        build_tasks as _build_tasks, to_csv as _tasks_csv,
        to_issue_tracker as _tasks_tracker, ga4_attribution_stub as _ga4)
    from intent_entity_platform.modules.module_22_llm_citation import LLMCitationTester
    _ENT_OK = True
except Exception as _ent_e:
    _ENT_OK = False
    _ENT_ERR = str(_ent_e)[:200]

def _ent_guard():
    if not _ENT_OK:
        return jsonify({"error": "Enterprise extensions failed to load"}), 500
    return None

@api_bp.route('/api/download_json', methods=['POST', 'OPTIONS'])
def api_download_json():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    data = request.get_json(silent=True) or {}
    report = data.get('report') or {}
    if not isinstance(report, dict) or not report:
        return jsonify({"error": "report payload required"}), 400
    slim = dict(report)
    ud = slim.get('_url_data')
    if isinstance(ud, dict):
        slim['_url_data'] = {k: v for k, v in ud.items() if k not in ('raw_html', 'page_text')}
    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    return Response(json.dumps(slim, ensure_ascii=False, indent=1, default=str),
                    mimetype='application/json',
                    headers={'Content-Disposition': 'attachment; filename=content_report_%s.json' % ts})

@api_bp.route('/api/gsc_oauth_status', methods=['GET'])
def api_gsc_oauth_status():
    err = _ent_guard()
    if err: return err
    return jsonify({"ok": True, **_gsc_status()})

@api_bp.route('/api/pagespeed', methods=['POST', 'OPTIONS'])
def api_pagespeed():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    err = _ent_guard()
    if err: return err
    ok_rl, msg_rl = check_rate_limit(_client_ip(), "pagespeed", 30, 3600)
    if not ok_rl:
        return jsonify({"error": msg_rl}), 429
    data = request.get_json(silent=True) or {}
    url = str(data.get('url', ''))[:2048]
    if not url:
        return jsonify({"error": "url required"}), 400
    allowed, reason = is_url_allowed(url)
    if not allowed:
        return jsonify({"error": "URL blocked by SSRF policy: %s" % reason}), 400
    try:
        return jsonify({"ok": True, **full_vitals(url, str(data.get('strategy', 'mobile'))[:10])})
    except Exception as e:
        return _safe_error("PageSpeed lookup failed", e, 500)

@api_bp.route('/api/ai_crawl_audit', methods=['POST', 'OPTIONS'])
def api_ai_crawl_audit():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    err = _ent_guard()
    if err: return err
    data = request.get_json(silent=True) or {}
    try:
        return jsonify({"ok": True, **audit_ai_crawlers(
            str(data.get('url', ''))[:2048],
            str(data.get('robots_text', ''))[:100000],
            str(data.get('html', ''))[:500000])})
    except Exception as e:
        return _safe_error("AI-crawler audit failed", e, 500)

@api_bp.route('/api/extractability', methods=['POST', 'OPTIONS'])
def api_extractability():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    err = _ent_guard()
    if err: return err
    data = request.get_json(silent=True) or {}
    try:
        return jsonify({"ok": True, **validate_extractability(
            str(data.get('page_text', ''))[:200000],
            str(data.get('h1', ''))[:300],
            [str(h)[:300] for h in (data.get('h2s') or [])][:40],
            str(data.get('html', ''))[:500000],
            [str(s)[:60] for s in (data.get('schema_types') or [])][:20])})
    except Exception as e:
        return _safe_error("Extractability scoring failed", e, 500)

@api_bp.route('/api/offsite_authority', methods=['POST', 'OPTIONS'])
def api_offsite_authority():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    err = _ent_guard()
    if err: return err
    ok_rl, msg_rl = check_rate_limit(_client_ip(), "offsite", 30, 3600)
    if not ok_rl:
        return jsonify({"error": msg_rl}), 429
    data = request.get_json(silent=True) or {}
    try:
        return jsonify({"ok": True, **authority_graph(
            str(data.get('entity', ''))[:200],
            str(data.get('seed', ''))[:200],
            str(data.get('brand', ''))[:200])})
    except Exception as e:
        return _safe_error("Off-site authority scan failed", e, 500)

@api_bp.route('/api/multimodal_audit', methods=['POST', 'OPTIONS'])
def api_multimodal_audit():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    err = _ent_guard()
    if err: return err
    data = request.get_json(silent=True) or {}
    try:
        return jsonify({"ok": True, **audit_multimodal(
            str(data.get('html', ''))[:500000],
            str(data.get('page_text', ''))[:200000],
            int(data.get('image_count', 0) or 0),
            str(data.get('url', ''))[:2048])})
    except Exception as e:
        return _safe_error("Multimodal audit failed", e, 500)

@api_bp.route('/api/llm_test', methods=['POST', 'OPTIONS'])
def api_llm_test():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    err = _ent_guard()
    if err: return err
    ok_rl, msg_rl = check_rate_limit(_client_ip(), "llm_test", 10, 3600)
    if not ok_rl:
        return jsonify({"error": msg_rl}), 429
    data = request.get_json(silent=True) or {}
    entity = str(data.get('entity') or data.get('primary_entity') or '')[:200]
    if not entity and not str(data.get('seed', '')):
        return jsonify({"error": "entity (or seed) required"}), 400
    try:
        t = LLMCitationTester()
        out = t.analyze({"primary_entity": entity,
                          "seed_phrase": str(data.get('seed', ''))[:200],
                          "brand": str(data.get('brand', ''))[:200],
                          "funnel_stage": str(data.get('funnel', ''))[:40],
                          "knowledge_floor": str(data.get('knowledge', ''))[:40],
                          "m22_prompts": int(data.get('prompts', 10) or 10)})
        return jsonify({"ok": True, **out})
    except Exception as e:
        return _safe_error("LLM citation test failed", e, 500)

@api_bp.route('/api/llm_history', methods=['GET'])
def api_llm_history():
    err = _ent_guard()
    if err: return err
    key = str(request.args.get('key', ''))[:240].lower()
    if not key:
        return jsonify({"error": "key (entity) required"}), 400
    rows = _pst.history_list("m22", key, int(request.args.get('limit', 90) or 90))
    sov = [r.get('share_of_voice_pct') for r in rows if isinstance(r.get('share_of_voice_pct'), (int, float))]
    return jsonify({"ok": True, "key": key, "runs": len(rows), "history": rows,
                    "sov_trend": sov,
                    "sov_delta": round(sov[-1] - sov[0], 1) if len(sov) >= 2 else 0.0,
                    "method_note": "SQLite-persisted M22 runs (live vs honest_mock labeled per run)."})

@api_bp.route('/api/tracker_history', methods=['GET'])
def api_tracker_history():
    err = _ent_guard()
    if err: return err
    key = str(request.args.get('key', ''))[:240].lower()
    if not key:
        return jsonify({"error": "key (entity) required"}), 400
    rows = _pst.history_list("tracker_snapshot", key, int(request.args.get('limit', 90) or 90))
    return jsonify({"ok": True, "key": key, "snapshots": len(rows), "history": rows})

@api_bp.route('/api/tracker_record', methods=['POST', 'OPTIONS'])
def api_tracker_record():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    err = _ent_guard()
    if err: return err
    data = request.get_json(silent=True) or {}
    key = str(data.get('entity') or data.get('key') or '')[:240].lower()
    if not key:
        return jsonify({"error": "entity required"}), 400
    rid = _pst.history_add("tracker_snapshot", key, {
        "entity": data.get('entity'), "snapshot": data.get('snapshot', {}),
        "source": "api_tracker_record"})
    return jsonify({"ok": True, "id": rid})

@api_bp.route('/api/action_center', methods=['POST', 'OPTIONS'])
def api_action_center():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    err = _ent_guard()
    if err: return err
    data = request.get_json(silent=True) or {}
    mr = data.get('module_results') or (data.get('report') or {}).get('module_results') or {}
    if not isinstance(mr, dict) or not mr:
        return jsonify({"error": "module_results (or report.module_results) required"}), 400
    fmt = str(data.get('format', 'json'))[:10].lower()
    tasks = _build_tasks(mr, int(data.get('max_tasks', 40) or 40))
    if fmt == 'csv':
        return Response(_tasks_csv(tasks), mimetype='text/csv',
                        headers={'Content-Disposition': 'attachment; filename=action_center.csv'})
    if fmt in ('jira', 'linear'):
        return jsonify({"ok": True, "system": fmt, "count": len(tasks),
                        "issues": _tasks_tracker(tasks, fmt), "ga4": _ga4()})
    return jsonify({"ok": True, "count": len(tasks), "tasks": tasks, "ga4": _ga4()})

@api_bp.route('/api/auth/status', methods=['GET'])
def api_auth_status():
    err = _ent_guard()
    if err: return err
    return jsonify({"ok": True, **_auth.auth_status()})

@api_bp.route('/api/serp_status', methods=['GET'])
def api_serp_status():
    provider = os.environ.get("SERP_PROVIDER", "ddg_fallback")
    has_serper = bool(os.environ.get("SERPER_API_KEY"))
    has_dfd = bool(os.environ.get("DATAFORSEO_LOGIN") and os.environ.get("DATAFORSEO_PASSWORD"))
    effective = provider
    if provider == "serper" and not has_serper:
        effective = "ddg_fallback (SERPER_API_KEY missing)"
    if provider == "dataforseo" and not has_dfd:
        effective = "ddg_fallback (DATAFORSEO creds missing)"
    return jsonify({"ok": True, "configured": provider, "effective": effective,
                    "serper_key": "SET" if has_serper else "MISSING",
                    "dataforseo": "SET" if has_dfd else "MISSING",
                    "cost_guard": "$ per 1k queries is provider-billed; DDG fallback is free but brittle HTML scrape — Serper first-class when key set.",
                    "cache": "SQLite 30-day (serp_cache.sqlite3 + platform.sqlite3 history)"})

@_jobs.register('analysis')
def _run_analysis_job(payload):
    fw, err = _build_framework(payload or {})
    if err:
        return {"error": str(err)[:500]}
    analysis_id = str((payload or {}).get('analysis_id') or
                      ('job_%s' % secrets.token_hex(6)))
    results = PlatformEngine().run_analysis(fw)
    results['analysis_id'] = analysis_id
    results['server_version'] = APP_VERSION
    try:
        key = str((payload or {}).get('entity') or (payload or {}).get('seed') or '')[:240].lower() or 'manual'
        _pst.history_add('tracker_snapshot', key, {
            'analysis_id': analysis_id,
            'modules': len(results.get('module_results') or {}),
            'errors': len(results.get('errors') or {}),
            'async': True})
    except Exception:
        pass
    return {'analysis_id': analysis_id, 'results': results}


@api_bp.route('/api/analyze_async', methods=['POST', 'OPTIONS'])
def api_analyze_async():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    workspace = request.environ.get('workspace', 'default')
    allowed, msg = workspace_rate_limit(workspace, 'analyze_async', 20, 3600)
    if not allowed:
        return jsonify({'error': msg}), 429
    data = request.get_json(silent=True) or {}
    valid, vmsg = validate_json_dict(data)
    if not valid:
        return jsonify({'error': vmsg}), 400
    job_id = _jobs.enqueue('analysis', data, workspace=workspace)
    metrics.inc('async_jobs_enqueued_total')
    return jsonify({'ok': True, 'job_id': job_id,
                    'status_url': '/api/jobs/%s' % job_id,
                    'worker_hint': 'Run: python -m intent_entity_platform.jobs_worker'}), 202


@api_bp.route('/api/jobs/<job_id>', methods=['GET'])
def api_job_get(job_id):
    job = _jobs.get_job(str(job_id)[:64])
    if not job:
        return jsonify({'error': 'Unknown job'}), 404
    if job.get('workspace') != request.environ.get('workspace', 'default'):
        return jsonify({'error': 'Unknown job'}), 404
    return jsonify({'ok': True, 'job': job})


@api_bp.route('/api/jobs', methods=['GET'])
def api_jobs_list():
    return jsonify({'ok': True, 'jobs': _jobs.list_jobs(
        request.environ.get('workspace', 'default'),
        int(request.args.get('limit', 50) or 50))})


@api_bp.route('/api/metrics', methods=['GET'])
def api_metrics():
    return Response(prometheus_text(), mimetype='text/plain; version=0.0.4')


@api_bp.route('/api/research/status', methods=['GET'])
def api_research_status():
    return jsonify({'ok': True, 'max_age_days': 180,
                    **_research.verify_claims(180, head_check=False)})


@api_bp.route('/api/calibration/prediction', methods=['POST', 'OPTIONS'])
def api_calibration_prediction():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    data = request.get_json(silent=True) or {}
    try:
        pid = _record_prediction(str(data.get('module', ''))[:16],
                                 float(data.get('score')),
                                 str(data.get('analysis_id', ''))[:120],
                                 data.get('context') if isinstance(data.get('context'), dict) else {})
        return jsonify({'ok': True, 'prediction_id': pid})
    except Exception as e:
        return _safe_error('Could not record prediction', e, 400)


@api_bp.route('/api/calibration/outcome', methods=['POST', 'OPTIONS'])
def api_calibration_outcome():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    data = request.get_json(silent=True) or {}
    try:
        ok = _record_outcome(str(data.get('prediction_id', ''))[:64],
                             float(data.get('observed')),
                             str(data.get('metric', 'citation_rate'))[:80],
                             str(data.get('note', ''))[:1000])
        return jsonify({'ok': ok})
    except Exception as e:
        return _safe_error('Could not record outcome', e, 400)


@api_bp.route('/api/calibration/<module>', methods=['GET'])
def api_calibration_fit(module):
    model = _calibration_fit(str(module)[:16])
    score = request.args.get('score')
    if score is not None:
        try:
            model['adjustment'] = _apply_calibration(str(module)[:16], float(score))
        except (TypeError, ValueError):
            return jsonify({'error': 'score must be numeric'}), 400
    return jsonify({'ok': True, **model})


@api_bp.route('/api/docs', methods=['GET'])
def api_docs():
    try:
        spec = open(Path(__file__).parent / "openapi.yaml", encoding="utf-8").read()
    except Exception:
        spec = f"openapi: 3.0.3\ninfo:\n  title: {PRODUCT_NAME} API\n  version: {APP_VERSION}\n"
    routes = sorted([str(r) for r in app.url_map.iter_rules()])
    return jsonify({"ok": True, "version": APP_VERSION, "routes": routes,
                    "openapi_path": "openapi.yaml", "openapi": spec[:20000]})

@api_bp.route('/api/mcp', methods=['POST', 'OPTIONS'])
def api_mcp():
    if request.method == 'OPTIONS':
        return jsonify({'ok': True})
    err = _ent_guard()
    if err: return err
    data = request.get_json(silent=True) or {}
    method = str(data.get('method', '')) or str(data.get('jsonrpc_method', ''))
    if method in ('tools/list', 'list_tools', ''):
        return jsonify({"ok": True, "tools": [
            {"name": "analyze", "description": "Run 22-module analysis", "input": {"seed": "string", "entity": "string"}},
            {"name": "score", "description": "Dual SEO+GEO score", "input": {"draft": "string"}},
            {"name": "brief", "description": "SERP-driven brief", "input": {"seed": "string", "entity": "string"}},
            {"name": "llm_test", "description": "M22 citation test", "input": {"entity": "string"}},
            {"name": "ai_crawl_audit", "description": "llms.txt + AI-bot audit", "input": {"url": "string"}},
            {"name": "action_center", "description": "Tasks from results", "input": {"module_results": "object"}},
        ]})
    if method == 'tools/call':
        name = str((data.get('params') or {}).get('name') or data.get('tool') or '')
        args = (data.get('params') or {}).get('arguments') or data.get('args') or {}
        if name == 'ai_crawl_audit':
            return jsonify({"ok": True, "result": audit_ai_crawlers(str(args.get('url', '')))})
        if name == 'llm_test':
            t = LLMCitationTester()
            return jsonify({"ok": True, "result": t.analyze(
                {"primary_entity": str(args.get('entity', ''))})})
        return jsonify({"error": "Unknown tool: %s" % name[:80]}), 400
    return jsonify({"error": "Unsupported MCP method. Use tools/list or tools/call."}), 400

app.register_blueprint(api_bp)

if __name__=='__main__':
    print("\n"+"="*60)
    print(f"  {PRODUCT_LONG_NAME}")
    print("  Web Interface: http://localhost:5000")
    print("  DEPLOYMENT: localhost only. For LAN/prod use gunicorn/waitress + nginx")
    print("    reverse proxy (TLS, HSTS, rate-limit at edge). Never expose Flask dev")
    print("    server directly. Set APP_DEBUG=false (default) so 500s never leak traces.")
    print("    SERP_PROVIDER=serper|dataforseo|ddg_fallback (default ddg_fallback).")
    print("="*60+"\n")
    host=os.environ.get("HOST","127.0.0.1")
    port=int(os.environ.get("PORT","5000"))
    app.run(host=host,port=port,debug=False,threaded=True)
