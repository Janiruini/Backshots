using System.Collections.Generic;
using UnityEngine;

namespace Backrooms
{
    /// <summary>
    /// How every item sits in the right hand. The gloves are modelled around the items (ArtSource/hands/hands.py), so the numbers
    /// here repeat the ones used there. Hand space: z towards the fingertips, y towards the thumb, -x out of the palm, origin at the wrist.
    /// </summary>
    public class Grip
    {
        public string hand; public Vector3 pos; public Quaternion rot;     // the item in hand space
        public Vector3 view; public Quaternion viewRot;                    // first person: where the grip centre sits, how the hand is turned
        public Vector3 centre; public bool carried;                        // carried: hangs from the arm like a case

        static readonly Dictionary<ItemType, Grip> all = new();
        public static Grip For(ItemType t)
        {
            if (t == ItemType.None) return null; if (all.TryGetValue(t, out var g)) return g; return all[t] = Make(t);
        }
        /// <summary>a, t, n and the tilt of the item axis as in hands.py; low = point of the item that lies in the fist; turn = rotation about its own axis.</summary>
        static Grip Upright(string hand, float a, float t, float n, float tilt, float low, float turn, Vector3 view, Quaternion viewRot)
        {
            var c = new Vector3(-n, t, a); var q = Quaternion.Euler(tilt, 0, 0) * Quaternion.Euler(0, turn, 0); return new Grip { hand = hand, centre = c, rot = q, pos = c - q * new Vector3(0, low, 0), view = view, viewRot = viewRot };
        }
        static Grip Make(ItemType t)
        {
            switch (t)
            {
                case ItemType.Flashlight:
                    var c = new Vector3(-.0375f, 0, .080f); var ax = Quaternion.Euler(21, 0, 0) * Vector3.up; var q = Quaternion.LookRotation(ax, Vector3.back);   // switch below the thumb
                    return new Grip { hand = "HandTorch", centre = c, rot = q, pos = c - q * new Vector3(0, .029f, -.062f), view = new Vector3(.19f, -.165f, .40f), viewRot = Quaternion.Euler(-2, -4, 0) * Quaternion.AngleAxis(-112, Vector3.forward) * Quaternion.Inverse(q) };
                case ItemType.Almond: return Upright("HandBottle", .080f, .004f, .0525f, 8, .085f, 200, new Vector3(.17f, -.17f, .42f), Quaternion.Euler(-14, -38, -8));
                case ItemType.Glowstick: return Upright("HandStick", .082f, 0, .0265f, 14, .045f, 0, new Vector3(.18f, -.17f, .42f), Quaternion.Euler(-16, -34, -4));
                case ItemType.Fuse: return Upright("HandFuse", .078f, 0, .0375f, 14, .075f, 0, new Vector3(.18f, -.17f, .42f), Quaternion.Euler(-16, -36, -6));
                case ItemType.Battery: return Upright("HandBattery", .079f, .004f, .0365f, 6, .034f, 76, new Vector3(.17f, -.16f, .40f), Quaternion.Euler(-16, -40, 4));
                case ItemType.Medkit:
                    var m = new Vector3(-.0265f, 0, .092f); var mq = Quaternion.Euler(3, 0, 0) * Quaternion.LookRotation(new Vector3(-.97f, 0, -.24f), new Vector3(.24f, 0, -.97f));   // the case hangs away from the fist
                    return new Grip { hand = "HandCarry", centre = m, rot = mq, pos = m - mq * new Vector3(0, .265f, 0), view = new Vector3(.20f, -.27f, .56f), viewRot = Quaternion.LookRotation(new Vector3(-.10f, -.62f, .78f), new Vector3(-.72f, .55f, .42f)), carried = true };
                default: return new Grip { hand = "HandOpen", centre = new Vector3(-.03f, 0, .09f), rot = Quaternion.Euler(0, 0, 90), pos = new Vector3(-.155f, .005f, .10f), view = new Vector3(.13f, -.20f, .44f), viewRot = Quaternion.LookRotation(new Vector3(-.35f, .16f, .92f), new Vector3(.93f, .05f, .3f)) };
            }
        }

        /// <summary>Builds glove and item below one transform that stands for the wrist.</summary>
        public static Transform Build(ItemType t, Transform parent, bool glove, out Material lens, out Material glass)
        {
            lens = glass = null; var g = For(t); var root = new GameObject("Held").transform; root.SetParent(parent, false);
            var h = glove ? GameAssets.Prop(g.hand) : null; if (h) Object.Instantiate(h, root).name = "Glove";
            Transform it; if (t == ItemType.Soul) { it = SoulFx.Make(root, .36f, false).transform; } else { var pf = GameAssets.Prop(Items.Prop(t)); if (!pf) return root; it = Object.Instantiate(pf, root).transform; }
            it.name = "Item"; it.localPosition = glove ? g.pos : Vector3.zero; it.localRotation = glove ? g.rot : Quaternion.identity;
            foreach (var c in root.GetComponentsInChildren<Collider>()) Object.Destroy(c);
            if (t == ItemType.Flashlight) foreach (var r in it.GetComponentsInChildren<Renderer>()) foreach (var m in r.materials) if (m.name.StartsWith("EmissiveWhite")) lens = m; else if (m.name.StartsWith("Glass")) glass = m;
            Glow(lens, glass, false); return root;
        }
        public static void Glow(Material lens, Material glass, bool on) { var c = on ? new Color(9, 8.6f, 7.4f) : new Color(.01f, .01f, .01f); if (lens) lens.SetColor("_EmissionColor", c); if (glass) glass.SetColor("_EmissionColor", c); }
        /// <summary>Front glass of a flashlight model.</summary>
        public static Vector3 Lens(Transform item) => item.TransformPoint(new Vector3(0, .029f, .15f));
    }
}
