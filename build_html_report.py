#!/usr/bin/env python3
"""
Build a clean, minimalist academic HTML Benchmark Report (`index.html`) ready for GitHub Pages.
- Uses continuous, border-collapsed academic tables (booktabs style, monochrome typography).
- Places ALL media/image cases FIRST at the top of the 100-case table.
- Embeds all 14 real images as base64 data URIs for 100% offline/GitHub Pages portability.
"""

import base64
import html
import json
import mimetypes
from pathlib import Path

SUITE_LABELS = {
    "xray_image": "Layer 1 · Image Forensics (ELA/QR/OCR)",
    "xray_text_url": "Layer 1 · Text, Zalo, SMS & URL",
    "xray_adversarial_qr": "Layer 1 · Adversarial & Raw VietQR",
    "call_single": "Layer 2 · Call Single-Turn",
    "call_multiturn": "Layer 2 · Call Multi-Turn (History)",
    "call_adversarial": "Layer 2 · Call Adversarial & Dialect",
}


def encode_image_data_uri(img_path: Path) -> str | None:
    if not img_path.exists():
        return None
    mime, _ = mimetypes.guess_type(str(img_path))
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return f"data:{mime or 'image/jpeg'};base64,{b64}"


def sort_priority(case: dict) -> tuple[int, str]:
    """Place cases with images/media FIRST, then URL/QR, then multi-turn, then plain text."""
    if case.get("image_uri"):
        return (0, case["id"])
    if case.get("url"):
        return (1, case["id"])
    if case.get("history"):
        return (2, case["id"])
    return (3, case["id"])


