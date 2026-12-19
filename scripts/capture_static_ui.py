#!/usr/bin/env python3
"""Create honest static presentation renders from shipped HTML/CSS and live TestClient data.

This is not a browser screenshot or an end-to-end browser test. It uses the real FastAPI
TestClient response and the packaged UI styles so a submission deck can show the current
interface while clearly documenting the renderer limitation.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[1]
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["ADMIN_API_TOKEN"] = "local-static-capture-token"
os.environ["CRAWL_SCHEDULER_ENABLED"] = "false"
os.environ["ALLOWED_HOSTS"] = ""
os.environ["DEMO_SEED_ENABLED"] = "true"
os.environ["EMBEDDING_PROVIDER"] = "hashing"
sys.path.insert(0, str(ROOT / "backend"))

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402


def render_image(html: str, out_path: Path) -> None:
    from weasyprint import HTML
    import fitz

    out_path.parent.mkdir(parents=True, exist_ok=True)
    temp_pdf = out_path.with_suffix(".tmp.pdf")
    HTML(string=html, base_url=str(ROOT)).write_pdf(temp_pdf)
    pdf = fitz.open(temp_pdf)
    try:
        page = pdf.load_page(0)
        pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
        pix.save(out_path)
    finally:
        pdf.close()
        temp_pdf.unlink(missing_ok=True)


def build_demo_html(answer: dict) -> str:
    citations = answer.get("citations", [])
    citation_html = "".join(
        f'<article class="citation"><div class="citation-title">[{i}] {escape(item.get("title", "Source"))}</div>'
        f'<div class="source-url">{escape(item.get("url", ""))}</div>'
        f'<p>{escape(item.get("excerpt", "")[:260])}</p></article>'
        for i, item in enumerate(citations, 1)
    )
    answer_text = escape(answer.get("answer", "No answer returned."))
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>
    @page {{ size: 1440px 900px; margin:0; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; width:1440px; height:900px; overflow:hidden; background:#fbf9fd; color:#28173a; font-family:Inter,Arial,sans-serif; }}
    .top {{ height:70px; padding:0 86px; display:flex; align-items:center; justify-content:space-between; background:#fff; border-bottom:1px solid #eee5f3; }}
    .brand {{ font-size:19px; font-weight:800; letter-spacing:-.04em; }} .brand span {{ color:#68408b; }}
    .top-note {{ font-size:12px; font-weight:700; color:#583473; }}
    .page {{ height:830px; display:grid; grid-template-columns:610px 470px; gap:110px; padding:50px 100px 24px; align-items:start; }}
    .eyebrow {{ color:#dc6a14; font-size:11px; font-weight:800; letter-spacing:.17em; margin:8px 0 24px; }}
    h1 {{ margin:0 0 22px; color:#301545; font-size:62px; line-height:1.02; letter-spacing:-.055em; font-weight:800; }}
    h1 em {{ font-style:normal; color:#e8751d; }}
    .lede {{ max-width:580px; font-size:18px; line-height:1.55; color:#64566f; margin:0 0 24px; }}
    .pills {{ display:flex; gap:8px; flex-wrap:wrap; margin:22px 0; }}
    .pills span {{ border:1px solid #e6d9ee; background:#f6f0fa; color:#59356f; padding:9px 12px; border-radius:18px; font-size:11px; font-weight:700; }}
    .notice {{ margin:20px 0; border:1px solid #f3cda8; background:#fff6ee; color:#703a16; border-radius:13px; padding:15px 17px; }}
    .notice b {{ font-size:13px; }} .notice p {{ font-size:12px; line-height:1.5; margin:6px 0 0; }}
    .features {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-top:19px; }}
    .feature {{ background:#fff; border:1px solid #e9dfef; border-radius:13px; padding:13px; min-height:93px; }}
    .feature small {{ font-size:9px; font-weight:800; color:#dc6a14; letter-spacing:.1em; }}
    .feature b {{ display:block; color:#301545; font-size:14px; margin:7px 0 4px; }}
    .feature p {{ margin:0; color:#65576d; font-size:10px; line-height:1.4; }}
    .widget {{ height:700px; background:#fff; border:1px solid #e5dced; border-radius:20px; overflow:hidden; box-shadow:0 12px 30px #190a291c; }}
    .widget-head {{ background:#301545; color:white; padding:18px 20px; font-weight:800; font-size:17px; }}
    .widget-head small {{ display:block; font-size:10px; font-weight:400; color:#e6d8ef; margin-top:5px; }}
    .demo-bar {{ background:#fff2e8; color:#813900; padding:10px 15px; font-size:9px; font-weight:800; letter-spacing:.02em; }}
    .widget-body {{ padding:15px; }}
    .langs {{ display:flex; gap:7px; margin-bottom:12px; }}
    .langs span {{ border:1px solid #e3d7ec; background:#f5eff9; color:#4c2c5c; border-radius:8px; padding:7px 11px; font-size:10px; }}
    .langs .active {{ background:#f0781b; color:white; border-color:#f0781b; }}
    .question {{ background:#4f2670; color:#fff; border-radius:12px; margin:11px 0; margin-left:40px; padding:11px 13px; font-size:11px; line-height:1.45; }}
    .answer {{ background:#f5f1f8; color:#28173a; border-radius:12px; padding:12px; font-size:10px; line-height:1.45; max-height:170px; overflow:hidden; white-space:pre-wrap; }}
    .citations {{ margin-top:10px; max-height:240px; overflow:hidden; }}
    .citation {{ border:1px solid #eadff1; border-radius:10px; padding:10px; margin:8px 0; background:#fff; }}
    .citation-title {{ font-weight:800; font-size:10px; color:#301545; }}
    .source-url {{ font-size:8px; color:#6a5c73; margin-top:4px; overflow-wrap:anywhere; }}
    .citation p {{ font-size:9px; line-height:1.4; color:#5c5362; margin:5px 0 0; }}
    .widget-input {{ margin:8px 15px 0; border:1px solid #d7c7e2; border-radius:11px; color:#8a8090; padding:12px; font-size:10px; }}
    .widget-foot {{ padding:10px 16px; font-size:9px; line-height:1.4; color:#766a7d; }}
    .capture {{ position:absolute; left:100px; bottom:14px; font-size:8px; color:#8b7d92; font-weight:800; letter-spacing:.08em; }}
    </style></head><body>
    <header class="top"><div class="brand">AU <span>Compass</span></div><div class="top-note">Local prototype · API /v1</div></header>
    <main class="page"><section>
      <div class="eyebrow">AUREKA 2026 · UC1 AI DISCOVERY CHALLENGE</div>
      <h1>Find the answer.<br><em>See the evidence.</em></h1>
      <p class="lede">A local, Python-first conversational banking information search prototype with hybrid retrieval, citation checks, language-aware queries and controlled abstention.</p>
      <div class="pills"><span>FastAPI</span><span>Hybrid retrieval</span><span>English · Hindi · Hinglish</span><span>Voice input</span></div>
      <div class="notice"><b>Prototype data warning</b><p>This preview uses fictional synthetic test content only. It does not contain AU Bank terms, fees, rates or policies. Live crawling remains default-deny.</p></div>
      <div class="features">
        <article class="feature"><small>01 · DISCOVER</small><b>Ask naturally</b><p>Type or speak; review a transcript before sending.</p></article>
        <article class="feature"><small>02 · VERIFY</small><b>Evidence first</b><p>Retrieved evidence and citation references checked before return.</p></article>
        <article class="feature"><small>03 · GOVERN</small><b>Know when to stop</b><p>Weak evidence, secrets and transaction requests trigger safe responses.</p></article>
        <article class="feature"><small>04 · OPERATE</small><b>Refresh with control</b><p>Audited index generations, status visibility and rollback.</p></article>
      </div>
    </section>
    <aside class="widget"><div class="widget-head">AU Compass<small>Evidence-first banking information discovery</small></div>
      <div class="demo-bar">SYNTHETIC DEMO CONTENT · NOT AU BANK PRODUCT TERMS OR FEES</div>
      <div class="widget-body"><div class="langs"><span class="active">EN</span><span>हिं</span><span>Hinglish</span></div>
        <div class="question">What is the monthly service charge for Demo Savings Account Alpha?</div>
        <div class="answer">{answer_text}</div><div class="citations">{citation_html}</div>
      </div>
      <div class="widget-input">Ask or speak…　　　　　　　　　🎙　Send</div>
      <div class="widget-foot">General information only. No transactions, account access or personal financial advice. Speech input depends on browser support.</div>
    </aside></main>
    <div class="capture">STATIC UI RENDER · API ANSWER FROM FASTAPI TESTCLIENT · NOT A BROWSER SCREENSHOT</div>
    </body></html>"""


