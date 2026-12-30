#!/bin/sh
# Which formulas of PySDM could return twice the right value with every unit test green?
# usage: sh measure.sh [FOLDER]      (about 20 minutes on 4 cores; needs curl and Python 3.11 or newer)
# It downloads PySDM 3.2.0 from PyPI into FOLDER, runs the unit tests once to see which formula each test calls,
# then doubles one formula at a time in memory and runs the tests that call it. The files of PySDM are not changed.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd); W=${1:-/tmp/pysdm-check}; mkdir -p "$W/rec" "$W/twice"; W=$(cd "$W" && pwd)
export NUMBA_DISABLE_JIT=1 JAX_PLATFORMS=cpu PYTHONPATH="$HERE/../../pysdm" PY="${PY:-$W/venv/bin/python}" W
if [ ! -x "$PY" ]; then
  python3 -m venv "$W/venv"
  "$PY" -m pip install -q "PySDM==3.2.0" PyMPDATA pytest matplotlib jax
fi
if [ ! -d "$W/pysdm-3.2.0" ]; then
  curl -sSL -o "$W/pysdm-3.2.0.tar.gz" "$(curl -s https://pypi.org/pypi/PySDM/3.2.0/json | python3 -c 'import json,sys; print([u["url"] for u in json.load(sys.stdin)["urls"] if u["packagetype"]=="sdist"][0])')"
  tar -xzf "$W/pysdm-3.2.0.tar.gz" -C "$W"
fi
cd "$W/pysdm-3.2.0"
HW_WATCH=$("$PY" "$HERE/summary.py" names .); export HW_WATCH
find ${TESTS:-tests/unit_tests} -name "test_*.py" | sort | xargs -P 4 -I{} sh -c 'n=$(echo "$1" | tr / _); HW_OUT="$W/rec/$n.json" timeout 900 "$PY" -m pytest -q -p no:cacheprovider -p formulas "$1" >"$W/rec/$n.log" 2>&1 || true' _ {}
"$PY" "$HERE/summary.py" plan "$W"
ls "$W"/twice/*.args | xargs -P 4 -I{} sh -c 'b=${1%.args}; HW_WATCH=$(cat "$b.name") HW_FACTOR=2 HW_OUT="$b.json" timeout 900 "$PY" -m pytest -q -x -p no:cacheprovider -p formulas "@$b.args" >"$b.log" 2>&1 || true' _ {}
"$PY" "$HERE/summary.py" table "$W" > "$W/formulas.csv"
tail -n +2 "$W/formulas.csv" | cut -d, -f3 | sort | uniq -c
