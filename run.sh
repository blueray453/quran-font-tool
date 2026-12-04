#!/bin/sh
# Make a report from fonts/ and input/  ->  output/
# Extra options are passed through, e.g.:  ./run.sh --only F1,T1,C1
cd "$(dirname "$0")" || exit 1
python3 qtool.py report "$@"
