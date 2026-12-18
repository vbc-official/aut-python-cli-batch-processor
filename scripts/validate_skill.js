#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function renderFullPlaybook(payload) {
  const val = validateInput(payload || {});
  const out = [
    `# Playbook: [${SKILL_SPEC.id}] ${SKILL_SPEC.title}`,
    `Ready: ${val.ready} (${val.readinessPercent}%)`,
    "",
    "## Steps",
  ];
  SKILL_SPEC.workflowSteps.forEach((s, i) => {
    out.push(`${i + 1}. ${s.stepTitle}`);
    s.actions.forEach((a) => out.push(`   - ${a}`));
  });
  out.push("", "## Rules");
  SKILL_SPEC.rules.forEach((r) => out.push(`- ${r}`));
  return out.join("\n");
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
