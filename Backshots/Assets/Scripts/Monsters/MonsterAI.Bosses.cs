using Unity.Netcode.Components;
using UnityEngine;

namespace Backrooms
{
    /// <summary>
    /// The two bosses. The Lineman hunts by sound through the Electrical Station and only goes down under a coil.
    /// The Beast owns the Terror Hotel: it always knows where everyone is, steps through space, and stays away from fire.
    /// </summary>
    public partial class MonsterAI
    {
        int hits; float stunLen = 4, goneLen = 10, calm, farT, hoverT; AudioSource buzz;
        public bool Away => S is State.Gone; bool Boss => kind is MonsterKind.Lineman or MonsterKind.Beast;

        void LookDeep()
        {
            rig = Rigged(trueBody, BodyRig.Style.Stealer); loop = Sfx.Loop(kind == MonsterKind.Lineman ? "lineman_loop" : "beast_loop", transform, .85f, kind == MonsterKind.Lineman ? 22 : 19); loop.transform.localPosition = Vector3.up * 1.6f;
            if (kind == MonsterKind.Beast) { Smoke(); var e = smoke.emission; e.enabled = false; }
            var g = new GameObject("shine"); g.transform.SetParent(transform, false); g.transform.localPosition = new Vector3(0, kind == MonsterKind.Beast ? 2.2f : 2f, .55f); shine = g.AddComponent<Light>(); shine.type = LightType.Point; shine.range = 4.5f; shine.shadows = LightShadows.None; shine.color = kind == MonsterKind.Beast ? new Color(.6f, .35f, 1) : new Color(.55f, .78f, 1); shine.intensity = .7f; Visible(!Away);
        }
        Light shine;
        void Visible(bool on) { if (trueBody) trueBody.SetActive(on); if (shine) shine.enabled = on; if (loop) loop.volume = on ? .85f : 0; }

        void StateDeep(State o, State n)
        {
            var at = transform.position + Vector3.up * 1.7f; bool wire = kind == MonsterKind.Lineman;
            if (n == State.Chase && o is not State.Attack) Sfx.Play(wire ? "lineman_scream" : "beast_roar", at, 1, 60); if (n == State.Attack) Sfx.Play(wire ? "lineman_attack" : "beast_attack", at, 1, 30); if (n is State.Stunned or State.Dead) Sfx.Play(wire ? "lineman_scream" : "beast_roar", at, 1, 60);
            if (n == State.Gone) { if (o != State.Gone) { Sfx.Play("beast_warp", at, .9f, 30); if (smoke) smoke.Emit(45); } Visible(false); } else if (o == State.Gone) { Visible(true); lastPos = transform.position; vel = Vector3.zero; if (smoke) smoke.Emit(45); Sfx.Play("beast_warp", at, .8f, 26); }
            if (n == State.Dead) { if (loop) loop.volume = 0; if (shine) shine.enabled = false; foreach (var r in GetComponentsInChildren<Renderer>()) foreach (var m in r.materials) if (m.HasColor("_EmissionColor")) m.SetColor("_EmissionColor", Color.black); }
        }
        void PoseDeep()
        {
            if (!rig) return; rig.collapse = S == State.Dead ? 1 : 0; if (S == State.Stunned) { rig.crouch = .8f; rig.pitch = 35 + Mathf.Sin(Time.time * 31) * 8; } else rig.pitch = 0;
            if (S != State.Stunned && kind == MonsterKind.Beast) rig.crouch = LevelInstance.Current && Near(LevelInstance.Current.data) ? .45f : 0;
            if (shine && shine.enabled) shine.intensity = kind == MonsterKind.Lineman && Prefs.Flashing ? Random.Range(.3f, 1.1f) : .7f;
        }

        // ------------------------------------------------------------------ server side
        /// <summary>A coil hit the Lineman. It gets up faster every time, the last hit ends it.</summary>
        public void Shock(int count, bool final) { hits = count; stunLen = 5; prey = null; Target.Value = ulong.MaxValue; Halt(); Set(final ? State.Dead : State.Stunned); if (final) agent.enabled = false; }
        public void Vanish(float seconds) { goneLen = seconds; prey = null; Target.Value = ulong.MaxValue; farT = hoverT = 0; Set(State.Gone); }
        /// <summary>The boilers burn: the Beast falters for a moment and then no longer holds back.</summary>
        public void Rage() { calm = 0; hoverT = 0; if (S == State.Gone) goneLen = Mathf.Min(goneLen, stateT + 5); else { stunLen = 4.5f; Set(State.Stunned); } }
        void Place(Vector3 p) { if (UnityEngine.AI.NavMesh.SamplePosition(p, out var h, 3, UnityEngine.AI.NavMesh.AllAreas)) p = h.position; agent.Warp(p); GetComponent<NetworkTransform>().Teleport(p, transform.rotation, Vector3.one); }

