---
name: aut-python-cli-batch-processor
description: >-
  Use when: Processing hundreds or thousands of local files, CSVs, JSON payloads, or media assets from the command line. Designs resilient Python CLI batch tools using argparse or Typer, pathlib, atomic file writes, checkpointing, and `--dry-run` simulation so interrupted runs can resume safely without corrupting outputs. Produces: Modular Python CLI script or package with `--dry-run`, `--force`, and structured logging. | Kích hoạt khi cần: Xây dựng công cụ CLI Python xử lý hàng loạt bất biến có chế độ Dry-Run - Thiết kế công cụ CLI Python bền bỉ dùng argparse hoặc Typer, pathlib, ghi file nguyên tử, lưu checkpoint và cờ --dry-run giúp chạy lại an toàn khi bị gián đoạn..
---

# Building Idempotent Python CLI Batch Processors with Dry-Run Mode (Xây dựng công cụ CLI Python xử lý hàng loạt bất biến có chế độ Dry-Run)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Workflow Automation & Scripting | **Repository:** `vbc-official/aut-python-cli-batch-processor`
> **VI Summary:** Thiết kế công cụ CLI Python bền bỉ dùng argparse hoặc Typer, pathlib, ghi file nguyên tử, lưu checkpoint và cờ --dry-run giúp chạy lại an toàn khi bị gián đoạn.

## 1. When to Use / Khi nào kích hoạt
- Processing hundreds or thousands of local files, CSVs, JSON payloads, or media assets from the command line.
- Replacing ad-hoc Python notebooks or one-off scripts with a repeatable, testable CLI utility.
- Ensuring partial failures halfway through a batch do not leave half-written files or duplicate side effects.
- Adding progress reporting, structured logging, and summary exit codes for CI or cron integration.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Every mutating operation must support `--dry-run` and log the exact planned action without modifying disk or remote state.
- Write outputs atomically: write to a temporary file in the target directory, `fsync`, and `os.replace()` onto the destination.
- Make each item idempotent by checking destination hashes, marker files, or a local SQLite/JSONL checkpoint before processing.
- Return explicit exit codes: `0` for full success, `1` for fatal/usage error, and a distinct code (e.g. `2`) for partial item failures.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Input & Output Paths** | Source directory/glob pattern, output directory, and whether in-place modification or side-by-side output is required. |
| **CLI Library Preference** | Standard library `argparse` (zero-dependency) or `typer`/`click` with `rich` progress output. |
| **Idempotency & Resume Strategy** | How already-processed items are detected (output file existence, SHA-256 manifest, or SQLite state table). |
| **Concurrency & Error Policy** | Sequential vs. `ThreadPoolExecutor`/`ProcessPoolExecutor` worker count and whether to fail-fast or continue-on-error. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Atomic write rule: temp file MUST reside on the same filesystem/mount as the destination so `os.replace()` is atomic.
- Worker cap: default `max_workers = min(8, (os.cpu_count() or 2) * 2)` for I/O-bound tasks, `os.cpu_count()` for CPU-bound tasks.
- Stream separation: write human logs to `stderr` and machine-readable JSON summaries to `stdout` when `--json` is passed.
- Safe interruption: handle `KeyboardInterrupt` cleanly to flush checkpoints and exit with code `130`.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Using `shutil.move` across filesystems or writing directly to the target path, leaving truncated files on crash.
- [!] Letting a single malformed input file crash a 10,000-item batch instead of isolating per-item exceptions and reporting them at the end.
- [!] Forgetting to close or flush checkpoint files before process exit, losing resume progress.

### Verification Checklist
- [ ] Modular Python CLI script or package with `--dry-run`, `--force`, and structured logging.
- [ ] Atomic file write helper using `tempfile.NamedTemporaryFile(dir=dest.parent, delete=False)` + `os.replace()`.
- [ ] Idempotent skip/resume logic and final summary exit code handling.
- [ ] Pytest suite covering dry-run safety, partial-failure resume, and edge-case filenames.
