using System.Collections.Generic;
using UnityEngine;

namespace Backrooms
{
    /// <summary>Deterministic layouts for the lobby (0), Level 0 (1), Level 1 (2) and Level 2 (3). The deeper levels are in LevelGenerator.Deep.cs and LevelGenerator.Studio.cs.</summary>
    public static partial class LevelGenerator
    {
        static System.Random R;
        static LevelData L;
        static HashSet<Vector2Int> used;
        static HashSet<(int, int, int)> usedWalls;

        static float F(float a, float b) => a + (float)R.NextDouble() * (b - a);
        static int I(int a, int b) => R.Next(a, b + 1);
        static bool P(double p) => R.NextDouble() < p;

        public static LevelData Generate(int index, int seed, int players = 1)
        {
            R = new System.Random(seed * 7919 + index * 104729);
            L = new LevelData { index = index, seed = seed };
            used = new HashSet<Vector2Int>(); usedWalls = new HashSet<(int, int, int)>();
            switch (index)
            {
                case 1: Lobby0(); break;
                case 2: Habitable(); break;
                case 3: PipeDreams(); break;
                case 4: Electrical(); break;
                case 5: Studio(); break;
                case 6: Hotel(); break;
                default: ManilaRoom(); break;
            }
            if (index > 0) Altar(); return L;
        }

        /// <summary>One bring-back button per level, on a free wall away from the arrival. Comes last, so it never displaces anything.</summary>
        static void Altar() { var c = L.CellOf(L.spawn); foreach (var a in Spread(L.Distances(c), 1, 8, 1, HasWall)) OnWall(Kind.Altar, a, 1.2f); }

        // ------------------------------------------------------------------ helpers
        static void Border()
        {
            for (int x = 0; x < L.W; x++) for (int z = 0; z < L.H; z++)
                for (int d = 0; d < 4; d++)
                {
                    var n = new Vector2Int(x, z) + LevelData.Dirs[d];
                    if (L.open[x, z] && !L.IsOpen(n.x, n.y)) L.SetEdge(x, z, d, Edge.Wall);
                }
        }

        static void Connect(Vector2Int from)
        {
            for (int guard = 0; guard < 4000; guard++)
            {
                var dist = L.Distances(from);
                var cand = new List<(Vector2Int c, int d)>();
                for (int x = 0; x < L.W; x++) for (int z = 0; z < L.H; z++)
                {
                    if (!L.open[x, z] || L.pit[x, z] || dist[x, z] >= 0) continue;
                    for (int d = 0; d < 4; d++)
                    {
                        var n = new Vector2Int(x, z) + LevelData.Dirs[d];
                        if (L.IsOpen(n.x, n.y) && !L.pit[n.x, n.y] && dist[n.x, n.y] >= 0) cand.Add((new Vector2Int(x, z), d));
                    }
                }
                if (cand.Count == 0) return;
                var pick = cand[R.Next(cand.Count)];
                L.SetEdge(pick.c.x, pick.c.y, pick.d, P(.5) ? Edge.Door : Edge.Open);
            }
        }

        static bool FreeCell(int x, int z) => L.IsOpen(x, z) && !L.pit[x, z] && !used.Contains(new Vector2Int(x, z));

        /// <summary>Random reachable cells kept apart from each other and from the spawn.</summary>
        static List<Vector2Int> Spread(int[,] dist, int count, int minFromSpawn, float apart, System.Func<int, int, bool> ok = null)
        {
            var res = new List<Vector2Int>();
            for (int relax = 0; relax < 12 && res.Count < count; relax++)
            {
                for (int t = 0; t < 900 && res.Count < count; t++)
                {
                    int x = R.Next(L.W), z = R.Next(L.H);
                    if (!FreeCell(x, z) || dist[x, z] < minFromSpawn || (ok != null && !ok(x, z))) continue;
                    var c = new Vector2Int(x, z); bool far = true;
                    foreach (var o in res) if ((o - c).magnitude < apart) { far = false; break; }
                    if (!far) continue;
                    res.Add(c); used.Add(c);
                }
                apart *= .7f; minFromSpawn = minFromSpawn * 3 / 4;
            }
            return res;
        }

        static int WallDir(int x, int z)
        {
            int s = R.Next(4);
            for (int i = 0; i < 4; i++)
            {
                int d = (s + i) & 3;
                if (L.GetEdge(x, z, d) == Edge.Wall && !usedWalls.Contains(WallKey(x, z, d))) return d;
            }
            return -1;
        }
        // both sides of a wall share one key, so nothing is mounted back to back on the exit wall
        static (int, int, int) WallKey(int x, int z, int d) => d switch { 0 => (x + 1, z, 0), 2 => (x, z, 0), 1 => (x, z + 1, 1), _ => (x, z, 1) };
        static bool HasWall(int x, int z) => WallDir(x, z) >= 0;

        static void OnWall(Kind k, Vector2Int c, float y, int arg = 0)
        {
            int d = WallDir(c.x, c.y); usedWalls.Add(WallKey(c.x, c.y, d));
            var p = L.WallPoint(c.x, c.y, d, y, out float yaw);
            L.interacts.Add(new InteractDef { kind = k, pos = p, yaw = yaw, arg = arg });
        }

        static void OnFloor(Kind k, Vector2Int c, int arg = 0)
        {
            var p = L.Center(c.x, c.y) + new Vector3(F(-.3f, .3f), 0, F(-.3f, .3f)) * L.C;
            L.interacts.Add(new InteractDef { kind = k, pos = p, yaw = F(0, 360), arg = arg });
        }

