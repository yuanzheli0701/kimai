#!/usr/bin/env python3
"""Collect and present test metrics for the Kimai quality pipeline.

Usage:
    python3 scripts/ci/metrics.py collect [reports_dir]
    python3 scripts/ci/metrics.py dashboard [reports_dir]

The script reads JUnit XML and Clover XML reports produced by PHPUnit,
merges coverage information, writes ``metrics.json`` and renders a small
HTML dashboard (``dashboard.html``). It also appends a Markdown summary to
``$GITHUB_STEP_SUMMARY`` when running in GitHub Actions.
"""

from __future__ import annotations

import html
import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

# Kimai's own suites and our suites are listed separately.
SUITES = [
    (
        "unit",
        "Unit tests (Kimai)",
        "junit-unit.xml",
        "coverage-unit.xml",
    ),
    (
        "integration",
        "Integration tests (Kimai)",
        "junit-integration.xml",
        "coverage-integration.xml",
    ),
    (
        "student_unit",
        "Unit tests (our project)",
        "junit-student-unit.xml",
        "coverage-student-unit.xml",
    ),
]


def parse_junit(path: Path) -> dict:
    if not path.exists():
        return {
            "present": False,
            "tests": 0,
            "passed": 0,
            "failures": 0,
            "errors": 0,
            "skipped": 0,
            "pass_rate_percent": 0.0,
            "time_seconds": 0.0,
        }

    root = ET.parse(path).getroot()
    if root.tag == "testsuites":
        nodes = [child for child in root if child.tag == "testsuite"]
    elif root.tag == "testsuite":
        nodes = [root]
    else:
        nodes = list(root.iter("testsuite"))
    if not nodes:
        nodes = [root]

    def total(attribute: str, cast):
        return sum(cast(node.get(attribute) or 0) for node in nodes)

    tests = total("tests", int)
    failures = total("failures", int)
    errors = total("errors", int)
    skipped = total("skipped", int)
    passed = max(tests - failures - errors - skipped, 0)
    return {
        "present": True,
        "tests": tests,
        "passed": passed,
        "failures": failures,
        "errors": errors,
        "skipped": skipped,
        "pass_rate_percent": round(passed / tests * 100, 2) if tests else 0.0,
        "time_seconds": round(total("time", float), 2),
    }


def parse_clover_lines(path: Path) -> dict[tuple[str, str], bool]:
    """Return {(file_name, line_number): covered} for statement lines."""
    if not path.exists():
        return {}
    root = ET.parse(path).getroot()
    result: dict[tuple[str, str], bool] = {}
    for file_element in root.iter("file"):
        name = file_element.get("name", "")
        for line in file_element.findall("line"):
            line_type = line.get("type")
            if line_type not in (None, "stmt"):
                continue
            key = (name, line.get("num", ""))
            count = int(line.get("count") or 0)
            result[key] = result.get(key, False) or count > 0
    return result


def read_timings(path: Path) -> dict[str, float]:
    timings: dict[str, float] = {}
    if path.exists():
        for raw in path.read_text(encoding="utf-8-sig").splitlines():
            if "=" not in raw:
                continue
            key, value = raw.split("=", 1)
            try:
                timings[key.strip()] = float(value.strip())
            except ValueError:
                continue
    return timings


def collect(reports: Path) -> dict:
    suites = []
    coverage_lines: dict[tuple[str, str], bool] = {}
    for key, label, junit_name, clover_name in SUITES:
        junit = parse_junit(reports / junit_name)
        if not junit["present"]:
            continue
        clover_path = reports / clover_name
        suites.append(
            {
                "key": key,
                "label": label,
                **junit,
                "coverage_file": clover_name if clover_path.exists() else None,
            }
        )
        for line_key, covered in parse_clover_lines(clover_path).items():
            coverage_lines[line_key] = coverage_lines.get(line_key, False) or covered

    timings = read_timings(reports / "timings.txt")
    total_statements = len(coverage_lines)
    covered_statements = sum(1 for covered in coverage_lines.values() if covered)
    totals = {
        "tests": sum(suite["tests"] for suite in suites),
        "passed": sum(suite["passed"] for suite in suites),
        "failures": sum(suite["failures"] for suite in suites),
        "errors": sum(suite["errors"] for suite in suites),
        "skipped": sum(suite["skipped"] for suite in suites),
    }
    totals["pass_rate_percent"] = (
        round(totals["passed"] / totals["tests"] * 100, 2) if totals["tests"] else 0.0
    )
    totals["time_seconds"] = round(sum(suite["time_seconds"] for suite in suites), 2)

    execution_time = sum(
        timings.get(key, 0.0)
        for key in ("unit_seconds", "integration_seconds", "student_unit_seconds")
    )
    if execution_time <= 0:
        execution_time = totals["time_seconds"]

    metrics = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "repository": os.environ.get("GITHUB_REPOSITORY", ""),
        "commit": os.environ.get("GITHUB_SHA", ""),
        "ref": os.environ.get("GITHUB_REF_NAME", ""),
        "run_id": os.environ.get("GITHUB_RUN_ID", ""),
        "run_number": os.environ.get("GITHUB_RUN_NUMBER", ""),
        "workflow": os.environ.get("GITHUB_WORKFLOW", ""),
        "source": "Test results from the latest pipeline run.",
        "suites": suites,
        "totals": totals,
        "coverage": {
            "statements": total_statements,
            "covered_statements": covered_statements,
            "percent": round(covered_statements / total_statements * 100, 2)
            if total_statements
            else 0.0,
        },
        "timings_seconds": timings,
        "execution_time_seconds": round(execution_time, 2),
    }
    return metrics


