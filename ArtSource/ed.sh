# helpers for driving the open editor: ready | play | stop | ev FILE | shot NAME | errs
export PATH="$LOCALAPPDATA/Unity/bin:$PATH"; cd "/c/Users/jan22/Desktop/backrooms game/Backshots"
ready(){ for i in $(seq 1 45); do unity command editor status 2>&1 | grep -q "status: ready" && return; sleep 1; done; echo notready; }
play(){ code "UnityEditor.EditorUtility.audioMasterMute = true; return 1;" >/dev/null; unity command editor.playmode start >/dev/null 2>&1; for i in $(seq 1 30); do unity command editor status 2>&1 | grep -q "playMode: playing" && return; sleep 1; done; echo notplaying; }
stop(){ unity command editor.playmode stop >/dev/null 2>&1; sleep 1; }
code(){ unity command script eval --auto-import true --code "$1" --timeout 60 2>&1 | head -c 4000; echo; }
shot(){ unity command capture game_view --width 1600 --height 900 --source camera --output-path "../Captures/$1.png" 2>&1 | grep -i error; }
comp(){ unity command asset refresh --timeout 95 >/dev/null 2>&1; ready; unity command script recompile_status 2>&1 | grep -E "^(failed|errors)" | head -c 3000; }
errs(){ unity command console get --tail 40 --level warn 2>&1 | grep -o '"message":"[^"]\{0,420\}' | grep -v "UAL00\|UAC\|CS0" | sort | uniq -c | tail -${1:-12}; }
res(){ code 'UnityEditor.PlayModeWindow.SetCustomRenderingResolution(1600,900,"cap"); return "ok";'; }
at(){ code "var c=Camera.main; Backrooms.PlayerAvatar.Local.Teleport(new Vector3($1,$2,$3),$4f); Backrooms.PlayerController.I.bot=true; Backrooms.PlayerController.I.botYaw=$4f; Backrooms.PlayerController.I.botPitch=$5f; return \"\";" >/dev/null; sleep 1; }