        static void Prop(string n, Vector3 p, float yaw = 0, bool solid = true, float s = 1, float pitch = 0, float roll = 0) =>
            L.props.Add(new PropDef { name = n, pos = p, euler = new Vector3(pitch, yaw, roll), scale = s, solid = solid });

        static void WallProp(string n, int x, int z, float y)
        {
            int d = WallDir(x, z); if (d < 0) return;
            usedWalls.Add(WallKey(x, z, d));
            Prop(n, L.WallPoint(x, z, d, y, out float yaw), yaw, false);
        }

        static void WallDecal(string m, int x, int z, float y, Vector2 size, Color tint, Rect? uv = null, float roll = 0, float side = 0)
        {
            int d = WallDir(x, z); if (d < 0) return;
            var p = L.WallPoint(x, z, d, y, out float yaw);
            var rot = Quaternion.Euler(0, yaw, 0);
            L.decals.Add(new DecalDef { material = m, pos = p + rot * new Vector3(side, 0, .006f), normal = rot * Vector3.forward, up = rot * Quaternion.Euler(0, 0, roll) * Vector3.up, size = size, uv = uv ?? new Rect(0, 0, 1, 1), tint = tint });
        }

        // ------------------------------------------------------------------ lobby: the Manila Room
        static void ManilaRoom()
        {
            L.Alloc(4, 4, 2.2f, 2.9f, true);
            L.themes = new[] { new Theme { wall = "ManilaWall", floor = "WoodFloor", ceiling = "CeilingTile", trim = "DoorWood", wallTile = 2, floorTile = 1.4f, ceilTile = 1.2f } };
            Border();
            float m = 4.4f;
            L.lamps.Add(new Lamp { pos = new Vector3(m, 2.9f, m), size = new Vector2(.6f, 1.2f), intensity = 1.15f, radius = 9, material = "LampWarm" });
            L.spawn = new Vector3(m, 0, 2.2f); L.spawnYaw = 0;
            L.boxes.Add(new BoxDef { c = new Vector3(m, .74f, m + .4f), s = new Vector3(1.5f, .05f, 1.5f), material = "DoorWood", solid = true });
            L.boxes.Add(new BoxDef { c = new Vector3(m, .37f, m + .4f), s = new Vector3(.18f, .72f, .18f), material = "DoorWood", solid = true });
            Prop("FoldingChair", new Vector3(m - 1.3f, 0, m + .5f), 95); Prop("FoldingChair", new Vector3(m + 1.3f, 0, m + .3f), 262);
            Prop("CardboardBox", new Vector3(.8f, 0, .8f), 12); Prop("CardboardBox", new Vector3(1.4f, 0, .75f), -8);
            Prop("Flashlight", new Vector3(m + .35f, .8f, m + .1f), 40, false); Prop("AlmondWater", new Vector3(m - .3f, .765f, m + .7f), 0, false);
            L.interacts.Add(new InteractDef { kind = Kind.StartDoor, pos = new Vector3(m, 0, 8.7f), yaw = 180 });
            Prop("HotelDoor", new Vector3(.1f, 0, m), 90, false); Prop("HotelDoor", new Vector3(8.7f, 0, m), 270, false); Prop("HotelDoor", new Vector3(m, 0, .1f), 0, false);
            L.interacts.Add(new InteractDef { kind = Kind.Note, pos = new Vector3(m + .1f, .772f, m + .8f), yaw = 15, arg = 0 });
        }

        // ------------------------------------------------------------------ Level 0
        static readonly List<RectInt> rooms = new();
        static void Lobby0()
        {
            const int N = 40;
            L.Alloc(N, N, 2.4f, 2.75f, true);
            L.themes = new[]
            {
                new Theme { wall = "Wallpaper", floor = "Carpet", ceiling = "CeilingTile", trim = "Trim", wallTile = 2, floorTile = 1.5f, ceilTile = 1.2f },
                new Theme { wall = "WallpaperRed", floor = "CarpetRed", ceiling = "CeilingTile", trim = "TrimDark", wallTile = 2, floorTile = 1.5f, ceilTile = 1.2f },
                new Theme { wall = "WallpaperStained", floor = "CarpetWet", ceiling = "CeilingTile", trim = "Trim", wallTile = 2, floorTile = 1.5f, ceilTile = 1.2f },
            };
            Border();
            rooms.Clear(); Split(new RectInt(0, 0, N, N), 0);
            var mid = new Vector2Int(N / 2, N / 2);

            // free-standing partitions that lead nowhere
            for (int x = 1; x < N; x++) for (int z = 1; z < N; z++)
            {
                if (P(.045)) { int len = I(1, 3); for (int i = 0; i < len && z + i < N; i++) if (L.ex[x, z + i] == 0) L.ex[x, z + i] = (byte)Edge.Wall; }
                if (P(.045)) { int len = I(1, 3); for (int i = 0; i < len && x + i < N; i++) if (L.ez[x + i, z] == 0) L.ez[x + i, z] = (byte)Edge.Wall; }
                if (P(.05) && L.ex[x, z] == 0) L.ex[x, z] = (byte)(P(.5) ? Edge.StubLow : Edge.StubHigh);
            }

            // two unlit zones with stained walls
            var dark = new List<Vector2Int>();
            for (int i = 0; i < 2; i++)
            {
                Vector2Int c; int g = 0;
                do c = new Vector2Int(I(6, N - 7), I(6, N - 7)); while (g++ < 200 && ((c - mid).magnitude < 11 || (dark.Count > 0 && (c - dark[0]).magnitude < 16)));
                dark.Add(c);
                L.darkSpots.Add(L.Center(c.x, c.y));
            }
            bool Dark(int x, int z) { foreach (var d in dark) if ((new Vector2(x - d.x, z - d.y)).magnitude < 5.2f) return true; return false; }
            for (int x = 0; x < N; x++) for (int z = 0; z < N; z++) if (Dark(x, z)) L.theme[x, z] = 2;

            RectInt Place(int w, int h)
            {
                for (int g = 0; ; g++)
                {
                    var r = new RectInt(I(2, N - w - 3), I(2, N - h - 3), w, h); bool ok = true;
                    foreach (var p in r.allPositionsWithin) if ((p - mid).magnitude < 7 || L.theme[p.x, p.y] != 0 || L.pit[p.x, p.y]) { ok = false; break; }
                    if (ok || g > 400) return r;
                }
            }
            void Clear(RectInt r, Edge edge)
            {
                foreach (var p in r.allPositionsWithin) for (int d = 0; d < 4; d++)
                    if (r.Contains(p + LevelData.Dirs[d])) L.SetEdge(p.x, p.y, d, Edge.Open);
                    else if (edge != Edge.Open) L.SetEdge(p.x, p.y, d, edge);
            }

            // red room: closed box with a single doorway
            var red = Place(4, 3); Clear(red, Edge.Wall);
            foreach (var p in red.allPositionsWithin) { L.theme[p.x, p.y] = 1; used.Add(p); }
            L.SetEdge(red.x + 1, red.y, 3, Edge.Door);

            // grid of pits with walkways between them
            var pits = Place(7, 7); Clear(pits, Edge.Open);
            foreach (var p in pits.allPositionsWithin) { used.Add(p); if (((p.x - pits.x) & 1) == 1 && ((p.y - pits.y) & 1) == 1) L.pit[p.x, p.y] = true; }

            // pillar halls
            for (int k = 0; k < 3; k++)
            {
                var r = Place(I(5, 7), I(5, 7)); Clear(r, Edge.Open);
                for (int x = r.x + 1; x < r.xMax; x++) for (int z = r.y + 1; z < r.yMax; z++)
                    L.pillars.Add(new Pillar { pos = new Vector2(x * L.C, z * L.C), half = .26f, material = "Wallpaper", height = L.ceiling });
            }

            // arrival clearing
            Clear(new RectInt(mid.x - 2, mid.y - 2, 4, 4), Edge.Open);
            Connect(mid);
            L.spawn = L.Center(mid.x, mid.y); L.spawnYaw = I(0, 3) * 90;
            for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) used.Add(mid + new Vector2Int(x, z));

