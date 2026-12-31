using System.Collections.Generic;
using UnityEngine;

namespace Backrooms
{
    /// <summary>Pooled one-shots and loops with simple wall occlusion. Clips live in Resources/Audio.</summary>
    public class Sfx : MonoBehaviour
    {
        static Sfx inst; static readonly Dictionary<string, AudioClip> clips = new();
        readonly List<(AudioSource s, AudioLowPassFilter f)> pool = new();
        AudioSource flat; readonly Dictionary<string, (AudioSource s, float target, bool music)> beds = new();
        int next;

        static Sfx I { get { if (!inst) { var g = new GameObject("Sfx"); DontDestroyOnLoad(g); inst = g.AddComponent<Sfx>(); inst.Init(); } return inst; } }

        void Init()
        {
            for (int i = 0; i < 28; i++)
            {
                var g = new GameObject("voice" + i); g.transform.SetParent(transform);
                var s = g.AddComponent<AudioSource>(); Setup3D(s); pool.Add((s, g.AddComponent<AudioLowPassFilter>()));
            }
            flat = gameObject.AddComponent<AudioSource>(); flat.playOnAwake = false;
        }

        public static void Setup3D(AudioSource s, float range = 20)
        {
            s.playOnAwake = false; s.spatialBlend = 1; s.rolloffMode = AudioRolloffMode.Custom; s.minDistance = 1; s.maxDistance = range; s.dopplerLevel = 0;
            s.SetCustomCurve(AudioSourceCurveType.CustomRolloff, new AnimationCurve(new Keyframe(0, 1, 0, -2.6f), new Keyframe(.25f, .42f, -1.1f, -1.1f), new Keyframe(1, 0, -.15f, 0)));
        }

        /// <summary>Numbered families ("step_carpet") pick a random member.</summary>
        public static AudioClip Clip(string n)
        {
            if (clips.TryGetValue(n, out var c)) return c;
            c = Resources.Load<AudioClip>("Audio/" + n); clips[n] = c; return c;
        }
        static readonly Dictionary<string, int> family = new();
        static AudioClip Pick(string n)
        {
            var c = Clip(n); if (c) return c;
            if (!family.TryGetValue(n, out int k)) { k = 0; while (Clip(n + "_" + (k + 1))) k++; family[n] = k; if (k == 0) Debug.LogWarning("Missing sound " + n); }
            return k == 0 ? null : Clip(n + "_" + Random.Range(1, k + 1));
        }

        public static void Play(string n, Vector3 at, float vol = 1, float range = 20, float pitchVar = .06f)
        {
            var c = Pick(n); if (!c) return;
            var me = I; (AudioSource s, AudioLowPassFilter f) v = me.pool[me.next]; me.next = (me.next + 1) % me.pool.Count;
            for (int i = 0; v.s.isPlaying && i < me.pool.Count; i++) { v = me.pool[me.next]; me.next = (me.next + 1) % me.pool.Count; }
            v.s.transform.position = at; v.s.clip = c; v.s.maxDistance = range; v.s.pitch = 1 + Random.Range(-pitchVar, pitchVar);
            bool blocked = Occluded(at); v.f.cutoffFrequency = blocked ? 1500 : 22000; v.s.volume = vol * (blocked ? .65f : 1); v.s.Play();
        }

        public static bool Occluded(Vector3 at)
        {
            var cam = Camera.main; var L = LevelInstance.Current; if (!cam || !L) return false;
            var c = cam.transform.position; return L.data.Blocked(c.x, c.z, at.x, at.z);
        }

        public static void Play2D(string n, float vol = 1, float pitch = 1) { var c = Pick(n); if (!c) return; I.flat.pitch = pitch; I.flat.PlayOneShot(c, vol); }

        /// <summary>Background loops that fade towards their target volume.</summary>
        public static void Bed(string n, float vol, bool music = false)
        {
            var me = I;
            if (!me.beds.TryGetValue(n, out var b))
            {
                if (vol <= 0) return; var c = Clip(n); if (!c) return;
                var s = me.gameObject.AddComponent<AudioSource>(); s.clip = c; s.loop = true; s.volume = 0; s.playOnAwake = false; b = (s, vol, music);
            }
            b.target = vol; me.beds[n] = b; if (vol > 0 && !b.s.isPlaying) b.s.Play();
        }

        public static AudioSource Loop(string n, Transform parent, float vol, float range)
        {
            var g = new GameObject("loop " + n); g.transform.SetParent(parent, false); var s = g.AddComponent<AudioSource>(); Setup3D(s, range);
            s.clip = Clip(n); s.loop = true; s.volume = vol; g.AddComponent<AudioLowPassFilter>().cutoffFrequency = 22000; g.AddComponent<Occluder>(); if (s.clip) { s.time = Random.value * s.clip.length * .95f; s.Play(); }
            return s;
        }

        void Update()
        {
            foreach (var kv in beds) { var b = kv.Value; float t = b.target * (b.music ? Prefs.Music : 1); b.s.volume = Mathf.MoveTowards(b.s.volume, t, Time.unscaledDeltaTime * .6f); if (b.s.volume <= 0 && b.target <= 0 && b.s.isPlaying) b.s.Stop(); }
        }
    }

    /// <summary>Muffles a looping source while a wall is in the way.</summary>
    public class Occluder : MonoBehaviour
    {
        AudioLowPassFilter f; float next, target = 22000;
        void Awake() => f = GetComponent<AudioLowPassFilter>();
        void Update()
        {
            if (Time.time > next) { next = Time.time + .2f + Random.value * .1f; target = Sfx.Occluded(transform.position) ? 1300 : 20000; }
            f.cutoffFrequency = Mathf.Lerp(f.cutoffFrequency, target, Time.deltaTime * 6);
        }
    }
}
