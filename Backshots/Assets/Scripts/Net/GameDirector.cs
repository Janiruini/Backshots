using System;
using System.Collections;
using System.Collections.Generic;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.AI;

namespace Backrooms
{
    /// <summary>Server-authoritative run: level flow, objectives, blackouts, monsters, exits.</summary>
    public partial class GameDirector : NetworkBehaviour
    {
        public static GameDirector I { get; private set; }
        public GameObject[] monsterPrefabs;     // indexed by MonsterKind
        public GameObject itemPrefab;

        public readonly NetworkVariable<LevelKey> Key = new();
        public readonly NetworkVariable<Bits256> Used = new();
        public readonly NetworkVariable<byte> PhaseVar = new(), StepVar = new(), DifficultyVar = new(1);
        public readonly NetworkVariable<bool> Blackout = new();
        public readonly NetworkVariable<double> StartedAt = new();
        public readonly NetworkVariable<float> RunTime = new();
        public readonly NetworkVariable<int> Downs = new(), Escapes = new();

        /// <summary>Souls lying in the bring-back button of this level.</summary>
        public readonly NetworkVariable<byte> SoulsIn = new();

        public Phase Phase => (Phase)PhaseVar.Value;
        public int Step => StepVar.Value;
        public int Difficulty => DifficultyVar.Value;
        public int Level => Key.Value.level;
        public double ServerTime => NetworkManager ? NetworkManager.ServerTime.Time : 0;
        public LevelInstance World => LevelInstance.Current;
        public static event Action<string, float> Toast;            // text, seconds
        public static event Action<int> LevelLoaded;
        public static event Action<string, string, Color> Chat;

        // difficulty: easy, normal, hard, nightmare
        public float DamageMul => new[] { .6f, 1f, 1.35f, 1.8f }[Difficulty];
        public float SanityMul => new[] { .45f, 1f, 1.4f, 1.9f }[Difficulty];
        float SpawnMul => new[] { 1.5f, 1f, .75f, .55f }[Difficulty];

        readonly List<MonsterAI> monsters = new();
        readonly List<NetworkObject> dropped = new();
        float nextBlackout, blackoutEnd, nextNoise, spawnClock, nextSteam; int spawned; bool busy;

        void Awake() => I = this;
        public override void OnNetworkSpawn()
        {
            I = this; Key.OnValueChanged += (_, n) => LoadLevel(n);
            Used.OnValueChanged += (_, _) => ApplyUsed(false); StepVar.OnValueChanged += (_, _) => ApplyStep(false);
            Blackout.OnValueChanged += (_, n) => { if (World) World.SetBlackout(n, false); };
            if (IsServer)
            {
                PhaseVar.Value = (byte)Phase.Lobby; Key.Value = new LevelKey { level = 0, seed = UnityEngine.Random.Range(1, 1 << 24) };
            }
            else LoadLevel(Key.Value);
        }

        // ------------------------------------------------------------------ building the level on every peer
        void LoadLevel(LevelKey k)
        {
            if (k.seed == 0) return;
            LevelInstance.Build(k.level, k.seed, IsServer);
            World.SetBlackout(Blackout.Value, true); ApplyUsed(true); ApplyStep(true);
            if (PlayerAvatar.Local) PlayerAvatar.Local.EnterLevel(); LevelLoaded?.Invoke(k.level);
        }

        void ApplyUsed(bool instant) { if (!World) return; var u = Used.Value; foreach (var it in World.items) it.Apply(u[it.id], instant); }
        void ApplyStep(bool instant)
        {
            if (!World) return; foreach (var it in World.items) it.SetExit(Step, instant);
            if (instant || Step == 0) return; Sfx.Play2D("objective_done", .8f);
            if (Level == 1) Say(Loc.T("Irgendwo wird eine Wand dünn. Folgt dem Brummen.", "Somewhere a wall grows thin. Follow the hum."));
            else if (Level == 2) Say(Step == 1 ? Loc.T("Der Aufzug kommt. Haltet durch!", "The elevator is coming. Hold on!") : Loc.T("Aufzug ist da. Alle rein!", "Elevator is here. Everyone in!"));
            else if (Level == 3) Say(Loc.T("Druck abgelassen. Der Ausgang ist offen!", "Pressure released. The exit is open!"));
            else SayStep();
        }
        static void Say(string t, float s = 6) => Toast?.Invoke(t, s);

