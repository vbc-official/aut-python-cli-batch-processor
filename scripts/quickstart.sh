#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="228"
SKILL_SLUG="aut-python-cli-batch-processor"
REPO_URL="https://github.com/vbc-official/aut-python-cli-batch-processor.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Input & Output Paths" "Source directory/glob pattern, output directory, and whether in-place modification or side-by-side output is required."
  printf '  - %s: %s\n' "CLI Library Preference" "Standard library `argparse` (zero-dependency) or `typer`/`click` with `rich` progress output."
  printf '  - %s: %s\n' "Idempotency & Resume Strategy" "How already-processed items are detected (output file existence, SHA-256 manifest, or SQLite state table)."
  printf '  - %s: %s\n' "Concurrency & Error Policy" "Sequential vs. `ThreadPoolExecutor`/`ProcessPoolExecutor` worker count and whether to fail-fast or continue-on-error."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Modular Python CLI script or package with `--dry-run`, `--force`, and structured logging."
  printf '%s\n' "2. [ ] Atomic file write helper using `tempfile.NamedTemporaryFile(dir=dest.parent, delete=False)` + `os.replace()`."
  printf '%s\n' "3. [ ] Idempotent skip/resume logic and final summary exit code handling."
  printf '%s\n' "4. [ ] Pytest suite covering dry-run safety, partial-failure resume, and edge-case filenames."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
