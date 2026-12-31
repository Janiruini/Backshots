using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;
using UnityEngine.Rendering;

namespace Backrooms
{
    /// <summary>The built level: geometry, light map, flicker, blackouts and interactables.</summary>
    public class LevelInstance : MonoBehaviour
    {
        public static LevelInstance Current { get; private set; }
        public LevelData data; public LightGrid grid; public readonly List<Interactable> items = new();
        public float power = 1; public bool blackout;
        readonly float[] flick = new float[16]; readonly float[] flickPhase = new float[16];
        readonly List<Lamp> flickerLamps = new(); readonly List<Light> pool = new();
        NavMeshDataInstance nav; NavMeshData navData; float powerTarget = 1, bossNear, dimNoise, nextSort, nextDistant;
        Look look;

        struct Look { public Color lamp, bounce, emerg, ambient, fog; public float fogDensity, fogLow, fogLowH; public string bed; public float bedVol; public AudioReverbPreset reverb; }
        static Look LookFor(int i) => i switch
        {
            2 => new Look { lamp = new Color(.86f, .95f, 1f) * .62f, bounce = new Color(.66f, .72f, .75f) * .3f, emerg = new Color(.25f, 1f, .45f) * .9f, ambient = new Color(.0065f, .008f, .01f), fog = new Color(.72f, .8f, .84f), fogDensity = .01f, fogLow = .06f, fogLowH = .5f, bed = "l1_amb", bedVol = .8f, reverb = AudioReverbPreset.Hangar },
            3 => new Look { lamp = new Color(1f, .74f, .44f) * 1.7f, bounce = new Color(.75f, .46f, .27f) * 2.6f, emerg = new Color(.25f, 1f, .45f) * .9f, ambient = new Color(.0075f, .0055f, .004f), fog = new Color(1f, .82f, .62f), fogDensity = .026f, bed = "l2_amb", bedVol = .85f, reverb = AudioReverbPreset.StoneCorridor },
            4 => new Look { lamp = new Color(.72f, .9f, 1f) * .8f, bounce = new Color(.5f, .62f, .7f) * .8f, emerg = new Color(.25f, 1f, .45f) * .9f, ambient = new Color(.0065f, .008f, .0105f), fog = new Color(.6f, .75f, .85f), fogDensity = .024f, fogLow = .03f, fogLowH = .4f, bed = "l3_amb", bedVol = .85f, reverb = AudioReverbPreset.StoneCorridor },
            5 => new Look { lamp = new Color(1f, .9f, .78f) * 1.7f, bounce = new Color(.8f, .66f, .54f) * 1.35f, emerg = new Color(.25f, 1f, .45f) * .9f, ambient = new Color(.015f, .013f, .014f), fog = new Color(1f, .88f, .78f), fogDensity = .007f, bed = "l4_amb", bedVol = .8f, reverb = AudioReverbPreset.Livingroom },
            6 => new Look { lamp = new Color(1f, .74f, .42f) * 1.15f, bounce = new Color(.8f, .54f, .36f) * 1.7f, emerg = new Color(.25f, 1f, .45f) * .9f, ambient = new Color(.0105f, .0072f, .0068f), fog = new Color(1f, .76f, .55f), fogDensity = .009f, bed = "l5_amb", bedVol = .8f, reverb = AudioReverbPreset.CarpetedHallway },
            0 => new Look { lamp = new Color(1f, .82f, .56f) * 1.25f, bounce = new Color(.8f, .6f, .38f) * .85f, emerg = Color.black, ambient = new Color(.02f, .017f, .012f), fog = new Color(1f, .85f, .6f), fogDensity = .006f, bed = "l0_amb", bedVol = .25f, reverb = AudioReverbPreset.Room },
            _ => new Look { lamp = new Color(1f, .93f, .7f) * 1f, bounce = new Color(.92f, .77f, .42f) * .55f, emerg = Color.black, ambient = new Color(.0065f, .0055f, .0035f), fog = new Color(1f, .9f, .6f), fogDensity = .013f, bed = "l0_amb", bedVol = .75f, reverb = AudioReverbPreset.CarpetedHallway },
        };
        public AudioReverbPreset Reverb => look.reverb;

