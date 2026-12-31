using System.Collections.Generic;
using UnityEngine;

namespace Backrooms
{
    /// <summary>The two deep levels: Level 3, the Electrical Station (index 4), and Level 5, the Terror Hotel (index 6).</summary>
    public static partial class LevelGenerator
    {
        static bool Reserve(int x, int z, int d) => usedWalls.Add(WallKey(x, z, d));
        static Vector3 In(float yaw, float side, float up, float fwd) => Quaternion.Euler(0, yaw, 0) * new Vector3(side, up, fwd);

        // ------------------------------------------------------------------ Level 3: narrow dark passages between halls full of switchgear
        static void Electrical()
        {
            const int G = 8, S = 4, N = G * S + 1, Traps = 4, Halls = 8; const float Low = 2.5f, Tall = 3.8f;
            L.Alloc(N, N, 2.5f, Low, false); L.wallT = .2f;
            L.themes = new[]
            {
                new Theme { wall = "ConcreteDark", floor = "ConcreteFloor", ceiling = "ConcreteCeiling", wallTile = 4, floorTile = 4, ceilTile = 4 },
                new Theme { wall = "Concrete", floor = "TreadPlate", ceiling = "ConcreteCeiling", wallTile = 4, floorTile = 1, ceilTile = 4 },
                new Theme { wall = "Brick", floor = "ConcreteFloorWet", ceiling = "ConcreteCeiling", wallTile = 2, floorTile = 4, ceilTile = 4 },
            };
            Vector2Int Node(Vector2Int g) => new(2 + g.x * S, 2 + g.y * S);
            var start = new Vector2Int(0, I(2, G - 3)); var links = new List<(Vector2Int a, Vector2Int b)>(); var seen = new HashSet<Vector2Int> { start }; var stack = new Stack<Vector2Int>(); stack.Push(start);
            bool Has(Vector2Int a, Vector2Int b) => links.Contains((a, b)) || links.Contains((b, a));
            void Link(Vector2Int a, Vector2Int b) { if (!Has(a, b)) links.Add(a.x < b.x || a.y < b.y ? (a, b) : (b, a)); }
            while (stack.Count > 0)
            {
                var c = stack.Peek(); var opts = new List<Vector2Int>();
                foreach (var d in LevelData.Dirs) { var n = c + d; if (n.x >= 0 && n.y >= 0 && n.x < G && n.y < G && !seen.Contains(n)) opts.Add(n); }
                if (opts.Count == 0) { stack.Pop(); continue; }
                var t = opts[R.Next(opts.Count)]; Link(c, t); seen.Add(t); stack.Push(t);
            }
            for (int x = 0; x < G; x++) for (int z = 0; z < G; z++) { if (x + 1 < G && P(.22)) Link(new Vector2Int(x, z), new Vector2Int(x + 1, z)); if (z + 1 < G && P(.22)) Link(new Vector2Int(x, z), new Vector2Int(x, z + 1)); }

            // halls: the first four hold a coil, the next three a main switch, the last one only transformers
            var halls = new List<Vector2Int>();
            for (int t = 0; t < 6000 && halls.Count < Halls; t++)
            {
                var c = new Vector2Int(I(1, G - 2), I(0, G - 1)); bool ok = (c - start).magnitude > 1.9f; foreach (var o in halls) if ((o - c).magnitude < (t < 3000 ? 2.2f : 1.3f)) ok = false; if (ok) halls.Add(c);
            }
            // a hall needs at least two ways out, or the hunter could corner people at the lever
            foreach (var h in halls) { int n = 0; foreach (var d in LevelData.Dirs) if (Has(h, h + d)) n++; for (int k = R.Next(4), i = 0; n < 2 && i < 4; i++) { var o = h + LevelData.Dirs[(k + i) & 3]; if (o.x < 0 || o.y < 0 || o.x >= G || o.y >= G || Has(h, o)) continue; Link(h, o); n++; } }
            foreach (var (a, b) in links) { var p = Node(a); var q = Node(b); byte th = (byte)(P(.3) ? 2 : 0); for (int x = p.x; x <= q.x; x++) for (int z = p.y; z <= q.y; z++) { L.open[x, z] = true; L.theme[x, z] = th; } }
            foreach (var h in halls) { var c = Node(h); for (int x = c.x - 1; x <= c.x + 1; x++) for (int z = c.y - 1; z <= c.y + 1; z++) { L.open[x, z] = true; L.ceil[x, z] = Tall; L.theme[x, z] = 1; } }
            Border();
            var sc = Node(start); L.spawn = L.Center(sc.x, sc.y); L.spawnYaw = 90; used.Add(sc); var dist = L.Distances(sc);

            int far = -1; var ec = sc; for (int z = 0; z < G; z++) { var n = Node(new Vector2Int(G - 1, z)); if (dist[n.x, n.y] > far) { far = dist[n.x, n.y]; ec = n; } }
            Reserve(ec.x, ec.y, 0); used.Add(ec); var ew = L.WallPoint(ec.x, ec.y, 0, 0, out float eyaw);
            L.interacts.Add(new InteractDef { kind = Kind.ExitDoor, pos = ew, yaw = eyaw }); L.boxes.Add(new BoxDef { c = ew + new Vector3(-.008f, 1.05f, 0), s = new Vector3(.02f, 2.1f, .95f), material = "Soot" }); Prop("ExitSign", ew + Vector3.up * 2.36f, eyaw, false);
            L.lamps.Add(new Lamp { pos = ew + new Vector3(-.5f, 2.3f, 0), size = Vector2.zero, intensity = .8f, radius = 6, emergency = true }); L.exitZone = new Bounds(L.Center(ec.x, ec.y, 1.3f), new Vector3(2.4f, 2.8f, 2.4f));

            var corners = new[] { new Vector2Int(-1, -1), new Vector2Int(1, 1), new Vector2Int(-1, 1), new Vector2Int(1, -1) };
            for (int i = 0; i < halls.Count; i++)
            {
                var c = Node(halls[i]); var p = L.Center(c.x, c.y); int first = R.Next(4); used.Add(c); bool trap = i < Traps;
                if (trap)
                {
                    Prop("TrapPlate", p, 0, false); Prop("Coil", p + Vector3.up * Tall, F(0, 90), false); var v = c + corners[first]; int d = WallDir(v.x, v.y); used.Add(v);
                    if (d >= 0) { Reserve(v.x, v.y, d); var w = L.WallPoint(v.x, v.y, d, 1.3f, out float yaw); L.interacts.Add(new InteractDef { kind = Kind.Trap, pos = w, yaw = yaw, arg = c.x * 100 + c.y }); }
                }
                else if (i < Traps + 3)
                {
                    var v = c + corners[first]; int d = WallDir(v.x, v.y); used.Add(v);
                    if (d >= 0) { Reserve(v.x, v.y, d); var w = L.WallPoint(v.x, v.y, d, 0, out float yaw); L.interacts.Add(new InteractDef { kind = Kind.Breaker, pos = w + In(yaw, 0, 0, .27f), yaw = yaw }); foreach (float s in new[] { -.92f }) Prop("Cabinet", w + In(yaw, s, 0, .27f), yaw); }
                }
                for (int k = 1; k < 4; k++)
                {
                    var m = c + corners[(first + k) & 3]; used.Add(m); if (trap && k != 1) continue; int d = WallDir(m.x, m.y); if (d < 0) continue; Reserve(m.x, m.y, d); var w = L.WallPoint(m.x, m.y, d, 0, out float yaw);
                    if (k == 1 && !trap || k == 2 && P(.5)) { Prop("Transformer", w + In(yaw, 0, 0, .72f), yaw); foreach (float s in new[] { -.35f, .1f, .55f }) L.tubes.Add(new TubeDef { a = w + In(yaw, -s, 2.38f, .77f), b = w + In(yaw, -s, Tall, .77f), r = .02f, material = "BlackRubber" }); }
                    else for (int j = -1; j <= 1; j++) if (Mathf.Abs(j) < 2 && P(.85)) Prop("Cabinet", w + In(yaw, j * .78f * 1.0f, 0, .27f), yaw, true, .84f);
                }
                foreach (float s in new[] { -1f, 1f }) { if (!trap && s > 0) continue; var lp = p + new Vector3(trap ? s * 2.5f : 0, Tall - .3f, trap ? s * 1.2f : 0); L.lamps.Add(new Lamp { pos = lp, size = new Vector2(.22f, 1.25f), intensity = trap ? .55f : .95f, radius = 7.5f, flicker = P(.35) ? (byte)I(1, 8) : (byte)0, material = "LampCold" }); Prop("LampTube", lp + Vector3.up * .485f, 90, false); }
            }

            // bundles of cable run along every passage, thick on one wall, thin on the other
            foreach (var (a, b) in links)
            {
                bool ax = b.x > a.x; var p = Node(a); var q = Node(b); Vector3 A = L.Center(p.x, p.y), B = L.Center(q.x, q.y), dir = ax ? Vector3.right : Vector3.forward, side = ax ? Vector3.forward : Vector3.right; float half = L.C * .5f - L.wallT * .5f; bool ra = halls.Contains(a), rb = halls.Contains(b);
                Vector3 a1 = A + dir * (ra ? L.C * 1.5f + .1f : half), b1 = B - dir * (rb ? L.C * 1.5f + .1f : half); float s0 = P(.5) ? 1 : -1; int n = I(4, 7);
                for (int i = 0; i < n; i++)
                {
                    float r = F(.018f, .045f), y = Low - .22f - i * .1f, off = half - r - F(.02f, .06f); string m = P(.7) ? "BlackRubber" : P(.5) ? "PipeMetal" : "PaintRed"; Vector3 u = side * s0 * off, last = a1 + u + Vector3.up * y; int seg = 6; float sag = F(.02f, .13f);
                    for (int k = 1; k <= seg; k++) { float t = k / (float)seg; var np = Vector3.Lerp(a1, b1, t) + u + Vector3.up * (y - Mathf.Abs(Mathf.Sin(t * Mathf.PI * 2)) * sag); L.tubes.Add(new TubeDef { a = last, b = np, r = r, material = m }); last = np; }
                    foreach (var e in new[] { a1, b1 }) L.tubes.Add(new TubeDef { a = e + side * s0 * (half + .05f) + Vector3.up * y, b = e + u + Vector3.up * y, r = r * 1.05f, material = m });
                }
                for (int k = 0; k <= 2; k++) { var t = Vector3.Lerp(a1, b1, k * .5f) + side * s0 * (half - .02f); L.boxes.Add(new BoxDef { c = t + Vector3.up * (Low - .24f - n * .05f), s = (ax ? new Vector3(.05f, n * .1f + .1f, .04f) : new Vector3(.04f, n * .1f + .1f, .05f)), material = "DarkMetal" }); }
                L.tubes.Add(new TubeDef { a = a1 - side * s0 * (half - .16f) + Vector3.up * (Low - .13f), b = b1 - side * s0 * (half - .16f) + Vector3.up * (Low - .13f), r = .09f, material = P(.5) ? "RustMetal" : "PipeMetal" });
                // torn wires hanging into the way
                for (int i = I(0, 2); i > 0; i--) { var h = Vector3.Lerp(a1, b1, F(.2f, .8f)) + side * F(-.5f, .5f); float len = F(.35f, .8f); var mid = h + new Vector3(F(-.08f, .08f), Low - len * .6f, F(-.08f, .08f)); L.tubes.Add(new TubeDef { a = h + Vector3.up * Low, b = mid, r = .012f, material = "BlackRubber" }); L.tubes.Add(new TubeDef { a = mid, b = mid + new Vector3(F(-.12f, .12f), -len * .4f, F(-.12f, .12f)), r = .01f, material = "BlackRubber" }); }
                var c = (A + B) * .5f;
                bool home = (c - L.spawn).magnitude < 9; if (P(.55) || home) { L.lamps.Add(new Lamp { pos = c + Vector3.up * (Low - .06f), size = ax ? new Vector2(1.25f, .2f) : new Vector2(.2f, 1.25f), intensity = home ? 1.15f : F(.65f, 1), radius = 8.5f, flicker = !home && P(.4) ? (byte)I(1, 8) : (byte)0, material = "LampCold" }); }
                else L.darkSpots.Add(c);
            }

            bool Hall(int x, int z) => L.ceil[x, z] > 3; bool Way(int x, int z) => !Hall(x, z) && HasWall(x, z);
            foreach (var c in Spread(dist, 8, 4, 8, Way)) { int d = WallDir(c.x, c.y); Reserve(c.x, c.y, d); var p = L.WallPoint(c.x, c.y, d, 0, out float yaw); L.interacts.Add(new InteractDef { kind = Kind.LockedDoor, pos = p, yaw = yaw }); }
            foreach (var c in Spread(dist, 12, 3, 5, Way)) { int d = WallDir(c.x, c.y); Reserve(c.x, c.y, d); var p = L.WallPoint(c.x, c.y, d, 0, out float yaw); if (P(.7)) Prop("Cabinet", p + In(yaw, 0, 0, .27f), yaw); else Prop("FuseBox", p + Vector3.up * 1.4f, yaw, false); }
            foreach (var c in Spread(dist, 8, 3, 7)) OnFloor(Kind.Almond, c); foreach (var c in Spread(dist, 9, 3, 6)) OnFloor(Kind.Battery, c); foreach (var c in Spread(dist, 5, 4, 8)) OnFloor(Kind.Medkit, c); foreach (var c in Spread(dist, 6, 3, 7)) OnFloor(Kind.Glowstick, c);
            int note = 10; foreach (var c in Spread(dist, 3, 2, 8)) OnFloor(Kind.Note, c, note++);
            for (int i = 0; i < 10; i++) { int x = R.Next(N), z = R.Next(N); if (FreeCell(x, z)) WallProp("Siren", x, z, 2.05f); }
            foreach (var c in Spread(dist, 8, 3, 5)) Prop(P(.5) ? "Toolbox" : P(.5) ? "Barrel" : "CardboardBox", L.Center(c.x, c.y) + new Vector3(P(.5) ? .7f : -.7f, 0, P(.5) ? .7f : -.7f), F(0, 360));
            for (int i = 0; i < 50; i++) { int x = R.Next(N), z = R.Next(N); if (FreeCell(x, z)) WallDecal("Decal_Leak", x, z, 1.35f, new Vector2(F(.8f, 1.5f), 2.1f), new Color(.8f, .7f, .6f, F(.4f, .9f))); }
            for (int i = 0; i < 9; i++) { int x = R.Next(N), z = R.Next(N); if (FreeCell(x, z)) WallDecal(P(.5) ? "Decal_Handprints" : "Decal_Scratches", x, z, 1.4f, Vector2.one, new Color(.05f, .04f, .04f, .85f)); }
        }

