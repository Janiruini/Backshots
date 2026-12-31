using System.Collections;
using System.Collections.Generic;
using Unity.Netcode;
using UnityEngine;

namespace Backrooms
{
    /// <summary>
    /// Rules of the deep levels. Level 3: three main switches, then lure the Lineman under the coils three times.
    /// Level 4 (index 5): five film reels, see GameDirector.Studio. Level 5 (index 6): four keys, three furnaces, then run. Steps: Level 3 = 0 no power, 1-3 hits missing, 4 open. Level 5 = 0 keys, 1 furnaces, 2 open.
    /// </summary>
    public partial class GameDirector
    {
        public const int LastLevel = 6; readonly Dictionary<int, float> trapReady = new(), fireOut = new(), fireReady = new();
        /// <summary>Objective step at which the way out of a level is open.</summary>
        public static int Need(int level) => level switch { 2 => 2, 4 => 4, 6 => 2, _ => 1 };
        void ResetDeep() { trapReady.Clear(); fireOut.Clear(); fireReady.Clear(); }

        void SayStep()
        {
            if (Level == 4)
            {
                if (Step == 1) { Sfx.Play2D("siren_horn", .55f); Say(Loc.T("Die Spulen haben Strom. Lockt es auf eine Platte und zieht den Hebel!", "The coils have power. Lure it onto a plate and pull the lever!"), 8); }
                else if (Step < 4) Say(Step == 2 ? Loc.T("Treffer! Es steht wieder auf und ist wütend.", "Hit! It gets back up, and it is angry.") : Loc.T("Noch ein Treffer. Jetzt ist es richtig schnell.", "Another hit. Now it is really fast."));
                else Say(Loc.T("Es liegt still. Die Tür zur nächsten Ebene ist entriegelt!", "It lies still. The door to the next level is unlocked!"), 8);
            }
            else if (Level == 5) Say(Loc.T("Das ganze Material ist weg. Der Notausgang ist offen!", "All the footage is gone. The emergency exit is open!"), 8);
            else if (Level == 6) Say(Step == 1 ? Loc.T("Vier Schlösser sind offen. Hinter dem Ballsaal liegt der Heizungskeller.", "Four locks are open. The boiler room lies behind the ballroom.") : Loc.T("Die Kessel brüllen, die letzte Tür ist offen. LAUFT!", "The boilers roar, the last door is open. RUN!"), 8);
        }

        string ObjectiveDeep()
        {
            if (Level == 4) return Step == 0 ? Loc.T($"Hauptschalter umlegen  {UsedCount(Kind.Breaker)}/{KindCount(Kind.Breaker)}", $"Throw the main switches  {UsedCount(Kind.Breaker)}/{KindCount(Kind.Breaker)}") : Step < 4 ? Loc.T($"Lockt den Kabelmann unter eine Spule und zieht den Hebel  {Step - 1}/3", $"Lure the Lineman under a coil and pull the lever  {Step - 1}/3") : Loc.T("Raus durch die Stahltür mit dem grünen Schild!", "Out through the door with the green sign!");
            if (Level == 5) return Step == 0 ? Loc.T($"Klaut die Filmrollen von den Tischen  {UsedCount(Kind.Reel)}/{KindCount(Kind.Reel)}", $"Steal the film reels from the tables  {UsedCount(Kind.Reel)}/{KindCount(Kind.Reel)}") : Loc.T("Raus durch den Notausgang mit dem grünen Schild!", "Out through the emergency exit with the green sign!");
            return Step == 0 ? Loc.T($"Zimmerschlüssel finden, wo noch Licht brennt  {UsedCount(Kind.Key)}/{KindCount(Kind.Key)}", $"Find room keys where a light still burns  {UsedCount(Kind.Key)}/{KindCount(Kind.Key)}") : Step == 1 ? Loc.T($"Heizungskeller hinter dem Ballsaal: Kessel anheizen  {UsedCount(Kind.Furnace)}/{KindCount(Kind.Furnace)}", $"Boiler room behind the ballroom: stoke the furnaces  {UsedCount(Kind.Furnace)}/{KindCount(Kind.Furnace)}") : Loc.T("Raus durch die Tür im Heizungskeller!", "Out through the door in the boiler room!");
        }

