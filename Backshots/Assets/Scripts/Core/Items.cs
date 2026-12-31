using System;
using Unity.Netcode;

namespace Backrooms
{
    public enum ItemType : byte { None, Almond, Battery, Medkit, Glowstick, Fuse, Soul, Flashlight }

    public static class Items
    {
        public static string Name(ItemType t) => t switch
        {
            ItemType.Almond => Loc.T("Mandelwasser", "Almond Water"), ItemType.Battery => Loc.T("Batterie", "Battery"), ItemType.Medkit => Loc.T("Medkit", "Medkit"),
            ItemType.Glowstick => Loc.T("Knicklicht", "Glowstick"), ItemType.Fuse => Loc.T("Sicherung", "Fuse"), ItemType.Soul => Loc.T("Zurückholseele", "Lost Soul"), ItemType.Flashlight => Loc.T("Taschenlampe", "Flashlight"), _ => ""
        };
        public static string Hint(ItemType t) => t switch
        {
            ItemType.Almond => Loc.T("+45 Verstand, +10 Leben", "+45 sanity, +10 health"), ItemType.Battery => Loc.T("Lampe aufladen", "Recharge flashlight"), ItemType.Medkit => Loc.T("+60 Leben", "+60 health"),
            ItemType.Glowstick => Loc.T("Werfen: Licht & Ablenkung", "Throw: light & decoy"), ItemType.Fuse => Loc.T("Für einen Sicherungskasten", "Fits a fuse box"), ItemType.Soul => Loc.T("Zum Rückholknopf bringen", "Take it to the bring-back button"), ItemType.Flashlight => Loc.T("An und aus", "On and off"), _ => ""
        };
        /// <summary>Things a left click does something with. Fuses and souls go into a machine with E instead.</summary>
        public static bool Usable(ItemType t) => t is ItemType.Almond or ItemType.Battery or ItemType.Medkit or ItemType.Glowstick or ItemType.Flashlight;
        public static string Prop(ItemType t) => t switch { ItemType.Almond => "AlmondWater", ItemType.Battery => "Battery", ItemType.Medkit => "Medkit", ItemType.Glowstick => "Glowstick", ItemType.Soul => "Soul", ItemType.Flashlight => "Flashlight", _ => "Fuse" };
    }

    public struct Inventory : INetworkSerializeByMemcpy, IEquatable<Inventory>
    {
        /// <summary>The first slots are the bar at the bottom of the screen (keys 1-4), the rest is the bag.</summary>
        public const int Size = 8, Hot = 4;
        ulong v;
        public ItemType this[int i]
        {
            get => (ItemType)(v >> (i * 8) & 255);
            set => v = v & ~(255ul << (i * 8)) | (ulong)value << (i * 8);
        }
        public int Find(ItemType t) { for (int i = 0; i < Size; i++) if (this[i] == t) return i; return -1; }
        public bool Equals(Inventory o) => v == o.v;
    }

    public struct Bits256 : INetworkSerializeByMemcpy, IEquatable<Bits256>
    {
        public ulong a, b, c, d;
        public bool this[int i]
        {
            get => ((i < 64 ? a : i < 128 ? b : i < 192 ? c : d) >> (i & 63) & 1) != 0;
            set { ulong m = 1ul << (i & 63); switch (i >> 6) { case 0: a = value ? a | m : a & ~m; break; case 1: b = value ? b | m : b & ~m; break; case 2: c = value ? c | m : c & ~m; break; default: d = value ? d | m : d & ~m; break; } }
        }
        public bool Equals(Bits256 o) => a == o.a && b == o.b && c == o.c && d == o.d;
    }

    public struct LevelKey : INetworkSerializeByMemcpy, IEquatable<LevelKey>
    {
        public int level, seed;
        public bool Equals(LevelKey o) => level == o.level && seed == o.seed;
    }

    public enum Phase : byte { Lobby, Playing, Loading, Failed, Won }
    public enum Life : byte { Alive, Downed, Dead, Escaped }
}
