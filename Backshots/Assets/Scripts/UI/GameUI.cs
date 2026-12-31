using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UIElements;
using Cursor = UnityEngine.Cursor;

namespace Backrooms
{
    /// <summary>Main menu, HUD and all overlays. Built in code, styled by Game.uss.</summary>
    [DefaultExecutionOrder(-20)]
    public partial class GameUI : MonoBehaviour
    {
        public static GameUI I { get; private set; } public static float Fade = 1;
        VisualElement root, menu, hud, world, modal, toasts, chatLog, team, card, end, lobby, downed; readonly VisualElement[] slots = new VisualElement[Inventory.Hot]; readonly Label[] slotText = new Label[Inventory.Hot]; readonly VisualElement[] slotIcon = new VisualElement[Inventory.Hot];
        VitalBar hpBar, saBar; VisualElement bagKey, stFill, baFill, holdFill, dot, prompt, voice, itemHint; Label objective, clock, promptText, cardTitle, cardSub, cardNote, endTitle, endBody, specText, status, codeLabel, diffLabel, downText, itemHintText, lamp; TextField chat; Label hpText, saText, specHint, ghostText, specList; VisualElement spec, ghostFill, vitals, invBox, batBox;
        string page = ""; float cardT, menuAngle; Vector3 menuPos; bool inGame; Action refresh;
        readonly Dictionary<PlayerAvatar, (VisualElement row, Label name, VisualElement bar, Label state)> rows = new(); readonly Dictionary<object, Label> tags = new(); readonly Dictionary<string, Texture2D> icons = new();
        static GameDirector D => GameDirector.I;
        public static readonly string[] LevelName = { "Manila Room", "The Lobby", "Habitable Zone", "Pipe Dreams", "Electrical Station", "The Video Shoot", "Terror Hotel" }; static readonly int[] LevelNumber = { 0, 0, 1, 2, 3, 4, 5 };
        public bool Modal => modal.childCount > 0; bool Chatting => chat != null && chat.style.display == DisplayStyle.Flex;

        void Awake()
        {
            I = this; Fade = 1; root = GetComponent<UIDocument>().rootVisualElement; root.AddToClassList("root"); root.pickingMode = PickingMode.Ignore; root.style.unityFontDefinition = UiFonts.Body; root.style.unityTextGenerator = TextGeneratorType.Standard;   // the advanced generator loads faces on worker threads and now and then drew one font with the measures of another
           
            Prefs.ApplyVolume(); ApplyQuality(); PlayerAvatar.All.Clear(); MonsterAI.All.Clear(); DroppedItem.All.Clear(); PingMarker.All.Clear(); BuildHud(); menu = El(root, "menu"); modal = El(root, "modal"); modal.style.display = DisplayStyle.None; ShowMenu("main");
            GameDirector.Toast += Toast; GameDirector.Chat += OnChat; GameDirector.LevelLoaded += OnLevel; MenuLevel();
        }
        void OnDestroy() { GameDirector.Toast -= Toast; GameDirector.Chat -= OnChat; GameDirector.LevelLoaded -= OnLevel; }

        // ------------------------------------------------------------------ building blocks
        static VisualElement El(VisualElement p, string cls) { var e = new VisualElement { pickingMode = PickingMode.Ignore }; foreach (var c in cls.Split(' ')) e.AddToClassList(c); p?.Add(e); return e; }
        Label Tx(VisualElement p, string t, string cls) { var l = new Label(t) { pickingMode = PickingMode.Ignore, enableRichText = false }; foreach (var c in cls.Split(' ')) l.AddToClassList(c); if (cls.Contains("mono")) l.style.unityFontDefinition = UiFonts.Mono; if (cls.Contains("head")) l.style.unityFontDefinition = UiFonts.Head; if (cls.Contains("vcr")) l.style.unityFontDefinition = UiFonts.Vcr; p.Add(l); return l; }
        Button Bt(VisualElement p, string t, Action a, string cls = "item") { var b = new Button { text = t }; b.style.unityFontDefinition = UiFonts.Head; b.RemoveFromClassList("unity-button"); foreach (var c in cls.Split(' ')) b.AddToClassList(c); b.clicked += () => { Sfx.Play2D("ui_click", .5f); a(); }; b.RegisterCallback<PointerEnterEvent>(_ => Sfx.Play2D("ui_hover", .35f)); p.Add(b); return b; }
        TextField Fd(VisualElement p, string label, string val, int max, Action<string> on) { var row = El(p, "field"); Tx(row, label, "fieldlabel"); var f = new TextField { value = val, maxLength = max }; f.AddToClassList("input"); f.RegisterValueChangedCallback(e => on(e.newValue)); row.Add(f); return f; }
        void Sl(VisualElement p, string label, float lo, float hi, float val, Func<float, string> fmt, Action<float> on) { var row = El(p, "field"); Tx(row, label, "fieldlabel"); var s = new Slider(lo, hi) { value = val }; s.AddToClassList("slider"); row.Add(s); var v = Tx(row, fmt(val), "value mono"); s.RegisterValueChangedCallback(e => { on(e.newValue); v.text = fmt(e.newValue); }); }
        void Ch(VisualElement p, string label, string[] opts, int val, Action<int> on) { var row = El(p, "field"); Tx(row, label, "fieldlabel"); var g = El(row, "seg"); var bs = new List<Button>(); for (int i = 0; i < opts.Length; i++) { int k = i; bs.Add(Bt(g, opts[i], () => { on(k); for (int j = 0; j < bs.Count; j++) bs[j].EnableInClassList("on", j == k); }, i == val ? "segb on" : "segb")); } }
        static void Show(VisualElement e, bool on) { var d = on ? DisplayStyle.Flex : DisplayStyle.None; if (e.style.display != d) e.style.display = d; }
        static void Fill(VisualElement e, float v) => e.style.width = Length.Percent(Mathf.Clamp01(v) * 100);

