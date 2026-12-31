using System.Collections.Generic;
using Unity.Collections;
using Unity.Netcode;
using Unity.Netcode.Components;
using UnityEngine;
using UnityEngine.Rendering;

namespace Backrooms
{
    /// <summary>Replicated player: vitals and inventory belong to the server, look and movement to the owner.</summary>
    [DefaultExecutionOrder(60)] public class PlayerAvatar : NetworkBehaviour
    {
        public static readonly List<PlayerAvatar> All = new(); public static PlayerAvatar Local { get; private set; }
        const NetworkVariableWritePermission Own = NetworkVariableWritePermission.Owner; const NetworkVariableReadPermission Any = NetworkVariableReadPermission.Everyone;

        public readonly NetworkVariable<byte> LifeVar = new(), Slot = new(); public readonly NetworkVariable<float> Health = new(100), Bleed = new(); public readonly NetworkVariable<Inventory> Inv = new();
        public readonly NetworkVariable<FixedString32Bytes> NameVar = new(default, Any, Own); public readonly NetworkVariable<bool> Flash = new(false, Any, Own), Crouched = new(false, Any, Own);
        public readonly NetworkVariable<float> Pitch = new(0, Any, Own), Sanity = new(100, Any, Own); public readonly NetworkVariable<byte> Emote = new(0, Any, Own), Skin = new(0, Any, Own);
        /// <summary>Spectator room: whom this player watches (object id, 0 = nobody), and the ghost message granted by the server.</summary>
        public readonly NetworkVariable<ulong> Watch = new(0, Any, Own), GhostTarget = new(); public readonly NetworkVariable<double> GhostEnd = new(), GhostReady = new(); public const float GhostTalk = 5, GhostPause = 30;
        /// <summary>Whom this player is helping up right now (object id, 0 = nobody), and how far the server has got with lifting this one.</summary>
        public readonly NetworkVariable<ulong> Reviving = new(0, Any, Own); public readonly NetworkVariable<float> ReviveProg = new(); public const float ReviveAlone = 10, ReviveTogether = 7;
        public int Helpers { get { int n = 0; foreach (var p in All) if (p != this && p.Life == Life.Alive && p.Reviving.Value == NetworkObjectId && (p.transform.position - transform.position).magnitude < 3.5f) n++; return n; } }
        /// <summary>Server only: a player who was just brought back is safe for a moment.</summary>
        public bool Shielded => Time.time < shield; float shield;
        double Now => NetworkManager ? NetworkManager.ServerTime.Time : 0; public bool Away => Life is Life.Dead or Life.Escaped; public bool GhostActive => IsSpawned && Life == Life.Dead && GhostEnd.Value > Now; public float GhostLeft => Mathf.Max(0, (float)(GhostEnd.Value - Now)); public float GhostWait => Mathf.Max(0, (float)(GhostReady.Value - Now));
        public static PlayerAvatar ById(ulong id) { if (id != 0) foreach (var p in All) if (p.NetworkObjectId == id) return p; return null; }

        /// <summary>Level 4: how much of the take is in the can, 0 to 100. FilmBreak is server only: after a scene nobody films this player for a while.</summary>
        public readonly NetworkVariable<byte> Filmed = new(); [System.NonSerialized] public float film; float filmFree, sceneT; BodyRig.Pose scene; public bool FilmBreak => Time.time < filmFree; public bool InScene => Time.time < sceneT;
        public void Break(float s) { filmFree = Time.time + s; film = 0; } public void KissScene(BodyRig.Pose p, float s) { scene = p; sceneT = Time.time + s; }

        public GameObject bodyPrefab;
        /// <summary>The lizard is low, fast and quiet, but takes more damage and tires sooner.</summary>
        public bool IsLizard => Skin.Value == 1; public float StandHeight => IsLizard ? .72f : 1.8f; public float TagHeight => IsLizard ? .95f : 2.08f; [System.NonSerialized] public GameObject held; public Vector3 BodyForward => Quaternion.Euler(0, bodyYaw, 0) * Vector3.forward;
        public Life Life => (Life)LifeVar.Value; public string PlayerName => NameVar.Value.Length > 0 ? NameVar.Value.ToString() : "Wanderer"; public new bool IsHost => OwnerClientId == NetworkManager.ServerClientId;
        public float ServerSpeed { get; private set; } public Vector3 Velocity { get; private set; } public Vector3 Eye => transform.position + Vector3.up * (IsLizard ? Life == Life.Downed ? .3f : Crouched.Value ? .36f : .5f : Life == Life.Downed ? .45f : Crouched.Value ? 1.02f : 1.66f);
        public Vector3 LookDir => transform.rotation * Quaternion.Euler(Pitch.Value, 0, 0) * Vector3.forward; public BodyRig Rig { get; private set; } public Light Lamp { get; private set; } public VoiceChat Voice { get; private set; } public PlayerController Control { get; private set; }
        /// <summary>Slot in the hand. The flashlight only shines while it is the selected item; Flash remembers its switch.</summary>
        public readonly NetworkVariable<byte> Sel = new(0, Any, Own); public ItemType InHand => Sel.Value < Inventory.Size ? Inv.Value[Sel.Value] : ItemType.None;
        public bool LampOn => Flash.Value && Life == Life.Alive && InHand == ItemType.Flashlight;
        Vector3 lastPos; GameObject body; float hurtSound, bodyYaw; bool turning, bodyShown = true; Material heldLens, heldGlass; ItemType heldType;

        public static Color SlotColor(int s) => (s % 6) switch { 0 => new Color(.95f, .45f, .1f), 1 => new Color(.15f, .6f, .95f), 2 => new Color(.35f, .85f, .25f), 3 => new Color(.9f, .2f, .5f), 4 => new Color(.95f, .95f, .9f), _ => new Color(.6f, .35f, .95f) };

        public override void OnNetworkSpawn()
        {
            All.Add(this); Voice = GetComponent<VoiceChat>(); if (IsServer) { int s = 0; while (All.Exists(p => p != this && p.Slot.Value == s)) s++; Slot.Value = (byte)s; GiveTorch(); }
            if (IsOwner) Skin.Value = (byte)(Prefs.Lizard ? 1 : 0); BuildBody(); lastPos = transform.position; if (IsOwner) { Local = this; NameVar.Value = Trim(Prefs.Name); Control = gameObject.AddComponent<PlayerController>(); Control.Init(this); if (LevelInstance.Current) EnterLevel(); }
            Skin.OnValueChanged += (_, _) => { BuildBody(); if (Control) Control.OnSkin(); }; Slot.OnValueChanged += (_, _) => Paint(); LifeVar.OnValueChanged += OnLife; Health.OnValueChanged += OnHealth; Flash.OnValueChanged += (_, on) => { if (!IsOwner) Sfx.Play(on ? "flashlight_on" : "flashlight_off", Eye, .5f, 9); };
        }
        static FixedString32Bytes Trim(string s) { s = string.IsNullOrWhiteSpace(s) ? "Wanderer" : s.Trim(); if (s.Length > 14) s = s[..14]; while (System.Text.Encoding.UTF8.GetByteCount(s) > 28) s = s[..^1]; return s; }
        public override void OnNetworkDespawn() { All.Remove(this); if (IsServer && !IsOwner && GameDirector.I) GameDirector.I.PlayerGone(Inv.Value, transform.position, PlayerName); if (Local == this) { Local = null; if (Control) Control.Release(); } }

        // ------------------------------------------------------------------ visuals
        void BuildBody()
        {
            if (body) Destroy(body); if (Lamp) Destroy(Lamp.gameObject); bodyShown = true; bodyYaw = transform.eulerAngles.y;
            var lizard = IsLizard ? GameAssets.Prop("Lizard") : null; body = Instantiate(lizard ? lizard : bodyPrefab, transform); body.transform.localPosition = Vector3.zero; Rig = body.AddComponent<BodyRig>(); if (lizard) Rig.style = BodyRig.Style.Lizard; Rig.Bind(); Rig.Step += Step;
            var g = new GameObject("Lamp"); g.transform.SetParent(transform, false); Lamp = g.AddComponent<Light>(); SetupLamp(Lamp);
            if (IsOwner) ShowBody(false);
            foreach (var r in body.GetComponentsInChildren<SkinnedMeshRenderer>()) r.updateWhenOffscreen = true; Paint();
            if (lizard) foreach (var r in body.GetComponentsInChildren<Renderer>()) foreach (var m in r.materials) if (m.name.StartsWith("EmissiveWhite")) m.SetColor("_EmissionColor", Color.black);   // the head lamp of the model stays off, the light comes from the item
        }
        /// <summary>The owner sees the own body only through the camera behind the lizard; otherwise it just casts a shadow.</summary>
        public void ShowBody(bool on) { if (!body || on == bodyShown) return; bodyShown = on; foreach (var r in body.GetComponentsInChildren<Renderer>()) r.shadowCastingMode = on ? ShadowCastingMode.On : ShadowCastingMode.ShadowsOnly; }
        public static void SetupLamp(Light l)
        {
            l.type = LightType.Spot; l.spotAngle = 58; l.innerSpotAngle = 18; l.range = 30; l.intensity = 70; l.color = new Color(1f, .95f, .84f); l.shadows = LightShadows.Soft; l.shadowNearPlane = .25f; l.shadowBias = .03f; l.shadowNormalBias = .25f; l.cookie = GameAssets.I.flashCookie; l.enabled = false;
        }
        public static void PaintSuit(GameObject go, int slot)
        {
            foreach (var r in go.GetComponentsInChildren<Renderer>()) { var ms = r.materials; foreach (var m in ms) if (m.name.StartsWith("Suit_Accent")) m.SetColor("_BaseColor", SlotColor(slot)); r.materials = ms; }
        }
        /// <summary>The lizard carries the selected item in its mouth. Seen through its own eyes there is nothing to show.</summary>
        void Snout()
        {
            var t = IsLizard && Life == Life.Alive && !(IsOwner && !bodyShown) ? InHand : ItemType.None; if (t != heldType) { heldType = t; if (held) Destroy(held); held = t == ItemType.None ? null : Grip.Build(t, transform, false, out heldLens, out heldGlass).gameObject; } if (held && t == ItemType.Flashlight) Grip.Glow(heldLens, heldGlass, LampOn);
        }
        void Paint() { if (body) PaintSuit(body, Slot.Value); if (Control) Control.Paint(Slot.Value); }

        void Step(float loud)
        {
            if (Life != Life.Alive) return; bool sneak = Crouched.Value; Sfx.Play(StepSound(transform.position), transform.position, (sneak ? .1f : Mathf.Lerp(.28f, .75f, loud)) * (IsOwner ? .7f : 1) * (IsLizard ? .4f : 1), sneak ? 5 : IsLizard ? 12 : 20, .1f); if (IsOwner && Control) Control.OnStep(loud);
        }
        public static string StepSound(Vector3 p) { var L = LevelInstance.Current; if (!L) return "step_carpet"; return L.data.index switch { 2 => Mathf.PerlinNoise(p.x * .3f, p.z * .3f) > .6f ? "step_wet" : "step_concrete", 3 => Mathf.PerlinNoise(p.x * .4f, p.z * .4f) > .5f ? "step_wet" : "step_concrete", 4 => L.data.In(L.data.CellOf(p).x, L.data.CellOf(p).y) && L.data.theme[L.data.CellOf(p).x, L.data.CellOf(p).y] == 1 ? "step_metal" : "step_concrete", 5 => L.data.In(L.data.CellOf(p).x, L.data.CellOf(p).y) && L.data.theme[L.data.CellOf(p).x, L.data.CellOf(p).y] == 0 ? "step_carpet" : "step_concrete", 6 => L.data.In(L.data.CellOf(p).x, L.data.CellOf(p).y) && L.data.theme[L.data.CellOf(p).x, L.data.CellOf(p).y] is 2 or 4 ? "step_concrete" : "step_carpet", _ => "step_carpet" }; }

        void OnLife(byte o, byte n)
        {
            var l = (Life)n; if (l == Life.Downed) Sfx.Play("player_down", Eye, 1, 30); else if (l == Life.Dead) Sfx.Play("player_death", Eye, 1, 40); else if (l == Life.Alive && ((Life)o == Life.Downed || (Life)o == Life.Dead && GameDirector.I && GameDirector.I.Phase == Phase.Playing)) Sfx.Play("revive", Eye, .9f, 20);
            if (IsServer && l == Life.Dead && GameDirector.I) GameDirector.I.SoulFor();
            if (IsOwner && Control) Control.OnLife((Life)o, l);
        }
        void OnHealth(float o, float n) { if (n < o - 2 && Time.time > hurtSound) { hurtSound = Time.time + .5f; Sfx.Play("player_hurt", Eye, .8f, 18); } if (n < o && IsOwner && Control) Control.OnHurt(o - n); }

        void Update()
        {
            float dt = Mathf.Max(Time.deltaTime, 1e-4f); var v = (transform.position - lastPos) / dt; lastPos = transform.position; if (v.sqrMagnitude > 400) v = Vector3.zero; Velocity = Vector3.Lerp(Velocity, v, 1 - Mathf.Exp(-dt * 12)); ServerSpeed = new Vector2(Velocity.x, Velocity.z).magnitude;
            bool vis = Life != Life.Escaped; if (body.activeSelf != vis) body.SetActive(vis); bool alive = Life == Life.Alive;
            if (IsLizard) Turn(dt, alive); Rig.velocity = alive ? body.transform.InverseTransformDirection(Velocity) : Vector3.zero; Rig.crouch = alive && Crouched.Value ? 1 : 0; Rig.pitch = alive ? Pitch.Value : 0; if (!IsLizard && !IsOwner) Rig.Hold(alive ? InHand : ItemType.None); Snout(); Rig.torchOn = LampOn; Rig.collapse = Life is Life.Downed or Life.Dead ? 1 : 0; Rig.emote = !alive ? BodyRig.Pose.None : InScene ? scene : (BodyRig.Pose)Emote.Value; Rig.talking = Voice && Voice.Level > .05f;
            if (IsServer && Life == Life.Downed) Lying();
        }

        /// <summary>Server: helpers lift the player in 10 s alone or 7 s together. The bleeding waits meanwhile; without help the progress fades again.</summary>
        void Lying()
        {
            int n = Helpers; float r = ReviveProg.Value; r = n == 0 ? Mathf.MoveTowards(r, 0, Time.deltaTime * .5f) : r + Time.deltaTime / (n > 1 ? ReviveTogether : ReviveAlone);
            if (r >= 1) { ReviveProg.Value = 0; Health.Value = 45; LifeVar.Value = (byte)Life.Alive; return; } ReviveProg.Value = r; if (n > 0) return;
            Bleed.Value = Mathf.Max(0, Bleed.Value - Time.deltaTime); if (Bleed.Value <= 0) { ReviveProg.Value = 0; LifeVar.Value = (byte)Life.Dead; GameDirector.I.DropAll(this); }
        }

        /// <summary>The lizard body follows the walking direction; standing still, only the head follows the view until it cannot turn further.</summary>
        void Turn(float dt, bool alive)
        {
            float look = transform.eulerAngles.y, old = bodyYaw; if (alive)
            {
                if (ServerSpeed > .5f) { bodyYaw = Mathf.LerpAngle(bodyYaw, Mathf.Atan2(Velocity.x, Velocity.z) * Mathf.Rad2Deg, 1 - Mathf.Exp(-dt * 9)); turning = false; }
                else { float off = Mathf.Abs(Mathf.DeltaAngle(bodyYaw, look)); if (off > 115) turning = true; else if (off < 12) turning = false; if (turning) bodyYaw = Mathf.MoveTowardsAngle(bodyYaw, look, dt * 260); }
            }
            var facing = Quaternion.Euler(0, bodyYaw, 0); body.transform.SetPositionAndRotation(transform.position + facing * Vector3.back * .35f, facing); Rig.lookYaw = alive ? Mathf.Clamp(Mathf.DeltaAngle(bodyYaw, look), -75, 75) : 0; Rig.turn = Mathf.Lerp(Rig.turn, Mathf.Clamp(Mathf.DeltaAngle(old, bodyYaw) / dt, -300, 300), 1 - Mathf.Exp(-dt * 8)); Rig.holding = held;
        }

        void LateUpdate()
        {
            if (held && IsLizard) { Rig.Snout(out var hp, out var hq); held.transform.SetPositionAndRotation(hp, heldType == ItemType.Flashlight ? hq : hq * Quaternion.Euler(0, 0, 90)); held.transform.localScale = Vector3.one * .8f; var hr = held.GetComponentInChildren<Renderer>(); if (hr) held.transform.position += hp - hr.bounds.center; }
            if (IsOwner) { Lamp.enabled = false; return; } Lamp.enabled = LampOn; if (!LampOn) return;
            var q = Quaternion.LookRotation(LookDir); if (IsLizard) { Lamp.transform.SetPositionAndRotation(Rig.HeadT.position + q * new Vector3(0, .08f, .36f), q); return; } Lamp.transform.SetPositionAndRotation(Rig.TorchLens(out var lp) ? lp : Eye + q * Vector3.forward * .3f, q);
        }

        // ------------------------------------------------------------------ level changes
        public void EnterLevel()
        {
            if (!IsOwner || !LevelInstance.Current) return; var D = LevelInstance.Current.data; float a = Slot.Value * 60 * Mathf.Deg2Rad; var off = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * (D.index is 3 or 4 ? .5f : D.index == 0 ? .7f : 1.2f);
            Teleport(D.spawn + off + Vector3.up * .05f, D.spawnYaw); if (Control) Control.OnEnterLevel(D);
        }
        public void Teleport(Vector3 p, float yaw) { var cc = GetComponent<CharacterController>(); bool was = cc.enabled; cc.enabled = false; GetComponent<NetworkTransform>().Teleport(p, Quaternion.Euler(0, yaw, 0), Vector3.one); transform.SetPositionAndRotation(p, Quaternion.Euler(0, yaw, 0)); lastPos = p; bodyYaw = yaw; cc.enabled = was; if (Control) Control.SetYaw(yaw); }

        // ------------------------------------------------------------------ server side
        /// <summary>Everybody starts with a flashlight and gets a new one on the next level if the old one was left behind.</summary>
        void GiveTorch() { if (!HasItem(ItemType.Flashlight)) ServerGive(ItemType.Flashlight); }
        public void ServerReset(bool full) { GhostEnd.Value = GhostReady.Value = 0; GhostTarget.Value = 0; Health.Value = full || Life != Life.Alive ? 100 : Mathf.Max(Health.Value, 60); LifeVar.Value = (byte)Life.Alive; Bleed.Value = 0; ReviveProg.Value = 0; shield = 0; Filmed.Value = 0; film = filmFree = 0; var inv = Inv.Value; for (int i = 0; i < Inventory.Size; i++) if (full || inv[i] is ItemType.Fuse or ItemType.Soul) inv[i] = ItemType.None; Inv.Value = inv; GiveTorch(); }
        public bool ServerGive(ItemType t) { var i = Inv.Value; int s = i.Find(ItemType.None); if (s < 0) return false; i[s] = t; Inv.Value = i; return true; }
        public bool ServerTake(ItemType t) { var i = Inv.Value; int s = i.Find(t); if (s < 0) return false; i[s] = ItemType.None; Inv.Value = i; return true; }
        public void ServerDamage(float amount, string cause, NetworkObject by = null)
        {
            if (!IsServer || Life != Life.Alive || Shielded || GameDirector.I.Phase != Phase.Playing) return; float h = Health.Value - amount * GameDirector.I.DamageMul * (IsLizard ? 1.2f : 1); Health.Value = Mathf.Max(0, h); if (by) HitRpc(by);
            if (h > 0) return; LifeVar.Value = (byte)Life.Downed; Bleed.Value = 50; ReviveProg.Value = 0; GameDirector.I.Downs.Value++; GameDirector.I.ToastRpc($"{PlayerName} liegt am Boden!", $"{PlayerName} is down!");
        }
        /// <summary>A dead player asks to speak to the one they watch: five seconds, then half a minute of silence.</summary>
        [Rpc(SendTo.Server, InvokePermission = RpcInvokePermission.Owner)] public void GhostRpc(ulong target)
        {
            var t = ById(target); if (Life != Life.Dead || GameDirector.I.Phase != Phase.Playing || GhostReady.Value > Now || !t || t.Away) return; GhostTarget.Value = target; GhostEnd.Value = Now + GhostTalk; GhostReady.Value = Now + GhostPause;
        }
        [Rpc(SendTo.Owner)] void HitRpc(NetworkObjectReference by) { if (Control) Control.OnHit(by.TryGet(out var o) ? o.transform : null); }
        [Rpc(SendTo.Server, InvokePermission = RpcInvokePermission.Owner)] public void SelfDamageRpc(float a, bool fell) { ServerDamage(Mathf.Clamp(a, 0, 40), fell ? "fall" : "mind"); }
        /// <summary>Server: a soul was redeemed, the dead player stands at the button again.</summary>
        public void ServerReturn(Vector3 at, float yaw) { if (Life != Life.Dead) return; shield = Time.time + 2.5f; GhostEnd.Value = GhostReady.Value = 0; GhostTarget.Value = 0; Health.Value = 60; Bleed.Value = 0; GiveTorch(); ReturnRpc(at, yaw); LifeVar.Value = (byte)Life.Alive; }
        [Rpc(SendTo.Owner)] void ReturnRpc(Vector3 at, float yaw) { Teleport(at, yaw); if (Control) Control.OnReturn(at); }
        [Rpc(SendTo.Server, InvokePermission = RpcInvokePermission.Owner)]
        public void UseItemRpc(int slot, Vector3 dir)
        {
            if (Life != Life.Alive || slot < 0 || slot >= Inventory.Size) return; var inv = Inv.Value; var t = inv[slot]; var D = GameDirector.I;
            switch (t)
            {
                case ItemType.Almond: Health.Value = Mathf.Min(100, Health.Value + 10); D.SoundRpc("drink", Eye, .8f, 12); break;
                case ItemType.Medkit: if (Health.Value >= 99) return; Health.Value = Mathf.Min(100, Health.Value + 60); D.SoundRpc("bandage", Eye, .8f, 12); break;
                case ItemType.Battery: D.SoundRpc("battery_insert", Eye, .8f, 10); break;
                case ItemType.Glowstick: D.SoundRpc("glowstick_crack", Eye, .9f, 14); D.DropItem(ItemType.Glowstick, Eye + dir.normalized * .5f, dir.normalized * 8 + Vector3.up * 1.5f, true); break;
                default: return;
            }
            inv[slot] = ItemType.None; Inv.Value = inv; UsedRpc((byte)t);
        }
        [Rpc(SendTo.Owner)] void UsedRpc(byte t) { if (Control) Control.OnUsed((ItemType)t); }
        [Rpc(SendTo.Server, InvokePermission = RpcInvokePermission.Owner)] public void DropRpc(int slot, Vector3 dir, float speed)
        {
            if (Life != Life.Alive || slot < 0 || slot >= Inventory.Size) return; var inv = Inv.Value; if (inv[slot] == ItemType.None) return; dir.Normalize();
            float reach = Physics.SphereCast(Eye, .08f, dir, out var h, .5f, 1) ? Mathf.Max(0, h.distance - .02f) : .5f;   // never through a wall
            GameDirector.I.DropItem(inv[slot], Eye + dir * reach, dir * Mathf.Clamp(speed, 0, 4), false); inv[slot] = ItemType.None; Inv.Value = inv;
        }
        /// <summary>Moves an item to another slot; whatever lies there takes its place.</summary>
        [Rpc(SendTo.Server, InvokePermission = RpcInvokePermission.Owner)] public void SwapRpc(int from, int to) { if (Life != Life.Alive || from == to || from < 0 || to < 0 || from >= Inventory.Size || to >= Inventory.Size) return; var inv = Inv.Value; (inv[from], inv[to]) = (inv[to], inv[from]); Inv.Value = inv; }

        public bool HasSpace => Inv.Value.Find(ItemType.None) >= 0; public bool HasItem(ItemType t) => Inv.Value.Find(t) >= 0;
    }
}