def build_html(root: Path | None = None) -> Path:
    root = root or Path(__file__).resolve().parent
    samples = json.loads((root / "samples.json").read_text(encoding="utf-8"))
    report = json.loads((root / "benchmark_results.json").read_text(encoding="utf-8"))

    sample_map = {s["id"]: s for s in samples}
    merged_cases = []
    for r in report["results"]:
        s = sample_map.get(r["id"], {})
        img_uri = encode_image_data_uri(root / s["image"]) if s.get("image") else None
        merged_cases.append(
            {
                **r,
                "content": s.get("content"),
                "url": s.get("url"),
                "history": s.get("history") or [],
                "image_path": s.get("image"),
                "image_uri": img_uri,
                "has_media": bool(img_uri),
                "suite_label": SUITE_LABELS.get(r["suite"], r["suite"]),
            }
        )

    merged_cases.sort(key=sort_priority)
    media_count = sum(1 for c in merged_cases if c["has_media"])

    payload_json = json.dumps(
        {
            "timestamp": report["timestamp"],
            "target": report["target"],
            "wall_time_sec": report["wall_time_sec"],
            "concurrency": report.get("concurrency", 4),
            "health": report["health"],
            "overall": report["overall"],
            "by_suite": report["by_suite"],
            "by_difficulty": report["by_difficulty"],
            "suite_labels": SUITE_LABELS,
            "media_count": media_count,
            "cases": merged_cases,
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")

    ov = report["overall"]
    health = report["health"]
    rag_count = health.get("rag", {}).get("patternCount", 0)

    suite_rows_html = []
    for key, label in SUITE_LABELS.items():
        m = report["by_suite"].get(key)
        if not m:
            continue
        suite_rows_html.append(
            f"<tr>"
            f"<td>{html.escape(label)}</td>"
            f"<td class='num'>{m['passed']}/{m['total']}</td>"
            f"<td class='num'>{m['accuracy']:.2f}%</td>"
            f"<td class='num'>{m['precision']:.2f}%</td>"
            f"<td class='num'>{m['recall']:.2f}%</td>"
            f"<td class='num'>{m['f1_score']:.2f}%</td>"
            f"<td class='num'>{m['false_positive_rate']:.2f}%</td>"
            f"<td class='num'>{m['latency_ms']['avg']/1000:.2f}s</td>"
            f"<td class='num'>{m['latency_ms']['p95']/1000:.2f}s</td>"
            f"</tr>"
        )

    diff_rows_html = []
    for dkey, dlabel in (
        ("standard", "Standard (Kịch bản phổ biến)"),
        ("adversarial", "Adversarial (Lách luật / Đa lượt / Chỉ ảnh)"),
        ("hard_negative", "Hard Negative (Mẫu an toàn dễ nhầm)"),
    ):
        m = report["by_difficulty"].get(dkey)
        if not m:
            continue
        diff_rows_html.append(
            f"<tr>"
            f"<td>{html.escape(dlabel)}</td>"
            f"<td class='num'>{m['passed']}/{m['total']}</td>"
            f"<td class='num'>{m['accuracy']:.2f}%</td>"
            f"<td class='num'>{m['precision']:.2f}%</td>"
            f"<td class='num'>{m['recall']:.2f}%</td>"
            f"<td class='num'>{m['f1_score']:.2f}%</td>"
            f"<td class='num'>{m['false_positive_rate']:.2f}%</td>"
            f"</tr>"
        )

    html_doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>KinShield Anti-Scam Benchmark (N={ov['total']} · {ov['accuracy']}%)</title>
  <style>
    :root {{
      --bg: #ffffff;
      --subtle: #f9fafb;
      --ink: #111827;
      --ink-2: #374151;
      --muted: #6b7280;
      --border: #d1d5db;
      --border-light: #e5e7eb;
      --border-strong: #111827;
      --fail: #991b1b;
      --fail-bg: #fef2f2;
      --pass: #166534;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
      font-size: 13.5px;
      line-height: 1.5;
    }}
    .page {{
      max-width: 1280px;
      margin: 0 auto;
      padding: 36px 24px 72px;
    }}
    header {{
      border-bottom: 2px solid var(--border-strong);
      padding-bottom: 16px;
      margin-bottom: 24px;
    }}
    .doc-kicker {{
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
    }}
    h1 {{
      margin: 6px 0 8px;
      font-family: "Times New Roman", Cambria, Georgia, serif;
      font-size: 26px;
      font-weight: 700;
      color: var(--ink);
    }}
    .meta {{
      display: flex;
      flex-wrap: wrap;
      gap: 4px 18px;
      font-size: 12.5px;
      color: var(--muted);
    }}
    .meta code {{
      font-family: Consolas, "Courier New", monospace;
      color: var(--ink);
      background: var(--subtle);
      padding: 1px 5px;
      border: 1px solid var(--border-light);
      font-size: 12px;
    }}
    h2 {{
      font-family: "Times New Roman", Cambria, Georgia, serif;
      font-size: 17px;
      font-weight: 700;
      margin: 26px 0 10px;
      color: var(--ink);
    }}
    /* Seamless summary metric table */
    table.acad {{
      width: 100%;
      border-collapse: collapse;
      margin-bottom: 18px;
      font-size: 13px;
      border-top: 1.5px solid var(--border-strong);
      border-bottom: 1.5px solid var(--border-strong);
    }}
    table.acad th {{
      text-align: left;
      font-weight: 700;
      color: var(--ink);
      background: var(--subtle);
      padding: 8px 10px;
      border: 1px solid var(--border-light);
      border-bottom: 1.5px solid var(--border-strong);
      vertical-align: middle;
    }}
    table.acad td {{
      padding: 8px 10px;
      border: 1px solid var(--border-light);
      color: var(--ink-2);
      vertical-align: top;
    }}
    table.acad tr.total-row td {{
      font-weight: 700;
      color: var(--ink);
      background: var(--subtle);
      border-top: 1.5px solid var(--border-strong);
    }}
    table.acad th.num, table.acad td.num {{
      text-align: right;
      font-variant-numeric: tabular-nums;
      font-family: Consolas, "Courier New", monospace;
      font-size: 12.5px;
      white-space: nowrap;
    }}
    .two-col {{
      display: grid;
      grid-template-columns: 1.35fr 1fr;
      gap: 20px;
      align-items: start;
    }}
    @media (max-width: 900px) {{
      .two-col {{ grid-template-columns: 1fr; }}
    }}
    .note {{
      font-size: 12px;
      color: var(--muted);
      margin-top: -10px;
      margin-bottom: 16px;
    }}
    /* Compact Filter Bar */
    .toolbar {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
      padding: 10px 0;
      border-top: 1px solid var(--border-light);
      margin-bottom: 8px;
      position: sticky;
      top: 0;
      background: var(--bg);
      z-index: 10;
    }}
    .toolbar button {{
      padding: 5px 11px;
      font-size: 12.5px;
      font-weight: 600;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--ink-2);
      cursor: pointer;
    }}
    .toolbar button.active {{
      background: var(--ink);
      color: var(--bg);
      border-color: var(--ink);
    }}
    .toolbar select, .toolbar input {{
      padding: 5px 9px;
      font-size: 12.5px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--ink);
    }}
    .toolbar input {{ flex: 1 1 220px; }}
    .toolbar .counter {{
      margin-left: auto;
      font-size: 12px;
      color: var(--muted);
      font-family: Consolas, monospace;
    }}
    /* Continuous 100-case table (dính liền) */
    .table-wrap {{
      width: 100%;
      overflow-x: auto;
    }}
    table.cases-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 12.8px;
      border-top: 1.5px solid var(--border-strong);
      border-bottom: 1.5px solid var(--border-strong);
    }}
    table.cases-table th {{
      background: var(--subtle);
      color: var(--ink);
      font-weight: 700;
      text-align: left;
      padding: 9px 10px;
      border: 1px solid var(--border);
      border-bottom: 1.5px solid var(--border-strong);
      white-space: nowrap;
    }}
    table.cases-table td {{
      padding: 9px 10px;
      border: 1px solid var(--border);
      vertical-align: top;
      color: var(--ink-2);
    }}
    table.cases-table tbody tr:nth-child(even) {{
      background: #fcfcfd;
    }}
    table.cases-table tbody tr.row-fail {{
      background: var(--fail-bg);
    }}
    .mono {{
      font-family: Consolas, "Courier New", monospace;
      font-size: 12px;
    }}
    .status-pass {{
      font-family: Consolas, monospace;
      font-weight: 700;
      color: var(--pass);
    }}
    .status-fail {{
      font-family: Consolas, monospace;
      font-weight: 700;
      color: var(--fail);
    }}
    .media-thumb {{
      display: block;
      width: 136px;
      max-height: 150px;
      object-fit: contain;
      border: 1px solid var(--border);
      background: #ffffff;
      padding: 3px;
      margin-bottom: 6px;
      cursor: zoom-in;
    }}
    .media-file {{
      font-family: Consolas, monospace;
      font-size: 11px;
      color: var(--muted);
      margin-bottom: 6px;
      word-break: break-all;
    }}
    .hist-block {{
      border-left: 2px solid var(--border);
      padding-left: 8px;
      margin-bottom: 6px;
      font-size: 12px;
      color: var(--muted);
    }}
    .url-line {{
      margin-top: 5px;
      font-family: Consolas, monospace;
      font-size: 11.5px;
      color: var(--ink);
      background: var(--subtle);
      border: 1px solid var(--border-light);
      padding: 3px 6px;
      word-break: break-all;
    }}
    .input-text {{
      color: var(--ink);
      word-break: break-word;
    }}
    .verdict-line {{
      margin-top: 4px;
      color: var(--ink-2);
      font-size: 12.5px;
    }}
    .sub-meta {{
      font-size: 11.5px;
      color: var(--muted);
      margin-top: 3px;
    }}
    .lightbox {{
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(17, 24, 39, 0.86);
      z-index: 100;
      align-items: center;
      justify-content: center;
      padding: 24px;
      cursor: zoom-out;
    }}
    .lightbox.open {{ display: flex; }}
    .lightbox img {{
      max-width: 92vw;
      max-height: 90vh;
      background: #ffffff;
      border: 1px solid #ffffff;
    }}
    @media print {{
      .toolbar {{ display: none; }}
      .page {{ padding: 8px; }}
    }}
  </style>