        // ------------------------------------------------------------------ menu
        void MenuLevel()
        {
            LevelInstance.Build(1, 77123, false); var L = LevelInstance.Current.data; var dist = L.Distances(L.CellOf(L.spawn)); Vector3 best = L.spawn; float bestYaw = 0, len = 0;
            for (int x = 1; x < L.W - 1; x++) for (int z = 1; z < L.H - 1; z++) { if (dist[x, z] < 0 || LevelInstance.Current.LightAt(L.Center(x, z)) < .35f) continue; for (int d = 0; d < 4; d++) { int n = 0; var c = new Vector2Int(x, z); while (n < 9 && L.IsOpen(c.x, c.y) && !L.pit[c.x, c.y] && LevelData.Passable(L.GetEdge(c.x, c.y, d))) { c += LevelData.Dirs[d]; n++; } if (n > len) { len = n; best = L.Center(x, z); bestYaw = d switch { 0 => 90, 1 => 0, 2 => 270, _ => 180 }; } } }
            menuPos = best + Vector3.up * 1.6f; menuAngle = bestYaw; MenuLizard(); Sfx.Bed("menu_music", .7f, true);
        }

        GameObject menuLizard;
        /// <summary>Shows the chosen lizard in front of the menu camera.</summary>
        void MenuLizard()
        {
            if (menuLizard) Destroy(menuLizard); var pf = Prefs.Lizard && !inGame ? GameAssets.Prop("Lizard") : null; if (!pf) return; var q = Quaternion.Euler(0, menuAngle, 0); menuLizard = Instantiate(pf, menuPos - Vector3.up * 1.6f + q * new Vector3(.95f, 0, 3.5f), q * Quaternion.Euler(0, 222, 0)); var r = menuLizard.AddComponent<BodyRig>(); r.style = BodyRig.Style.Lizard; r.Bind(); r.pitch = -14; PlayerAvatar.PaintSuit(menuLizard, 0);
        }

        void ShowMenu(string p)
        {
            page = p; menu.Clear(); refresh = null; Show(menu, true); var col = El(menu, "column"); var S = GameSession.I;
            if (p == "main") { Tx(col, "BACKSHOTS", "title head"); Tx(col, Loc.T("Sechs Ebenen. Sechs Anzüge. Ein Ausgang.", "Six levels. Six suits. One way out."), "tagline"); }
            else { Tx(col, p switch { "host" => Loc.T("SPIEL HOSTEN", "HOST A GAME"), "join" => Loc.T("BEITRETEN", "JOIN"), "settings" => Loc.T("EINSTELLUNGEN", "SETTINGS"), "help" => Loc.T("STEUERUNG", "CONTROLS"), _ => "" }, "heading head"); }
            var body = El(col, "body");
            switch (p)
            {
                case "main":
                    Fd(body, Loc.T("Name", "Name"), Prefs.Name, 14, v => Prefs.Name = v); Ch(body, Loc.T("Figur", "Character"), new[] { Loc.T("Mensch", "Human"), Loc.T("Echse", "Lizard") }, Prefs.Lizard ? 1 : 0, v => { Prefs.Lizard = v == 1; MenuLizard(); }); Bt(body, Loc.T("Spiel hosten", "Host a game"), () => ShowMenu("host")); Bt(body, Loc.T("Beitreten", "Join"), () => { S.StartListening(); ShowMenu("join"); });
                    Bt(body, Loc.T("Einstellungen", "Settings"), () => ShowMenu("settings")); Bt(body, Loc.T("Steuerung", "Controls"), () => ShowMenu("help")); Bt(body, Loc.T("Beenden", "Quit"), Application.Quit); break;
                case "host":
                    Tx(body, Loc.T("Im selben WLAN oder Netzwerk finden dich andere automatisch. Über Hamachi, Radmin VPN oder Tailscale klappt es per IP.", "Players on the same network find you automatically. Over a VPN such as Tailscale they can join by IP."), "para");
                    Tx(body, Loc.T($"Deine Adresse: {GameSession.LocalIp()}", $"Your address: {GameSession.LocalIp()}"), "para mono"); Bt(body, Loc.T("Lobby im Netzwerk öffnen", "Open a network lobby"), () => S.HostLan(), "item go"); if (S.OnlineAvailable) Bt(body, Loc.T("Online-Lobby mit Code öffnen", "Open an online lobby with a code"), S.HostOnline, "item go"); break;
                case "join":
                    Tx(body, Loc.T("Spiele in deinem Netzwerk", "Games on your network"), "sub head"); var list = El(body, "list"); string sig = "?"; refresh = () => { var s = string.Join(",", S.Games.ConvertAll(g => g.ip + g.port + g.players + g.name)); if (s == sig) return; sig = s; list.Clear(); if (S.Games.Count == 0) Tx(list, Loc.T("Suche läuft. Noch kein Spiel gefunden.", "Searching. No game found yet."), "para"); foreach (var g in S.Games) { var k = g; Bt(list, $"{k.name}   {k.players}/6", () => S.JoinDirect($"{k.ip}:{k.port}"), "item go"); } }; refresh();
                    Tx(body, Loc.T("Direkt per IP", "Directly by IP"), "sub head"); string ip = Prefs.LastIp; Fd(body, Loc.T("Adresse", "Address"), ip, 40, v => ip = v); Bt(body, Loc.T("Mit Adresse verbinden", "Connect to address"), () => { Prefs.LastIp = ip; S.JoinDirect(ip); }, "item go");
                    if (S.OnlineAvailable) { string code = ""; Fd(body, Loc.T("Online-Code", "Online code"), "", 12, v => code = v); Bt(body, Loc.T("Mit Code beitreten", "Join with code"), () => S.JoinOnline(code), "item go"); } break;
                case "settings": Settings(body); break;
                case "help": Help(body); break;
            }
            if (p != "main") Bt(body, Loc.T("Zurück", "Back"), () => { S.StopListening(); ShowMenu("main"); }, "item back"); status = Tx(col, "", "status");
        }

