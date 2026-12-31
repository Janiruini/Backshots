using UnityEngine;

namespace Backrooms
{
    /// <summary>
    /// The cameramen of Level 4. They never hurt anybody: whoever walks into the picture gets followed at a stroll and filmed.
    /// They see badly, turn slowly and give up as soon as somebody leaves the shot. What five seconds of footage lead to is in GameDirector.Studio.
    /// </summary>
    public partial class MonsterAI
    {
        public const float FilmRange = 7.5f, FilmCone = 62, FilmKeep = 3;
        Transform shoulderCam; Renderer tally; Light beam; float restT;
        /// <summary>Follow is the state in which a cameraman has somebody in the shot.</summary>
        public bool Filming => kind == MonsterKind.Cameraman && S == State.Follow;

        void LookStudio()
        {
            rig = Rigged(trueBody, BodyRig.Style.Human); loop = Sfx.Loop("camera_loop", transform, .22f, 11); loop.transform.localPosition = Vector3.up * 1.6f; var pf = GameAssets.Prop("ShoulderCam"); if (!pf || !rig) return;
            shoulderCam = Instantiate(pf, transform).transform; foreach (var c in shoulderCam.GetComponentsInChildren<Collider>()) Destroy(c); foreach (var r in shoulderCam.GetComponentsInChildren<Renderer>()) if (r.name.StartsWith("Tally")) tally = r; rig.shoulderCam = shoulderCam;
            // the lamp on top shows exactly what the camera sees
            var g = new GameObject("beam"); g.transform.SetParent(shoulderCam, false); g.transform.localPosition = new Vector3(0, .22f, .34f); g.transform.localRotation = Quaternion.Euler(6, 0, 0); beam = g.AddComponent<Light>(); beam.type = LightType.Spot; beam.spotAngle = FilmCone; beam.innerSpotAngle = FilmCone * .7f; beam.range = FilmRange + 1.5f; beam.color = new Color(1, .95f, .86f); beam.intensity = 40; beam.shadows = LightShadows.Hard; beam.shadowNearPlane = .15f; var o = GameObject.CreatePrimitive(PrimitiveType.Sphere); Destroy(o.GetComponent<Collider>()); o.transform.SetParent(g.transform, false); o.transform.localPosition = Vector3.back * .03f; o.transform.localScale = new Vector3(.07f, .05f, .03f); var or = o.GetComponent<Renderer>(); or.sharedMaterial = GameAssets.Mat("EmissiveSoft"); or.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        void PoseStudio()
        {
            bool on = Filming; if (tally) tally.enabled = on && Time.time % 1 < .72f; if (beam) beam.intensity = Mathf.Lerp(beam.intensity, on ? 95 : 40, Time.deltaTime * 6); if (loop) loop.volume = Mathf.Lerp(loop.volume, on ? .8f : .22f, Time.deltaTime * 5);
            var p = on ? PlayerOf(Target.Value) : null; float want = 0; if (p) { var d = p.Eye - (transform.position + Vector3.up * 1.6f); want = -Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg; } rig.pitch = Mathf.Lerp(rig.pitch, Mathf.Clamp(want, -30, 35), Time.deltaTime * 5);
        }
        static PlayerAvatar PlayerOf(ulong client) { foreach (var p in PlayerAvatar.All) if (p.OwnerClientId == client) return p; return null; }

        /// <summary>Server: is this player in the picture right now? Sneaking and darkness shorten the range.</summary>
        public bool InShot(PlayerAvatar p, float slack = 1)
        {
            if (kind != MonsterKind.Cameraman || p.Life != Life.Alive || Time.time < restT) return false; var e = transform.position + Vector3.up * 1.6f; var d = p.Eye - e; float range = FilmRange * slack * (p.Crouched.Value ? .7f : 1) * (World.LightAt(p.transform.position) < .07f && !p.LampOn ? .5f : 1);
            return d.magnitude < range && Vector3.Angle(transform.forward, new Vector3(d.x, 0, d.z)) < FilmCone * .5f * slack && Clear(e, p.Eye);
        }
        /// <summary>The take is in the can, now it needs a break.</summary>
        public void Cut(float seconds) { restT = Time.time + seconds; been.Add(transform.position); prey = null; Target.Value = ulong.MaxValue; if (agent && agent.isOnNavMesh) agent.updateRotation = true; Set(State.Roam); if (agent && agent.isOnNavMesh) agent.ResetPath(); }

        void Cameraman()
        {
            if (S == State.Follow)
            {
                if (!prey) { agent.updateRotation = true; Set(State.Roam); return; } bool see = InShot(prey, 1.12f) && !prey.FilmBreak; lostT = see ? 0 : lostT + Time.deltaTime; if (see) lastSeen = prey.transform.position;
                if (lostT > 1.3f || prey.FilmBreak) { agent.updateRotation = true; Lose(); return; }
                agent.updateRotation = false; Face(lastSeen, 2.6f); if ((lastSeen - transform.position).magnitude > FilmKeep) Go(lastSeen, 2.45f); else Halt(); return;
            }
            agent.updateRotation = true; if (Time.time > think) { think = Time.time + .15f; var p = Closest(q => !q.FilmBreak && InShot(q, Time.time < dullT ? .6f : 1)); if (p) { prey = p; Target.Value = p.OwnerClientId; lostT = 0; lastSeen = p.transform.position; Set(State.Follow); return; } } Wander();
        }
    }
}
