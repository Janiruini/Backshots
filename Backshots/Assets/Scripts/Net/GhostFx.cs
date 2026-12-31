using UnityEngine;

namespace Backrooms
{
    /// <summary>
    /// Turns speech into a ghost: one voice a few half-tones down, a faint one above, and a slow tremble. Works block by
    /// block and keeps its state in between, so packets join without clicks. Echo and reverb come from audio filters.
    /// </summary>
    public class GhostFx
    {
        const int Len = 4096, Mask = Len - 1; const float Grain = 960;   // 60 ms at 16 kHz
        readonly float[] line = new float[Len]; int w; float pLow, pHigh, wob, hp, lastIn, noise; readonly System.Random rnd = new(7);

        public void Reset() { System.Array.Clear(line, 0, Len); w = 0; pLow = pHigh = wob = hp = lastIn = noise = 0; }

        float Tap(float delay) { float p = w - delay; int i = Mathf.FloorToInt(p); float f = p - i; return Mathf.Lerp(line[i & Mask], line[(i + 1) & Mask], f); }
        /// <summary>Two crossfading read heads that run at a different speed than the write head.</summary>
        float Shift(ref float ph, float ratio)
        {
            ph += (1 - ratio) / Grain; ph -= Mathf.Floor(ph); float q = ph + .5f; if (q >= 1) q -= 1;
            float a = Mathf.Sin(ph * Mathf.PI), b = Mathf.Sin(q * Mathf.PI); return Tap(2 + ph * Grain) * a * a + Tap(2 + q * Grain) * b * b;
        }

        public void Process(float[] x, int rate)
        {
            for (int n = 0; n < x.Length; n++)
            {
                hp = .97f * (hp + x[n] - lastIn); lastIn = x[n]; line[w & Mask] = hp; wob += 1f / rate; if (wob > 1000) wob = 0;
                float drift = Mathf.Sin(wob * 2 * Mathf.PI * .7f) * .012f, low = Shift(ref pLow, .76f + drift), high = Shift(ref pHigh, 1.42f - drift);
                noise = Mathf.Lerp(noise, (float)rnd.NextDouble() * 2 - 1, .5f); float breath = noise * Mathf.Abs(low) * .35f, trem = .84f + .16f * Mathf.Sin(wob * 2 * Mathf.PI * 5.3f);
                float o = (low * 1.1f + high * .32f + breath) * trem * 1.35f; x[n] = o / (1 + Mathf.Abs(o) * .35f); w++;
            }
            if (w > 1 << 24) w &= Mask;
        }
    }
}