        void Settings(VisualElement p)
        {
            var sv = new ScrollView(); sv.AddToClassList("scroll"); p.Add(sv); string pc(float v) => Mathf.RoundToInt(v * 100) + "%";
            Ch(sv, "Sprache / Language", new[] { "Deutsch", "English" }, Prefs.English ? 1 : 0, v => { Prefs.English = v == 1; hud.RemoveFromHierarchy(); chat.RemoveFromHierarchy(); rows.Clear(); tags.Clear(); BuildHud(); Show(hud, inGame); menu.BringToFront(); modal.BringToFront(); if (inGame) { modal.Clear(); Pause("settings"); } else ShowMenu("settings"); });
            Ch(sv, Loc.T("Grafik", "Graphics"), new[] { Loc.T("Niedrig", "Low"), Loc.T("Mittel", "Medium"), Loc.T("Hoch", "High") }, Prefs.Quality, v => { Prefs.Quality = v; ApplyQuality(); });
            Ch(sv, Loc.T("Anzeige", "Display"), new[] { Loc.T("Vollbild", "Fullscreen"), Loc.T("Fenster", "Window") }, Screen.fullScreen ? 0 : 1, v => { if (v == 0) Screen.SetResolution(Display.main.systemWidth, Display.main.systemHeight, FullScreenMode.FullScreenWindow); else Screen.SetResolution(1280, 720, FullScreenMode.Windowed); });
            Sl(sv, Loc.T("Mausempfindlichkeit", "Mouse sensitivity"), .1f, 3, Prefs.Sens, v => v.ToString("0.00"), v => Prefs.Sens = v); Sl(sv, Loc.T("Sichtfeld", "Field of view"), 60, 100, Prefs.Fov, v => Mathf.RoundToInt(v) + "°", v => Prefs.Fov = v); Sl(sv, Loc.T("Helligkeit", "Brightness"), 0, 2, Prefs.Brightness, pc, v => Prefs.Brightness = v);
            Sl(sv, Loc.T("Lautstärke", "Volume"), 0, 1, Prefs.Master, pc, v => Prefs.Master = v); Sl(sv, Loc.T("Musik", "Music"), 0, 1, Prefs.Music, pc, v => Prefs.Music = v); Sl(sv, Loc.T("Stimmen", "Voices"), 0, 1, Prefs.VoiceVol, pc, v => Prefs.VoiceVol = v);
            Ch(sv, Loc.T("Voice-Chat", "Voice chat"), new[] { Loc.T("Taste V", "Hold V"), Loc.T("Offen", "Open"), Loc.T("Aus", "Off") }, Prefs.VoiceMode, v => Prefs.VoiceMode = v);
            Sl(sv, Loc.T("VHS-Effekt", "VHS effect"), 0, 1, Prefs.Vhs, pc, v => Prefs.Vhs = v); Sl(sv, Loc.T("Kamerawackeln", "Camera bob"), 0, 1, Prefs.Bob, pc, v => Prefs.Bob = v); Ch(sv, Loc.T("Flackerndes Licht", "Flashing lights"), new[] { Loc.T("An", "On"), Loc.T("Reduziert", "Reduced") }, Prefs.Flashing ? 0 : 1, v => Prefs.Flashing = v == 0); Ch(sv, Loc.T("Y-Achse", "Y axis"), new[] { "Normal", Loc.T("Umgekehrt", "Inverted") }, Prefs.InvertY ? 1 : 0, v => Prefs.InvertY = v == 1);
        }
        void Help(VisualElement p) { foreach (var (k, t) in new[] { ("W A S D", Loc.T("Laufen", "Move")), ("Shift", Loc.T("Rennen (laut)", "Sprint (loud)")), (Loc.T("Strg / C", "Ctrl / C"), Loc.T("Schleichen", "Sneak")), ("R", Loc.T("Echse: Kamera wechseln", "Lizard: switch camera")), (Loc.T("Leertaste", "Space"), Loc.T("Springen", "Jump")), ("E", Loc.T("Benutzen, halten bei Geräten", "Interact, hold for machines")), (Loc.T("1-4 / Mausrad", "1-4 / Wheel"), Loc.T("Gegenstand in die Hand nehmen", "Take an item in your hand")), (Loc.T("Linksklick", "Left click"), Loc.T("Benutzen, Lampe an und aus", "Use item, flashlight on and off")), ("Tab", Loc.T("Inventar", "Inventory")), ("Q", Loc.T("Gegenstand fallen lassen", "Drop item")), (Loc.T("Mausrad-Klick", "Middle click"), Loc.T("Stelle markieren", "Ping a spot")), ("V", Loc.T("Sprechen (Monster hören mit)", "Talk (monsters hear you)")), ("T", Loc.T("Text-Chat", "Text chat")), ("B", Loc.T("Nach dem Tod: als Geist sprechen", "When dead: speak as a ghost")), ("5-8", Loc.T("Winken, Zeigen, Tanzen, Hinsetzen", "Wave, point, dance, sit")), ("Esc", Loc.T("Pause", "Pause")) }) { var r = El(p, "keyrow"); Tx(r, k, "key mono"); Tx(r, t, "keytext"); } }