        public int UsedCount(Kind k, int arg = -1)
        {
            if (!World) return 0; int n = 0; var u = Used.Value;
            foreach (var it in World.items) if (it.kind == k && u[it.id] && (arg < 0 || it.def.arg == arg)) n++; return n;
        }
        public int KindCount(Kind k) { int n = 0; if (World) foreach (var it in World.items) if (it.kind == k) n++; return n; }

        public string Objective()
        {
            if (Phase == Phase.Lobby) return IsServer ? Loc.T("Öffne die Tür, wenn alle da sind.", "Open the door when everyone is here.") : Loc.T("Warte auf den Host.", "Wait for the host.");
            switch (Level)
            {
                case 1: return Step > 0 ? Loc.T("Geht durch die flackernde Wand.", "Walk through the flickering wall.") : Loc.T($"Sicherungskästen reparieren  {UsedCount(Kind.FuseBox)}/{KindCount(Kind.FuseBox)}", $"Repair the fuse boxes  {UsedCount(Kind.FuseBox)}/{KindCount(Kind.FuseBox)}");
                case 2:
                    if (Step == 2) return Loc.T("In den Aufzug!", "Into the elevator!"); if (Step == 1) return Loc.T("Überlebt, bis der Aufzug da ist.", "Survive until the elevator arrives.");
                    return UsedCount(Kind.Generator) == 0 ? Loc.T("Startet den Generator. Merkt euch die vier Zahlen an den Wänden.", "Start the generator. Remember the four numbers on the walls.") : Loc.T("Gebt den Code am Aufzug ein. Striche = Reihenfolge.", "Enter the code at the elevator. Tally marks = order.");
                case 3: return Step > 0 ? Loc.T("Raus durch die Tür am Ende der Rohre!", "Out through the door at the end of the pipes!") : Loc.T($"Ventile zudrehen  {UsedCount(Kind.Valve)}/{KindCount(Kind.Valve)}", $"Close the valves  {UsedCount(Kind.Valve)}/{KindCount(Kind.Valve)}");
                case 4: case 5: case 6: return ObjectiveDeep();
            }
            return "";
        }

        // ------------------------------------------------------------------ server flow
        public void StartRun(int difficulty)
        {
            if (!IsServer || busy) return; DifficultyVar.Value = (byte)Mathf.Clamp(difficulty, 0, 3); RunTime.Value = 0; Downs.Value = 0; Escapes.Value = 0; StartCoroutine(GoTo(1));
        }
        public void SetDifficulty(int d) { if (IsServer && Phase == Phase.Lobby) DifficultyVar.Value = (byte)Mathf.Clamp(d, 0, 3); }

        IEnumerator GoTo(int level)
        {
            busy = true; PhaseVar.Value = (byte)Phase.Loading; yield return new WaitForSeconds(1.3f);
            foreach (var m in monsters) if (m && m.IsSpawned) m.NetworkObject.Despawn(); monsters.Clear();
            foreach (var o in dropped) if (o && o.IsSpawned) o.Despawn(); dropped.Clear();
            Used.Value = default; StepVar.Value = 0; ResetDeep(); Blackout.Value = false; SoulsIn.Value = 0;
            foreach (var p in PlayerAvatar.All) p.ServerReset(level == 0);
            Key.Value = new LevelKey { level = level, seed = UnityEngine.Random.Range(1, 1 << 24) };
            yield return new WaitForSeconds(1.2f);
            StartedAt.Value = ServerTime; spawned = 0; spawnClock = level switch { 1 => 75, 2 => 35, _ => 30 } * SpawnMul; nextBlackout = Time.time + UnityEngine.Random.Range(80, 130) * SpawnMul; blackoutEnd = 0;
            PhaseVar.Value = (byte)(level == 0 ? Phase.Lobby : Phase.Playing); if (level > 0) SpawnResidents(); busy = false;
        }

        void Update()
        {
            if (!IsSpawned || !IsServer || busy || Phase != Phase.Playing || !World) return;
            RunTime.Value += Time.deltaTime > 0 && Time.frameCount % 30 == 0 ? Time.deltaTime * 30 : 0;
            FootstepNoise(); Spawner(); if (Level == 2) Blackouts(); if (Level == 3) Steam(); if (Level == 5) Films(); if (Level == 6) Fires(); CheckEnd();
        }

