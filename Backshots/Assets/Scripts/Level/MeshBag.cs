using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Backrooms
{
    /// <summary>Collects quads per chunk and material, then emits one renderer per pair.</summary>
    public class MeshBag
    {
        class Buf { public readonly List<Vector3> v = new(), n = new(); public readonly List<Vector4> t = new(); public readonly List<Vector2> uv = new(); public readonly List<Color32> c = new(); public readonly List<int> i = new(); }
        readonly Dictionary<(int, int, string), Buf> bufs = new();
        readonly float chunk;
        public MeshBag(float chunkSize) { chunk = chunkSize; }

        Buf Get(string mat, Vector3 at)
        {
            var k = (Mathf.FloorToInt(at.x / chunk), Mathf.FloorToInt(at.z / chunk), mat);
            if (!bufs.TryGetValue(k, out var b)) bufs[k] = b = new Buf();
            return b;
        }

        /// <summary>Quad from corner o along u and v, facing n. uv0 is the texture coordinate at o.</summary>
        public void Quad(string mat, Vector3 o, Vector3 u, Vector3 v, Vector3 n, Vector2 uv0, Vector2 uvSize, Color32? col = null)
        {
            var b = Get(mat, o + (u + v) * .5f); int s = b.v.Count;
            b.v.Add(o); b.v.Add(o + v); b.v.Add(o + u + v); b.v.Add(o + u);
            Vector3 t = u.normalized; float w = Vector3.Dot(Vector3.Cross(n, t), v) >= 0 ? 1 : -1;
            for (int k = 0; k < 4; k++) { b.n.Add(n); b.t.Add(new Vector4(t.x, t.y, t.z, w)); b.c.Add(col ?? new Color32(255, 255, 255, 255)); }
            b.uv.Add(uv0); b.uv.Add(uv0 + new Vector2(0, uvSize.y)); b.uv.Add(uv0 + uvSize); b.uv.Add(uv0 + new Vector2(uvSize.x, 0));
            if (Vector3.Dot(Vector3.Cross(v, u), n) > 0) b.i.AddRange(new[] { s, s + 1, s + 2, s, s + 2, s + 3 });
            else b.i.AddRange(new[] { s, s + 2, s + 1, s, s + 3, s + 2 });
        }

        /// <summary>Quad whose texture coordinates come from world position, so neighbours line up.</summary>
        public void World(string mat, Vector3 o, Vector3 u, Vector3 v, Vector3 n, float tile)
        {
            Vector3 ud = u.normalized, vd = v.normalized;
            var uv0 = new Vector2(Vector3.Dot(o, ud), Vector3.Dot(o, vd)) / tile;
            Quad(mat, o, u, v, n, uv0, new Vector2(u.magnitude, v.magnitude) / tile);
        }

        /// <summary>Box with rounded edges. flush = the ends sit in floor and ceiling, so only the vertical edges show.</summary>
        public void Box(string mat, Vector3 c, Vector3 s, float tile, bool flush = false)
        {
            float r = Mathf.Min(Mathf.Min(s.x, s.y, s.z) * .35f, .04f); if (r < .003f) { SharpBox(mat, c, s, tile); return; } if (flush) s.y += r * 2;
            Vector3 h = s * .5f, core = h - Vector3.one * r;
            for (int ax = 0; ax < 3; ax++) for (int sg = -1; sg <= 1; sg += 2)
            {
                if (flush && ax == 1) continue; int ua = ax == 0 ? 2 : 0, va = ax == 1 ? 2 : 1; Vector3 n = default, u = default, v = default; n[ax] = sg; u[ua] = 1; v[va] = 1;
                var b = Get(mat, c + n * h[ax]); int s0 = b.v.Count; float w = Vector3.Dot(Vector3.Cross(n, u), v) >= 0 ? 1 : -1;
                for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++)
                {
                    float U = i == 0 ? -h[ua] : i == 1 ? -core[ua] : i == 2 ? core[ua] : h[ua], V = j == 0 ? -h[va] : j == 1 ? -core[va] : j == 2 ? core[va] : h[va];
                    Vector3 p = n * h[ax] + u * U + v * V, q = new(Mathf.Clamp(p.x, -core.x, core.x), Mathf.Clamp(p.y, -core.y, core.y), Mathf.Clamp(p.z, -core.z, core.z)), nn = (p - q).normalized, t = (u - nn * Vector3.Dot(u, nn)).normalized;
                    b.v.Add(c + q + nn * r); b.n.Add(nn); b.t.Add(new Vector4(t.x, t.y, t.z, w)); b.c.Add(new Color32(255, 255, 255, 255)); b.uv.Add(new Vector2(c[ua] + U, c[va] + V) / tile);
                }
                bool cw = Vector3.Dot(Vector3.Cross(v, u), n) > 0;
                for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++) { int a = s0 + j * 4 + i; b.i.AddRange(cw ? new[] { a, a + 4, a + 5, a, a + 5, a + 1 } : new[] { a, a + 5, a + 4, a, a + 1, a + 5 }); }
            }
        }

        /// <summary>Quarter column between two wall faces: centre line c, from normal n0 to n1, height y0..y1.</summary>
        public void Corner(string mat, Vector3 c, Vector3 n0, Vector3 n1, float r, float y0, float y1, float tile, float u0)
        {
            if (y1 <= y0) return; const int N = 4; var b = Get(mat, c); int s = b.v.Count;
            for (int i = 0; i <= N; i++)
            {
                float a = i * Mathf.PI * .5f / N; Vector3 n = n0 * Mathf.Cos(a) + n1 * Mathf.Sin(a), t = n1 * Mathf.Cos(a) - n0 * Mathf.Sin(a); float w = Vector3.Dot(Vector3.Cross(n, t), Vector3.up) >= 0 ? 1 : -1;
                for (int e = 0; e < 2; e++) { float y = e == 0 ? y0 : y1; b.v.Add(new Vector3(c.x, y, c.z) + n * r); b.n.Add(n); b.t.Add(new Vector4(t.x, t.y, t.z, w)); b.c.Add(new Color32(255, 255, 255, 255)); b.uv.Add(new Vector2(u0 + a * r, y) / tile); }
            }
            bool ok = Vector3.Dot(Vector3.Cross(b.v[s + 1] - b.v[s], b.v[s + 2] - b.v[s]), n0 + n1) > 0;
            for (int i = 0; i < N; i++) { int k = s + i * 2; b.i.AddRange(ok ? new[] { k, k + 1, k + 2, k + 2, k + 1, k + 3 } : new[] { k, k + 2, k + 1, k + 2, k + 3, k + 1 }); }
        }

        void SharpBox(string mat, Vector3 c, Vector3 s, float tile)
        {
            Vector3 h = s * .5f;
            World(mat, c + new Vector3(-h.x, -h.y, -h.z), new Vector3(s.x, 0, 0), new Vector3(0, s.y, 0), Vector3.back, tile);
            World(mat, c + new Vector3(-h.x, -h.y, h.z), new Vector3(s.x, 0, 0), new Vector3(0, s.y, 0), Vector3.forward, tile);
            World(mat, c + new Vector3(-h.x, -h.y, -h.z), new Vector3(0, 0, s.z), new Vector3(0, s.y, 0), Vector3.left, tile);
            World(mat, c + new Vector3(h.x, -h.y, -h.z), new Vector3(0, 0, s.z), new Vector3(0, s.y, 0), Vector3.right, tile);
            World(mat, c + new Vector3(-h.x, h.y, -h.z), new Vector3(s.x, 0, 0), new Vector3(0, 0, s.z), Vector3.up, tile);
            World(mat, c + new Vector3(-h.x, -h.y, -h.z), new Vector3(s.x, 0, 0), new Vector3(0, 0, s.z), Vector3.down, tile);
        }

        public void Tube(string mat, Vector3 a, Vector3 b, float r)
        {
            int N = r > .3f ? 48 : r > .06f ? 24 : r > .02f ? 14 : 8;
            Vector3 d = (b - a).normalized, x = Mathf.Abs(d.y) > .9f ? Vector3.right : Vector3.Cross(Vector3.up, d).normalized, y = Vector3.Cross(d, x);
            float len = (b - a).magnitude; int segs = Mathf.Max(1, Mathf.CeilToInt(len / 12));
            float around = Mathf.Max(1, Mathf.Round(2 * Mathf.PI * r));
            for (int k = 0; k < segs; k++)
            {
                Vector3 p = Vector3.Lerp(a, b, k / (float)segs), q = Vector3.Lerp(a, b, (k + 1) / (float)segs);
                var buf = Get(mat, (p + q) * .5f); int s = buf.v.Count;
                for (int i = 0; i <= N; i++)
                {
                    float ang = i * Mathf.PI * 2 / N; Vector3 n = x * Mathf.Cos(ang) + y * Mathf.Sin(ang), t = -x * Mathf.Sin(ang) + y * Mathf.Cos(ang);
                    float w = Vector3.Dot(Vector3.Cross(n, t), d) >= 0 ? 1 : -1;
                    for (int e = 0; e < 2; e++)
                    {
                        buf.v.Add((e == 0 ? p : q) + n * r); buf.n.Add(n); buf.t.Add(new Vector4(t.x, t.y, t.z, w)); buf.c.Add(new Color32(255, 255, 255, 255));
                        buf.uv.Add(new Vector2(i / (float)N * around, len * (k + e) / segs));
                    }
                }
                for (int i = 0; i < N; i++)
                {
                    int v0 = s + i * 2; Vector3 nn = buf.n[v0];
                    bool ok = Vector3.Dot(Vector3.Cross(buf.v[v0 + 1] - buf.v[v0], buf.v[v0 + 2] - buf.v[v0]), nn) > 0;
                    if (ok) buf.i.AddRange(new[] { v0, v0 + 1, v0 + 2, v0 + 2, v0 + 1, v0 + 3 }); else buf.i.AddRange(new[] { v0, v0 + 2, v0 + 1, v0 + 2, v0 + 3, v0 + 1 });
                }
            }
            Cap(mat, a, -d, x, y, r, N); Cap(mat, b, d, x, y, r, N);
        }

        void Cap(string mat, Vector3 c, Vector3 n, Vector3 x, Vector3 y, float r, int N)
        {
            var b = Get(mat, c); int s = b.v.Count;
            for (int i = 0; i <= N; i++)
            {
                Vector3 o = i == N ? Vector3.zero : (x * Mathf.Cos(i * Mathf.PI * 2 / N) + y * Mathf.Sin(i * Mathf.PI * 2 / N)) * r;
                b.v.Add(c + o); b.n.Add(n); b.t.Add(new Vector4(x.x, x.y, x.z, 1)); b.c.Add(new Color32(255, 255, 255, 255)); b.uv.Add(new Vector2(Vector3.Dot(o, x), Vector3.Dot(o, y)));
            }
            bool ok = Vector3.Dot(Vector3.Cross(b.v[s] - c, b.v[s + 1] - c), n) > 0;
            for (int i = 0; i < N; i++) { int j = (i + 1) % N; b.i.Add(s + N); b.i.Add(s + (ok ? i : j)); b.i.Add(s + (ok ? j : i)); }
        }

        public void Emit(Transform root, System.Func<string, Material> mats)
        {
            foreach (var kv in bufs)
            {
                var b = kv.Value; var m = new Mesh { name = kv.Key.Item3, indexFormat = b.v.Count > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
                m.SetVertices(b.v); m.SetNormals(b.n); m.SetTangents(b.t); m.SetUVs(0, b.uv); m.SetColors(b.c); m.SetTriangles(b.i, 0); m.RecalculateBounds(); m.UploadMeshData(true);
                var go = new GameObject($"{kv.Key.Item3} {kv.Key.Item1},{kv.Key.Item2}"); go.transform.SetParent(root, false);
                go.AddComponent<MeshFilter>().sharedMesh = m; var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = mats(kv.Key.Item3);
                bool flat = kv.Key.Item3.StartsWith("Decal") || kv.Key.Item3.StartsWith("Lamp");
                r.shadowCastingMode = flat ? ShadowCastingMode.Off : ShadowCastingMode.TwoSided;
            }
        }
    }
}