</head>
<body>
  <div class="page">
    <header>
      <div class="doc-kicker">KinShield Empirical Evaluation Report · MoMo TechDay 2026</div>
      <h1>Đánh giá thực nghiệm hệ thống chống lừa đảo tiếng Việt (N = {ov['total']})</h1>
      <div class="meta">
        <span>Target: <code>{html.escape(report['target'])}</code></span>
        <span>Models: <code>{html.escape(str(health.get('text_model')))}</code> / <code>{html.escape(str(health.get('vision_model')))}</code></span>
        <span>RAG: <code>Qdrant ({rag_count} VN patterns)</code></span>
        <span>Engine: <code>Claude={ov['claude_calls']} · Fallback={ov['fallback_calls']}</code></span>
        <span>UTC: <code>{html.escape(report['timestamp'][:19])}Z</code></span>
      </div>
    </header>

    <h2>Table 1. Kết quả tổng hợp toàn hệ thống và theo 6 nhóm kiểm thử</h2>
    <table class="acad">
      <thead>
        <tr>
          <th>Evaluation Suite</th>
          <th class="num">Passed</th>
          <th class="num">Accuracy</th>
          <th class="num">Precision</th>
          <th class="num">Recall</th>
          <th class="num">F1-Score</th>
          <th class="num">FPR</th>
          <th class="num">Avg Lat.</th>
          <th class="num">P95 Lat.</th>
        </tr>
      </thead>
      <tbody>
        {''.join(suite_rows_html)}
        <tr class="total-row">
          <td>Overall (All 6 Suites)</td>
          <td class="num">{ov['passed']}/{ov['total']}</td>
          <td class="num">{ov['accuracy']:.2f}%</td>
          <td class="num">{ov['precision']:.2f}%</td>
          <td class="num">{ov['recall']:.2f}%</td>
          <td class="num">{ov['f1_score']:.2f}%</td>
          <td class="num">{ov['false_positive_rate']:.2f}%</td>
          <td class="num">{ov['latency_ms']['avg']/1000:.2f}s</td>
          <td class="num">{ov['latency_ms']['p95']/1000:.2f}s</td>
        </tr>
      </tbody>
    </table>

    <div class="two-col">
      <div>
        <h2>Table 2. Phân tách theo mức độ khó</h2>
        <table class="acad">
          <thead>
            <tr>
              <th>Difficulty Slice</th>
              <th class="num">Passed</th>
              <th class="num">Accuracy</th>
              <th class="num">Precision</th>
              <th class="num">Recall</th>
              <th class="num">F1</th>
              <th class="num">FPR</th>
            </tr>
          </thead>
          <tbody>
            {''.join(diff_rows_html)}
          </tbody>
        </table>
      </div>
      <div>
        <h2>Table 3. Ma trận nhầm lẫn (Confusion Matrix)</h2>
        <table class="acad">
          <thead>
            <tr>
              <th>Ground Truth \\ Predicted</th>
              <th class="num">Pred: SCAM</th>
              <th class="num">Pred: SAFE</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Actual: SCAM</strong> ({ov['tp']+ov['fn']})</td>
              <td class="num"><strong>{ov['tp']}</strong> (TP)</td>
              <td class="num">{ov['fn']} (FN)</td>
            </tr>
            <tr>
              <td><strong>Actual: SAFE</strong> ({ov['tn']+ov['fp']})</td>
              <td class="num">{ov['fp']} (FP)</td>
              <td class="num"><strong>{ov['tn']}</strong> (TN)</td>
            </tr>
          </tbody>
        </table>
        <div class="note">
          Wall-clock: {report['wall_time_sec']}s (concurrency={report.get('concurrency', 4)}) · HTTP errors: {ov['http_errors']}.
        </div>
      </div>
    </div>

    <h2>Table 4. Bảng chi tiết từng kịch bản thực tế (14 ca có Media/Ảnh xếp đầu tiên)</h2>
    <div class="toolbar">
      <button class="active" data-mode="all">Tất cả ({ov['total']})</button>
      <button data-mode="media">Có Ảnh / Media ({media_count})</button>
      <button data-mode="fail">Chỉ FAIL ({ov['total'] - ov['passed']})</button>
      <button data-mode="pass">Chỉ PASS ({ov['passed']})</button>
      <select id="suiteSelect">
        <option value="all">Tất cả nhóm (Suites)</option>
      </select>
      <select id="diffSelect">
        <option value="all">Mọi độ khó</option>
        <option value="standard">standard</option>
        <option value="adversarial">adversarial</option>
        <option value="hard_negative">hard_negative</option>
      </select>
      <input type="search" id="searchBox" placeholder="Tìm ID, kịch bản, nội dung, URL, kết luận AI..." />
      <span class="counter" id="counter"></span>
    </div>

    <div class="table-wrap">
      <table class="cases-table">
        <thead>
          <tr>
            <th style="width:92px;"># / ID</th>
            <th style="width:170px;">Suite &amp; Category</th>
            <th>Dữ liệu đầu vào thực tế (Media / Text / URL / History)</th>
            <th style="width:110px;">Exp → Pred</th>
            <th style="width:128px;">Score / Engine</th>
            <th style="width:300px;">Kết luận thực tế từ API</th>
          </tr>
        </thead>
        <tbody id="caseTbody"></tbody>
      </table>
    </div>
  </div>

  <div class="lightbox" id="lightbox" onclick="this.classList.remove('open')">
    <img id="lightboxImg" src="" alt="Full preview" />
  </div>

  <script>
    const DATA = {payload_json};

    function esc(v) {{
      if (v === null || v === undefined) return "";
      return String(v)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}

    const suiteSel = document.getElementById("suiteSelect");
    Object.entries(DATA.suite_labels).forEach(([k, label]) => {{
      const m = DATA.by_suite[k];
      if (!m) return;
      const opt = document.createElement("option");
      opt.value = k;
      opt.textContent = `${{label}} (${{m.passed}}/${{m.total}})`;
      suiteSel.appendChild(opt);
    }});

    let mode = "all";
    document.querySelectorAll(".toolbar button[data-mode]").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".toolbar button[data-mode]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        mode = btn.dataset.mode;
        render();
      }});
    }});

    suiteSel.addEventListener("change", render);
    document.getElementById("diffSelect").addEventListener("change", render);
    document.getElementById("searchBox").addEventListener("input", render);

    window.zoomImg = function (src) {{
      document.getElementById("lightboxImg").src = src;
      document.getElementById("lightbox").classList.add("open");
    }};

    function render() {{
      const sVal = suiteSel.value;
      const dVal = document.getElementById("diffSelect").value;
      const q = document.getElementById("searchBox").value.trim().toLowerCase();

      const rows = DATA.cases.filter((c) => {{
        if (mode === "media" && !c.has_media) return false;
        if (mode === "fail" && c.correct) return false;
        if (mode === "pass" && !c.correct) return false;
        if (sVal !== "all" && c.suite !== sVal) return false;
        if (dVal !== "all" && c.difficulty !== dVal) return false;
        if (q) {{
          const hay = [c.id, c.category, c.suite_label, c.content || "", c.url || "", ...(c.history || []), c.verdict || "", c.engine || ""].join(" ").toLowerCase();
          if (!hay.includes(q)) return false;
        }}
        return true;
      }});

      document.getElementById("counter").textContent = `${{rows.length}} / ${{DATA.cases.length}} rows`;
      const tbody = document.getElementById("caseTbody");
      if (!rows.length) {{
        tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--muted);padding:20px;">Không có ca nào phù hợp bộ lọc.</td></tr>`;
        return;
      }}

      tbody.innerHTML = rows.map((c, idx) => {{
        const mediaHtml = c.image_uri
          ? `<img class="media-thumb" src="${{c.image_uri}}" alt="${{esc(c.image_path)}}" onclick="zoomImg(this.src)" />
             <div class="media-file">${{esc(c.image_path)}}</div>`
          : "";

        const histHtml = c.history && c.history.length
          ? `<div class="hist-block">${{c.history.map((h, i) => `<div><strong>T${{i + 1}}:</strong> ${{esc(h)}}</div>`).join("")}}</div>`
          : "";

        const textHtml = c.content
          ? `<div class="input-text">${{c.history && c.history.length ? "<strong>Current:</strong> " : ""}}${{esc(c.content)}}</div>`
          : `<div class="input-text" style="font-style:italic;color:var(--muted);">[Image-only · text = null]</div>`;

        const urlHtml = c.url ? `<div class="url-line">${{esc(c.url)}}</div>` : "";

        return `
          <tr class="${{c.correct ? "" : "row-fail"}}">
            <td class="mono">
              <div><strong>#${{idx + 1}}</strong></div>
              <div>${{esc(c.id)}}</div>
              <div class="${{c.correct ? "status-pass" : "status-fail"}}">${{c.correct ? "PASS" : "FAIL"}}</div>
            </td>
            <td>
              <div><strong>${{esc(c.category)}}</strong></div>
              <div class="sub-meta">${{esc(c.suite_label)}}</div>
              <div class="sub-meta mono">${{esc(c.difficulty)}} · ${{esc(c.endpoint)}}</div>
            </td>
            <td>
              ${{mediaHtml}}
              ${{histHtml}}
              ${{textHtml}}
              ${{urlHtml}}
            </td>
            <td class="mono">
              <div>Exp: <strong>${{esc(c.expected.toUpperCase())}}</strong></div>
              <div>Pred: <strong class="${{c.correct ? "status-pass" : "status-fail"}}">${{esc(c.predicted.toUpperCase())}}</strong></div>
              <div class="sub-meta">RAG: ${{c.rag_hits}}</div>
            </td>
            <td class="mono">
              <div><strong>${{c.risk_score}}/100</strong></div>
              <div>${{esc(c.level)}}</div>
              <div class="sub-meta">${{esc(c.engine)}}</div>
              <div class="sub-meta">${{(c.latency_ms/1000).toFixed(2)}}s · HTTP ${{c.http_status}}</div>
            </td>
            <td>
              <div class="verdict-line">${{esc(c.verdict || "(No verdict)")}}</div>
            </td>
          </tr>`;
      }}).join("");
    }}

    render();
  </script>
</body>
</html>
"""

    out_path = root / "index.html"
    out_path.write_text(html_doc, encoding="utf-8")
    print(f"BUILT GITHUB PAGES ACADEMIC REPORT -> {out_path} ({out_path.stat().st_size / 1024:.1f} KB, {len(merged_cases)} rows, {media_count} media first)")
    return out_path


if __name__ == "__main__":
    build_html()
