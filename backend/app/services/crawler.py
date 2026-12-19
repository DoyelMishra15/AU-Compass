import asyncio
import fnmatch
import ipaddress
import json
import re
import socket
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
from urllib.robotparser import RobotFileParser
import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..config import PROJECT_ROOT, get_settings
from ..models import CrawlItem, CrawlRun, Document, DocumentVersion
from .knowledge import create_generation, promote_generation, add_document
from .parsing import canonicalise_url, parse_response

@dataclass
class Scope:
    host: str
    path_prefixes: list[str]

def _safe_decoded_path(raw_path: str) -> tuple[str | None, str | None]:
    """Return a repeatedly decoded path or a fail-closed validation reason."""
    raw_path = raw_path or "/"
    if re.search(r"%(?![0-9a-f]{2})", raw_path, re.I):
        return None, "Malformed URL path encoding"
    if re.search(r"%(?:2f|5c)", raw_path, re.I):
        return None, "Encoded path separators are not allowed"
    path = raw_path
    try:
        for _ in range(3):
            decoded = unquote(path, errors="strict")
            if decoded == path:
                break
            path = decoded
    except (UnicodeDecodeError, ValueError):
        return None, "Malformed URL path encoding"
    if "\\" in path or "\x00" in path:
        return None, "Backslashes and null bytes are not allowed in URL paths"
    if any(segment in (".", "..") for segment in path.split("/") if segment):
        return None, "Path traversal segments are not allowed"
    return path, None


