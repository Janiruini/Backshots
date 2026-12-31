using System.Threading.Tasks;
using UnityEngine;

namespace Backrooms
{
    /// <summary>Bakes lamp light with wall occlusion into a top-down map; shaders and the AI both read it.</summary>
    public class LightGrid
    {
        public const float PPM = 4f;       // texels per metre
        const float CoarseStep = .6f;
        public readonly int w, h; readonly float sx, sz;
        readonly float[] direct, bounce, emerg; readonly LevelData L;
        public Texture2D map, lampMap;

        public LightGrid(LevelData l)
        {
            L = l; sx = l.W * l.C; sz = l.H * l.C; w = Mathf.CeilToInt(sx * PPM); h = Mathf.CeilToInt(sz * PPM);
            direct = new float[w * h]; emerg = new float[w * h]; bounce = new float[w * h];
            Bake();
        }

        // ------------------------------------------------------------------ soft shadows of the walls
        const int Side = 5; const float Spread = .55f;
        /// <summary>Points spread over an area somewhat larger than the lamp. The bigger the area, the wider light and shadow run into each other behind a wall.</summary>
        public static Vector2[] Area(LevelData L, Lamp l)
        {
            var p = new System.Collections.Generic.List<Vector2>(); float hx = l.size.x * .5f + Spread, hz = l.size.y * .5f + Spread;
            for (int j = 0; j < Side; j++) for (int i = 0; i < Side; i++)
            {   // every row is shifted a little, so a wall along the grid does not cut whole rows at once
                float u = (i + .5f + ((j * 2 % Side) - 2) * .18f) / Side * 2 - 1, v = (j + .5f + ((i * 2 % Side) - 2) * .18f) / Side * 2 - 1; var q = new Vector2(l.pos.x + u * hx, l.pos.z + v * hz); if (!L.Blocked(l.pos.x, l.pos.z, q.x, q.y)) p.Add(q);
            }
            if (p.Count == 0) p.Add(new Vector2(l.pos.x, l.pos.z)); return p.ToArray();
        }
        /// <summary>Share of the lamp that a point on the floor plan can see.</summary>
        public static float Seen(LevelData L, Vector2[] area, float x, float z, bool high = false) { int n = 0; foreach (var a in area) if (!L.Blocked(x, z, a.x, a.y, high)) n++; float v = (float)n / area.Length; return v * v * (3 - 2 * v) * .4f + v * .6f; }

        void Bake()
        {
            var lamps = L.lamps.ToArray(); var area = System.Array.ConvertAll(lamps, l => Area(L, l)); var pillars = L.pillars.ToArray();
            Parallel.For(0, h, y =>
            {
                float pz = (y + .5f) / PPM;
                for (int n = 0; n < lamps.Length; n++)
                {
                    var lamp = lamps[n]; if (lamp.flicker != 0 && !lamp.emergency) continue; // flickering lamps get realtime lights instead
                    float dz = lamp.pos.z - pz; if (Mathf.Abs(dz) > lamp.radius) continue;
                    float reach = Mathf.Sqrt(lamp.radius * lamp.radius - dz * dz);
                    int x0 = Mathf.Max(0, (int)((lamp.pos.x - reach) * PPM)), x1 = Mathf.Min(w - 1, (int)((lamp.pos.x + reach) * PPM));
                    float hgt = Mathf.Max(1.2f, lamp.pos.y);
                    for (int x = x0; x <= x1; x++)
                    {
                        float px = (x + .5f) / PPM, dx = lamp.pos.x - px, d2 = dx * dx + dz * dz;
                        float vis = Seen(L, area[n], px, pz); if (vis <= 0) continue;
                        float fall = 1 - d2 / (lamp.radius * lamp.radius); float q = hgt * hgt / (d2 + hgt * hgt);
                        float e = lamp.intensity * vis * q * Mathf.Sqrt(q) * fall * fall;
                        if (lamp.emergency) emerg[y * w + x] += e; else direct[y * w + x] += e;
                    }
                }
            });

            // bounce light: diffuse on a coarse grid that respects walls
            int cw = Mathf.CeilToInt(sx / CoarseStep), ch = Mathf.CeilToInt(sz / CoarseStep); var a = new float[cw * ch]; var src = new float[cw * ch]; var b = new float[cw * ch];
            var link = new byte[cw * ch]; int block = Mathf.Max(1, Mathf.RoundToInt(CoarseStep * PPM));
            Parallel.For(0, ch, z =>
            {
                for (int x = 0; x < cw; x++)
                {
                    float px = (x + .5f) * CoarseStep, pz = (z + .5f) * CoarseStep, sum = 0; int n = 0, tx = (int)(px * PPM), tz = (int)(pz * PPM);
                    for (int j = -block / 2; j <= block / 2; j++) for (int i = -block / 2; i <= block / 2; i++)
                    { int u = tx + i, v = tz + j; if (u < 0 || v < 0 || u >= w || v >= h) continue; sum += direct[v * w + u]; n++; }
                    src[z * cw + x] = a[z * cw + x] = n > 0 ? sum / n : 0;
                    byte l = 0;
                    if (x + 1 < cw && !L.Blocked(px, pz, px + CoarseStep, pz)) l |= 1;
                    if (z + 1 < ch && !L.Blocked(px, pz, px, pz + CoarseStep)) l |= 2;
                    link[z * cw + x] = l;
                }
            });
            for (int it = 0; it < 70; it++)
            {
                var s = a; var t = b;
                Parallel.For(0, ch, z =>
                {
                    for (int x = 0; x < cw; x++)
                    {
                        int k = z * cw + x; float sum = s[k], n = 1;
                        if ((link[k] & 1) != 0) { sum += s[k + 1]; n++; }
                        if ((link[k] & 2) != 0) { sum += s[k + cw]; n++; }
                        if (x > 0 && (link[k - 1] & 1) != 0) { sum += s[k - 1]; n++; }
                        if (z > 0 && (link[k - cw] & 2) != 0) { sum += s[k - cw]; n++; }
                        t[k] = Mathf.Lerp(sum / n, src[k], .012f);
                    }
                });
                (a, b) = (b, a);
            }
            var px4 = new Color[w * h]; var coarse = a;
            Parallel.For(0, h, y =>
            {
                float pz = (y + .5f) / PPM;
                for (int x = 0; x < w; x++)
                {
                    float px = (x + .5f) / PPM, fx = px / CoarseStep - .5f, fz = pz / CoarseStep - .5f; int ix = Mathf.FloorToInt(fx), iz = Mathf.FloorToInt(fz); float sum = 0, wt = 1e-5f;
                    for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++)
                    {
                        int u = ix + i, v = iz + j; if (u < 0 || v < 0 || u >= cw || v >= ch) continue;
                        if (L.Blocked(px, pz, (u + .5f) * CoarseStep, (v + .5f) * CoarseStep)) continue;
                        float k = (i == 0 ? 1 - (fx - ix) : fx - ix) * (j == 0 ? 1 - (fz - iz) : fz - iz) + .001f; sum += coarse[v * cw + u] * k; wt += k;
                    }
                    int id = y * w + x; bounce[id] = sum / wt;
                    px4[id] = new Color(direct[id], bounce[id], WallDistance(px, pz, pillars), emerg[id]);
                }
            });
            map = new Texture2D(w, h, TextureFormat.RGBAHalf, false, true) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, name = "LightGrid" };
            map.SetPixels(px4); map.Apply(false, true);

