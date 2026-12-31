using System.Collections.Generic;
using UnityEngine;

namespace Backrooms
{
    /// <summary>Interactables of Level 3 (main switches, high-voltage traps), Level 4 (film reels) and Level 5 (room keys, fires, furnaces, boiler door).</summary>
    public partial class Interactable
    {
        public const float TrapCharge = 1.3f, TrapPause = 12, TrapRadius = 3.1f, FireBurn = 45, FirePause = 20, FireSafe = 4.6f;
        static readonly List<Interactable> fires = new(); ParticleSystem flame; float readyAt, zapAt = -1, zapT; LineRenderer[] bolts; GameObject boltRoot;
        /// <summary>Middle of the plate that belongs to this lever.</summary>
        public Vector3 TrapCentre => level.data.Center(def.arg / 100, def.arg % 100);
        /// <summary>True inside the light of a burning fireplace, where the Beast does not follow.</summary>
        public static bool NearFire(Vector3 p, float range) { foreach (var f in fires) if (f && f.used) { var d = f.transform.position + f.transform.forward * .6f - p; d.y = 0; if (d.sqrMagnitude < range * range && !f.level.data.Blocked(p.x, p.z, f.transform.position.x + f.transform.forward.x * .6f, f.transform.position.z + f.transform.forward.z * .6f)) return true; } return false; }
        void OnDestroy() => fires.Remove(this);

        void InitDeep()
        {
            switch (kind)
            {
                case Kind.Breaker: Vis("Cabinet"); Focal(1.35f, .3f); loop = Sfx.Loop("breaker_hum", transform, .3f, 13); Glow(new Color(1, .15f, .1f), .9f, 3.5f).transform.localPosition = new Vector3(0, 1.75f, .6f); break;
                case Kind.Trap: Vis("TrapLever"); NoCol(); Focal(0, .15f); Glow(new Color(1, .15f, .1f), .5f, 2.6f).transform.localPosition = new Vector3(0, .1f, .45f); break;
                case Kind.Key: Vis("HotelKey"); NoCol(); vis.transform.localScale = Vector3.one * 1.25f; Glow(new Color(1, .7f, .3f), .35f, 1.3f).transform.localPosition = Vector3.up * .25f; break;
                case Kind.Reel: Vis("FilmReel"); NoCol(); Glow(new Color(1, .3f, .2f), .5f, 1.6f).transform.localPosition = Vector3.up * .3f; break;
                case Kind.Furnace: Vis("Furnace"); Focal(.85f, .8f); loop = Sfx.Loop("fire_loop", transform, 0, 20); Glow(new Color(1, .42f, .1f), 0, 9).transform.localPosition = new Vector3(0, .9f, 1.3f); break;
                case Kind.Fireplace: Vis("Fireplace"); Focal(.45f, .35f); loop = Sfx.Loop("fire_loop", transform, 0, 17); Glow(new Color(1, .48f, .16f), 0, 10).transform.localPosition = new Vector3(0, .85f, .75f); fires.Add(this); Flames(); break;
                case Kind.BoilerDoor: Vis("SteelDoor"); vis.transform.localScale = new Vector3(1.14f, 1.02f, 1.4f); NoCol(); block = Block(new Vector3(0, 1.12f, 0), new Vector3(1.3f, 2.25f, .16f)); focusOffset = Vector3.up * 1.1f; break;
            }
        }
        void Focal(float up, float fwd) => focusOffset = Vector3.up * up + transform.forward * fwd;
        /// <summary>The boiler door must not cut the navigation mesh, it opens later.</summary>
        public void NavPass(bool open) { if (kind == Kind.BoilerDoor) block.enabled = !open && !used; }

