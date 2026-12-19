import json
import httpx
import pytest
from app.services.crawler import AllowListPolicy, Crawler
from app.models import Document, CrawlRun
from sqlalchemy import select
from app.db import SessionLocal


def policy(tmp_path, approved=True, exclusions=None):
    file = tmp_path / "allowlist.json"
    scope = [{"host": "bank.example", "path_prefixes": ["/"]}] if approved else []
    file.write_text(json.dumps({"version": 1, "approved_scopes": scope, "exclusions": exclusions or []}))
    return AllowListPolicy(file)

@pytest.mark.asyncio
async def test_crawler_fails_closed_when_no_scope(tmp_path):
    p = policy(tmp_path, approved=False)
    c = Crawler(policy=p)
    db = SessionLocal()
    try:
        result = await c.crawl(db)
        db.commit()
        assert result["status"] == "blocked_no_authorisation"
        assert result["fetched"] == 0
    finally:
        db.close()

@pytest.mark.asyncio
async def test_sitemap_crawl_indexes_authorised_page(tmp_path):
    p = policy(tmp_path)
    def handler(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /\nSitemap: https://bank.example/sitemap.xml")
        if request.url.path == "/sitemap.xml":
            return httpx.Response(200, headers={"content-type":"application/xml"}, text='<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://bank.example/fees</loc></url></urlset>')
        if request.url.path == "/fees":
            return httpx.Response(200, headers={"content-type":"text/html"}, text="<html><title>Approved fee test</title><main><p>Authorised test source has a sample value.</p></main></html>")
        return httpx.Response(404)
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=False)
    crawler = Crawler(policy=p, client=client)
    db = SessionLocal()
    try:
        result = await crawler.crawl(db)
        db.commit()
        assert result["status"] == "success"
        assert result["fetched"] == 1
        docs = db.scalars(select(Document).where(Document.canonical_url == "https://bank.example/fees")).all()
        assert len(docs) == 1
    finally:
        db.close(); await client.aclose()

@pytest.mark.asyncio
async def test_crawler_blocks_off_allowlist_redirect(tmp_path):
    p = policy(tmp_path)
    def handler(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /\nSitemap: https://bank.example/sitemap.xml")
        if request.url.path == "/sitemap.xml":
            return httpx.Response(200, headers={"content-type":"application/xml"}, text='<urlset><url><loc>https://bank.example/go</loc></url></urlset>')
        if request.url.path == "/go":
            return httpx.Response(302, headers={"location":"https://evil.example/collect"})
        raise AssertionError("off-allowlist redirect target must never be requested")
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=False)
    crawler = Crawler(policy=p, client=client)
    db = SessionLocal()
    try:
        result = await crawler.crawl(db)
        db.commit()
        assert result["held"] == 1
        assert result["fetched"] == 0
    finally:
        db.close(); await client.aclose()

@pytest.mark.asyncio
async def test_policy_exclusion_overrides_approved_scope(tmp_path):
    p = policy(tmp_path, exclusions=["/private/"])
    assert p.is_allowed("https://bank.example/public")[0]
    allowed, reason = p.is_allowed("https://bank.example/private/customer")
    assert not allowed and "Excluded" in reason


@pytest.mark.asyncio
async def test_crawler_does_not_fetch_robots_disallowed_page(tmp_path):
    p = policy(tmp_path)
    fetched_pages = []
    def handler(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nDisallow: /private")
        if request.url.path == "/sitemap.xml":
            return httpx.Response(200, headers={"content-type":"application/xml"}, text='<urlset><url><loc>https://bank.example/private/fees</loc></url></urlset>')
        if request.url.path.startswith("/private"):
            fetched_pages.append(request.url.path)
            return httpx.Response(200, headers={"content-type":"text/html"}, text="should never be fetched")
        return httpx.Response(404)
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=False)
    crawler = Crawler(policy=p, client=client)
    db = SessionLocal()
    try:
        result = await crawler.crawl(db)
        db.commit()
        assert result["fetched"] == 0
        assert result["held"] == 1
        assert fetched_pages == []
    finally:
        db.close(); await client.aclose()


def test_allowlist_path_prefix_uses_segment_boundaries_and_blocks_traversal(tmp_path):
    file = tmp_path / "allowlist.json"
    file.write_text(json.dumps({"approved_scopes":[{"host":"bank.example","path_prefixes":["/approved"]}],"exclusions":[]}))
    policy = AllowListPolicy(file)
    assert policy.is_allowed("https://bank.example/approved/fees")[0]
    assert not policy.is_allowed("https://bank.example/approved-old/fees")[0]
    assert not policy.is_allowed("https://bank.example/approved/../private")[0]
    assert not policy.is_allowed("https://bank.example:8443/approved/fees")[0]


@pytest.mark.asyncio
async def test_missing_sitemap_does_not_mark_refresh_success_or_replace_index(tmp_path):
    from app.models import AppState, IndexGeneration
    from app.services.knowledge import ensure_initial_generation
    p = policy(tmp_path)
    def handler(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\\nAllow: /")
        if request.url.path == "/sitemap.xml":
            return httpx.Response(404)
        raise AssertionError("No content URL should be fetched without sitemap discovery")
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=False)
    crawler = Crawler(policy=p, client=client)
    db = SessionLocal()
    try:
        original_generation_id = ensure_initial_generation(db)
        db.commit()
        result = await crawler.crawl(db)
        db.commit()
        state = db.get(AppState, 1)
        assert result["status"] == "failed_no_sitemap_candidates"
        assert result["failures"] == 1
        assert state.current_generation_id == original_generation_id
    finally:
        db.close(); await client.aclose()


@pytest.mark.asyncio
async def test_narrow_approved_path_can_read_host_robots_and_sitemap_but_only_fetch_scope(tmp_path):
    file = tmp_path / "allowlist.json"
    file.write_text(json.dumps({"approved_scopes":[{"host":"bank.example","path_prefixes":["/public"]}],"exclusions":[]}))
    p = AllowListPolicy(file)
    requested_content = []
    def handler(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\\nAllow: /\\nSitemap: https://bank.example/sitemap.xml")
        if request.url.path == "/sitemap.xml":
            return httpx.Response(200, headers={"content-type":"application/xml"}, text='<urlset><url><loc>https://bank.example/public/fees</loc></url><url><loc>https://bank.example/private/account</loc></url></urlset>')
        requested_content.append(request.url.path)
        if request.url.path == "/public/fees":
            return httpx.Response(200, headers={"content-type":"text/html"}, text="<html><title>Public fees</title><main>Public test fee content</main></html>")
        raise AssertionError("A path outside the approved scope must not be fetched")
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=False)
    crawler = Crawler(policy=p, client=client)
    db = SessionLocal()
    try:
        result = await crawler.crawl(db)
        db.commit()
        assert result["status"] == "success"
        assert result["fetched"] == 1
        assert result["held"] == 1
        assert requested_content == ["/public/fees"]
    finally:
        db.close(); await client.aclose()


def test_crawler_requires_https_for_content_and_control_metadata(tmp_path):
    p = policy(tmp_path)
    assert not p.is_allowed("http://bank.example/fees")[0]
    assert not p.is_control_allowed("http://bank.example/robots.txt")[0]
    assert p.is_control_allowed("https://bank.example/robots.txt")[0]