        public static LevelInstance Build(int index, int seed, bool withNav)
        {
            if (Current) Current.Teardown();
            var go = new GameObject("Level " + index); var L = go.AddComponent<LevelInstance>(); Current = L;
            L.data = LevelGenerator.Generate(index, seed); L.look = LookFor(index);
            L.grid = new LightGrid(L.data); L.BuildGeometry(); L.BuildObjects(); go.AddComponent<NearLamps>().Init(L.data, L.grid);
            Physics.SyncTransforms();
            if (withNav) L.BuildNav();
            L.PushGlobals(); L.UpdateFlicker(); return L;
        }

        void Teardown()
        {
            Sfx.Bed(look.bed, 0); if (navData) nav.Remove(); grid.Dispose();
            foreach (var mf in GetComponentsInChildren<MeshFilter>()) if (mf.name.Contains(",")) Destroy(mf.sharedMesh);
            gameObject.SetActive(false); Destroy(gameObject); Current = null;
        }
        void OnDestroy() { if (Current == this) { if (navData) nav.Remove(); Current = null; } }

        // ------------------------------------------------------------------ geometry
        void BuildGeometry()
        {
            var bag = new MeshBag(24); var D = data; float C = D.C, T = D.wallT * .5f;
            var cols = new GameObject("Colliders").transform; cols.SetParent(transform, false);
            void Col(Vector3 c, Vector3 s) { var b = cols.gameObject.AddComponent<BoxCollider>(); b.center = c; b.size = s; }

            for (int x = 0; x < D.W; x++) for (int z = 0; z < D.H; z++)
            {
                if (!D.open[x, z]) continue; var th = D.themes[D.theme[x, z]]; float X = x * C, Z = z * C, top = D.ceil[x, z];
                bag.World(th.ceiling, new Vector3(X, top, Z), Vector3.right * C, Vector3.forward * C, Vector3.down, th.ceilTile);
                if (!D.pit[x, z]) bag.World(th.floor, new Vector3(X, 0, Z), Vector3.right * C, Vector3.forward * C, Vector3.up, th.floorTile);
                else
                {
                    const float dp = 9; var dn = Vector3.up * dp; var o = new Vector3(X, -dp, Z);
                    bag.World("PitWall", o, Vector3.right * C, dn, Vector3.forward, 2); bag.World("PitWall", o + Vector3.forward * C, Vector3.right * C, dn, Vector3.back, 2);
                    bag.World("PitWall", o, Vector3.forward * C, dn, Vector3.right, 2); bag.World("PitWall", o + Vector3.right * C, Vector3.forward * C, dn, Vector3.left, 2);
                }
                // vertical step where a low ceiling meets a higher one
                for (int d = 0; d < 4; d++)
                {
                    var n = new Vector2Int(x, z) + LevelData.Dirs[d]; if (!D.IsOpen(n.x, n.y) || D.GetEdge(x, z, d) == Edge.Wall) continue; float lo = D.ceil[n.x, n.y]; if (lo >= top) continue;
                    var dv = new Vector3(LevelData.Dirs[d].x, 0, LevelData.Dirs[d].y); var side = new Vector3(Mathf.Abs(dv.z), 0, Mathf.Abs(dv.x));
                    float inset = D.GetEdge(x, z, d) == Edge.Open ? 0 : T;
                    if (D.GetEdge(x, z, d) == Edge.Door) lo = Mathf.Max(lo, D.doorH);
                    if (inset == 0) bag.World(th.wall, D.Center(x, z, lo) + dv * (C * .5f) - side * C * .5f, side * C, Vector3.up * (top - lo), -dv, th.wallTile);
                }
            }
            // floor colliders in strips, leaving the pits open
            for (int z = 0; z < D.H; z++)
                for (int x = 0; x < D.W;)
                {
                    if (!D.open[x, z] || D.pit[x, z]) { x++; continue; }
                    int s = x; while (x < D.W && D.open[x, z] && !D.pit[x, z]) x++;
                    Col(new Vector3((s + x) * .5f * C, -.1f, (z + .5f) * C), new Vector3((x - s) * C, .2f, C));
                }

            WallLines(bag, true, Col); WallLines(bag, false, Col);

            foreach (var p in D.pillars)
            {
                bag.Box(p.material, new Vector3(p.pos.x, p.height * .5f, p.pos.y), new Vector3(p.half * 2, p.height, p.half * 2), TileOf(p.material), true);
                if (D.themes[0].trim != null) bag.Box(D.themes[0].trim, new Vector3(p.pos.x, .03f, p.pos.y), new Vector3(p.half * 2 + .03f, .14f, p.half * 2 + .03f), 1);
                Col(new Vector3(p.pos.x, p.height * .5f, p.pos.y), new Vector3(p.half * 2, p.height, p.half * 2));
            }
            foreach (var b in D.boxes) { if (b.material != null) bag.Box(b.material, b.c, b.s, TileOf(b.material), b.s.y > 1 && b.c.y - b.s.y * .5f < .01f && b.c.y + b.s.y * .5f > D.ceiling - .01f); if (b.solid) Col(b.c, b.s); }
            foreach (var t in D.tubes) bag.Tube(t.material, t.a, t.b, t.r);
            foreach (var l in D.lamps)
            {
                if (l.size.x <= 0) continue; var s = l.size; bool wide = s.x > s.y;
                var col = new Color32((byte)(l.emergency ? 0 : 255), (byte)(l.flicker * 17), (byte)Mathf.Clamp(l.intensity * 200, 60, 255), 255);
                Vector3 o = l.pos + new Vector3(-s.x * .5f, -.012f, -s.y * .5f);
                Vector3 u = wide ? Vector3.forward * s.y : Vector3.right * s.x, v = wide ? Vector3.right * s.x : Vector3.forward * s.y;
                bag.Quad(l.material, o, u, v, Vector3.down, Vector2.zero, Vector2.one, col);
                if (l.material == "Lamp" || l.material == "LampWarm")   // slim frame of the recessed troffer
                    foreach (var (c, sz) in new[] { (new Vector3(0, -.01f, s.y * .5f), new Vector3(s.x + .03f, .024f, .022f)), (new Vector3(0, -.01f, -s.y * .5f), new Vector3(s.x + .03f, .024f, .022f)), (new Vector3(s.x * .5f, -.01f, 0), new Vector3(.022f, .024f, s.y)), (new Vector3(-s.x * .5f, -.01f, 0), new Vector3(.022f, .024f, s.y)) })
                        bag.Box("WhitePlastic", l.pos + c, sz, 1);
                if (l.flicker > 0 && l.flicker < 9) flickerLamps.Add(l);
            }
            foreach (var d in D.decals)
            {
                Vector3 up = d.up.normalized, right = Vector3.Cross(up, d.normal).normalized;
                bag.Quad(d.material, d.pos - right * d.size.x * .5f - up * d.size.y * .5f, right * d.size.x, up * d.size.y, d.normal, d.uv.position, d.uv.size, (Color32)d.tint);
            }
            var geo = new GameObject("Geometry").transform; geo.SetParent(transform, false); bag.Emit(geo, GameAssets.Mat);
        }

