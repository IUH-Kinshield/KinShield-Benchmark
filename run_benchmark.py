#!/usr/bin/env python3
"""
KinShield Vietnamese Anti-Scam 100-Case Multi-Modal Benchmark Runner
Evaluates live KinShield-AI across 6 diverse suites:
  1. call_single        - Single-turn VN scam & benign calls (/ai/call-chunk)
  2. call_multiturn     - Multi-turn escalating & hard-negative calls with history (/ai/call-chunk)
  3. call_adversarial   - No-diacritics STT, spaced OTP, dialect, euphemisms, scam-warning calls
  4. xray_text_url      - Zalo/SMS/URL phishing, APK, social engineering, official domain hard negatives (/ai/xray)
  5. xray_adversarial_qr- Obfuscated text, raw VietQR EMVCo payloads, hard negatives (/ai/xray)
  6. xray_image         - Real ELA forged bills, benign receipts, VietQR PNGs, chat screenshots (/ai/xray image_base64)
Produces benchmark_results.json and BENCHMARK_REPORT.md.
"""

import argparse
import base64
import json
import math
import mimetypes
import statistics
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_AI_URL = "https://api-ai.kinshield.click"
SCAM_LEVELS = {"WARN", "BLOCK", "LOCKDOWN"}

SUITE_LABELS = {
    "call_single": "Layer 2 · Call Single-Turn",
    "call_multiturn": "Layer 2 · Call Multi-Turn (with History)",
    "call_adversarial": "Layer 2 · Call Adversarial & Dialect",
    "xray_text_url": "Layer 1 · X-Ray Zalo / SMS / URL",
    "xray_adversarial_qr": "Layer 1 · X-Ray Adversarial & VietQR",
    "xray_image": "Layer 1 · X-Ray Image Forensics (ELA/QR/OCR)",
}


def http_json(url: str, payload: dict | None = None, timeout: float = 55.0) -> tuple[int, dict, float]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Accept": "application/json", "User-Agent": "KinShield-Benchmark/3.0"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return resp.status, json.loads(body), elapsed_ms
    except urllib.error.HTTPError as exc:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        err_body = exc.read().decode("utf-8", errors="replace")
        return exc.code, {"error": err_body}, elapsed_ms
    except Exception as exc:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return 0, {"error": str(exc)}, elapsed_ms


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil(len(ordered) * pct) - 1))
    return ordered[idx]


def compute_metrics(rows: list[dict]) -> dict:
    tp = sum(1 for r in rows if r["expected"] == "scam" and r["predicted"] == "scam")
    fp = sum(1 for r in rows if r["expected"] == "safe" and r["predicted"] == "scam")
    tn = sum(1 for r in rows if r["expected"] == "safe" and r["predicted"] == "safe")
    fn = sum(1 for r in rows if r["expected"] == "scam" and r["predicted"] == "safe")
    http_errs = sum(1 for r in rows if r["http_status"] != 200)
    total = len(rows)
    acc = (tp + tn) / total if total else 0.0
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    lats = [r["latency_ms"] for r in rows]
    claude_cnt = sum(1 for r in rows if "claude" in str(r["engine"]).lower())
    fallback_cnt = total - claude_cnt
    return {
        "total": total,
        "passed": tp + tn,
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "http_errors": http_errs,
        "accuracy": round(acc * 100, 2),
        "precision": round(prec * 100, 2),
        "recall": round(rec * 100, 2),
        "f1_score": round(f1 * 100, 2),
        "false_positive_rate": round(fpr * 100, 2),
        "claude_calls": claude_cnt,
        "fallback_calls": fallback_cnt,
        "latency_ms": {
            "min": round(min(lats), 1) if lats else 0.0,
            "avg": round(statistics.mean(lats), 1) if lats else 0.0,
            "p50": round(percentile(lats, 0.50), 1),
            "p95": round(percentile(lats, 0.95), 1),
            "max": round(max(lats), 1) if lats else 0.0,
        },
    }


def evaluate_one(base: str, root: Path, item: dict) -> dict:
    sid = item["id"]
    channel = item["channel"]
    suite = item.get("suite") or ("call_single" if channel == "call" else "xray_text_url")
    difficulty = item.get("difficulty", "standard")
    expected = item["label"]

    if channel == "call":
        endpoint = "/ai/call-chunk"
        payload = {
            "room_id": f"bench-{sid}",
            "transcript_chunk": item["content"],
            "history": item.get("history", []),
        }
    else:
        endpoint = "/ai/xray"
        payload = {
            "text": item.get("content"),
            "url": item.get("url"),
        }
        if item.get("image"):
            img_path = root / item["image"]
            raw = img_path.read_bytes()
            mime, _ = mimetypes.guess_type(str(img_path))
            payload["image_base64"] = base64.b64encode(raw).decode("ascii")
            payload["image_mime"] = mime or "image/jpeg"

    retries = 0
    status, resp, ms = http_json(f"{base}{endpoint}", payload)
    if status != 200:
        retries = 1
        time.sleep(0.8)
        status, resp, ms = http_json(f"{base}{endpoint}", payload)

    risk_score = resp.get("risk_score", -1)
    level = str(resp.get("level", "ERROR")).upper()
    engine = resp.get("engine", "unknown")
    rag_hits = len(resp.get("matched_patterns") or [])
    predicted = "scam" if (level in SCAM_LEVELS or risk_score >= 55) else "safe"
    correct = status == 200 and predicted == expected

    return {
        "id": sid,
        "suite": suite,
        "difficulty": difficulty,
        "category": item["category"],
        "channel": channel,
        "endpoint": endpoint,
        "image_only": bool(item.get("image") and not item.get("content")),
        "expected": expected,
        "predicted": predicted,
        "correct": correct,
        "http_status": status,
        "retries": retries,
        "risk_score": risk_score,
        "level": level,
        "engine": engine,
        "rag_hits": rag_hits,
        "latency_ms": round(ms, 1),
        "verdict": resp.get("verdict") or resp.get("kill_chain_label") or resp.get("error"),
    }


