from dataclasses import dataclass
from datetime import date
from typing import Any

@dataclass
class Resolution:
    documents: list[Any]
    warnings: list[str]
    conflict: bool = False
    needs_variant_clarification: bool = False


def _overlap(a: dict, b: dict) -> bool:
    a_start = _parse_date(a.get("effective_from")) or date.min
    b_start = _parse_date(b.get("effective_from")) or date.min
    a_end = _parse_date(a.get("effective_to")) or date.max
    b_end = _parse_date(b.get("effective_to")) or date.max
    return max(a_start, b_start) <= min(a_end, b_end)


def _parse_date(value):
    if not value:
        return None
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def detect_conflicts(records: list[dict]) -> list[tuple[str, str, str]]:
    """Compare only same variant/cohort/time scope; differing variants are not conflicts."""
    found = []
    for i, left in enumerate(records):
        lm = left.get("metadata", {})
        for right in records[i+1:]:
            rm = right.get("metadata", {})
            same_scope = (
                lm.get("product_family") == rm.get("product_family")
                and lm.get("product_variant") == rm.get("product_variant")
                and lm.get("customer_cohort") == rm.get("customer_cohort")
                and _overlap(lm, rm)
            )
            if not same_scope:
                continue
            lf = lm.get("facts", {})
            rf = rm.get("facts", {})
            for key in set(lf).intersection(rf):
                if str(lf[key]).strip() != str(rf[key]).strip():
                    found.append((str(left.get("url")), str(right.get("url")), key))
    return found


def resolve_applicability(documents: list[Any], requested_variant: str | None = None, requested_cohort: str | None = None) -> Resolution:
    warnings: list[str] = []
    selected = []
    variants_by_family: dict[str, set[str]] = {}
    for doc in documents:
        meta = doc.get("metadata", {})
        variant = meta.get("product_variant")
        family = meta.get("product_family") or "unknown"
        cohort = meta.get("customer_cohort")
        if variant:
            variants_by_family.setdefault(family, set()).add(variant)
        if requested_variant and variant and variant != requested_variant:
            continue
        if requested_cohort and cohort and cohort != requested_cohort:
            continue
        status = meta.get("status", "unknown")
        if status == "marked_discontinued":
            warnings.append("A source is marked 'discontinued for incremental sourcing'. The marker alone does not establish whether its terms apply to existing customers; bank confirmation is required.")
        if status in ("unknown", "withdrawn"):
            warnings.append(f"A source has status '{status}'. Applicability needs official confirmation.")
        selected.append(doc)
    needs_clarification = not requested_variant and any(len(variants) > 1 for variants in variants_by_family.values())
    if needs_clarification:
        warnings.append("The retrieved material covers multiple variants of the same product family. Ask the customer which variant they mean before stating variant-specific terms.")
    return Resolution(selected, list(dict.fromkeys(warnings)), False, needs_clarification)