        /// <summary>Server side of using something on a deep level. Returns false when nothing was consumed.</summary>
        bool UseDeep(Interactable it, int id, Vector3 at)
        {
            switch (it.kind)
            {
                case Kind.Breaker: Noise(at, 40); return true;
                case Kind.Trap:   // the hum draws the Lineman onto the plate
                    if (Step < 1 || Step >= Need(4) || trapReady.TryGetValue(id, out var r) && Time.time < r) return false; trapReady[id] = Time.time + Interactable.TrapPause; Noise(it.TrapCentre, 45); FireRpc(id); StartCoroutine(Discharge(it)); return false;
                case Kind.Key: SoundRpc("key_pickup", at, .9f, 12); Noise(at, 6); return true;
                case Kind.Reel: SoundRpc("clapper", at, .9f, 16); Noise(at, 9); return true;
                case Kind.Furnace: if (Step != 1) return false; Noise(at, 40); return true;
                case Kind.Fireplace: if (fireReady.TryGetValue(id, out var f) && Time.time < f) return false; fireOut[id] = Time.time + Interactable.FireBurn; return true;
            }
            return false;
        }
        void AfterUse()
        {
            if (Level == 4 && Step == 0 && UsedCount(Kind.Breaker) == KindCount(Kind.Breaker)) StepVar.Value = 1;
            if (Level == 5 && Step == 0 && UsedCount(Kind.Reel) == KindCount(Kind.Reel)) StepVar.Value = 1;
            if (Level == 6 && Step == 0 && UsedCount(Kind.Key) == KindCount(Kind.Key)) StepVar.Value = 1;
            if (Level == 6 && Step == 1 && UsedCount(Kind.Furnace) == KindCount(Kind.Furnace)) { StepVar.Value = 2; foreach (var m in monsters) if (m && m.kind == MonsterKind.Beast) m.Rage(); }
        }

        [Rpc(SendTo.Everyone)] void FireRpc(int id) { if (World && id >= 0 && id < World.items.Count) World.items[id].Fire(); }
        IEnumerator Discharge(Interactable it)
        {
            int seed = Key.Value.seed; foreach (var m in monsters) if (m && m.kind == MonsterKind.Lineman) m.Pull(it.TrapCentre, Interactable.TrapCharge); yield return new WaitForSeconds(Interactable.TrapCharge); if (Key.Value.seed != seed || Phase != Phase.Playing || !it) yield break; var c = it.TrapCentre; float Flat(Vector3 p) { p -= c; p.y = 0; return p.magnitude; }
            foreach (var p in PlayerAvatar.All) if (p.Life == Life.Alive && Flat(p.transform.position) < Interactable.TrapRadius) p.ServerDamage(55, "voltage");
            foreach (var m in monsters.ToArray())
            {
                if (!m || Flat(m.transform.position) > Interactable.TrapRadius + .4f) continue; if (m.kind == MonsterKind.Lineman) { if (m.S is MonsterAI.State.Stunned or MonsterAI.State.Dead || Step < 1 || Step >= Need(4)) continue; StepVar.Value++; m.Shock(Step - 1, Step >= Need(4)); }
                else if (m.IsSpawned) { SoundRpc("hound_growl", m.transform.position + Vector3.up, 1, 25); m.NetworkObject.Despawn(); }
            }
        }

        /// <summary>Fires burn down and can be lit again after a while.</summary>
        void Fires()
        {
            if (fireOut.Count == 0) return; List<int> done = null; foreach (var kv in fireOut) if (Time.time > kv.Value) (done ??= new()).Add(kv.Key); if (done == null) return; var u = Used.Value; foreach (int i in done) { fireOut.Remove(i); fireReady[i] = Time.time + Interactable.FirePause; u[i] = false; } Used.Value = u;
        }

        void ResidentsDeep()
        {
            var dark = World.data.darkSpots; void Smiler(float away) { for (int t = 0; t < 20 && dark.Count > 0; t++) { var c = dark[Random.Range(0, dark.Count)]; if ((c - World.data.spawn).magnitude < away) continue; SpawnAt(MonsterKind.Smiler, c); return; } }
            if (Level == 4) { SpawnMonster(MonsterKind.Lineman, 24, 70); Smiler(16); if (Difficulty > 0) Smiler(16); }
            if (Level == 5) for (int i = Crew; i > 0; i--) SpawnMonster(MonsterKind.Cameraman, 15, 80);
            if (Level == 6) { if (RandomPoint(14, 80, out var p)) SpawnAt(MonsterKind.Beast, p).Vanish(38 * SpawnMul); if (Difficulty > 0) Smiler(20); }
        }
        /// <summary>The boss and the whole camera crew must be there, even if no free spot was found at the start.</summary>
        bool BossMissing(out MonsterKind k) { k = Level switch { 4 => MonsterKind.Lineman, 5 => MonsterKind.Cameraman, _ => MonsterKind.Beast }; if (Level < 4) return false; int n = 0; foreach (var m in monsters) if (m && m.kind == k) n++; return n < (Level == 5 ? Crew : 1); }
    }
}
