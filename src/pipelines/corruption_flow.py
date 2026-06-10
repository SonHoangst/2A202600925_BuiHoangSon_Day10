from __future__ import annotations

import logging
import json
import pandas as pd
from datetime import datetime

from core.config import load_settings, require_llm_credentials
from core.utils import read_json
from retrieval.index import LocalEmbeddingIndex
from evaluation.metrics import evaluate_pipeline
from observability.quality import run_data_quality_checks, build_freshness_report
from ingestion.corruption import corrupt_clean_dataframe
from ingestion.repair import repair_data
from observability.reporting import generate_corruption_report

logger = logging.getLogger(__name__)

def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    settings = load_settings()
    require_llm_credentials(settings)
    
    # 1. Load baseline metrics va clean dataset
    logger.info("1. Loading baseline metrics and clean dataset...")
    baseline_metrics = read_json(settings.paths.baseline_metrics)
    clean_df = pd.read_json(settings.paths.clean_json)
    # Convert 'published' column to ensure consistency
    clean_df['published'] = clean_df['published'].astype(str)
    
    run_date = datetime.now()
    
    # 2. Tao corrupted dataframe
    logger.info("2. Corrupting dataframe...")
    corrupted_df = corrupt_clean_dataframe(clean_df, settings.paths.corruption_log)
    
    # 3. Save corrupted artifacts
    settings.paths.corrupted_clean_json.parent.mkdir(parents=True, exist_ok=True)
    corrupted_df.to_json(settings.paths.corrupted_clean_json, orient="records", force_ascii=False, indent=2)
    corrupted_df.to_csv(settings.paths.corrupted_clean_csv, index=False)
    
    # 4. Rebuild index va evaluate corrupted
    logger.info("4. Rebuilding index and evaluating on corrupted data...")
    corrupted_index = LocalEmbeddingIndex.build(
        df=corrupted_df,
        settings=settings,
        embeddings_output_path=settings.paths.corrupted_embeddings_json
    )
    
    corrupted_metrics_bundle = evaluate_pipeline(
        settings=settings,
        index=corrupted_index,
        test_set_path=settings.paths.eval_testset,
        metrics_output_path=settings.paths.corrupted_metrics,
        answers_output_path=settings.paths.corrupted_answers
    )
    
    # 5. Run quality checks/freshness tren corrupted data
    logger.info("5. Running quality checks on corrupted data...")
    corrupted_quality = run_data_quality_checks(corrupted_df, settings, "corrupted_quality")
    corrupted_freshness = build_freshness_report(corrupted_df, settings, settings.paths.quality_dir / "corrupted_freshness.json")
    
    # 6. Repair lai tu raw records
    logger.info("6. Repairing data...")
    repaired_df = repair_data(settings, run_date)
    
    # 7. Evaluate repaired dataset
    logger.info("7. Rebuilding index and evaluating on repaired data...")
    repaired_index = LocalEmbeddingIndex.build(
        df=repaired_df,
        settings=settings,
        embeddings_output_path=settings.paths.repaired_embeddings_json
    )
    
    repaired_metrics_bundle = evaluate_pipeline(
        settings=settings,
        index=repaired_index,
        test_set_path=settings.paths.eval_testset,
        metrics_output_path=settings.paths.repaired_metrics,
        answers_output_path=settings.paths.repaired_answers
    )
    
    # 8. Run quality checks/freshness tren repaired data
    logger.info("8. Running quality checks on repaired data...")
    repaired_quality = run_data_quality_checks(repaired_df, settings, "repaired_quality")
    repaired_freshness = build_freshness_report(repaired_df, settings, settings.paths.quality_dir / "repaired_freshness.json")
    
    # 9. Tao comparison report
    logger.info("9. Generating comparison report...")
    generate_corruption_report(
        report_path=settings.paths.comparison_report,
        baseline_metrics=baseline_metrics,
        corrupted_metrics=corrupted_metrics_bundle.summary,
        repaired_metrics=repaired_metrics_bundle.summary,
        corrupted_quality=corrupted_quality,
        repaired_quality=repaired_quality,
        corrupted_freshness=corrupted_freshness,
        repaired_freshness=repaired_freshness
    )
    logger.info("Corruption flow completed successfully.")

