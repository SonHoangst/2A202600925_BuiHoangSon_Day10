import logging
import json
from datetime import datetime
import pandas as pd
from pathlib import Path

from core.config import Settings
from ingestion.crossref import PaperRecord
from ingestion.cleaning import build_clean_dataframe

logger = logging.getLogger(__name__)

def repair_data(settings: Settings, run_date: datetime) -> pd.DataFrame:
    """
    Sửa chữa dữ liệu bằng cách tải lại từ nguồn raw (raw records)
    và làm sạch (clean) lại từ đầu để đảm bảo khôi phục 100% dữ liệu gốc.
    """
    logger.info("Starting data repair process...")
    
    # Đọc lại file raw records nguyên thủy (chưa bị làm hỏng)
    with open(settings.paths.raw_records_json, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    records = [PaperRecord(**r) for r in data]
    logger.info(f"Loaded {len(records)} raw records for repair.")
    
    # Khôi phục dữ liệu bằng cách chạy lại quy trình làm sạch
    repaired_df = build_clean_dataframe(records, run_date)
    logger.info(f"Successfully repaired {len(repaired_df)} records.")
    
    # Lưu kết quả
    settings.paths.repaired_clean_json.parent.mkdir(parents=True, exist_ok=True)
    repaired_df.to_json(settings.paths.repaired_clean_json, orient="records", force_ascii=False, indent=2)
    repaired_df.to_csv(settings.paths.repaired_clean_csv, index=False)
    
    return repaired_df
