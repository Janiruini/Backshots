using UnityEngine;
using UnityEngine.UIElements;

namespace Backrooms
{
    /// <summary>
    /// Health and sanity as a row of hand-cut strips on a worn label. Lost strips fade out in a pale tone first,
    /// and the row starts to tremble when little is left.
    /// </summary>
    public class VitalBar : VisualElement
    {
        const int Strips = 22; readonly bool eye; readonly Color full, low; float value = 1, trail = 1, hurt, seen = -1; readonly float[] cut = new float[Strips * 4];

        public VitalBar(bool eye, Color full, Color low)
        {
            this.eye = eye; this.full = full; this.low = low; pickingMode = PickingMode.Ignore; AddToClassList("vbar"); generateVisualContent += Draw;
            var r = new System.Random(eye ? 5 : 11); for (int i = 0; i < cut.Length; i++) cut[i] = (float)r.NextDouble() - .5f;
        }
        public void Set(float v, float dt)
        {
            v = Mathf.Clamp01(v); if (v < value - .004f) hurt = 1; value = v; trail = v > trail ? v : Mathf.MoveTowards(trail, v, dt * .35f); hurt = Mathf.MoveTowards(hurt, 0, dt * 2.5f);
            float key = value * 3 + trail * 7 + hurt * 11 + (v < .35f ? Mathf.Floor(Time.time * 14) : 0); if (Mathf.Abs(key - seen) < .0005f) return; seen = key; MarkDirtyRepaint();
        }

        void Draw(MeshGenerationContext c)
        {
            var p = c.painter2D; float w = contentRect.width, h = contentRect.height; if (w < 10) return; bool weak = value < .35f; var ink = weak ? Color.Lerp(low, full, .5f + .5f * Mathf.Sin(Time.time * 7)) : full; Symbol(p, h, ink);
            float x0 = h + 12, step = (w - x0) / Strips, shake = weak ? (1 - value / .35f) * 2.6f : 0; shake = Mathf.Max(shake, hurt * 2.2f); int beat = Mathf.FloorToInt(Time.time * 14);
            for (int i = 0; i < Strips; i++)
            {
                float a = (float)i / Strips, part = Mathf.Clamp01((value - a) * Strips), ghost = Mathf.Clamp01((trail - a) * Strips), x = x0 + i * step + 1.4f, sw = step - 3.2f, j = shake > 0 ? (Mathf.PerlinNoise(i * 3.7f, beat * .73f) - .5f) * 2 * shake : 0;
                void Strip(float amount, Color col)
                {   // every strip leans a little differently, like tape torn off by hand
                    float k = i * 4, y0 = 2 + cut[(int)k] * 2.4f + j, y1 = h - 2 + cut[(int)k + 1] * 2.4f + j, l = cut[(int)k + 2] * 1.6f, r = cut[(int)k + 3] * 1.6f; p.fillColor = col; p.BeginPath(); p.MoveTo(new Vector2(x + l, y0)); p.LineTo(new Vector2(x + l + sw * amount, y0 + r * .5f)); p.LineTo(new Vector2(x + r + sw * amount, y1)); p.LineTo(new Vector2(x + r, y1 - l * .5f)); p.ClosePath(); p.Fill();
                }
                Strip(1, new Color(full.r, full.g, full.b, .13f)); if (ghost > part) Strip(ghost, new Color(1, .95f, .8f, .55f)); if (part > .02f) { float shade = 1 + cut[i * 4 + 2] * .22f; Strip(part, new Color(ink.r * shade, ink.g * shade, ink.b * shade, .95f)); }
            }
        }

        void Symbol(Painter2D p, float h, Color c)
        {
            float m = h * .5f; p.fillColor = p.strokeColor = c; p.lineWidth = 2.2f; p.lineJoin = LineJoin.Round; p.lineCap = LineCap.Round;
            if (!eye) { float a = h * .15f, b = h * .44f; p.BeginPath(); foreach (var v in new[] { new Vector2(-a, -b), new Vector2(a, -b), new Vector2(a, -a), new Vector2(b, -a), new Vector2(b, a), new Vector2(a, a), new Vector2(a, b), new Vector2(-a, b), new Vector2(-a, a), new Vector2(-b, a), new Vector2(-b, -a), new Vector2(-a, -a) }) p.LineTo(v + new Vector2(m, m)); p.ClosePath(); p.Fill(); return; }
            float open = h * Mathf.Lerp(.08f, .3f, Mathf.Clamp01(value * 1.6f)); p.BeginPath(); p.MoveTo(new Vector2(0, m)); p.QuadraticCurveTo(new Vector2(m, m - open * 2), new Vector2(h, m)); p.QuadraticCurveTo(new Vector2(m, m + open * 2), new Vector2(0, m)); p.ClosePath(); p.Stroke();
            p.BeginPath(); p.Arc(new Vector2(m, m), Mathf.Min(open * .7f, h * .16f), 0, 360); p.Fill();
        }
    }
}