        float TileOf(string m)
        {
            foreach (var t in data.themes) if (t.wall == m) return t.wallTile;
            return m.StartsWith("Concrete") ? 4 : m == "DoorWood" ? 2 : 1;
        }

        void WallLines(MeshBag bag, bool alongZ, System.Action<Vector3, Vector3> col)
        {
            var D = data; float C = D.C, T = D.wallT * .5f; int lines = alongZ ? D.W : D.H, len = alongZ ? D.H : D.W;
            Edge At(int line, int i) => i < 0 || i >= len ? Edge.Open : (Edge)(alongZ ? D.ex[line, i] : D.ez[i, line]);
            bool Low(Edge e) => e is Edge.Wall or Edge.Door or Edge.StubLow or Edge.Exit;
            const float Rd = .03f, Tr = .016f;   // rounding of free wall ends, thickness of the skirting
            bool High(Edge e) => e is Edge.Wall or Edge.Door or Edge.StubHigh or Edge.Exit;
            // does a wall of the other orientation touch this grid node?
            bool Cross(int line, int node)
            {
                int oLen = alongZ ? D.W : D.H; Edge O(int i) => i < 0 || i >= oLen ? Edge.Open : (Edge)(alongZ ? D.ez[i, node] : D.ex[node, i]);
                return Low(O(line)) || High(O(line - 1));
            }
            for (int line = 0; line <= lines; line++) for (int i = 0; i < len; i++)
            {
                var e = At(line, i); if (e is Edge.Open or Edge.Exit) continue;
                float g = LevelData.DoorWidth * .5f;
                if (e == Edge.Wall) Piece(0, C, true, true); else if (e == Edge.StubLow) Piece(0, C * .5f, true, false); else if (e == Edge.StubHigh) Piece(C * .5f, C, false, true);
                else { Piece(0, C * .5f - g, true, false); Piece(C * .5f + g, C, false, true); Lintel(C * .5f - g, C * .5f + g); }

                void Piece(float a, float b, bool nodeLow, bool nodeHigh)
                {
                    bool contL = nodeLow && High(At(line, i - 1)), contH = nodeHigh && Low(At(line, i + 1));
                    float x0 = i * C + a, x1 = i * C + b; bool capL = !contL, capH = !contH;
                    if (nodeLow && !contL && Cross(line, i)) x0 -= T - .002f;
                    if (nodeHigh && !contH && Cross(line, i + 1)) x1 += T - .002f;
                    float top = 0; bool doorL = capL && !nodeLow && e == Edge.Door, doorH = capH && !nodeHigh && e == Edge.Door;
                    for (int s = -1; s <= 1; s += 2)
                    {
                        int cell = s < 0 ? line - 1 : line; bool inside = cell >= 0 && cell < lines;
                        int cx = alongZ ? cell : i, cz = alongZ ? i : cell; bool open = inside && D.open[cx, cz];
                        if (!open) continue; float h = D.ceil[cx, cz]; top = Mathf.Max(top, h); var th = D.themes[D.theme[cx, cz]];
                        float r0 = capL ? Rd : 0, r1 = capH ? Rd : 0, hr = doorL || doorH ? Mathf.Min(D.doorH, h) : h; int o = s < 0 ? line : line - 1; bool both = o >= 0 && o < lines && D.open[alongZ ? o : i, alongZ ? i : o];
                        Side(x0 + r0, x1 - r1, 0, hr, s, T, th.wall, th.wallTile); Side(x0, x1, hr, h, s, T, th.wall, th.wallTile);
                        if (th.trim != null) { Side(x0 + r0, x1 - r1, 0, .088f, s, T + Tr, th.trim, 1); TrimTop(x0 + r0, x1 - r1, s, th.trim); }
                        if (capL) CapFace(x0, -1, hr, h, th, s, both); if (capH) CapFace(x1, 1, hr, h, th, s, both);
                    }
                    if (top <= 0) return;
                    float mid = (x0 + x1) * .5f, L = x1 - x0; col(alongZ ? new Vector3(line * C, top * .5f, mid) : new Vector3(mid, top * .5f, line * C), alongZ ? new Vector3(T * 2, top, L) : new Vector3(L, top, T * 2));
                }
                void Lintel(float a, float b)
                {
                    float x0 = i * C + a, x1 = i * C + b, top = 0; Theme any = D.themes[0];
                    for (int s = -1; s <= 1; s += 2)
                    {
                        int cell = s < 0 ? line - 1 : line; if (cell < 0 || cell >= lines) continue; int cx = alongZ ? cell : i, cz = alongZ ? i : cell; if (!D.open[cx, cz]) continue;
                        float h = D.ceil[cx, cz]; top = Mathf.Max(top, h); any = D.themes[D.theme[cx, cz]]; Side(x0, x1, D.doorH, h, s, T, any.wall, any.wallTile);
                    }
                    Vector3 o = alongZ ? new Vector3(line * C - T, D.doorH, x0 - Rd) : new Vector3(x0 - Rd, D.doorH, line * C - T);
                    bag.World(any.wall, o, (alongZ ? Vector3.forward : Vector3.right) * (x1 - x0 + Rd * 2), alongZ ? Vector3.right * T * 2 : Vector3.forward * T * 2, Vector3.down, any.wallTile);
                    float mid = (x0 + x1) * .5f; col(alongZ ? new Vector3(line * C, (top + D.doorH) * .5f, mid) : new Vector3(mid, (top + D.doorH) * .5f, line * C), alongZ ? new Vector3(T * 2, top - D.doorH, x1 - x0) : new Vector3(x1 - x0, top - D.doorH, T * 2));
                }
                void Side(float x0, float x1, float y0, float y1, int s, float off, string mat, float tile)
                {
                    float p = line * C + s * off; if (y1 <= y0) return;
                    if (alongZ) bag.World(mat, new Vector3(p, y0, x0), Vector3.forward * (x1 - x0), Vector3.up * (y1 - y0), Vector3.right * s, tile);
                    else bag.World(mat, new Vector3(x0, y0, p), Vector3.right * (x1 - x0), Vector3.up * (y1 - y0), Vector3.forward * s, tile);
                }
                Vector3 At3(float along, float y, float across) => alongZ ? new Vector3(line * C + across, y, along) : new Vector3(along, y, line * C + across);
                // the skirting board is chamfered so its top edge catches the light
                void TrimTop(float x0, float x1, int s, string mat)
                {
                    Vector3 run = (alongZ ? Vector3.forward : Vector3.right) * (x1 - x0), o = alongZ ? Vector3.right * s : Vector3.forward * s; const float k = .012f;
                    bag.World(mat, At3(x0, .088f, s * (T + Tr)), run, Vector3.up * k - o * k, (Vector3.up + o).normalized, 1); bag.World(mat, At3(x0, .088f + k, s * (T + Tr - k)), run, -o * (Tr - k), Vector3.up, 1);
                }
                // free end of a wall: one half per side, with a rounded edge; above a door opening (hr..h) it stays square
                void CapFace(float at, int e, float hr, float h, Theme th, int s, bool both)
                {
                    Vector3 run = alongZ ? Vector3.forward * e : Vector3.right * e, o = alongZ ? Vector3.right * s : Vector3.forward * s;
                    bag.World(th.wall, At3(at, 0, 0), o * (T - Rd), Vector3.up * hr, run, th.wallTile); if (!both) bag.World(th.wall, At3(at, 0, 0), -o * T, Vector3.up * h, run, th.wallTile);
                    if (h > hr) bag.World(th.wall, At3(at, hr, 0), o * T, Vector3.up * (h - hr), run, th.wallTile);
                    bag.Corner(th.wall, At3(at - e * Rd, 0, s * (T - Rd)), o, run, Rd, 0, hr, th.wallTile, at);
                    if (th.trim == null) return; float R = Rd + Tr;
                    bag.World(th.trim, At3(at + e * Tr, 0, both ? 0 : -s * T), o * (T - Rd + (both ? 0 : T)), Vector3.up * .1f, run, 1); bag.World(th.trim, At3(at, .1f, both ? 0 : -s * T), o * (T - Rd + (both ? 0 : T)), run * Tr, Vector3.up, 1);
                    bag.Corner(th.trim, At3(at - e * Rd, 0, s * (T - Rd)), o, run, R, 0, .1f, 1, at);
                    for (int q = 0; q < 4; q++)
                    {
                        float a = q * Mathf.PI / 8, b = a + Mathf.PI / 8; Vector3 c = At3(at - e * Rd, .1f, s * (T - Rd)), d0 = o * Mathf.Cos(a) + run * Mathf.Sin(a), d1 = o * Mathf.Cos(b) + run * Mathf.Sin(b);
                        bag.Quad(th.trim, c + d0 * (Rd - .002f), (d1 - d0) * R, d0 * (Tr + .002f), Vector3.up, Vector2.zero, new Vector2(.02f, .02f));
                    }
                }
            }
        }

