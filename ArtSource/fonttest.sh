cd "/c/Users/jan22/Desktop/backrooms game"; bash ArtSource/build.sh dev | tee Captures/build.txt; grep -q "error CS" Captures/build.txt && exit 1
D="$(pwd -W)/Captures/font"; rm -rf Captures/font; mkdir -p Captures/font; W="-screen-fullscreen 0 -screen-width 960 -screen-height 540 -bot -port 7931"; X=Builds/Dev/Backshots.exe
$X $W -autohost -players 2 -level 1 -god -wipe 40 -botname Host -shots "$D" -quitafter 72 -logFile "$D/host.log" >/dev/null 2>&1 & sleep 2
$X $W -autojoin 127.0.0.1 -god -botname Gast -shots "$D" -leave 25 -quitafter 68 -logFile "$D/c.log" >/dev/null 2>&1 & wait
for f in host c; do echo "## $f"; grep -oh "fonts=[A-Za-z]*" Captures/font/$f.log | sort | uniq -c; grep -hE "LEAVE|JOIN|LEVEL|PHASE|No interface|^[A-Za-z.]*Exception" Captures/font/$f.log | cut -c1-110; done; ls Captures/font
