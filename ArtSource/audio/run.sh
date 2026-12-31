#!/bin/sh
d="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; s="$1"; shift
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --factory-startup --python "$d/$s" -- "$@"