        void BuildObjects()
        {
            var props = new GameObject("Props").transform; props.SetParent(transform, false);
            foreach (var p in data.props)
            {
                var pf = GameAssets.Prop(p.name); if (!pf) continue;
                var g = Instantiate(pf, p.pos, Quaternion.Euler(p.euler), props); g.transform.localScale *= p.scale;
                if (p.euler.z > 45) g.transform.position += Vector3.up * .3f;
                if (!p.solid) foreach (var c in g.GetComponentsInChildren<Collider>()) c.enabled = false;
            }
            for (int i = 0; i < data.interacts.Count; i++)
            {
                var g = new GameObject(data.interacts[i].kind + " " + i); g.transform.SetParent(transform, false);
                var it = g.AddComponent<Interactable>(); it.Init(i, data.interacts[i], this); items.Add(it);
            }
            for (int i = 0; i < 5; i++)
            {
                var g = new GameObject("FlickerLight"); g.transform.SetParent(transform, false); g.transform.rotation = Quaternion.Euler(90, 0, 0); var l = g.AddComponent<Light>();
                l.type = LightType.Spot; l.spotAngle = 155; l.innerSpotAngle = 90; l.range = 8.5f; l.shadows = Prefs.Quality > 0 || i < 2 ? LightShadows.Soft : LightShadows.None; l.enabled = false; pool.Add(l);
            }
        }

