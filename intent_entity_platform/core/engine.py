"""Main Engine - orchestrates all 22 CITE modules and generates the blueprint."""
import json
import time
import ssl
import traceback
from typing import Dict, Any, Optional
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from ..constants import (TOTAL_MODULES, INTELLIGENCE_CONTEXT_ID,
                         RESEARCH_FRESHNESS_DAYS, PRODUCT_NAME, APP_VERSION)
from .input_framework import InputFramework
from .output_pipeline import OutputPipeline
from .benchmarks import benchmark_for_score_key, score_level
from .playbooks import get_playbook
from ..utils import research as _research
from ..utils.observability import metrics, timer, bind_context, reset_context
from ..utils.web_data import (
    fetch_page, extract_page, web_search, search_wikidata,
    wayback_snapshots, fetch_headers, fetch_robots_txt, fetch_sitemap_url,
    verify_url, fetch_competitor_pages, analyze_competitor_content_depth,
    analyze_competitor_headings, extract_competitor_entities,
    analyze_competitor_links, get_serp_features_realtime,
    analyze_competitor_backlink_patterns, get_content_gaps_from_competitors,
    analyze_competitor_schema_usage, analyze_competitor_readability,
    research_live_statistics
)

from ..modules.module_01_serp_kg import SERPKnowledgeGraphParser
from ..modules.module_02_geo_aeo import GEOAEOSimulator
from ..modules.module_03_semantic_structure import SemanticStructureSchema
from ..modules.module_04_eeat_gap import EEATGapProfiler
from ..modules.module_05_internal_links import InternalLinkCannibalization
from ..modules.module_06_fluff_decoder import FluffClicheDecoder
from ..modules.module_07_citation_verifier import CitationSourceVerifier
from ..modules.module_08_multimodal_assets import MultimodalAssetBlueprint
from ..modules.module_09_geo_tracker import GEOTracker
from ..modules.module_10_csr_simulator import CSRSimulator
from ..modules.module_11_rag_tester import RAGTester
from ..modules.module_12_brand_compliance import BrandComplianceEngine
from ..modules.module_13_schema_generator import SchemaPayloadGenerator
from ..modules.module_14_intent_bounce import IntentBouncePredictor
from ..modules.module_15_content_decay import ContentDecayEngine
from ..modules.module_16_cdn_edge import CDNEdgePreviewer
from ..modules.module_17_ab_testing import ABTestingEngine
from ..modules.module_18_indexing_sentinel import IndexingLogSentinel
from ..modules.module_19_localization_sync import LocalizationSyncEngine as LocalizationSync
from ..modules.module_20_digital_pr import DigitalPREngine
from ..modules.module_21_dom_inspector import DOMInspector
from ..modules.module_22_llm_citation import LLMCitationTester


# ---------------------------------------------------------------------------
# ModuleResult contract (enterprise interface standard)
# Every module MUST return analyze(inputs: dict) -> ModuleResult where
# ModuleResult = {"module": str, "module_name": str, "status": str, ...}.
# Legacy positional signatures (sample_text, queries, ...) are adapted in
# run_analysis so M22+ only needs: register in self.modules + implement
# analyze(inputs). No engine if-chain edits required for the new shape.
# ---------------------------------------------------------------------------
ModuleResult = dict  # {"module","module_name","status","recommendations","implementation_steps",...}

HEURISTIC_MODULES = {
    "M02": "heuristic readiness estimate — regex/signal counting, no live retrieval ranking. Do not sell as citation-rank prediction.",
    "M10": "heuristic estimate — static HTML string-match, no headless render. Bot-visible % is approximate.",
    "M14": "heuristic estimate — weighted penalties, uncalibrated. Bounce scores are directional, not measured.",
    "M17": "heuristic estimate — power math is real (NormalDist), inputs are default assumptions (baseline/mde), not measured traffic.",
}

def _normalize_result(module_id: str, module_name: str, result: dict) -> dict:
    """Enforce ModuleResult contract + honest heuristic labels."""
    if not isinstance(result, dict):
        result = {"module": module_id, "module_name": module_name, "status": "error",
                  "error": f"Module returned non-dict: {type(result).__name__}"}
    result.setdefault("module", module_id)
    result.setdefault("module_name", module_name)
    if result.get("error"):
        result.setdefault("status", "error")
    else:
        result.setdefault("status", "ok")
    if module_id in HEURISTIC_MODULES and "method_note" not in result:
        result["method_note"] = HEURISTIC_MODULES[module_id]
        da = result.get("detailed_analysis")
        if isinstance(da, dict):
            da.setdefault("method_note", HEURISTIC_MODULES[module_id])
    return result


