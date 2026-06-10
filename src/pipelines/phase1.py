from __future__ import annotations


import logging
from datetime import datetime
import pandas as pd

from core.config import Settings, load_settings
from core.utils import write_json
from ingestion.crossref import fetch_source_records
from ingestion.cleaning import build_clean_dataframe
from retrieval.index import LocalEmbeddingIndex
from evaluation.testset import build_test_set
from evaluation.metrics import evaluate_pipeline
from observability.quality import run_data_quality_checks, build_freshness_report
from observability.reporting import generate_phase1_report
from retrieval.agent import build_agent, run_agent_question

logger = logging.getLogger(__name__)

def main() -> None:
    settings = load_settings()
    logger.info("1. Loading settings and initializing Phase 1 Pipeline...")
    
    # 2. Fetch raw records
    logger.info("2. Fetching raw records...")
    records = fetch_source_records(settings)
    if not records:
        logger.error("No records fetched.")
        return
        
    # 3. Clean data
    logger.info("3. Cleaning data...")
    run_date = datetime.now()
    clean_df = build_clean_dataframe(records, run_date)
    
    # 4. Save clean data
    logger.info("4. Saving clean data...")
    settings.paths.clean_json.parent.mkdir(parents=True, exist_ok=True)
    write_json(settings.paths.clean_json, clean_df.to_dict(orient="records"))
    
    # 5. Build Chroma index
    logger.info("5. Building Chroma index...")
    index = LocalEmbeddingIndex.build(clean_df, settings, embeddings_output_path=settings.paths.embeddings_json)
    
    # 6. Evaluation set
    logger.info("6. Building evaluation set...")
    test_set = build_test_set(clean_df, settings.paths.eval_testset)
    
    # 7. Evaluate
    logger.info("7. Evaluating pipeline...")
    metrics_bundle = evaluate_pipeline(
        settings=settings,
        index=index,
        test_set_path=settings.paths.eval_testset,
        metrics_output_path=settings.paths.baseline_metrics,
        answers_output_path=settings.paths.baseline_answers
    )
    
    # 8. Quality checks and freshness
    logger.info("8. Running quality checks and freshness report...")
    quality = run_data_quality_checks(clean_df, settings, "baseline_quality")
    freshness = build_freshness_report(clean_df, settings, settings.paths.quality_dir / "baseline_freshness.json")
    
    source_summary = {
        "fetched": len(records),
        "cleaned": len(clean_df)
    }
    
    # 9. Markdown report
    logger.info("9. Generating Markdown report...")
    generate_phase1_report(
        report_path=settings.paths.baseline_report,
        source_summary=source_summary,
        metrics=metrics_bundle.summary,
        quality=quality,
        freshness=freshness
    )
    
    # 10. Agent Demo
    logger.info("10. Demo Agent")
    agent = build_agent(settings, index)
    
    # Lấy câu hỏi từ test_set ra để demo
    sample_q = test_set[0]['question'] if test_set else "What are the latest AI papers?"
    # sample_q = "Nghiên cứu nào nói về y tế?" #test_set[0]['question'] if test_set else "Nghiên cứu nào nổi tiếng nhất?"
    print(f"\n[Agent Demo] Question: {sample_q}")
    answer = run_agent_question(agent, sample_q)
    print(f"Answer: {answer}\n")
    
    logger.info("Phase 1 Pipeline completed successfully.")