        void BuildNav()
        {
            var src = new List<NavMeshBuildSource>(); var marks = new List<NavMeshBuildMarkup>();
            foreach (var it in items) it.NavPass(true);
            Physics.SyncTransforms(); NavMeshBuilder.CollectSources(transform, ~0, NavMeshCollectGeometry.PhysicsColliders, 0, marks, src); foreach (var it in items) it.NavPass(false);
            if (data.index >= 4) for (int i = 0; i < src.Count; i++) { var q = src[i]; if (q.component is Collider c && c.bounds.max.y is > .3f and < 1.6f) { q.area = 1; src[i] = q; } }   // nobody walks on beds and tables
            var s = NavMesh.GetSettingsByIndex(0); s.agentRadius = .34f; s.agentHeight = 1.7f; s.agentClimb = .25f; s.overrideVoxelSize = true; s.voxelSize = .115f; s.minRegionArea = 1;
            var size = new Vector3(data.W * data.C, 8, data.H * data.C);
            navData = NavMeshBuilder.BuildNavMeshData(s, src, new Bounds(new Vector3(size.x * .5f, 1.5f, size.z * .5f), size + Vector3.one * 2), Vector3.zero, Quaternion.identity);
            nav = NavMesh.AddNavMeshData(navData);
        }

        // ------------------------------------------------------------------ light state
        void PushGlobals()
        {
            Shader.SetGlobalTexture("_BRLight", grid.map); Shader.SetGlobalTexture("_BRLampMap", grid.lampMap);
            Shader.SetGlobalVector("_BRLightST", new Vector4(0, 0, LightGrid.PPM / grid.w, LightGrid.PPM / grid.h));
            Shader.SetGlobalColor("_BRLampColor", Color.black);
            Shader.SetGlobalVector("_BRLampColor", look.lamp); Shader.SetGlobalVector("_BRBounceColor", look.bounce); Shader.SetGlobalVector("_BREmergColor", look.emerg);
            Shader.SetGlobalVector("_BRFog", new Vector4(look.fog.r, look.fog.g, look.fog.b, look.fogDensity)); Shader.SetGlobalVector("_BRFogLow", new Vector4(look.fogLow, Mathf.Max(.01f, look.fogLowH)));
            RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.black; RenderSettings.reflectionIntensity = 0; RenderSettings.fog = false; RenderSettings.skybox = null;
            Sfx.Bed(look.bed, look.bedVol);
        }

