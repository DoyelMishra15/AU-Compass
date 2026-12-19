"""Content parsing helpers for approved AU Compass knowledge sources."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from bs4 import BeautifulSoup


@dataclass
class ParsedDocument:
    title: str
    text: str
    source_type: str
    language: str
    metadata: dict
    content_hash: str


TRACKING_PARAMS = {"fbclid", "gclid", "utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"}
_MONTHS = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7,
    "july": 7, "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
}


def canonicalise_url(url: str) -> str:
    parts = urlsplit(url.strip())
    clean_query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if k.lower() not in TRACKING_PARAMS]
    path = re.sub(r"/{2,}", "/", parts.path or "/")
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, urlencode(clean_query, doseq=True), ""))


def clean_text(text: str) -> str:
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    lines = [line for line in lines if line and len(line) > 1]
    return "\n".join(lines)


def _parse_date_candidate(value: str) -> str | None:
    """Parse common Indian-bank document date formats without guessing ambiguous month/day."""
    candidate = re.sub(r"\s+", " ", value.strip().strip(".,;:()"))
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%d %B %Y", "%d %b %Y"):
        try:
            return datetime.strptime(candidate, fmt).date().isoformat()
        except ValueError:
            continue
    month_match = re.fullmatch(r"(\d{1,2})\s+([A-Za-z]+),?\s+(\d{4})", candidate)
    if month_match:
        day, month_text, year = month_match.groups()
        month = _MONTHS.get(month_text.lower())
        if month:
            try:
                return date(int(year), month, int(day)).isoformat()
            except ValueError:
                return None
    return None


def _extract_date(text: str, *, end: bool = False) -> str | None:
    if end:
        label = r"(?:valid\s+(?:up\s+to|until|till|through)|effective\s+until|expires?\s+on)"
    else:
        label = r"(?:effective\s+(?:from|w\.?e\.?f\.?|on)|with\s+effect\s+from|applicable\s+from|valid\s+from)"
    date_pattern = (
        r"(\d{4}-\d{1,2}-\d{1,2}|\d{1,2}[/. -]\d{1,2}[/. -]\d{4}|"
        r"\d{1,2}\s+[A-Za-z]{3,9},?\s+\d{4})"
    )
    match = re.search(label + r"\s*[:,-]?\s*" + date_pattern, text, re.I)
    return _parse_date_candidate(match.group(1)) if match else None


def metadata_from_text(url: str, title: str, text: str, *, page_count: int | None = None,
                       table_count: int | None = None) -> dict:
    lower = f"{url} {title} {text[:12000]}".lower()
    if "discontinued for incremental sourcing" in lower:
        status = "marked_discontinued"
    elif re.search(r"\b(withdrawn|withdrawal notice)\b", lower):
        status = "withdrawn"
    else:
        # A legacy marker or old path is not enough to establish applicability.
        status = "unknown"

    explicit_family = re.search(r"(?:product|account)\s+family\s*[:=-]\s*([A-Za-z0-9 _-]{2,80})", text, re.I)
    explicit_variant = re.search(r"(?:product|account)\s+variant\s*[:=-]\s*([A-Za-z0-9 _-]{2,80})", text, re.I)
    explicit_cohort = re.search(r"(?:customer|account\s+holder)\s+cohort\s*[:=-]\s*([A-Za-z0-9 _-]{2,80})", text, re.I)
    effective_from = _extract_date(text)
    effective_to = _extract_date(text, end=True)
    source_type = "pdf" if url.lower().split("?", 1)[0].endswith(".pdf") else "web_page"
    has_explicit_scope = bool(explicit_family or explicit_variant or explicit_cohort)
    has_dates = bool(effective_from or effective_to)
    return {
        "source_type": source_type,
        "status": status,
        "product_family": explicit_family.group(1).strip() if explicit_family else None,
        "product_variant": explicit_variant.group(1).strip() if explicit_variant else None,
        "customer_cohort": explicit_cohort.group(1).strip() if explicit_cohort else None,
        "effective_from": effective_from,
        "effective_to": effective_to,
        "superseded_by": None,
        # Precedence must be supplied/approved by the bank; it is never inferred here.
        "precedence_rank": None,
        "facts": {},
        "metadata_confidence": "medium" if (has_explicit_scope or has_dates) else "low",
        "page_count": page_count,
        "table_count": table_count or 0,
    }


def parse_html(raw: bytes, url: str) -> ParsedDocument:
    soup = BeautifulSoup(raw, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "header", "footer", "nav"]):
        tag.decompose()
    title = soup.title.get_text(" ", strip=True) if soup.title else url
    main = soup.find("main") or soup.find("article") or soup.body or soup
    text = clean_text(main.get_text("\n", strip=True))
    metadata = metadata_from_text(url, title, text)
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return ParsedDocument(title[:500], text, "html", "unknown", metadata, digest)


def _extract_pdf_tables(page) -> list[str]:
    """Render detected PDF tables as stable row text, preserving row/column order."""
    if not hasattr(page, "find_tables"):
        return []
    try:
        found = page.find_tables()
        tables = getattr(found, "tables", []) or []
    except Exception:
        return []
    rendered: list[str] = []
    for table_index, table in enumerate(tables, start=1):
        try:
            rows = table.extract() or []
        except Exception:
            continue
        clean_rows = []
        for row in rows:
            cells = [re.sub(r"\s+", " ", str(cell or "")).strip() for cell in row]
            cells = [cell for cell in cells if cell]
            if cells:
                clean_rows.append(" | ".join(cells))
        if clean_rows:
            rendered.append(f"[PDF TABLE {table_index}]\n" + "\n".join(clean_rows))
    return rendered


def parse_pdf(raw: bytes, url: str) -> ParsedDocument:
    import fitz

    doc = fitz.open(stream=raw, filetype="pdf")
    pieces: list[str] = []
    table_count = 0
    try:
        for page_index, page in enumerate(doc, start=1):
            page_text = clean_text(page.get_text("text"))
            table_text = _extract_pdf_tables(page)
            table_count += len(table_text)
            page_parts = [f"[PDF page {page_index}]"]
            if page_text:
                page_parts.append(page_text)
            page_parts.extend(table_text)
            if len(page_parts) > 1:
                pieces.append("\n".join(page_parts))
        text = clean_text("\n".join(pieces))
        if not text:
            raise ValueError("PDF contains no extractable text; scanned PDFs need an approved OCR process")
        title = doc.metadata.get("title") or Path(urlsplit(url).path).name or "PDF document"
        metadata = metadata_from_text(url, title, text, page_count=len(doc), table_count=table_count)
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        return ParsedDocument(title[:500], text, "pdf", "unknown", metadata, digest)
    finally:
        doc.close()


def parse_response(raw: bytes, content_type: str, url: str) -> ParsedDocument:
    ctype = content_type.lower()
    path = urlsplit(url).path.lower()
    if "pdf" in ctype or path.endswith(".pdf"):
        return parse_pdf(raw, url)
    if "html" in ctype or "text" in ctype or not ctype:
        return parse_html(raw, url)
    raise ValueError(f"Unsupported content type: {content_type}")


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 120) -> list[str]:
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("chunk_size must be positive and overlap must be between zero and chunk_size")
    paragraphs = [p.strip() for p in re.split(r"\n{1,}", text) if p.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        if len(current) + len(paragraph) + 1 <= chunk_size:
            current = f"{current}\n{paragraph}" if current else paragraph
            continue
        if current:
            chunks.append(current)
        if len(paragraph) > chunk_size:
            start = 0
            while start < len(paragraph):
                piece = paragraph[start:start + chunk_size]
                if piece.strip():
                    chunks.append(piece)
                start += chunk_size - overlap
            current = ""
        else:
            tail = current[-overlap:] if current and overlap else ""
            current = f"{tail}\n{paragraph}".strip()
    if current:
        chunks.append(current)
    return chunks