            // lamps on the 0.6 m ceiling grid
            for (int x = 0; x < N; x++) for (int z = 0; z < N; z++)
            {
                if (L.theme[x, z] == 2) continue;
                bool isRed = L.theme[x, z] == 1;
                bool slot = ((x & 1) == 0 && (z % 2) == 0) || P(.05);
                if (!slot || (!isRed && P(.1)) || L.pit[x, z]) continue;
                byte fl = P(.07) ? (byte)I(1, 8) : P(.04) ? (byte)9 : (byte)0;
                L.lamps.Add(new Lamp { pos = new Vector3(x * L.C + .9f + (P(.5) ? .6f : 0), L.ceiling, z * L.C + 1.2f), size = new Vector2(.6f, 1.2f), intensity = isRed ? .55f : F(.9f, 1.1f), radius = 8.5f, flicker = fl, material = "Lamp" });
            }

            var dist = L.Distances(mid);
            bool Wallish(int x, int z) => HasWall(x, z) && L.theme[x, z] != 1;
            var boxesAt = Spread(dist, 3, 13, 15, Wallish);
            for (int i = 0; i < boxesAt.Count; i++) OnWall(Kind.FuseBox, boxesAt[i], 1.35f, i);
            // the thin wall needs open floor on both sides
            var exit = Spread(dist, 1, 15, 1, (x, z) => { int d = WallDir(x, z); if (d < 0) return false; var n = new Vector2Int(x, z) + LevelData.Dirs[d]; return L.IsOpen(n.x, n.y) && L.theme[x, z] == 0; });
            foreach (var c in exit)
            {
                int d = -1;
                for (int i = 0; i < 4; i++) { var n = c + LevelData.Dirs[i]; if (L.GetEdge(c.x, c.y, i) == Edge.Wall && L.IsOpen(n.x, n.y) && !usedWalls.Contains(WallKey(c.x, c.y, i))) { d = i; break; } }
                if (d < 0) continue;
                usedWalls.Add(WallKey(c.x, c.y, d)); L.SetEdge(c.x, c.y, d, Edge.Exit);
                var p = L.WallPoint(c.x, c.y, d, 0, out float yaw);
                var wall = p + Quaternion.Euler(0, yaw, 0) * Vector3.back * L.wallT * .5f;
                L.interacts.Add(new InteractDef { kind = Kind.NoClip, pos = wall, yaw = yaw });
                L.exitZone = new Bounds(wall + Vector3.up * 1.4f, new Vector3(2.2f, 2.8f, 2.2f));
            }
            foreach (var c in Spread(dist, 5, 7, 9)) OnFloor(Kind.Fuse, c);
            foreach (var c in Spread(dist, 9, 4, 6)) OnFloor(Kind.Almond, c);
            foreach (var c in Spread(dist, 7, 4, 6)) OnFloor(Kind.Battery, c);
            foreach (var c in Spread(dist, 4, 6, 9)) OnFloor(Kind.Medkit, c);
            foreach (var c in Spread(dist, 6, 3, 6)) OnFloor(Kind.Glowstick, c);
            int note = 1; foreach (var c in Spread(dist, 3, 3, 9)) OnFloor(Kind.Note, c, note++);

