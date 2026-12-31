using UnityEngine;

namespace Backrooms
{
    /// <summary>Local player settings, kept in PlayerPrefs.</summary>
    public static class Prefs
    {
        static float Get(string k, float d) => PlayerPrefs.GetFloat(k, d);
        static void Set(string k, float v) => PlayerPrefs.SetFloat(k, v);
        public static string NameOverride; public static string Name { get => NameOverride ?? PlayerPrefs.GetString("name", "Wanderer " + (Mathf.Abs(SystemInfo.deviceUniqueIdentifier.GetHashCode()) % 900 + 100)); set => PlayerPrefs.SetString("name", value); }
        public static string LastIp { get => PlayerPrefs.GetString("ip", "127.0.0.1"); set => PlayerPrefs.SetString("ip", value); }
        public static float Sens { get => Get("sens", 1f); set => Set("sens", value); }
        public static float Fov { get => Get("fov", 75f); set => Set("fov", value); }
        public static float Master { get => Get("master", .9f); set { Set("master", value); ApplyVolume(); } }
        /// <summary>Start option -mute; automated test runs set it as well.</summary>
        public static bool Muted = System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-mute") >= 0; public static void ApplyVolume() => AudioListener.volume = Muted ? 0 : Master;
        public static float Music { get => Get("music", .7f); set => Set("music", value); }
        public static float VoiceVol { get => Get("voicevol", 1f); set => Set("voicevol", value); }
        public static float Vhs { get => Get("vhs", .7f); set => Set("vhs", value); }
        public static float Bob { get => Get("bob", .7f); set => Set("bob", value); }
        public static float Brightness { get => Get("bright", 0f); set => Set("bright", value); }
        public static bool Flashing { get => Get("flashing", 1) > .5f; set => Set("flashing", value ? 1 : 0); }
        public static bool InvertY { get => Get("inverty", 0) > .5f; set => Set("inverty", value ? 1 : 0); }
        public static int VoiceMode { get => (int)Get("voicemode", 0); set => Set("voicemode", value); }   // 0 push-to-talk, 1 open, 2 off
        public static int Quality { get => (int)Get("quality", 2); set => Set("quality", value); }           // 0 low .. 2 high
        public static bool? LizardOverride; public static bool Lizard { get => LizardOverride ?? Get("lizard", 0) > .5f; set => Set("lizard", value ? 1 : 0); }
        public static bool LizardFirstPerson { get => Get("lizard_fp", 0) > .5f; set => Set("lizard_fp", value ? 1 : 0); }
        public static int Best { get => PlayerPrefs.GetInt("best", 0); set => PlayerPrefs.SetInt("best", value); }
        public static bool English { get => Get("lang_en", Application.systemLanguage == SystemLanguage.German ? 0 : 1) > .5f; set => Set("lang_en", value ? 1 : 0); }
    }

    public static class Loc { public static string T(string de, string en) => Prefs.English ? en : de; }
}
