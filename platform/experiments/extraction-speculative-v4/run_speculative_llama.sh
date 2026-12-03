#!/usr/bin/env bash
set -euo pipefail

# Runnable llama-speculative CLI script for local GGUF hardware.
# Pairs Qwen2.5-0.5B or Qwen2.5-1.5B (draft) with Qwen2.5-7B-Instruct-Q4_K_M (target).
# Note: llama-speculative and GGUF weights are not bundled in this VM;
# use --dry-run to inspect the exact command without executing.

MODEL_DIR="${MODEL_DIR:-./models}"
DRAFT_SIZE="${DRAFT_SIZE:-0.5B}"
DRAFT_MAX="${DRAFT_MAX:-4}"
DRAFT_P_MIN="${DRAFT_P_MIN:-0.5}"
CTX_SIZE="${CTX_SIZE:-2048}"
N_PREDICT="${N_PREDICT:-128}"
THREADS="${THREADS:-8}"
PROMPT_FILE="${PROMPT_FILE:-}"
DRY_RUN=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --model-dir) MODEL_DIR="$2"; shift 2 ;;
    --draft-size) DRAFT_SIZE="$2"; shift 2 ;;
    --draft-max) DRAFT_MAX="$2"; shift 2 ;;
    --draft-p-min) DRAFT_P_MIN="$2"; shift 2 ;;
    --ctx-size) CTX_SIZE="$2"; shift 2 ;;
    --n-predict) N_PREDICT="$2"; shift 2 ;;
    --threads) THREADS="$2"; shift 2 ;;
    --prompt-file) PROMPT_FILE="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

TARGET_GGUF="${MODEL_DIR}/qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf"
case "${DRAFT_SIZE}" in
  0.5B) DRAFT_GGUF="${MODEL_DIR}/qwen2.5-0.5b-instruct-q4_k_m.gguf" ;;
  1.5B) DRAFT_GGUF="${MODEL_DIR}/qwen2.5-1.5b-instruct-q4_k_m.gguf" ;;
  *) echo "Unsupported DRAFT_SIZE=${DRAFT_SIZE}; expected 0.5B or 1.5B" >&2; exit 2 ;;
esac

LLAMA_BIN="${LLAMA_SPECULATIVE_BIN:-llama-speculative}"

CMD=(
  "${LLAMA_BIN}"
  -m "${TARGET_GGUF}"
  -md "${DRAFT_GGUF}"
  --draft-max "${DRAFT_MAX}"
  --draft-p-min "${DRAFT_P_MIN}"
  -c "${CTX_SIZE}"
  -n "${N_PREDICT}"
  -t "${THREADS}"
  --cache-reuse 256
  --temp 0
)

if [[ -n "${PROMPT_FILE}" ]]; then
  CMD+=(-f "${PROMPT_FILE}")
else
  CMD+=(-p "Extract the single best supporting span ID (e.g. S1..S8) or ABSENT.")
fi

if [[ "${DRY_RUN}" -eq 1 ]]; then
  printf 'DRY_RUN:'
  printf ' %q' "${CMD[@]}"
  printf '\n'
  exit 0
fi

if ! command -v "${LLAMA_BIN}" >/dev/null 2>&1; then
  echo "Error: '${LLAMA_BIN}' not found in PATH. Run with --dry-run or install llama.cpp." >&2
  exit 1
fi

if [[ ! -f "${TARGET_GGUF}" ]]; then
  echo "Error: Target GGUF not found at ${TARGET_GGUF}" >&2
  exit 1
fi

if [[ ! -f "${DRAFT_GGUF}" ]]; then
  echo "Error: Draft GGUF not found at ${DRAFT_GGUF}" >&2
  exit 1
fi

exec "${CMD[@]}"
