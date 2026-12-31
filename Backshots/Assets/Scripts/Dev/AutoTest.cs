#if DEBUG || UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Backrooms
{
    /// <summary>
    /// Command-line bots for development builds:
    /// -autohost | -autojoin IP, -port N, -bot, -players N (start when N are in), -level N, -god, -shots DIR, -quitafter S, -botname X
    /// </summary>
    public class AutoTest : MonoBehaviour
    {
        static string[] args; static string Arg(string n) { int i = Array.IndexOf(args, n); return i >= 0 && i + 1 < args.Length ? args[i + 1] : null; } static bool Has(string n) => Array.IndexOf(args, n) >= 0;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)] static void Mute() { args = Environment.GetCommandLineArgs(); Prefs.Muted |= !Application.isEditor && (Has("-autohost") || Has("-autojoin") || Has("-shots")); if (Prefs.Muted) { Prefs.ApplyVolume(); Prefs.LizardOverride = Arg("-botname") is "Bot2" or "Bot4"; } }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Boot() { args = Environment.GetCommandLineArgs(); if (Application.isEditor || !(Has("-autohost") || Has("-autojoin") || Has("-shots"))) return; var g = new GameObject("AutoTest"); DontDestroyOnLoad(g); g.AddComponent<AutoTest>(); }

        float started, nextLog, nextShot, stuck, retry, phaseT; int frames, shot, stuckCount, resets; float frameT, worst; bool host, bot, god; string dir; List<Vector3> path = new(); Vector3 lastPos, goal; Interactable target; Phase lastPhase = (Phase)99; Life lastLife = (Life)99; bool jumped, downed, wiped; static bool left; int lastLevel = -1;
        static void Log(string s) => Debug.Log($"[TEST] {Time.realtimeSinceStartup:0.0} {s}");

        void Start()
        {
            host = Has("-autohost"); bot = Has("-bot"); god = Has("-god"); dir = Arg("-shots"); if (Arg("-botname") is { } n) Prefs.NameOverride = n; started = Time.realtimeSinceStartup; GameDirector.LevelLoaded += l => Log($"LEVEL {l} hash={Hash():X8}"); GameDirector.Kissed += (a, b) => { Log($"KISS {a.PlayerName} -> {(b ? b.PlayerName : "couch")} san={(PlayerAvatar.Local && PlayerAvatar.Local.Control ? PlayerAvatar.Local.Control.sanity : 0):0}"); StartCoroutine(Snap()); }; Application.logMessageReceived += (m, st, t) => { if (t is LogType.Exception or LogType.Error) Console.Error.WriteLine(m + st); };
            QualitySettings.vSyncCount = 0; Application.targetFrameRate = Has("-fps") ? int.Parse(Arg("-fps")) : 60;
        }
        /// <summary>Same value on every machine proves the level was generated identically.</summary>
        static int Hash() { var D = LevelInstance.Current.data; int h = 17; void A(float v) => h = h * 31 + Mathf.RoundToInt(v * 100); foreach (var i in D.interacts) { A((int)i.kind); A(i.pos.x); A(i.pos.y); A(i.pos.z); A(i.arg); } foreach (var b in D.ex) A(b); foreach (var b in D.ez) A(b); foreach (var p in D.props) { A(p.pos.x); A(p.pos.z); } A(D.code); return h; }

        void Update()
        {
            float t = Time.realtimeSinceStartup - started; frames++; frameT += Time.unscaledDeltaTime; worst = Mathf.Max(worst, Time.unscaledDeltaTime); var S = GameSession.I; var D = GameDirector.I; var me = PlayerAvatar.Local; if (Arg("-quitafter") is { } q && t > float.Parse(q)) { Log("QUIT"); Application.Quit(); return; }
            if (dir != null && t > 3 && Time.time > nextShot) { nextShot = Time.time + 6; System.IO.Directory.CreateDirectory(dir); ScreenCapture.CaptureScreenshot($"{dir}/{Prefs.Name}_{shot++:000}.png"); }
            if (S && !S.Running && !S.Busy && t > 1.5f && t > retry) { retry = t + 5; ushort p = ushort.TryParse(Arg("-port"), out var pp) ? pp : GameSession.Port; if (host) Log("HOST " + S.HostLan(p)); else if (Arg("-autojoin") is { } ip) Log("JOIN " + S.JoinDirect(ip + ":" + p) + " " + S.Status); }
            if (t > nextLog) { nextLog = t + 5; Log($"players={PlayerAvatar.All.Count} skins={string.Concat(PlayerAvatar.All.OrderBy(p => p.OwnerClientId).Select(p => p.IsLizard ? "E" : "M"))} widths={GameUI.I.FontWidths()} vol={AudioListener.volume} fonts={(UiFonts.Ok ? "ok" : "LOST")} fps={frames / Mathf.Max(.01f, frameT):0} worst={worst * 1000:0}ms monsters={string.Join(",", MonsterAI.All.Select(m => m.kind + ":" + m.S))} me={(me ? me.Life + " hp" + me.Health.Value.ToString("0") + " san" + (me.Control ? me.Control.sanity.ToString("0") : "") + " pos" + me.transform.position.ToString("0.0") : "-")} obj={(D && D.IsSpawned && LevelInstance.Current ? D.Objective() : "")}"); frames = 0; frameT = worst = 0; }
            if (!D || !D.IsSpawned || !me || !me.Control) return; if (D.Phase != lastPhase) { lastPhase = D.Phase; phaseT = Time.time; Log("PHASE " + lastPhase); } if (me.Life != lastLife) { lastLife = me.Life; Log("LIFE " + lastLife); }
            if (D.IsServer) { if (god) foreach (var p in PlayerAvatar.All) if (p.Life is Life.Alive or Life.Downed) { p.Health.Value = 100; if (p.Life == Life.Downed) p.LifeVar.Value = (byte)Life.Alive; } if (D.Phase == Phase.Lobby && Time.time - phaseT > 4 && PlayerAvatar.All.Count >= (int.TryParse(Arg("-players"), out var n) ? n : 1)) { phaseT = Time.time + 20; if (!jumped && int.TryParse(Arg("-level"), out var lv)) { jumped = true; D.DebugGoTo(lv); } else D.StartRun(1); } }
            if (D.IsServer && D.Phase == Phase.Playing)
            {   // -down T: knocks the second player down; -wipe T: everybody, to test the failure screen and the restart
                if (!downed && float.TryParse(Arg("-down"), out var dt) && Time.time - phaseT > dt) { downed = true; var v = PlayerAvatar.All.FirstOrDefault(p => p != me); if (v) { Log("DOWN " + v.PlayerName); v.Health.Value = 1; v.ServerDamage(500, "test"); } }
                if (!wiped && float.TryParse(Arg("-wipe"), out var wt) && Time.time - phaseT > wt) { wiped = true; Log("WIPE"); foreach (var p in PlayerAvatar.All.ToArray()) { p.Health.Value = 1; p.ServerDamage(500, "test"); } }
            }
            Voices(me);
            if (!left && float.TryParse(Arg("-leave"), out var lt) && t > lt) { left = true; Log("LEAVE"); GameSession.I.Leave(); return; }
            if (!navRunning && D.IsServer && int.TryParse(Arg("-nav"), out var nav)) StartCoroutine(NavTest(nav)); if (navRunning) return;
            if (Has("-altar") && D.IsServer && D.Phase == Phase.Playing) { ShowAltar(me, D); return; }
            if (Has("-film") && D.Phase == Phase.Playing && LevelInstance.Current.data.index == 5) { Pose(me, D); return; }
            if (bot) Drive(me, D);
        }
        System.Collections.IEnumerator Snap() { for (int i = 0; i < 3; i++) { yield return new WaitForSeconds(i == 0 ? .8f : .35f); if (dir != null) ScreenCapture.CaptureScreenshot($"{dir}/{Prefs.Name}_kiss{Time.time:0.0}_{i}.png"); } }
        /// <summary>-film: Bot1 walks up to the nearest cameraman and lets itself be filmed, everybody else waits near the entrance.</summary>
        float poseT; void Pose(PlayerAvatar me, GameDirector D)
        {
            var c = me.Control; c.bot = true; c.botMove = Vector2.zero; me.Flash.Value = false; if (me.Slot.Value > 0 && D.Phase == Phase.Playing) { var L = LevelInstance.Current.data; if (me.Slot.Value == 2 && PlayerAvatar.All.Find(p => p.Slot.Value == 1) is { } b) { var side = b.transform.position + b.transform.right * 2.6f; if ((me.transform.position - side).magnitude > .8f && Time.time > poseT) { poseT = Time.time + 5; me.Teleport(side, 0); } Look(c, b.Eye + b.transform.forward * .4f - me.Eye + Vector3.down * .4f); } return; }
            if (me.InScene || me.Life != Life.Alive) return; var m = MonsterAI.All.Where(x => x.kind == MonsterKind.Cameraman).OrderBy(x => (x.transform.position - me.transform.position).sqrMagnitude).FirstOrDefault(); if (!m) return;
            if (me.Filmed.Value == 0 && Time.time > poseT) { poseT = Time.time + 6; var at = m.transform.position + m.transform.forward * 3.4f; if (UnityEngine.AI.NavMesh.SamplePosition(at, out var h, 1, -1) && LevelInstance.Current.Sees(m.transform.position, h.position)) me.Teleport(h.position + Vector3.up * .05f, 0); else poseT = Time.time + .5f; } Look(c, m.transform.position + Vector3.up * 1.5f - me.Eye);
        }
        /// <summary>-altar: stands in front of the bring-back button and shows it empty, then loaded, then with a loose soul beside it.</summary>
        float altarT; int altarStep;
        void ShowAltar(PlayerAvatar me, GameDirector D)
        {
            var a = LevelInstance.Current.items.Find(i => i.kind == Kind.Altar); if (!a) return; var at = Flat(a.transform.position + a.transform.forward * 1.45f); me.Control.bot = true; me.Control.botMove = Vector2.zero; me.Control.sanity = 100; me.Health.Value = 100; Look(me.Control, a.Focus - me.Eye);
            if (altarStep == 0) { altarT = Time.time; altarStep = 1; me.Teleport(at + Vector3.up * .05f, a.transform.eulerAngles.y + 180); } if (altarStep == 1 && Time.time - altarT > 7) { altarStep = 2; D.SoulsIn.Value = 1; }
            if (altarStep == 2 && Time.time - altarT > 13) { altarStep = 3; D.DropItem(ItemType.Soul, a.transform.position + a.transform.forward * .6f + a.transform.right * .55f, Vector3.zero, false); }
        }

        // -talk: everybody hums a synthetic voice. -kill T: the first two bots die for good after T seconds;
        float nextHear, tone; bool killed; readonly Dictionary<PlayerAvatar, int> heard = new(); string lastHear = "";
        float[] Hum() { var f = new float[640]; for (int i = 0; i < f.Length; i++) { tone += 1 / 16000f; float e = Mathf.Max(0, Mathf.Sin(tone * 2 * Mathf.PI * 2.5f)); for (int h = 1; h < 9; h++) f[i] += Mathf.Sin(tone * 2 * Mathf.PI * 140 * h) / h * e * .16f; } if (tone > 1000) tone = 0; return f; }
        void Voices(PlayerAvatar me)
        {
            var D = GameDirector.I; if (Has("-talk") && VoiceChat.TestVoice == null) VoiceChat.TestVoice = Hum;
            if (D.IsServer && D.Phase == Phase.Playing && !killed && float.TryParse(Arg("-kill"), out var kt) && Time.time - phaseT > kt) { killed = true; foreach (var v in PlayerAvatar.All.Where(p => p != me).OrderBy(p => p.Slot.Value).Take(2)) { Log("KILL " + v.PlayerName); v.Bleed.Value = 0; v.LifeVar.Value = (byte)Life.Dead; } }
            if (bot && me.Life == Life.Dead && me.Control.spectating && me.GhostWait <= 0 && !me.GhostActive) me.Control.Haunt();
            if (Time.time < nextHear) return; nextHear = Time.time + 1; var l = new List<string>(); foreach (var p in PlayerAvatar.All) { if (p == me || !p.Voice) continue; heard.TryGetValue(p, out int o); int n = p.Voice.Heared; heard[p] = n; l.Add($"{p.PlayerName}:{p.Life}:{(n > o ? p.Voice.Heard.ToString() : "-")}"); }
            var s = $"{me.Life} watch={(PlayerAvatar.ById(me.Watch.Value) is { } w ? w.PlayerName : "-")} ghosts={string.Join("+", MiniGhost.All.Where(g => g && g.who).Select(g => g.who.PlayerName))} | {string.Join(" ", l)}"; if (s != lastHear) { lastHear = s; Log("HEAR " + s + "  " + string.Join(" ", PlayerAvatar.All.Where(p => p != me && p.Voice).Select(p => p.Voice.Space))); }
        }

        void Drive(PlayerAvatar me, GameDirector D)
        {
            var c = me.Control; c.bot = true; c.botRevive = null; c.botMove = Vector2.zero; if (D.Phase != Phase.Playing || me.Life != Life.Alive) { path.Clear(); target = null; return; } var W = LevelInstance.Current; var L = W.data; if (L.index != lastLevel) { lastLevel = L.index; path.Clear(); target = null; stuck = 0; } if (god) c.sanity = 100; c.stamina = 1; c.battery = 1; if (me.Inv.Value.Find(ItemType.Flashlight) is >= 0 and < Inventory.Hot and var torch) c.selected = torch; if (!me.Flash.Value && L.index != 3) me.Flash.Value = true;
            if (!god && PlayerAvatar.All.Where(p => p != me && p.Life == Life.Downed).OrderBy(p => (p.transform.position - me.transform.position).sqrMagnitude).FirstOrDefault() is { } hurt)
            {
                target = null; if ((hurt.transform.position - me.transform.position).magnitude < 2.4f) { Look(c, hurt.transform.position - me.Eye); path.Clear(); if (me.Reviving.Value == 0) Log("REVIVE " + hurt.PlayerName); c.botRevive = hurt; return; }
                if (Time.time > repath) { repath = Time.time + 1; goal = Flat(hurt.transform.position); path = Path(L, me.transform.position, goal); }
                if (path.Count > 0) { Walk(me, c, L); return; }
            }
            var altar = W.items.Find(i => i.kind == Kind.Altar); bool rescue = !god && PlayerAvatar.All.Any(p => p.Life == Life.Dead);
            if (rescue && (me.HasItem(ItemType.Soul) || D.SoulsIn.Value > 0)) { if (target != altar) { target = altar; path.Clear(); } } else if (target == altar) target = null;
            if (rescue && target != altar && me.HasSpace && DroppedItem.All.FirstOrDefault(d => d.Item.Value == (byte)ItemType.Soul) is { } soul)
            {
                target = null; if ((soul.transform.position - me.Eye).magnitude < 2.6f) { Look(c, soul.Aim - me.Eye); if (Time.time > repath) { repath = Time.time + 1; Log("SOUL picked up"); D.PickDroppedRpc(soul.NetworkObject); } path.Clear(); return; }
                if (Time.time > repath || path.Count == 0) { repath = Time.time + 1; goal = Flat(soul.transform.position); path = Path(L, me.transform.position, goal); } Walk(me, c, L); return;
            }
            int need = GameDirector.Need(L.index); Vector3 g; if (D.Step >= need && !(target && target == altar)) { g = L.exitZone.center; target = null; } else { if (!target || target.used || (target.kind == Kind.FuseBox && !me.HasItem(ItemType.Fuse))) Choose(me, D, W); if (!target) { Loose(me); if (path.Count == 0) return; g = goal; } else g = target.transform.position; }
            g.y = 0; if ((g - goal).sqrMagnitude > .01f || path.Count == 0) { goal = g; path = Path(L, me.transform.position, g); }
            var pos = me.transform.position; if (target && (target.Focus - me.Eye).magnitude < 2.6f && !L.Blocked(pos.x, pos.z, Mathf.Lerp(target.Focus.x, pos.x, .15f), Mathf.Lerp(target.Focus.z, pos.z, .15f))) { Look(c, target.Focus - me.Eye); stuck += Time.deltaTime; if (stuck > .8f) { stuck = 0; D.InteractRpc(target.id, target.kind == Kind.Keypad ? L.code : 0); Log($"USE {target.kind} {target.id}"); target = null; path.Clear(); } return; }
            Walk(me, c, L);
        }
        float repath, wayT; Vector3 lastWay;
        void Walk(PlayerAvatar me, PlayerController c, LevelData L)
        {
            var pos = me.transform.position;
            while (path.Count > 1 && Flat(path[0] - pos).magnitude < (Centre(L, path[0]) ? L.index == 5 ? 1.35f : .8f : .35f)) path.RemoveAt(0); var d = Flat(path[0] - pos); if (d.magnitude < .15f && path.Count == 1) return; Look(c, d); var rel = Quaternion.Inverse(Quaternion.Euler(0, me.transform.eulerAngles.y, 0)) * d.normalized; c.botMove = new Vector2(rel.x, rel.z); c.botSprint = true;
            if (path[0] != lastWay) { lastWay = path[0]; wayT = Time.time; } else if (Time.time - wayT > 3) { c.botMove = new Vector2(Mathf.Sin(Time.time * 2) > 0 ? 1 : -1, .5f); if (Time.time - wayT > 8) { wayT = Time.time; stuckCount++; Log($"STUCK #{stuckCount} level={L.index} at {pos:0.0} next {path[0]:0.0} goal {goal:0.0}"); me.Teleport(path[0] + Vector3.up * .1f, me.transform.eulerAngles.y); } }
            if ((pos - lastPos).magnitude > .25f) { lastPos = pos; stuck = 0; } else { stuck += Time.deltaTime; if (stuck > .7f) c.botMove = new Vector2(Mathf.Sin(Time.time * 3) > 0 ? 1 : -1, .4f); if (stuck > 5) { stuck = 0; stuckCount++; Log($"STUCK #{stuckCount} level={L.index} at {pos:0.0} next {path[0]:0.0} goal {goal:0.0}"); me.Teleport(path[0] + Vector3.up * .1f, me.transform.eulerAngles.y); } }
        }
        /// <summary>Furniture stands on cell centres, so those waypoints count from farther away.</summary>
        static bool Centre(LevelData L, Vector3 p) { var c = L.CellOf(p); return L.In(c.x, c.y) && Flat(L.Center(c.x, c.y) - p).magnitude < .1f; }
        /// <summary>-nav N: loads N random maps per level and checks that a body-wide path leads from the entrance to every object and the exit.</summary>
        System.Collections.IEnumerator NavTest(int n)
        {
            navRunning = true; int bad = 0, total = 0;
            for (int l = int.TryParse(Arg("-navfrom"), out var from) ? from : 1; l <= GameDirector.LastLevel; l++) for (int k = 0; k < n; k++)
            {
                var D = GameDirector.I; while (D.Phase == Phase.Loading) yield return null; D.DebugGoTo(l); yield return new WaitForSeconds(.5f); while (D.Phase != Phase.Playing || D.Level != l) yield return null; yield return null;
                var W = LevelInstance.Current; int fail = 0; UnityEngine.AI.NavMesh.SamplePosition(W.data.spawn, out var s, 2, -1); var path = new UnityEngine.AI.NavMeshPath();
                void Check(string what, Vector3 at) { total++; bool ok = false; foreach (float r in new[] { .6f, 1.2f, 1.8f }) if (UnityEngine.AI.NavMesh.SamplePosition(at, out var h, r, -1) && UnityEngine.AI.NavMesh.CalculatePath(s.position, h.position, -1, path) && path.status == UnityEngine.AI.NavMeshPathStatus.PathComplete) { ok = true; break; } if (!ok) { fail++; Log($"NAV BLOCKED level={l} hash={Hash():X8} {what} at {at:0.0}"); } }
                foreach (var it in W.items) if (it.kind is not (Kind.SteamJet or Kind.LockedDoor or Kind.Digit)) Check(it.kind.ToString(), Flat(it.transform.position + (it.kind is Kind.FuseBox or Kind.Valve or Kind.Keypad or Kind.Altar or Kind.Trap or Kind.Breaker or Kind.Fireplace or Kind.Furnace or Kind.Key ? it.transform.forward * (it.kind is Kind.Furnace or Kind.Fireplace ? 1.1f : .6f) : Vector3.zero)));
                if (l >= 3) Check("Exit", Flat(W.data.exitZone.center)); bad += fail;
            }
            Log($"NAV DONE maps={n * GameDirector.LastLevel} checked={total} blocked={bad}"); Application.Quit();
        }
        bool navRunning;
        static Vector3 Flat(Vector3 v) { v.y = 0; return v; } static void Look(PlayerController c, Vector3 d) { c.botYaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; c.botPitch = -Mathf.Atan2(d.y, Flat(d).magnitude) * Mathf.Rad2Deg; }

        void Choose(PlayerAvatar me, GameDirector D, LevelInstance W)
        {
            target = null; float best = 1e9f; var dist = W.data.Distances(W.data.CellOf(me.transform.position)); int spread = me.Slot.Value;
            foreach (var it in W.items) { if (it.used) continue; bool want = W.data.index switch { 1 => me.HasItem(ItemType.Fuse) ? it.kind == Kind.FuseBox : it.kind == Kind.Fuse, 2 => D.UsedCount(Kind.Generator) == 0 ? it.kind == Kind.Generator : it.kind == Kind.Keypad && D.Step == 0, 3 => it.kind == Kind.Valve, 4 => D.Step == 0 ? it.kind == Kind.Breaker : it.kind == Kind.Trap, 5 => it.kind == Kind.Reel, 6 => D.Step == 0 ? it.kind == Kind.Key : it.kind == Kind.Furnace, _ => false }; if (!want) continue; var cell = W.data.CellOf(it.transform.position + it.transform.forward * .3f); float d = W.data.In(cell.x, cell.y) ? dist[cell.x, cell.y] : -1; if (d < 0) { Log($"UNREACHABLE {it.kind} {it.id}"); continue; } d += (it.id * 7 + spread * 13) % 11; if (d < best) { best = d; target = it; } }
        }
        void Loose(PlayerAvatar me) { foreach (var d in DroppedItem.All) if (d.Item.Value == (byte)ItemType.Fuse && !me.HasItem(ItemType.Fuse)) { goal = Flat(d.transform.position); if ((d.transform.position - me.Eye).magnitude < 2.6f) { GameDirector.I.PickDroppedRpc(d.NetworkObject); return; } path = Path(LevelInstance.Current.data, me.transform.position, goal); return; } }

        static List<Vector3> Path(LevelData D, Vector3 a, Vector3 b)
        {
            var from = D.CellOf(a); var to = D.CellOf(b); to.x = Mathf.Clamp(to.x, 0, D.W - 1); to.y = Mathf.Clamp(to.y, 0, D.H - 1); var res = new List<Vector3>(); var dist = D.Distances(to); if (!D.In(from.x, from.y) || dist[from.x, from.y] < 0) { res.Add(b); return res; } var c = from;
            while (c != to) { bool ok = false; for (int d = 0; d < 4; d++) { var n = c + LevelData.Dirs[d]; if (!D.In(n.x, n.y) || dist[n.x, n.y] != dist[c.x, c.y] - 1 || dist[n.x, n.y] < 0) continue; var e = D.GetEdge(c.x, c.y, d); if (!LevelData.Passable(e)) continue; var m = (D.Center(c.x, c.y) + D.Center(n.x, n.y)) * .5f; if (e is Edge.StubLow or Edge.StubHigh) m += (d % 2 == 0 ? Vector3.forward : Vector3.right) * D.C * (e == Edge.StubLow ? .26f : -.26f); if (e != Edge.Open) { var dv = new Vector3(LevelData.Dirs[d].x, 0, LevelData.Dirs[d].y) * .55f; res.Add(m - dv); res.Add(m + dv); } else res.Add(m); if (n != to) res.Add(D.Center(n.x, n.y)); c = n; ok = true; break; } if (!ok) break; }
            res.Add(b); return res;
        }
    }
}
#endif