def build_admin_html(status: dict, sources: dict) -> str:
    css = (ROOT / "frontend/demo/assets/site.css").read_text(encoding="utf-8")
    status_json = escape(json.dumps(status, indent=2, ensure_ascii=False))
    source_rows = "".join(
        f'<div class="table-row">{escape(row.get("title", "Source"))} · synthetic={row.get("synthetic")} · active={row.get("active")}</div>'
        for row in sources.get("sources", [])[:6]
    )
    allowlist = status.get("allowlist", {})
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>
    @page {{ size: 1440px 900px; margin:0; }}
    {css}
    body {{ height:900px; overflow:hidden; }}
    .admin-shell {{ max-width:1320px; padding:35px 38px 16px; }}
    .admin-shell h1 {{ font-size:48px; margin:8px 0 10px; }}
    .admin-shell .lede {{ margin:0 0 14px; max-width:1040px; font-size:14px; }}
    .admin-shell .notice {{ margin:10px 0 15px; padding:12px 16px; }}
    .admin-grid {{ display:grid; grid-template-columns: 1fr 1fr; gap:18px; }}
    .panel-card {{ padding:16px; }}
    .panel-card pre {{ max-height:290px; overflow:hidden; font-size:10px; }}
    .panel-card h2 {{ font-size:17px; margin:0 0 9px; }}
    .panel-card .table-row {{ padding:7px 4px; font-size:11px; }}
    .panel-card .actions {{ gap:8px; margin:10px 0; }}
    .panel-card button {{ padding:8px 10px; font-size:10px; }}
    .warning {{ font-size:10px; padding:9px; margin-top:8px; }}
    .capture-label {{ position:static; margin-top:12px; text-align:right; color:#8b7d92; font-size:9px; font-weight:700; letter-spacing:.08em; }}
    </style></head><body><header class="top"><div class="wordmark">AU <span>Compass</span> · Admin</div><a>Operations · local prototype</a></header>
    <main class="admin-shell"><div class="eyebrow">KNOWLEDGE OPERATIONS</div><h1>Refresh, inspect, roll back.</h1>
    <p class="lede">Audit the local knowledge index, source status and refresh runs. External crawling remains off until written host/path approval is configured.</p>
    <section class="notice"><strong>Default-deny crawl policy</strong><p>Approved scopes: {len(allowlist.get('approved_scopes', []))}. The included allow-list is empty, so the refresh endpoint makes zero external website requests.</p></section>
    <div class="admin-grid"><section class="panel-card"><h2>Current status · live API payload</h2><pre>{status_json}</pre></section>
    <section class="panel-card"><h2>Indexed demo sources</h2>{source_rows}<p class="muted">All listed demo sources are fictional and flagged synthetic. No AU Bank data is loaded.</p>
    <h2>Operator controls</h2><div class="actions"><button>Run refresh now (protected)</button><button>Rollback generation</button></div>
    <div class="warning">Prototype auth uses one local bearer token. Production requires bank SSO, RBAC/MFA and second-person approval for allow-list changes.</div></section></div>
    <div class="capture-label">STATIC ADMIN RENDER · STATUS/SOURCES FROM FASTAPI TESTCLIENT · NOT A BROWSER SCREENSHOT</div></main></body></html>"""


def main() -> None:
    out_dir = ROOT / "evidence" / "screenshots"
    with TestClient(app) as client:
        chat = client.post("/v1/chat", json={
            "message": "What is the monthly service charge for Demo Savings Account Alpha?",
            "language": "en",
        })
        chat.raise_for_status()
        answer = chat.json()
        auth = {"Authorization": "Bearer local-static-capture-token"}
        status = client.get("/v1/admin/status", headers=auth)
        status.raise_for_status()
        sources = client.get("/v1/admin/sources", headers=auth)
        sources.raise_for_status()
        refresh = client.post("/v1/admin/refresh", headers=auth)
        refresh.raise_for_status()
        captures = {
            "chat": answer,
            "admin_status": status.json(),
            "sources": sources.json(),
            "refresh": refresh.json(),
        }
        (ROOT / "evidence" / "demo_walkthrough_results.json").write_text(
            json.dumps(captures, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        render_image(build_demo_html(answer), out_dir / "demo_static_render.png")
        render_image(build_admin_html(status.json(), sources.json()), out_dir / "admin_static_render.png")
        print(json.dumps({
            "chat_action": answer.get("action"),
            "citation_count": len(answer.get("citations", [])),
            "synthetic_demo": answer.get("synthetic_demo"),
            "approved_scope_count": len(status.json().get("allowlist", {}).get("approved_scopes", [])),
            "refresh_status": refresh.json().get("status"),
            "outputs": [str(out_dir / "demo_static_render.png"), str(out_dir / "admin_static_render.png")],
            "caveat": "Static render; the response payload is from FastAPI TestClient; not browser end-to-end evidence.",
        }, indent=2))


if __name__ == "__main__":
    main()
