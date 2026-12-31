using System.Collections.Generic;
using UnityEngine;

namespace Backrooms
{
    /// <summary>Name lookup for generated materials and prop prefabs. Filled by the editor builder.</summary>
    public class GameAssets : ScriptableObject
    {
        public List<Material> materials = new();
        public List<GameObject> props = new();
        public Material puff, puffDark;
        public Texture2D flashCookie;
        readonly Dictionary<string, Material> m = new(); readonly Dictionary<string, GameObject> p = new();
        static GameAssets inst;
        public static GameAssets I
        {
            get
            {
                if (inst) return inst;
                inst = Resources.Load<GameAssets>("GameAssets");
                inst.m.Clear(); inst.p.Clear();
                foreach (var x in inst.materials) if (x) inst.m[x.name] = x;
                foreach (var x in inst.props) if (x) inst.p[x.name] = x;
                return inst;
            }
        }
        public static Material Mat(string n)
        {
            if (I.m.TryGetValue(n, out var x)) return x;
            Debug.LogWarning("Missing material " + n); return I.materials[0];
        }
        public static GameObject Prop(string n) => I.p.TryGetValue(n, out var x) ? x : null;
    }
}