        void CheckEnd()
        {
            int alive = 0, escaped = 0, total = 0;
            foreach (var p in PlayerAvatar.All)
            {
                total++; if (p.Life == Life.Escaped) escaped++; else if (p.Life == Life.Alive) alive++;
                int need = Need(Level); if (p.Life == Life.Alive && !p.Shielded && Step >= need && World.data.exitZone.Contains(p.transform.position + Vector3.up)) { p.LifeVar.Value = (byte)Life.Escaped; Escapes.Value++; EscapedRpc(p.PlayerName); }
            }
            if (total == 0 || alive > 0) return;
            if (escaped > 0) StartCoroutine(Level >= LastLevel ? Finish(Phase.Won) : GoTo(Level + 1)); else StartCoroutine(Finish(Phase.Failed));
        }

        IEnumerator Finish(Phase p)
        {
            busy = true; yield return new WaitForSeconds(p == Phase.Failed ? 2.5f : .5f); PhaseVar.Value = (byte)p; yield return new WaitForSeconds(p == Phase.Failed ? 7 : 14);
            busy = false; StartCoroutine(GoTo(p == Phase.Failed ? Level : 0));
        }
#if DEBUG || UNITY_EDITOR
        public void DebugGoTo(int l) { if (IsServer && !busy) StartCoroutine(GoTo(l)); }
#endif
        public void ReturnToLobby() { if (IsServer && !busy) StartCoroutine(GoTo(0)); }

        [Rpc(SendTo.Everyone)] void EscapedRpc(string who) => Say(Loc.T($"{who} hat es rausgeschafft.", $"{who} made it out."), 4);
        [Rpc(SendTo.Everyone)] public void ToastRpc(string de, string en) => Say(Loc.T(de, en), 5);

        /// <summary>Called by the server copy of a player that is going away: whatever they carried stays in the level.</summary>
        public void PlayerGone(Inventory inv, Vector3 at, string who) { if (IsSpawned && IsServer && isActiveAndEnabled && !NetworkManager.ShutdownInProgress) StartCoroutine(Leave(inv, at, who, Key.Value.seed)); }
        IEnumerator Leave(Inventory inv, Vector3 at, string who, int seed) { yield return null; if (!IsSpawned || NetworkManager.ShutdownInProgress) yield break; ToastRpc($"{who} ist verschwunden.", $"{who} disappeared."); if (Phase == Phase.Playing && Key.Value.seed == seed) for (int i = 0; i < Inventory.Size; i++) if (inv[i] != ItemType.None) DropItem(inv[i], at + Vector3.up * .7f, UnityEngine.Random.insideUnitSphere, false); }

        // ------------------------------------------------------------------ interaction
        PlayerAvatar Sender(RpcParams r) { foreach (var p in PlayerAvatar.All) if (p.OwnerClientId == r.Receive.SenderClientId) return p; return null; }

        [Rpc(SendTo.Server)]
        public void InteractRpc(int id, int arg, RpcParams rpc = default)
        {
            var p = Sender(rpc); if (!p || p.Life != Life.Alive || !World || id < 0 || id >= World.items.Count || busy) return;
            var it = World.items[id]; if ((it.Focus - p.Eye).sqrMagnitude > 5 * 5) return; var u = Used.Value; var at = it.Focus;
            if (it.kind == Kind.StartDoor) { if (rpc.Receive.SenderClientId == NetworkManager.ServerClientId && Phase == Phase.Lobby) StartRun(Difficulty); return; }
            if (it.kind == Kind.LockedDoor || it.kind == Kind.BoilerDoor && Step == 0 || (it.kind == Kind.ExitDoor && Step < Need(Level))) { SoundRpc("door_locked", at, 1, 18); Noise(at, 9); return; }
            if (Phase != Phase.Playing || u[id]) return;
            switch (it.kind)
            {
                case Kind.Almond: case Kind.Battery: case Kind.Medkit: case Kind.Glowstick: case Kind.Fuse:
                    if (!p.ServerGive((ItemType)((int)it.kind + 1))) return; SoundRpc("pickup", at, .7f, 9); break;
                case Kind.FuseBox: if (!p.ServerTake(ItemType.Fuse)) return; Noise(at, 16); break;
                case Kind.Crate: Loot(it); Noise(at, 8); break;
                case Kind.Generator: Noise(at, 45); ToastRpc("Der Generator läuft. Das hat jeder gehört.", "The generator runs. Everything heard that."); break;
                case Kind.Valve: Noise(at, 28); break;
                case Kind.Altar:
                    if (p.ServerTake(ItemType.Soul)) { SoulsIn.Value++; SoundRpc("fuse_insert", at, .9f, 20); } else if (SoulsIn.Value > 0) BringBack(it); else SoundRpc("keypad_fail", at, .7f, 14);
                    return;
                case Kind.Keypad:
                    if (Step > 0 || UsedCount(Kind.Generator) == 0) { SoundRpc("keypad_fail", at, .7f, 14); return; }
                    if (arg != World.data.code) { SoundRpc("keypad_fail", at, 1, 20); Noise(at, 18); ToastRpc("Falscher Code.", "Wrong code."); return; }
                    SoundRpc("keypad_ok", at, 1, 20); StepVar.Value = 1; Noise(at, 40); StartCoroutine(Elevator()); break;
                default: if (!UseDeep(it, id, at)) return; break;
            }
            u[id] = true; Used.Value = u; AfterUse();
            if (Level == 1 && UsedCount(Kind.FuseBox) == KindCount(Kind.FuseBox)) StepVar.Value = 1;
            if (Level == 3 && UsedCount(Kind.Valve) == KindCount(Kind.Valve)) StepVar.Value = 1;
        }

