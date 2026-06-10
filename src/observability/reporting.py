from __future__ import annotations

from typing import Any


import pathlib

def generate_phase1_report(
    report_path,
    source_summary: dict[str, Any],
    metrics: dict[str, Any],
    quality: dict[str, Any],
    freshness: dict[str, Any],
) -> None:
    lines = [
        "# Phase 1 Baseline Report",
        "",
        "## 1. Source Summary",
        f"- Total records fetched: {source_summary.get('fetched', 0)}",
        f"- Total valid records after cleaning: {source_summary.get('cleaned', 0)}",
        "",
        "## 2. Evaluation Metrics",
        f"- Samples evaluated: {metrics.get('samples', 0)}",
        f"- Retrieval Hit Rate: {metrics.get('retrieval_hit_rate', 0.0):.4f}",
        f"- Mean Token F1: {metrics.get('mean_token_f1', 0.0):.4f}",
        f"- Judge Accuracy: {metrics.get('judge_accuracy', 0.0):.4f}",
        f"- Mean Judge Score: {metrics.get('mean_judge_score', 0.0):.4f}",
        "",
        "## 3. Data Quality",
        f"- All checks passed: {quality.get('all_passed', False)}",
        f"- IDs valid: {quality.get('ids_valid', False)}",
        f"- Titles valid: {quality.get('titles_valid', False)}",
        f"- Summary valid: {quality.get('summary_valid', False)}",
        "",
        "## 4. Freshness",
        f"- Is fresh: {freshness.get('is_fresh', False)}",
        f"- Latest published: {freshness.get('latest_published', 'N/A')}",
        f"- Oldest published: {freshness.get('oldest_published', 'N/A')}",
        f"- Stale rows: {freshness.get('stale_rows', 0)} / {freshness.get('total_rows', 0)}",
    ]
    
    out_path = pathlib.Path(report_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def generate_corruption_report(
    report_path,
    baseline_metrics: dict[str, Any],
    corrupted_metrics: dict[str, Any],
    repaired_metrics: dict[str, Any],
    corrupted_quality: dict[str, Any],
    repaired_quality: dict[str, Any],
    corrupted_freshness: dict[str, Any],
    repaired_freshness: dict[str, Any],
) -> None:
    lines = [
        "# Phase 2 Comparison Report",
        "",
        "## 1. Metrics Comparison",
        "| Metric | Baseline | Corrupted | Repaired |",
        "|---|---|---|---|",
        f"| Hit Rate | {baseline_metrics.get('retrieval_hit_rate', 0):.4f} | {corrupted_metrics.get('retrieval_hit_rate', 0):.4f} | {repaired_metrics.get('retrieval_hit_rate', 0):.4f} |",
        f"| Token F1 | {baseline_metrics.get('mean_token_f1', 0):.4f} | {corrupted_metrics.get('mean_token_f1', 0):.4f} | {repaired_metrics.get('mean_token_f1', 0):.4f} |",
        f"| Judge Accuracy | {baseline_metrics.get('judge_accuracy', 0):.4f} | {corrupted_metrics.get('judge_accuracy', 0):.4f} | {repaired_metrics.get('judge_accuracy', 0):.4f} |",
        f"| Mean Judge Score | {baseline_metrics.get('mean_judge_score', 0):.4f} | {corrupted_metrics.get('mean_judge_score', 0):.4f} | {repaired_metrics.get('mean_judge_score', 0):.4f} |",
        "",
        "## 2. Data Quality & Freshness",
        "| State | Quality Passed | Stale Rows | Freshness Passed |",
        "|---|---|---|---|",
        f"| Corrupted | {corrupted_quality.get('all_passed', False)} | {corrupted_freshness.get('stale_rows', 0)} | {corrupted_freshness.get('is_fresh', False)} |",
        f"| Repaired | {repaired_quality.get('all_passed', False)} | {repaired_freshness.get('stale_rows', 0)} | {repaired_freshness.get('is_fresh', False)} |",
        ""
    ]
    out_path = pathlib.Path(report_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