        public static void ApplyQuality()
        {
            int q = Prefs.Quality; QualitySettings.vSyncCount = 1; if (GraphicsSettings.currentRenderPipeline is not UniversalRenderPipelineAsset a) return; a.renderScale = q == 0 ? .65f : q == 1 ? .85f : 1; a.upscalingFilter = q == 2 ? UpscalingFilterSelection.Auto : UpscalingFilterSelection.FSR; a.shadowDistance = q == 0 ? 18 : 32;
        }

        // ------------------------------------------------------------------ hud
        void BuildHud()
        {
            hud = El(root, "hud"); world = El(hud, "layer"); var tl = El(hud, "topleft"); clock = Tx(tl, "", "clock mono"); objective = Tx(tl, "", "objective head"); lobby = El(tl, "lobby"); codeLabel = Tx(lobby, "", "para mono"); diffLabel = Tx(lobby, "", "para"); team = El(hud, "team"); toasts = El(hud, "toasts");
            var bl = vitals = El(hud, "vitals"); VitalBar Bar(string n, bool eye, Color full, Color low, out Label num) { var r = El(bl, "vrow"); var t = El(r, "vhead"); Tx(t, n, "vname vcr"); num = Tx(t, "", "vnum2 vcr"); var v = new VitalBar(eye, full, low); r.Add(v); return v; }
            hpBar = Bar(Loc.T("LEBEN", "HEALTH"), false, new Color(.78f, .27f, .17f), new Color(1, .2f, .1f), out hpText); saBar = Bar(Loc.T("VERSTAND", "SANITY"), true, new Color(.86f, .74f, .36f), new Color(.72f, .85f, .55f), out saText); var st = El(bl, "stam"); stFill = El(st, "fill st"); var br = El(hud, "bottomright"); voice = El(br, "voice"); Tx(voice, Loc.T("SENDET", "TALKING"), "voicetext mono"); var bat = batBox = El(br, "vital"); lamp = Tx(bat, Loc.T("LAMPE", "LIGHT"), "vlabel vcr"); baFill = El(El(bat, "track"), "fill ba");
            var inv = invBox = El(hud, "inv"); for (int i = 0; i < Inventory.Hot; i++) { slots[i] = El(inv, "slot"); slotIcon[i] = El(slots[i], "icon"); Tx(slots[i], (i + 1).ToString(), "slotnum vcr"); slotText[i] = Tx(slots[i], "", "slottext"); } bagKey = El(inv, "bagkey"); Tx(bagKey, "TAB", "bagkeycap vcr"); bagKeyText = Tx(bagKey, "", "bagkeytext"); itemHint = El(hud, "itemhint"); itemHintText = Tx(itemHint, "", "hinttext");
            var ce = El(hud, "center"); dot = El(ce, "dot"); prompt = El(hud, "prompt"); promptText = Tx(prompt, "", "prompttext head"); holdFill = El(El(prompt, "hold"), "fill holdf"); chatLog = El(hud, "chatlog"); chat = new TextField { maxLength = 120 }; chat.AddToClassList("input"); chat.AddToClassList("chatinput"); Show(chat, false); root.Add(chat);
            chat.RegisterCallback<KeyDownEvent>(e => { if (e.keyCode is KeyCode.Return or KeyCode.KeypadEnter) { if (chat.value.Trim() != "" && D) D.ChatRpc(chat.value); CloseChat(); e.StopPropagation(); } else if (e.keyCode == KeyCode.Escape) { CloseChat(); e.StopPropagation(); } }, TrickleDown.TrickleDown);
            downed = El(hud, "downed"); Tx(downed, Loc.T("DU LIEGST AM BODEN", "YOU ARE DOWN"), "downtitle head"); downText = Tx(downed, "", "para mono"); spec = El(hud, "spec"); Tx(spec, Loc.T("ZUSCHAUERRAUM", "SPECTATOR ROOM"), "spectitle mono"); specText = Tx(spec, "", "specname head"); specHint = Tx(spec, "", "spechint"); ghostText = Tx(spec, "", "ghosttext head"); ghostFill = El(El(spec, "ghosttrack"), "fill gh"); specList = Tx(spec, "", "spechint"); rec = El(hud, "rec"); var rr = El(rec, "recrow"); recDot = El(rr, "recdot"); Tx(rr, "REC", "rectext vcr"); recFill = El(El(rec, "rectrack"), "fill recf"); foreach (var c in new[] { "rtl", "rtr", "rbl", "rbr" }) El(rec, "corner " + c); card = El(hud, "card"); cardSub = Tx(card, "", "cardsub mono"); cardTitle = Tx(card, "", "cardtitle head"); cardNote = Tx(card, "", "cardnote"); end = El(hud, "end"); endTitle = Tx(end, "", "endtitle head"); endBody = Tx(end, "", "endbody"); Show(hud, false);
        }
        VisualElement rec, recFill, recDot;
        Label bagKeyText; float chatClosed; void CloseChat() { chat.value = ""; chat.Blur(); Show(chat, false); chatClosed = Time.unscaledTime; }
        void Toast(string t, float s) { var l = Tx(toasts, t, "toast"); l.schedule.Execute(() => l.AddToClassList("gone")).StartingIn((long)(s * 1000)); l.schedule.Execute(l.RemoveFromHierarchy).StartingIn((long)(s * 1000) + 600); while (toasts.childCount > 4) toasts.RemoveAt(0); }
        void OnChat(string who, string text, Color c) { var r = El(chatLog, "chatrow"); Tx(r, who, "chatname").style.color = c; Tx(r, text, "chattext"); r.schedule.Execute(r.RemoveFromHierarchy).StartingIn(14000); while (chatLog.childCount > 7) chatLog.RemoveAt(0); }
        void OnLevel(int lv)
        {
            if (lv == 0) { cardT = 0; return; } cardSub.text = Loc.T("EBENE ", "LEVEL ") + LevelNumber[lv]; cardTitle.text = LevelName[lv]; cardNote.text = lv switch { 1 => Loc.T("Drei Sicherungskästen halten die Wand fest.", "Three fuse boxes hold the wall in place."), 2 => Loc.T("Der Aufzug braucht Strom und einen Code.", "The elevator needs power and a code."), 4 => Loc.T("Es hört euch. Macht den Strom zu eurer Waffe.", "It hears you. Make the current your weapon."), 5 => Loc.T("Klaut die Filmrollen. Und bleibt aus dem Bild.", "Steal the film reels. And stay out of the picture."), 6 => Loc.T("Der Hotelier macht seine Runde durch die Flure. Feuer mag er nicht.", "The owner walks his rounds through the halls. He does not like fire."), _ => Loc.T("Vier Ventile. Danach nur noch rennen.", "Four valves. After that, just run.") }; cardT = Time.time + 6;
        }

