using System;
using System.Collections.Generic;
using UnityEngine;

namespace Backrooms
{
    /// <summary>
    /// Procedural animation for any skeleton that uses the shared bone names. Rotations are applied relative to the
    /// bind pose in root space, so bone axes from the modelling tool do not matter.
    /// </summary>
    [DefaultExecutionOrder(50)] public class BodyRig : MonoBehaviour
    {
        public enum Style { Human, Howler, Stealer, Quadruped, Lizard }
        public enum Pose : byte { None, Wave, Point, Dance, Sit }

        class Bone { public Transform t; public Quaternion rest; public Vector3 pos, dir, local; public float len; public Quaternion now = Quaternion.identity; }
        readonly Dictionary<string, Bone> b = new();

        public Style style; public Vector3 velocity; public float crouch, pitch, reach, collapse; public bool light, talking; public Pose emote; public float speedScale = 1, lookYaw, turn; public bool holding, torchOn;
        public event Action<float> Step;       // argument: 0..1 loudness
        public Transform HandR => b.TryGetValue("Hand_R", out var h) ? h.t : null; public Transform HeadT => b.TryGetValue("Head", out var h) ? h.t : null;
        readonly List<string> tents = new(); float phase, blend, cr, lightW, reachW, colW, emoteW, seed; Vector3 vel; Pose lastEmote; float hipH, legLen;

        static readonly string[] names = { "Hips", "Spine", "Chest", "Neck", "Head", "Shoulder_L", "UpperArm_L", "LowerArm_L", "Hand_L", "UpperLeg_L", "LowerLeg_L", "Foot_L", "Fingers_L", "Thumb_L", "Shoulder_R", "UpperArm_R", "LowerArm_R", "Hand_R", "UpperLeg_R", "LowerLeg_R", "Foot_R", "Fingers_R", "Thumb_R", "Jaw", "Tongue", "Tail1", "Tail2", "Tail3", "Tail4", "Tail5" };

        public void Bind()
        {
            b.Clear(); tents.Clear(); seed = UnityEngine.Random.value * 100; var inv = Quaternion.Inverse(transform.rotation);
            foreach (var t in GetComponentsInChildren<Transform>(true))
                if ((Array.IndexOf(names, t.name) >= 0 || t.name.StartsWith("Tent")) && !b.ContainsKey(t.name)) b[t.name] = new Bone { t = t, rest = inv * t.rotation, pos = transform.InverseTransformPoint(t.position), local = t.localPosition };
            foreach (var n in b.Keys) if (n.StartsWith("Tent")) tents.Add(n); tents.Sort(StringComparer.Ordinal);   // Tent<arm>_<joint>, so parents come first
            void Link(string p, string c) { if (b.TryGetValue(p, out var x) && b.TryGetValue(c, out var y)) { x.dir = (y.pos - x.pos).normalized; x.len = (y.pos - x.pos).magnitude; } }
            foreach (var s in new[] { "_L", "_R" }) { Link("UpperArm" + s, "LowerArm" + s); Link("LowerArm" + s, "Hand" + s); Link("UpperLeg" + s, "LowerLeg" + s); Link("LowerLeg" + s, "Foot" + s); }
            Link("Neck", "Head"); if (b.TryGetValue("Hips", out var h)) hipH = h.pos.y; if (b.TryGetValue("UpperLeg_L", out var u) && b.TryGetValue("LowerLeg_L", out var l)) legLen = u.len + l.len;
        }

        // ------------------------------------------------------------------ flashlight: rides on the bones of the right hand
        public Transform Torch { get; private set; } Material torchLens, torchGlass; Quaternion torchRest, curl, thumbCurl; Vector3 torchAt; bool lensOn = true;
        const float Diagonal = 46, FingerCurl = 80;
        /// <summary>Puts a flashlight into the right fist. It lies diagonally across the palm and leaves the hand on the thumb side.</summary>
        public void GiveTorch()
        {
            var pf = GameAssets.Prop("Flashlight"); if (!pf || Torch || !b.TryGetValue("Hand_R", out var h) || !b.TryGetValue("Fingers_R", out var f)) return; Torch = Instantiate(pf, transform).transform; foreach (var c in Torch.GetComponentsInChildren<Collider>()) Destroy(c);
            foreach (var r in Torch.GetComponentsInChildren<Renderer>()) foreach (var m in r.materials) if (m.name.StartsWith("EmissiveWhite")) torchLens = m; else if (m.name.StartsWith("Glass")) torchGlass = m;
            Vector3 d = (f.pos - h.pos).normalized, side = Vector3.ProjectOnPlane(Vector3.forward, d).normalized, palm = Vector3.Cross(d, side), fwd = side * Mathf.Cos(Diagonal * Mathf.Deg2Rad) + d * Mathf.Sin(Diagonal * Mathf.Deg2Rad);
            torchRest = Quaternion.LookRotation(fwd, Vector3.Cross(fwd, -palm)); torchAt = d * .08f + palm * .036f; curl = Quaternion.AngleAxis(FingerCurl, Vector3.Cross(d, palm)); thumbCurl = Quaternion.AngleAxis(34, Vector3.Cross(d, palm)) * Quaternion.AngleAxis(-30, palm);
        }
        /// <summary>Hand rotation that points the flashlight along a direction, both in root space.</summary>
        Quaternion AimTorch(Vector3 dir, float roll) => Quaternion.LookRotation(dir, Quaternion.AngleAxis(roll, dir) * Vector3.up) * Quaternion.Inverse(torchRest);
        void Fist(Quaternion hand) { if (!Torch) { Rot("Fingers_R", hand); Rot("Thumb_R", hand); return; } Rot("Fingers_R", hand * curl); Rot("Thumb_R", hand * thumbCurl); }
        void PlaceTorch()
        {
            if (!Torch) return; var h = b["Hand_R"]; var q = h.t.rotation * Quaternion.Inverse(h.rest); var r = q * torchRest; Torch.SetPositionAndRotation(h.t.position + q * torchAt + r * new Vector3(0, -.029f, .034f), r); if (lensOn == torchOn) return; lensOn = torchOn; var glow = torchOn ? new Color(9, 8.6f, 7.4f) : new Color(.01f, .01f, .01f); if (torchLens) torchLens.SetColor("_EmissionColor", glow); if (torchGlass) torchGlass.SetColor("_EmissionColor", glow);
        }
        public bool TorchLens(out Vector3 p) { p = Torch ? Torch.position + Torch.rotation * new Vector3(0, .029f, .17f) : default; return Torch; }

        void Rot(string n, Quaternion d) { if (b.TryGetValue(n, out var x)) { x.now = d; x.t.rotation = transform.rotation * d * x.rest; } }
        Vector3 P(string n) => transform.InverseTransformPoint(b[n].t.position);
        /// <summary>Aims a bone, carrying the twist of its parent.</summary>
        void Aim(string n, Vector3 dir, Quaternion parent) { if (!b.TryGetValue(n, out var x)) return; Rot(n, Quaternion.FromToRotation(parent * x.dir, dir) * parent); }

        void Limb(string up, string lo, string end, Vector3 target, Vector3 hint, Quaternion parent, Quaternion endRot)
        {
            if (!b.ContainsKey(up) || !b.ContainsKey(lo)) return;
            Vector3 a = P(up); float l1 = b[up].len, l2 = b[lo].len; Vector3 d = target - a; float dist = Mathf.Clamp(d.magnitude, Mathf.Abs(l1 - l2) + .01f, l1 + l2 - .004f); d = d.normalized;
            float c = Mathf.Clamp((l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist), -1, 1); Vector3 n = Vector3.ProjectOnPlane(hint, d).normalized; Vector3 mid = a + d * (l1 * c) + n * (l1 * Mathf.Sqrt(1 - c * c));
            Aim(up, (mid - a).normalized, parent); Aim(lo, (a + d * dist - mid).normalized, b[up].now); Rot(end, endRot == Quaternion.identity ? b[lo].now : endRot);
        }

        void LateUpdate()
        {
            if (b.Count == 0) return; if (viewModel) { Arms(); PlaceTorch(); return; } float dt = Time.deltaTime, k = 1 - Mathf.Exp(-dt * 10);
            vel = Vector3.Lerp(vel, velocity, k); float sp = new Vector2(vel.x, vel.z).magnitude / Mathf.Max(.1f, speedScale); blend = Mathf.Lerp(blend, Mathf.Clamp01(sp / .6f), k); cr = Mathf.Lerp(cr, crouch, k);
            lightW = Mathf.Lerp(lightW, light && emote == Pose.None ? 1 : 0, k); reachW = Mathf.Lerp(reachW, reach, k * .7f); colW = Mathf.MoveTowards(colW, collapse, dt * 2.2f);
            if (emote != Pose.None) lastEmote = emote; emoteW = Mathf.Lerp(emoteW, emote == Pose.None ? 0 : 1, k);
            float run = Mathf.InverseLerp(3.2f, 5, sp), stride = Mathf.Lerp(.75f, 1.55f, Mathf.InverseLerp(.8f, 5, sp)) * Mathf.Max(.7f, legLen / .85f); if (style == Style.Lizard) { run = Mathf.InverseLerp(3.4f, 6, sp); stride = Mathf.Lerp(.3f, .6f, Mathf.InverseLerp(.8f, 6, sp)); } float old = phase;
            phase = (phase + dt * sp / (stride * 2)) % 1; if (sp > .5f && (int)(old * 2) != (int)(phase * 2)) Step?.Invoke(Mathf.Clamp01(sp / 5));
            if (style == Style.Lizard) Crawl(run, stride); else if (style == Style.Quadruped) Quad(sp, run, stride); else Biped(sp, run, stride); PlaceTorch();
        }

        Vector3 FootPath(float ph, float stride, float lift, float stance, Vector3 dir, out float swing)
        {
            ph -= Mathf.Floor(ph); if (ph < stance) { swing = 0; return dir * Mathf.Lerp(stride * .5f, -stride * .5f, ph / stance); }
            float s = (ph - stance) / (1 - stance); swing = Mathf.Sin(s * Mathf.PI); return dir * Mathf.Lerp(-stride * .5f, stride * .5f, Mathf.SmoothStep(0, 1, s)) + Vector3.up * (swing * lift);
        }

        bool viewModel; Vector3 vmR, vmL; Transform vmSpace;
        /// <summary>First-person arms: both hands go to points given in the space of the view.</summary>
        public void ViewModel(Vector3 right, Vector3 left, Transform space) { viewModel = true; vmR = right; vmL = left; vmSpace = space; }
        void Arms()
        {
            for (int i = 0; i < 2; i++)
            {
                string s = i == 0 ? "_L" : "_R"; float sg = i == 0 ? -1 : 1; if (!b.ContainsKey("UpperArm" + s)) continue; Rot("Shoulder" + s, Quaternion.identity);
                Limb("UpperArm" + s, "LowerArm" + s, "Hand" + s, transform.InverseTransformPoint(vmSpace.TransformPoint(i == 0 ? vmL : vmR)), new Vector3(sg * .8f, -1, -.2f), Quaternion.identity, i == 1 && Torch ? AimTorch(Quaternion.Euler(-1, -3, 0) * Vector3.forward, -42) : Quaternion.identity); var q = b["Hand" + s].now; if (i == 1) { Fist(q); continue; } Rot("Fingers" + s, q); Rot("Thumb" + s, q);
            }
        }

        void Biped(float sp, float run, float stride)
        {
            float t = Time.time + seed; bool how = style == Style.Howler, mon = style != Style.Human; Vector3 dir = sp > .05f ? new Vector3(vel.x, 0, vel.z).normalized : Vector3.forward; float w = blend;
            float wave = phase * Mathf.PI * 2, breath = Mathf.Sin(t * 1.6f);
            float sit = lastEmote == Pose.Sit ? emoteW : 0, dance = lastEmote == Pose.Dance ? emoteW : 0;
            float drop = cr * legLen * .42f + sit * hipH * .86f + dance * (.05f + .05f * Mathf.Sin(t * 9)) + run * .05f;
            float bob = Mathf.Abs(Mathf.Sin(wave)) * (.028f + .03f * run) * w; float lean = (run * 9 + cr * 26 + (how ? 9 + reachW * 14 : 0)) * Mathf.Sign(vel.z + .01f) * (vel.z < -.2f ? -.4f : 1);
            float twist = Mathf.Sin(wave) * (6 + 5 * run) * w; float jitter = mon ? (Mathf.PerlinNoise(t * 7, 0) - .5f) * 5 : 0;
            Quaternion hips = Quaternion.Euler(cr * 10 + colW * 0, -twist * .6f + dance * Mathf.Sin(t * 4.5f) * 14, Mathf.Sin(wave) * 2 * w);
            if (b.TryGetValue("Hips", out var H)) { Rot("Hips", hips); H.t.position = transform.TransformPoint(H.pos + new Vector3(dance * Mathf.Sin(t * 4.5f) * .07f, -drop + bob, -cr * .1f)); }
            Quaternion sq = Quaternion.Euler(lean * .5f + breath * .6f, twist * .3f, jitter * .5f), cq = Quaternion.Euler(lean + breath * 1.1f, twist * .8f - dance * Mathf.Sin(t * 4.5f) * 12, jitter);
            Rot("Spine", sq); Rot("Chest", cq); float pit = Mathf.Clamp(pitch, -70, 70); float nod = talking ? Mathf.Sin(t * 11) * 2.5f : 0;
            Rot("Neck", Quaternion.Euler(Mathf.Lerp(lean, pit, .5f), 0, jitter)); Rot("Head", Quaternion.Euler(pit * .85f + nod + (how ? 12 : 0), how ? Mathf.Sin(t * .7f) * 12 : 0, how ? 17 + jitter * 3 : mon ? jitter * 2 : 0));
            for (int i = 0; i < tents.Count; i++)
            {   // face tentacles: a slow wave that runs down each arm, they spread when it reaches for someone
                int arm = tents[i][4] - '0', joint = tents[i][^1] - '0'; float out_ = (arm - 4) / 4f, wv = t * (1.5f + reachW * 4) + arm * 1.9f - joint * .9f; Rot(tents[i], b["Head"].now * Quaternion.Euler(-reachW * 17 * joint + Mathf.Sin(wv) * (3 + 4 * joint) - pit * .3f, 0, (Mathf.Sin(wv * .77f + 2) * 5 + out_ * reachW * 13) * joint));
            }
            if (b.ContainsKey("Jaw")) Rot("Jaw", Quaternion.Euler(lean + reachW * 24 + Mathf.Max(0, breath) * 4, 0, 0));

            for (int i = 0; i < 2; i++)
            {
                string s = i == 0 ? "_L" : "_R"; float sg = i == 0 ? -1 : 1; if (!b.TryGetValue("Foot" + s, out var F)) break;
                Vector3 basePos = new(F.pos.x * (1 + cr * .35f), F.pos.y, F.pos.z); var off = FootPath(phase + i * .5f, stride, .09f + .16f * run, Mathf.Lerp(.6f, .42f, run), dir, out float sw) * w;
                Vector3 target = basePos + off; Vector3 hint = Vector3.forward + Vector3.right * sg * (.15f + cr * .35f); if (sit > .01f) { target = Vector3.Lerp(target, new Vector3(F.pos.x * 1.2f, F.pos.y + .02f, legLen * .8f), sit); hint += Vector3.up * sit * 2; }
                if (dance > .01f) target += Vector3.up * dance * Mathf.Max(0, Mathf.Sin(t * 9 + i * Mathf.PI)) * .09f;
                Limb("UpperLeg" + s, "LowerLeg" + s, "Foot" + s, target, hint, hips, Quaternion.Euler(sw * 28 * w * Mathf.Sign(vel.z + .01f) - sit * 25, sg * 7, 0));
            }
            for (int i = 0; i < 2; i++)
            {
                string s = i == 0 ? "_L" : "_R"; float sg = i == 0 ? -1 : 1; if (!b.ContainsKey("UpperArm" + s)) break; Rot("Shoulder" + s, cq);
                float len = b["UpperArm" + s].len + b["LowerArm" + s].len; Vector3 sh = P("UpperArm" + s); float swing = -Mathf.Sin(wave + i * Mathf.PI) * w * (i == 1 ? 1 - lightW : 1);
                Vector3 rest = new Vector3(sg * (.13f + run * .03f), -.93f + run * .3f, .1f + run * .26f + swing * Mathf.Lerp(.3f, .42f, run)) * len; Vector3 hint = new(sg * .45f, -.2f, -1);
                if (how) rest = new Vector3(sg * .16f, -.93f, .26f + swing * .2f + Mathf.Sin(t * 1.3f + i) * .04f) * len;
                if (i == 1) rest = Vector3.Lerp(rest, Quaternion.Euler(pit * .8f, 0, 0) * new Vector3(.04f, -.12f, .66f) * len + Vector3.down * .13f, lightW);
                rest = Vector3.Lerp(rest, new Vector3(-sg * .1f, .12f + Mathf.Sin(t * 13 + i * 2) * .06f, .93f) * len, reachW);
                if (emoteW > .01f)
                {
                    Vector3 e = rest; switch (lastEmote)
                    {
                        case Pose.Wave: if (i == 1) { e = new Vector3(.42f + Mathf.Sin(t * 9) * .2f, .72f, .16f) * len; hint = new Vector3(1, -.6f, 0); } break;
                        case Pose.Point: if (i == 1) e = Quaternion.Euler(pit, 0, 0) * Vector3.forward * len; break;
                        case Pose.Dance: e = new Vector3(sg * .5f, .25f + Mathf.Sin(t * 9 + i * Mathf.PI) * .5f, .35f) * len; hint = new Vector3(sg, -.7f, 0); break;
                        case Pose.Sit: e = new Vector3(sg * .15f, -.45f, .72f) * len; hint = new Vector3(sg, -.4f, 0); break;
                    }
                    rest = Vector3.Lerp(rest, e, emoteW);
                }
                Limb("UpperArm" + s, "LowerArm" + s, "Hand" + s, sh + rest, hint, cq, Quaternion.identity); var hq = b["Hand" + s].now; if (i == 1) { if (Torch && lightW > .01f) { hq = Quaternion.Slerp(hq, AimTorch(Quaternion.Euler(pitch, 0, 0) * Vector3.forward, 0), lightW); Rot("Hand_R", hq); } Fist(hq); continue; } Rot("Fingers" + s, hq); Rot("Thumb" + s, hq);
            }
            if (colW > .01f && b.TryGetValue("Hips", out H))
            {   // topple the whole pose onto the back
                float e = Mathf.SmoothStep(0, 1, colW); var pivot = transform.position; var q = Quaternion.AngleAxis(-84 * e, transform.right); H.t.position = pivot + q * (H.t.position - pivot) + Vector3.up * (.14f * e); H.t.rotation = q * H.t.rotation;
            }
        }

        /// <summary>Tip of the snout, for things carried in the mouth.</summary>
        public void Snout(out Vector3 p, out Quaternion q) { var h = b["Head"]; q = transform.rotation * h.now; p = h.t.position + q * new Vector3(0, -.03f, .25f); }

        float tongueAt, yawS;
        /// <summary>Sprawling gait: diagonal feet move together, the spine bends sideways and the wave runs out through the tail.</summary>
        void Crawl(float run, float stride)
        {
            float t = Time.time + seed, wave = phase * Mathf.PI * 2, w = blend, amp = (11 + run * 5) * w, dt = Time.deltaTime; yawS = Mathf.Lerp(yawS, lookYaw, 1 - Mathf.Exp(-dt * 10)); float pit = Mathf.Clamp(pitch, -60, 45), breath = Mathf.Sin(t * 1.7f);
            float sit = lastEmote == Pose.Sit ? emoteW : 0, dance = lastEmote == Pose.Dance ? emoteW : 0, raise = lastEmote is Pose.Wave or Pose.Point ? emoteW : 0, push = dance * (.5f + .5f * Mathf.Sin(t * 8));
            float drop = cr * .085f + sit * .12f + push * .09f - run * .015f + breath * .003f, hy = -Mathf.Cos(wave) * amp, cy = Mathf.Cos(wave) * amp, bend = Mathf.Clamp(turn * .06f, -14, 14);
            var hips = Quaternion.Euler(-raise * 7 - (dance - push) * 5, hy - bend, Mathf.Sin(wave) * 2.5f * w); if (b.TryGetValue("Hips", out var H)) { Rot("Hips", hips); H.t.position = transform.TransformPoint(H.pos + Vector3.up * (-drop + Mathf.Abs(Mathf.Sin(wave)) * .012f * w)); }
            Rot("Spine", Quaternion.Euler(-raise * 7 - (dance - push) * 6, 0, 0)); var cq = Quaternion.Euler(breath * .8f - raise * 6 - (dance - push) * 6 + Mathf.Min(0, pit) * .12f, cy + bend, -Mathf.Sin(wave) * 2.5f * w); Rot("Chest", cq);
            Rot("Neck", Quaternion.Euler(pit * .45f - 6 + sit * 5, yawS * .5f + cy * .3f, 0)); float nod = dance * Mathf.Sin(t * 8) * 16, tilt = Mathf.PerlinNoise(t * .35f, 2) - .5f; var head = Quaternion.Euler(pit * .85f + nod + breath, yawS + tilt * 10 * (1 - w), tilt * 22 * (1 - w)); Rot("Head", head);
            Rot("Jaw", head * Quaternion.Euler((holding ? 9 : 0) + (talking ? 9 + Mathf.Sin(t * 17) * 7 : 0) + reachW * 24 + run * w * 5 + colW * 12, 0, 0));
            if (b.TryGetValue("Tongue", out var T)) { if (t > tongueAt + .75f) tongueAt = t + UnityEngine.Random.Range(1.2f, 4.5f); float u = Mathf.Clamp01((t - tongueAt) / .7f), ext = t > tongueAt && !holding ? Mathf.Sin(u * Mathf.PI) : 0; if (colW > .5f) ext = .8f; var tq = head * Quaternion.Euler(Mathf.Sin(t * 42) * 13 * ext * (1 - colW), 0, 0); Rot("Tongue", tq); T.t.position = T.t.parent.TransformPoint(T.local) + transform.rotation * head * Vector3.forward * (ext * .085f); }
            for (int i = 1; i <= 5; i++) { float lag = i * .75f; Rot("Tail" + i, Quaternion.Euler(run * w * (9 - i) - cr * 3 + (i < 3 ? drop * -60 : drop * 30), hy * .4f - Mathf.Cos(wave - lag) * amp * (.5f + i * .22f) + Mathf.Sin(t * 1.15f - lag) * (2 + i * 2.2f) * (1 - w * .6f) - bend * i * .8f + sit * i * 26, 0)); }
            for (int i = 0; i < 4; i++)
            {
                bool front = i < 2; float sg = (i & 1) == 0 ? -1 : 1; string s = sg < 0 ? "_L" : "_R", end = front ? "Hand" : "Foot", up = front ? "UpperArm" : "UpperLeg", lo = front ? "LowerArm" : "LowerLeg"; if (!b.TryGetValue(end + s, out var E)) continue;
                var off = FootPath(phase + (front == sg < 0 ? 0 : .5f), stride, .05f + .05f * run, Mathf.Lerp(.6f, .5f, run), Vector3.forward, out float sw) * w; Vector3 at = E.pos + off; var rot = Quaternion.Euler(sw * 38 * w, sg * 4, 0);
                if (front && sg > 0 && raise > .01f) { bool wv = lastEmote == Pose.Wave; at = Vector3.Lerp(at, E.pos + (wv ? new Vector3(.06f + Mathf.Sin(t * 9) * .07f, .3f, .1f) : new Vector3(-.08f, .22f, .2f)), raise); rot = Quaternion.Slerp(rot, Quaternion.Euler(wv ? -75 : -10, 0, wv ? Mathf.Sin(t * 9) * 25 : 0), raise); }
                Limb(up + s, lo + s, end + s, at, new Vector3(sg, .45f + drop * 4, front ? -.25f : .35f), front ? cq : hips, rot);
            }
            if (colW > .01f && H != null)
            {   // rolls onto its back
                float e = Mathf.SmoothStep(0, 1, colW); var pivot = transform.position; var q = Quaternion.AngleAxis(172 * e, transform.forward); H.t.position = pivot + q * (H.t.position - pivot) + Vector3.up * (.4f * e + .12f * Mathf.Sin(e * Mathf.PI)); H.t.rotation = q * H.t.rotation;
            }
        }

        void Quad(float sp, float run, float stride)
        {
            float t = Time.time + seed, wave = phase * Mathf.PI * 2, w = blend; Vector3 dir = Vector3.forward; stride *= .8f; float bob = Mathf.Sin(wave * 2) * (.02f + run * .07f) * w, arch = Mathf.Sin(wave * (run > .3f ? 1 : 2)) * (3 + run * 15) * w;
            var hips = Quaternion.Euler(arch, Mathf.Sin(wave) * 5 * w, 0); if (b.TryGetValue("Hips", out var H)) { Rot("Hips", hips); H.t.position = transform.TransformPoint(H.pos + Vector3.up * (bob - .05f - cr * .15f)); }
            var sq = Quaternion.Euler(-arch * .4f + Mathf.Sin(t * 2) * 1.5f, 0, 0); var cq = Quaternion.Euler(-arch * .8f, -Mathf.Sin(wave) * 5 * w, 0); Rot("Spine", sq); Rot("Chest", cq);
            float j = (Mathf.PerlinNoise(t * 5, 1) - .5f) * 16; Rot("Neck", Quaternion.Euler(-6 + run * 8, j * .6f, 0)); Rot("Head", Quaternion.Euler(run * 6 + Mathf.Sin(t * 1.1f) * 5, j, j * .8f)); if (b.ContainsKey("Jaw")) Rot("Jaw", Quaternion.Euler(6 + reachW * 26 + Mathf.Max(0, Mathf.Sin(t * 4)) * 6, 0, 0));
            for (int i = 0; i < 4; i++)
            {
                bool front = i < 2; string s = (i & 1) == 0 ? "_L" : "_R"; string end = front ? "Hand" : "Foot", up = front ? "UpperArm" : "UpperLeg", lo = front ? "LowerArm" : "LowerLeg"; if (!b.TryGetValue(end + s, out var E)) continue;
                float walkPh = (front ? 0 : .5f) + (i & 1) * .5f, runPh = (front ? .05f : .55f) + (i & 1) * .12f; var off = FootPath(phase + Mathf.Lerp(walkPh, runPh, run), stride * (1 + run * .3f), .1f + .14f * run, Mathf.Lerp(.62f, .4f, run), dir, out float sw) * w;
                Limb(up + s, lo + s, end + s, E.pos + off, front ? new Vector3(0, 0, -1) : new Vector3(0, 0, 1), front ? cq : hips, Quaternion.Euler(sw * 35 * w, 0, 0));
            }
        }
    }
}
