from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from core.config import Settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PaperRecord:
    paper_id: str
    title: str
    summary: str
    authors: list[str]
    categories: list[str]
    primary_category: str
    published: str
    updated: str
    abs_url: str
    pdf_url: str
    comment: str


def parse_crossref_payload(payload: dict) -> list[PaperRecord]:
    records = []
    items = payload.get("message", {}).get("items", [])
    for item in items:
        paper_id = item.get("DOI", "")
        if not paper_id:
            continue
            
        title_list = item.get("title", [""])
        title = title_list[0] if title_list else ""
        summary = item.get("abstract", "")
        
        authors = []
        for a in item.get("author", []):
            given = a.get("given", "")
            family = a.get("family", "")
            full_name = f"{given} {family}".strip()
            if full_name:
                authors.append(full_name)
                
        categories = item.get("subject", [])
        primary_category = categories[0] if categories else ""
        
        # Parse published date
        published = ""
        pub_date_parts = item.get("published", {}).get("date-parts", [[]])[0]
        if not pub_date_parts and "issued" in item:
            pub_date_parts = item.get("issued", {}).get("date-parts", [[]])[0]
        if pub_date_parts and len(pub_date_parts) > 0:
            if len(pub_date_parts) == 3:
                published = f"{pub_date_parts[0]}-{pub_date_parts[1]:02d}-{pub_date_parts[2]:02d}"
            elif len(pub_date_parts) == 2:
                published = f"{pub_date_parts[0]}-{pub_date_parts[1]:02d}-01"
            elif len(pub_date_parts) == 1:
                published = f"{pub_date_parts[0]}-01-01"
                
        updated = item.get("indexed", {}).get("date-time", "")
        abs_url = item.get("URL", "")
        pdf_url = item.get("resource", {}).get("primary", {}).get("URL", "")
        comment = item.get("type", "")
        
        records.append(PaperRecord(
            paper_id=paper_id,
            title=title,
            summary=summary,
            authors=authors,
            categories=categories,
            primary_category=primary_category,
            published=published,
            updated=updated,
            abs_url=abs_url,
            pdf_url=pdf_url,
            comment=comment
        ))
        
    return records


def fetch_source_records(settings: Settings) -> list[PaperRecord]:
    logger.info("Fetching raw records from Crossref API...")
    url = "https://api.crossref.org/works"
    params = {
        "query": settings.source_query,
        "filter": settings.source_filter,
        "rows": settings.max_results,
        "select": "DOI,title,abstract,author,published,published-online,published-print,issued,URL,subject,type,indexed,resource,container-title",
        "mailto": "student-lab@example.com"
    }
    headers = {
        "User-Agent": "day10-data-observability-lab/0.1 (mailto:student-lab@example.com)"
    }
    
    session = requests.Session()
    retries = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
    session.mount("https://", HTTPAdapter(max_retries=retries))
    
    response = session.get(url, params=params, headers=headers)
    response.raise_for_status()
    payload = response.json()
    
    settings.paths.raw_api_response.parent.mkdir(parents=True, exist_ok=True)
    
    with open(settings.paths.raw_api_response, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        
    records = parse_crossref_payload(payload)
    
    with open(settings.paths.raw_records_json, "w", encoding="utf-8") as f:
        records_dict = [vars(r) for r in records]
        json.dump(records_dict, f, ensure_ascii=False, indent=2)
        
    logger.info(f"Fetched and parsed {len(records)} records.")
    return records


def load_raw_records(path: Path) -> list[PaperRecord]:
    logger.info(f"Loading raw records from {path}...")
    if not path.exists():
        return []
        
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    records = [PaperRecord(**d) for d in data]
    return records