        // ------------------------------------------------------------------ overlays
        void OpenModal(string cls, Action<VisualElement> build) { modal.Clear(); Show(modal, true); build(El(modal, cls)); }
        public void CloseModal() { modal.Clear(); Show(modal, false); closedAt = Time.frameCount; } int closedAt;
        public void OpenNote(int i) { var (t, b) = Notes.Get(i); OpenModal("paper", p => { Tx(p, t, "papertitle head"); Tx(p, b, "papertext"); Bt(p, Loc.T("Weglegen", "Put down"), CloseModal, "paperbtn"); }); Sfx.Play2D("jump_cloth", .5f); }
        string code; Label codeText; int padId; public void OpenKeypad(int id)
        {
            padId = id; code = ""; OpenModal("pad", p => { codeText = Tx(p, "____", "padcode mono"); var g = El(p, "padgrid"); foreach (var k in new[] { "1", "2", "3", "4", "5", "6", "7", "8", "9", "C", "0", "OK" }) { var key = k; Bt(g, key, () => PadKey(key), "padkey"); } Bt(p, Loc.T("Zurücktreten", "Step back"), CloseModal, "item back"); });
        }
        void PadKey(string k) { if (k == "C") code = ""; else if (k == "OK") { if (code.Length == 4) { D.InteractRpc(padId, int.Parse(code)); CloseModal(); } return; } else if (code.Length < 4) { code += k; Sfx.Play2D("keypad_press", .6f); } codeText.text = code.PadRight(4, '_'); }
        void Pause(string p = "main")
        {
            OpenModal("pause", e => { Tx(e, p == "main" ? Loc.T("PAUSE", "PAUSED") : p == "settings" ? Loc.T("EINSTELLUNGEN", "SETTINGS") : Loc.T("STEUERUNG", "CONTROLS"), "heading head"); if (p == "settings") Settings(e); else if (p == "help") Help(e); else { Tx(e, Loc.T("Das Spiel läuft weiter.", "The game keeps running."), "para"); Bt(e, Loc.T("Weiter", "Resume"), CloseModal); Bt(e, Loc.T("Einstellungen", "Settings"), () => Pause("settings")); Bt(e, Loc.T("Steuerung", "Controls"), () => Pause("help")); if (D && D.IsServer && D.Phase == Phase.Playing) Bt(e, Loc.T("Alle zurück in die Lobby", "Return everyone to the lobby"), () => { CloseModal(); D.ReturnToLobby(); }); Bt(e, Loc.T("Spiel verlassen", "Leave game"), () => { CloseModal(); GameSession.I.Leave(); }); return; } Bt(e, Loc.T("Zurück", "Back"), () => Pause(), "item back"); });
        }

