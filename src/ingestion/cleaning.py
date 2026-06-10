from __future__ import annotations

from datetime import datetime

import pandas as pd

from ingestion.crossref import PaperRecord


import re

def build_clean_dataframe(records: list[PaperRecord], run_date: datetime) -> pd.DataFrame:
    rows = []
    run_date_obj = run_date.date() if isinstance(run_date, datetime) else run_date
    
    for r in records:
        title = (r.title or "").strip()
        summary = (r.summary or "").strip()
        # Clean HTML tags like <jats:p> from CrossRef abstracts
        summary = re.sub(r'<[^>]+>', '', summary).strip()
        
        # Filter bad rows
        if not title or not summary:
            continue
            
        authors_joined = ", ".join(a.strip() for a in r.authors if a.strip())
        categories_joined = ", ".join(c.strip() for c in r.categories if c.strip())
        summary_chars = len(summary)
        
        text_for_embedding = f"Title: {title}\nAuthors: {authors_joined}\nSummary: {summary}"
        
        age_days = 0
        if r.published:
            try:
                # published format is YYYY-MM-DD from crossref parser
                pub_date = datetime.strptime(r.published, "%Y-%m-%d").date()
                age_days = (run_date_obj - pub_date).days
            except ValueError:
                pass
                
        rows.append({
            "paper_id": r.paper_id,
            "title": title,
            "summary": summary,
            "authors_joined": authors_joined,
            "categories_joined": categories_joined,
            "primary_category": r.primary_category,
            "published": r.published,
            "updated": r.updated,
            "age_days": age_days,
            "abs_url": r.abs_url,
            "pdf_url": r.pdf_url,
            "summary_chars": summary_chars,
            "text_for_embedding": text_for_embedding
        })
        
    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.drop_duplicates(subset=["paper_id"])
        # Sort by published date
        df = df.sort_values(by="published", ascending=False).reset_index(drop=True)
        
    return df