            // sockets, vents, a few abandoned pieces of furniture
            for (int i = 0; i < 90; i++) { int x = R.Next(N), z = R.Next(N); if (FreeCell(x, z)) WallProp("Outlet", x, z, .32f); }
            for (int i = 0; i < 14; i++) { int x = R.Next(N), z = R.Next(N); if (FreeCell(x, z)) WallProp("Vent", x, z, 2.35f); }
            foreach (var c in Spread(dist, 9, 4, 5)) Prop(P(.5) ? "OfficeChair" : "FoldingChair", L.Center(c.x, c.y), F(0, 360), true, 1, 0, P(.3) ? 90 : 0);
            foreach (var c in Spread(dist, 4, 5, 8)) Prop("OfficeDesk", L.Center(c.x, c.y), I(0, 3) * 90 + F(-9, 9));
            for (int i = 0; i < 26; i++) { int x = R.Next(N), z = R.Next(N); if (FreeCell(x, z)) WallDecal("Decal_Mold", x, z, F(.5f, 2f), Vector2.one * F(.8f, 1.7f), new Color(1, 1, 1, F(.35f, .8f)), null, F(0, 360)); }
            for (int i = 0; i < 7; i++) { int x = R.Next(N), z = R.Next(N); if (FreeCell(x, z)) WallDecal(P(.5) ? "Decal_Scratches" : "Decal_Handprints", x, z, F(1f, 1.6f), Vector2.one * F(.7f, 1.1f), new Color(.35f, .2f, .12f, .8f)); }
        }

        static void Split(RectInt r, int depth)
        {
            int big = Mathf.Max(r.width, r.height);
            if (big < 5 || (big < 11 && P(.3)) || Mathf.Min(r.width, r.height) < 2) { rooms.Add(r); return; }
            bool vertical = r.width == r.height ? P(.5) : r.width > r.height;
            int span = vertical ? r.width : r.height, cut = I(2, span - 2), len = vertical ? r.height : r.width;
            int i = 0; bool wall = P(.75);
            while (i < len)
            {
                int run = wall ? I(2, 6) : I(1, depth < 3 ? 3 : 2); bool door = !wall && P(.35);
                for (int k = 0; k < run && i < len; k++, i++)
                {
                    Edge e = wall ? Edge.Wall : door ? Edge.Door : Edge.Open;
                    if (vertical) L.ex[r.x + cut, r.y + i] = (byte)e; else L.ez[r.x + i, r.y + cut] = (byte)e;
                }
                wall = !wall;
            }
            if (vertical) { Split(new RectInt(r.x, r.y, cut, r.height), depth + 1); Split(new RectInt(r.x + cut, r.y, r.width - cut, r.height), depth + 1); }
            else { Split(new RectInt(r.x, r.y, r.width, cut), depth + 1); Split(new RectInt(r.x, r.y + cut, r.width, r.height - cut), depth + 1); }
        }

