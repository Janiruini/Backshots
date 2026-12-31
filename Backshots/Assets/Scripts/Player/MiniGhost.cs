using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Backrooms
{
    /// <summary>
    /// A tiny see-through copy of a dead player that floats in view while they speak from the spectator room.
    /// Seen by the player they talk to and by everyone who watches that player.
    /// </summary>
    [DefaultExecutionOrder(80)] public class MiniGhost : MonoBehaviour
    {
        const float Scale = .11f;
        public static readonly List<MiniGhost> All = new(); public PlayerAvatar who; public Vector3 NameAt => transform.position + Vector3.up * ((who && who.IsLizard ? .85f : 2.05f) * Scale);
        
#if UNITY_EDITOR
        public static bool Preview;
#endif
        public float Fade { get; private set; } BodyRig rig; readonly List<Material> mats = new(); float seed; Camera cam; int side;
        static readonly int FadeId = Shader.PropertyToID("_Fade"), Low = Shader.PropertyToID("_Low"), High = Shader.PropertyToID("_High"), Tint = Shader.PropertyToID("_Tint");

        /// <summary>Called for every packet of a ghost voice that this player hears.</summary>
        public static void Show(PlayerAvatar p)
        {
            foreach (var m in All) if (m && m.who == p) return; var pf = p.IsLizard ? GameAssets.Prop("Lizard") : p.bodyPrefab; if (!pf || !Camera.main) return;
            var g = Instantiate(pf); g.name = "MiniGhost"; g.transform.localScale = Vector3.one * Scale; g.AddComponent<MiniGhost>().Init(p);
        }

        void Init(PlayerAvatar p)
        {
            who = p; seed = Random.value * 20; cam = Camera.main; side = All.Count; All.Add(this); foreach (var c in GetComponentsInChildren<Collider>()) Destroy(c); var src = GameAssets.Mat("Ghost"); var col = Color.Lerp(PlayerAvatar.SlotColor(p.Slot.Value), new Color(.3f, .72f, 1f), .7f);
            foreach (var r in GetComponentsInChildren<Renderer>()) { var ms = new Material[r.sharedMaterials.Length]; for (int i = 0; i < ms.Length; i++) { ms[i] = new Material(src); ms[i].SetColor(Tint, col); mats.Add(ms[i]); } r.sharedMaterials = ms; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; if (r is SkinnedMeshRenderer s) s.updateWhenOffscreen = true; }
            rig = gameObject.AddComponent<BodyRig>(); if (p.IsLizard) rig.style = BodyRig.Style.Lizard; rig.Bind(); rig.holding = true; Place(0);
        }

        void LateUpdate()
        {
            bool on = who && who.GhostActive && who.Voice && who.Voice.HeardAsGhost;
#if UNITY_EDITOR
            on |= Preview;
#endif
            Fade = Mathf.MoveTowards(Fade, on ? 1 : 0, Time.deltaTime * (on ? 3 : 1.4f)); if (!cam || (!on && Fade <= 0)) { Destroy(gameObject); return; }
            rig.talking = who && who.Voice && who.Voice.Level > .05f; Place(Fade);
        }

        void Place(float f)
        {
            float t = Time.time + seed; var c = cam.transform; float half = Mathf.Tan(cam.fieldOfView * .5f * Mathf.Deg2Rad), dist = .95f, x = (side % 2 == 0 ? -.36f : .36f) + Mathf.Sin(t * .8f) * .02f, y = .02f + (side / 2) * .3f + Mathf.Sin(t * 1.7f) * .025f - (1 - f) * .12f;
            var p = c.position + c.rotation * new Vector3(x * half * dist * Mathf.Min(cam.aspect, 2) * 1.05f, y * half * dist, dist); transform.SetPositionAndRotation(p, Quaternion.LookRotation(Vector3.ProjectOnPlane(c.position - p, Vector3.up).normalized + Vector3.up * .001f) * Quaternion.Euler(0, Mathf.Sin(t * .6f) * 14, Mathf.Sin(t * 1.1f) * 4));
            float h = (who && who.IsLizard ? .55f : 1.85f) * Scale; foreach (var m in mats) { m.SetFloat(FadeId, f * (.88f + .12f * Mathf.PerlinNoise(t * 6, 0))); m.SetFloat(Low, p.y - (who && who.IsLizard ? .6f * h : 0)); m.SetFloat(High, p.y + h); }
        }

        void OnDestroy() { All.Remove(this); foreach (var m in mats) Destroy(m); }
    }
}