        // ------------------------------------------------------------------ per frame
        void Update()
        {
            var S = GameSession.I; var me = PlayerAvatar.Local; bool game = S && S.Running && D && D.IsSpawned && me;
            if (game != inGame) { inGame = game; Show(menu, !game); Show(hud, game); MenuLizard(); if (game) { Sfx.Bed("menu_music", 0); CloseModal(); } }
            var kb = Keyboard.current; bool esc = kb != null && kb.escapeKey.wasPressedThisFrame; if (!game) { MenuFrame(S); PlayerController.InputBlocked = true; Lock(false); return; }
            if (esc && !Chatting && Time.unscaledTime - chatClosed > .1f) { if (Modal) CloseModal(); else Pause(); } else if (kb != null && kb.tabKey.wasPressedThisFrame && !Chatting) { if (BagOpen) CloseModal(); else if (!Modal) OpenBag(); } else if (kb != null && kb.tKey.wasPressedThisFrame && !Modal && !Chatting) { Show(chat, true); chat.schedule.Execute(() => { chat.value = ""; chat.Focus(); }).StartingIn(30); }
            if (Modal && codeText != null && codeText.panel != null && kb != null) { for (int i = 0; i < 10; i++) if (kb[i == 0 ? Key.Digit0 : Key.Digit1 + i - 1].wasPressedThisFrame || kb[Key.Numpad0 + i].wasPressedThisFrame) PadKey(i.ToString()); if (kb.backspaceKey.wasPressedThisFrame) PadKey("C"); if (kb.enterKey.wasPressedThisFrame) PadKey("OK"); }
            else if (Modal && kb != null && kb.eKey.wasPressedThisFrame && modal[0].ClassListContains("paper") && Time.frameCount > closedAt + 5) CloseModal();
            PlayerController.InputBlocked = Modal || Chatting; Lock(!Modal && !Chatting && Application.isFocused); BagFrame(me); Hud(me, me.Control);
            Fade = Mathf.MoveTowards(Fade, D.Phase == Phase.Loading || !LevelInstance.Current ? 1 : D.Phase is Phase.Failed or Phase.Won ? .82f : 0, Time.deltaTime * (Fade > .9f ? .7f : 1.3f));
        }
        static void Lock(bool on) { var m = on ? CursorLockMode.Locked : CursorLockMode.None; if (Cursor.lockState != m) Cursor.lockState = m; if (Cursor.visible == on) Cursor.visible = !on; }

        void MenuFrame(GameSession S)
        {
            Fade = Mathf.MoveTowards(Fade, 0, Time.deltaTime * .5f); refresh?.Invoke(); if (S && status != null) { status.text = S.Status; Show(status, S.Status != ""); } var c = Camera.main; if (!c) return; float t = Time.time; c.fieldOfView = 68; var q = Quaternion.Euler(Mathf.Sin(t * .23f) * 1.2f, menuAngle + Mathf.Sin(t * .11f) * 7 - 6, Mathf.Sin(t * .31f) * .5f); c.transform.SetPositionAndRotation(menuPos + q * Vector3.forward * (Mathf.Sin(t * .07f) * .7f) + Vector3.up * Mathf.Sin(t * .9f) * .008f, q); PlayerController.MenuFx(Mathf.PerlinNoise(t * .8f, 5) > .82f ? .35f : 0);
        }

        Texture2D Icon(ItemType t) { var n = Items.Prop(t); if (!icons.TryGetValue(n, out var x)) icons[n] = x = Resources.Load<Texture2D>("Icons/" + n); return x; }

