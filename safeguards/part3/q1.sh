#!/bin/bash
cd "$(dirname "$0")"; for n in "$@"; do ./run_fetch.sh $n; done
