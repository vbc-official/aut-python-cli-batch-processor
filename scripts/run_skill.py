#!/usr/bin/env python3
"""Python runner and input validator for aut-python-cli-batch-processor."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "228",
  "slug": "aut-python-cli-batch-processor",
  "title": "Building Idempotent Python CLI Batch Processors with Dry-Run Mode",
  "description": "Designs resilient Python CLI batch tools using argparse or Typer, pathlib, atomic file writes, checkpointing, and `--dry-run` simulation so interrupted runs can resume safely without corrupting outputs.",
  "category": "Workflow Automation & Scripting",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Input & Output Paths",
      "detail": "Source directory/glob pattern, output directory, and whether in-place modification or side-by-side output is required."
    },
    {
      "field": "CLI Library Preference",
      "detail": "Standard library `argparse` (zero-dependency) or `typer`/`click` with `rich` progress output."
    },
    {
      "field": "Idempotency & Resume Strategy",
      "detail": "How already-processed items are detected (output file existence, SHA-256 manifest, or SQLite state table)."
    },
    {
      "field": "Concurrency & Error Policy",
      "detail": "Sequential vs. `ThreadPoolExecutor`/`ProcessPoolExecutor` worker count and whether to fail-fast or continue-on-error."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Design CLI Contract and Configuration",
      "actions": [
        "Define subcommands or flags (`--input`, `--output`, `--dry-run`, `--force`, `--workers`, `--log-level`) with `argparse` or `typer`.",
        "Validate input directories and permissions up front using `pathlib.Path` before iterating over any items."
      ]
    },
    {
      "stepTitle": "Build Deterministic Item Discovery",
      "actions": [
        "Collect target files in sorted order (`sorted(root.rglob(pattern))`) so runs and logs are reproducible.",
        "Filter out hidden/temporary files and previously completed items based on the checkpoint or output manifest."
      ]
    },
    {
      "stepTitle": "Implement Atomic Worker Execution",
      "actions": [
        "Wrap single-item processing in a pure function returning a typed result (`status: ok | skipped | failed`, `detail`).",
        "Write output files to `<dest>.tmp.<pid>` in the same filesystem and atomically swap with `os.replace()`."
      ]
    },
    {
      "stepTitle": "Add Dry-Run and Structured Reporting",
      "actions": [
        "Branch at the side-effect boundary (`if dry_run: logger.info('[DRY-RUN] ...')`) so discovery and validation still execute fully.",
        "Emit a final summary table/JSON report with counts for `processed`, `skipped`, `failed`, and elapsed duration."
      ]
    },
    {
      "stepTitle": "Write Unit and Integration Tests",
      "actions": [
        "Test `--dry-run` against a `tmp_path` fixture asserting zero filesystem mutations.",
        "Simulate a mid-batch exception and verify a second run resumes cleanly without duplicating already-completed items."
      ]
    }
  ],
  "rules": [
    "Atomic write rule: temp file MUST reside on the same filesystem/mount as the destination so `os.replace()` is atomic.",
    "Worker cap: default `max_workers = min(8, (os.cpu_count() or 2) * 2)` for I/O-bound tasks, `os.cpu_count()` for CPU-bound tasks.",
    "Stream separation: write human logs to `stderr` and machine-readable JSON summaries to `stdout` when `--json` is passed.",
    "Safe interruption: handle `KeyboardInterrupt` cleanly to flush checkpoints and exit with code `130`."
  ],
  "pitfalls": [
    "Using `shutil.move` across filesystems or writing directly to the target path, leaving truncated files on crash.",
    "Letting a single malformed input file crash a 10,000-item batch instead of isolating per-item exceptions and reporting them at the end.",
    "Forgetting to close or flush checkpoint files before process exit, losing resume progress."
  ],
  "checklist": [
    "Modular Python CLI script or package with `--dry-run`, `--force`, and structured logging.",
    "Atomic file write helper using `tempfile.NamedTemporaryFile(dir=dest.parent, delete=False)` + `os.replace()`.",
    "Idempotent skip/resume logic and final summary exit code handling.",
    "Pytest suite covering dry-run safety, partial-failure resume, and edge-case filenames."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