        IEnumerator Elevator() { int lv = Key.Value.seed; yield return new WaitForSeconds(28); if (Key.Value.seed == lv && Phase == Phase.Playing) StepVar.Value = 2; }

        // ------------------------------------------------------------------ souls
        /// <summary>Every dead player has one soul in the level. Nobody can tell whose it is, so it carries no name.</summary>
        public void SoulFor()
        {
            if (!IsServer || !IsSpawned || busy || Phase != Phase.Playing || !World) return; int dead = 0, souls = SoulsIn.Value;
            foreach (var p in PlayerAvatar.All) { if (p.Life == Life.Dead) dead++; for (int i = 0; i < Inventory.Size; i++) if (p.Inv.Value[i] == ItemType.Soul) souls++; }
            foreach (var d in DroppedItem.All) if (d.Item.Value == (byte)ItemType.Soul) souls++;
            for (; souls < dead; souls++) { DropItem(ItemType.Soul, SoulSpot() + Vector3.up * .5f, Vector3.zero, false); ToastRpc("Irgendwo ist eine Seele erschienen. Bringt sie zum Rückholknopf.", "A soul has appeared somewhere. Take it to the bring-back button."); }
        }
        /// <summary>A reachable place out of sight and, if possible, not right next to the button.</summary>
        Vector3 SoulSpot()
        {
            var altar = World.items.Find(i => i.kind == Kind.Altar); var path = new NavMeshPath(); if (!NavMesh.SamplePosition(World.data.spawn, out var s, 3, NavMesh.AllAreas)) return World.data.spawn;
            for (int t = 0; t < 16; t++) if (RandomPoint(14, 70, out var p) && (t > 9 || !altar || (altar.transform.position - p).magnitude > 12) && NavMesh.CalculatePath(s.position, p, NavMesh.AllAreas, path) && path.status == NavMeshPathStatus.PathComplete) return p;
            return s.position;
        }
        void BringBack(Interactable it)
        {
            var dead = PlayerAvatar.All.FindAll(p => p.Life == Life.Dead); SoundRpc("breaker_on", it.Focus, 1, 26); if (dead.Count == 0) { ToastRpc("Niemand wartet auf der anderen Seite.", "Nobody is waiting on the other side."); return; }
            for (int i = 0; SoulsIn.Value > 0 && dead.Count > 0; i++)
            {
                var p = dead[UnityEngine.Random.Range(0, dead.Count)]; dead.Remove(p); SoulsIn.Value--; var at = it.transform.position + it.transform.forward * .8f + it.transform.right * ((i % 3) switch { 0 => .5f, 1 => -.5f, _ => 0 }); at.y = .05f;
                p.ServerReturn(at, it.transform.eulerAngles.y); ToastRpc($"{p.PlayerName} ist zurück!", $"{p.PlayerName} is back!");
            }
        }

        void Loot(Interactable it)
        {
            var r = new System.Random(it.def.arg); int n = r.Next(1, 3); var pool = new[] { ItemType.Almond, ItemType.Almond, ItemType.Battery, ItemType.Battery, ItemType.Medkit, ItemType.Glowstick };
            for (int i = 0; i < n; i++) DropItem(pool[r.Next(pool.Length)], it.transform.position + new Vector3(i * .3f - .15f, 1.15f, 0), Vector3.up * .4f, false);
        }