class AllowListPolicy:
    def __init__(self, config_path: str | Path | None = None, env_hosts: list[str] | None = None):
        self.config_path = Path(config_path or PROJECT_ROOT / "config" / "allowlist.json")
        self.env_hosts = env_hosts or []
        try:
            self.data = json.loads(self.config_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            self.data = {"approved_scopes": [], "exclusions": []}
        scopes = self.data.get("approved_scopes", [])
        for host in self.env_hosts:
            scopes.append({"host": host, "path_prefixes": ["/"]})
        self.scopes = [Scope(s["host"].lower().strip(), s.get("path_prefixes", ["/"])) for s in scopes if s.get("host")]
        self.exclusions = self.data.get("exclusions", [])
        self.version = int(self.data.get("version", 1))

    def is_allowed(self, url: str) -> tuple[bool, str]:
        parts = urlsplit(url)
        if parts.scheme != "https" or not parts.hostname:
            return False, "Only absolute HTTPS URLs are eligible for banking content"
        host = parts.hostname.lower()
        try:
            literal_ip = ipaddress.ip_address(host)
            if not literal_ip.is_global:
                return False, "Non-public IP destinations are not allowed"
        except ValueError:
            pass
        try:
            port = parts.port
        except ValueError:
            return False, "Invalid URL port"
        if (parts.scheme == "https" and port not in (None, 443)) or (parts.scheme == "http" and port not in (None, 80)):
            return False, "Non-standard ports require an explicit security review"
        if parts.username or parts.password:
            return False, "URLs containing user information are not allowed"
        path, path_error = _safe_decoded_path(parts.path)
        if path_error:
            return False, path_error

        def matches_path(candidate: str, prefix: str) -> bool:
            if any(char in prefix for char in "*?[]"):
                return fnmatch.fnmatch(candidate, prefix)
            clean_prefix = prefix.rstrip("/") or "/"
            return clean_prefix == "/" or candidate == clean_prefix or candidate.startswith(clean_prefix + "/")

        for pattern in self.exclusions:
            if matches_path(path, pattern):
                return False, f"Excluded path pattern: {pattern}"
        for scope in self.scopes:
            if host == scope.host:
                if any(matches_path(path, prefix) for prefix in scope.path_prefixes):
                    return True, "Approved host/path scope"
        return False, "Host/path is not on the approved allow-list (default deny)"

    def is_control_allowed(self, url: str) -> tuple[bool, str]:
        """Permit robots/sitemap metadata on an already approved host; page paths remain separately gated."""
        parts = urlsplit(url)
        if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
            return False, "Crawler metadata endpoints must use HTTPS and contain no user information"
        try:
            port = parts.port
        except ValueError:
            return False, "Invalid URL port"
        if (parts.scheme == "https" and port not in (None, 443)) or (parts.scheme == "http" and port not in (None, 80)):
            return False, "Non-standard control endpoint port"
        if parts.hostname.lower() not in {scope.host for scope in self.scopes}:
            return False, "Control endpoint host is not approved"
        path, path_error = _safe_decoded_path(parts.path)
        if path_error:
            return False, path_error
        path = path.lower()
        basename = path.rsplit("/", 1)[-1]
        if basename == "robots.txt" or (basename.endswith(".xml") and "sitemap" in basename):
            return True, "Approved-host crawler metadata endpoint"
        return False, "Only robots.txt and sitemap XML are crawler metadata endpoints"

    def summary(self) -> dict:
        return {"version": self.version, "approved_scopes": [{"host": s.host, "path_prefixes": s.path_prefixes} for s in self.scopes], "exclusions": self.exclusions}

class Crawler:
    def __init__(self, policy: AllowListPolicy | None = None, client: httpx.AsyncClient | None = None,
                 verify_public_destination: bool | None = None):
        settings = get_settings()
        self.settings = settings
        self.policy = policy or AllowListPolicy(env_hosts=settings.host_allowlist)
        self.client = client
        # Injected MockTransport clients are used by the isolated test suite. The live
        # application uses the default client and performs DNS/IP validation by default.
        self.verify_public_destination = (client is None) if verify_public_destination is None else verify_public_destination
        self._destination_cache: dict[str, tuple[float, bool, str]] = {}
        self._robots: dict[str, RobotFileParser] = {}
        self._robots_errors: dict[str, str] = {}

    async def _public_destination(self, url: str) -> tuple[bool, str]:
        """Fail closed if an approved hostname resolves to loopback/private/reserved IPs."""
        host = (urlsplit(url).hostname or "").lower()
        if not host:
            return False, "URL has no hostname"
        cached = self._destination_cache.get(host)
        if cached and time.monotonic() - cached[0] < 60:
            return cached[1], cached[2]
        try:
            try:
                addresses = [ipaddress.ip_address(host)]
            except ValueError:
                records = await asyncio.to_thread(socket.getaddrinfo, host, 443, 0, socket.SOCK_STREAM)
                addresses = sorted({ipaddress.ip_address(record[4][0]) for record in records}, key=str)
            if not addresses:
                raise OSError("DNS returned no addresses")
            non_public = [str(address) for address in addresses if not address.is_global]
            if non_public:
                ok, reason = False, "Hostname resolves to a non-public IP address; request blocked"
            else:
                ok, reason = True, "All resolved addresses are globally routable"
        except (OSError, ValueError, socket.gaierror):
            ok, reason = False, "Hostname could not be resolved safely; request blocked"
        self._destination_cache[host] = (time.monotonic(), ok, reason)
        return ok, reason

    async def _get_client(self):
        if self.client:
            return self.client
        return httpx.AsyncClient(timeout=self.settings.crawl_timeout_seconds, follow_redirects=False,
                                 headers={"User-Agent": self.settings.crawl_user_agent})

    async def _load_robots(self, client: httpx.AsyncClient, base_url: str) -> RobotFileParser | None:
        parts = urlsplit(base_url)
        origin = f"{parts.scheme}://{parts.netloc}"
        if origin in self._robots:
            return self._robots[origin]
        robots_url = origin + "/robots.txt"
        allowed, reason = self.policy.is_control_allowed(robots_url)
        if not allowed:
            self._robots_errors[origin] = reason
            return None
        try:
            response = await client.get(robots_url)
            if response.status_code != 200:
                self._robots_errors[origin] = f"robots.txt returned {response.status_code}; fail closed"
                return None
            parser = RobotFileParser()
            parser.set_url(robots_url)
            parser.parse(response.text.splitlines())
            self._robots[origin] = parser
            return parser
        except Exception as exc:
            self._robots_errors[origin] = f"robots.txt unavailable; fail closed: {type(exc).__name__}"
            return None

    async def _request_allowlisted(self, client: httpx.AsyncClient, url: str, *, check_robots: bool = True, allow_control: bool = False, headers: dict | None = None) -> tuple[httpx.Response | None, str, str]:
        current = canonicalise_url(url)
        for _ in range(6):
            allowed, reason = self.policy.is_allowed(current)
            if not allowed and allow_control:
                allowed, reason = self.policy.is_control_allowed(current)
            if not allowed:
                return None, current, reason
            if self.verify_public_destination:
                public_ok, public_reason = await self._public_destination(current)
                if not public_ok:
                    return None, current, public_reason
            if check_robots:
                robots = await self._load_robots(client, current)
                if robots is None:
                    return None, current, self._robots_errors.get(f"{urlsplit(current).scheme}://{urlsplit(current).netloc}", "robots.txt could not be checked")
                if not robots.can_fetch(self.settings.crawl_user_agent, current):
                    return None, current, "Disallowed by robots.txt"
            response = await client.get(current, headers=headers)
            if response.status_code in (301, 302, 303, 307, 308):
                location = response.headers.get("location")
                if not location:
                    return None, current, "Redirect had no Location header"
                next_url = canonicalise_url(urljoin(current, location))
                ok, why = self.policy.is_allowed(next_url)
                if not ok and allow_control:
                    ok, why = self.policy.is_control_allowed(next_url)
                if not ok:
                    return None, next_url, f"Redirect blocked: {why}"
                current = next_url
                continue
            return response, current, ""
        return None, current, "Redirect limit exceeded"

    async def _discover_sitemaps(self, client: httpx.AsyncClient, host: str) -> tuple[list[str], int]:
        robots_url = f"https://{host}/robots.txt"
        response, _, reason = await self._request_allowlisted(client, robots_url, check_robots=False, allow_control=True)
        if response is None or response.status_code >= 400:
            return [], 0
        sitemap_urls = re.findall(r"(?im)^\s*sitemap\s*:\s*(\S+)\s*$", response.text)
        if not sitemap_urls:
            candidate = "https://" + host + "/sitemap.xml"
            sitemap_urls = [candidate]
        found: list[str] = []
        requested = 0
        queue = list(sitemap_urls)
        seen_sitemaps = set()
        while queue and requested < 30:
            sitemap = queue.pop(0)
            if sitemap in seen_sitemaps:
                continue
            seen_sitemaps.add(sitemap)
            allowed, _ = self.policy.is_control_allowed(sitemap)
            if not allowed:
                continue
            response, final_url, _ = await self._request_allowlisted(client, sitemap, check_robots=False, allow_control=True)
            requested += 1
            if response is None or response.status_code >= 400 or len(response.content) > 5_000_000:
                continue
            try:
                import xml.etree.ElementTree as ET
                root = ET.fromstring(response.content)
                for loc in root.findall(".//{*}loc"):
                    value = (loc.text or "").strip()
                    if not value:
                        continue
                    if value.lower().endswith(".xml") or "sitemap" in value.lower():
                        if len(queue) < 100:
                            queue.append(value)
                    else:
                        found.append(value)
            except ET.ParseError:
                continue
        # Return unique candidates; their actual content fetch still passes the full policy + robots gate.
        return list(dict.fromkeys(found))[:self.settings.crawl_max_pages], requested

    async def crawl(self, db: Session) -> dict:
        run = CrawlRun(status="running")
        db.add(run)
        db.flush()
        generation = create_generation(db, f"Crawler refresh run {run.id}")
        if not self.policy.scopes:
            run.status = "blocked_no_authorisation"
            run.completed_at = datetime.now(timezone.utc)
            run.errors_json = [{"reason": "No approved host/path scopes configured; no external requests were made."}]
            generation.status = "discarded"
            db.flush()
            return self._summary(run)
        client = await self._get_client()
        owned_client = self.client is None
        try:
            candidates: list[str] = []
            for scope in self.policy.scopes:
                urls, _ = await self._discover_sitemaps(client, scope.host)
                candidates.extend(urls)
            candidates = list(dict.fromkeys(candidates))[:self.settings.crawl_max_pages]
            run.discovered_count = len(candidates)
            if not candidates:
                run.status = "failed_no_sitemap_candidates"
                run.failure_count = 1
                run.errors_json = [{"reason": "No sitemap URLs were discovered in the approved scope; the prior index was retained."}]
                run.completed_at = datetime.now(timezone.utc)
                generation.status = "discarded"
                db.flush()
                return self._summary(run)
            success = True
            for url in candidates:
                allowed, reason = self.policy.is_allowed(url)
                if not allowed:
                    run.held_count += 1
                    db.add(CrawlItem(run_id=run.id, url=url, status="held", reason=reason))
                    continue
                run.authorised_count += 1
                parsed_url = canonicalise_url(url)
                existing = db.scalar(select(Document).where(Document.canonical_url == parsed_url))
                last_version = None
                if existing:
                    last_version = db.scalar(select(DocumentVersion).where(DocumentVersion.document_id == existing.id).order_by(DocumentVersion.version.desc()))
                conditional = {}
                if last_version and last_version.etag:
                    conditional["If-None-Match"] = last_version.etag
                if last_version and last_version.last_modified:
                    conditional["If-Modified-Since"] = last_version.last_modified
                response, final_url, why = await self._request_allowlisted(client, parsed_url, headers=conditional)
                if response is None:
                    run.held_count += 1
                    success = False
                    db.add(CrawlItem(run_id=run.id, url=url, status="held", reason=why, canonical_url=final_url))
                    continue
                if response.status_code == 304:
                    run.unchanged_count += 1
                    db.add(CrawlItem(run_id=run.id, url=url, status="unchanged", canonical_url=final_url, http_status=304))
                    continue
                if response.status_code != 200:
                    run.failure_count += 1
                    success = False
                    db.add(CrawlItem(run_id=run.id, url=url, status="failed", reason=f"HTTP {response.status_code}", canonical_url=final_url, http_status=response.status_code))
                    continue
                if len(response.content) > self.settings.crawl_max_bytes:
                    run.failure_count += 1
                    success = False
                    db.add(CrawlItem(run_id=run.id, url=url, status="failed", reason="Response exceeded configured crawl size limit", canonical_url=final_url, http_status=response.status_code))
                    continue
                run.fetched_count += 1
                try:
                    parsed = parse_response(response.content, response.headers.get("content-type", ""), final_url)
                    _, chunks, status = add_document(db, url=final_url, title=parsed.title, text=parsed.text,
                        metadata=parsed.metadata, source_type=parsed.source_type, is_synthetic=False,
                        generation=generation, etag=response.headers.get("etag"),
                        last_modified=response.headers.get("last-modified"))
                    if status == "duplicate":
                        run.duplicate_count += 1
                    elif status == "unchanged":
                        run.unchanged_count += 1
                    else:
                        run.indexed_count += chunks
                    db.add(CrawlItem(run_id=run.id, url=url, status=status, canonical_url=final_url,
                                     content_hash=parsed.content_hash, http_status=response.status_code))
                except Exception as exc:
                    run.failure_count += 1
                    success = False
                    db.add(CrawlItem(run_id=run.id, url=url, status="failed", reason=f"Parse/index error: {type(exc).__name__}", canonical_url=final_url, http_status=response.status_code))
                if self.settings.crawl_delay_seconds > 0:
                    await asyncio.sleep(self.settings.crawl_delay_seconds)
            if success and (run.authorised_count > 0 or run.discovered_count == 0):
                promote_generation(db, generation)
                run.status = "success"
            else:
                generation.status = "discarded"
                run.status = "partial_not_promoted" if run.fetched_count or run.unchanged_count else "failed"
            run.completed_at = datetime.now(timezone.utc)
            db.flush()
            return self._summary(run)
        finally:
            if owned_client:
                await client.aclose()

    @staticmethod
    def _summary(run: CrawlRun) -> dict:
        return {"run_id": run.id, "status": run.status, "discovered": run.discovered_count,
                "authorised": run.authorised_count, "fetched": run.fetched_count,
                "indexed": run.indexed_count, "held": run.held_count,
                "failures": run.failure_count, "message": run.errors_json[0].get("reason") if run.errors_json else ""}