        // ------------------------------------------------------------------ Level 1
        static void Habitable()
        {
            const int W = 52, H = 40; const float Hall = 5.6f, Low = 2.7f;
            L.Alloc(W, H, 2f, Hall, true);
            L.wallT = .24f;
            L.themes = new[]
            {
                new Theme { wall = "Concrete", floor = "ConcreteFloorWet", ceiling = "ConcreteCeiling", trim = null, wallTile = 4, floorTile = 4, ceilTile = 4 },
                new Theme { wall = "Concrete", floor = "ConcreteFloor", ceiling = "ConcreteCeiling", trim = "ConcreteDark", wallTile = 4, floorTile = 4, ceilTile = 4 },
            };
            // freight elevator cab carved into the east wall
            for (int x = W - 2; x < W; x++) for (int z = 0; z < H; z++) L.open[x, z] = false;
            int ez = I(12, H - 14);
            for (int x = W - 2; x < W; x++) for (int z = ez; z < ez + 2; z++) { L.open[x, z] = true; L.ceil[x, z] = 2.9f; L.theme[x, z] = 1; used.Add(new Vector2Int(x, z)); }
            Border();
            float doorX = (W - 2) * L.C, midZ = (ez + 1) * L.C;
            foreach (int s in new[] { -1, 1 }) L.boxes.Add(new BoxDef { c = new Vector3(doorX, Hall / 2, midZ + s * 1.65f), s = new Vector3(.24f, Hall, .7f), material = "Concrete", solid = true });
            L.boxes.Add(new BoxDef { c = new Vector3(doorX, (Hall + 2.6f) / 2, midZ), s = new Vector3(.24f, Hall - 2.6f, 2.6f), material = "Concrete", solid = true });
            L.interacts.Add(new InteractDef { kind = Kind.Elevator, pos = new Vector3(doorX, 0, midZ), yaw = 270 });
            L.interacts.Add(new InteractDef { kind = Kind.Keypad, pos = new Vector3(doorX - .12f, 1.35f, midZ - 1.7f), yaw = 270 });
            L.exitZone = new Bounds(new Vector3(doorX + 2.1f, 1.4f, midZ), new Vector3(3.6f, 2.8f, 3.8f));
            L.lamps.Add(new Lamp { pos = new Vector3(doorX + 2, 2.9f, midZ), size = new Vector2(.6f, 1.2f), intensity = .9f, radius = 7, emergency = true, material = "LampWarm" });
            for (int x = W - 7; x < W - 2; x++) for (int z = ez - 2; z < ez + 4; z++) used.Add(new Vector2Int(x, z));

            // corridor blocks: tight, low, brighter and safer than the halls
            var blocks = new[] { new RectInt(4, 4, 15, 12), new RectInt(4, 23, 15, 13), new RectInt(26, 4, 15, 12), new RectInt(26, 23, 15, 13) };
            foreach (var b in blocks) Block(b, Low);
            Connect(new Vector2Int(22, 19));

            // columns every 8 m
            for (int x = 4; x < W - 2; x += 4) for (int z = 4; z < H; z += 4)
            {
                bool inside = false; foreach (var b in blocks) if (x >= b.x && x <= b.xMax && z >= b.y && z <= b.yMax) inside = true;
                if (inside || (x > W - 8 && Mathf.Abs(z - ez - 1) < 3)) continue;
                L.pillars.Add(new Pillar { pos = new Vector2(x * L.C, z * L.C), half = .42f, material = "Concrete", height = Hall });
                L.boxes.Add(new BoxDef { c = new Vector3(x * L.C, .55f, z * L.C), s = new Vector3(.87f, 1.1f, .87f), material = "PaintYellow", solid = false });
            }
            bool InBlock(int x, int z) => L.ceil[x, z] < 3 && x < W - 2;

            var spawn = new Vector2Int(2, 19); L.spawn = L.Center(spawn.x, spawn.y); L.spawnYaw = 90;
            for (int x = 0; x < 5; x++) for (int z = 17; z < 22; z++) used.Add(new Vector2Int(x, z));
            var dist = L.Distances(spawn);

            for (int x = 2; x < W - 2; x += 4) for (int z = 2; z < H; z += 4)
            {
                if (InBlock(x, z) || InBlock(Mathf.Min(x + 1, W - 3), z)) continue;
                if (P(.16)) continue;
                byte fl = P(.12) ? (byte)I(1, 8) : (byte)0;
                var p = new Vector3(x * L.C, 4.75f, z * L.C);
                L.lamps.Add(new Lamp { pos = p, size = new Vector2(.22f, 1.25f), intensity = F(1.7f, 2.2f), radius = 13, flicker = fl, material = "LampCold" });
                Prop("LampTube", p + Vector3.up * .485f, 90, false);
                foreach (float s in new[] { -.5f, .5f }) L.tubes.Add(new TubeDef { a = p + new Vector3(0, .1f, s), b = new Vector3(p.x, Hall, p.z + s), r = .008f, material = "DarkMetal" });
            }
            foreach (var b in blocks) for (int x = b.x; x < b.xMax; x += 2) for (int z = b.y; z < b.yMax; z += 3)
                if (P(.62)) L.lamps.Add(new Lamp { pos = L.Center(x, z, Low), size = new Vector2(.22f, 1.25f), intensity = .85f, radius = 7, flicker = P(.12) ? (byte)I(1, 8) : (byte)0, material = "LampCold" });

            // services under the ceiling
            for (int i = 0; i < 9; i++)
            {
                bool alongX = i < 5; float o = alongX ? (i * 8 + 5.2f) * L.C * .97f : (4.6f + (i - 5) * 13) * L.C; float r = F(.07f, .2f);
                string m = P(.5) ? "PipeMetal" : "RustMetal";
                L.tubes.Add(alongX ? new TubeDef { a = new Vector3(.2f, 5.2f - r, o), b = new Vector3(doorX - .2f, 5.2f - r, o), r = r, material = m }
                                   : new TubeDef { a = new Vector3(o, 5f - r, .2f), b = new Vector3(o, 5f - r, H * L.C - .2f), r = r, material = m });
            }

            // four painted digits; the order is given by the roman-style tally above each one
            L.code = I(1000, 9999);
            var digitCells = Spread(dist, 4, 8, 17, (x, z) => HasWall(x, z));
            for (int i = 0; i < digitCells.Count; i++) OnWall(Kind.Digit, digitCells[i], 1.65f, i * 10 + L.code / (int)Mathf.Pow(10, 3 - i) % 10);
            foreach (var c in Spread(dist, 1, 16, 1, (x, z) => !InBlock(x, z))) L.interacts.Add(new InteractDef { kind = Kind.Generator, pos = L.Center(c.x, c.y), yaw = I(0, 3) * 90 });

            foreach (var c in Spread(dist, 15, 4, 6, (x, z) => !InBlock(x, z)))
            {
                var p = L.Center(c.x, c.y); float yaw = F(-20, 20);
                L.interacts.Add(new InteractDef { kind = Kind.Crate, pos = p, yaw = yaw, arg = R.Next(1000) });
                if (P(.6)) Prop("Pallet", p + new Vector3(1.2f, 0, .2f), yaw);
                if (P(.5)) Prop("CardboardBox", p + new Vector3(F(-.4f, .4f), 0, 1.05f), F(0, 90));
            }
            foreach (var c in Spread(dist, 4, 4, 8, InBlock)) OnFloor(Kind.Almond, c);
            foreach (var c in Spread(dist, 3, 4, 8, InBlock)) OnFloor(Kind.Battery, c);
            foreach (var c in Spread(dist, 2, 4, 8, InBlock)) OnFloor(Kind.Medkit, c);
            int note = 4; foreach (var c in Spread(dist, 3, 4, 9)) OnFloor(Kind.Note, c, note++);
            foreach (var c in Spread(dist, 12, 3, 5, (x, z) => !InBlock(x, z) && HasWall(x, z)))
            {
                int d = WallDir(c.x, c.y); var p = L.WallPoint(c.x, c.y, d, 0, out float yaw);
                Prop("MetalShelf", p + Quaternion.Euler(0, yaw, 0) * new Vector3(0, 0, .3f), yaw);
            }
            foreach (var c in Spread(dist, 16, 3, 4, (x, z) => !InBlock(x, z)))
                for (int i = I(1, 3); i > 0; i--) Prop("Barrel", L.Center(c.x, c.y) + new Vector3(i * .62f - 1.2f, 0, F(-.3f, .3f)), F(0, 360));
            foreach (var c in Spread(dist, 4, 3, 8, (x, z) => !InBlock(x, z))) Prop("Trolley", L.Center(c.x, c.y), F(0, 360));
            for (int i = 0; i < 40; i++) { int x = R.Next(W - 2), z = R.Next(H); if (FreeCell(x, z)) WallDecal("Decal_Leak", x, z, InBlock(x, z) ? 1.7f : F(2f, 4.4f), new Vector2(F(.8f, 1.6f), F(1.6f, 2.2f)), new Color(1, 1, 1, F(.4f, .9f))); }
            for (int i = 0; i < 6; i++) { int x = R.Next(W - 2), z = R.Next(H); if (FreeCell(x, z)) WallDecal(P(.5) ? "Decal_Handprints" : "Decal_Scratches", x, z, 1.4f, Vector2.one, new Color(.25f, .07f, .05f, .8f)); }
        }

