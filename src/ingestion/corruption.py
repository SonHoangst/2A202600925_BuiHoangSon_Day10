from __future__ import annotations

import pandas as pd


import logging
import json
import random
import copy
from datetime import datetime, timedelta
import pandas as pd

logger = logging.getLogger(__name__)

def corrupt_clean_dataframe(df: pd.DataFrame, output_log_path) -> pd.DataFrame:
    logger.info("Simulating data corruption...")
    if df.empty:
        return df
        
    corrupted_df = df.copy()
    logs = []
    
    # 1. Drop 2 latest records (if available)
    if len(corrupted_df) > 2:
        # Assumes already sorted by published date desc
        dropped = corrupted_df.iloc[:2]
        corrupted_df = corrupted_df.iloc[2:].reset_index(drop=True)
        logs.append(f"Dropped 2 latest records: {dropped['paper_id'].tolist()}")
        
    # Pick some random indices for other corruptions
    total = len(corrupted_df)
    if total > 0:
        indices = list(range(total))
        random.shuffle(indices)
        
        # 2. Blank summary (1 record)
        if len(indices) > 0:
            idx = indices.pop()
            corrupted_df.at[idx, "summary"] = ""
            corrupted_df.at[idx, "summary_chars"] = 0
            logs.append(f"Blanked summary for paper_id: {corrupted_df.at[idx, 'paper_id']}")
            
        # 3. Add noise to summary (1 record)
        if len(indices) > 0:
            idx = indices.pop()
            corrupted_df.at[idx, "summary"] = corrupted_df.at[idx, "summary"] + " RANDOM_NOISE_12345!@#$"
            corrupted_df.at[idx, "summary_chars"] = len(corrupted_df.at[idx, "summary"])
            logs.append(f"Added noise to summary for paper_id: {corrupted_df.at[idx, 'paper_id']}")
            
        # 4. Truncate title (1 record)
        if len(indices) > 0:
            idx = indices.pop()
            corrupted_df.at[idx, "title"] = corrupted_df.at[idx, "title"][:10]
            logs.append(f"Truncated title for paper_id: {corrupted_df.at[idx, 'paper_id']}")
            
        # 5. Make published date very old -> freshness issue (1 record)
        if len(indices) > 0:
            idx = indices.pop()
            old_date = datetime.now() - timedelta(days=1000)
            corrupted_df.at[idx, "published"] = old_date.strftime("%Y-%m-%d")
            corrupted_df.at[idx, "age_days"] = 1000
            logs.append(f"Stale published date for paper_id: {corrupted_df.at[idx, 'paper_id']}")
            
    # 6. Add duplicate row
    if not corrupted_df.empty:
        duplicate_row = corrupted_df.iloc[[0]].copy()
        corrupted_df = pd.concat([corrupted_df, duplicate_row], ignore_index=True)
        logs.append(f"Duplicated paper_id: {duplicate_row['paper_id'].iloc[0]}")
        
    # 7. Rebuild text_for_embedding
    def rebuild_text(row):
        return f"Title: {row['title']}\nAuthors: {row['authors_joined']}\nSummary: {row['summary']}"
    
    corrupted_df["text_for_embedding"] = corrupted_df.apply(rebuild_text, axis=1)
    
    # 8. Save corruption log
    import pathlib
    out_path = pathlib.Path(output_log_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(logs, f, indent=2)
        
    return corrupted_df