        void Flames()
        {
            var g = new GameObject("flames"); g.transform.SetParent(transform, false); g.transform.localPosition = new Vector3(0, .3f, .2f); flame = g.AddComponent<ParticleSystem>(); var m = flame.main; m.startLifetime = new ParticleSystem.MinMaxCurve(.35f, .8f); m.startSpeed = new ParticleSystem.MinMaxCurve(.5f, 1.1f); m.startSize = new ParticleSystem.MinMaxCurve(.1f, .27f); m.startRotation = new ParticleSystem.MinMaxCurve(0, 6.28f); m.maxParticles = 90; m.simulationSpace = ParticleSystemSimulationSpace.Local;
            var e = flame.emission; e.rateOverTime = 85; e.enabled = false; var s = flame.shape; s.shapeType = ParticleSystemShapeType.Box; s.scale = new Vector3(.6f, .16f, .05f); s.rotation = new Vector3(-90, 0, 0); var z = flame.sizeOverLifetime; z.enabled = true; z.size = new ParticleSystem.MinMaxCurve(1, AnimationCurve.Linear(0, 1, 1, .15f));
            var c = flame.colorOverLifetime; c.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(new Color(1, .5f, .13f), 0), new GradientColorKey(new Color(1, .24f, .03f), .45f), new GradientColorKey(new Color(.6f, .08f, .01f), 1) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(.9f, .15f), new GradientAlphaKey(0, 1) }); c.color = gr; g.GetComponent<ParticleSystemRenderer>().sharedMaterial = GameAssets.Mat("Fire");
        }

        void ApplyDeep(bool on, bool instant, bool changed)
        {
            switch (kind)
            {
                case Kind.Key: case Kind.Reel: if (vis) vis.SetActive(!on); glow.enabled = !on; break;
                case Kind.Breaker: glow.color = on ? new Color(.2f, 1, .35f) : new Color(1, .15f, .1f); loop.volume = on ? .8f : .3f; if (on && !instant) Sfx.Play("breaker_on", Focus, 1, 34); break;
                case Kind.Furnace: loop.volume = on ? .8f : 0; if (on && !instant) Sfx.Play("fire_ignite", Focus, 1, 32); break;
                case Kind.Fireplace: { var e = flame.emission; e.enabled = on; loop.volume = on ? .75f : 0; if (on && !instant) Sfx.Play("fire_ignite", Focus, .8f, 20); if (!on && changed) readyAt = Time.time + FirePause; break; }
            }
        }

        void ExitDeep(int step, bool instant)
        {
            if (kind == Kind.BoilerDoor) { bool was = used; used = step >= 1; block.enabled = !used; if (was == used && !instant) return; anim = instant ? 1 : 0; if (used && !instant) Sfx.Play("door_open", Focus, 1, 40); Animate(instant && used ? 1 : 0); }
            if (kind == Kind.Trap) glow.color = step >= 1 ? new Color(.35f, .65f, 1) : new Color(1, .15f, .1f);
        }

        void AnimateDeep(float e)
        {
            if (kind == Kind.BoilerDoor) { var l = Part("Leaf") ?? Part("Door"); if (l) l.rotation = Quaternion.AngleAxis(-100 * e, Vector3.up) * transform.rotation * RestR(l); else if (vis) vis.transform.localPosition = Vector3.down * 2.3f * e; }
            if (kind == Kind.Trap) { var l = Part("Lever"); if (l) l.rotation = transform.rotation * Quaternion.Euler(-104 * e, 0, 0) * RestR(l); }
            if (kind == Kind.Furnace) { var l = Part("Door"); if (l) l.rotation = Quaternion.AngleAxis(75 * e, Vector3.up) * transform.rotation * RestR(l); }
        }

        /// <summary>Somebody pulled this lever: the coil charges and discharges on every machine, the server decides who gets hit.</summary>
        public void Fire() { readyAt = Time.time + TrapPause; zapAt = Time.time + TrapCharge; zapT = 0; Sfx.Play("trap_charge", Focus, 1, 34); Sfx.Play("trap_charge", TrapCentre + Vector3.up * 2.8f, 1, 34, 0); }

        void UpdateDeep()
        {
            float t = Time.time;
            if (kind is Kind.Fireplace or Kind.Furnace) { float to = used ? (kind == Kind.Furnace ? 3.2f : 2.6f) * (Prefs.Flashing ? .8f + .4f * Mathf.PerlinNoise(t * 7, id) : 1) : 0; glow.intensity = Mathf.MoveTowards(glow.intensity, to, Time.deltaTime * 6); }
            if (kind != Kind.Trap) return;
            float left = readyAt - t; if (GameDirector.I && GameDirector.I.Step >= 1) glow.intensity = left > 0 ? .12f : .8f; Animate(left > TrapPause - .25f ? (TrapPause - left) / .25f : left > 0 ? Mathf.Clamp01(left / 1.5f) : 0);
            if (zapAt > 0 && t >= zapAt) { zapAt = -1; zapT = .75f; Sfx.Play("zap", TrapCentre + Vector3.up * 1.4f, 1, 60); Bolts(true); }
            if (zapT > 0) { zapT -= Time.deltaTime; if (zapT <= 0) Bolts(false); else Jag(); }
        }

        Light flash; float nextJag;
        void Bolts(bool on)
        {
            if (!boltRoot)
            {
                boltRoot = new GameObject("bolts"); boltRoot.transform.SetParent(transform, false); bolts = new LineRenderer[6]; for (int i = 0; i < bolts.Length; i++) { var g = new GameObject("bolt"); g.transform.SetParent(boltRoot.transform, false); var l = bolts[i] = g.AddComponent<LineRenderer>(); l.useWorldSpace = true; l.positionCount = 10; l.startWidth = i < 2 ? .06f : .03f; l.endWidth = .015f; l.sharedMaterial = GameAssets.Mat("Arc"); l.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; }
                var f = new GameObject("flash"); f.transform.SetParent(boltRoot.transform, false); f.transform.position = TrapCentre + Vector3.up * 1.7f; flash = f.AddComponent<Light>(); flash.type = LightType.Point; flash.color = new Color(.6f, .8f, 1); flash.range = 15; flash.shadows = LightShadows.None;
            }
            boltRoot.SetActive(on); nextJag = 0;
        }
        void Jag()
        {
            flash.intensity = Prefs.Flashing ? Random.Range(6f, 22f) * Mathf.Clamp01(zapT * 2) : 7 * Mathf.Clamp01(zapT * 2); if (Time.time < nextJag) return; nextJag = Time.time + (Prefs.Flashing ? .045f : .4f); var c = TrapCentre; var top = c + Vector3.up * (level.data.ceil[def.arg / 100, def.arg % 100] - .95f);
            foreach (var l in bolts) { var r = Random.insideUnitCircle * 1.35f; var end = c + new Vector3(r.x, .03f, r.y); int n = l.positionCount; for (int i = 0; i < n; i++) { float k = i / (n - 1f); l.SetPosition(i, Vector3.Lerp(top, end, k) + (i is 0 || i == n - 1 ? Vector3.zero : Random.insideUnitSphere * .2f)); } }
        }

        string PromptDeep(GameDirector d, out float hold)
        {
            hold = 0; switch (kind)
            {
                case Kind.Breaker: if (used) return null; hold = 2.5f; return Loc.T("Hauptschalter umlegen (laut!)", "Throw the main switch (loud!)");
                case Kind.Trap: if (d.Step < 1) return Loc.T("Kein Strom. Erst die Hauptschalter.", "No power. Main switches first."); if (d.Step >= GameDirector.Need(4)) return null; return Time.time < readyAt ? Loc.T($"Lädt … {Mathf.CeilToInt(readyAt - Time.time)} s", $"Recharging … {Mathf.CeilToInt(readyAt - Time.time)} s") : Loc.T("Hochspannung auslösen (laut!)", "Fire high voltage (loud!)");
                case Kind.Key: return used ? null : Loc.T("Zimmerschlüssel nehmen", "Take room key");
                case Kind.Reel: return used ? null : Loc.T("Filmrolle klauen", "Steal the film reel");
                case Kind.Furnace: if (used) return null; hold = 4; return Loc.T("Kessel anheizen", "Stoke the furnace");
                case Kind.Fireplace: if (used) return null; if (Time.time < readyAt) return Loc.T("Nur noch Glut …", "Only embers …"); hold = 1.6f; return Loc.T("Feuer machen", "Light the fire");
                case Kind.BoilerDoor: return used ? null : Loc.T($"Heizungskeller. Vier Schlösser, {d.UsedCount(Kind.Key)} offen.", $"Boiler room. Four locks, {d.UsedCount(Kind.Key)} open.");
            }
            return null;
        }
    }
}