class PlatformEngine:
    """Main engine that orchestrates all 22 CITE analysis modules with live competitor data."""

    def __init__(self):
        self.modules = {
            "M01": {"name": "SERP & Knowledge Graph Parser", "class": SERPKnowledgeGraphParser},
            "M02": {"name": "GEO & AEO Simulator", "class": GEOAEOSimulator},
            "M03": {"name": "Semantic Structure & Schema", "class": SemanticStructureSchema},
            "M04": {"name": "E-E-A-T Gap Profiler", "class": EEATGapProfiler},
            "M05": {"name": "Internal Link & Cannibalization", "class": InternalLinkCannibalization},
            "M06": {"name": "Fluff & Cliche Decoder", "class": FluffClicheDecoder},
            "M07": {"name": "Citation & Source Verifier", "class": CitationSourceVerifier},
            "M08": {"name": "Multimodal Asset Blueprint", "class": MultimodalAssetBlueprint},
            "M09": {"name": "GEO Tracker", "class": GEOTracker},
            "M10": {"name": "CSR Simulator", "class": CSRSimulator},
            "M11": {"name": "RAG Tester", "class": RAGTester},
            "M12": {"name": "Brand Compliance Engine", "class": BrandComplianceEngine},
            "M13": {"name": "Schema Payload Generator", "class": SchemaPayloadGenerator},
            "M14": {"name": "Intent & Bounce Predictor", "class": IntentBouncePredictor},
            "M15": {"name": "Content Decay Engine", "class": ContentDecayEngine},
            "M16": {"name": "CDN Edge Previewer", "class": CDNEdgePreviewer},
            "M17": {"name": "A/B Testing Engine", "class": ABTestingEngine},
            "M18": {"name": "Indexing & Log Sentinel", "class": IndexingLogSentinel},
            "M19": {"name": "Localization Sync", "class": LocalizationSync},
            "M20": {"name": "Digital PR Engine", "class": DigitalPREngine},
            "M21": {"name": "DOM Inspector", "class": DOMInspector},
            "M22": {"name": "Live LLM Citation Tester", "class": LLMCitationTester},
        }
        self.output_pipeline = OutputPipeline()

    def run_analysis(self, framework: InputFramework, progress_callback=None) -> Dict[str, Any]:
        """Run the complete CITE pipeline with live competitor data."""
        ctx_token = bind_context(analysis_id=getattr(framework, "session_id", ""))
        metrics.inc("analysis_started_total")
        all_results = {}
        total_modules = len(self.modules)
        errors = {}
        analysis_start_time = datetime.now().isoformat()
        try:
            return self._run_analysis_impl(framework, progress_callback,
                                           all_results, total_modules, errors,
                                           analysis_start_time)
        finally:
            reset_context(ctx_token)

    def _run_analysis_impl(self, framework, progress_callback, all_results,
                           total_modules, errors, analysis_start_time):
        """Implementation split out so context cleanup is guaranteed."""

        _sme_assets = framework.first_party.sme_assets
        _first_asset_author_name = _sme_assets[0].expert_name if _sme_assets and _sme_assets[0].expert_name else ""
        _first_asset_author_title = _sme_assets[0].expert_title if _sme_assets and _sme_assets[0].expert_title else ""
        _first_asset_credentials = list(_sme_assets[0].expert_credentials) if _sme_assets else []

        inputs = {
            "seed_phrase": framework.seed.seed_phrase,
            "primary_entity": framework.seed.primary_entity,
            "brand_website": getattr(framework.seed, 'brand_website', ''),
            "locale": framework.seed.target_locale,
            "device": framework.seed.target_device,
            "secondary_keywords": framework.seed.secondary_keywords,
            "_url_data": getattr(framework, '_url_data', {}),
            "audience": {
                "funnel_stage": framework.audience.funnel_stage,
                "knowledge_floor": framework.audience.knowledge_floor,
                "technical_depth": framework.audience.technical_depth,
            },
            "brand": {
                "voice_profile": framework.brand.voice_profile,
                "regulated_words": framework.brand.regulated_words,
                "do_not_say_terms": framework.brand.do_not_say_terms,
                "anti_trope_blacklist": framework.brand.anti_trope_blacklist,
                "required_disclaimers": framework.brand.required_disclaimers,
                "trademark_rules": framework.brand.trademark_rules,
            },
            "sme_assets": [
                {"expert_name": a.expert_name, "expert_title": a.expert_title, "content": a.content, "verified": a.verified}
                for a in framework.first_party.sme_assets
            ],
            "proprietary_data": framework.first_party.proprietary_stats,
            "existing_pages": [],
            "competitor_content": [],
            "author": {
                "name": _first_asset_author_name,
                "title": _first_asset_author_title,
                "organization": framework.brand.brand_name,
                "social_profiles": list(framework.first_party.author_social_profiles.values()),
                "credentials": _first_asset_credentials,
                "expertise": [framework.seed.primary_entity]
            },
            "publisher": {
                "name": framework.brand.brand_name,
                "url": "",
                "logo_url": "",
                "social_profiles": []
            }
        }

        serp_data = {}
        geo_data = {}
        outline_data = {}
        url_data = self._load_url_data(inputs)
        sample_text = url_data.get("page_text", "")
        inputs["_url_data"] = url_data
        inputs["raw_html"] = url_data.get("raw_html", "")

        # ========================================================================
        # NEW: Fetch real competitor data for ALL modules
        # ========================================================================
        if progress_callback:
            progress_callback("SETUP", "Fetching Real-Time Competitor Data", "running")

        competitor_data = self._fetch_competitor_data(inputs, progress_callback)
        inputs["competitor_data"] = competitor_data
        inputs["real_serp_results"] = competitor_data.get("raw_serp_results", [])
        inputs["real_competitor_pages"] = competitor_data.get("competitor_pages", [])
        inputs["real_serp_features"] = competitor_data.get("serp_features", {})
        inputs["real_content_analysis"] = competitor_data.get("content_analysis", {})
        inputs["real_competitor_entities"] = competitor_data.get("competitor_entities", {})
        inputs["real_link_analysis"] = competitor_data.get("link_analysis", {})
        inputs["real_schema_analysis"] = competitor_data.get("schema_analysis", {})
        inputs["real_readability_analysis"] = competitor_data.get("readability_analysis", {})
        inputs["real_content_gaps"] = competitor_data.get("content_gaps", {})
        inputs["real_backlink_patterns"] = competitor_data.get("backlink_patterns", {})
        inputs["real_related_serp"] = competitor_data.get("related_serp_research", {})
        inputs["real_wikidata"] = competitor_data.get("wikidata_entity", {})
        inputs["real_live_statistics"] = competitor_data.get("live_statistics", {})

        # Consolidated live competitive intelligence bundle for all modules
        inputs["competitive_intelligence"] = {
            "competitors_analyzed": competitor_data.get("competitors_analyzed", 0),
            "serp_results_count": len(competitor_data.get("raw_serp_results", [])),
            "content_analysis": competitor_data.get("content_analysis", {}),
            "content_headings": competitor_data.get("content_headings", {}),
            "competitor_entities": competitor_data.get("competitor_entities", {}),
            "link_analysis": competitor_data.get("link_analysis", {}),
            "schema_analysis": competitor_data.get("schema_analysis", {}),
            "readability_analysis": competitor_data.get("readability_analysis", {}),
            "content_gaps": competitor_data.get("content_gaps", {}),
            "backlink_patterns": competitor_data.get("backlink_patterns", {}),
            "serp_features": competitor_data.get("serp_features", {}),
            "related_serp_research": competitor_data.get("related_serp_research", {}),
            "wikidata_entity": competitor_data.get("wikidata_entity", {}),
            "live_statistics": competitor_data.get("live_statistics", {}),
            "source": "live_research_verified"
        }

        if progress_callback:
            progress_callback("SETUP", "Fetching Real-Time Competitor Data", "completed")

        # Run all modules with real competitor data
        for module_id, module_info in self.modules.items():
            try:
                if progress_callback:
                    progress_callback(module_id, module_info["name"], "running")
                module_instance = module_info["class"]()
                
                if module_id == "M01":
                    result = _normalize_result(module_id, module_info["name"],
                                               module_instance.analyze(inputs))
                    serp_data = result
                elif module_id == "M02":
                    result = _normalize_result(module_id, module_info["name"],
                                               module_instance.analyze(inputs, serp_data))
                    geo_data = result
                elif module_id == "M03":
                    result = _normalize_result(module_id, module_info["name"],
                                               module_instance.analyze(inputs, serp_data, geo_data))
                    outline_data = result
                elif module_id in ("M04","M05","M06","M07","M08","M09","M10","M11",
                                   "M12","M13","M14","M15","M16","M17","M18","M19",
                                   "M20","M21","M22"):
                    continue
                all_results[module_id] = result
                if progress_callback:
                    progress_callback(module_id, module_info["name"], "completed")
            except Exception as e:
                error_msg = f"Error in {module_id}: {str(e)}"
                all_results[module_id] = _normalize_result(module_id, module_info["name"], {"module": module_id, "error": error_msg})
                errors[module_id] = error_msg
                if progress_callback:
                    progress_callback(module_id, module_info["name"], f"error: {str(e)}")

        # Parallel batch: M04..M21 are independent given (inputs, serp/geo/outline,
        # sample_text, url_data). 8 workers, each module isolated — one failure
        # never blocks the rest. 60s+ serial hangs become ~max(slowest) wall time.
        def _run_mid(mid):
            info = self.modules[mid]
            inst = info["class"]()
            try:
                if mid == "M04":
                    r = inst.analyze(inputs, serp_data)
                elif mid == "M05":
                    r = inst.analyze(inputs, serp_data)
                elif mid == "M06":
                    r = inst.analyze(sample_text, framework.brand.do_not_say_terms + framework.brand.anti_trope_blacklist, inputs)
                elif mid == "M07":
                    r = inst.analyze(sample_text, url_data=url_data)
                elif mid == "M08":
                    r = inst.analyze(sample_text, outline_data, inputs)
                elif mid == "M09":
                    r = inst.analyze(inputs)
                elif mid == "M10":
                    html_content = inputs.get("html_content", "") or url_data.get("raw_html", "") or inputs.get("raw_html", "")
                    r = inst.analyze(html_content, {"js_framework": framework.technical.js_framework, "render_mode": framework.technical.render_mode}, inputs)
                elif mid == "M11":
                    queries = [inputs.get("seed_phrase", "")] + inputs.get("secondary_keywords", [])[:4]
                    r = inst.analyze(sample_text, queries, inputs)
                elif mid == "M12":
                    r = inst.analyze(sample_text, inputs.get("brand", {}), inputs)
                elif mid == "M13":
                    r = inst.analyze(inputs, outline_data, serp_data.get("entity_graph", {}))
                elif mid == "M14":
                    r = inst.analyze(sample_text, outline_data, inputs.get("audience", {}), inputs)
                elif mid == "M15":
                    r = inst.analyze(inputs)
                elif mid == "M16":
                    r = inst.analyze(inputs)
                elif mid == "M17":
                    r = inst.analyze(inputs)
                elif mid == "M18":
                    r = inst.analyze(inputs)
                elif mid == "M19":
                    r = inst.analyze(inputs)
                elif mid == "M20":
                    r = inst.analyze(inputs)
                elif mid == "M21":
                    html_content = inputs.get("html_content", "") or url_data.get("raw_html", "") or inputs.get("raw_html", "")
                    m21_inputs = dict(inputs)
                    m21_inputs["html_content"] = html_content
                    r = inst.analyze(m21_inputs)
                elif mid == "M22":
                    r = inst.analyze(inputs)
                else:
                    r = {"module": mid, "status": "not_implemented"}
                return mid, _normalize_result(mid, info["name"], r), None
            except Exception as e:
                return mid, _normalize_result(mid, info["name"], {"module": mid, "error": f"Error in {mid}: {e}"}), f"Error in {mid}: {e}"

        _mids = ["M04","M05","M06","M07","M08","M09","M10","M11","M12","M13",
                 "M14","M15","M16","M17","M18","M19","M20","M21","M22"]

        def _timed_run(fn, mid):
            with timer("module_duration_ms", {"module": mid}):
                result = fn(mid)
            metrics.inc("module_completed_total", {"module": mid})
            return result

        with ThreadPoolExecutor(max_workers=8) as _pool:
            _fut = { _pool.submit(_timed_run, _run_mid, m): m for m in _mids }
            for _f in as_completed(_fut):
                mid, r, err = _f.result()
                if err:
                    metrics.inc("module_failed_total", {"module": mid})
                all_results[mid] = r
                if progress_callback:
                    try:
                        progress_callback(mid, self.modules[mid]["name"],
                                          "completed" if not err else f"error: {err}")
                    except Exception:
                        pass
                if err:
                    errors[mid] = err

        all_results, competitive_benchmark = self._enrich_competitive_benchmarking(
            all_results, inputs, competitor_data, url_data)
        intelligence_context = self._build_intelligence_context(
            inputs, competitor_data, url_data, competitive_benchmark, all_results)
        inputs["intelligence_context"] = intelligence_context
        self._log_calibration_predictions(all_results, getattr(framework, "session_id", ""))
        for mr in all_results.values():
            if isinstance(mr, dict):
                mr["intelligence_context_id"] = INTELLIGENCE_CONTEXT_ID

        blueprint = self.output_pipeline.generate_blueprint(all_results, inputs)
        analysis_end_time = datetime.now().isoformat()
        metrics.inc("analysis_completed_total")

        return {
            "product": PRODUCT_NAME,
            "version": APP_VERSION,
            "blueprint": blueprint,
            "module_results": all_results,
            "intelligence_context": intelligence_context,
            "errors": errors,
            "modules_completed": len(self.modules) - len(errors),
            "modules_failed": len(errors),
            "total_modules": TOTAL_MODULES,
            "analysis_metadata": {
                "started_at": analysis_start_time,
                "completed_at": analysis_end_time,
                "data_source": "real_time_competitor_analysis",
                "competitors_analyzed": competitor_data.get("competitors_analyzed", 0),
                "serp_results_fetched": len(competitor_data.get("raw_serp_results", [])),
                "related_queries_researched": len(competitor_data.get("related_serp_research", {})),
                "data_sources_used": [
                    "DuckDuckGo SERP",
                    "Wikidata API",
                    "Wayback Machine CDX",
                    "Live HTTP Fetches",
                    "Real Competitor Page Analysis",
                    "Related-Query SERP Research",
                    "Live Verified-Statistics Research"
                ]
            }
        }

    def _enrich_competitive_benchmarking(self, all_results: Dict[str, Any], inputs: Dict[str, Any],
                                         competitor_data: Dict[str, Any], url_data: Dict[str, Any]) -> tuple:
        """Compute one competitive benchmark bundle and attach thin references to modules."""
        content = competitor_data.get("content_analysis", {}) or {}
        headings = competitor_data.get("content_headings", {}) or {}
        entities = competitor_data.get("competitor_entities", {}) or {}
        links = competitor_data.get("link_analysis", {}) or {}
        schema = competitor_data.get("schema_analysis", {}) or {}
        readability = competitor_data.get("readability_analysis", {}) or {}
        gaps = competitor_data.get("content_gaps", {}) or {}
        serp_features = competitor_data.get("serp_features", {}) or {}
        related_serp = competitor_data.get("related_serp_research", {}) or {}
        pages = competitor_data.get("competitor_pages", []) or []
        n = max(1, competitor_data.get("competitors_analyzed", 0))

        wc_stats = content.get("word_count_stats", {}) or {}
        heading_stats = content.get("heading_stats", {}) or {}
        media_stats = content.get("media_stats", {}) or {}
        schema_usage = content.get("schema_usage", {}) or {}
        read_stats = readability.get("readability_stats", {}) or {}
        link_stats = links.get("link_statistics", {}) or {}

        target_words = url_data.get("word_count", 0)
        target_links = url_data.get("link_count", 0)
        target_images = url_data.get("image_count", 0)
        target_has_schema = url_data.get("has_schema", False)

        def _pct(current, avg):
            if not avg:
                return None
            return round((current - avg) / avg * 100, 1)

        competitive_benchmark = {
            "id": INTELLIGENCE_CONTEXT_ID,
            "module": "COMPETITIVE_BENCHMARKING",
            "data_source": "live_competitor_research",
            "methodology": "Compared analyzed URL against N=%d live competitors fetched from real SERP results (DuckDuckGo). Percentages are computed vs competitor averages." % n,
            "competitors_analyzed": n,
            "serp_results_reviewed": len(competitor_data.get("raw_serp_results", [])),
            "your_content_vs_competitors": {
                "word_count_yours": target_words,
                "word_count_competitor_average": wc_stats.get("average", 0),
                "word_count_competitor_max": wc_stats.get("maximum", 0),
                "word_count_delta_percent": _pct(target_words, wc_stats.get("average", 0)),
                "word_count_position": "ABOVE average" if (target_words and wc_stats.get("average") and target_words >= wc_stats.get("average")) else ("BELOW average" if target_words else "N/A (no target content)"),
                "link_count_yours": target_links,
                "link_count_competitor_average": link_stats.get("avg_internal_links_per_page", 0) + link_stats.get("avg_external_links_per_page", 0),
                "image_count_yours": target_images,
                "image_count_competitor_average": media_stats.get("image_average", 0),
                "schema_present_yours": bool(target_has_schema),
                "schema_competitor_percentage": schema_usage.get("schema_percentage", 0),
                "target_verified": bool(url_data.get("url"))
            },
            "competitor_content_benchmarks": {
                "average_word_count": wc_stats.get("average", 0),
                "median_word_count": wc_stats.get("median", 0),
                "max_word_count": wc_stats.get("maximum", 0),
                "percentile_75_word_count": wc_stats.get("percentile_75", 0),
                "percentile_90_word_count": wc_stats.get("percentile_90", 0),
                "average_h2_count": heading_stats.get("h2_average", 0),
                "average_h3_count": heading_stats.get("h3_average", 0),
                "average_image_count": media_stats.get("image_average", 0),
                "average_external_links": link_stats.get("avg_external_links_per_page", 0),
                "average_internal_links": link_stats.get("avg_internal_links_per_page", 0),
                "schema_adoption_percentage": schema_usage.get("schema_percentage", 0),
                "max_schema_types_per_competitor": schema_usage.get("max_schema_count", 0)
            },
            "content_gaps_vs_competitors": gaps.get("content_gaps", []) or gaps.get("missing_keywords", []) or [],
            "competitor_entity_themes": entities.get("top_entities", [])[:12] or [],
            "competitor_heading_patterns": headings.get("heading_patterns", {}),
            "competitor_readability": {
                "average_flesch_reading_ease": read_stats.get("average_flesch_reading_ease", 0),
                "average_flesch_kincaid_grade": read_stats.get("average_flesch_kincaid_grade", 0),
                "readability_interpretation": read_stats.get("readability_interpretation", {})
            },
            "serp_features_detected": serp_features,
            "related_query_serp_landscape": related_serp,
            "heuristic_guidance": {
                "data_source": "unverified_industry_heuristic",
                "note": "Where competitor averages are unavailable, values are estimates, not measured benchmarks."
            }
        }

        module_focus = {
            "M01": ["serp_features_detected", "competitor_entity_themes", "competitor_content_benchmarks", "your_content_vs_competitors"],
            "M02": ["competitor_content_benchmarks", "competitor_heading_patterns", "your_content_vs_competitors"],
            "M03": ["competitor_heading_patterns", "competitor_content_benchmarks", "content_gaps_vs_competitors"],
            "M04": ["content_gaps_vs_competitors", "competitor_entity_themes", "competitor_content_benchmarks"],
            "M05": ["your_content_vs_competitors", "competitor_content_benchmarks"],
            "M06": ["competitor_readability", "competitor_content_benchmarks"],
            "M07": ["competitor_readability", "competitor_entity_themes"],
            "M08": ["your_content_vs_competitors", "competitor_content_benchmarks"],
            "M09": ["serp_features_detected", "related_query_serp_landscape"],
            "M10": ["competitor_content_benchmarks"],
            "M11": ["competitor_content_benchmarks", "competitor_heading_patterns"],
            "M12": ["competitor_content_benchmarks"],
            "M13": ["competitor_content_benchmarks", "your_content_vs_competitors"],
            "M14": ["competitor_heading_patterns", "competitor_content_benchmarks", "competitor_readability"],
            "M15": ["competitor_content_benchmarks", "content_gaps_vs_competitors"],
            "M16": ["competitor_content_benchmarks"],
            "M17": ["competitor_content_benchmarks"],
            "M18": ["serp_features_detected"],
            "M19": ["related_query_serp_landscape", "competitor_heading_patterns"],
            "M20": ["competitor_entity_themes", "content_gaps_vs_competitors"],
            "M21": ["competitor_content_benchmarks", "your_content_vs_competitors"],
        }
        for module_id, mr in all_results.items():
            if not isinstance(mr, dict) or mr.get("error"):
                continue
            mr["competitive_benchmark_ref"] = {
                "context_id": INTELLIGENCE_CONTEXT_ID,
                "competitors_analyzed": n,
                "focus_keys": module_focus.get(module_id, []),
            }

        try:
            all_results = self._attach_ai_crawler_audit(all_results, inputs)
        except Exception:
            pass
        all_results = self._attach_benchmarks_and_playbooks(all_results)
        return all_results, competitive_benchmark

    def _attach_benchmarks_and_playbooks(self, all_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enrich every module result with:
        1. score_benchmarks      - standardized targets + interpretations for each
                                  score the module produced (rankings / AI Overview /
                                  AI citations).
        2. recommendation_playbook - analysis-first structure: what to do, when to
                                  do it, which tools to use, and how to A/B test
                                  whether the change is working.
        """
        SCORE_KEY_HINTS = ("score", "ratio", "readiness", "coverage", "authority", "depth",
                           "breadth", "density", "probability", "health", "freshness",
                           "quality", "strength", "percentage", "rate", "index",
                           "compliance", "penalty", "risk", "tier", "status")
        for module_id, mr in all_results.items():
            if not isinstance(mr, dict):
                continue
            if mr.get("error"):
                # Even when a module errored (e.g. keyword mode with no sample
                # text), attach the actionable playbook so the report still
                # delivers useful guidance instead of a bare error page.
                playbook = get_playbook(module_id)
                mr["recommendation_playbook"] = playbook
                if not isinstance(mr.get("recommendations"), list) or not mr["recommendations"]:
                    mr["recommendations"] = [{"priority": "HIGH", "action": w, "detail": (playbook.get("when_to_do") or [""])[0]} for w in playbook.get("what_to_do", [])[:4]]
                if not isinstance(mr.get("implementation_steps"), list) or not mr["implementation_steps"]:
                    mr["implementation_steps"] = ["Step 1: " + w for w in playbook.get("what_to_do", [])[:6]]
                continue
            # ---- 1. Score benchmarks ----
            bench_list = []
            for k, v in mr.items():
                if isinstance(v, (int, float)) and not isinstance(v, bool) and any(h in k.lower() for h in SCORE_KEY_HINTS):
                    spec = benchmark_for_score_key(k)
                    level = score_level(v, spec)
                    bench_list.append({
                        "key": k,
                        "value": v,
                        "scale": spec.get("scale", "0-1"),
                        "target": spec.get("target"),
                        "good": spec.get("good"),
                        "excellent": spec.get("excellent"),
                        "level": level,
                        "rankings": spec.get("rankings", ""),
                        "ai_overview": spec.get("ai_overview", ""),
                        "ai_citation": spec.get("ai_citation", ""),
                    })
            if bench_list:
                bench_list.sort(key=lambda b: isinstance(b["value"], (int, float)), reverse=True)
                mr["score_benchmarks"] = bench_list
                da = mr.get("detailed_analysis")
                if isinstance(da, dict):
                    da.setdefault("score_benchmarks", bench_list)
            # ---- 2. Recommendation playbook ----
            playbook = get_playbook(module_id)
            mr["recommendation_playbook"] = playbook
            if not isinstance(mr.get("recommendations"), list) or not mr["recommendations"]:
                recs = []
                for what in playbook.get("what_to_do", [])[:4]:
                    recs.append({"priority": "HIGH", "action": what, "detail": playbook.get("when_to_do", [""])[0] if playbook.get("when_to_do") else ""})
                mr["recommendations"] = recs
            if not isinstance(mr.get("implementation_steps"), list) or not mr["implementation_steps"]:
                mr["implementation_steps"] = ["Step 1: " + w for w in playbook.get("what_to_do", [])[:6]]
        return all_results


    AI_RETRIEVAL_BOTS = ["OAI-SearchBot", "ChatGPT-User", "PerplexityBot",
                         "Claude-SearchBot", "Applebot-Extended"]
    AI_TRAINING_BOTS = ["GPTBot", "ClaudeBot", "CCBot", "Google-Extended"]

    def _attach_ai_crawler_audit(self, all_results: Dict[str, Any],
                                 inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Check robots.txt against AI retrieval/training bot list + fetch /llms.txt.

        Honest framing: llms.txt audit included (30-min task); per Cyrus Shepard
        131-expert survey + SE Ranking data there is ~zero evidence llms.txt lifts
        citations — reported as hygiene, not ranking factor.
        """
        from ..utils.web_data import fetch_robots_txt, base_origin
        url = (inputs.get("_url_data") or {}).get("url", "") or inputs.get("brand_website", "")
        audit: Dict[str, Any] = {
            "module": "AI_CRAWLER_AUDIT",
            "method": "live robots.txt + llms.txt fetch",
            "retrieval_bots_required": list(self.AI_RETRIEVAL_BOTS),
            "training_bots": list(self.AI_TRAINING_BOTS),
            "verdict": "NOT_CHECKED",
        }
        if url:
            try:
                rb = fetch_robots_txt(url, timeout=8)
                body = (rb.get("content") or "")[:8000]
                import urllib.robotparser
                rp = urllib.robotparser.RobotFileParser()
                rp.set_url(rb.get("url") or "")
                rp.parse(body.splitlines())
                per_bot = {}
                for bot in self.AI_RETRIEVAL_BOTS + self.AI_TRAINING_BOTS:
                    per_bot[bot] = ("blocked_by_robots" if not rp.can_fetch(bot, url)
                                    else "allowed_or_unlisted")
                audit["robots_url"] = rb.get("url", "")
                audit["robots_fetch_ok"] = bool(rb.get("ok"))
                audit["per_bot"] = per_bot
                blocked_retrieval = [b for b in self.AI_RETRIEVAL_BOTS
                                     if per_bot.get(b) == "blocked_by_robots"]
                audit["retrieval_blocked"] = blocked_retrieval
                audit["verdict"] = ("RETRIEVAL_BLOCKED_FOR_ONE_OR_MORE_BOTS — verify in platform docs"
                                    if blocked_retrieval else "RETRIEVAL_ALLOWED (no block detected)")
                # llms.txt (hygiene only)
                try:
                    from ..utils.security import safe_fetch as _sf
                    origin = base_origin(url)
                    ll = _sf(origin + "/llms.txt", timeout=8) if origin else {"ok": False}
                    audit["llms_txt_present"] = bool(ll.get("ok") and ll.get("html", "").strip())
                    audit["llms_txt_note"] = ("Hygiene only. No citation lift expected; see "
                                              "intelligence_context.research claim 'llms_txt_no_lift' "
                                              "for source URLs and caveats.")
                except Exception:
                    audit["llms_txt_present"] = "unknown"
            except Exception as e:
                audit["verdict"] = "CHECK_FAILED"
                audit["error"] = str(e)[:200]
        mr = all_results.get("M18")
        if isinstance(mr, dict):
            mr["ai_crawler_audit"] = audit
            da = mr.get("detailed_analysis")
            if isinstance(da, dict):
                da.setdefault("ai_crawler_audit", audit)
        return all_results

    def _log_calibration_predictions(self, all_results, analysis_id):
        from ..utils.calibration import record_prediction
        for mid in HEURISTIC_MODULES:
            mr = all_results.get(mid) or {}
            if not isinstance(mr, dict):
                continue
            for key, value in mr.items():
                if (isinstance(value, (int, float)) and not isinstance(value, bool)
                        and "score" in key.lower()):
                    try:
                        record_prediction(mid, float(value), analysis_id, {"score_key": key})
                    except Exception:
                        pass
                    break

    def _build_intelligence_context(self, inputs, competitor_data, url_data,
                                    competitive_benchmark, all_results):
        """One shared context object; modules reference it by ID instead of copying it."""
        live_stats = competitor_data.get("live_statistics", {}) or {}
        stat_list = live_stats.get("statistics", []) or []
        stats_bundle = {
            "module": "LIVE_VERIFIED_STATISTICS",
            "data_source": "live_web_research",
            "methodology": "Statistics extracted from live search results; each stat is tied to a source URL.",
            "total_statistics": len(stat_list),
            "searched_queries": live_stats.get("searched_queries", []),
            "statistics": stat_list[:18],
        }
        research = _research.render_context(RESEARCH_FRESHNESS_DAYS)
        verify = _research.verify_claims(RESEARCH_FRESHNESS_DAYS)
        return {
            "id": INTELLIGENCE_CONTEXT_ID,
            "module": "INTELLIGENCE_CONTEXT",
            "product": PRODUCT_NAME,
            "data_source": "mixed: live_measurement (this run) + registry-backed cited_research",
            "honesty_contract": (
                "Numbers tagged live_measurement were computed from pages fetched in this run. "
                "Numbers tagged cited_research come from research_claims.yml with a source URL "
                "and a verification date; anything stale or unsourced is tagged unverified_context. "
                "Third-party studies are context, not claims about your page."),
            "live_measurement": {
                "competitors_analyzed": max(1, competitor_data.get("competitors_analyzed", 0)),
                "serp_results_reviewed": len(competitor_data.get("raw_serp_results", [])),
                "related_queries_researched": len(competitor_data.get("related_serp_research", {})),
                "wikidata_ok": bool((competitor_data.get("wikidata_entity") or {}).get("ok")),
                "live_statistics_found": len(stat_list),
            },
            "competitive_benchmark": competitive_benchmark,
            "live_verified_statistics": stats_bundle,
            "research": research,
            "research_verification": {k: v for k, v in verify.items() if k != "details"},
            "ai_crawler_audit": (all_results.get("M18") or {}).get("ai_crawler_audit", {}),
            "plays": [
                "Cover fan-outs: include PAA and related-query subtopics in the brief outline.",
                "Earn off-domain corroboration: mentions on third-party sites, not just backlinks.",
                "Ship at least one unfindable fact per page (proprietary stat, quote or case) with a source link.",
                "Keep retrieval bots allowed in robots.txt; block training bots only if policy requires.",
                "Prioritise transactional and comparison pages where clicks still survive answer engines.",
            ],
            "seed": inputs.get("seed_phrase", ""),
            "target_locale": inputs.get("locale", "en-US"),
        }

    def _fetch_competitor_data(self, inputs: Dict, progress_callback=None) -> Dict[str, Any]:
        """
        Fetch real competitor data from multiple sources for all modules.
        Optimized: parallel searches, reduced timeouts, limited fetches.
        """
        seed_phrase = inputs.get("seed_phrase", "")
        entity = inputs.get("primary_entity", "")
        secondary_keywords = inputs.get("secondary_keywords", [])
        locale = inputs.get("locale", "en-US")
        
        competitor_data = {
            "competitors_analyzed": 0,
            "raw_serp_results": [],
            "competitor_pages": [],
            "serp_features": {},
            "content_analysis": {},
            "competitor_entities": {},
            "link_analysis": {},
            "schema_analysis": {},
            "readability_analysis": {},
            "content_gaps": {},
            "backlink_patterns": {},
            "fetch_status": {}
        }

        # 1. Fetch main SERP results - only 1 query for speed
        if progress_callback:
            progress_callback("FETCH", "Fetching Live SERP Results", "running")
        
        all_serp_results = []
        try:
            try:
                from ..utils.serp_provider import serp_fetch as _serp_fetch
                serp_result = _serp_fetch(seed_phrase, num=10, locale=locale)
            except Exception:
                serp_result = web_search(seed_phrase, num=10)
            if serp_result.get("ok"):
                all_serp_results = serp_result.get("results", [])[:10]
                competitor_data["fetch_status"]["serp_main"] = {
                    "status": "success",
                    "results_count": len(all_serp_results),
                    "backend": serp_result.get("backend", "unknown")
                }
            else:
                competitor_data["fetch_status"]["serp_main"] = {
                    "status": "failed",
                    "error": serp_result.get("error", "Unknown error")
                }
        except Exception as e:
            competitor_data["fetch_status"]["serp_main"] = {"status": "error", "error": str(e)}
        
        competitor_data["raw_serp_results"] = all_serp_results

        # 2. Fetch and analyze real competitor pages - deep competitive analysis
        if progress_callback:
            progress_callback("FETCH", "Fetching Real Competitor Pages", "running")
        
        if all_serp_results:
            competitor_pages = fetch_competitor_pages(
                all_serp_results[:8], 
                max_pages=5, 
                timeout=10
            )
            competitor_data["competitor_pages"] = competitor_pages
            competitor_data["competitors_analyzed"] = len([p for p in competitor_pages if p.get("fetch_success") or p.get("fetch_fallback")])

            # 3. Analyze competitor content depth
            competitor_data["content_analysis"] = analyze_competitor_content_depth(competitor_pages)
            competitor_data["content_headings"] = analyze_competitor_headings(competitor_pages)
            competitor_data["competitor_entities"] = extract_competitor_entities(competitor_pages)
            competitor_data["link_analysis"] = analyze_competitor_links(competitor_pages)
            competitor_data["schema_analysis"] = analyze_competitor_schema_usage(competitor_pages)
            competitor_data["readability_analysis"] = analyze_competitor_readability(competitor_pages)
            competitor_data["content_gaps"] = get_content_gaps_from_competitors(
                competitor_pages, 
                [seed_phrase, entity] + secondary_keywords
            )
            competitor_data["backlink_patterns"] = analyze_competitor_backlink_patterns(competitor_pages)

            # 4. Extra live competitive research: SERP features + multiple query rounds
            try:
                competitor_data["serp_features"] = get_serp_features_realtime(seed_phrase, locale=locale)
            except Exception as e:
                competitor_data["serp_features"] = {"error": str(e)}
        else:
            competitor_data["competitor_pages"] = []
            competitor_data["competitors_analyzed"] = 0

        # 5. Fetch Wikidata for entity verification (non-blocking)
        if entity:
            try:
                wikidata_result = search_wikidata(entity, limit=3)
                competitor_data["wikidata_entity"] = wikidata_result
            except Exception:
                competitor_data["wikidata_entity"] = {"ok": False, "error": "Wikidata lookup failed"}

        # 6. Live competitive SERP research across related queries
        if progress_callback:
            progress_callback("FETCH", "Expanding Live Competitive Research", "running")
        related_queries = [entity] + secondary_keywords[:3]
        related_serp = {}
        _rel_qs = [q.strip() for q in related_queries
                   if q.strip() and q.strip().lower() != seed_phrase.lower()][:4]
        def _one_rel(q):
            try:
                try:
                    from ..utils.serp_provider import serp_fetch as _sf2
                    rq = _sf2(q, num=6)
                except Exception:
                    rq = web_search(q, num=6)
                if rq.get("ok"):
                    return q, [{"position": i+1, "title": x.get("title",""), "url": x.get("url",""), "snippet": x.get("snippet","")[:220]} for i, x in enumerate(rq.get("results",[])[:6])]
            except Exception:
                pass
            return q, None
        if _rel_qs:
            with ThreadPoolExecutor(max_workers=min(4, len(_rel_qs))) as _pool:
                for q, rows in _pool.map(_one_rel, _rel_qs):
                    if rows:
                        related_serp[q] = rows
        competitor_data["related_serp_research"] = related_serp
        if progress_callback:
            progress_callback("FETCH", "Expanding Live Competitive Research", "completed")

        # 7. Live verified-statistics research for the entity/topic
        if progress_callback:
            progress_callback("FETCH", "Researching Live Verified Statistics", "running")
        try:
            stat_queries = [seed_phrase, entity]
            page_title = (inputs.get("_url_data") or {}).get("page_title", "")
            if page_title:
                stat_queries.append(page_title[:80])
            stats_result = research_live_statistics(entity, seed_phrase, stat_queries)
            competitor_data["live_statistics"] = stats_result
        except Exception as e:
            competitor_data["live_statistics"] = {"ok": False, "error": str(e), "statistics": []}
        if progress_callback:
            progress_callback("FETCH", "Researching Live Verified Statistics", "completed")

        return competitor_data

    def _load_url_data(self, inputs: Dict) -> Dict[str, Any]:
        """
        Resolve real page data for analysis.

        Priority:
        1. Pre-populated _url_data (from /api/analyze-url - real fetched content)
        2. brand_website URL fetched live (real fetch + parse)
        3. Empty dict - modules then report honest "no content" states.

        Normalizes the 'links' field to strings so all modules receive a
        consistent format regardless of whether links come from web_data
        (dicts) or the server extractor (strings).
        """
        def _normalize_links(meta: Dict[str, Any]) -> Dict[str, Any]:
            links = meta.get("links", [])
            norm = []
            for l in links:
                if isinstance(l, dict):
                    norm.append(l.get("href", "") or l.get("url", "") or "")
                elif isinstance(l, str):
                    norm.append(l)
            meta["links"] = [l for l in norm if l]
            return meta

        url_data = dict(inputs.get("_url_data", {}) or {})
        if url_data.get("page_text") or url_data.get("raw_html"):
            return _normalize_links(url_data)
        website = inputs.get("brand_website", "")
        if website:
            try:
                page = fetch_page(website, timeout=15)
                if page.get("ok"):
                    meta = extract_page(page.get("html", ""), website)
                    meta["raw_html"] = page.get("html", "")[:200000]
                    meta["fetched_status"] = page.get("status")
                    meta["fetched_at"] = datetime.now().isoformat()
                    return _normalize_links(meta)
            except Exception:
                pass
        return {}

    def get_module_status(self) -> Dict[str, str]:
        """Get status of all modules."""
        return {mid: info["name"] for mid, info in self.modules.items()}
