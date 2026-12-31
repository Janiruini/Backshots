#!/bin/bash
# usage: run.sh howler Howler v1   (build + preview; retries once if Blender crashes)
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; T="/c/Users/jan22/AppData/Local/Temp/claude/s/088500242616/scratchpad/monsters/$2.blend"
mv -f "$T" "$T.old" 2>/dev/null
for n in 1 2; do "$B" --background --factory-startup --python "$1.py" 2>&1 | grep --line-buffered -E "^\[|Error|Traceback|height|line " ; [ -f "$T" ] && break; echo "BUILD FAILED try $n"; done
[ -f "$T" ] && "$B" --background --factory-startup --python preview.py -- "$2" "$3" 2>&1 | grep --line-buffered -E "^\[|Error|Traceback|line"
