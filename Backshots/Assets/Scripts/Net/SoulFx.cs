using UnityEngine;
using UnityEngine.Rendering;

namespace Backrooms
{
    /// <summary>Look of a lost soul: a pale, breathing light with mist. The same for everyone, so nobody can tell whose it is.</summary>
    public class SoulFx : MonoBehaviour
    {
        public const float Hover = .45f; static readonly Color Tone = new(.45f, .82f, 1f);
        Material mat; Light glow; Transform core; float size, seed; bool loose;

        /// <summary>Loose souls float above their parent; the others stay where they are put.</summary>
        public static SoulFx Make(Transform parent, float size, bool loose) { var g = new GameObject("soul"); g.transform.SetParent(parent, false); var s = g.AddComponent<SoulFx>(); s.size = size; s.loose = loose; s.Build(); return s; }

        void Build()
        {
            seed = Random.value * 20; var b = GameObject.CreatePrimitive(PrimitiveType.Sphere); var col = b.GetComponent<Collider>(); col.enabled = false; Destroy(col); core = b.transform; core.SetParent(transform, false);
            var r = b.GetComponent<Renderer>(); r.shadowCastingMode = ShadowCastingMode.Off; mat = new Material(GameAssets.Mat("EmissiveWhite")); mat.SetColor("_EmissionColor", new Color(1.1f, 2.7f, 3.8f)); r.sharedMaterial = mat;
            var l = new GameObject("glow"); l.transform.SetParent(transform, false); glow = l.AddComponent<Light>(); glow.type = LightType.Point; glow.color = Tone; glow.range = 6 * size; glow.shadows = LightShadows.None;
            var m = new GameObject("mist"); m.transform.SetParent(transform, false); var ps = m.AddComponent<ParticleSystem>(); var main = ps.main; main.startLifetime = 1.3f; main.startSpeed = .05f; main.startSize = new ParticleSystem.MinMaxCurve(.12f * size, .26f * size); main.startColor = new Color(Tone.r, Tone.g, Tone.b, .5f); main.maxParticles = 30; main.gravityModifier = -.02f; main.simulationSpace = loose ? ParticleSystemSimulationSpace.World : ParticleSystemSimulationSpace.Local;
            var e = ps.emission; e.rateOverTime = 14; var sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Sphere; sh.radius = .07f * size; var c = ps.colorOverLifetime; c.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .3f), new GradientAlphaKey(0, 1) }); c.color = gr;
            m.GetComponent<ParticleSystemRenderer>().sharedMaterial = GameAssets.I.puff; LateUpdate();
        }

        void LateUpdate()
        {
            float t = Time.time + seed, breath = .85f + .15f * Mathf.Sin(t * 2.1f); core.localScale = Vector3.one * (.13f * size * breath); glow.intensity = 1.9f * size * size * breath;
            if (loose && transform.parent) transform.SetPositionAndRotation(transform.parent.position + Vector3.up * (Hover + Mathf.Sin(t * 1.4f) * .06f), Quaternion.identity);
        }
        void OnDestroy() { if (mat) Destroy(mat); }
    }
}