        static void Block(RectInt b, float low)
        {
            foreach (var p in b.allPositionsWithin)
            {
                L.ceil[p.x, p.y] = low; L.theme[p.x, p.y] = 1;
                for (int d = 0; d < 4; d++) if (!b.Contains(p + LevelData.Dirs[d])) L.SetEdge(p.x, p.y, d, Edge.Wall);
            }
            // corridors every third line, rooms between them
            for (int x = b.x; x < b.xMax; x++) for (int z = b.y; z < b.yMax; z++)
            {
                int lx = (x - b.x) % 5, lz = (z - b.y) % 4;
                if (lx == 0 && x > b.x) L.ex[x, z] = (byte)Edge.Wall;
                if (lx == 1) L.ex[x, z] = (byte)(P(.22) ? Edge.Door : Edge.Wall);
                if (lz == 0 && z > b.y) L.ez[x, z] = (byte)(lx == 0 ? Edge.Open : Edge.Wall);
                if (lz == 1 && z > b.y + 1 && lx != 0) L.ez[x, z] = (byte)(P(.25) ? Edge.Door : Edge.Wall);
                if (lx == 0 && lz == 0) { L.ex[x, z] = (byte)(x == b.x ? Edge.Wall : Edge.Open); L.ex[x + 1, z] = (byte)Edge.Open; }
                if (lz == 0 && lx != 0 && lx != 1) L.ex[x, z] = (byte)Edge.Open;
            }
            // two to three signed doors to the hall
            for (int i = 0; i < 4; i++)
            {
                int d = i; int x = d == 0 ? b.xMax - 1 : d == 2 ? b.x : b.x + I(0, 2) * 5, z = d == 1 ? b.yMax - 1 : d == 3 ? b.y : b.y + I(0, 2) * 4;
                x = Mathf.Min(x, b.xMax - 1); z = Mathf.Min(z, b.yMax - 1);
                L.SetEdge(x, z, d, Edge.Door); usedWalls.Add(WallKey(x, z, d));
                var dv = LevelData.Dirs[d]; var face = L.Center(x, z) + new Vector3(dv.x, 0, dv.y) * (L.C * .5f + L.wallT * .5f);
                Prop("ExitSign", face + Vector3.up * 2.65f, d switch { 0 => 90, 1 => 0, 2 => 270, _ => 180 }, false);
                L.lamps.Add(new Lamp { pos = face + new Vector3(dv.x, 0, dv.y) * .35f + Vector3.up * 2.65f, size = Vector2.zero, intensity = .8f, radius = 6, emergency = true });
            }
        }