        public void SetBlackout(bool on, bool instant)
        {
            if (blackout == on && !instant) return; blackout = on; powerTarget = on ? 0 : 1; if (instant) power = powerTarget;
            else Sfx.Play2D(on ? "lights_out" : "lights_on", .9f);
            Sfx.Bed(look.bed, on ? look.bedVol * .35f : look.bedVol);
        }

        void UpdateFlicker()
        {
            float t = Time.time; flick[0] = 1; flick[9] = 0;
            for (int i = 1; i < 9; i++)
            {
                if (!Prefs.Flashing) { flick[i] = .75f; continue; }
                flickPhase[i] -= Time.deltaTime; if (flickPhase[i] > 0) continue;
                bool calm = Mathf.PerlinNoise(t * .13f, i * 7.3f) > .52f;
                flick[i] = calm ? 1 : Random.value < .42f ? Random.Range(.02f, .25f) : Random.Range(.75f, 1.05f); flickPhase[i] = calm ? Random.Range(.4f, 1.6f) : Random.Range(.03f, .16f);
            }
            float k = power; if (power > .02f && power < .98f && Prefs.Flashing) k *= Random.value < .35f ? .25f : 1;
            if (bossNear > 0 && Prefs.Flashing && Mathf.PerlinNoise(t * 11, 3) < bossNear * .62f) k *= Random.Range(.1f, .55f);   // the light suffers when a boss is close
            Shader.SetGlobalFloatArray("_BRFlick", flick);
            float b = 1 + Prefs.Brightness;
            Shader.SetGlobalVector("_BRAmbient", new Vector4(look.ambient.r, look.ambient.g, look.ambient.b, 1) * (b * b));
            Shader.SetGlobalVector("_BRMisc", new Vector4(k, data.ceiling, Time.time % 1000, 1));
        }