        [Rpc(SendTo.Everyone)] public void SoundRpc(string n, Vector3 at, float vol, float range) => Sfx.Play(n, at, vol, range);

        // ------------------------------------------------------------------ loose items
        public void DropItem(ItemType t, Vector3 pos, Vector3 vel, bool lit)
        {
            var g = Instantiate(itemPrefab, pos, UnityEngine.Random.rotation); var d = g.GetComponent<DroppedItem>(); d.Prepare(t, lit); g.GetComponent<NetworkObject>().Spawn(true);
            var rb = g.GetComponent<Rigidbody>(); rb.linearVelocity = vel; rb.angularVelocity = UnityEngine.Random.insideUnitSphere * 6; dropped.Add(g.GetComponent<NetworkObject>());
        }
        public void DropAll(PlayerAvatar p)
        {
            if (Phase != Phase.Playing) return; var inv = p.Inv.Value;
            for (int i = 0; i < Inventory.Size; i++) if (inv[i] != ItemType.None) { DropItem(inv[i], p.transform.position + Vector3.up * .7f, UnityEngine.Random.insideUnitSphere * 1.2f, false); inv[i] = ItemType.None; }
            p.Inv.Value = inv;
        }
        [Rpc(SendTo.Server)]
        public void PickDroppedRpc(NetworkObjectReference r, RpcParams rpc = default)
        {
            var p = Sender(rpc); if (!p || p.Life != Life.Alive || !r.TryGet(out var no) || !no.TryGetComponent<DroppedItem>(out var d) || d.Lit.Value) return;
            if ((no.transform.position - p.Eye).sqrMagnitude > 16 || !p.ServerGive((ItemType)d.Item.Value)) return; SoundRpc("pickup", no.transform.position, .7f, 9); dropped.Remove(no); no.Despawn();
        }

        // ------------------------------------------------------------------ chat, pings
        [Rpc(SendTo.Server)] public void ChatRpc(string text, RpcParams rpc = default) { var p = Sender(rpc); if (!p || string.IsNullOrWhiteSpace(text)) return; if (text.Length > 120) text = text[..120]; ShowChatRpc(p.PlayerName, text, p.Slot.Value); }
        [Rpc(SendTo.Everyone)] void ShowChatRpc(string who, string text, int slot) { Chat?.Invoke(who, text, PlayerAvatar.SlotColor(slot)); Sfx.Play2D("chat_blip", .4f); }
        [Rpc(SendTo.Everyone)] public void PingRpc(Vector3 at, int slot, string who) => PingMarker.Show(at, PlayerAvatar.SlotColor(slot), who);

        // ------------------------------------------------------------------ noise
        /// <summary>Tells every monster in range that something made a sound.</summary>
        public void Noise(Vector3 at, float radius, PlayerAvatar source = null) { if (!IsServer) return; foreach (var m in monsters) if (m) m.Hear(at, radius, source); }

        void FootstepNoise()
        {
            if (Time.time < nextNoise) return; nextNoise = Time.time + .4f;
            foreach (var p in PlayerAvatar.All)
            {
                if (p.Life != Life.Alive) continue; float s = p.ServerSpeed; if (s < .4f) continue;
                Noise(p.transform.position, (p.Crouched.Value ? 1.6f : s > 4.1f ? 15 : 6) * (p.IsLizard ? .55f : 1), p);
            }
        }

        // ------------------------------------------------------------------ blackouts and steam
        void Blackouts()
        {
            if (!Blackout.Value && Time.time > nextBlackout) { Blackout.Value = true; blackoutEnd = Time.time + UnityEngine.Random.Range(22, 38); ToastRpc("STROMAUSFALL. Die grünen Lichter führen in Sicherheit.", "BLACKOUT. The green lights lead to safety."); if (Living() < MaxMonsters + 2) SpawnMonster(MonsterKind.Smiler, 14, 30); }
            else if (Blackout.Value && Time.time > blackoutEnd) { Blackout.Value = false; nextBlackout = Time.time + UnityEngine.Random.Range(85, 170) * SpawnMul; }
        }
        void Steam()
        {
            if (Time.time < nextSteam) return; nextSteam = Time.time + .25f;
            foreach (var it in World.items) if (it.kind == Kind.SteamJet && it.JetActive) foreach (var p in PlayerAvatar.All) if (p.Life == Life.Alive && it.InJet(p.transform.position + Vector3.up)) p.ServerDamage(5, "steam");
        }

