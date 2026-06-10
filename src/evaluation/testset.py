from __future__ import annotations

from typing import Any

import pandas as pd


import json
import uuid
import pathlib

def build_test_set(df: pd.DataFrame, output_path) -> list[dict[str, Any]]:
    test_set = []
    if df.empty:
        return test_set
        
    # Chọn tối đa 5 bài báo đầu tiên để làm test set
    sample_df = df.head(5)
    
    for _, row in sample_df.iterrows():
        paper_id = row["paper_id"]
        title = row["title"]
        authors = row["authors_joined"]
        published = row["published"]
        summary = row["summary"]
        categories = row["categories_joined"]
        
        # 1. Câu hỏi về nội dung/tóm tắt
        test_set.append({
            "id": str(uuid.uuid4()),
            "question_type": "summary",
            "question": f"What is the main abstract or summary of the paper titled '{title}'?",
            "ground_truth": summary,
            "ground_truth_doc_ids": [paper_id]
        })
        
        # 2. Câu hỏi về tác giả
        if authors:
            test_set.append({
                "id": str(uuid.uuid4()),
                "question_type": "authors",
                "question": f"Who are the authors of the paper '{title}'?",
                "ground_truth": authors,
                "ground_truth_doc_ids": [paper_id]
            })
            
        # 3. Câu hỏi về ngày xuất bản
        if published:
            test_set.append({
                "id": str(uuid.uuid4()),
                "question_type": "date",
                "question": f"When was the paper '{title}' published?",
                "ground_truth": str(published),
                "ground_truth_doc_ids": [paper_id]
            })
            
        # 4. Câu hỏi về thể loại/chủ đề
        if categories:
            test_set.append({
                "id": str(uuid.uuid4()),
                "question_type": "categories",
                "question": f"What are the subject categories for the paper '{title}'?",
                "ground_truth": categories,
                "ground_truth_doc_ids": [paper_id]
            })
            
    # Ghi file JSON
    out_path = pathlib.Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(test_set, f, ensure_ascii=False, indent=2)
        
    return test_set
