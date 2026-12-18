# Building Idempotent Python CLI Batch Processors with Dry-Run Mode (Xây dựng công cụ CLI Python xử lý hàng loạt bất biến có chế độ Dry-Run)

> **Category / Danh mục:** Workflow Automation & Scripting | **Repository:** `vbc-official/aut-python-cli-batch-processor` | **License:** MIT

- **EN:** Designs resilient Python CLI batch tools using argparse or Typer, pathlib, atomic file writes, checkpointing, and `--dry-run` simulation so interrupted runs can resume safely without corrupting outputs.
- **VI:** **Xây dựng công cụ CLI Python xử lý hàng loạt bất biến có chế độ Dry-Run** - Thiết kế công cụ CLI Python bền bỉ dùng argparse hoặc Typer, pathlib, ghi file nguyên tử, lưu checkpoint và cờ --dry-run giúp chạy lại an toàn khi bị gián đoạn.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Building Idempotent Python CLI Batch Processors with Dry-Run Mode** (**Xây dựng công cụ CLI Python xử lý hàng loạt bất biến có chế độ Dry-Run**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Processing hundreds or thousands of local files, CSVs, JSON payloads, or media assets from the command line.
- Replacing ad-hoc Python notebooks or one-off scripts with a repeatable, testable CLI utility.
- Ensuring partial failures halfway through a batch do not leave half-written files or duplicate side effects.
- Adding progress reporting, structured logging, and summary exit codes for CI or cron integration.

**Sample Prompts (EN / VI):**
- *"Use `aut-python-cli-batch-processor` to execute Building Idempotent Python CLI Batch Processors with Dry-Run Mode for my current project."*
- *"Áp dụng skill `aut-python-cli-batch-processor` (Xây dựng công cụ CLI Python xử lý hàng loạt bất biến có chế độ Dry-Run) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Building Idempotent Python CLI Batch Processors with Dry-Run Mode."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Every mutating operation must support `--dry-run` and log the exact planned action without modifying disk or remote state.
- Write outputs atomically: write to a temporary file in the target directory, `fsync`, and `os.replace()` onto the destination.
- Make each item idempotent by checking destination hashes, marker files, or a local SQLite/JSONL checkpoint before processing.
- Return explicit exit codes: `0` for full success, `1` for fatal/usage error, and a distinct code (e.g. `2`) for partial item failures.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Input & Output Paths** | Source directory/glob pattern, output directory, and whether in-place modification or side-by-side output is required. |
| **CLI Library Preference** | Standard library `argparse` (zero-dependency) or `typer`/`click` with `rich` progress output. |
| **Idempotency & Resume Strategy** | How already-processed items are detected (output file existence, SHA-256 manifest, or SQLite state table). |
| **Concurrency & Error Policy** | Sequential vs. `ThreadPoolExecutor`/`ProcessPoolExecutor` worker count and whether to fail-fast or continue-on-error. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Input & Output Paths": "<Source directory/glob pattern, output directory,>",
  "CLI Library Preference": "<Standard library `argparse` (zero-dependency) or>",
  "Idempotency & Resume Strategy": "<How already-processed items are detected (output>",
  "Concurrency & Error Policy": "<Sequential vs. `ThreadPoolExecutor`/`ProcessPool>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Design CLI Contract and Configuration
  - Define subcommands or flags (`--input`, `--output`, `--dry-run`, `--force`, `--workers`, `--log-level`) with `argparse` or `typer`.
  - Validate input directories and permissions up front using `pathlib.Path` before iterating over any items.

### Step 2: Build Deterministic Item Discovery
  - Collect target files in sorted order (`sorted(root.rglob(pattern))`) so runs and logs are reproducible.
  - Filter out hidden/temporary files and previously completed items based on the checkpoint or output manifest.

### Step 3: Implement Atomic Worker Execution
  - Wrap single-item processing in a pure function returning a typed result (`status: ok | skipped | failed`, `detail`).
  - Write output files to `<dest>.tmp.<pid>` in the same filesystem and atomically swap with `os.replace()`.

### Step 4: Add Dry-Run and Structured Reporting
  - Branch at the side-effect boundary (`if dry_run: logger.info('[DRY-RUN] ...')`) so discovery and validation still execute fully.
  - Emit a final summary table/JSON report with counts for `processed`, `skipped`, `failed`, and elapsed duration.

### Step 5: Write Unit and Integration Tests
  - Test `--dry-run` against a `tmp_path` fixture asserting zero filesystem mutations.
  - Simulate a mid-batch exception and verify a second run resumes cleanly without duplicating already-completed items.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Atomic write rule: temp file MUST reside on the same filesystem/mount as the destination so `os.replace()` is atomic.
- Worker cap: default `max_workers = min(8, (os.cpu_count() or 2) * 2)` for I/O-bound tasks, `os.cpu_count()` for CPU-bound tasks.
- Stream separation: write human logs to `stderr` and machine-readable JSON summaries to `stdout` when `--json` is passed.
- Safe interruption: handle `KeyboardInterrupt` cleanly to flush checkpoints and exit with code `130`.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Using `shutil.move` across filesystems or writing directly to the target path, leaving truncated files on crash.
- [!] Letting a single malformed input file crash a 10,000-item batch instead of isolating per-item exceptions and reporting them at the end.
- [!] Forgetting to close or flush checkpoint files before process exit, losing resume progress.

### Verification Checklist
- [ ] Modular Python CLI script or package with `--dry-run`, `--force`, and structured logging.
- [ ] Atomic file write helper using `tempfile.NamedTemporaryFile(dir=dest.parent, delete=False)` + `os.replace()`.
- [ ] Idempotent skip/resume logic and final summary exit code handling.
- [ ] Pytest suite covering dry-run safety, partial-failure resume, and edge-case filenames.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/aut-python-cli-batch-processor.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\aut-python-cli-batch-processor` (Windows) or `~/.gemini/config/plugins/aut-python-cli-batch-processor` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/aut-python-cli-batch-processor/` into `.agents/skills/aut-python-cli-batch-processor` or `.claude/skills/aut-python-cli-batch-processor`.

### Repository Layout / Cấu trúc tệp
```text
aut-python-cli-batch-processor/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/aut-python-cli-batch-processor/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