def _e(value) -> str:
    return html.escape(str(value))


def render_dashboard(metrics: dict) -> str:
    totals = metrics["totals"]
    coverage = metrics["coverage"]
    commit = (metrics.get("commit") or "")[:12]
    run_url = ""
    if metrics.get("repository") and metrics.get("run_id"):
        server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
        run_url = f"{server}/{metrics['repository']}/actions/runs/{metrics['run_id']}"

    rows = []
    for suite in metrics["suites"]:
        rows.append(
            "<tr>"
            f"<td>{_e(suite['label'])}</td>"
            f"<td>{_e(suite['tests'])}</td>"
            f"<td>{_e(suite['passed'])}</td>"
            f"<td>{_e(suite['failures'])}</td>"
            f"<td>{_e(suite['errors'])}</td>"
            f"<td>{_e(suite['skipped'])}</td>"
            f"<td>{_e(suite['pass_rate_percent'])}%</td>"
            f"<td>{_e(suite['time_seconds'])} s</td>"
            "</tr>"
        )
    rows_html = "\n".join(rows) or "<tr><td colspan='8'>No test results found</td></tr>"

    run_line = (
        f'<p><a href="{_e(run_url)}">View pipeline run #{_e(metrics.get("run_number", ""))}</a></p>'
        if run_url
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Kimai Quality Dashboard</title>
<style>
body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; margin: 2rem; background: #0f172a; color: #e2e8f0; }}
h1 {{ color: #fff; }}
.note {{ color: #94a3b8; }}
.cards {{ display: flex; gap: 1rem; flex-wrap: wrap; margin: 1.5rem 0; }}
.card {{ background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 1rem 1.5rem; min-width: 180px; }}
.card .label {{ color: #94a3b8; font-size: 0.85rem; }}
.card .value {{ font-size: 1.8rem; font-weight: 700; color: #fff; }}
table {{ border-collapse: collapse; width: 100%; background: #1e293b; }}
th, td {{ border: 1px solid #334155; padding: 0.5rem 0.75rem; text-align: left; }}
th {{ background: #334155; }}
a {{ color: #38bdf8; }}
</style>
</head>
<body>
<h1>Kimai Quality Dashboard</h1>
<p class="note">Generated {_e(metrics.get("generated_at", ""))} · commit {_e(commit)} · ref {_e(metrics.get("ref", ""))}</p>
<p class="note">{_e(metrics.get("source", ""))}</p>
<div class="cards">
  <div class="card"><div class="label">Total automated tests</div><div class="value">{_e(totals['tests'])}</div></div>
  <div class="card"><div class="label">Pass rate</div><div class="value">{_e(totals['pass_rate_percent'])}%</div></div>
  <div class="card"><div class="label">Code coverage</div><div class="value">{_e(coverage['percent'])}%</div></div>
  <div class="card"><div class="label">Execution time</div><div class="value">{_e(metrics.get('execution_time_seconds', 0))} s</div></div>
</div>
<h2>Test results</h2>
<table>
<thead><tr><th>Suite</th><th>Tests</th><th>Passed</th><th>Failures</th><th>Errors</th><th>Skipped</th><th>Pass rate</th><th>Duration</th></tr></thead>
<tbody>
{rows_html}
</tbody>
</table>
{run_line}
<p class="note">Raw metrics: <a href="metrics.json">metrics.json</a></p>
</body>
</html>
"""


def render_summary(metrics: dict) -> str:
    totals = metrics["totals"]
    coverage = metrics["coverage"]
    lines = [
        "## Kimai Quality Pipeline",
        "",
        f"_{metrics.get('source', '')}_",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Total automated tests | {totals['tests']} |",
        f"| Passed | {totals['passed']} |",
        f"| Failures / Errors / Skipped | {totals['failures']} / {totals['errors']} / {totals['skipped']} |",
        f"| Pass rate | {totals['pass_rate_percent']}% |",
        f"| Code coverage | {coverage['percent']}% ({coverage['covered_statements']}/{coverage['statements']} statements) |",
        f"| Execution time | {metrics.get('execution_time_seconds', 0)} s |",
        "",
        "| Suite | Tests | Passed | Failed | Errors | Skipped | Pass rate | Duration |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for suite in metrics["suites"]:
        lines.append(
            f"| {suite['label']} | {suite['tests']} | {suite['passed']} | {suite['failures']} | "
            f"{suite['errors']} | {suite['skipped']} | {suite['pass_rate_percent']}% | {suite['time_seconds']} s |"
        )
    lines.append("")
    return "\n".join(lines)


def write_step_summary(text: str) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as summary_file:
            summary_file.write(text + "\n")


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] not in ("collect", "dashboard"):
        print(__doc__)
        return 2
    command = argv[1]
    reports = Path(argv[2] if len(argv) > 2 else "reports")
    metrics_path = reports / "metrics.json"

    if command == "collect":
        reports.mkdir(parents=True, exist_ok=True)
        metrics = collect(reports)
        metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
        print(json.dumps(metrics, indent=2))
        write_step_summary(render_summary(metrics))
    else:
        if not metrics_path.exists():
            print(f"metrics.json not found in {reports}", file=sys.stderr)
            return 1
        metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
        dashboard = reports / "dashboard.html"
        dashboard.write_text(render_dashboard(metrics), encoding="utf-8")
        print(f"dashboard written to {dashboard}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
