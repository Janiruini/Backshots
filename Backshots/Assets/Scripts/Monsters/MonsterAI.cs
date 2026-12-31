using System.Collections.Generic;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.AI;

namespace Backrooms
{
    public enum MonsterKind : byte { Howler, Smiler, Hound, SkinStealer, Moth, Lineman, Beast }

    /// <summary>
    /// Server-side brain plus the local look of every creature. Each kind has one readable rule:
    /// Howler hunts by sight, Smiler lives in darkness and hates being watched, Hound hunts by sound and is blinded by a lamp,
    /// Skin-Stealer wears a suit until it strikes, Moth goes for burning flashlights.
    /// </summary>
    public partial class MonsterAI : NetworkBehaviour
    {
        public enum State : byte { Roam, Investigate, Chase, Search, Attack, Stunned, Watched, Follow, Gone, Dead }
        public static readonly List<MonsterAI> All = new();
        public MonsterKind kind; public GameObject disguisePrefab;
        public readonly NetworkVariable<byte> StateVar = new(); public readonly NetworkVariable<ulong> Target = new(ulong.MaxValue); public readonly NetworkVariable<bool> Revealed = new(); public readonly NetworkVariable<byte> FakeSlot = new(), FakeSkin = new(); public readonly NetworkVariable<Unity.Collections.FixedString32Bytes> FakeName = new();
        public State S => (State)StateVar.Value; public bool Hostile => (kind != MonsterKind.SkinStealer || Revealed.Value) && S is not (State.Gone or State.Dead); public bool Chasing => S is State.Chase or State.Attack && Hostile;
        public bool TargetIs(PlayerAvatar p) => p && Target.Value == p.OwnerClientId;

        NavMeshAgent agent; PlayerAvatar prey; Vector3 lastSeen, home, lastPos, vel; float think, lostT, stateT, cool, stunCool, litT, followT, repath, attackT, voice, rageT, stuckT; bool struck;
        BodyRig rig; GameObject shell, trueBody; Transform wingL, wingR, model; Quaternion wl, wr; AudioSource loop; ParticleSystem smoke;

        float Roam => kind switch { MonsterKind.Howler => 1.7f, MonsterKind.Hound => 2.4f, MonsterKind.SkinStealer => 2.2f, MonsterKind.Moth => 2.2f, MonsterKind.Lineman => 2.1f, MonsterKind.Beast => 1.9f, _ => 1.4f };
        float ChaseSpeed => (kind switch { MonsterKind.Howler => 4.75f, MonsterKind.Hound => 5.9f, MonsterKind.SkinStealer => 4.9f, MonsterKind.Moth => 4.1f, MonsterKind.Lineman => 4.55f, MonsterKind.Beast => 4.7f, _ => 2.3f }) * (GameDirector.I.Difficulty switch { 0 => .88f, 2 => 1.05f, 3 => 1.1f, _ => 1 });
        float Reach => kind switch { MonsterKind.Howler => 1.9f, MonsterKind.Hound => 1.7f, MonsterKind.Moth => 1.3f, MonsterKind.Lineman or MonsterKind.Beast => 1.95f, _ => 1.5f };
        float Damage => kind switch { MonsterKind.Howler => 42, MonsterKind.Hound => 27, MonsterKind.SkinStealer => 38, MonsterKind.Moth => 11, MonsterKind.Lineman => 36, MonsterKind.Beast => 45, _ => 33 };

        public override void OnNetworkSpawn()
        {
            All.Add(this); BuildLook(); lastPos = home = transform.position; StateVar.OnValueChanged += (o, n) => OnState((State)o, (State)n); Revealed.OnValueChanged += (_, n) => Reveal(n, false); Reveal(Revealed.Value, true);
            if (!IsServer) return; agent = gameObject.AddComponent<NavMeshAgent>(); agent.radius = .34f; agent.height = 1.7f; agent.acceleration = kind == MonsterKind.Hound ? 16 : 11; agent.angularSpeed = kind == MonsterKind.Hound ? 260 : 420; agent.stoppingDistance = .3f; agent.autoBraking = false; agent.obstacleAvoidanceType = ObstacleAvoidanceType.LowQualityObstacleAvoidance;
            if (kind == MonsterKind.SkinStealer) { var l = PlayerAvatar.All; if (l.Count > 0) { var p = l[Random.Range(0, l.Count)]; FakeName.Value = p.NameVar.Value; FakeSlot.Value = p.Slot.Value; FakeSkin.Value = p.Skin.Value; if (shell) PlayerAvatar.PaintSuit(shell, FakeSlot.Value); } } voice = Time.time + Random.Range(5, 14);
        }
        public override void OnNetworkDespawn() => All.Remove(this);

