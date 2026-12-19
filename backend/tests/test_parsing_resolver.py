from app.services.parsing import canonicalise_url, chunk_text, parse_html
from app.services.resolver import detect_conflicts, resolve_applicability


def test_canonical_url_removes_tracking_and_fragment():
    assert canonicalise_url("https://bank.example/a?utm_source=x&id=3#part") == "https://bank.example/a?id=3"


def test_chunker_produces_overlapping_chunks():
    text = "\n".join([f"Paragraph {i} with some explanatory words." for i in range(90)])
    chunks = chunk_text(text, chunk_size=300, overlap=50)
    assert len(chunks) > 2
    assert all(chunks)


def test_html_parser_removes_navigation_noise():
    raw = b"<html><head><title>Fees</title></head><body><nav>Menu</nav><main><h1>Fees</h1><p>Monthly fee details</p></main><script>bad()</script></body></html>"
    parsed = parse_html(raw, "https://bank.example/fees")
    assert parsed.title == "Fees"
    assert "Monthly fee details" in parsed.text
    assert "Menu" not in parsed.text
    assert "bad()" not in parsed.text


def test_variant_differences_are_not_conflicts():
    records = [
        {"url": "a", "metadata": {"product_family": "savings", "product_variant": "alpha", "customer_cohort": "new", "facts": {"fee": "2"}}},
        {"url": "b", "metadata": {"product_family": "savings", "product_variant": "beta", "customer_cohort": "new", "facts": {"fee": "3"}}},
    ]
    assert detect_conflicts(records) == []


def test_same_scope_different_fact_is_a_conflict():
    records = [
        {"url": "a", "metadata": {"product_family": "savings", "product_variant": "alpha", "customer_cohort": "new", "facts": {"fee": "2"}}},
        {"url": "b", "metadata": {"product_family": "savings", "product_variant": "alpha", "customer_cohort": "new", "facts": {"fee": "3"}}},
    ]
    assert detect_conflicts(records) == [("a", "b", "fee")]


def test_marked_discontinued_is_not_discarded_or_assumed_valid():
    source = {"url": "demo://legacy", "metadata": {"status": "marked_discontinued"}}
    resolved = resolve_applicability([source])
    assert resolved.documents == [source]
    assert any("bank confirmation" in warning for warning in resolved.warnings)


def test_marked_discontinued_status_survives_legacy_path():
    from app.services.parsing import metadata_from_text
    metadata = metadata_from_text("https://bank.example/old/fee.pdf", "Legacy fee schedule",
        "The document is marked discontinued for incremental sourcing.")
    assert metadata["status"] == "marked_discontinued"


def test_pdf_parser_extracts_selectable_text():
    import fitz
    from app.services.parsing import parse_pdf
    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "Official approved fee schedule sample text")
    payload = pdf.tobytes()
    pdf.close()
    parsed = parse_pdf(payload, "https://bank.example/sample.pdf")
    assert "approved fee schedule" in parsed.text.lower()
    assert parsed.source_type == "pdf"
