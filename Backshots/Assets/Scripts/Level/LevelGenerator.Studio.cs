using System.Collections.Generic;
using UnityEngine;

namespace Backrooms
{
    /// <summary>Level 4, the Video Shoot (index 5): casting rooms and black stages, and a black leather couch wherever one fits.</summary>
    public static partial class LevelGenerator
    {
        const int Rm = 4;   // cells along one side of a room
        static void Studio()
        {
            const int GX = 6, GZ = 5, W = GX * Rm, H = GZ * Rm, Reels = 5; const float Low = 3, High = 4.4f;
            L.Alloc(W, H, 2.6f, Low, true); L.wallT = .2f;
            L.themes = new[]
            {
                new Theme { wall = "ManilaWall", floor = "CarpetRed", ceiling = "CeilingTile", trim = "TrimDark", wallTile = 2, floorTile = 2, ceilTile = 1.2f },
                new Theme { wall = "FoamWall", floor = "ConcreteDark", ceiling = "ConcreteDark", wallTile = 2, floorTile = 4, ceilTile = 4 },
                new Theme { wall = "WallpaperRed", floor = "WoodFloor", ceiling = "PlasterCeiling", trim = "TrimDark", wallTile = 2, floorTile = 1.4f, ceilTile = 2.4f },
            };
            Border();

            // rooms: a random tree plus many short cuts, so there is always a second way out of the picture
            var start = new Vector2Int(0, I(1, GZ - 2)); var links = new Dictionary<(Vector2Int, Vector2Int), int>(); var seen = new HashSet<Vector2Int> { start }; var stack = new Stack<Vector2Int>(); stack.Push(start);
            bool Inside(Vector2Int r) => r.x >= 0 && r.y >= 0 && r.x < GX && r.y < GZ; (Vector2Int, Vector2Int) Pair(Vector2Int a, Vector2Int b) => a.x < b.x || a.y < b.y ? (a, b) : (b, a);
            void Link(Vector2Int a, Vector2Int b) => links.TryAdd(Pair(a, b), P(.42) ? 0 : 1);   // 0 = door, 1 = wide opening
            while (stack.Count > 0)
            {
                var c = stack.Peek(); var opts = new List<Vector2Int>(); foreach (var d in LevelData.Dirs) if (Inside(c + d) && !seen.Contains(c + d)) opts.Add(c + d);
                if (opts.Count == 0) { stack.Pop(); continue; } var t = opts[R.Next(opts.Count)]; Link(c, t); seen.Add(t); stack.Push(t);
            }
            for (int x = 0; x < GX; x++) for (int z = 0; z < GZ; z++)
            {
                var r = new Vector2Int(x, z); foreach (var d in new[] { LevelData.Dirs[0], LevelData.Dirs[1] }) if (Inside(r + d) && P(.36)) Link(r, r + d);
            }
            for (int x = 0; x < GX; x++) for (int z = 0; z < GZ; z++)
            {
                var r = new Vector2Int(x, z); int n = 0; foreach (var d in LevelData.Dirs) if (links.ContainsKey(Pair(r, r + d))) n++; for (int k = R.Next(4), i = 0; n < 2 && i < 4; i++) { var o = r + LevelData.Dirs[(k + i) & 3]; if (!Inside(o) || links.ContainsKey(Pair(r, o))) continue; Link(r, o); n++; }
            }
            // what stands in a room: 0 casting set, 1 lounge, 2 waiting room, 3 couch store, 4 video village. Sets and the store are black stages, some with a high ceiling
            var kind = new int[GX, GZ]; var order = new List<Vector2Int>(); for (int x = 0; x < GX; x++) for (int z = 0; z < GZ; z++) order.Add(new Vector2Int(x, z)); for (int i = order.Count - 1; i > 0; i--) { int j = R.Next(i + 1); (order[i], order[j]) = (order[j], order[i]); }
            var mix = new[] { 0, 1, 2, 0, 3, 0, 1, 4 }; for (int i = 0; i < order.Count; i++) kind[order[i].x, order[i].y] = mix[i % mix.Length]; kind[start.x, start.y] = 2;
            foreach (var r in order)
            {
                int k = kind[r.x, r.y]; byte th = k switch { 0 => (byte)(P(.6) ? 1 : 2), 1 => (byte)(P(.6) ? 2 : 0), 2 => 0, _ => 1 }; float h = th == 1 && P(.6) ? High : Low; for (int x = 0; x < Rm; x++) for (int z = 0; z < Rm; z++) { L.theme[r.x * Rm + x, r.y * Rm + z] = th; L.ceil[r.x * Rm + x, r.y * Rm + z] = h; }
            }
            for (int x = 0; x < GX; x++) for (int z = 0; z < GZ; z++) for (int d = 0; d < 2; d++)
            {
                var r = new Vector2Int(x, z); var o = r + LevelData.Dirs[d]; if (!Inside(o)) continue; int has = links.TryGetValue((r, o), out int t) ? t : -1, at = has == 1 ? 1 : I(1, Rm - 2);
                for (int i = 0; i < Rm; i++) { int cx = d == 0 ? x * Rm + Rm - 1 : x * Rm + i, cz = d == 0 ? z * Rm + i : z * Rm + Rm - 1; bool open = has == 0 && i == at || has == 1 && (i is 1 or 2); L.SetEdge(cx, cz, d, !open ? Edge.Wall : has == 0 ? Edge.Door : Edge.Open); if (!open) continue; Reserve(cx, cz, d); used.Add(new Vector2Int(cx, cz)); used.Add(new Vector2Int(cx, cz) + LevelData.Dirs[d]); }
            }

            var sc = new Vector2Int(start.x * Rm + 1, start.y * Rm + 1); L.spawn = L.Center(sc.x, sc.y) + new Vector3(1.3f, 0, 1.3f); L.spawnYaw = 90; for (int x = 0; x < 2; x++) for (int z = 0; z < 2; z++) used.Add(sc + new Vector2Int(x, z)); var dist = L.Distances(sc);

            // the emergency exit is in the last column, as far away as possible
            int far = -1; var ec = sc; for (int z = 0; z < GZ; z++) for (int i = 1; i < 3; i++) { var c = new Vector2Int(W - 1, z * Rm + i); if (dist[c.x, c.y] > far) { far = dist[c.x, c.y]; ec = c; } }
            Reserve(ec.x, ec.y, 0); used.Add(ec); var ew = L.WallPoint(ec.x, ec.y, 0, 0, out float eyaw); L.interacts.Add(new InteractDef { kind = Kind.ExitDoor, pos = ew, yaw = eyaw }); L.boxes.Add(new BoxDef { c = ew + new Vector3(-.008f, 1.05f, 0), s = new Vector3(.02f, 2.1f, .95f), material = "Soot" }); Prop("ExitSign", ew + Vector3.up * 2.4f, eyaw, false);
            L.lamps.Add(new Lamp { pos = ew + new Vector3(-.5f, 2.3f, 0), size = Vector2.zero, intensity = .8f, radius = 6, emergency = true }); L.exitZone = new Bounds(L.Center(ec.x, ec.y, 1.3f), new Vector3(2.4f, 2.8f, 2.4f));

            var tables = new List<Vector3>(); var tableYaw = new List<float>();
            void Table(Vector3 p, float yaw) { Prop("CastingTable", p, yaw); tables.Add(p); tableYaw.Add(yaw); }
            void Couch(Vector3 p, float yaw, bool small = false) => Prop(small ? "LeatherSeat" : "LeatherCouch", p, yaw + F(-2, 2));
            void Key(Vector3 at, float power) => L.lamps.Add(new Lamp { pos = at, size = Vector2.zero, intensity = power, radius = 7 });
            void Top(Vector3 p, float h, float power, bool flicker = false) => L.lamps.Add(new Lamp { pos = p + Vector3.up * h, size = new Vector2(.6f, 1.2f), intensity = power, radius = h > 4 ? 12 : 9, flicker = flicker ? (byte)I(1, 8) : (byte)0, material = "Lamp" });
            foreach (var r in order)
            {
                int k = kind[r.x, r.y]; bool first = r == start; var c = new Vector3((r.x + .5f) * Rm * L.C, 0, (r.y + .5f) * Rm * L.C); float yaw = R.Next(4) * 90, h = L.ceil[r.x * Rm, r.y * Rm]; for (int x = 1; x < 3; x++) for (int z = 1; z < 3; z++) used.Add(new Vector2Int(r.x * Rm + x, r.y * Rm + z));
                Vector3 At(float side, float fwd, float up = 0) => c + In(yaw, side, up, fwd); if (first) { Top(c, h, 1.1f); }
                else switch (k)
                {
                    case 0:   // the set: everybody knows this couch
                        bool paper = P(.55); if (paper) { Prop("Backdrop", At(0, -2.2f), yaw, false); bool ax = Mathf.Abs(Mathf.Sin(yaw * Mathf.Deg2Rad)) > .5f; L.boxes.Add(new BoxDef { c = At(0, -2.2f, 1.2f), s = ax ? new Vector3(.12f, 2.4f, 2.9f) : new Vector3(2.9f, 2.4f, .12f), solid = true }); }
                        Couch(At(0, -1.2f), yaw); Table(At(0, -.1f), yaw + (P(.5) ? 180 : 0)); Prop("TripodCam", At(F(-.3f, .3f), 2.15f), yaw + 180); Prop("Softbox", At(-1.95f, .75f), yaw + 130); Prop(P(.5) ? "Softbox" : "Spotlight", At(1.95f, .75f), yaw - 130);
                        if (P(.7)) Prop("DirectorChair", At(1.25f, 2.3f), yaw + 180 + F(-20, 20)); Prop("Clapper", At(-.9f, 1.7f), F(0, 360), false); Key(At(-1.4f, .3f, 1.85f), 1.3f); Key(At(1.4f, .3f, 1.85f), 1.05f); if (P(.45)) Top(c, h, .5f, P(.4)); break;
                    case 1:   // couches around a table, facing each other
                        Table(c, yaw); for (int i = 0; i < 4; i++) { float y = yaw + i * 90; if (i == 3) { if (P(.6)) Couch(c + In(y, 0, 0, -1.75f), y, true); } else Couch(c + In(y, 0, 0, -1.75f), y); } Top(c, h, .95f, P(.2)); break;
                    case 2:   // rows of couches, back to back
                        Couch(At(0, .5f), yaw); Couch(At(0, -.5f), yaw + 180); if (P(.7)) Couch(At(2.0f, .5f), yaw, true); if (P(.7)) Couch(At(2.0f, -.5f), yaw + 180, true); Prop("LeatherStool", At(F(-.5f, .5f), 1.75f), yaw); Top(c, h, 1, P(.2)); break;
                    case 3:   // the store: they never stop delivering couches
                        for (int i = -1; i <= 1; i++) { var p = At(i * 1.05f, -1.1f, .775f); L.props.Add(new PropDef { name = "LeatherCouch", pos = p, euler = new Vector3(0, yaw + F(-6, 6), 90), scale = 1, solid = true }); }
                        Couch(At(-.3f, .9f), yaw + 90 * R.Next(4)); Prop("LeatherCouch", At(-.3f, .9f, .82f), yaw + F(20, 70)); Prop("FlightCase", At(1.7f, 1.4f), yaw + F(-20, 20)); if (P(.6)) Prop("FlightCase", At(1.7f, 1.4f, .66f), yaw + F(-20, 20)); Top(c, h, .7f, P(.6)); break;
                    default:  // video village: somebody watches all of this
                        Prop("MonitorCart", At(-.55f, -1.3f), yaw); Prop("MonitorCart", At(.55f, -1.3f), yaw); Prop("DirectorChair", At(-.55f, .5f), yaw + 180); Prop("DirectorChair", At(.55f, .5f), yaw + 180 + F(-25, 25)); Couch(At(0, 1.8f), yaw + 180); Prop("TripodCam", At(-1.9f, .2f), yaw + 90); Key(At(0, -.7f, 1.5f), .45f); Top(c, h, .5f); break;
                }
                // more couches along the walls
                for (int x = 0; x < Rm; x++) for (int z = 0; z < Rm; z++)
                {
                    var q = new Vector2Int(r.x * Rm + x, r.y * Rm + z); if (used.Contains(q) || !P(first ? .8 : k switch { 2 => .7, 3 => .55, 0 => .28, _ => .42 })) continue; int d = WallDir(q.x, q.y); if (d < 0) continue; Reserve(q.x, q.y, d); used.Add(q); var w = L.WallPoint(q.x, q.y, d, 0, out float y);
                    if (P(.1)) Prop("Plant", w + In(y, 0, 0, .4f), F(0, 360)); else if (P(.14)) Prop("FlightCase", w + In(y, 0, 0, .4f), y); else Couch(w + In(y, 0, 0, .52f), y, P(.22));
                }
            }

            // the reels lie on five tables far apart
            var pick = new List<int>(); float apart = 20; for (int g = 0; g < 14 && pick.Count < Reels; g++, apart *= .82f) for (int t = 0; t < 40 && pick.Count < Reels; t++) { int i = R.Next(tables.Count); bool ok = !pick.Contains(i) && (g > 9 || (tables[i] - L.spawn).magnitude > 12); foreach (int o in pick) if ((tables[o] - tables[i]).magnitude < apart) ok = false; if (ok) pick.Add(i); }
            foreach (int i in pick) L.interacts.Add(new InteractDef { kind = Kind.Reel, pos = tables[i] + In(tableYaw[i], 0, .41f, -.08f), yaw = F(0, 360) });

            foreach (var c in Spread(dist, 7, 3, 7)) OnFloor(Kind.Almond, c); foreach (var c in Spread(dist, 5, 3, 7)) OnFloor(Kind.Battery, c); foreach (var c in Spread(dist, 3, 4, 9)) OnFloor(Kind.Medkit, c); foreach (var c in Spread(dist, 4, 3, 7)) OnFloor(Kind.Glowstick, c);
            int note = 16; foreach (var c in Spread(dist, 2, 1, 7)) OnFloor(Kind.Note, c, note++);
            foreach (var c in Spread(dist, 7, 3, 6, HasWall)) { int d = WallDir(c.x, c.y); Reserve(c.x, c.y, d); L.interacts.Add(new InteractDef { kind = Kind.LockedDoor, pos = L.WallPoint(c.x, c.y, d, 0, out float y), yaw = y }); }
            { bool signed = false; for (int z = 0; z < Rm; z++) for (int x = 0; x < Rm && !signed; x++) if (HasWall(start.x * Rm + x, start.y * Rm + z)) { WallProp("CastingSign", start.x * Rm + x, start.y * Rm + z, 1.75f); signed = true; } }
            for (int i = 0; i < 26; i++) { int x = R.Next(W), z = R.Next(H); if (HasWall(x, z)) WallProp(P(.45) ? "OnAir" : P(.6) ? "CastingSign" : "Painting", x, z, P(.5) ? 2.05f : 1.9f); }
            for (int i = 0; i < 14; i++) { int x = R.Next(W), z = R.Next(H); if (L.theme[x, z] == 0) WallDecal("Decal_Mold", x, z, F(.5f, 2.2f), Vector2.one * F(.8f, 1.6f), new Color(1, 1, 1, F(.3f, .6f)), null, F(0, 360)); }
        }
    }
}