            // lamp silhouettes for floor reflections
            const int S = 1024; var lp = new Color32[S * S];
            foreach (var l in lamps)
            {
                if (l.size.x <= 0 || l.flicker != 0) continue;
                float hw = Mathf.Max(l.size.x * .5f, .14f), hd = Mathf.Max(l.size.y * .5f, .14f); byte v = (byte)Mathf.Clamp(l.intensity * 110, 0, 255);
                for (int y = (int)((l.pos.z - hd) / sz * S); y <= (l.pos.z + hd) / sz * S; y++) for (int x = (int)((l.pos.x - hw) / sx * S); x <= (l.pos.x + hw) / sx * S; x++)
                    if (x >= 0 && y >= 0 && x < S && y < S) lp[y * S + x] = new Color32(v, v, v, 255);
            }
            lampMap = new Texture2D(S, S, TextureFormat.RGBA32, true, true) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Trilinear, name = "LampMap" };
            lampMap.SetPixels32(lp); lampMap.Apply(true, true);
        }

        float WallDistance(float px, float pz, Pillar[] pillars)
        {
            float C = L.C, best = 1.5f, t = L.wallT * .5f; int cx = Mathf.FloorToInt(px / C), cz = Mathf.FloorToInt(pz / C);
            for (int z = cz - 1; z <= cz + 1; z++) for (int x = cx - 1; x <= cx + 2; x++)
                if (x >= 0 && x <= L.W && z >= 0 && z < L.H && L.ex[x, z] != 0) best = Mathf.Min(best, Seg((Edge)L.ex[x, z], px - x * C, pz - z * C, C) - t);
            for (int z = cz - 1; z <= cz + 2; z++) for (int x = cx - 1; x <= cx + 1; x++)
                if (x >= 0 && x < L.W && z >= 0 && z <= L.H && L.ez[x, z] != 0) best = Mathf.Min(best, Seg((Edge)L.ez[x, z], pz - z * C, px - x * C, C) - t);
            foreach (var p in pillars)
            {
                float dx = Mathf.Abs(px - p.pos.x) - p.half, dz = Mathf.Abs(pz - p.pos.y) - p.half; if (dx > best || dz > best) continue;
                dx = Mathf.Max(dx, 0); dz = Mathf.Max(dz, 0); best = Mathf.Min(best, Mathf.Sqrt(dx * dx + dz * dz));
            }
            return Mathf.Clamp01(best / 1.5f);
        }

        static float Seg(Edge e, float across, float along, float C)
        {
            float D(float a, float b) { float o = along < a ? a - along : along > b ? along - b : 0; return Mathf.Sqrt(across * across + o * o); }
            float g = LevelData.DoorWidth * .5f;
            return e switch { Edge.Door => Mathf.Min(D(0, C * .5f - g), D(C * .5f + g, C)), Edge.StubLow => D(0, C * .5f), Edge.StubHigh => D(C * .5f, C), _ => D(0, C) };
        }

        /// <summary>Lamp brightness at a point, before the global power switch.</summary>
        public float At(Vector3 p)
        {
            int x = Mathf.Clamp((int)(p.x * PPM), 0, w - 1), y = Mathf.Clamp((int)(p.z * PPM), 0, h - 1); int i = y * w + x;
            return direct[i] + bounce[i] * .5f;
        }
        public float EmergencyAt(Vector3 p) { int x = Mathf.Clamp((int)(p.x * PPM), 0, w - 1), y = Mathf.Clamp((int)(p.z * PPM), 0, h - 1); return emerg[y * w + x]; }
        public void Dispose() { Object.Destroy(map); Object.Destroy(lampMap); }
    }
}