        // ------------------------------------------------------------------ Level 5: lobby, room floors, ballroom, and the boiler room behind it
        class Suite { public RectInt r; public Vector2Int door, into; public int dir; }   // dir: from the room back to the corridor
        const byte TWay = 0, TRoom = 1, TLobby = 2, TBall = 3, TBoiler = 4;
        static void Hotel()
        {
            const int W = 37, H = 40; const float Low = 2.9f, High = 5.4f, Boil = 4.3f;
            L.Alloc(W, H, 2.4f, Low, false); L.wallT = .2f;
            L.themes = new[]
            {
                new Theme { wall = "WallpaperHotel", floor = "CarpetHotel", ceiling = "PlasterCeiling", trim = "TrimDark", wallTile = 2, floorTile = 2, ceilTile = 2.4f },
                new Theme { wall = "WallpaperRed", floor = "WoodFloor", ceiling = "PlasterCeiling", trim = "TrimDark", wallTile = 2, floorTile = 1.4f, ceilTile = 2.4f },
                new Theme { wall = "WallpaperHotel", floor = "MarbleFloor", ceiling = "PlasterCeiling", trim = "TrimDark", wallTile = 2, floorTile = 2, ceilTile = 2.4f },
                new Theme { wall = "WallpaperRed", floor = "WoodFloor", ceiling = "PlasterCeiling", trim = "TrimDark", wallTile = 2, floorTile = 1.4f, ceilTile = 2.4f },
                new Theme { wall = "Brick", floor = "TunnelFloorWet", ceiling = "TunnelConcrete", wallTile = 2, floorTile = 3, ceilTile = 3 },
            };
            var lobby = new RectInt(13, 0, 11, 9); var ball = new RectInt(13, 20, 11, 8); var boiler = new RectInt(12, 31, 13, 8); var ways = new List<Vector2Int>();
            void Carve(RectInt r, byte th, float ceil) { foreach (var p in r.allPositionsWithin) { L.open[p.x, p.y] = true; L.theme[p.x, p.y] = th; L.ceil[p.x, p.y] = ceil; if (th == TWay && !ways.Contains(p)) ways.Add(p); } }
            int xa = I(5, 7), xb = I(29, 31), zm = I(11, 13); void Way(int x0, int z0, int x1, int z1) { for (int x = x0; x <= x1; x++) for (int z = z0; z <= z1; z++) if (!L.open[x, z]) Carve(new RectInt(x, z, 1, 1), TWay, Low); }
            Carve(lobby, TLobby, High); Carve(ball, TBall, High); Carve(boiler, TBoiler, Boil);
            Way(xa, 4, 12, 4); Way(24, 4, xb, 4); Way(xa, zm, xb, zm); Way(18, 9, 18, 19); Way(xa, 24, 12, 24); Way(24, 24, xb, 24); Way(xa, 29, xb, 29); Way(18, 28, 18, 30); Way(xa, 4, xa, 34); Way(xb, 4, xb, 34); if (P(.5)) Way(xa, 17, 18, 17); else Way(18, 17, xb, 17);

            // rooms are packed along both sides of every corridor
            var order = new List<(Vector2Int c, int d)>(); foreach (var c in ways) for (int d = 0; d < 4; d++) order.Add((c, d)); for (int i = order.Count - 1; i > 0; i--) { int j = R.Next(i + 1); (order[i], order[j]) = (order[j], order[i]); }
            var suites = new List<Suite>();
            foreach (var (c, d) in order)
            {
                if (suites.Count >= 34) break; var f = LevelData.Dirs[d]; var n = c + f; if (!L.In(n.x, n.y) || L.open[n.x, n.y] || (c.x == 18 && c.y > 27)) continue; var s = new Vector2Int(Mathf.Abs(f.y), Mathf.Abs(f.x)); int w = P(.55) ? 3 : 2, dp = P(.6) ? 3 : 2, o = R.Next(w);
                var p0 = n - s * o; var p1 = p0 + s * (w - 1) + f * (dp - 1); var r = new RectInt(Mathf.Min(p0.x, p1.x), Mathf.Min(p0.y, p1.y), Mathf.Abs(p1.x - p0.x) + 1, Mathf.Abs(p1.y - p0.y) + 1); bool ok = true;
                foreach (var p in r.allPositionsWithin) if (!L.In(p.x, p.y) || L.open[p.x, p.y]) { ok = false; break; } if (!ok) continue;
                Carve(r, TRoom, Low); suites.Add(new Suite { r = r, door = n, into = f, dir = (d + 2) & 3 });
            }
            Border();
            foreach (var s in suites) { foreach (var p in s.r.allPositionsWithin) for (int d = 0; d < 4; d++) if (!s.r.Contains(p + LevelData.Dirs[d])) L.SetEdge(p.x, p.y, d, Edge.Wall); }
            foreach (var s in suites) { L.SetEdge(s.door.x, s.door.y, s.dir, Edge.Door); Reserve(s.door.x, s.door.y, s.dir); }
            var spawn = new Vector2Int(18, 1); L.spawn = L.Center(18, 1); L.spawnYaw = 0; for (int x = 17; x < 20; x++) for (int z = 0; z < 4; z++) used.Add(new Vector2Int(x, z));

            // the way down: a steel door, three furnaces, and the exit
            L.SetEdge(18, 30, 1, Edge.Door); Reserve(18, 30, 1); L.interacts.Add(new InteractDef { kind = Kind.BoilerDoor, pos = new Vector3(18.5f * L.C, 0, 31 * L.C), yaw = 180 });
            foreach (int x in new[] { 14, 18, 22 })
            {
                Reserve(x, 38, 1); used.Add(new Vector2Int(x, 38)); used.Add(new Vector2Int(x, 37)); var p = L.WallPoint(x, 38, 1, 0, out float yaw); var at = p + In(yaw, 0, 0, .98f); L.interacts.Add(new InteractDef { kind = Kind.Furnace, pos = at, yaw = yaw });
                L.tubes.Add(new TubeDef { a = at + In(yaw, 0, 2.7f, -.5f), b = at + In(yaw, 0, Boil, -.5f), r = .17f, material = "PipeMetal" });
            }
            foreach (float z in new[] { 32.2f, 34.6f, 36.4f }) L.tubes.Add(new TubeDef { a = new Vector3(12.1f * L.C, 3.9f, z * L.C), b = new Vector3(24.9f * L.C, 3.9f, z * L.C), r = F(.08f, .16f), material = P(.5) ? "RustMetal" : "Insulation" });
            Boiler(L.Center(13, 32), Boil); Boiler(L.Center(23, 32), Boil); used.Add(new Vector2Int(13, 32)); used.Add(new Vector2Int(23, 32));
            Reserve(24, 34, 0); var ew = L.WallPoint(24, 34, 0, 0, out float eyaw); L.interacts.Add(new InteractDef { kind = Kind.ExitDoor, pos = ew, yaw = eyaw }); L.boxes.Add(new BoxDef { c = ew + new Vector3(-.008f, 1.05f, 0), s = new Vector3(.02f, 2.1f, .95f), material = "Soot" }); Prop("ExitSign", ew + Vector3.up * 2.4f, eyaw, false); L.exitZone = new Bounds(L.Center(24, 34, 1.3f), new Vector3(2.3f, 2.8f, 2.3f));
            L.lamps.Add(new Lamp { pos = ew + new Vector3(-.5f, 2.3f, 0), size = Vector2.zero, intensity = .8f, radius = 6, emergency = true });
            foreach (int x in new[] { 14, 18, 22 }) L.lamps.Add(new Lamp { pos = L.Center(x, 36, 3.6f), size = new Vector2(.22f, 1.25f), intensity = 1.6f, radius = 15, flicker = x == 22 ? (byte)3 : (byte)0, material = "LampOrange" }); for (int x = 12; x < 25; x++) for (int z = 31; z < 39; z++) if (x is 12 or 24) used.Add(new Vector2Int(x, z));

            // lobby and ballroom
            void Grand(RectInt r, float lamp) { foreach (int k in new[] { r.x + 3, r.x + 7 }) { var p = new Vector3((k + .5f) * L.C, High, (r.y + r.height * .5f) * L.C); Prop("Chandelier", p, F(0, 45), false, 1.7f); L.lamps.Add(new Lamp { pos = p + Vector3.down * 1.35f, size = new Vector2(.03f, .03f), intensity = lamp * 1.7f, radius = 17, material = "LampHotel" }); } }
            Grand(lobby, .8f); Grand(ball, .8f);
            foreach (var r in new[] { lobby, ball }) foreach (int x in new[] { r.x + 2, r.x + 9 }) foreach (int z in new[] { r.y + 2, r.yMax - 2 }) L.pillars.Add(new Pillar { pos = new Vector2(x * L.C, z * L.C), half = .24f, material = "Marble", height = High });
            { Reserve(15, 8, 1); Reserve(14, 8, 1); Reserve(16, 8, 1); var p = L.WallPoint(15, 8, 1, 0, out float yaw); Prop("Reception", p + In(yaw, 0, 0, 1.3f), yaw); for (int x = 14; x < 17; x++) used.Add(new Vector2Int(x, 8)); }
            foreach (var (x, z, yaw) in new[] { (15, 6, 100f), (15, 5, 70f), (21, 6, 250f), (21, 7, 285f) }) { Prop("Armchair", L.Center(x, z), yaw + F(-15, 15)); used.Add(new Vector2Int(x, z)); }
            Prop("Piano", L.Center(21, 21) + new Vector3(0, 0, .2f), 215); used.Add(new Vector2Int(21, 21)); used.Add(new Vector2Int(22, 21)); used.Add(new Vector2Int(21, 22)); used.Add(new Vector2Int(20, 21));
            for (int i = 0; i < 7; i++) { var c = new Vector2Int(I(14, 22), I(22, 26)); if (!FreeCell(c.x, c.y) || c.x is 17 or 18 or 19 || c.y == 24) continue; used.Add(c); Prop("FoldingChair", L.Center(c.x, c.y), F(0, 360), true, 1, 0, P(.4) ? 90 : 0); }
            foreach (var (x, z) in new[] { (13, 0), (23, 0), (13, 20), (13, 27), (23, 27), (23, 8) }) { Prop("Plant", L.Center(x, z) + new Vector3(x == 13 ? -.6f : .6f, 0, z is 0 or 20 ? -.6f : .6f), F(0, 360)); used.Add(new Vector2Int(x, z)); }

            var dist = L.Distances(spawn);
            void Hearth(int x, int z, int d) { if (!usedWalls.Add(WallKey(x, z, d))) return; used.Add(new Vector2Int(x, z)); L.interacts.Add(new InteractDef { kind = Kind.Fireplace, pos = L.WallPoint(x, z, d, 0, out float yaw), yaw = yaw }); }
            Hearth(13, 6, 2); Hearth(23, 2, 0); Hearth(13, 22, 2); Hearth(23, 26, 0);
            bool Corridor(int x, int z) => L.theme[x, z] == TWay && z < 30 && HasWall(x, z);
            foreach (var c in Spread(dist, 5, 6, 9, Corridor)) { int d = WallDir(c.x, c.y); if (d >= 0) Hearth(c.x, c.y, d); }

            // furniture; a lamp still burns in eight rooms, four of them hold a key
            var rooms5 = new List<Suite>(suites); rooms5.Sort((a, b) => dist[b.door.x, b.door.y].CompareTo(dist[a.door.x, a.door.y])); var lit = new List<Suite>(); float apart = 14;
            for (int g = 0; g < 14 && lit.Count < 8; g++, apart *= .8f) for (int t = 0; t < 60 && lit.Count < 8; t++) { var s = rooms5[R.Next(rooms5.Count)]; bool ok = !lit.Contains(s) && dist[s.door.x, s.door.y] > 7; foreach (var o in lit) if ((o.door - s.door).magnitude < apart) ok = false; if (ok) lit.Add(s); }
            int number = 500;
            foreach (var s in suites)
            {
                number += I(1, 3); DoorNumber(s, number); int li = lit.IndexOf(s); used.Add(s.door); int w = s.into.x != 0 ? s.r.height : s.r.width, dp = s.into.x != 0 ? s.r.width : s.r.height; var side = new Vector2Int(Mathf.Abs(s.into.y), Mathf.Abs(s.into.x)); var origin = new Vector2Int(s.into.x < 0 ? s.r.xMax - 1 : s.r.x, s.into.y < 0 ? s.r.yMax - 1 : s.r.y);
                int back = (s.dir + 2) & 3, bl = R.Next(w); var bc = origin + side * bl + s.into * (dp - 1); if (bc == s.door) bc = origin + side * ((bl + 1) % w) + s.into * (dp - 1);
                Reserve(bc.x, bc.y, back); used.Add(bc); var wp = L.WallPoint(bc.x, bc.y, back, 0, out float yaw); float sg = P(.5) ? 1 : -1; { var o = In(yaw, sg, 0, 0); if (!s.r.Contains(bc + new Vector2Int(Mathf.RoundToInt(o.x), Mathf.RoundToInt(o.z)))) sg = -sg; }   // the nightstand stands on the open side of the bed
                Prop("Bed", wp + In(yaw, -.25f * sg, 0, 1.08f), yaw + F(-2, 2)); var ns = wp + In(yaw, .8f * sg, 0, .24f); Prop("Nightstand", ns, yaw);
                if (li is >= 0 and < 4) L.interacts.Add(new InteractDef { kind = Kind.Key, pos = ns + In(yaw, -.1f, .605f, .1f), yaw = yaw + F(-30, 30), arg = li });
                if (li >= 0) L.lamps.Add(new Lamp { pos = new Vector3(s.r.center.x * L.C, Low, s.r.center.y * L.C), size = new Vector2(.36f, .36f), intensity = .85f, radius = 7, material = "LampHotel" });
                var free = new List<Vector2Int>(); foreach (var p in s.r.allPositionsWithin) if (!used.Contains(p) && HasWall(p.x, p.y)) free.Add(p);
                if (free.Count > 0) { var p = free[R.Next(free.Count)]; free.Remove(p); used.Add(p); int d = WallDir(p.x, p.y); Reserve(p.x, p.y, d); var q = L.WallPoint(p.x, p.y, d, 0, out float y2); Prop("Wardrobe", q + In(y2, 0, 0, .3f), y2); }
                if (free.Count > 0 && P(.6)) { var p = free[R.Next(free.Count)]; used.Add(p); Prop("Armchair", L.Center(p.x, p.y) + new Vector3(F(-.4f, .4f), 0, F(-.4f, .4f)), F(0, 360)); }
                if (li >= 4) { var p = origin + side * R.Next(w); L.interacts.Add(new InteractDef { kind = li switch { 4 => Kind.Medkit, 5 => Kind.Medkit, 6 => Kind.Almond, _ => Kind.Battery }, pos = ns + In(yaw, -.1f, .605f, .1f), yaw = yaw }); }
                if (P(.7)) WallProp("Painting", bc.x, bc.y, 1.65f);
            }

            // corridors: lamps, sconces, locked doors, portraits
            foreach (var c in ways)
            {
                if (c.y > 30 && c.x != 18) { if (c.y == 34) L.darkSpots.Add(L.Center(c.x, c.y)); continue; }
                if ((c.x + c.y) % 3 == 0 && P(.72)) L.lamps.Add(new Lamp { pos = L.Center(c.x, c.y, Low), size = new Vector2(.3f, .3f), intensity = F(.7f, 1), radius = 8.5f, flicker = P(.16) ? (byte)I(1, 8) : (byte)0, material = "LampHotel" });
            }
            foreach (var c in Spread(dist, 16, 3, 4, Corridor)) { int d = WallDir(c.x, c.y); if (d < 0) continue; Reserve(c.x, c.y, d); var p = L.WallPoint(c.x, c.y, d, 0, out float yaw); L.interacts.Add(new InteractDef { kind = Kind.LockedDoor, pos = p, yaw = yaw }); used.Remove(c); }
            foreach (var c in ways) if (c.y < 31 && !used.Contains(c)) { if (P(.34)) WallProp("Painting", c.x, c.y, 1.62f); else if (P(.45)) WallProp("Sconce", c.x, c.y, 1.75f); }
            for (int i = 0; i < 18; i++) { var r = P(.5) ? lobby : ball; int x = P(.5) ? r.x : r.xMax - 1, z = I(r.y, r.yMax - 1); WallProp(P(.5) ? "Painting" : "Sconce", x, z, 1.8f); }
            bool Ok(int x, int z) => L.theme[x, z] != TBoiler && z < 30;
            foreach (var c in Spread(dist, 6, 5, 8, Ok)) OnFloor(Kind.Almond, c); foreach (var c in Spread(dist, 5, 5, 8, Ok)) OnFloor(Kind.Battery, c); foreach (var c in Spread(dist, 3, 6, 9, Ok)) OnFloor(Kind.Medkit, c); foreach (var c in Spread(dist, 4, 4, 8, Ok)) OnFloor(Kind.Glowstick, c);
            foreach (var p in boiler.allPositionsWithin) used.Add(p); for (int z = 28; z < 31; z++) used.Add(new Vector2Int(18, z));   // nothing people need may lie behind the locked door
            int note = 13; foreach (var c in Spread(dist, 3, 2, 9, Ok)) OnFloor(Kind.Note, c, note++);
            foreach (var c in Spread(dist, 5, 4, 7, (x, z) => L.theme[x, z] == TWay && z < 30)) Prop(P(.5) ? "Plant" : "Trolley", L.Center(c.x, c.y) + new Vector3(P(.5) ? .75f : -.75f, 0, P(.5) ? .75f : -.75f), F(0, 360), true, .85f);
            for (int i = 0; i < 26; i++) { int x = R.Next(W), z = R.Next(30); if (FreeCell(x, z)) WallDecal("Decal_Mold", x, z, F(.5f, 2f), Vector2.one * F(.8f, 1.7f), new Color(1, 1, 1, F(.3f, .7f)), null, F(0, 360)); }
            for (int i = 0; i < 8; i++) { int x = R.Next(W), z = R.Next(30); if (FreeCell(x, z)) WallDecal(P(.5) ? "Decal_Scratches" : "Decal_Handprints", x, z, F(1f, 1.6f), Vector2.one * F(.7f, 1.1f), new Color(.12f, .06f, .2f, .85f)); }
        }

        /// <summary>Three brass digits on the corridor wall beside a room door.</summary>
        static void DoorNumber(Suite s, int n)
        {
            var c = s.door + LevelData.Dirs[s.dir]; int d = (s.dir + 2) & 3; var p = L.WallPoint(c.x, c.y, d, 1.62f, out float yaw); var rot = Quaternion.Euler(0, yaw, 0);
            for (int i = 0; i < 3; i++) { int k = i == 0 ? n / 100 : i == 1 ? n / 10 % 10 : n % 10; L.decals.Add(new DecalDef { material = "Decal_Digits", pos = p + rot * new Vector3(-.82f - i * .085f, 0, .006f), normal = rot * Vector3.forward, up = Vector3.up, size = new Vector2(.1f, .13f), uv = new Rect((k % 5 + 1) / 5f, k < 5 ? .5f : 0, -.2f, .5f), tint = new Color(.75f, .55f, .22f, 1) }); }
        }
    }
}
