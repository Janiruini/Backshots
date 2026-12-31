using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace Backrooms
{
    /// <summary>
    /// Walking the halls, and losing the trail. A monster patrols until somebody is in its field of view. During a chase it does not need
    /// to see its prey all the time: inside the leash it knows where they are. Out of sight the leash shrinks, and whoever gets outside is
    /// lost; it searches the last place for a moment and goes back to its rounds.
    /// </summary>
    public partial class MonsterAI
    {
        readonly List<Vector3> been = new(); float pauseT, lookT, lookYaw, dullT, legs; const int Remember = 16;

        /// <summary>Radius in metres around the monster in which it still knows where its prey is, although it cannot see it.</summary>
        float Leash(PlayerAvatar p)
        {
            float r = kind switch { MonsterKind.Beast => 14, MonsterKind.Howler or MonsterKind.Lineman => 13, _ => 12 } * (GameDirector.I.Difficulty switch { 0 => .8f, 2 => 1.1f, 3 => 1.2f, _ => 1 });
            r *= Mathf.Lerp(1, .5f, Mathf.InverseLerp(1, 6, lostT)); bool ears = kind is MonsterKind.Hound or MonsterKind.Lineman; if (p.Crouched.Value) return r * (ears ? .55f : .75f); return kind == MonsterKind.Lineman && p.ServerSpeed > 4 ? r * 1.15f : r;
        }
        const float Blind = 9;   // seconds without sight after which even a slow player is lost

        /// <summary>One step of a chase. Returns false once the prey has got away.</summary>
        bool Follow(bool see, float speed)
        {
            lostT = see ? 0 : lostT + Time.deltaTime; if (!see && (lostT > Blind || (prey.transform.position - transform.position).magnitude > Leash(prey))) { Lose(); return false; }
            lastSeen = prey.transform.position; if (TryStrike()) return true; Go(lastSeen, speed * Mathf.Lerp(1, kind == MonsterKind.Hound ? .66f : .82f, Mathf.InverseLerp(.8f, 1.6f, lostT))); return true;   // following a trail is slower than running at something visible
        }
        void Lose() { prey = null; Target.Value = ulong.MaxValue; dullT = Time.time + 6; legs = 0; been.Add(lastSeen); Set(State.Search); }
        /// <summary>Right after losing someone it only notices what is close.</summary>
        float Notice(float range) => Time.time < dullT ? Mathf.Min(range, 8) : range;

        void Patrol()
        {
            if (S != State.Roam) { Set(State.Roam); agent.ResetPath(); pauseT = 0; }
            if (pauseT > 0)
            {   // stands and looks around
                pauseT -= Time.deltaTime; Halt(); if (Time.time > lookT) { lookT = Time.time + Random.Range(.7f, 1.4f); lookYaw = transform.eulerAngles.y + Random.Range(-85, 85); } transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.Euler(0, lookYaw, 0), Time.deltaTime * 2.6f); if (pauseT <= 0) stateT = 99; return;
            }
            if (agent.pathPending) return; if (agent.hasPath && !Arrived && stateT < 40) { Go(agent.destination, Roam); return; }
            if (stateT < 40 && Arrived && Random.value < .55f) { pauseT = Random.Range(1f, 2.8f); lookT = 0; return; }
            if (NextGoal(out var goal)) { stateT = 0; repath = 0; Go(goal, Roam); }
        }

        /// <summary>Prefers parts of the level it has not been to lately and keeps its direction. Every third way leads past the players, but never straight to them.</summary>
        bool NextGoal(out Vector3 goal)
        {
            var L = World.data; var me = transform.position; been.Add(me); while (been.Count > Remember) been.RemoveAt(0); legs++; PlayerAvatar near = null; if (legs % 3 == 0) { var l = PlayerAvatar.All.FindAll(p => p.Life == Life.Alive); if (l.Count > 0) near = l[Random.Range(0, l.Count)]; }
            var path = new NavMeshPath(); goal = me;
            for (int round = 0; round < 4; round++)
            {
                float best = -1e9f; Vector3 at = default;
                for (int i = 0; i < 26; i++)
                {
                    int x = Random.Range(0, L.W), z = Random.Range(0, L.H); if (!L.open[x, z] || L.pit[x, z]) continue; var c = L.Center(x, z); var d = c - me; float m = d.magnitude; if (m < 5 || (L.exitZone.center - c).magnitude < 5) continue;
                    float s = -Mathf.Abs(m - 17) * .09f + Vector3.Dot(transform.forward, d / m) * .7f + Random.value; for (int k = 0; k < been.Count; k++) { float q = (been[k] - c).magnitude; if (q < 10) s -= (1 - q / 10) * 1.6f * (k + 1) / been.Count; }
                    foreach (var p in PlayerAvatar.All) if (p.Life == Life.Alive && (p.transform.position - c).magnitude < 7) s -= 2; if (near) s -= Mathf.Abs((near.transform.position - c).magnitude - 12) * .16f; if (s > best) { best = s; at = c; }
                }
                if (best > -1e8f && NavMesh.SamplePosition(at, out var h, 2, NavMesh.AllAreas) && NavMesh.CalculatePath(me, h.position, NavMesh.AllAreas, path) && path.status == NavMeshPathStatus.PathComplete) { goal = h.position; return true; }
            }
            return false;
        }
    }
}
