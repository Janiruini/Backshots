using UnityEngine;
using UnityEngine.TextCore.LowLevel;
using UnityEngine.TextCore.Text;
using UnityEngine.UIElements;

namespace Backrooms
{
    /// <summary>
    /// Interface fonts made from the fonts Windows brings along. They are built once per run with every character in place and
    /// marked to stay loaded: fonts recreated and destroyed with each scene left labels empty.
    /// </summary>
    public static class UiFonts
    {
        static FontAsset body, head, mono, vcr;
        /// <summary>Coarse terminal letters for the readouts.</summary>
        public static FontDefinition Vcr => Get(ref vcr, ("OCR A Extended", "Regular"), ("Lucida Console", "Regular"), ("Consolas", "Regular"));
        public static FontDefinition Body => Get(ref body, ("Segoe UI", "Regular"), ("Arial", "Regular"));
        public static FontDefinition Head => Get(ref head, ("Bahnschrift", "Regular"), ("Arial Narrow", "Regular"), ("Arial", "Regular"));
        public static FontDefinition Mono => Get(ref mono, ("Consolas", "Regular"), ("Courier New", "Regular"));

        static FontDefinition Get(ref FontAsset f, params (string family, string style)[] names)
        {
            if (!f) foreach (var (family, style) in names)
            {
                f = FontAsset.CreateFontAsset(family, style, 44); if (!f) continue;
                var s = new System.Text.StringBuilder(); for (char c = ' '; c < 0x180; c++) if (!char.IsControl(c)) s.Append(c); s.Append("–—‘’‚“”„•…€→←↑↓×·−");
                f.isMultiAtlasTexturesEnabled = true; f.name = "UI " + family; f.TryAddCharacters(s.ToString(), out _);
                f.hideFlags = HideFlags.HideAndDontSave; if (f.material) f.material.hideFlags = HideFlags.HideAndDontSave; foreach (var t in f.atlasTextures) if (t) t.hideFlags = HideFlags.HideAndDontSave;
                break;
            }
            if (!f) Debug.LogError("No interface font found: " + names[0].family);
            return FontDefinition.FromSDFFont(f);
        }

        /// <summary>True while all fonts still have their glyph texture.</summary>
        public static bool Ok { get { foreach (var f in new[] { body, head, mono, vcr }) if (!f || f.atlasTextures == null || f.atlasTextures.Length == 0 || !f.atlasTextures[0] || !f.material) return false; return true; } }
    }
}
