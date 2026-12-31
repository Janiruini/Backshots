using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Backrooms
{
    /// <summary>
    /// Gives the ceiling lamps around the camera real shadow maps. The baked grid only knows walls; for these lamps the
    /// shaders take the baked share out again (visibility textures below) and light per pixel with soft area shadows.
    /// A lamp has faded to zero by the time it changes slots, so nothing pops.
    /// </summary>
    public class NearLamps : MonoBehaviour
    {
        public const int Max = 6; const float Reach = 20, Cone = 150;
        public static NearLamps I { get; private set; }
        public readonly Light[] lights = new Light[Max];

        static readonly int PosId = Shader.PropertyToID("_BRSlotPos"), InfoId = Shader.PropertyToID("_BRSlotInfo"), SizeId = Shader.PropertyToID("_BRSlotSize"), QId = Shader.PropertyToID("_BRQuality");
        readonly Vector4[] pos = new Vector4[Max], info = new Vector4[Max], size = new Vector4[Max]; readonly int[] lampOf = new int[Max], want = new int[Max + 1]; readonly float[] wantD = new float[Max + 1];
        readonly List<Lamp> lamps = new(); LevelData L; LightGrid grid; Color32[][] px; Texture2D[] vis;

        public void Init(LevelData data, LightGrid g)
        {
            I = this; L = data; grid = g; foreach (var l in data.lamps) if (l.flicker == 0 && !l.emergency) lamps.Add(l);
            px = new[] { new Color32[g.w * g.h], new Color32[g.w * g.h] }; vis = new Texture2D[2];
            for (int i = 0; i < 2; i++) { vis[i] = new Texture2D(g.w, g.h, TextureFormat.RGBA32, false, true) { wrapMode = TextureWrapMode.Clamp, name = "LampVis" + i }; vis[i].SetPixels32(px[i]); vis[i].Apply(false); }
            Shader.SetGlobalTexture("_BRVisA", vis[0]); Shader.SetGlobalTexture("_BRVisB", vis[1]);
            for (int i = 0; i < Max; i++)
            {
                lampOf[i] = -1; var o = new GameObject("LampShadow" + i); o.transform.SetParent(transform, false); o.transform.rotation = Quaternion.Euler(90, 0, 0); var l = lights[i] = o.AddComponent<Light>();
                // The light only exists for its shadow map, the shading is done in BackroomsShadow.hlsl.
                l.type = LightType.Spot; l.spotAngle = Cone; l.innerSpotAngle = 1; l.intensity = .001f; l.shadows = LightShadows.Soft; l.shadowNearPlane = .1f; l.shadowBias = .02f; l.shadowNormalBias = .1f; l.enabled = false;
                var a = o.AddComponent<UniversalAdditionalLightData>(); a.usePipelineSettings = false; a.additionalLightsShadowResolutionTier = UniversalAdditionalLightData.AdditionalLightsShadowResolutionTierHigh;
            }
            Push();
        }

        void OnDestroy() { if (vis != null) foreach (var t in vis) Destroy(t); if (I != this) return; I = null; Shader.SetGlobalVectorArray(InfoId, new Vector4[Max]); }

        void LateUpdate()
        {
            var cam = Camera.main; if (!cam || L == null) return; int q = Prefs.Quality, n = q == 0 ? 0 : q == 1 ? 4 : Max;
            Vector3 f = cam.transform.forward; f.y = 0; Vector3 c = cam.transform.position + f * 2.5f; c.y = 0;
            // the n nearest lamps, and the distance of the first one left out
            int found = 0; for (int i = 0; i <= n; i++) { want[i] = -1; wantD[i] = Reach; }
            for (int k = 0; k < lamps.Count; k++)
            {
                var p = lamps[k].pos; float dx = p.x - c.x, dz = p.z - c.z, d = Mathf.Sqrt(dx * dx + dz * dz); if (d >= wantD[n]) continue;
                int j = n; while (j > 0 && wantD[j - 1] > d) { wantD[j] = wantD[j - 1]; want[j] = want[j - 1]; j--; } wantD[j] = d; want[j] = k; found++;
            }
            float cut = wantD[n]; bool a = false, b = false;
            for (int s = 0; s < Max; s++) { bool keep = false; for (int i = 0; i < n; i++) if (want[i] >= 0 && want[i] == lampOf[s]) keep = true; if (!keep && lampOf[s] >= 0) { Bake(s, lampOf[s], false); lampOf[s] = -1; if (s < 4) a = true; else b = true; } }
            for (int i = 0; i < n; i++)
            {
                if (want[i] < 0) continue; int s = System.Array.IndexOf(lampOf, want[i]);
                if (s < 0) { s = System.Array.IndexOf(lampOf, -1); lampOf[s] = want[i]; Bake(s, want[i], true); if (s < 4) a = true; else b = true; }
                var l = lamps[want[i]]; float fade = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(cut * .72f, cut * .99f, wantD[i]));
                pos[s] = new Vector4(l.pos.x, l.pos.y - .05f, l.pos.z, l.intensity); info[s] = new Vector4(l.radius, fade, -1, Mathf.Max(1.2f, l.pos.y)); size[s] = new Vector4(Mathf.Max(.08f, l.size.x * .5f), Mathf.Max(.08f, l.size.y * .5f));
                lights[s].transform.position = pos[s]; lights[s].range = l.radius + 2; lights[s].enabled = fade > .002f;
            }
            for (int s = 0; s < Max; s++) if (lampOf[s] < 0) { info[s] = Vector4.zero; lights[s].enabled = false; }
            if (a) { vis[0].SetPixels32(px[0]); vis[0].Apply(false); } if (b) { vis[1].SetPixels32(px[1]); vis[1].Apply(false); }
            Shader.SetGlobalVector(QId, q == 0 ? new Vector4(8, 4, 0, 0) : q == 1 ? new Vector4(10, 5, 6, 1) : new Vector4(16, 8, 10, 1)); Push();
        }

        void Push() { Shader.SetGlobalVectorArray(PosId, pos); Shader.SetGlobalVectorArray(InfoId, info); Shader.SetGlobalVectorArray(SizeId, size); }

        /// <summary>Writes (or clears) the wall visibility LightGrid used for this lamp into the slot's channel.</summary>
        void Bake(int slot, int lamp, bool on)
        {
            var l = lamps[lamp]; var t = px[slot / 4]; int ch = slot & 3, w = grid.w; const float P = LightGrid.PPM; float hx = l.size.x * .42f, hz = l.size.y * .42f;
            int x0 = Mathf.Max(0, (int)((l.pos.x - l.radius) * P)), x1 = Mathf.Min(w - 1, (int)((l.pos.x + l.radius) * P)), y0 = Mathf.Max(0, (int)((l.pos.z - l.radius) * P)), y1 = Mathf.Min(grid.h - 1, (int)((l.pos.z + l.radius) * P));
            Parallel.For(y0, y1 + 1, y =>
            {
                float pz = (y + .5f) / P;
                for (int x = x0; x <= x1; x++)
                {
                    int v = 0; if (on) { float px = (x + .5f) / P; for (int s = -1; s <= 1; s++) if (!L.Blocked(px, pz, l.pos.x + hx * s, l.pos.z + hz * s)) v += 85; }
                    t[y * w + x][ch] = (byte)v;
                }
            });
        }
    }
}
