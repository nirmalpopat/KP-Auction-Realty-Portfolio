"""
BankAuction.AI Institutional Load & Stress Testing Suite
Target: http://localhost:8001/

Tests both:
1. Endpoint-by-Endpoint Isolation Benchmarks (Read, Compute/PDF, Crypto-Shield, Write/SQLite)
2. Progressive Concurrency Ramp-Up (10 -> 25 -> 50 -> 100 Concurrent Virtual Users)
   with authentic KP-Shield v2.0 HMAC-SHA256 signatures.
"""

import concurrent.futures
import hashlib
import hmac
import json
import math
import random
import secrets
import statistics
import time
from collections import defaultdict
import http.client

BASE_URL = "http://localhost:8001"
SHIELD_SECRET = "KP_AUCTION_REALTY_SARFAESI_SHIELD_2026_V2"


def compute_shield_headers(method: str, path: str) -> dict:
    """Computes authentic KP-Auction-Realty-Shield-v2.0 HMAC-SHA256 handshake headers."""
    ts = int(time.time() * 1000)
    nonce = secrets.token_hex(8)
    norm_path = (path.split("?")[0] or "/").rstrip("/") or "/"
    msg = f"{method.upper()}:{norm_path}:{ts}:{nonce}".encode("utf-8")
    sig = hmac.new(SHIELD_SECRET.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    return {
        "X-KP-Nonce": nonce,
        "X-KP-Timestamp": str(ts),
        "X-KP-Signature": sig,
        "Accept": "application/json",
        "User-Agent": "KP-LoadTester/2.0",
    }


class ThreadLocalConnection:
    """Reuses HTTP/1.1 keep-alive connections per worker thread for realistic browser behavior."""
    def __init__(self, host="127.0.0.1", port=8001, timeout=15):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.conn = None

    def request(self, method: str, path: str, headers: dict = None, body: bytes = None):
        headers = headers or {}
        headers.setdefault("Connection", "keep-alive")
        headers.setdefault("Host", "localhost:8001")
        start = time.perf_counter()
        try:
            if self.conn is None:
                self.conn = http.client.HTTPConnection(self.host, self.port, timeout=self.timeout)
            self.conn.request(method, path, body=body, headers=headers)
            resp = self.conn.getresponse()
            data = resp.read()
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            return resp.status, len(data), elapsed_ms, data, None
        except Exception as exc:
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            if self.conn:
                try:
                    self.conn.close()
                except Exception:
                    pass
                self.conn = None
            return 0, 0, elapsed_ms, b"", str(exc)


def percentile(sorted_vals, pct):
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * (pct / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_vals[int(k)]
    return sorted_vals[f] * (c - k) + sorted_vals[c] * (k - f)


def summarize_metrics(name, results, total_wall_sec):
    total_reqs = len(results)
    if total_reqs == 0:
        return {}
    latencies = sorted(r[2] for r in results)
    statuses = defaultdict(int)
    errors = defaultdict(int)
    total_bytes = 0
    success_count = 0

    for st, b_len, _, err in results:
        statuses[st] += 1
        total_bytes += b_len
        if 200 <= st < 400:
            success_count += 1
        elif err:
            errors[err[:80]] += 1

    rps = total_reqs / total_wall_sec if total_wall_sec > 0 else 0.0
    mb_per_sec = (total_bytes / (1024 * 1024)) / total_wall_sec if total_wall_sec > 0 else 0.0

    return {
        "name": name,
        "requests": total_reqs,
        "success": success_count,
        "error_rate_pct": round((total_reqs - success_count) * 100.0 / total_reqs, 2),
        "rps": round(rps, 2),
        "throughput_mb_s": round(mb_per_sec, 2),
        "min_ms": round(latencies[0], 2),
        "avg_ms": round(statistics.mean(latencies), 2),
        "p50_ms": round(percentile(latencies, 50), 2),
        "p90_ms": round(percentile(latencies, 90), 2),
        "p95_ms": round(percentile(latencies, 95), 2),
        "p99_ms": round(percentile(latencies, 99), 2),
        "max_ms": round(latencies[-1], 2),
        "statuses": dict(statuses),
        "sample_errors": dict(list(errors.items())[:3]),
    }


def discover_sample_data():
    """Fetches real sample property IDs and creates/logs in a test user for realistic payload testing."""
    conn = ThreadLocalConnection()
    headers = {"X-KP-Dev-Bypass": "1", "Accept": "application/json"}
    st, _, _, raw, _ = conn.request("GET", "/api/v1/properties?limit=10", headers=headers)
    sample_ids = ["1801686"]
    try:
        payload = json.loads(raw.decode("utf-8"))
        if isinstance(payload, dict) and "data" in payload and isinstance(payload["data"], list):
            extracted = [str(item.get("auctionId") or item.get("id")) for item in payload["data"] if item.get("auctionId") or item.get("id")]
            if extracted:
                sample_ids = extracted
    except Exception:
        pass

    signup_body = json.dumps({
        "mobile": "9876543210",
        "firstName": "LoadTest",
        "lastName": "Investor",
        "email": "loadtest@kpauctionrealty.com",
        "dob": "1992-05-15"
    }).encode("utf-8")
    st, _, _, raw_auth, _ = conn.request(
        "POST",
        "/api/v1/auth/signup",
        headers={"Content-Type": "application/json"},
        body=signup_body,
    )
    auth_token = ""
    try:
        auth_data = json.loads(raw_auth.decode("utf-8"))
        auth_token = auth_data.get("token", "")
    except Exception:
        pass

    return sample_ids, auth_token


def run_endpoint_benchmark(name, method, path_fn, total_requests=100, concurrency=20, headers_fn=None, body_fn=None):
    results = []

    def worker(reqs_count):
        conn = ThreadLocalConnection()
        local_res = []
        for _ in range(reqs_count):
            path = path_fn() if callable(path_fn) else path_fn
            hdrs = headers_fn(method, path) if callable(headers_fn) else (headers_fn or {})
            body = body_fn() if callable(body_fn) else body_fn
            st, blen, ms, _, err = conn.request(method, path, headers=hdrs, body=body)
            local_res.append((st, blen, ms, err))
        return local_res

    base_per_worker = total_requests // concurrency
    remainder = total_requests % concurrency
    counts = [base_per_worker + (1 if i < remainder else 0) for i in range(concurrency)]

    t0 = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        futs = [pool.submit(worker, c) for c in counts if c > 0]
        for f in concurrent.futures.as_completed(futs):
            results.extend(f.result())
    wall = time.perf_counter() - t0
    return summarize_metrics(name, results, wall)


def run_mixed_concurrency_stage(concurrency, duration_sec, sample_ids, auth_token):
    stop_at = time.perf_counter() + duration_sec
    categories = ["all", "residential", "commercial", "industrial", "land"]

    def virtual_user():
        conn = ThreadLocalConnection()
        local_res = []
        while time.perf_counter() < stop_at:
            r = random.random()
            if r < 0.25:
                path = "/api/v1/meta"
                st, blen, ms, _, err = conn.request("GET", path)
            elif r < 0.50:
                path = "/api/properties"
                hdrs = compute_shield_headers("GET", path)
                st, blen, ms, _, err = conn.request("GET", path, headers=hdrs)
            elif r < 0.75:
                cat = random.choice(categories)
                path = f"/api/v1/properties?page=1&limit=12&category={cat}"
                hdrs = compute_shield_headers("GET", path)
                st, blen, ms, _, err = conn.request("GET", path, headers=hdrs)
            elif r < 0.90:
                pid = random.choice(sample_ids)
                path = f"/api/v1/properties/{pid}"
                hdrs = compute_shield_headers("GET", path)
                st, blen, ms, _, err = conn.request("GET", path, headers=hdrs)
            else:
                pid = random.choice(sample_ids)
                path = "/api/v1/user/activity"
                body = json.dumps({
                    "activityType": "PROPERTY_VIEW",
                    "auctionId": pid,
                    "durationSeconds": 5
                }).encode("utf-8")
                hdrs = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {auth_token}",
                }
                st, blen, ms, _, err = conn.request("POST", path, headers=hdrs, body=body)
            local_res.append((st, blen, ms, err))
        return local_res

    all_res = []
    t0 = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        futs = [pool.submit(virtual_user) for _ in range(concurrency)]
        for f in concurrent.futures.as_completed(futs):
            all_res.extend(f.result())
    wall = time.perf_counter() - t0
    return summarize_metrics(f"{concurrency} Concurrent Users ({duration_sec}s)", all_res, wall)


def main():
    print("=" * 80)
    print(" BANKAUCTION.AI LOAD TESTING SUITE -> http://localhost:8001/")
    print("=" * 80)

    sample_ids, auth_token = discover_sample_data()
    print(f"[*] Discovered sample Property IDs: {sample_ids[:5]} | Auth Token Ready: {bool(auth_token)}")

    # Warmup cache across primary endpoints
    conn = ThreadLocalConnection()
    conn.request("GET", "/")
    conn.request("GET", "/api/v1/health")
    conn.request("GET", "/api/v1/meta")
    conn.request("GET", "/api/properties", headers=compute_shield_headers("GET", "/api/properties"))
    for cat in ["residential", "commercial", "industrial", "land", "all"]:
        p1 = f"/api/v1/properties?page=1&limit=12&category={cat}&sort=score_desc"
        conn.request("GET", p1, headers=compute_shield_headers("GET", p1))
        p2 = f"/api/v1/properties?page=1&limit=12&category={cat}"
        conn.request("GET", p2, headers=compute_shield_headers("GET", p2))
    for pid in sample_ids:
        conn.request("GET", f"/api/v1/properties/{pid}", headers=compute_shield_headers("GET", f"/api/v1/properties/{pid}"))
        conn.request("GET", f"/api/v1/properties/{pid}/tender-kit")
    conn.request(
        "POST",
        "/api/v1/chat",
        headers={"Content-Type": "application/json"},
        body=json.dumps({"message": "Best physical possession residential flats in Ahmedabad under 1 Cr"}).encode("utf-8"),
    )

    endpoint_reports = []

    print("\n[Phase 1] Running Endpoint-by-Endpoint Isolation Benchmarks (Concurrency=20)...")

    endpoint_reports.append(run_endpoint_benchmark(
        "GET / (Frontend index.html)",
        "GET", "/",
        total_requests=200, concurrency=20
    ))

    endpoint_reports.append(run_endpoint_benchmark(
        "GET /api/v1/health (DB Health & Readiness)",
        "GET", "/api/v1/health",
        total_requests=200, concurrency=20
    ))

    endpoint_reports.append(run_endpoint_benchmark(
        "GET /api/v1/meta (Facet Counts - RAM Cache)",
        "GET", "/api/v1/meta",
        total_requests=300, concurrency=20
    ))

    endpoint_reports.append(run_endpoint_benchmark(
        "GET /api/properties (Catalog + AES-GCM Shield)",
        "GET", "/api/properties",
        total_requests=200, concurrency=20,
        headers_fn=compute_shield_headers
    ))

    endpoint_reports.append(run_endpoint_benchmark(
        "GET /api/v1/properties?category=residential&limit=12",
        "GET",
        lambda: f"/api/v1/properties?page=1&limit=12&category={random.choice(['residential', 'commercial', 'industrial', 'land'])}&sort=score_desc",
        total_requests=200, concurrency=20,
        headers_fn=compute_shield_headers
    ))

    endpoint_reports.append(run_endpoint_benchmark(
        "GET /api/v1/properties/<id> (Property Dossier)",
        "GET",
        lambda: f"/api/v1/properties/{random.choice(sample_ids)}",
        total_requests=200, concurrency=20,
        headers_fn=compute_shield_headers
    ))

    endpoint_reports.append(run_endpoint_benchmark(
        "GET /api/v1/properties/<id>/tender-kit (PDF Gen)",
        "GET",
        lambda: f"/api/v1/properties/{random.choice(sample_ids)}/tender-kit",
        total_requests=60, concurrency=10
    ))

    endpoint_reports.append(run_endpoint_benchmark(
        "POST /api/v1/chat (AI SARFAESI Legal Advisor)",
        "POST",
        "/api/v1/chat",
        total_requests=60, concurrency=10,
        headers_fn=lambda m, p: {"Content-Type": "application/json"},
        body_fn=lambda: json.dumps({"message": "Best physical possession residential flats in Ahmedabad under 1 Cr"}).encode("utf-8")
    ))

    endpoint_reports.append(run_endpoint_benchmark(
        "POST /api/v1/user/activity (SQLite Write Stress)",
        "POST",
        "/api/v1/user/activity",
        total_requests=100, concurrency=20,
        headers_fn=lambda m, p: {"Content-Type": "application/json", "Authorization": f"Bearer {auth_token}"},
        body_fn=lambda: json.dumps({
            "activityType": "HEARTBEAT",
            "durationSeconds": 10
        }).encode("utf-8")
    ))

    for rep in endpoint_reports:
        print(f"  -> {rep['name']:52s} | RPS: {rep['rps']:7.1f} | p50: {rep['p50_ms']:6.1f}ms | p95: {rep['p95_ms']:6.1f}ms | p99: {rep['p99_ms']:6.1f}ms | Err: {rep['error_rate_pct']}%")

    print("\n[Phase 2] Running Mixed-Workload Concurrency Ramp-Up (10 -> 25 -> 50 -> 100 Users)...")
    ramp_reports = []
    for users in [10, 25, 50, 100]:
        rep = run_mixed_concurrency_stage(users, duration_sec=5, sample_ids=sample_ids, auth_token=auth_token)
        ramp_reports.append(rep)
        print(f"  -> {rep['name']:32s} | Reqs: {rep['requests']:5d} | RPS: {rep['rps']:7.1f} | p50: {rep['p50_ms']:6.1f}ms | p95: {rep['p95_ms']:6.1f}ms | p99: {rep['p99_ms']:6.1f}ms | Err: {rep['error_rate_pct']}%")

    output = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "target": BASE_URL,
        "endpoint_benchmarks": endpoint_reports,
        "concurrency_ramp": ramp_reports,
    }
    with open("load_test_results.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print("\n[+] Saved detailed metrics to load_test_results.json")


if __name__ == "__main__":
    main()