        // ------------------------------------------------------------------ look
        void BuildLook()
        {
            var pf = GameAssets.Prop(kind.ToString()); if (pf) { trueBody = Instantiate(pf, transform); model = trueBody.transform; }
            foreach (var r in GetComponentsInChildren<SkinnedMeshRenderer>()) r.updateWhenOffscreen = true;
            switch (kind)
            {
                case MonsterKind.Lineman: case MonsterKind.Beast: LookDeep(); break;
                case MonsterKind.Howler: rig = Rigged(trueBody, BodyRig.Style.Howler); loop = Sfx.Loop("bacteria_idle_loop", transform, .8f, 20); break;
                case MonsterKind.Hound: rig = Rigged(trueBody, BodyRig.Style.Quadruped); loop = Sfx.Loop("hound_growl_1", transform, .35f, 13); break;
                case MonsterKind.SkinStealer: if (disguisePrefab) { Shell(); FakeSkin.OnValueChanged += (_, _) => { Shell(); Reveal(Revealed.Value, true); }; FakeSlot.OnValueChanged += (_, n) => PlayerAvatar.PaintSuit(shell, n); } break;
                case MonsterKind.Smiler: if (model) model.localPosition = Vector3.up * 1.55f; loop = Sfx.Loop("smiler_loop", transform, .75f, 15); Smoke(); break;
                case MonsterKind.Moth: if (model) model.localPosition = Vector3.up * 1.75f; foreach (var t in GetComponentsInChildren<Transform>()) { if (t.name == "Wing_L") { wingL = t; wl = t.localRotation; } if (t.name == "Wing_R") { wingR = t; wr = t.localRotation; } } loop = Sfx.Loop("moth_loop", transform, .9f, 17); break;
            }
        }
        /// <summary>The copy wears the shape of the player it imitates, lizard included.</summary>
        void Shell() { if (shell) Destroy(shell); var liz = FakeSkin.Value == 1 ? GameAssets.Prop("Lizard") : null; shell = Instantiate(liz ? liz : disguisePrefab, transform); foreach (var r in shell.GetComponentsInChildren<SkinnedMeshRenderer>()) r.updateWhenOffscreen = true; PlayerAvatar.PaintSuit(shell, FakeSlot.Value); }
        BodyRig Rigged(GameObject g, BodyRig.Style s) { if (!g) return null; var r = g.AddComponent<BodyRig>(); r.style = s; r.Bind(); r.Step += l => { bool c = LevelInstance.Current && LevelInstance.Current.data.index is >= 2 and <= 4; Sfx.Play(c ? "step_concrete" : "step_carpet", transform.position, (s == BodyRig.Style.Howler || Boss ? .95f : .55f) * (.5f + l * .6f), 24, .22f); }; return r; }
        void Smoke()
        {
            var g = new GameObject("smoke"); g.transform.SetParent(transform, false); g.transform.localPosition = Vector3.up * 1.45f; smoke = g.AddComponent<ParticleSystem>(); var m = smoke.main; m.startLifetime = 1.7f; m.startSpeed = .12f; m.startSize = new ParticleSystem.MinMaxCurve(.6f, 1.2f); m.startColor = new Color(0, 0, 0, .85f); m.maxParticles = 60; m.simulationSpace = ParticleSystemSimulationSpace.World; var e = smoke.emission; e.rateOverTime = 24; var s = smoke.shape; s.shapeType = ParticleSystemShapeType.Sphere; s.radius = .38f; var c = smoke.colorOverLifetime; c.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .3f), new GradientAlphaKey(0, 1) }); c.color = gr; g.GetComponent<ParticleSystemRenderer>().sharedMaterial = GameAssets.I.puffDark;
        }

        void Reveal(bool on, bool instant)
        {
            if (kind != MonsterKind.SkinStealer) return; if (shell) shell.SetActive(!on); if (trueBody) trueBody.SetActive(on); var g = on ? trueBody : shell; if (g && !g.GetComponent<BodyRig>()) Rigged(g, on ? BodyRig.Style.Stealer : FakeSkin.Value == 1 ? BodyRig.Style.Lizard : BodyRig.Style.Human); if (!on && g && FakeSkin.Value != 1) g.GetComponent<BodyRig>().GiveTorch(); rig = g ? g.GetComponent<BodyRig>() : null; if (on && !instant) Sfx.Play("skin_scream", transform.position + Vector3.up * 1.6f, 1, 45);
        }
        void OnState(State o, State n)
        {
            if (Boss) { StateDeep(o, n); return; }
            var at = transform.position + Vector3.up * 1.6f;
            if (n == State.Chase && o is not State.Attack && kind == MonsterKind.Howler) Sfx.Play("bacteria_howl", at, 1, 60); if (n == State.Chase && o is not State.Attack && kind == MonsterKind.Hound) Sfx.Play("hound_bark", at, 1, 38);
            if (n == State.Stunned) Sfx.Play("hound_growl", at, 1, 25); if (n == State.Attack) Sfx.Play(kind switch { MonsterKind.Howler => "bacteria_attack", MonsterKind.Hound => "hound_attack", MonsterKind.Smiler => "smiler_attack", MonsterKind.Moth => "smiler_attack", _ => "skin_scream" }, at, kind == MonsterKind.Moth ? .4f : .95f, 28);
        }

        void LateUpdate()
        {
            float dt = Mathf.Max(Time.deltaTime, 1e-4f); var v = (transform.position - lastPos) / dt; lastPos = transform.position; if (v.sqrMagnitude > 200) v = Vector3.zero; vel = Vector3.Lerp(vel, v, 1 - Mathf.Exp(-dt * 9));
            if (rig) { rig.velocity = transform.InverseTransformDirection(vel); rig.reach = S is State.Chase or State.Attack && Hostile ? S == State.Attack ? 1.15f : kind == MonsterKind.Hound ? .5f : .55f : 0; rig.crouch = kind == MonsterKind.SkinStealer && Revealed.Value ? .25f : 0; if (kind == MonsterKind.Howler && LevelInstance.Current && Near(LevelInstance.Current.data)) rig.crouch = .5f; if (Boss) PoseDeep(); }
            if (kind == MonsterKind.Smiler && model && Camera.main) { var c = Camera.main.transform.position - model.position; model.rotation = Quaternion.Slerp(model.rotation, Quaternion.LookRotation(c), dt * 5); bool rage = S is State.Chase or State.Attack; model.localPosition = new Vector3(0, 1.55f + Mathf.Sin(Time.time * 1.3f) * .05f, 0) + Random.insideUnitSphere * (rage ? .03f : .003f); model.localScale = Vector3.one * (S == State.Attack ? 1.5f : 1); }
            if (kind == MonsterKind.Moth && model) { float f = Mathf.Sin(Time.time * (Chasing ? 34 : 21)) * 46; if (wingL) wingL.localRotation = Around(wingL, f) * wl; if (wingR) wingR.localRotation = Around(wingR, -f) * wr; model.localPosition = new Vector3(Mathf.Sin(Time.time * 2.3f) * .25f, 1.75f + Mathf.Sin(Time.time * 3.1f) * .2f, 0); }
        }
        Quaternion Around(Transform w, float deg) => Quaternion.AngleAxis(deg, w.parent.InverseTransformDirection(model.forward));
        bool Near(LevelData D) { var p = D.CellOf(transform.position + transform.forward * .6f); if (!D.In(p.x, p.y)) return false; for (int d = 0; d < 4; d++) if (D.GetEdge(p.x, p.y, d) == Edge.Door) { D.WallPoint(p.x, p.y, d, 0, out _); var w = D.WallPoint(p.x, p.y, d, 0, out _); if ((w - transform.position).sqrMagnitude < 2) return true; } return false; }

        // ------------------------------------------------------------------ senses
        LevelInstance World => LevelInstance.Current;
        bool Clear(Vector3 a, Vector3 b) => World.Sees(a, b) && !Physics.Linecast(a, b, 1, QueryTriggerInteraction.Ignore);
        bool CanSee(PlayerAvatar p, float range, float fov)
        {
            var e = transform.position + Vector3.up * 1.5f; var d = p.Eye - e; float m = d.magnitude; float dark = World.LightAt(p.transform.position) < .07f && !p.LampOn ? .4f : 1; range *= dark * (p.Crouched.Value ? .6f : 1); if (m > range) return false; if (m > 2.2f && Vector3.Angle(transform.forward, new Vector3(d.x, 0, d.z)) > fov * .5f) return false; return Clear(e, p.Eye);
        }
        bool LampOnMe(PlayerAvatar p, float range) { if (!p.LampOn) return false; var d = transform.position + Vector3.up * 1.3f - p.Eye; return d.magnitude < range && Vector3.Angle(p.LookDir, d) < 17 && Clear(p.Eye, transform.position + Vector3.up * 1.3f); }
        bool Watched(PlayerAvatar p) { var d = transform.position + Vector3.up * 1.5f - p.Eye; return d.magnitude < 20 && Vector3.Angle(p.LookDir, d) < 34 && Clear(p.Eye, transform.position + Vector3.up * 1.5f); }
        PlayerAvatar Closest(System.Func<PlayerAvatar, bool> ok) { PlayerAvatar b = null; float bd = 1e9f; foreach (var p in PlayerAvatar.All) { if (p.Life != Life.Alive || !ok(p)) continue; float d = (p.transform.position - transform.position).sqrMagnitude; if (d < bd) { bd = d; b = p; } } return b; }

        public void Hear(Vector3 at, float radius, PlayerAvatar who)
        {
            if (!IsSpawned || kind is MonsterKind.Smiler or MonsterKind.Moth or MonsterKind.Beast || S is State.Dead or State.Chase or State.Attack or State.Stunned or State.Follow) return; if (kind is MonsterKind.Hound or MonsterKind.Lineman) radius *= 1.7f; else if (kind == MonsterKind.SkinStealer) radius *= .8f; if (World.data.Blocked(at.x, at.z, transform.position.x, transform.position.z)) radius *= .72f;
            if ((at - transform.position).magnitude > radius) return; lastSeen = at; if (S != State.Investigate) Set(State.Investigate); stateT = 0;
        }

        // ------------------------------------------------------------------ brain
        void Set(State s) { StateVar.Value = (byte)s; stateT = 0; struck = false; repath = 0; }
        void Go(Vector3 p, float speed) { if (!agent.isOnNavMesh) return; agent.speed = speed; agent.isStopped = false; if (Time.time < repath) return; repath = Time.time + .22f; agent.SetDestination(p); }
        void Halt() { if (agent.isOnNavMesh) { agent.isStopped = true; agent.velocity = Vector3.zero; } }
        void Face(Vector3 p, float r = 8) { var d = p - transform.position; d.y = 0; if (d.sqrMagnitude > .01f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(d), Time.deltaTime * r); }
        bool Arrived => agent.isOnNavMesh && !agent.pathPending && agent.remainingDistance < .9f;
        void Hunt(PlayerAvatar p) { prey = p; Target.Value = p.OwnerClientId; lostT = 0; lastSeen = p.transform.position; if (S != State.Chase) Set(State.Chase); }

        void Update()
        {
            if (!IsServer || !IsSpawned || !World || !GameDirector.I || agent == null || !agent.enabled) return; stateT += Time.deltaTime; if (GameDirector.I.Phase != Phase.Playing) { Halt(); return; } if (prey && (!prey.IsSpawned || prey.Life != Life.Alive)) { prey = null; Target.Value = ulong.MaxValue; if (S is State.Chase or State.Attack or State.Follow or State.Watched) Set(State.Roam); }
            if (Time.time > voice) { voice = Time.time + Random.Range(9, 24); if (kind == MonsterKind.Hound && !Chasing) GameDirector.I.SoundRpc("hound_growl", transform.position + Vector3.up, .7f, 24); if (kind == MonsterKind.SkinStealer && !Revealed.Value) GameDirector.I.SoundRpc("skin_mimic", transform.position + Vector3.up * 1.6f, .7f, 24); if (kind == MonsterKind.Howler && S == State.Roam && Random.value < .3f) GameDirector.I.SoundRpc("bacteria_howl", transform.position + Vector3.up * 2, .6f, 55); }
            if (S == State.Attack) { Attack(); return; }
            switch (kind) { case MonsterKind.Smiler: Smiler(); break; case MonsterKind.SkinStealer when !Revealed.Value: Stealer(); break; case MonsterKind.Moth: Moth(); break; case MonsterKind.Lineman: Lineman(); break; case MonsterKind.Beast: Beast(); break; default: Hunter(); break; }
            if (agent.isOnNavMesh && !agent.isStopped && agent.velocity.sqrMagnitude < .02f) { stuckT += Time.deltaTime; if (stuckT > 3) { stuckT = 0; agent.ResetPath(); if (S is State.Roam or State.Investigate or State.Search) Set(State.Roam); } } else stuckT = 0;
        }

        void Attack()
        {
            if (!prey) { Set(State.Roam); return; } Halt(); Face(prey.transform.position, 12); float wind = kind == MonsterKind.Moth ? .2f : .38f;
            if (!struck && stateT > wind) { struck = true; cool = Time.time + 1.15f; if ((prey.transform.position - transform.position).magnitude < Reach * 1.35f && World.Sees(transform.position, prey.transform.position)) { prey.ServerDamage(Damage, kind.ToString(), NetworkObject); if (kind == MonsterKind.Smiler) { Relocate(); return; } } }
            if (stateT > wind + .5f && kind == MonsterKind.Beast) { Vanish(GameDirector.I.Step >= 2 ? 6 : 14); return; }
            if (stateT > wind + .5f) { if (prey && prey.Life == Life.Alive) Set(State.Chase); else Set(State.Roam); }
        }
        bool TryStrike() { if (Time.time < cool || !prey || (prey.transform.position - transform.position).magnitude > Reach || !World.Sees(transform.position, prey.transform.position)) return false; Set(State.Attack); return true; }

        void Hunter()
        {
            bool hound = kind == MonsterKind.Hound; float range = hound ? 9 : kind == MonsterKind.SkinStealer ? 18 : 24;
            if (hound && S != State.Stunned && Time.time > stunCool) foreach (var p in PlayerAvatar.All) if (p.Life == Life.Alive && LampOnMe(p, 9)) { stunCool = Time.time + 7.5f; Set(State.Stunned); break; }
            if (S == State.Stunned) { Halt(); if (stateT > 1.9f) Set(prey ? State.Chase : State.Search); return; }
            if (S == State.Chase)
            {
                if (!prey) { Set(State.Search); return; } bool see = CanSee(prey, range * 1.25f, 230) || (hound && prey.ServerSpeed > 2 && !prey.Crouched.Value && (prey.transform.position - transform.position).magnitude < 13); if (see) { lostT = 0; lastSeen = prey.transform.position; } else lostT += Time.deltaTime; if (lostT < 1.2f) lastSeen = prey.transform.position;
                if (TryStrike()) return; Go(lastSeen, ChaseSpeed); if (lostT > (hound ? 3 : 4.5f) || (lostT > 1.5f && Arrived)) { prey = null; Target.Value = ulong.MaxValue; Set(State.Search); }
                if (kind == MonsterKind.SkinStealer && stateT > 24) { prey = null; Target.Value = ulong.MaxValue; Relocate(); Revealed.Value = false; Set(State.Roam); } return;
            }
            if (Time.time > think) { think = Time.time + .15f; var p = Closest(q => CanSee(q, range, hound ? 200 : 125)); if (p) { Hunt(p); return; } }
            Wander();
        }

        void Wander()
        {
            switch (S)
            {
                case State.Investigate: Go(lastSeen, kind is MonsterKind.Hound or MonsterKind.Lineman ? 4.3f : Roam * 1.7f); if (Arrived || stateT > (kind == MonsterKind.Lineman ? 28 : 16)) Set(State.Search); break;
                case State.Search: if (Arrived || stateT < .05f) { var r = Random.insideUnitCircle * 7; if (NavMesh.SamplePosition(lastSeen + new Vector3(r.x, 0, r.y), out var h, 3, NavMesh.AllAreas)) { repath = 0; Go(h.position, Roam * 1.35f); } } if (stateT > 9) Set(State.Roam); break;
                default:
                    if (S != State.Roam) Set(State.Roam); if ((Arrived && stateT > .4f) || stateT > 26 || !agent.hasPath)
                    {   // drift towards a random player, never straight onto them
                        stateT = 0; Vector3 c = transform.position; float rad = 20; var l = PlayerAvatar.All.FindAll(p => p.Life == Life.Alive); if (l.Count > 0) { c = l[Random.Range(0, l.Count)].transform.position; rad = kind == MonsterKind.SkinStealer ? 9 : 17; }
                        for (int i = 0; i < 12; i++) { var r = Random.insideUnitCircle * rad; if (NavMesh.SamplePosition(c + new Vector3(r.x, 0, r.y), out var h, 2.5f, NavMesh.AllAreas) && (World.data.exitZone.center - h.position).magnitude > 4) { repath = 0; Go(h.position, Roam); break; } }
                    }
                    break;
            }
        }

        /// <summary>Walks up like a lost teammate, strikes when someone is alone or stares too long.</summary>
        void Stealer()
        {
            var p = Closest(q => (q.transform.position - transform.position).magnitude < 17 && World.Sees(q.transform.position, transform.position)); if (!p) { followT = Mathf.Max(0, followT - Time.deltaTime); if (S == State.Follow) Set(State.Search); lastSeen = S == State.Search ? lastSeen : transform.position; Wander(); return; }
            if (S != State.Follow) Set(State.Follow); prey = p; float d = (p.transform.position - transform.position).magnitude; followT += Time.deltaTime; litT = LampOnMe(p, 8) ? litT + Time.deltaTime : Mathf.Max(0, litT - Time.deltaTime); lastSeen = p.transform.position;
            if (d > 3.8f) Go(p.transform.position, Mathf.Min(PlayerController.Walk * 1.05f, d * .7f)); else { Halt(); Face(p.transform.position, 4); }
            bool alone = true; foreach (var q in PlayerAvatar.All) if (q != p && q.Life == Life.Alive && (q.transform.position - p.transform.position).magnitude < 9) alone = false; if (litT > 2.6f || d < 1.6f || followT > (alone ? 9 : 24)) { Revealed.Value = true; followT = litT = 0; cool = Time.time + 1.1f; Hunt(p); }
        }

        void Smiler()
        {
            float here = World.LightAt(transform.position); bool roaming = World.data.index == 2; if (here > .24f) { litT += Time.deltaTime; if (litT > (roaming ? 2.5f : 1.2f)) { if (roaming && !World.blackout) { NetworkObject.Despawn(); return; } litT = 0; Relocate(); return; } } else litT = 0;
            var p = Closest(q => (q.transform.position - transform.position).magnitude < 14 && World.Sees(q.transform.position, transform.position)); if (!p) { prey = null; if (S != State.Roam) Set(State.Roam); if ((home - transform.position).magnitude > 1.5f) Go(home, 1.2f); else Halt(); rageT = 0; return; }
            prey = p; Target.Value = p.OwnerClientId; if (LampOnMe(p, 14)) rageT = Mathf.Min(rageT + Time.deltaTime * 2.2f, 3); else rageT = Mathf.Max(0, rageT - Time.deltaTime);
            bool watched = false; foreach (var q in PlayerAvatar.All) if (q.Life == Life.Alive && Watched(q)) watched = true; if (rageT > .9f) { if (S != State.Chase) Set(State.Chase); if (TryStrike()) return; Go(p.transform.position, 5.4f); }
            else if (watched) { if (S != State.Watched) Set(State.Watched); Halt(); Face(p.transform.position); } else { if (S != State.Investigate) Set(State.Investigate); if (TryStrike()) return; Go(p.transform.position, ChaseSpeed); }
        }
        void Relocate()
        {
            var s = World.data.darkSpots; Vector3 to = home; float best = -1; if (kind == MonsterKind.Smiler && s.Count > 0) foreach (var c in s) { float near = 99; foreach (var p in PlayerAvatar.All) near = Mathf.Min(near, (p.transform.position - c).magnitude); float v = Mathf.Min(near, 30) + Random.value * 12; if (near > 9 && v > best) { best = v; to = c; } }
            if (best < 0 && GameDirector.I.RandomPoint(18, 60, out var r)) to = r; if (NavMesh.SamplePosition(to, out var h, 3, NavMesh.AllAreas)) to = h.position; home = to; agent.Warp(to); GetComponent<Unity.Netcode.Components.NetworkTransform>().Teleport(to, transform.rotation, Vector3.one); prey = null; rageT = 0; Target.Value = ulong.MaxValue; Set(State.Roam);
        }

        void Moth()
        {
            if (S == State.Chase) { if (!prey) { Set(State.Roam); return; } bool drawn = prey.LampOn && (prey.transform.position - transform.position).magnitude < 24; lostT = drawn ? 0 : lostT + Time.deltaTime; if (lostT > 2.2f) { prey = null; Target.Value = ulong.MaxValue; Set(State.Roam); return; } if (TryStrike()) return; Go(prey.transform.position, ChaseSpeed); return; }
            if (Time.time > think) { think = Time.time + .25f; var p = Closest(q => q.LampOn && (q.transform.position - transform.position).magnitude < 17 && Clear(transform.position + Vector3.up * 1.6f, q.Eye)); if (p) { Hunt(p); return; } }
            foreach (var d in DroppedItem.All) if (d.Lit.Value && (d.transform.position - transform.position).magnitude < 14) { Go(d.transform.position, Roam * 1.5f); return; } Wander();
        }
    }
}
