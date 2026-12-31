# build.sh dev|release : builds with the open editor, or in batch mode when no editor is running
. "/c/Users/jan22/Desktop/backrooms game/ArtSource/ed.sh"; M=BuildDev; O=Dev; [ "$1" = release ] && M=BuildRelease && O=Windows
if tasklist | grep -q "^Unity.exe"; then unity command script eval --auto-import true --code "return Backrooms.EditorTools.GameBuilder.$M();" --timeout 1500 2>&1 | head -c 1500; echo
else "/c/Program Files/Unity/Hub/Editor/6000.7.1f1/Editor/Unity.exe" -batchmode -quit -projectPath "$(pwd -W)" -executeMethod Backrooms.EditorTools.GameBuilder.$M -logFile "$(pwd -W)/../Captures/build_$1.log"; echo "exit $?"; grep -E "error CS|Build Finished|BuildFailed|Shader error|another Unity instance" "../Captures/build_$1.log" | sort | uniq | head; fi
ls -l --time-style=+%H:%M:%S ../Builds/$O/Backshots_Data/Managed/Assembly-CSharp.dll | awk '{print $6}'
