#!/bin/bash
# usage: run_tex.sh file.py Name Name ...   (6 parallel)
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
f=$1; shift; printf '%s\n' "$@" | xargs -P 6 -I{} "$PY" $f {}
