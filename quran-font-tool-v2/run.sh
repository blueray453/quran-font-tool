#!/bin/sh
# Make a report from fonts/ and input/*.txt  ->  output/
# Extra options are passed through, e.g.:  ./run.sh --only 1,4,23 --subset
cd "$(dirname "$0")" || exit 1
python3 qtool.py report "$@"
