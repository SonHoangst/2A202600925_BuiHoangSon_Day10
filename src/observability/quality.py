from __future__ import annotations

from typing import Any

import pandas as pd

from core.config import Settings


import logging

from core.utils import write_json

logger = logging.getLogger(__name__)

def run_data_quality_checks(df: pd.DataFrame, settings: Settings, report_name: str) -> dict[str, Any]:
    logger.info("Running data quality checks...")
    total_rows = int(len(df))
    
    has_rows = bool(total_rows > 0)
    unique_ids = int(df["paper_id"].nunique()) if not df.empty else 0
    ids_valid = bool((unique_ids == total_rows) and df["paper_id"].notna().all())
    titles_valid = bool(df["title"].notna().all() and (df["title"] != "").all()) if not df.empty else False
    summary_valid = bool((df["summary_chars"] > 10).all()) if not df.empty else False
    stale_rows = int((df["age_days"] > settings.freshness_threshold_days).sum()) if not df.empty else 0
    freshness_valid = bool(stale_rows == 0)
    
    all_passed = bool(has_rows and ids_valid and titles_valid and summary_valid and freshness_valid)
    
    report = {
        "total_rows": total_rows,
        "has_rows": has_rows,
        "ids_valid": ids_valid,
        "titles_valid": titles_valid,
        "summary_valid": summary_valid,
        "freshness_valid": freshness_valid,
        "stale_rows": stale_rows,
        "all_passed": all_passed
    }
    
    settings.paths.quality_dir.mkdir(parents=True, exist_ok=True)
    report_path = settings.paths.quality_dir / f"{report_name}.json"
    write_json(report_path, report)
    
    return report

def build_freshness_report(df: pd.DataFrame, settings: Settings, report_path) -> dict[str, Any]:
    logger.info("Building freshness report...")
    if df.empty:
        report = {
            "latest_published": None,
            "oldest_published": None,
            "stale_rows": 0,
            "total_rows": 0,
            "is_fresh": False
        }
    else:
        latest_published = df["published"].iloc[0] if pd.notna(df["published"].iloc[0]) else None
        oldest_published = df["published"].iloc[-1] if pd.notna(df["published"].iloc[-1]) else None
        
        stale_rows = int((df["age_days"] > settings.freshness_threshold_days).sum())
        total_rows = len(df)
        is_fresh = (stale_rows == 0)
        
        report = {
            "latest_published": str(latest_published),
            "oldest_published": str(oldest_published),
            "stale_rows": stale_rows,
            "total_rows": total_rows,
            "is_fresh": is_fresh
        }
        
    write_json(report_path, report)
    return report