        void Hud(PlayerAvatar me, PlayerController c)
        {
            var ph = D.Phase; bool play = ph is Phase.Playing or Phase.Lobby, alive = me.Life == Life.Alive; if (!c) return; int s = (int)D.RunTime.Value; clock.text = ph == Phase.Lobby ? $"LOBBY  {PlayerAvatar.All.Count}/6" : $"REC  {s / 3600:00}:{s / 60 % 60:00}:{s % 60:00}"; objective.text = D.Objective(); Show(objective, play);
            Show(lobby, ph == Phase.Lobby); if (ph == Phase.Lobby) { var S = GameSession.I; codeLabel.text = !string.IsNullOrEmpty(S.JoinCode) ? "Code: " + S.JoinCode : D.IsServer ? "IP: " + (ip ??= GameSession.LocalIp()) : ""; Show(codeLabel, codeLabel.text != ""); diffLabel.text = Loc.T("Schwierigkeit: ", "Difficulty: ") + Diff(D.Difficulty) + (D.IsServer ? Loc.T("   [K] ändern", "   [K] change") : "") + "\n" + Loc.T("Figur: ", "Character: ") + (me.IsLizard ? Loc.T("Echse", "Lizard") : Loc.T("Mensch", "Human")) + Loc.T("   [L] wechseln", "   [L] switch"); if (!PlayerController.InputBlocked && Keyboard.current != null && Keyboard.current.lKey.wasPressedThisFrame) { Prefs.Lizard = !me.IsLizard; me.Skin.Value = (byte)(Prefs.Lizard ? 1 : 0); Sfx.Play2D("ui_click", .5f); } if (D.IsServer && !PlayerController.InputBlocked && Keyboard.current != null && Keyboard.current.kKey.wasPressedThisFrame) { D.SetDifficulty((D.Difficulty + 1) % 4); Sfx.Play2D("ui_click", .5f); } }
            float hp = me.Health.Value; hpBar.Set(hp / 100, Time.deltaTime); hpText.text = Mathf.CeilToInt(hp).ToString("000"); saBar.Set(c.sanity / 100, Time.deltaTime); saText.text = Mathf.CeilToInt(c.sanity).ToString("000"); hpText.EnableInClassList("weak", hp < 35); saText.EnableInClassList("weak", c.sanity < 35); Fill(stFill, c.stamina); stFill.parent.style.opacity = c.stamina < .98f ? 1 : 0; Fill(baFill, c.battery); baFill.EnableInClassList("low", c.battery < .15f); lamp.style.opacity = me.LampOn ? 1 : .55f; Show(voice, VoiceChat.Transmitting);
            var inv = me.Inv.Value; int packed = 0; for (int i = Inventory.Hot; i < Inventory.Size; i++) if (inv[i] != ItemType.None) packed++; bagKeyText.text = Loc.T("Inventar", "Inventory") + (packed > 0 ? "  +" + packed : ""); for (int i = 0; i < Inventory.Hot; i++) { var it = inv[i]; slots[i].EnableInClassList("sel", i == c.selected); var tx = it == ItemType.None ? null : Icon(it); slotIcon[i].style.backgroundImage = tx ? new StyleBackground(tx) : new StyleBackground(StyleKeyword.None); slotText[i].text = it != ItemType.None && !tx ? Items.Name(it) : ""; } var si = inv[c.selected]; Show(itemHint, alive && si != ItemType.None); if (si != ItemType.None) itemHintText.text = Items.Name(si) + "  ·  " + (Items.Usable(si) ? Loc.T("Linksklick: ", "Left click: ") : "") + Items.Hint(si);
            Show(prompt, alive && (ph is Phase.Playing or Phase.Lobby) && c.prompt != null && !Modal); if (c.prompt != null) promptText.text = "[E]  " + c.prompt; Fill(holdFill, c.holdProgress); Show(holdFill.parent, c.holdProgress > 0); dot.EnableInClassList("hot", c.prompt != null); Show(dot, alive);
            Show(downed, me.Life == Life.Downed && ph == Phase.Playing); if (me.Life == Life.Downed) downText.text = me.Helpers > 0 ? Loc.T($"Du wirst wiederbelebt  {me.ReviveProg.Value * 100:0} %", $"You are being revived  {me.ReviveProg.Value * 100:0} %") : Loc.T($"Ruf nach Hilfe. Noch {Mathf.CeilToInt(me.Bleed.Value)} s", $"Call for help. {Mathf.CeilToInt(me.Bleed.Value)} s left"); Spectator(me, c, me.Away && ph == Phase.Playing); Show(vitals, !me.Away); Show(invBox, !me.Away); Show(batBox, !me.Away && me.InHand == ItemType.Flashlight);
            card.EnableInClassList("show", Time.time < cardT && ph != Phase.Loading); bool fin = ph is Phase.Failed or Phase.Won; Show(end, fin); Show(toasts, !fin); if (fin) { endTitle.text = ph == Phase.Won ? Loc.T("IHR SEID DRAUSSEN", "YOU ARE OUT") : Loc.T("NIEMAND KAM ZURÜCK", "NOBODY CAME BACK"); endTitle.EnableInClassList("bad", ph == Phase.Failed); endBody.text = ph == Phase.Won ? Loc.T($"Zeit {s / 60}:{s % 60:00}  ·  Zu Boden gegangen: {D.Downs.Value}  ·  Schwierigkeit: {Diff(D.Difficulty)}", $"Time {s / 60}:{s % 60:00}  ·  Went down: {D.Downs.Value}  ·  Difficulty: {Diff(D.Difficulty)}") : Loc.T("Die Ebene ordnet sich neu. Gleich geht es von vorn los.", "The level rearranges itself. You start it again in a moment."); }
            float film = alive && ph == Phase.Playing ? me.Filmed.Value / 100f : 0; Show(rec, film > 0); if (film > 0) { Fill(recFill, film); recDot.style.opacity = Time.time % .8f < .5f || film > .8f ? 1 : .25f; }
            Team(me); World(me);
        }
        /// <summary>Everyone who is dead or already out: whom they watch, who else is here, and when the next ghost message is possible.</summary>
        void Spectator(PlayerAvatar me, PlayerController c, bool on)
        {
            Show(spec, on); if (!on) return; bool dead = me.Life == Life.Dead; var t = c.spectating; specText.text = t ? Loc.T($"Du schaust {t.PlayerName} zu", $"Watching {t.PlayerName}") : dead ? Loc.T("Du bist gestorben", "You died") : Loc.T("Du bist draußen", "You made it out"); specHint.text = t ? Loc.T("Klick oder A / D: Spieler wechseln  ·  V: mit den anderen hier reden", "Click or A / D: switch player  ·  V: talk to the others here") : ""; if (dead) specHint.text += (t ? "\n" : "") + Loc.T("Eine Seele am Rückholknopf bringt dich noch in dieser Runde zurück.", "A soul at the bring-back button returns you during this level.");
            bool can = dead && t; Show(ghostText, can); Show(ghostFill.parent, can); if (can)
            {
                bool live = me.GhostActive; float w = me.GhostWait; var to = PlayerAvatar.ById(me.GhostTarget.Value); ghostText.text = live ? Loc.T($"Sprich jetzt! {(to ? to.PlayerName : "")} hört dich  {Mathf.CeilToInt(me.GhostLeft)} s", $"Speak now! {(to ? to.PlayerName : "")} hears you  {Mathf.CeilToInt(me.GhostLeft)} s") : !VoiceChat.HasMic ? Loc.T("Geisterstimme: kein Mikrofon oder Voice-Chat aus", "Ghost voice: no microphone or voice chat off") : w > 0 ? Loc.T($"Nächste Botschaft in {Mathf.CeilToInt(w)} s", $"Next message in {Mathf.CeilToInt(w)} s") : Loc.T($"[B]  5 Sekunden als Geist zu {t.PlayerName} sprechen", $"[B]  Speak to {t.PlayerName} as a ghost for 5 seconds");
                Fill(ghostFill, live ? me.GhostLeft / PlayerAvatar.GhostTalk : 1 - w / PlayerAvatar.GhostPause); ghostText.EnableInClassList("live", live);
            }
            string l = ""; foreach (var p in PlayerAvatar.All) { if (p == me || !p.Away) continue; var q = PlayerAvatar.ById(p.Watch.Value); l += (l == "" ? "" : "  ·  ") + p.PlayerName + (p.Voice && p.Voice.Level > .05f ? Loc.T(" (spricht)", " (talking)") : q ? Loc.T($" (schaut {q.PlayerName} zu)", $" (watching {q.PlayerName})") : ""); } specList.text = l == "" ? "" : Loc.T("Auch hier:  ", "Also here:  ") + l;
        }
        string ip; static string Diff(int d) => new[] { Loc.T("Leicht", "Easy"), "Normal", Loc.T("Schwer", "Hard"), Loc.T("Albtraum", "Nightmare") }[d];