        // ------------------------------------------------------------------ Level 2
        static void PipeDreams()
        {
            const int G = 10, S = 4; int N = G * S + 1; const float Low = 2.55f, Tall = 4.3f;
            L.Alloc(N, N, 2.3f, Low, false);
            L.wallT = .16f;
            L.themes = new[]
            {
                new Theme { wall = "TunnelConcrete", floor = "TunnelFloorWet", ceiling = "TunnelConcrete", wallTile = 3, floorTile = 3, ceilTile = 3 },
                new Theme { wall = "Brick", floor = "TunnelFloorWet", ceiling = "TunnelConcrete", wallTile = 2, floorTile = 3, ceilTile = 3 },
            };
            Vector2Int Node(int gx, int gz) => new(2 + gx * S, 2 + gz * S);
            int GN = G; // nodes 0..G-1 fit inside N
            var link = new HashSet<(Vector2Int, Vector2Int)>();
            var seen = new HashSet<Vector2Int>(); var stack = new Stack<Vector2Int>();
            var start = new Vector2Int(0, GN / 2); stack.Push(start); seen.Add(start);
            void Link(Vector2Int a, Vector2Int b) { link.Add(a.x < b.x || a.y < b.y ? (a, b) : (b, a)); }
            while (stack.Count > 0)
            {
                var c = stack.Peek(); var opts = new List<Vector2Int>();
                foreach (var d in LevelData.Dirs) { var n = c + d; if (n.x >= 0 && n.y >= 0 && n.x < GN && n.y < GN && !seen.Contains(n)) opts.Add(n); }
                if (opts.Count == 0) { stack.Pop(); continue; }
                var t = opts[R.Next(opts.Count)]; Link(c, t); seen.Add(t); stack.Push(t);
            }
            for (int x = 0; x < GN; x++) for (int z = 0; z < GN; z++)
            {
                if (x + 1 < GN && P(.3)) Link(new Vector2Int(x, z), new Vector2Int(x + 1, z));
                if (z + 1 < GN && P(.3)) Link(new Vector2Int(x, z), new Vector2Int(x, z + 1));
            }
            var links = new List<(Vector2Int a, Vector2Int b)>(link);
            links.Sort((p, q) => (p.a.x * 1000 + p.a.y * 10 + (p.b.x - p.a.x)).CompareTo(q.a.x * 1000 + q.a.y * 10 + (q.b.x - q.a.x)));
            foreach (var (a, b) in links)
            {
                var p = Node(a.x, a.y); var q = Node(b.x, b.y); byte th = (byte)(P(.25) ? 1 : 0);
                for (int x = p.x; x <= q.x; x++) for (int z = p.y; z <= q.y; z++) { L.open[x, z] = true; L.theme[x, z] = th; }
            }

            // machine rooms: four valves, plus two spare halls; the exit chamber lies opposite the arrival
            var roomNodes = new List<Vector2Int>();
            for (int t = 0; t < 4000 && roomNodes.Count < 7; t++)
            {
                var c = new Vector2Int(I(1, GN - 2), I(0, GN - 1)); bool ok = (c - start).magnitude > 2.5f && !(c.x > GN - 3 && Mathf.Abs(c.y - GN / 2) < 2);
                foreach (var o in roomNodes) if ((o - c).magnitude < (t < 2500 ? 2.7f : 1.5f)) ok = false;
                if (ok) roomNodes.Add(c);
            }
            foreach (var rn in roomNodes)
            {
                var c = Node(rn.x, rn.y);
                for (int x = c.x - 1; x <= c.x + 1; x++) for (int z = c.y - 1; z <= c.y + 1; z++) if (L.In(x, z)) { L.open[x, z] = true; L.ceil[x, z] = Tall; L.theme[x, z] = 1; }
            }
            Border();
            var sc = Node(start.x, start.y); L.spawn = L.Center(sc.x, sc.y); L.spawnYaw = 90; used.Add(sc);
            var dist = L.Distances(sc);
            int far = -1; Vector2Int ec = sc;
            for (int z = 0; z < GN; z++) { var n = Node(GN - 1, z); if (dist[n.x, n.y] > far && !roomNodes.Contains(new Vector2Int(GN - 1, z))) { far = dist[n.x, n.y]; ec = n; } }
            // the exit sits on the east wall of the farthest node
            L.open[ec.x, ec.y] = true;
            usedWalls.Add(WallKey(ec.x, ec.y, 0)); used.Add(ec);
            var exitWall = L.WallPoint(ec.x, ec.y, 0, 0, out float eyaw);
            L.interacts.Add(new InteractDef { kind = Kind.ExitDoor, pos = exitWall, yaw = eyaw });
            Prop("ExitSign", exitWall + Vector3.up * 2.36f, eyaw, false);
            L.lamps.Add(new Lamp { pos = exitWall + new Vector3(-.5f, 2.3f, 0), size = Vector2.zero, intensity = .8f, radius = 6, emergency = true });
            L.exitZone = new Bounds(L.Center(ec.x, ec.y, 1.3f), new Vector3(2.2f, 2.8f, 2.2f));

            for (int i = 0; i < roomNodes.Count; i++)
            {
                var c = Node(roomNodes[i].x, roomNodes[i].y); var p = L.Center(c.x, c.y);
                // machine in one corner, valve on a wall that survived the corridors
                var corners = new[] { new Vector2Int(-1, -1), new Vector2Int(1, 1), new Vector2Int(-1, 1), new Vector2Int(1, -1) };
                int vi = R.Next(4);
                if (i < 4)
                {
                    var v = c + corners[vi]; int d = WallDir(v.x, v.y); used.Add(v);
                    if (d >= 0) { usedWalls.Add(WallKey(v.x, v.y, d)); var wp = L.WallPoint(v.x, v.y, d, 1.2f, out float yaw); L.interacts.Add(new InteractDef { kind = Kind.Valve, pos = wp, yaw = yaw, arg = i });
                        Prop("Gauge", wp + Quaternion.Euler(0, yaw, 0) * new Vector3(.55f, .4f, 0), yaw, false); }
                }
                for (int k = 1; k < 4; k++)
                {
                    var m = c + corners[(vi + k) & 3]; if (!FreeCell(m.x, m.y)) continue; var mp = L.Center(m.x, m.y);
                    if (k == 1) Boiler(mp, Tall); else if (P(.6)) { Prop("Barrel", mp + new Vector3(.3f, 0, .2f), F(0, 360)); Prop("Barrel", mp + new Vector3(-.35f, 0, .3f), F(0, 360)); } else Prop("Toolbox", mp, F(0, 360));
                    used.Add(m);
                }
                L.lamps.Add(new Lamp { pos = p + Vector3.up * (Tall - .35f), size = new Vector2(.22f, 1.25f), intensity = 1.35f, radius = 9, flicker = P(.3) ? (byte)I(1, 8) : (byte)0, material = "LampOrange" });
                Prop("LampTube", p + Vector3.up * (Tall + .135f), 90, false);
            }

            // pipes and lamps along every tunnel
            int jets = 0;
            foreach (var (a, b) in links)
            {
                bool alongX = b.x > a.x; var p = Node(a.x, a.y); var q = Node(b.x, b.y);
                Vector3 A = L.Center(p.x, p.y), B = L.Center(q.x, q.y), dir = alongX ? Vector3.right : Vector3.forward, side = alongX ? Vector3.forward : Vector3.right;
                float half = L.C * .5f - L.wallT * .5f;
                string m1 = P(.5) ? "PipeMetal" : "RustMetal", m2 = P(.4) ? "Insulation" : P(.5) ? "PaintedGreen" : "PipeMetal";
                bool ra = roomNodes.Contains(a), rb = roomNodes.Contains(b);
                Vector3 a1 = A + dir * (ra ? L.C * 1.5f : half), b1 = B - dir * (rb ? L.C * 1.5f : half);
                // ceiling mains run through the junctions
                foreach (var (o, r, y, m) in new[] { (-.55f, .13f, .16f, m1), (-.25f, .08f, .12f, m2), (.62f, .1f, .14f, m2) })
                    L.tubes.Add(new TubeDef { a = A + side * o + Vector3.up * (Low - y), b = B + side * o + Vector3.up * (Low - y), r = r, material = m });
                // wall pipes bend back into the wall at both ends
                foreach (var (s, y, r, m) in new[] { (-1f, 1.95f, .07f, m1), (-1f, .32f, .1f, m2), (1f, .28f, .06f, m1), (1f, 2.0f, .035f, "BlackRubber"), (1f, 2.08f, .03f, "BlackRubber") })
                {
                    if (P(.18)) continue;
                    float off = half - r - .05f; Vector3 u = side * s * off + Vector3.up * y, w = side * s * (half + .05f) + Vector3.up * y;
                    Vector3 s0 = a1 + dir * .22f, s1 = b1 - dir * .22f;
                    L.tubes.Add(new TubeDef { a = s0 + u, b = s1 + u, r = r, material = m });
                    L.tubes.Add(new TubeDef { a = s0 + w, b = s0 + u - side * s * r, r = r * 1.02f, material = m }); L.tubes.Add(new TubeDef { a = s1 + w, b = s1 + u - side * s * r, r = r * 1.02f, material = m });
                    if (r > .05f) for (float t = .9f; t < (s1 - s0).magnitude - .5f; t += 2.6f) L.tubes.Add(new TubeDef { a = s0 + u + dir * t, b = s0 + u + dir * (t + .06f), r = r + .025f, material = "DarkMetal" });
                }
                var mid = (A + B) * .5f;
                if (P(.66))
                {
                    bool orange = P(.45);
                    L.lamps.Add(new Lamp { pos = mid + Vector3.up * (Low - .3f), size = alongX ? new Vector2(1.25f, .2f) : new Vector2(.2f, 1.25f), intensity = F(.75f, 1.05f), radius = 7.5f, flicker = P(.22) ? (byte)I(1, 8) : (byte)0, material = orange ? "LampOrange" : "LampCold" });
                    Prop("LampTube", mid + Vector3.up * (Low + .185f), alongX ? 0 : 90, false);
                }
                else L.darkSpots.Add(mid);
                if (jets < 9 && P(.2) && (mid - L.spawn).magnitude > 12 && !ra && !rb)
                {
                    L.interacts.Add(new InteractDef { kind = Kind.SteamJet, pos = mid + side * (half - .1f) + Vector3.up * 1.1f, yaw = alongX ? 180 : 270, arg = jets % 4 }); jets++;
                    used.Add(L.CellOf(mid)); used.Add(L.CellOf(mid) + (alongX ? Vector2Int.right : Vector2Int.up)); used.Add(L.CellOf(mid) - (alongX ? Vector2Int.right : Vector2Int.up));
                }
            }

            bool Tunnel(int x, int z) => L.ceil[x, z] < 3;
            foreach (var c in Spread(dist, 9, 4, 8, HasWall))
            { int d = WallDir(c.x, c.y); usedWalls.Add(WallKey(c.x, c.y, d)); var p = L.WallPoint(c.x, c.y, d, 0, out float yaw); L.interacts.Add(new InteractDef { kind = Kind.LockedDoor, pos = p, yaw = yaw }); }
            foreach (var c in Spread(dist, 8, 3, 7)) OnFloor(Kind.Almond, c);
            foreach (var c in Spread(dist, 7, 3, 7)) OnFloor(Kind.Battery, c);
            foreach (var c in Spread(dist, 4, 5, 9)) OnFloor(Kind.Medkit, c);
            foreach (var c in Spread(dist, 5, 3, 7)) OnFloor(Kind.Glowstick, c);
            int note = 7; foreach (var c in Spread(dist, 3, 3, 9)) OnFloor(Kind.Note, c, note++);
            foreach (var c in Spread(dist, 10, 3, 5, Tunnel)) Prop(P(.4) ? "Toolbox" : P(.5) ? "CardboardBox" : "Barrel", L.Center(c.x, c.y) + new Vector3(P(.5) ? .62f : -.62f, 0, P(.5) ? .62f : -.62f), F(0, 360));
            for (int i = 0; i < 60; i++) { int x = R.Next(N), z = R.Next(N); if (FreeCell(x, z)) WallDecal("Decal_Leak", x, z, 1.4f, new Vector2(F(.8f, 1.6f), 2.1f), new Color(1, .9f, .8f, F(.4f, .9f))); }
        }

        static void Boiler(Vector3 p, float tall)
        {
            L.tubes.Add(new TubeDef { a = p + Vector3.up * .15f, b = p + Vector3.up * 2.5f, r = .8f, material = "PaintedGreen" });
            foreach (float y in new[] { .4f, 1.3f, 2.2f }) L.tubes.Add(new TubeDef { a = p + Vector3.up * y, b = p + Vector3.up * (y + .07f), r = .83f, material = "DarkMetal" });
            L.tubes.Add(new TubeDef { a = p + Vector3.up * 2.45f, b = p + Vector3.up * tall, r = .2f, material = "RustMetal" });
            L.tubes.Add(new TubeDef { a = p + new Vector3(.45f, 2.4f, .2f), b = p + new Vector3(.45f, tall, .2f), r = .09f, material = "PipeMetal" });
            L.boxes.Add(new BoxDef { c = p + Vector3.up * .08f, s = new Vector3(1.75f, .16f, 1.75f), material = "ConcreteDark", solid = false });
            L.boxes.Add(new BoxDef { c = p + Vector3.up * 1.25f, s = new Vector3(1.45f, 2.5f, 1.45f), material = null, solid = true });
        }
    }
}