        Vector3 pullTo; float pullT = -1;
        /// <summary>Its body is full of copper: a charging coil drags it onto the plate when it is in the hall.</summary>
        public void Pull(Vector3 centre, float time) { var d = centre - transform.position; d.y = 0; if (d.magnitude > 5.2f || S is State.Stunned or State.Dead || !World.Sees(transform.position, centre)) return; pullTo = centre; pullT = Time.time + time; lastSeen = centre; if (S != State.Investigate) Set(State.Investigate); }

        void Lineman()
        {
            if (S == State.Dead) return; if (Time.time < pullT && S != State.Stunned) { Halt(); var d = pullTo - transform.position; d.y = 0; Face(pullTo, 4); if (d.magnitude > .3f) agent.Move(d.normalized * (2.6f * Time.deltaTime)); return; }
            if (S == State.Stunned) { Halt(); if (stateT > stunLen) Set(State.Search); return; }
            bool Senses(PlayerAvatar q, float ear) { float d = (q.transform.position - transform.position).magnitude; return d < ear && !q.Crouched.Value && q.ServerSpeed > (q.IsLizard ? 3.8f : 2) || d < 2.2f && World.Sees(transform.position, q.transform.position) || CanSee(q, 6.5f, 120); }
            if (S == State.Chase)
            {
                if (!prey) { Set(State.Search); return; } if (Senses(prey, 15)) { lostT = 0; lastSeen = prey.transform.position; } else lostT += Time.deltaTime; if (lostT < 1.4f) lastSeen = prey.transform.position; if (TryStrike()) return; Go(lastSeen, ChaseSpeed + hits * .22f); if (lostT > 5 || lostT > 1.8f && Arrived) { prey = null; Target.Value = ulong.MaxValue; Set(State.Search); }
                return;
            }
            if (Time.time > think) { think = Time.time + .15f; var p = Closest(q => Senses(q, 10)); if (p) { Hunt(p); return; } } Wander();
        }

        void Beast()
        {
            var D = GameDirector.I; bool rage = D.Step >= GameDirector.Need(5);
            if (S == State.Stunned) { Halt(); if (stateT > stunLen) Set(State.Roam); return; }
            if (S == State.Gone) { Halt(); if (stateT < goneLen) return; Vector3 at = default; bool ok = false; for (int i = 0; i < 5 && !ok; i++) ok = D.RandomPoint(rage ? 9 : 12, rage ? 20 : 27, out at); if (ok || D.RandomPoint(8, 70, out at)) { Place(at); calm = Time.time + 2; Set(State.Roam); } else stateT = goneLen - 1; return; }
            var p = S == State.Chase && prey ? prey : Closest(_ => true); if (!p) { Halt(); return; } float d = (p.transform.position - transform.position).magnitude; bool see = Clear(transform.position + Vector3.up * 2, p.Eye), safe = Interactable.NearFire(p.transform.position, Interactable.FireSafe);
            if (safe)
            {   // it waits at the edge of the light, but not forever
                if (S != State.Watched) { Set(State.Watched); prey = p; Target.Value = p.OwnerClientId; } if (d > 7.5f || !see) Go(p.transform.position, Roam); else { Halt(); Face(p.transform.position, 5); hoverT += Time.deltaTime; if (hoverT > 9) Vanish(rage ? 6 : 14); } return;
            }
            if (S == State.Chase) { if (see) lostT = 0; else lostT += Time.deltaTime; if (TryStrike()) return; Go(p.transform.position, ChaseSpeed + (rage ? .35f : 0)); if (lostT > 5.5f || stateT > (rage ? 30 : 15)) Vanish(rage ? 5 : 11); return; }
            if (S != State.Roam) Set(State.Roam); if (d > 28) { farT += Time.deltaTime; if (farT > 6) { Vanish(1.5f); return; } } else farT = 0;
            if (d < 4.5f && see || Time.time > calm && (see && d < 13 || rage)) Hunt(p); else Go(p.transform.position, Roam);
        }
    }
}