        void Update()
        {
            power = Mathf.MoveTowards(power, powerTarget, Time.deltaTime * (powerTarget > power ? .8f : 1.6f)); UpdateFlicker();
            var cam = Camera.main; if (!cam) return; var cp = cam.transform.position; bossNear = 0; foreach (var m in MonsterAI.All) if (m && m.kind is MonsterKind.Lineman or MonsterKind.Beast && m.Hostile) bossNear = Mathf.Max(bossNear, 1 - (m.transform.position - cp).magnitude / 15);
            if (Time.time > nextSort)
            {
                nextSort = Time.time + .35f; flickerLamps.Sort((a, b) => (a.pos - cp).sqrMagnitude.CompareTo((b.pos - cp).sqrMagnitude));
                for (int i = 0; i < pool.Count; i++)
                {
                    bool on = i < flickerLamps.Count && (flickerLamps[i].pos - cp).sqrMagnitude < 26 * 26; pool[i].enabled = on; if (!on) continue;
                    pool[i].transform.position = flickerLamps[i].pos + Vector3.down * .06f; pool[i].name = flickerLamps[i].flicker.ToString(); pool[i].color = look.lamp;
                }
            }
            for (int i = 0; i < pool.Count && i < flickerLamps.Count; i++) if (pool[i].enabled) pool[i].intensity = flickerLamps[i].intensity * 5.2f * flick[flickerLamps[i].flicker] * power * (data.ceiling > 4 ? 2.6f : 1);
            if (data.index > 0 && Time.time > nextDistant)
            {
                if (nextDistant > 0) { var a = Random.insideUnitCircle.normalized * Random.Range(12f, 20f); Sfx.Play("distant", cp + new Vector3(a.x, 1, a.y), .7f, 34, .15f); }
                nextDistant = Time.time + Random.Range(18f, 55f);
            }
        }

        /// <summary>Brightness an AI or the sanity system perceives at a position.</summary>
        public float LightAt(Vector3 p) => grid.At(p) * power + grid.EmergencyAt(p) * .8f + (data.index == 6 && Interactable.NearFire(p, 5) ? .5f : 0);
        public bool Sees(Vector3 a, Vector3 b) => !data.Blocked(a.x, a.z, b.x, b.z);
    }
}
