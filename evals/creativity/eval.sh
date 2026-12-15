#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export EVAL_CACHE="${EVAL_CACHE:-$HOME/.cache/trip-sitter-evals}"
mkdir -p "$EVAL_CACHE"
export HF_HOME="$EVAL_CACHE/hf" UV_CACHE_DIR="$EVAL_CACHE/uv"
export UV_PYTHON_INSTALL_DIR="$EVAL_CACHE/python" TMPDIR="$EVAL_CACHE"
export XDG_CACHE_HOME="$EVAL_CACHE" PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
run=(uv run --no-project --python 3.12 --with 'jsonschema>=4.18')
case "$1" in
  dat) "${run[@]}" --with scipy==1.15.3 score.py dat "$2" ;;
  noveltybench)
    "${run[@]}" --index https://download.pytorch.org/whl/cpu \
        --with torch==2.8.0+cpu --with transformers==4.57.3 \
        --with sentencepiece --with protobuf --with rouge-score --with sacrebleu --with anthropic --with openai \
        score.py noveltybench "$2" ;;
  aut) "${run[@]}" score.py aut "$2" ;;
  generate) "${run[@]}" generate.py "${@:2}" ;;
  test) "${run[@]}" python -m unittest -v ;;
  floor) "${run[@]}" summarize.py floor ;;
  summary) "${run[@]}" summarize.py ;;
  *) exit 2 ;;
esac