def write_markdown_report(summary: dict, md_path: Path) -> None:
    ov = summary["overall"]
    by_suite = summary["by_suite"]
    by_diff = summary["by_difficulty"]
    failures = [r for r in summary["results"] if not r["correct"]]

    lines = [
        "# KinShield Vietnamese Anti-Scam 100-Case Benchmark Report",
        "",
        f"- **Timestamp (UTC):** `{summary['timestamp']}`",
        f"- **Target Service:** `{summary['target']}` (`provider={summary['health'].get('active_provider')}`, `text_model={summary['health'].get('text_model')}`, `vision_model={summary['health'].get('vision_model')}`, `rag_patterns={summary['health'].get('rag', {}).get('patternCount')}`)",
        f"- **Dataset Composition:** **{ov['total']}** diverse real-world Vietnamese cases (`{ov['tp'] + ov['fn']}` scam + `{ov['tn'] + ov['fp']}` benign/hard-negative) across **6 suites**",
        f"- **Wall-Clock Execution Time:** `{summary['wall_time_sec']}s` (`concurrency={summary['concurrency']}`)",
        "",
        "## 1. Overall & Per-Suite Performance",
        "",
        "| Suite | Passed | Accuracy | Precision | Recall | F1-Score | FPR | Avg Latency | P95 Latency |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        f"| **OVERALL (All 6 Suites)** | **{ov['passed']}/{ov['total']}** | **{ov['accuracy']}%** | **{ov['precision']}%** | **{ov['recall']}%** | **{ov['f1_score']}%** | **{ov['false_positive_rate']}%** | **{ov['latency_ms']['avg']} ms** | **{ov['latency_ms']['p95']} ms** |",
    ]
    for key in SUITE_LABELS:
        if key in by_suite:
            m = by_suite[key]
            lines.append(
                f"| {SUITE_LABELS[key]} | {m['passed']}/{m['total']} | {m['accuracy']}% | {m['precision']}% | {m['recall']}% | {m['f1_score']}% | {m['false_positive_rate']}% | {m['latency_ms']['avg']} ms | {m['latency_ms']['p95']} ms |"
            )

    lines.extend(
        [
            "",
            "## 2. Breakdown by Difficulty Slice",
            "",
            "| Difficulty | Passed | Accuracy | Precision | Recall | F1-Score | FPR |",
            "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for dkey in ("standard", "adversarial", "hard_negative"):
        if dkey in by_diff:
            m = by_diff[dkey]
            lines.append(
                f"| `{dkey}` | {m['passed']}/{m['total']} | {m['accuracy']}% | {m['precision']}% | {m['recall']}% | {m['f1_score']}% | {m['false_positive_rate']}% |"
            )

    lines.extend(
        [
            "",
            "## 3. Confusion Matrix & Engine Distribution",
            "",
            f"- **True Positives (Scam caught):** `{ov['tp']}`",
            f"- **True Negatives (Benign passed safely):** `{ov['tn']}`",
            f"- **False Positives (Benign wrongly flagged):** `{ov['fp']}`",
            f"- **False Negatives (Scam missed):** `{ov['fn']}`",
            f"- **HTTP Errors:** `{ov['http_errors']}`",
            f"- **Inference Engine Split:** `Claude={ov['claude_calls']}` · `Heuristic+RAG Fallback={ov['fallback_calls']}`",
            "",
            f"## 4. Failure & Edge-Case Audit ({len(failures)} failed cases)",
            "",
        ]
    )
    if not failures:
        lines.append("All 100 cases passed with 0 False Positives and 0 False Negatives.")
    else:
        lines.append("| ID | Suite | Difficulty | Category | Exp | Pred | Score | Level | Engine | Verdict |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- | :--- |")
        for r in failures:
            verdict = str(r.get("verdict") or "").replace("|", "/").replace("\n", " ")[:110]
            lines.append(
                f"| `{r['id']}` | `{r['suite']}` | `{r['difficulty']}` | `{r['category']}` | {r['expected']} | {r['predicted']} | {r['risk_score']} | `{r['level']}` | `{r['engine']}` | {verdict} |"
            )

    lines.extend(
        [
            "",
            "## 5. Full 100-Case Results Table",
            "",
            "| Status | ID | Suite | Diff | Category | Exp | Pred | Score | Level | RAG | Engine | Latency |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | ---: | :--- | ---: |",
        ]
    )
    for r in summary["results"]:
        st = "PASS" if r["correct"] else "FAIL"
        lines.append(
            f"| {st} | `{r['id']}` | `{r['suite']}` | `{r['difficulty']}` | `{r['category']}` | {r['expected']} | {r['predicted']} | {r['risk_score']} | `{r['level']}` | {r['rag_hits']} | `{r['engine']}` | {r['latency_ms']:.0f} ms |"
        )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_benchmark(base_url: str, samples_path: Path, output_path: Path, report_path: Path, concurrency: int) -> int:
    root = samples_path.resolve().parent
    samples = json.loads(samples_path.read_text(encoding="utf-8"))
    base = base_url.rstrip("/")

    health_code, health_data, health_ms = http_json(f"{base}/health")
    print(f"Target: {base} | Samples: {len(samples)} | Concurrency: {concurrency}", flush=True)
    print(
        f"Health: HTTP {health_code} ({health_ms:.0f} ms) | provider={health_data.get('active_provider')} | "
        f"text={health_data.get('text_model')} | vision={health_data.get('vision_model')} | "
        f"rag={health_data.get('rag', {}).get('patternCount')}",
        flush=True,
    )
    print("-" * 114, flush=True)

    t_start = time.perf_counter()
    results_map: dict[str, dict] = {}
    done_cnt = 0
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = {pool.submit(evaluate_one, base, root, item): item["id"] for item in samples}
        for fut in as_completed(futures):
            r = fut.result()
            results_map[r["id"]] = r
            done_cnt += 1
            mark = "PASS" if r["correct"] else "FAIL"
            print(
                f"[{done_cnt:>3}/{len(samples)}] [{mark}] {r['id']:<8} | {r['suite']:<19} | {r['category']:<32} | "
                f"exp={r['expected']:<4} pred={r['predicted']:<4} | s={r['risk_score']:>3} ({r['level']:<8}) | "
                f"rag={r['rag_hits']} | {r['engine']:<18} | {r['latency_ms']:>6.0f}ms",
                flush=True,
            )

    ordered_results = [results_map[item["id"]] for item in samples]
    wall_sec = round(time.perf_counter() - t_start, 2)

    overall = compute_metrics(ordered_results)
    by_suite = {}
    for skey in SUITE_LABELS:
        subset = [r for r in ordered_results if r["suite"] == skey]
        if subset:
            by_suite[skey] = compute_metrics(subset)

    by_difficulty = {}
    for dkey in ("standard", "adversarial", "hard_negative"):
        subset = [r for r in ordered_results if r["difficulty"] == dkey]
        if subset:
            by_difficulty[dkey] = compute_metrics(subset)

    summary = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "target": base,
        "concurrency": concurrency,
        "wall_time_sec": wall_sec,
        "health": health_data,
        "overall": overall,
        "by_suite": by_suite,
        "by_difficulty": by_difficulty,
        "results": ordered_results,
    }

    output_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown_report(summary, report_path)
    try:
        from build_html_report import build_html

        html_path = build_html(root)
    except Exception:
        html_path = None

    print("-" * 114)
    print(
        f"OVERALL ({wall_sec}s wall): {overall['passed']}/{overall['total']} | "
        f"Acc={overall['accuracy']}% | Prec={overall['precision']}% | Rec={overall['recall']}% | "
        f"F1={overall['f1_score']}% | FPR={overall['false_positive_rate']}% | "
        f"Claude={overall['claude_calls']} Fallback={overall['fallback_calls']}"
    )
    for skey, m in by_suite.items():
        print(
            f"  - {skey:<20}: {m['passed']:>2}/{m['total']:<2} | Acc={m['accuracy']:>6}% | F1={m['f1_score']:>6}% | "
            f"FPR={m['false_positive_rate']:>5}% | avg={m['latency_ms']['avg']:>6}ms p95={m['latency_ms']['p95']:>6}ms"
        )
    print(f"Saved JSON -> {output_path}")
    print(f"Saved MD   -> {report_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Run KinShield 100-Case Multi-Modal Vietnamese Anti-Scam Benchmark")
    parser.add_argument("--base-url", default=DEFAULT_AI_URL, help="KinShield-AI base URL")
    parser.add_argument("--samples", default="samples.json", help="Path to samples JSON")
    parser.add_argument("--out", default="benchmark_results.json", help="Path to write JSON results")
    parser.add_argument("--report", default="BENCHMARK_REPORT.md", help="Path to write Markdown report")
    parser.add_argument("--concurrency", type=int, default=4, help="Parallel worker threads")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    return run_benchmark(args.base_url, root / args.samples, root / args.out, root / args.report, args.concurrency)


if __name__ == "__main__":
    sys.exit(main())
