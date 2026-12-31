using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Backrooms
{
    /// <summary>
    /// Local view of one interactable. The server owns the truth as one bit per id (GameDirector.Used);
    /// this component only shows it and offers the prompt.
    /// </summary>
    public partial class Interactable : MonoBehaviour
    {
        public int id; public Kind kind; public InteractDef def; public bool used;
        public Vector3 Focus => transform.position + focusOffset;
        Vector3 focusOffset; LevelInstance level; GameObject vis; AudioSource loop; Collider block; Material inst; Light glow; ParticleSystem steam; float anim;

        static readonly string[] pick = { "AlmondWater", "Battery", "Medkit", "Glowstick", "Fuse" };
        public bool IsPickup => kind <= Kind.Fuse;

        public void Init(int i, InteractDef d, LevelInstance L)
        {
            id = i; kind = d.kind; def = d; level = L; transform.SetPositionAndRotation(d.pos, Quaternion.Euler(0, d.yaw, 0));
            switch (kind)
            {
                case Kind.Almond: case Kind.Battery: case Kind.Medkit: case Kind.Glowstick: case Kind.Fuse:
                    Vis(pick[(int)kind]); focusOffset = Vector3.up * .12f;
                    if (kind is Kind.Glowstick or Kind.Fuse) vis.transform.localPosition = Vector3.up * .025f;
                    NoCol(); break;
                case Kind.FuseBox: Vis("FuseBox"); NoCol(); loop = Sfx.Loop("breaker_hum", transform, .55f, 17); Lamps(false); break;
                case Kind.NoClip: BuildNoClip(); focusOffset = Vector3.up * 1.4f; break;
                case Kind.Crate: Vis("Crate"); focusOffset = Vector3.up * .8f; break;
                case Kind.Generator: Vis("Generator"); focusOffset = Vector3.up * .7f; loop = Sfx.Loop("generator_loop", transform, 0, 34); break;
                case Kind.Keypad: Vis("Keypad"); NoCol(); Glow(new Color(1, .25f, .2f), .5f, 2); break;
                case Kind.Elevator: Vis("ElevatorDoor"); NoCol(); block = Block(new Vector3(0, 1.3f, 0), new Vector3(2.6f, 2.6f, .2f)); focusOffset = Vector3.up * 1.3f; break;
                case Kind.Valve: Vis("Valve"); NoCol(); loop = Sfx.Loop("steam_loop", transform, .35f, 14); Glow(new Color(1, .3f, .15f), .7f, 3); break;
                case Kind.ExitDoor: Vis("HotelDoor"); NoCol(); block = Block(new Vector3(0, 1.1f, .05f), new Vector3(1.2f, 2.2f, .15f)); focusOffset = Vector3.up * 1.1f; break;
                default: InitDeep(); break;
                case Kind.LockedDoor: Vis(L.data.index >= 5 ? "HotelDoor" : "SteelDoor"); NoCol(); focusOffset = Vector3.up * 1.1f; break;
                case Kind.StartDoor: Vis("HotelDoor"); NoCol(); focusOffset = Vector3.up * 1.1f; Glow(new Color(1, .85f, .5f), .6f, 3).transform.localPosition = new Vector3(0, 2.2f, .5f); break;
                case Kind.Digit: BuildDigit(); break;
                case Kind.SteamJet: BuildSteam(); break;
                case Kind.Altar: BuildAltar(); break;
                case Kind.Note:
                    var q = GameObject.CreatePrimitive(PrimitiveType.Quad); Destroy(q.GetComponent<Collider>()); q.transform.SetParent(transform, false);
                    q.transform.localPosition = Vector3.up * .006f; q.transform.localRotation = Quaternion.Euler(90, 0, 0); q.transform.localScale = new Vector3(.21f, .297f, 1); q.GetComponent<Renderer>().sharedMaterial = GameAssets.Mat("Paper"); vis = q; break;
            }
        }

        void Vis(string n) { var p = GameAssets.Prop(n); if (p) vis = Instantiate(p, transform); else { vis = GameObject.CreatePrimitive(PrimitiveType.Cube); vis.transform.SetParent(transform, false); vis.transform.localScale = Vector3.one * .2f; } }
        void NoCol() { foreach (var c in GetComponentsInChildren<Collider>()) c.enabled = false; }
        Collider Block(Vector3 c, Vector3 s) { var b = gameObject.AddComponent<BoxCollider>(); b.center = c; b.size = s; return b; }
        Light Glow(Color c, float i, float r) { var g = new GameObject("glow"); g.transform.SetParent(transform, false); g.transform.localPosition = Vector3.forward * .3f; glow = g.AddComponent<Light>(); glow.type = LightType.Point; glow.color = c; glow.intensity = i; glow.range = r; glow.shadows = LightShadows.None; return glow; }
        Transform Part(string n) { if (vis) foreach (var t in vis.GetComponentsInChildren<Transform>()) if (t.name == n || t.name.StartsWith(n + ".") || t.name.EndsWith("_" + n)) return t; return null; }

        void Lamps(bool on)
        {
            if (glow == null) Glow(Color.red, .8f, 3.5f);
            glow.color = on ? new Color(.2f, 1, .3f) : new Color(1, .15f, .1f); glow.transform.localPosition = new Vector3(0, .3f, .35f);
        }

        void BuildNoClip()
        {
            float w = level.data.C, h = level.data.ceiling;
            var bag = new MeshBag(9999); float T = level.data.wallT * .5f;
            bag.World("NoClip", new Vector3(-w / 2, 0, T), Vector3.right * w, Vector3.up * h, Vector3.forward, 2);
            bag.World("NoClip", new Vector3(-w / 2, 0, -T), Vector3.right * w, Vector3.up * h, Vector3.back, 2);
            bag.Emit(transform, GameAssets.Mat); foreach (var r in GetComponentsInChildren<MeshRenderer>()) { inst = r.material; inst.SetFloat("_Glitch", .07f); }
            block = Block(new Vector3(0, h / 2, 0), new Vector3(w, h, T * 2)); loop = Sfx.Loop("noclip_hum", transform, .12f, 12); loop.transform.localPosition = Vector3.up * 1.4f;
            Glow(new Color(.55f, .85f, 1f), 0, 7).transform.localPosition = new Vector3(0, 1.5f, .8f);
        }

        void BuildDigit()
        {
            int pos = def.arg / 10, n = def.arg % 10; var bag = new MeshBag(9999); var ink = (Color32)new Color(.62f, .1f, .06f, .95f);
            bag.Quad("Decal_Digits", new Vector3(-.4f, -.5f, .006f), Vector3.right * .8f, Vector3.up, Vector3.forward, new Vector2((n % 5 + 1) / 5f, n < 5 ? .5f : 0), new Vector2(-.2f, .5f), ink);
            for (int i = 0; i <= pos; i++) bag.Quad("PaintMark", new Vector3(-.045f * (pos + 1) + i * .11f, .56f, .008f), Vector3.right * .035f, Vector3.up * .22f, Vector3.forward, Vector2.zero, Vector2.one);
            bag.Emit(transform, GameAssets.Mat);
        }

        /// <summary>Bring-back button: a steel plate with a niche for the souls and a big button below.</summary>
        void BuildAltar()
        {
            Transform Part(PrimitiveType t, string mat, Vector3 p, Vector3 s, bool round = false)
            {
                var g = GameObject.CreatePrimitive(t); g.GetComponent<Collider>().enabled = false; g.transform.SetParent(transform, false); g.transform.localPosition = p; g.transform.localScale = s; if (round) g.transform.localRotation = Quaternion.Euler(90, 0, 0); g.GetComponent<Renderer>().sharedMaterial = GameAssets.Mat(mat); return g.transform;
            }
            Part(PrimitiveType.Cube, "DarkMetal", new Vector3(0, 0, .04f), new Vector3(.62f, .95f, .08f)); Part(PrimitiveType.Cube, "PaintBlack", new Vector3(0, .19f, .082f), new Vector3(.4f, .42f, .01f));
            foreach (float s in new[] { -1f, 1f }) Part(PrimitiveType.Cube, "PipeMetal", new Vector3(s * .22f, .19f, .15f), new Vector3(.04f, .46f, .16f)); foreach (float y in new[] { -.04f, .42f }) Part(PrimitiveType.Cube, "PipeMetal", new Vector3(0, y, .15f), new Vector3(.48f, .04f, .16f));
            Part(PrimitiveType.Cylinder, "PaintYellow", new Vector3(0, -.26f, .09f), new Vector3(.24f, .02f, .24f), true); button = Part(PrimitiveType.Cylinder, "EmissiveRed", new Vector3(0, -.26f, ButtonOut), new Vector3(.16f, .025f, .16f), true); inst = button.GetComponent<Renderer>().material;
            Glow(Color.red, .8f, 3.5f).transform.localPosition = new Vector3(0, -.1f, .5f); loop = Sfx.Loop("noclip_hum", transform, .3f, 16); vis = SoulFx.Make(transform, 1, false).gameObject; vis.transform.localPosition = new Vector3(0, .18f, .16f); Souls(0);
        }
        const float ButtonOut = .125f; Transform button; int souls; float press;
        void Souls(int n)
        {
            if (n < souls) press = 1; souls = n; vis.SetActive(n > 0); inst.SetColor("_EmissionColor", n > 0 ? new Color(.3f, 3.4f, .8f) : new Color(3.2f, .16f, .1f)); glow.color = n > 0 ? new Color(.35f, 1, .6f) : new Color(1, .2f, .15f); loop.volume = n > 0 ? .8f : .3f;
        }

        void BuildSteam()
        {
            var g = new GameObject("steam"); g.transform.SetParent(transform, false); steam = g.AddComponent<ParticleSystem>(); var m = steam.main; m.startLifetime = new ParticleSystem.MinMaxCurve(.5f, .95f); m.startSpeed = new ParticleSystem.MinMaxCurve(3, 5); m.startSize = new ParticleSystem.MinMaxCurve(.25f, .5f); m.startColor = new Color(1, 1, 1, .5f); m.maxParticles = 160; m.simulationSpace = ParticleSystemSimulationSpace.World; m.startRotation = new ParticleSystem.MinMaxCurve(0, 6.28f);
            var e = steam.emission; e.rateOverTime = 95; var s = steam.shape; s.shapeType = ParticleSystemShapeType.Cone; s.angle = 13; s.radius = .04f;
            var z = steam.sizeOverLifetime; z.enabled = true; z.size = new ParticleSystem.MinMaxCurve(1, AnimationCurve.Linear(0, .35f, 1, 2.4f)); var c = steam.colorOverLifetime; c.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(.8f, 0), new GradientAlphaKey(.5f, .4f), new GradientAlphaKey(0, 1) }); c.color = gr;
            g.GetComponent<ParticleSystemRenderer>().sharedMaterial = GameAssets.I.puff; loop = Sfx.Loop("steam_loop", transform, .8f, 13);
        }

        /// <summary>Steam bursts run on a shared clock so all peers agree when a jet is hot.</summary>
        public bool JetActive { get { var d = GameDirector.I; if (kind != Kind.SteamJet || !d || d.UsedCount(Kind.Valve, def.arg) > 0) return false; return (d.ServerTime + id * 1.37) % 6.2 < 3.1; } }
        public bool InJet(Vector3 p) { var l = transform.InverseTransformPoint(p); return l.z > -.3f && l.z < 2.4f && Mathf.Abs(l.x) < .7f; }

        public void Apply(bool on, bool instant)
        {
            if (kind is Kind.ExitDoor or Kind.BoilerDoor or Kind.Elevator or Kind.Trap) return;   // these follow the objective step
            if (used == on && !instant) return; bool changed = used != on; used = on;
            if (IsPickup) { if (vis) vis.SetActive(!on); return; }
            anim = instant ? 1 : 0;
            switch (kind)
            {
                case Kind.FuseBox: Lamps(on); if (on && !instant) { Sfx.Play("fuse_insert", Focus, 1, 26); Sfx.Play("breaker_on", Focus, .9f, 26); } if (loop) loop.volume = on ? .9f : .55f; break;
                case Kind.Crate: if (on && !instant) Sfx.Play("crate_open", Focus, .9f, 16); break;
                case Kind.Generator: if (on && !instant) { Sfx.Play("generator_start", Focus, 1, 40); StartCoroutine(Later(3.2f, () => loop.volume = .8f)); } else if (loop) loop.volume = on ? .8f : 0; if (on) Glow(new Color(.3f, 1, .4f), .8f, 3).transform.localPosition = new Vector3(0, 1, 1); break;
                case Kind.Valve: if (on && !instant) Sfx.Play("valve_turn", Focus, 1, 24); if (loop) loop.volume = on ? 0 : .35f; glow.color = on ? new Color(.3f, 1, .4f) : new Color(1, .3f, .15f); break;
            }
            ApplyDeep(on, instant, changed); if (!on && !instant && kind == Kind.Furnace) Animate(0);
            if (instant && changed || instant) Animate(on ? 1 : 0);
        }

        IEnumerator Later(float t, System.Action a) { yield return new WaitForSeconds(t); a(); }

        /// <summary>Opens the way out: thin wall, elevator or exit door.</summary>
        public void SetExit(int step, bool instant)
        {
            if (kind == Kind.NoClip) { bool on = step > 0; block.enabled = !on; foreach (var r in GetComponentsInChildren<MeshRenderer>()) r.material.SetFloat("_Glitch", on ? 1 : .07f); loop.volume = on ? 1 : .12f; loop.maxDistance = on ? 48 : 12; glow.intensity = on ? 2.4f : 0; if (on && !instant) Sfx.Play2D("noclip_whoosh", .5f); }
            else if (kind == Kind.Elevator) { if (step == 1 && !instant) StartCoroutine(Later(.2f, () => { if (!loop) loop = Sfx.Loop("elevator_loop", transform, .9f, 30); })); if (step >= 2) { if (loop) loop.volume = 0; if (!instant) { Sfx.Play("elevator_ding", Focus, 1, 45); Sfx.Play("door_open", Focus, 1, 30); } used = true; anim = instant ? 1 : 0; block.enabled = false; if (instant) Animate(1); } else { used = false; block.enabled = true; Animate(0); } }
            else if (kind == Kind.ExitDoor) { used = step >= GameDirector.Need(level.data.index); block.enabled = !used; anim = instant ? 1 : 0; if (used && !instant) Sfx.Play("door_open", Focus, 1, 34); Animate(instant && used ? 1 : 0); }
            else if (kind >= Kind.Breaker) ExitDeep(step, instant);
            else if (kind == Kind.Keypad && glow) glow.color = step > 0 ? new Color(.3f, 1, .4f) : new Color(1, .25f, .2f);
        }

        void Animate(float t)
        {
            float e = Mathf.SmoothStep(0, 1, t); if (kind >= Kind.Breaker) { AnimateDeep(e); return; }
            switch (kind)
            {
                case Kind.FuseBox: { var l = Part("Lever"); if (l) l.localRotation = Rest(l) * Quaternion.Euler(e * -100, 0, 0); break; }
                case Kind.Crate: { var l = Part("Lid"); if (l) { l.localPosition = RestP(l) + new Vector3(.55f, -.25f, 0) * e; l.localRotation = Rest(l) * Quaternion.Euler(0, 0, -62 * e); } break; }
                case Kind.Valve: { var w = Part("Wheel"); if (w) w.rotation = Quaternion.AngleAxis(e * 720, transform.forward) * transform.rotation * RestR(w); break; }
                case Kind.Elevator: { var l = Part("DoorL"); var r = Part("DoorR"); if (l) l.position = transform.TransformPoint(RestW(l) + Vector3.right * Mathf.Sign(RestB(l)) * 1.22f * e); if (r) r.position = transform.TransformPoint(RestW(r) + Vector3.right * Mathf.Sign(RestB(r)) * 1.22f * e); break; }
                case Kind.ExitDoor: { var l = Part("Leaf"); if (l) l.rotation = Quaternion.AngleAxis(-105 * e, Vector3.up) * transform.rotation * RestR(l); break; }
            }
        }
        readonly Dictionary<Transform, (Vector3 lp, Quaternion lr, Vector3 wp, Quaternion wr, float bx)> rest = new();
        (Vector3 lp, Quaternion lr, Vector3 wp, Quaternion wr, float bx) R(Transform t)
        {
            if (!rest.TryGetValue(t, out var r)) { var rd = t.GetComponentInChildren<Renderer>(); rest[t] = r = (t.localPosition, t.localRotation, transform.InverseTransformPoint(t.position), Quaternion.Inverse(transform.rotation) * t.rotation, rd ? transform.InverseTransformPoint(rd.bounds.center).x : 0); }
            return r;
        }
        Quaternion Rest(Transform t) => R(t).lr; Vector3 RestP(Transform t) => R(t).lp; Vector3 RestW(Transform t) => R(t).wp; Quaternion RestR(Transform t) => R(t).wr; float RestB(Transform t) => R(t).bx;

        void Update()
        {
            if (anim < 1 && used) { anim = Mathf.Min(1, anim + Time.deltaTime / (kind == Kind.Elevator ? 2.6f : kind == Kind.Valve ? 1.9f : .7f)); Animate(anim); }
            if (kind >= Kind.Breaker) UpdateDeep();
            if (steam) { bool on = JetActive; var e = steam.emission; e.enabled = on; loop.volume = Mathf.MoveTowards(loop.volume, on ? .85f : 0, Time.deltaTime * 4); }
            if (kind == Kind.Altar) { int n = GameDirector.I ? GameDirector.I.SoulsIn.Value : 0; if (n != souls) Souls(n); press = Mathf.MoveTowards(press, 0, Time.deltaTime * 1.5f); button.localPosition = new Vector3(0, -.26f, ButtonOut - .02f * Mathf.Sin(press * Mathf.PI)); }
            if (kind == Kind.NoClip && glow.intensity > .1f) glow.intensity = 1.8f + Mathf.PerlinNoise(Time.time * 9, 0) * 1.5f;
        }

        // ------------------------------------------------------------------ prompts
        /// <summary>Text and hold time for the local player; null hides the prompt.</summary>
        public string Prompt(PlayerAvatar me, out float hold)
        {
            hold = 0; var d = GameDirector.I; if (!d) return null;
            switch (kind)
            {
                case Kind.Almond: case Kind.Battery: case Kind.Medkit: case Kind.Glowstick: case Kind.Fuse:
                    if (used) return null; return me.HasSpace ? Items.Name((ItemType)((int)kind + 1)) : Loc.T("Inventar voll", "Inventory full");
                case Kind.FuseBox: if (used) return null; hold = 1.4f; if (me.HasItem(ItemType.Fuse)) return Loc.T("Sicherung einsetzen", "Insert fuse"); hold = 0; return Loc.T("Sicherung fehlt", "Needs a fuse");
                case Kind.Crate: if (used) return null; hold = 1f; return Loc.T("Kiste öffnen", "Open crate");
                case Kind.Generator: if (used) return null; hold = 4f; return Loc.T("Generator starten (laut!)", "Start generator (loud!)");
                case Kind.Keypad: if (d.Step > 0) return null; return d.UsedCount(Kind.Generator) == 0 ? Loc.T("Kein Strom", "No power") : Loc.T("Code eingeben", "Enter code");
                case Kind.Valve: if (used) return null; hold = 3f; return Loc.T("Ventil zudrehen (laut!)", "Close valve (loud!)");
                case Kind.LockedDoor: return Loc.T("Verschlossen", "Locked");
                case Kind.ExitDoor: return used ? null : level.data.index switch { 4 => Loc.T("Magnetschloss unter Strom", "Magnetic lock is live"), 5 => Loc.T("Drehschluss erst, wenn das Material weg ist.", "Nobody leaves before the footage is gone."), 6 => Loc.T("Kalt und verriegelt. Die Kessel sind aus.", "Cold and bolted. The boilers are out."), _ => Loc.T("Hydraulik unter Druck", "Hydraulics under pressure") };
                case Kind.StartDoor: return me.IsHost ? Loc.T("Expedition starten", "Start expedition") : Loc.T("Der Host öffnet die Tür", "The host opens this door");
                case Kind.Note: return Loc.T("Lesen", "Read");
                case Kind.Altar:
                    if (me.HasItem(ItemType.Soul)) { hold = .8f; return Loc.T("Seele einlegen", "Put the soul in"); }
                    if (d.SoulsIn.Value > 0) { hold = 1.5f; return Loc.T("Hol sie zurück!", "Bring them back!"); }
                    return Loc.T("Rückholknopf: Seele fehlt", "Bring-back button: needs a soul");
            }
            return PromptDeep(d, out hold);
        }
    }
}
