using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Backrooms
{
    /// <summary>Owner-only: input, camera, stamina, sanity, flashlight battery, interaction.</summary>
    [DefaultExecutionOrder(10)] public class PlayerController : MonoBehaviour
    {
        public const float Walk = 3.05f, Sprint = 5.35f, Sneak = 1.45f;
        public PlayerAvatar me; public float stamina = 1, battery = 1, sanity = 100; public int selected; public string prompt; public float holdProgress; public bool tired; public PlayerAvatar spectating;
        public Light ViewLamp => lamp;
        CharacterController cc; Camera cam; float yaw, pitch, vy, bobT, height = 1.8f, shake, hurt, glitch, holdT, nextHalluc, nextSelf, dip, sprintLock, camRoll, airTime, aimDist = 6; Light spill; Vector3 move, safe; Light lamp; Transform view; BodyRig arms; GameObject itemModel; Material itemLens, itemGlass; ItemType shownItem; float raise, useT; bool usePending; Interactable aimed; DroppedItem aimedItem; PlayerAvatar aimedPlayer; bool wasGround; AudioReverbFilter reverb; Vector3 sway; GameObject ghost; float ghostT; Transform killer; float killerT; bool stillHolding;
        public static bool InputBlocked; public static PlayerController I; public Vector2 botMove; public bool bot, botSprint; public float botYaw, botPitch; public PlayerAvatar botRevive;
        public const float LizardWalk = 3.3f, LizardSprint = 6.2f; float camDist = 1.9f; bool Third => me.IsLizard && !Prefs.LizardFirstPerson;

        public void Init(PlayerAvatar a)
        {
            I = this; me = a; cc = GetComponent<CharacterController>(); cc.enabled = true; cam = Camera.main; cam.nearClipPlane = .04f; cam.farClipPlane = 140; cam.transform.SetParent(null); reverb = cam.GetComponent<AudioReverbFilter>();
            var l = new GameObject("ViewLamp"); lamp = l.AddComponent<Light>(); PlayerAvatar.SetupLamp(lamp); view = new GameObject("View").transform; view.SetParent(cam.transform, false); var sg = new GameObject("spill"); sg.transform.SetParent(view, false); sg.transform.localPosition = new Vector3(0, .1f, .15f); spill = sg.AddComponent<Light>(); spill.type = LightType.Point; spill.range = 1.3f; spill.intensity = .22f; spill.color = lamp.color; spill.shadows = LightShadows.None;
            var pf = Resources.Load<GameObject>("HazmatArms"); if (pf) { var g = Instantiate(pf, view); g.transform.localPosition = new Vector3(0, -1.6f, -.06f); arms = g.AddComponent<BodyRig>(); arms.Bind(); foreach (var r in g.GetComponentsInChildren<SkinnedMeshRenderer>()) { r.updateWhenOffscreen = true; r.shadowCastingMode = ShadowCastingMode.Off; } }
            Paint(a.Slot.Value); OnSkin();
        }
        static void Strip(GameObject g) { foreach (var c in g.GetComponentsInChildren<Collider>()) Destroy(c); foreach (var r in g.GetComponentsInChildren<Renderer>()) r.shadowCastingMode = ShadowCastingMode.Off; }
        public void Paint(int slot) { if (arms) PlayerAvatar.PaintSuit(arms.gameObject, slot); }
        public void OnSkin() { bool human = !me.IsLizard; if (arms) arms.gameObject.SetActive(human); if (itemModel) Destroy(itemModel); itemModel = null; shownItem = ItemType.None; raise = 0; if (arms) arms.Hold(ItemType.None); me.ShowBody(Third); height = me.StandHeight; spill.transform.SetParent(Third ? me.transform : view, false); spill.transform.localPosition = Third ? new Vector3(0, .95f, -.25f) : new Vector3(0, .1f, .15f); spill.range = Third ? 2.6f : 1.3f; spill.intensity = Third ? .7f : .22f; }
        public void Release() { I = null; if (lamp) Destroy(lamp.gameObject); if (view) Destroy(view.gameObject); if (ghost) Destroy(ghost); Sfx.Bed("chase_music", 0); Sfx.Bed("whisper_loop", 0); Sfx.Bed("heartbeat_loop", 0); Sfx.Bed("breath_tired_loop", 0); }
        public void SetYaw(float y) { yaw = y; botYaw = y; }
        public void OnEnterLevel(LevelData D) { safe = D.spawn; pitch = 0; vy = 0; stamina = 1; if (D.index <= 1) { sanity = 100; battery = 1; } if (reverb) reverb.reverbPreset = LevelInstance.Current.Reverb; if (D.index > 0) { Sfx.Play2D("level_intro", .9f); glitch = 1; } spectating = null; killerT = 0; sceneT = 0; }
        public void OnHurt(float a) { hurt = Mathf.Clamp01(hurt + a / 45); shake = Mathf.Max(shake, .5f); }
        public void OnHit(Transform by) { shake = 1.2f; glitch = 1; Sfx.Play2D("stinger", .85f); if (by) { killer = by; killerT = .45f; } }
        float sceneT; Vector3 sceneAt; Transform sceneWith;
        /// <summary>Level 4: cut into a scene. For a moment the feet stay put and the view goes to the face of the other one.</summary>
        public void OnScene(Transform with, Vector3 at, bool cut) { sceneWith = with; sceneAt = at; sceneT = Time.time + 1.5f; move = Vector3.zero; vy = 0; if (cut) { safe = transform.position; glitch = 1; Sfx.Play2D("noclip_whoosh", .35f); } }
        public void OnKiss(float cost) { sanity = Mathf.Max(0, sanity - cost); shake = Mathf.Max(shake, .35f); glitch = Mathf.Max(glitch, .45f); }
        public void OnStep(float l) => dip = .5f + l;
        public void OnLife(Life o, Life n) { holdT = 0; useT = 0; usePending = false; if (n == Life.Escaped) Sfx.Play2D("objective_done", .8f); if (n is Life.Alive or Life.Downed) spectating = null; if (n == Life.Alive && me.Watch.Value != 0) me.Watch.Value = 0; }
        public void OnReturn(Vector3 at) { safe = at; vy = 0; pitch = 0; stamina = 1; glitch = 1; hurt = 0; sanity = Mathf.Max(sanity, 60); }
        public void OnUsed(ItemType t) { if (t == ItemType.Almond) sanity = Mathf.Min(100, sanity + 45); if (t == ItemType.Battery) battery = 1; }

        static bool Key(Key k) => !InputBlocked && Keyboard.current != null && Keyboard.current[k].isPressed; static bool Down(Key k) => !InputBlocked && Keyboard.current != null && Keyboard.current[k].wasPressedThisFrame;

        void Update()
        {
            if (!me || !me.IsSpawned) return; float dt = Time.deltaTime; var life = me.Life; var ph = GameDirector.I ? GameDirector.I.Phase : Phase.Lobby;
            if (!InputBlocked && Mouse.current != null && Cursor.lockState == CursorLockMode.Locked && !bot) { var d = Mouse.current.delta.ReadValue() * (.075f * Prefs.Sens); yaw += d.x; pitch = Mathf.Clamp(pitch + (Prefs.InvertY ? d.y : -d.y), -86, 86); }
            if (bot) { yaw = Mathf.LerpAngle(yaw, botYaw, dt * 8); pitch = Mathf.Lerp(pitch, botPitch, dt * 8); }
            if (Time.time < sceneT) { var d = (sceneWith ? sceneWith.GetComponent<PlayerAvatar>().Eye : sceneAt) - me.Eye; float k = 1 - Mathf.Exp(-dt * 9); yaw = Mathf.LerpAngle(yaw, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, k); pitch = Mathf.Lerp(pitch, -Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg, k); botYaw = yaw; botPitch = pitch; }
            if (life is Life.Alive or Life.Downed) Move(dt, life); if (life == Life.Alive) { Actions(); Aim(dt); } else { prompt = null; holdT = 0; holdProgress = 0; if (life != Life.Downed) Spectate(); }
            var help = life != Life.Alive ? null : bot ? botRevive : Key(UnityEngine.InputSystem.Key.E) ? aimedPlayer : null; ulong hid = help && help.Life == Life.Downed ? help.NetworkObjectId : 0; if (me.Reviving.Value != hid) me.Reviving.Value = hid;
            Mind(dt, life); if (me.Life == Life.Alive || me.Life == Life.Downed) { transform.rotation = Quaternion.Euler(0, yaw, 0); if (Mathf.Abs(me.Pitch.Value - pitch) > .7f) me.Pitch.Value = pitch; }
        }

        void Move(float dt, Life life)
        {
            Vector2 i = Vector2.zero; if (Key(UnityEngine.InputSystem.Key.W)) i.y++; if (Key(UnityEngine.InputSystem.Key.S)) i.y--; if (Key(UnityEngine.InputSystem.Key.D)) i.x++; if (Key(UnityEngine.InputSystem.Key.A)) i.x--; if (bot) i = botMove; i = Time.time < sceneT ? Vector2.zero : Vector2.ClampMagnitude(i, 1);
            bool sneak = Key(UnityEngine.InputSystem.Key.LeftCtrl) || Key(UnityEngine.InputSystem.Key.C); if (!sneak && height < me.StandHeight - .1f && Physics.SphereCast(transform.position + Vector3.up * (me.IsLizard ? .3f : .5f), .27f, Vector3.up, out _, me.IsLizard ? .16f : 1.0f, 1)) sneak = true; bool want = (bot ? botSprint : Key(UnityEngine.InputSystem.Key.LeftShift)) && i.y > .1f && !sneak; if (life == Life.Downed) { sneak = true; want = false; }
            if (stamina <= 0) tired = true; if (tired && stamina > .35f) tired = false; bool run = want && !tired; stamina = Mathf.Clamp01(stamina + (run && i.sqrMagnitude > .1f ? -dt / (me.IsLizard ? 5.5f : 7.5f) : dt / (i.sqrMagnitude > .1f ? 9f : 5.5f)));
            float sp = life == Life.Downed ? .55f : sneak ? Sneak : me.IsLizard ? run ? LizardSprint : LizardWalk : run ? Sprint : Walk; if (me.Emote.Value != 0 && i.sqrMagnitude > .1f) me.Emote.Value = 0;
            Vector3 wish = Quaternion.Euler(0, yaw, 0) * new Vector3(i.x, 0, i.y) * sp; move = Vector3.Lerp(move, wish, 1 - Mathf.Exp(-dt * (cc.isGrounded ? 11 : 3)));
            if (cc.isGrounded) { if (!wasGround && airTime > .35f) { Sfx.Play("land", transform.position, .6f, 14); dip = 2; } airTime = 0; vy = -3; if (Down(UnityEngine.InputSystem.Key.Space) && !sneak && life == Life.Alive && stamina > .08f) { vy = me.IsLizard ? 5 : 4.4f; stamina -= .07f; Sfx.Play("jump_cloth", transform.position, .4f, 8); } if (transform.position.y > -.3f && Time.frameCount % 40 == 0) safe = transform.position; } else { vy -= 13.5f * dt; airTime += dt; }
            wasGround = cc.isGrounded; height = Mathf.MoveTowards(height, me.IsLizard ? life == Life.Downed || sneak ? .57f : .72f : life == Life.Downed ? .7f : sneak ? 1.12f : 1.8f, dt * 5); cc.height = height; cc.center = Vector3.up * height * .5f; var push = Vector3.zero; foreach (var p in PlayerAvatar.All) if (p != me && p.Life == Life.Alive) { var d = transform.position - p.transform.position; if (Mathf.Abs(d.y) > 1.5f) continue; d.y = 0; float m = d.magnitude; if (m < .62f) push += (m > .01f ? d / m : Quaternion.Euler(0, me.Slot.Value * 60, 0) * Vector3.forward) * ((.62f - m) * 4); } push = Vector3.ClampMagnitude(push, 1.2f); // always weaker than walking, so nobody can block a door
            if (me.IsLizard && life == Life.Alive && Physics.SphereCast(transform.position + Vector3.up * .38f, .1f, me.BodyForward, out var nose, .44f, 1)) push -= me.BodyForward * Mathf.Min((.44f - nose.distance) / Mathf.Max(dt, .004f) * .5f, 7);   // keeps the snout out of walls
            if (cc.enabled) cc.Move((move + push + Vector3.up * vy) * dt); if (me.Crouched.Value != sneak) me.Crouched.Value = sneak;
            if (transform.position.y < -7.5f) { me.SelfDamageRpc(25, true); sanity = Mathf.Max(5, sanity - 20); glitch = 1.4f; Sfx.Play2D("noclip_whoosh", 1); me.Teleport(safe + Vector3.up * .1f, yaw + 180); vy = 0; }
        }

        void Actions()
        {
            if (me.IsLizard && Down(UnityEngine.InputSystem.Key.R)) { Prefs.LizardFirstPerson = !Prefs.LizardFirstPerson; OnSkin(); } for (int i = 0; i < 4; i++) if (Down(UnityEngine.InputSystem.Key.Digit1 + i)) selected = i; for (int i = 0; i < 4; i++) if (Down(UnityEngine.InputSystem.Key.Digit5 + i)) me.Emote.Value = (byte)(me.Emote.Value == i + 1 ? 0 : i + 1);
            var m = Mouse.current; if (m != null && !InputBlocked && Cursor.lockState == CursorLockMode.Locked) { float s = m.scroll.ReadValue().y; if (s != 0) selected = (selected + (s > 0 ? Inventory.Hot - 1 : 1)) % Inventory.Hot; if (m.leftButton.wasPressedThisFrame) UseSelected(); if (m.middleButton.wasPressedThisFrame) Ping(); }
            if (Down(UnityEngine.InputSystem.Key.Q)) me.DropRpc(selected, me.LookDir, 2.5f); if (me.Sel.Value != selected) { me.Sel.Value = (byte)selected; useT = 0; usePending = false; }
            if (useT > 0) { useT -= Time.deltaTime; if (usePending && useT < UseTime * .35f) { usePending = false; me.UseItemRpc(selected, cam.transform.forward); } }
        }
        const float UseTime = .6f;
        /// <summary>Left click. The flashlight switches on and off, everything else is used up after a short movement of the hand.</summary>
        public void UseSelected()
        {
            var it = me.Inv.Value[selected]; if (useT > 0 || !Items.Usable(it)) return; if (it == ItemType.Flashlight) { ToggleLamp(); useT = .16f; return; }
            if (it == ItemType.Medkit && me.Health.Value >= 99) { Sfx.Play2D("ui_hover", .5f); GameUI.I.Note(Loc.T("Du bist unverletzt.", "You are not hurt.")); return; } if (it == ItemType.Battery && battery > .98f) { Sfx.Play2D("ui_hover", .5f); GameUI.I.Note(Loc.T("Die Lampe ist voll geladen.", "The flashlight is fully charged.")); return; }
            useT = UseTime; usePending = true;
        }
        /// <summary>Shows the selected item in the hand; a change lowers the arm and brings the new thing up.</summary>
        void ShowItem(float dt)
        {
            var it = me.Life == Life.Alive ? me.InHand : ItemType.None; if (it != shownItem) { raise = shownItem == ItemType.None ? 0 : Mathf.MoveTowards(raise, 0, dt * 7); if (raise > 0) return; Swap(it); } else raise = Mathf.MoveTowards(raise, it == ItemType.None ? 0 : 1, dt * 4.5f);
        }
        void Swap(ItemType it)
        {
            shownItem = it; raise = 0; if (itemModel) Destroy(itemModel); itemModel = null; if (Third) return;
            if (arms && !me.IsLizard) { arms.Hold(it); if (arms.HeldRoot) Strip(arms.HeldRoot.gameObject); } else if (it != ItemType.None) { itemModel = Grip.Build(it, view, false, out itemLens, out itemGlass).gameObject; Strip(itemModel); }
        }
        public void ToggleLamp() { bool on = !me.Flash.Value && battery > 0; if (on == me.Flash.Value) { Sfx.Play2D("flashlight_off", .5f); return; } me.Flash.Value = on; Sfx.Play2D(on ? "flashlight_on" : "flashlight_off", .6f); }
        void Ping() { var c = cam.transform; Vector3 p = Physics.Raycast(c.position, c.forward, out var h, 40, 1) ? h.point + h.normal * .15f : c.position + c.forward * 12; GameDirector.I.PingRpc(p, me.Slot.Value, me.PlayerName); }

        // ------------------------------------------------------------------ interaction: generous cone instead of pixel hunting
        void Aim(float dt)
        {
            var L = LevelInstance.Current; prompt = null; if (!L) return; Vector3 c = cam.transform.position, o = Third ? me.Eye : c, f = cam.transform.forward; float best = 0; Interactable bi = null; DroppedItem bd = null; PlayerAvatar bp = null;
            float Score(Vector3 p, float range) { var d = p - o; float m = d.magnitude; if (m > range) return 0; float dot = Vector3.Dot((p - c).normalized, f); if (dot < (m < 1 ? .6f : .86f) || L.data.Blocked(o.x, o.z, Mathf.Lerp(p.x, o.x, .12f), Mathf.Lerp(p.z, o.z, .12f))) return 0; return dot + (1 - m / range) * .12f; }
            foreach (var it in L.items) { if ((it.Focus - o).sqrMagnitude > 9 || it.Prompt(me, out _) == null) continue; float s = Score(it.Focus, 2.8f); if (s > best) { best = s; bi = it; } }
            foreach (var d in DroppedItem.All) if (!d.Lit.Value) { float s = Score(d.Aim, 2.8f); if (s > best) { best = s; bi = null; bd = d; } }
            foreach (var p in PlayerAvatar.All) if (p != me && p.Life == Life.Downed) { float s = Score(p.transform.position + Vector3.up * .3f, 2.8f) + .2f; if (s > .5f && s > best) { best = s; bi = null; bd = null; bp = p; } }
            if (bi != aimed || bd != aimedItem || bp != aimedPlayer) { holdT = 0; stillHolding = false; } aimed = bi; aimedItem = bd; aimedPlayer = bp; float hold = 0;
            if (bi) prompt = bi.Prompt(me, out hold); else if (bd) prompt = me.HasSpace ? Items.Name((ItemType)bd.Item.Value) : Loc.T("Inventar voll", "Inventory full"); else if (bp) { int n = bp.Helpers; prompt = Loc.T($"{bp.PlayerName} wiederbeleben", $"Revive {bp.PlayerName}") + (n > 1 ? Loc.T("  ·  gemeinsam", "  ·  together") : n == 1 && me.Reviving.Value != bp.NetworkObjectId ? Loc.T("  ·  mithelfen", "  ·  lend a hand") : ""); }
            holdProgress = 0; if (prompt == null) return; if (bp) { holdProgress = bp.ReviveProg.Value; return; } bool e = Key(UnityEngine.InputSystem.Key.E); if (!e) stillHolding = false;
            if (hold <= 0) { if (Down(UnityEngine.InputSystem.Key.E)) Fire(); } else if (e && !stillHolding) { holdT += dt; holdProgress = holdT / hold; if (holdT >= hold) { holdT = 0; stillHolding = true; Fire(); } } else holdT = 0;
        }
        void Fire()
        {
            if (aimedItem) { GameDirector.I.PickDroppedRpc(aimedItem.NetworkObject); return; } if (!aimed) return;
            if (aimed.kind == Kind.Keypad) { if (GameDirector.I.UsedCount(Kind.Generator) > 0) GameUI.I.OpenKeypad(aimed.id); else GameDirector.I.InteractRpc(aimed.id, 0); return; } if (aimed.kind == Kind.Note) { GameUI.I.OpenNote(aimed.def.arg); return; } GameDirector.I.InteractRpc(aimed.id, 0);
        }

        // ------------------------------------------------------------------ sanity, battery, ambience
        void Mind(float dt, Life life)
        {
            var L = LevelInstance.Current; var D = GameDirector.I; if (!L || !D) return; bool play = D.Phase == Phase.Playing && life == Life.Alive; float lightHere = L.LightAt(transform.position), threat = 0, chase = 0;
            foreach (var m in MonsterAI.All) { float d = (m.transform.position - transform.position).magnitude; if (m.Hostile && d < 14 && L.Sees(transform.position, m.transform.position)) threat = Mathf.Max(threat, 1 - d / 14); if (m.Chasing && (d < 16 || m.TargetIs(me))) chase = Mathf.Max(chase, m.TargetIs(me) ? 1 : .55f); }
            if (play)
            {
                bool friend = false; foreach (var p in PlayerAvatar.All) if (p != me && p.Life == Life.Alive && (p.transform.position - transform.position).sqrMagnitude < 100) friend = true;
                float drain = friend ? .1f : .2f; if (lightHere < .07f) drain += me.LampOn ? .25f : .75f; drain += threat * 2.2f; sanity = Mathf.Clamp(sanity - drain * D.SanityMul * dt, 0, 100); if (sanity <= 0 && Time.time > nextSelf) { nextSelf = Time.time + 2; me.SelfDamageRpc(6, false); }
                if (me.LampOn) { battery = Mathf.Max(0, battery - dt / 230); if (battery <= 0) { me.Flash.Value = false; Sfx.Play2D("flashlight_off", .7f); } }
                if (sanity < 40 && Time.time > nextHalluc) Hallucinate();
            }
            if (Mathf.Abs(me.Sanity.Value - sanity) > 1) me.Sanity.Value = sanity; float low = play ? Mathf.InverseLerp(45, 5, sanity) : 0;
            Sfx.Bed("whisper_loop", low * .55f); Sfx.Bed("chase_music", play ? chase * .75f : 0, true); Sfx.Bed("heartbeat_loop", play ? Mathf.Max(Mathf.InverseLerp(45, 10, me.Health.Value), threat * .8f) : 0); Sfx.Bed("breath_tired_loop", play && stamina < .45f ? (1 - stamina) * .6f : 0);
            if (ghost && (Time.time > ghostT || (ghost.transform.position - transform.position).magnitude < 4.5f)) { Destroy(ghost); glitch = .7f; }
        }
        void Hallucinate()
        {
            nextHalluc = Time.time + Random.Range(9, 26) * Mathf.Lerp(.5f, 1, sanity / 40); var fwd = Quaternion.Euler(0, yaw + Random.Range(-35, 35), 0) * Vector3.forward; var behind = transform.position - fwd * Random.Range(3f, 7f) + Vector3.up;
            switch (Random.Range(0, 5)) { case 0: Sfx.Play(PlayerAvatar.StepSound(transform.position), behind, .8f, 18); break; case 1: Sfx.Play("skin_mimic", behind, .6f, 20); break; case 2: Sfx.Play("bacteria_howl", transform.position + fwd * 22, .5f, 50); break; case 3: glitch = .6f; break;
                default: var pf = GameAssets.Prop("Smiler"); if (!pf || ghost) break; for (float d = 16; d > 7; d -= 1.5f) { var p = transform.position + fwd * d; if (!LevelInstance.Current.data.IsOpen((int)(p.x / LevelInstance.Current.data.C), (int)(p.z / LevelInstance.Current.data.C)) || !LevelInstance.Current.Sees(transform.position, p)) continue; ghost = Instantiate(pf, p + Vector3.up * 1.6f, Quaternion.LookRotation(-fwd)); ghostT = Time.time + 1.6f; break; } break; }
        }

        void Spectate()
        {
            var l = new List<PlayerAvatar>(); foreach (var p in PlayerAvatar.All) if (p != me && p.Life is Life.Alive or Life.Downed) if (p != me) l.Add(p); if (l.Count == 0) { spectating = null; if (me.Watch.Value != 0) me.Watch.Value = 0; return; }
            if (!spectating || !l.Contains(spectating)) spectating = l[0]; var m = Mouse.current; bool click = m != null && !InputBlocked && Cursor.lockState == CursorLockMode.Locked; int step = click && m.leftButton.wasPressedThisFrame || Down(UnityEngine.InputSystem.Key.D) || Down(UnityEngine.InputSystem.Key.RightArrow) ? 1 : click && m.rightButton.wasPressedThisFrame || Down(UnityEngine.InputSystem.Key.A) || Down(UnityEngine.InputSystem.Key.LeftArrow) ? -1 : 0;
            if (step != 0) { spectating = l[(l.IndexOf(spectating) + step + l.Count) % l.Count]; Sfx.Play2D("ui_hover", .5f); } if (me.Watch.Value != spectating.NetworkObjectId) me.Watch.Value = spectating.NetworkObjectId;
            if (Down(UnityEngine.InputSystem.Key.B)) Haunt();
        }

        /// <summary>Speak to the watched player as a ghost. The server checks the pause between two messages.</summary>
        public void Haunt() { if (me.Life == Life.Dead && spectating && me.GhostWait <= 0) me.GhostRpc(spectating.NetworkObjectId); }

        // ------------------------------------------------------------------ camera
        void LateUpdate()
        {
            if (!me || !cam || !me.IsSpawned) return; float dt = Time.deltaTime; var life = me.Life; hurt = Mathf.MoveTowards(hurt, 0, dt * .7f); glitch = Mathf.MoveTowards(glitch, 0, dt * 1.5f); shake = Mathf.MoveTowards(shake, 0, dt * 1.8f); dip = Mathf.Lerp(dip, 0, dt * 9);
            bool fp = life is Life.Alive or Life.Downed; view.gameObject.SetActive(life == Life.Alive && !Third); float sp = new Vector2(cc.velocity.x, cc.velocity.z).magnitude; cam.fieldOfView = Mathf.Lerp(cam.fieldOfView, Prefs.Fov + (sp > 4.2f ? 5 : 0), dt * 6);
            if (fp && Third)
            {   // orbit behind the lizard; walls and floor push the camera in
                var q = Quaternion.Euler(pitch * .9f + 7, yaw, 0); Vector3 pivot = transform.position + Vector3.up * (height * .5f + .3f - dip * .01f * Prefs.Bob), back = q * new Vector3(.12f, .1f, -1).normalized; float want = 2.1f + Mathf.InverseLerp(4, 6, sp) * .3f, free = Physics.SphereCast(pivot, .13f, back, out var ch, want, 1) ? Mathf.Max(.35f, ch.distance) : want;
                camDist = free < camDist ? free : Mathf.Lerp(camDist, free, 1 - Mathf.Exp(-dt * 5)); var sh = Random.insideUnitSphere * shake * 1.2f * Prefs.Bob; cam.transform.SetPositionAndRotation(pivot + back * camDist, q * Quaternion.Euler(sh)); killerT -= dt;
            }
            else if (fp)
            {
                float eye = life == Life.Downed ? .42f : height - .14f; bobT += dt * Mathf.Clamp(sp, 0, 6) * 1.55f; float k = Prefs.Bob * Mathf.Clamp01(sp / 3); Vector3 bob = new Vector3(Mathf.Cos(bobT) * .022f, Mathf.Abs(Mathf.Sin(bobT)) * .035f - dip * .012f, 0) * k; Vector3 sh = Random.insideUnitSphere * shake * 1.6f * Prefs.Bob;
                camRoll = Mathf.Lerp(camRoll, -transform.InverseTransformDirection(move).x * .35f + (life == Life.Downed ? 22 : 0), dt * 6); var q = Quaternion.Euler(pitch + sh.x + Mathf.Sin(bobT * 2) * .15f * k, yaw + sh.y, camRoll + sh.z); if (killer && killerT > 0) { killerT -= dt; q = Quaternion.Slerp(q, Quaternion.LookRotation(killer.position + Vector3.up * 1.5f - cam.transform.position), .75f * Mathf.Clamp01(killerT * 5)); }
                cam.transform.SetPositionAndRotation(transform.position + Vector3.up * eye + Quaternion.Euler(0, yaw, 0) * bob, q);
            }
            else if (spectating) { var t = spectating; var q = Quaternion.LookRotation(t.LookDir); Vector3 from = t.Eye, to = from - q * new Vector3(-.35f, -.25f, 2.1f); if (Physics.SphereCast(from, .15f, (to - from).normalized, out var h, (to - from).magnitude, 1)) to = from + (to - from).normalized * Mathf.Max(.2f, h.distance - .05f); cam.transform.SetPositionAndRotation(Vector3.Lerp(cam.transform.position, to, (cam.transform.position - to).sqrMagnitude > 64 ? 1 : 1 - Mathf.Exp(-dt * 12)), Quaternion.Slerp(cam.transform.rotation, q, 1 - Mathf.Exp(-dt * 10))); }
            else if (life == Life.Dead) { cam.transform.position = Vector3.Lerp(cam.transform.position, transform.position + Vector3.up * 1.9f, dt); cam.transform.rotation = Quaternion.Slerp(cam.transform.rotation, Quaternion.Euler(75, yaw, 0), dt); }
            View(dt, sp); PostFx();
        }

        void View(float dt, float sp)
        {
            bool on = me.LampOn; float flick = battery < .12f ? (Mathf.PerlinNoise(Time.time * 11, 3) > .38f ? 1 : .15f) : 1; lamp.enabled = on; var c = cam.transform; float hit = Physics.Raycast(c.position, c.forward, out var hh, 14, 1) ? hh.distance : 14; aimDist = Mathf.Lerp(aimDist, hit, dt * 5); lamp.intensity = Mathf.Lerp(9, 170, Mathf.InverseLerp(1, 13, aimDist)) * Mathf.Lerp(.4f, 1, Mathf.Clamp01(battery * 4)) * flick; spill.enabled = on; lamp.transform.position = c.TransformPoint(new Vector3(.17f, -.16f, .62f)); lamp.transform.rotation = Quaternion.Slerp(lamp.transform.rotation, c.rotation * Quaternion.Euler(1.5f, -1.2f, 0), 1 - Mathf.Exp(-dt * 17));
            var m = Mouse.current != null && !InputBlocked ? Mouse.current.delta.ReadValue() : Vector2.zero; sway = Vector3.Lerp(sway, new Vector3(Mathf.Clamp(-m.x, -30, 30), Mathf.Clamp(-m.y, -30, 30), 0) * .0009f, dt * 7); float k = Mathf.Clamp01(sp / 3); view.localPosition = sway + new Vector3(Mathf.Cos(bobT) * .009f, Mathf.Sin(bobT * 2) * .007f - Mathf.InverseLerp(4, 5.3f, sp) * .03f, 0) * k; view.localRotation = Quaternion.Euler(-sway.y * 120, sway.x * 120, 0);
            if (Third) { Vector3 aim = c.position + c.forward * Mathf.Max(hit + camDist * .2f, camDist + 1.2f), from = me.Rig.HeadT.position + c.rotation * new Vector3(0, .08f, .36f); lamp.transform.SetPositionAndRotation(from, Quaternion.Slerp(lamp.transform.rotation, Quaternion.LookRotation(aim - from), 1 - Mathf.Exp(-dt * 17))); return; }
            ShowItem(dt); float up = Mathf.SmoothStep(0, 1, raise), use = 0; if (useT > 0) use = Mathf.Sin(Mathf.Clamp01(1 - useT / (shownItem == ItemType.Flashlight ? .16f : UseTime)) * Mathf.PI);
            // drinking tips the bottle towards the face, the lamp dips under the thumb, everything else is brought closer
            var (shift, turn) = shownItem switch { ItemType.Almond => (new Vector3(-.13f, .10f, -.12f), Quaternion.Euler(-62, 0, 0)), ItemType.Glowstick => (new Vector3(-.02f, .10f, -.10f), Quaternion.Euler(-35, 0, 0)), ItemType.Flashlight => (new Vector3(0, -.006f, .004f), Quaternion.Euler(2.5f, 0, 0)), ItemType.Medkit => (new Vector3(-.08f, .05f, -.08f), Quaternion.Euler(-10, 0, 8)), _ => (new Vector3(-.10f, .05f, -.05f), Quaternion.Euler(-15, -20, 0)) };
            var g = Grip.For(shownItem); if (itemModel) { itemModel.transform.localPosition = new Vector3(.2f, -.25f, .5f) + shift * use + Vector3.down * (1 - up) * .3f; itemModel.transform.localRotation = Quaternion.Slerp(Quaternion.identity, turn, use); if (shownItem == ItemType.Flashlight) Grip.Glow(itemLens, itemGlass, on && flick > .5f); }
            if (!arms) return; arms.torchOn = on && flick > .5f; var hq = Quaternion.Slerp(Quaternion.identity, turn, use) * Quaternion.Euler((1 - up) * 35, 0, 0) * (g != null ? g.viewRot : Quaternion.Euler(0, -30, 0)); var at = (g?.view ?? new Vector3(.25f, -.3f, .3f)) + shift * use + new Vector3(.05f, -.36f, -.12f) * (1 - up); arms.ViewModel(at - hq * (g?.centre ?? Vector3.zero), hq, view);
        }

        static Volume vol; static readonly int V1 = Shader.PropertyToID("_VHS"), V2 = Shader.PropertyToID("_VHS2");
        void PostFx() { float ins = me.Life == Life.Alive && GameDirector.I && GameDirector.I.Phase == Phase.Playing ? Mathf.InverseLerp(50, 0, sanity) : 0; float g = Prefs.Flashing ? glitch : glitch * .25f; Shader.SetGlobalVector(V1, new Vector4(Prefs.Vhs, ins, hurt, Mathf.Clamp01(g))); Shader.SetGlobalVector(V2, new Vector4(Time.time % 600, GameUI.Fade, me.Life == Life.Alive ? Mathf.InverseLerp(38, 8, me.Health.Value) : me.Life == Life.Downed ? .8f : 0, 0)); }
        public static void MenuFx(float g) { Shader.SetGlobalVector(V1, new Vector4(Mathf.Max(.35f, Prefs.Vhs), 0, 0, Prefs.Flashing ? g : 0)); Shader.SetGlobalVector(V2, new Vector4(Time.time % 600, GameUI.Fade, 0, 0)); }
    }
}
