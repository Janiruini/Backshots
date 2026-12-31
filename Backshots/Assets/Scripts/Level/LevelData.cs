using System.Collections.Generic;
using UnityEngine;

namespace Backrooms
{
    public enum Edge : byte { Open, Wall, Door, StubLow, StubHigh, Exit }

    public enum Kind : byte
    {
        Almond, Battery, Medkit, Glowstick, Fuse,          // 0-4 match ItemType - 1
        FuseBox, NoClip, Crate, Generator, Keypad, Elevator,
        Valve, ExitDoor, LockedDoor, StartDoor, Digit, SteamJet, Note, Altar,
        Breaker, Trap, Key, Furnace, Fireplace, BoilerDoor,    // Level 3 and Level 5
        Reel                                               // Level 4
    }

    public struct Lamp
    {
        public Vector3 pos; public Vector2 size; public float intensity, radius;
        public byte flicker;      // channel 0 = steady, 1-8 flicker, 9 = dead
        public bool emergency;
        public string material;
    }

    public struct Pillar { public Vector2 pos; public float half; public string material; public float height; }
    public struct PropDef { public string name; public Vector3 pos; public Vector3 euler; public float scale; public bool solid; }
    public struct InteractDef { public Kind kind; public Vector3 pos; public float yaw; public int arg; }
    public struct TubeDef { public Vector3 a, b; public float r; public string material; }
    public struct BoxDef { public Vector3 c, s; public string material; public bool solid; }
    public struct DecalDef { public string material; public Vector3 pos, normal, up; public Vector2 size; public Rect uv; public Color tint; }

    public struct Theme { public string wall, floor, ceiling, trim; public float wallTile, floorTile, ceilTile; }

    /// <summary>Pure data for one level. Every peer builds the same one from (index, seed).</summary>
    public class LevelData
    {
        public const float DoorWidth = 1.25f;
        public int index, seed, W, H;
        public float C, ceiling, wallT = 0.2f, doorH = 2.25f;
        public bool[,] open, pit;
        public float[,] ceil;
        public byte[,] theme;
        public byte[,] ex, ez;            // Edge values: ex[x,z] west side of cell, ez[x,z] south side of cell
        public Theme[] themes;
        public readonly List<Lamp> lamps = new();
        public readonly List<Pillar> pillars = new();
        public readonly List<PropDef> props = new();
        public readonly List<InteractDef> interacts = new();
        public readonly List<TubeDef> tubes = new();
        public readonly List<BoxDef> boxes = new();
        public readonly List<DecalDef> decals = new();
        public readonly List<Vector3> darkSpots = new();
        public Vector3 spawn; public float spawnYaw;
        public int code;                  // elevator code on Level 1
        public Bounds exitZone;

        public void Alloc(int w, int h, float c, float ceilH, bool fill)
        {
            W = w; H = h; C = c; ceiling = ceilH;
            open = new bool[w, h]; pit = new bool[w, h]; ceil = new float[w, h]; theme = new byte[w, h];
            ex = new byte[w + 1, h]; ez = new byte[w, h + 1];
            for (int x = 0; x < w; x++) for (int z = 0; z < h; z++) { open[x, z] = fill; ceil[x, z] = ceilH; }
        }

        public bool In(int x, int z) => x >= 0 && z >= 0 && x < W && z < H;
        public bool IsOpen(int x, int z) => In(x, z) && open[x, z];
        public Vector3 Center(int x, int z, float y = 0) => new((x + .5f) * C, y, (z + .5f) * C);
        public Vector2Int CellOf(Vector3 p) => new(Mathf.FloorToInt(p.x / C), Mathf.FloorToInt(p.z / C));

        // dir: 0 = +x, 1 = +z, 2 = -x, 3 = -z
        public static readonly Vector2Int[] Dirs = { new(1, 0), new(0, 1), new(-1, 0), new(0, -1) };
        public Edge GetEdge(int x, int z, int dir) => (Edge)(dir switch { 0 => ex[x + 1, z], 1 => ez[x, z + 1], 2 => ex[x, z], _ => ez[x, z] });
        public void SetEdge(int x, int z, int dir, Edge e)
        {
            switch (dir) { case 0: ex[x + 1, z] = (byte)e; break; case 1: ez[x, z + 1] = (byte)e; break; case 2: ex[x, z] = (byte)e; break; default: ez[x, z] = (byte)e; break; }
        }
        public static bool Passable(Edge e) => e != Edge.Wall && e != Edge.Exit;

        /// <summary>Position on the wall face as seen from inside the cell; yaw looks into the cell.</summary>
        public Vector3 WallPoint(int x, int z, int dir, float y, out float yaw)
        {
            var d = Dirs[dir];
            yaw = dir switch { 0 => 270f, 1 => 180f, 2 => 90f, _ => 0f };
            return Center(x, z, y) + new Vector3(d.x, 0, d.y) * (C * .5f - wallT * .5f);
        }

        public int[,] Distances(Vector2Int from)
        {
            var dist = new int[W, H];
            for (int x = 0; x < W; x++) for (int z = 0; z < H; z++) dist[x, z] = -1;
            var q = new Queue<Vector2Int>(); q.Enqueue(from); dist[from.x, from.y] = 0;
            while (q.Count > 0)
            {
                var c = q.Dequeue();
                for (int d = 0; d < 4; d++)
                {
                    var n = c + Dirs[d];
                    if (!IsOpen(n.x, n.y) || pit[n.x, n.y] || dist[n.x, n.y] >= 0 || !Passable(GetEdge(c.x, c.y, d))) continue;
                    dist[n.x, n.y] = dist[c.x, c.y] + 1; q.Enqueue(n);
                }
            }
            return dist;
        }

        // ---------- occlusion ----------
        bool EdgeBlocks(Edge e, float along, bool exitSolid, bool high)
        {
            switch (e)
            {
                case Edge.Wall: return true;
                case Edge.Door when high: return true;
                case Edge.Exit: return exitSolid;
                case Edge.Door: return Mathf.Abs(along - .5f) * C > DoorWidth * .5f;
                case Edge.StubLow: return along < .5f;
                case Edge.StubHigh: return along > .5f;
                default: return false;
            }
        }

        /// <summary>True when a wall lies between two points on the ground plane; high = above the door frames, where doorways are wall too.</summary>
        public bool Blocked(float ax, float az, float bx, float bz, bool high = false)
        {
            ax /= C; az /= C; bx /= C; bz /= C;
            float dx = bx - ax, dz = bz - az;
            int x0 = Mathf.FloorToInt(Mathf.Min(ax, bx)) + 1, x1 = Mathf.FloorToInt(Mathf.Max(ax, bx));
            for (int x = x0; x <= x1; x++)
            {
                if (x < 0 || x > W) return true;
                float z = az + dz * ((x - ax) / dx); int zi = Mathf.FloorToInt(z);
                if (zi < 0 || zi >= H || EdgeBlocks((Edge)ex[x, zi], z - zi, true, high)) return true;
            }
            int z0 = Mathf.FloorToInt(Mathf.Min(az, bz)) + 1, z1 = Mathf.FloorToInt(Mathf.Max(az, bz));
            for (int z = z0; z <= z1; z++)
            {
                if (z < 0 || z > H) return true;
                float x = ax + dx * ((z - az) / dz); int xi = Mathf.FloorToInt(x);
                if (xi < 0 || xi >= W || EdgeBlocks((Edge)ez[xi, z], x - xi, true, high)) return true;
            }
            return false;
        }
    }
}
