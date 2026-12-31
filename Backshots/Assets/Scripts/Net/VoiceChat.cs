using System;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Backrooms
{
    /// <summary>
    /// Proximity voice: 16 kHz mono, IMA ADPCM, unreliable packets relayed by the host. The microphone opens only while
    /// voice is enabled in the settings and a session is running. Monsters hear it too.
    /// Living players are heard from where they stand, with the echo of the room around them. The dead and the escaped
    /// talk among themselves in the spectator room; a ghost message also reaches the player they watch.
    /// </summary>
    public class VoiceChat : NetworkBehaviour
    {
        const int Rate = 16000, Frame = 640; public float Level { get; private set; } public bool Muted; public static bool Transmitting;
        AudioClip mic; string device; int micPos; readonly float[] buf = new float[Frame]; int encPred, encIdx; float hang, openAt;
        AudioSource src; AudioClip outClip; readonly float[] ring = new float[Rate * 2]; int write; float lastPacket; bool playing; AudioLowPassFilter low;
        public enum Ear : byte { None, Near, Room, Ghost } public Ear Heard { get; private set; } AudioReverbFilter verb; AudioEchoFilter echo; readonly GhostFx fx = new(); bool silent = true; float nextProbe, muffle, space = .4f, wet, distance; PlayerAvatar me;
        const float Tail = 2.2f;   // keeps the source alive after the last word, so the echo can fade
        public bool HeardAsGhost => Heard == Ear.Ghost && Time.time - lastPacket < 1.2f; public static bool HasMic => Prefs.VoiceMode != 2 && Microphone.devices.Length > 0;
#if DEBUG || UNITY_EDITOR
        /// <summary>Test runs speak through this instead of the microphone.</summary>
        public static Func<float[]> TestVoice; float testAt; public int Heared; public string Space => $"space={space:0.00} wet={wet:0.00} dist={distance:0.0} muffled={muffle} rms={Out():0.0000}"; readonly float[] probe = new float[2048]; float Out() { if (!src || !playing) return 0; src.GetOutputData(probe, 0); float q = 0; foreach (var x in probe) q += x * x; return Mathf.Sqrt(q / probe.Length); }
#endif

        public override void OnNetworkSpawn()
        {
            me = GetComponent<PlayerAvatar>(); if (IsOwner) return; var g = new GameObject("Voice"); g.transform.SetParent(transform, false); g.transform.localPosition = Vector3.up * 1.6f; src = g.AddComponent<AudioSource>(); Sfx.Setup3D(src, 28); src.loop = true; src.bypassListenerEffects = true;
            low = g.AddComponent<AudioLowPassFilter>(); echo = g.AddComponent<AudioEchoFilter>(); echo.enabled = false; verb = g.AddComponent<AudioReverbFilter>(); verb.reverbPreset = AudioReverbPreset.User; outClip = AudioClip.Create("voice", ring.Length, 1, Rate, false); src.clip = outClip;
        }
        public override void OnNetworkDespawn() => Close();
        public override void OnDestroy() { Close(); base.OnDestroy(); }
        void Close() { if (mic) { Microphone.End(device); mic = null; } if (IsOwner) Transmitting = false; }

        void Update()
        {
            Level = Mathf.MoveTowards(Level, 0, Time.deltaTime * 2.5f); if (IsOwner) { Capture(); return; } if (!src) return; float quiet = Time.time - lastPacket;
            if (playing && quiet > .3f && !silent) { silent = true; Array.Clear(ring, 0, ring.Length); outClip.SetData(ring, 0); } if (playing && quiet > Tail) { src.Stop(); playing = false; fx.Reset(); } if (playing) Shape();
        }

        // ------------------------------------------------------------------ how it sounds where the speaker stands
        void Shape(bool now = false)
        {
            float k = now ? 1 : 1 - Mathf.Exp(-Time.deltaTime * 7), gain = Prefs.VoiceVol * 1.4f, cut = 20000;
            if (Heard == Ear.Near)
            {
                src.transform.localPosition = Vector3.up * (me.Eye.y - transform.position.y); var at = src.transform.position;
                if (Time.time > nextProbe) { nextProbe = Time.time + .25f; muffle = Sfx.Occluded(at) ? 1 : 0; space = Openness(at); var cam = Camera.main; distance = cam ? (cam.transform.position - at).magnitude : 0; }
                if (muffle > 0) { cut = 1400; gain *= .7f; }
            }
            else if (Heard == Ear.Ghost) { cut = 4200; src.panStereo = Mathf.Sin(Time.time * 1.3f) * .35f; }
            low.cutoffFrequency = Mathf.Lerp(low.cutoffFrequency, cut, k); src.volume = Muted ? 0 : Mathf.Lerp(src.volume, Mathf.Clamp01(gain), k); Reverb(k);
        }

        /// <summary>0 = narrow corridor, 1 = open hall: mean free distance to the walls around a point.</summary>
        static float Openness(Vector3 p) { float sum = 0; for (int i = 0; i < 8; i++) { var d = Quaternion.Euler(0, i * 45, 0) * Vector3.forward; sum += Physics.Raycast(p, d, out var h, 16, 1, QueryTriggerInteraction.Ignore) ? h.distance : 16; } return Mathf.InverseLerp(1.2f, 10, sum / 8); }

        /// <summary>Carpet swallows most of it, concrete halls and pipe tunnels answer. Further away there is more room and less voice.</summary>
        void Reverb(float k)
        {
            int lv = LevelInstance.Current ? LevelInstance.Current.data.index : 0; float decay, amount, hf;
            if (Heard == Ear.Ghost) { decay = 3.4f; amount = .75f; hf = .6f; } else if (Heard == Ear.Room) { decay = .7f; amount = .12f; hf = .5f; }
            else { (decay, amount, hf) = lv switch { 1 => (.35f + space * .45f, .12f + space * .16f, .35f), 2 => (.9f + space * 1.5f, .26f + space * .2f, .6f), 3 => (1.1f + space * .9f, .32f + space * .14f, .75f), 4 => (1f + space * 1.1f, .3f + space * .16f, .7f), 5 => (.45f + space * 1.3f, .13f + space * .24f, .45f), _ => (.45f, .14f, .4f) }; amount += Mathf.Clamp01(distance / 20) * .16f; }
            wet = Mathf.Lerp(wet, amount, k); float mb = Mathf.Clamp(2000 * Mathf.Log10(Mathf.Max(.001f, wet)), -6000, 0); verb.dryLevel = Heard == Ear.Ghost ? -500 : 0; verb.room = 0; verb.roomHF = Mathf.Lerp(-3000, 0, hf); verb.decayTime = decay; verb.decayHFRatio = Mathf.Lerp(.4f, .9f, hf);
            verb.reflectionsLevel = mb - 500; verb.reflectionsDelay = .008f + space * .03f; verb.reverbLevel = mb; verb.reverbDelay = .012f + space * .03f; verb.diffusion = 100; verb.density = 100;
        }

        /// <summary>Decides whether and how the local player hears this one. Every machine knows the life states and the running ghost message.</summary>
        Ear Hearing()
        {
            var l = PlayerAvatar.Local; if (!l) return Ear.None; if (!me.Away) return Ear.Near;
            return me.GhostActive && (l.Away || me.GhostTarget.Value == l.NetworkObjectId) ? Ear.Ghost : l.Away ? Ear.Room : Ear.None;
        }
        void Use(Ear e)
        {
            if (e == Heard) return; Heard = e; fx.Reset(); src.spatialBlend = e == Ear.Near ? 1 : 0; src.panStereo = 0; echo.enabled = e == Ear.Ghost; echo.delay = 210; echo.decayRatio = .32f; echo.wetMix = .4f; echo.dryMix = 1; nextProbe = 0; Shape(true);
        }

        void Capture()
        {
            bool ghost = me.GhostActive;
#if DEBUG || UNITY_EDITOR
            if (TestVoice != null) { if (Time.time < testAt) return; testAt = Mathf.Max(testAt + Frame / (float)Rate, Time.time - .2f); var v = TestVoice(); if (v == null) return; float q = 0; foreach (var x in v) q += x * x; q = Mathf.Sqrt(q / Frame); Level = Mathf.Max(Level, Mathf.Clamp01(q * 7)); PacketRpc(Encode(v), q); return; }
#endif
            int mode = Prefs.VoiceMode; if (mode == 2) { if (mic) Close(); Transmitting = false; return; }
            if (!mic) { if (Time.time < openAt || Microphone.devices.Length == 0) return; openAt = Time.time + 5; device = Microphone.devices[0]; mic = Microphone.Start(device, true, 1, Rate); micPos = 0; return; }
            int pos = Microphone.GetPosition(device), avail = (pos - micPos + mic.samples) % mic.samples; bool key = !PlayerController.InputBlocked && Keyboard.current != null && Keyboard.current[Key.V].isPressed; int guard = 0;
            while (avail >= Frame && guard++ < 8)
            {
                mic.GetData(buf, micPos); micPos = (micPos + Frame) % mic.samples; avail -= Frame; float e = 0; foreach (var s in buf) e += s * s; e = Mathf.Sqrt(e / Frame); if (mode == 1 && e > .012f) hang = Time.time + .35f; bool send = ghost || (mode == 0 ? key : Time.time < hang); Transmitting = send;
                if (send) { Level = Mathf.Max(Level, Mathf.Clamp01(e * 7)); PacketRpc(Encode(buf), e); }
            }
        }

        [Rpc(SendTo.NotMe, Delivery = RpcDelivery.Unreliable, InvokePermission = RpcInvokePermission.Owner)]
        void PacketRpc(byte[] data, float loud)
        {
            if (IsServer && GameDirector.I && me.Life == Life.Alive) GameDirector.I.Noise(transform.position, Mathf.Lerp(5, 17, Mathf.Clamp01(loud * 8)), me);
            if (!src || data == null || data.Length != Frame / 2 + 3) return; var e = Hearing(); if (e == Ear.None) return; Use(e); Level = Mathf.Max(Level, Mathf.Clamp01(loud * 7)); lastPacket = Time.time;
            int play = playing ? src.timeSamples : 0, ahead = playing ? (write - play + ring.Length) % ring.Length : 0; if (!playing || silent || ahead > Rate) write = (play + Rate / 8) % ring.Length; silent = false;
#if DEBUG || UNITY_EDITOR
            Heared++;
#endif
            var pcm = Decode(data); if (e == Ear.Ghost) { fx.Process(pcm, Rate); MiniGhost.Show(me); } for (int i = 0; i < Frame; i++) ring[(write + i) % ring.Length] = pcm[i]; write = (write + Frame) % ring.Length; for (int i = 0; i < Rate / 4; i++) ring[(write + i) % ring.Length] = 0; outClip.SetData(ring, 0); if (!playing) { src.timeSamples = play; src.Play(); playing = true; }
        }

        // ------------------------------------------------------------------ IMA ADPCM, state header per packet so loss does not accumulate
        static readonly int[] step = { 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767 };
        static readonly int[] idxT = { -1, -1, -1, -1, 2, 4, 6, 8 };
        static int Dec(int c, ref int p, ref int i) { int s = step[i], d = s >> 3; if ((c & 4) != 0) d += s; if ((c & 2) != 0) d += s >> 1; if ((c & 1) != 0) d += s >> 2; p = Mathf.Clamp((c & 8) != 0 ? p - d : p + d, -32768, 32767); i = Mathf.Clamp(i + idxT[c & 7], 0, 88); return p; }
        public byte[] Encode(float[] f)
        {
            var o = new byte[Frame / 2 + 3]; o[0] = (byte)(encPred & 255); o[1] = (byte)(encPred >> 8 & 255); o[2] = (byte)encIdx;
            for (int n = 0; n < Frame; n++) { int s = (int)(Mathf.Clamp(f[n], -1, 1) * 32767), d = s - encPred, c = 0, st = step[encIdx]; if (d < 0) { c = 8; d = -d; } if (d >= st) { c |= 4; d -= st; } if (d >= st >> 1) { c |= 2; d -= st >> 1; } if (d >= st >> 2) c |= 1; Dec(c, ref encPred, ref encIdx); o[3 + n / 2] |= (byte)((n & 1) == 0 ? c : c << 4); } return o;
        }
        public static float[] Decode(byte[] b) { int p = (short)(b[0] | b[1] << 8), i = Mathf.Min((int)b[2], 88); var o = new float[Frame]; for (int n = 0; n < Frame; n++) o[n] = Dec((n & 1) == 0 ? b[3 + n / 2] & 15 : b[3 + n / 2] >> 4, ref p, ref i) / 32768f; return o; }
    }
}