        // ------------------------------------------------------------------ monsters
        int MaxMonsters => Level switch { 1 => 1 + (PlayerAvatar.All.Count > 3 ? 1 : 0), 2 => 3, 3 => 3, 4 => PlayerAvatar.All.Count > 2 ? 3 : 2, 5 => 0, _ => 1 } + (Difficulty > 1 ? 1 : 0);
        int Living() { int n = 0; foreach (var m in monsters) if (m) n++; return n; }

        void SpawnResidents()
        {
            if (Level == 1) foreach (var d in World.data.darkSpots) SpawnAt(MonsterKind.Smiler, d);
            if (Level == 2) SpawnMonster(MonsterKind.SkinStealer, 26, 60);
            if (Level == 3) { SpawnMonster(MonsterKind.Moth, 20, 60); var s = World.data.darkSpots; for (int i = 0; i < 2 && s.Count > 0; i++) { var c = s[UnityEngine.Random.Range(0, s.Count)]; if ((c - World.data.spawn).magnitude > 14) SpawnAt(MonsterKind.Smiler, c); } }
            if (Level >= 4) ResidentsDeep();
        }

        void Spawner()
        {
            monsters.RemoveAll(m => !m); spawnClock -= Time.deltaTime; if (spawnClock > 0) return;
            if (BossMissing(out var boss)) { spawnClock = 5; if (SpawnMonster(boss, 14, 80)) spawnClock = 45 * SpawnMul; return; }
            int roamers = 0; foreach (var m in monsters) if (m.kind != MonsterKind.Smiler) roamers++;
            spawnClock = 45 * SpawnMul; if (roamers >= MaxMonsters) return;
            var k = Level switch { 1 => MonsterKind.Howler, 2 => spawned % 3 == 2 ? MonsterKind.SkinStealer : MonsterKind.Hound, 4 => spawned % 2 == 0 ? MonsterKind.Hound : MonsterKind.Moth, 6 => MonsterKind.SkinStealer, _ => (spawned % 3) switch { 0 => MonsterKind.Hound, 1 => MonsterKind.Moth, _ => MonsterKind.SkinStealer } };
            if (SpawnMonster(k, 24, 60)) { spawned++; if (Level == 1 && spawned == 1) ToastRpc("Ihr seid nicht mehr allein.", "You are no longer alone."); }
        }

        /// <summary>Picks a navigable point in the distance band, out of sight of everyone.</summary>
        public bool RandomPoint(float min, float max, out Vector3 pos)
        {
            var D = World.data; pos = default;
            for (int t = 0; t < 120; t++)
            {
                int x = UnityEngine.Random.Range(0, D.W), z = UnityEngine.Random.Range(0, D.H); if (!D.open[x, z] || D.pit[x, z] || Level == 6 && Step == 0 && D.theme[x, z] == 4) continue; var c = D.Center(x, z); float near = 999; bool seen = false;
                foreach (var p in PlayerAvatar.All) { if (p.Life > Life.Downed) continue; near = Mathf.Min(near, (p.transform.position - c).magnitude); if (World.Sees(p.transform.position, c)) seen = true; }
                if (near < min || (near > max && t < 80) || seen || (D.exitZone.center - c).magnitude < 7) continue;
                if (NavMesh.SamplePosition(c, out var h, 1.5f, NavMesh.AllAreas)) { pos = h.position; return true; }
            }
            return false;
        }
        bool SpawnMonster(MonsterKind k, float min, float max) { if (!RandomPoint(min, max, out var p)) return false; SpawnAt(k, p); return true; }
        public MonsterAI SpawnAt(MonsterKind k, Vector3 p)
        {
            if (NavMesh.SamplePosition(p, out var h, 3, NavMesh.AllAreas)) p = h.position;
            var g = Instantiate(monsterPrefabs[(int)k], p, Quaternion.Euler(0, UnityEngine.Random.value * 360, 0)); var m = g.GetComponent<MonsterAI>(); g.GetComponent<NetworkObject>().Spawn(true); monsters.Add(m); return m;
        }
        public IReadOnlyList<MonsterAI> Monsters => monsters;
    }
}
