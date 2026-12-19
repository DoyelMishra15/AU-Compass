#!/usr/bin/env python3
"""Small local-only concurrency smoke test. Refuses non-loopback targets."""
import argparse
import asyncio
import statistics
import time
from urllib.parse import urlsplit
import httpx

async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--concurrency", type=int, default=10)
    parser.add_argument("--requests", type=int, default=40)
    args = parser.parse_args()
    host = urlsplit(args.base_url).hostname
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit("Safety stop: this helper only runs against a loopback/local service.")
    sem = asyncio.Semaphore(args.concurrency)
    timings, errors = [], 0
    async with httpx.AsyncClient(base_url=args.base_url, timeout=10) as client:
        async def one(i):
            nonlocal errors
            async with sem:
                start = time.perf_counter()
                try:
                    response = await client.post("/v1/chat", json={"message": "What is the monthly service charge for Demo Savings Account Alpha?", "language": "en"})
                    if response.status_code != 200:
                        errors += 1
                    else:
                        timings.append((time.perf_counter() - start) * 1000)
                except Exception:
                    errors += 1
        await asyncio.gather(*(one(i) for i in range(args.requests)))
    if timings:
        print({"target": args.base_url, "requests": args.requests, "concurrency": args.concurrency,
               "success": len(timings), "errors": errors, "p50_ms": round(statistics.median(timings), 2),
               "max_ms": round(max(timings), 2)})
    else:
        print({"target": args.base_url, "requests": args.requests, "success": 0, "errors": errors})

if __name__ == "__main__":
    asyncio.run(main())