        void Team(PlayerAvatar me)
        {
            List<PlayerAvatar> gone = null; foreach (var k in rows.Keys) if (!k || !PlayerAvatar.All.Contains(k)) (gone ??= new()).Add(k); if (gone != null) foreach (var g in gone) { rows[g].row.RemoveFromHierarchy(); rows.Remove(g); }
            foreach (var p in PlayerAvatar.All) { if (p == me && D.Phase != Phase.Lobby) { if (rows.TryGetValue(p, out var x)) Show(x.row, false); continue; } if (!rows.TryGetValue(p, out var r)) { var row = El(team, "mate"); var n = Tx(row, "", "matename"); var st = Tx(row, "", "matestate"); rows[p] = r = (row, n, El(El(row, "matetrack"), "fill hp"), st); } Show(r.row, true); r.name.text = p.PlayerName + (p.IsHost ? "  ·  Host" : ""); r.name.style.color = PlayerAvatar.SlotColor(p.Slot.Value); Fill(r.bar, p.Life == Life.Alive ? p.Health.Value / 100 : p.Life == Life.Downed ? p.Bleed.Value / 50 : 0); r.state.text = p.Life switch { Life.Downed => Loc.T("AM BODEN", "DOWN"), Life.Dead => Loc.T("tot", "dead"), Life.Escaped => Loc.T("draußen", "out"), _ => p.Voice && p.Voice.Level > .05f ? Loc.T("spricht", "talking") : "" }; r.row.EnableInClassList("alarm", p.Life == Life.Downed); }
        }

        void World(PlayerAvatar me)
        {
            var cam = Camera.main; var L = LevelInstance.Current; if (!cam || !L || root.panel == null) return; var used = new HashSet<object>();
            void Tag(object key, Vector3 at, string text, Color c, string cls) { var v = cam.WorldToViewportPoint(at); if (v.z < .3f) return; if (!tags.TryGetValue(key, out var l)) tags[key] = l = Tx(world, "", cls); used.Add(key); var pp = RuntimePanelUtils.CameraTransformWorldToPanel(root.panel, at, cam); l.text = text; l.style.color = c; l.style.left = pp.x; l.style.top = pp.y; }
            foreach (var p in PlayerAvatar.All) { if (p == me || p == (me.Control ? me.Control.spectating : null) || p.Life is Life.Dead or Life.Escaped) continue; float d = (p.transform.position - cam.transform.position).magnitude; bool down = p.Life == Life.Downed; if (!down && (d > 13 || !L.Sees(cam.transform.position, p.transform.position))) continue; Tag(p, p.transform.position + Vector3.up * (down ? .9f : p.TagHeight), down ? p.ReviveProg.Value > 0 ? $"{p.PlayerName}  {p.ReviveProg.Value * 100:0} %" : $"{p.PlayerName}  {Mathf.CeilToInt(p.Bleed.Value)} s  {d:0} m" : p.PlayerName, down ? new Color(1, .35f, .25f) : PlayerAvatar.SlotColor(p.Slot.Value), "tag"); }
            foreach (var m in MonsterAI.All) if (m.kind == MonsterKind.SkinStealer && !m.Revealed.Value) { float d = (m.transform.position - cam.transform.position).magnitude; if (d < 9 && L.Sees(cam.transform.position, m.transform.position)) Tag(m, m.transform.position + Vector3.up * (m.FakeSkin.Value == 1 ? .95f : 2.08f), m.FakeName.Value.ToString(), PlayerAvatar.SlotColor(m.FakeSlot.Value), "tag"); }
            if (me.Life == Life.Alive && me.HasItem(ItemType.Soul)) foreach (var it in L.items) if (it.kind == Kind.Altar) Tag(it, it.Focus + Vector3.up * .7f, Loc.T("Rückholknopf", "Bring-back button") + $"  {(it.Focus - cam.transform.position).magnitude:0} m", new Color(.6f, .9f, 1f), "tag");
            foreach (var g in MiniGhost.All) if (g && g.who && g.Fade > .15f) Tag(g, g.NameAt, g.who.PlayerName, new Color(.75f, .92f, 1f, g.Fade), "tag ghosttag");
            foreach (var p in PingMarker.All) if (p) Tag(p, p.transform.position, $"▼ {p.who}  {(p.transform.position - cam.transform.position).magnitude:0} m", p.color, "tag ping"); List<object> dead = null; foreach (var k in tags.Keys) if (!used.Contains(k)) (dead ??= new()).Add(k); if (dead != null) foreach (var k in dead) { tags[k].RemoveFromHierarchy(); tags.Remove(k); }
        }
    }
}
