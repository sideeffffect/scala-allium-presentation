#!/usr/bin/env bash
# Called by build.py --record: a fresh demo project in $1.
exec "$(dirname "$0")/../demos/setup.sh" "$1"
