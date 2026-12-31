using System.Collections.Generic;
using System.IO;
using System.Linq;
using Unity.Netcode;
using Unity.Netcode.Components;
using Unity.Netcode.Transports.UTP;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UIElements;

namespace Backrooms.EditorTools
{
    /// <summary>Import rules for the generated art and audio.</summary>
    public class ArtImport : AssetPostprocessor
    {
        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith("Assets/Art/") && !assetPath.StartsWith("Assets/Resources/Icons/")) return; var t = (TextureImporter)assetImporter; var n = Path.GetFileNameWithoutExtension(assetPath); t.mipmapEnabled = true; t.maxTextureSize = 2048;
            if (n.EndsWith("_Normal")) t.textureType = TextureImporterType.NormalMap; else if (n.EndsWith("_Mask") || n is "PuddleMask" or "Noise" or "Grain") t.sRGBTexture = false; if (n.StartsWith("Decal_")) { t.alphaIsTransparency = true; t.wrapMode = TextureWrapMode.Clamp; } if (assetPath.Contains("/Icons/")) { t.alphaIsTransparency = true; t.mipmapEnabled = false; t.wrapMode = TextureWrapMode.Clamp; } t.anisoLevel = assetPath.Contains("Env/Textures") ? 8 : 2; t.textureCompression = TextureImporterCompression.CompressedHQ;
        }
        void OnPreprocessModel() { if (!assetPath.StartsWith("Assets/Art/")) return; var m = (ModelImporter)assetImporter; m.importAnimation = false; m.animationType = ModelImporterAnimationType.None; m.importCameras = m.importLights = false; m.importBlendShapes = false; m.importTangents = ModelImporterTangents.CalculateMikk; if (assetPath.Contains("Characters") || assetPath.Contains("Monsters")) { m.animationType = ModelImporterAnimationType.Generic; m.optimizeGameObjects = false; } }
        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith("Assets/Resources/Audio/")) return; var a = (AudioImporter)assetImporter; var n = Path.GetFileNameWithoutExtension(assetPath); var s = a.defaultSampleSettings; bool big = n.EndsWith("_amb") || n.EndsWith("_music");
            s.compressionFormat = big || n.EndsWith("_loop") ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM; s.quality = .8f; s.loadType = big ? AudioClipLoadType.Streaming : n.EndsWith("_loop") ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; a.defaultSampleSettings = s;
        }
    }

    public static class GameBuilder
    {
        const string Gen = "Assets/Generated", Tex = "Assets/Art/Env/Textures/", Props = "Assets/Art/Env/Props/"; static readonly Dictionary<string, Material> mats = new(); static readonly HashSet<string> missing = new();
        static T Load<T>(string p) where T : Object => AssetDatabase.LoadAssetAtPath<T>(p);
        static void Dir(string p) { if (!AssetDatabase.IsValidFolder(p)) AssetDatabase.CreateFolder(Path.GetDirectoryName(p).Replace('\\', '/'), Path.GetFileName(p)); }

        static Material M(string name, string shader = "Backrooms/Surface") { var p = $"{Gen}/Materials/{name}.mat"; var m = Load<Material>(p); var s = Shader.Find(shader); if (!m) { m = new Material(s); AssetDatabase.CreateAsset(m, p); } m.shader = s; mats[name] = m; EditorUtility.SetDirty(m); return m; }
        static Material S(string name, string set, Color? col = null, float bump = 1, float smooth = 1, float metal = 1, float wet = 0, string dir = Tex, string shader = "Backrooms/Surface")
        {
            var m = M(name, shader); var a = Load<Texture2D>($"{dir}{set}_Albedo.png"); if (set != null && !a) missing.Add(set); m.SetTexture("_BaseMap", a); m.SetTexture("_BumpMap", Load<Texture2D>($"{dir}{set}_Normal.png")); var k = Load<Texture2D>($"{dir}{set}_Mask.png"); m.SetTexture("_MaskMap", k); m.SetColor("_BaseColor", col ?? Color.white); m.SetFloat("_BumpScale", bump); m.SetFloat("_Smoothness", smooth); m.SetFloat("_Metallic", k ? metal : metal == 1 ? 0 : metal); m.SetFloat("_Wet", wet);
            if (wet > 0) { m.SetTexture("_PuddleMap", Load<Texture2D>(Tex + "PuddleMask.png")); m.SetFloat("_WetOn", 1); m.EnableKeyword("BR_WET"); } else if (m.HasFloat("_WetOn")) { m.SetFloat("_WetOn", 0); m.DisableKeyword("BR_WET"); } return m;
        }
        static Material Flat(string name, Color c, float smooth, float metal = 0, Color? glow = null) { var m = S(name, null, c, 1, smooth, metal); m.SetColor("_EmissionColor", glow ?? Color.black); return m; }
        static void LampMat(string n, Color c) { var m = M(n, "Backrooms/Lamp"); m.SetColor("_Color", c); m.SetColor("_OffColor", new Color(.35f, .35f, .32f)); }

        static void Materials()
        {
            Color C(float r, float g, float b) => new(r, g, b);
            S("Wallpaper", "Wallpaper"); S("WallpaperRed", "WallpaperRed"); S("WallpaperStained", "WallpaperStained"); S("ManilaWall", "Wallpaper", C(1f, .9f, .72f)); S("WoodFloor", "DoorWood", C(.75f, .6f, .48f)); S("DoorWood", "DoorWood"); S("CeilingTile", "CeilingTile"); S("Carpet", "Carpet"); S("CarpetRed", "Carpet", C(.85f, .3f, .26f)); S("CarpetWet", "Carpet", C(.62f, .56f, .5f), 1, 1, 1, .7f);
            S("Trim", "DoorWood", C(1f, .84f, .56f), .4f); S("TrimDark", "DoorWood", C(.4f, .2f, .17f), .4f); S("PitWall", "Concrete", C(.2f, .18f, .15f)); S("Concrete", "Concrete"); S("ConcreteDark", "Concrete", C(.45f, .45f, .46f)); S("ConcreteFloor", "ConcreteFloor"); S("ConcreteFloorWet", "ConcreteFloor", null, 1, 1, 1, 1); S("ConcreteCeiling", "ConcreteCeiling");
            S("PaintYellow", "Concrete", C(1.35f, .98f, .22f)); S("PaintRed", "Concrete", C(.9f, .16f, .1f)); Flat("PaintBlack", C(.03f, .03f, .032f), .35f); Flat("PaintMark", C(.42f, .06f, .04f), .2f); S("DarkMetal", "DarkMetal"); S("PipeMetal", "PipeMetal"); S("RustMetal", "RustMetal"); S("PaintedGreen", "PaintedGreen"); S("Insulation", "Insulation"); S("BlackRubber", "BlackRubber"); S("WhitePlastic", "WhitePlastic"); S("WoodCrate", "WoodCrate"); S("Cardboard", "Cardboard");
            S("TunnelConcrete", "TunnelConcrete"); S("TunnelFloorWet", "TunnelFloor", null, 1, 1, 1, 1); S("Brick", "Brick"); foreach (var d in new[] { "Mold", "Scratches", "Handprints", "Leak", "Arrow", "Digits" }) { var m = M("Decal_" + d, "Backrooms/Decal"); m.SetTexture("_BaseMap", Load<Texture2D>($"{Tex}Decal_{d}.png")); m.SetFloat("_Smoothness", .15f); m.SetFloat("_Metallic", 0); }
            foreach (var (n, depth) in new[] { ("Brick", .0035f), ("CeilingTile", .005f), ("Carpet", .007f), ("CarpetRed", .007f), ("CarpetWet", .006f), ("Concrete", .003f), ("ConcreteDark", .003f), ("ConcreteFloor", .003f), ("ConcreteCeiling", .005f), ("TunnelConcrete", .005f), ("Insulation", .005f) }) mats[n].SetFloat("_Parallax", depth);
            LampMat("Lamp", C(8.2f, 7.4f, 5.2f)); LampMat("LampWarm", C(8.2f, 6.2f, 3.7f)); LampMat("LampCold", C(7.4f, 8.4f, 9f)); LampMat("LampOrange", C(9.4f, 5f, 1.9f)); LampMat("LampHotel", C(8.6f, 5.6f, 2.7f)); S("NoClip", "Wallpaper", null, 1, 1, 1, 0, Tex, "Backrooms/NoClip");
            Flat("Glass", C(.55f, .6f, .58f), .92f); Flat("EmissiveWhite", C(.9f, .9f, .85f), .5f, 0, C(3, 2.9f, 2.5f)); Flat("EmissiveRed", C(.6f, .05f, .04f), .5f, 0, C(3.2f, .16f, .1f)); Flat("EmissiveGreen", C(.1f, .7f, .25f), .5f, 0, C(.3f, 3.4f, .8f)); var lb = Flat("Label", Color.white, .35f); lb.SetTexture("_BaseMap", Load<Texture2D>(Props + "AlmondLabel.png")); Flat("Paper", C(.86f, .8f, .62f), .1f);
            var hz = "Assets/Art/Characters/Hazmat/"; S("Suit_Suit", "Suit", null, 1, 1, 1, 0, hz); S("Suit_Black", "Black", null, 1, 1, 1, 0, hz); Flat("Suit_Visor", C(.018f, .02f, .024f), .93f, .3f); Flat("Suit_Accent", C(.95f, .45f, .1f), .4f); Flat("Suit_Metal", C(.52f, .53f, .54f), .62f, .9f); LizardMat();
            foreach (var n in new[] { "Howler", "Hound", "SkinStealer", "Moth" }) S(n, n, null, 1, 1, 1, 0, "Assets/Art/Monsters/"); var sb = S("SmilerBody", "Smiler", C(.02f, .02f, .02f), 1, .4f, 0, 0, "Assets/Art/Monsters/"); var sg = S("SmilerGlow", "Smiler", null, 1, .5f, 0, 0, "Assets/Art/Monsters/"); sg.SetColor("_EmissionColor", C(5, 4.9f, 4.4f)); sg.SetFloat("_EmissionMask", 1);
            DeepMaterials(); var pf = M("Puff", "Backrooms/Puff"); pf.SetColor("_Tint", C(.9f, .9f, .9f)); pf.SetFloat("_Glow", .012f); var pd = M("PuffDark", "Backrooms/Puff"); pd.SetColor("_Tint", Color.black); pd.SetFloat("_Glow", 0); M("VHS", "Hidden/Backrooms/VHS"); M("Ghost", "Backrooms/Ghost");
        }

        /// <summary>Level 3 (Electrical Station), Level 5 (Terror Hotel) and their bosses.</summary>
        static void DeepMaterials()
        {
            Color C(float r, float g, float b) => new(r, g, b); S("WallpaperHotel", "WallpaperHotel"); S("CarpetHotel", "CarpetHotel"); S("MarbleFloor", "MarbleFloor"); S("PlasterCeiling", "PlasterCeiling"); S("TreadPlate", "TreadPlate"); S("Portrait", "Portrait"); mats["CarpetHotel"].SetFloat("_Parallax", .007f); mats["PlasterCeiling"].SetFloat("_Parallax", .006f);
            Flat("Brass", C(.62f, .42f, .14f), .68f, 1); Flat("Copper", C(.55f, .23f, .1f), .6f, 1); Flat("Velvet", C(.24f, .02f, .03f), .12f); Flat("Linen", C(.55f, .5f, .4f), .12f); Flat("Marble", C(.6f, .57f, .5f), .72f); Flat("Porcelain", C(.6f, .57f, .48f), .75f); Flat("Soot", C(.02f, .018f, .016f), .05f); Flat("Leaf", C(.1f, .09f, .03f), .2f);
            Flat("EmissiveWarm", C(.8f, .6f, .35f), .5f, 0, C(3.6f, 2.1f, .85f)); Flat("EmissiveBlue", C(.3f, .5f, .8f), .5f, 0, C(.6f, 1.5f, 3.6f)); Flat("EmissiveFire", C(.8f, .3f, .05f), .5f, 0, C(4, 1.2f, .2f)); Flat("Arc", Color.black, .5f, 0, C(9, 13, 20)); var f = M("Fire", "Backrooms/Puff"); f.SetColor("_Tint", Color.white); f.SetFloat("_Glow", 3.2f); f.SetFloat("_Soft", .15f);
            S("Leather", "Leather"); S("FoamWall", "FoamWall"); mats["FoamWall"].SetFloat("_Parallax", .012f); Flat("Chrome", C(.72f, .73f, .75f), .82f, 1); Flat("LensGlass", C(.02f, .025f, .04f), .95f); Flat("Foam", C(.05f, .05f, .055f), .05f); Flat("Fabric", C(.03f, .03f, .034f), .1f); Flat("EmissiveSoft", C(.9f, .88f, .82f), .4f, 0, C(4.2f, 3.9f, 3.4f)); Flat("FilmBrown", C(.06f, .035f, .02f), .65f); Flat("PaintBlue", C(.1f, .26f, .55f), .4f); Flat("Backpaper", C(.72f, .66f, .55f), .08f);
            foreach (var (n, c) in new[] { ("Lineman", C(3, 4.6f, 6.4f)), ("Beast", C(3.4f, 2.1f, 6.4f)), ("Cameraman", C(5, .5f, .25f)) }) { var m = S(n, n, null, 1, 1, 1, 0, "Assets/Art/Monsters/"); m.SetColor("_EmissionColor", c); m.SetFloat("_EmissionMask", 1); }
        }

        static string Slot(string n, string owner) { n = n.Split('.')[0]; if (owner == "LampTube" && n == "EmissiveWhite") return "WhitePlastic"; if (owner is "Hazmat" or "HazmatArms") return "Suit_" + n; if (owner == "Lizard" && n == "Accent") return "Suit_Accent"; return n; }
        static void Assign(GameObject g, string owner) { foreach (var r in g.GetComponentsInChildren<Renderer>(true)) r.sharedMaterials = r.sharedMaterials.Select(m => { var n = m ? Slot(m.name, owner) : ""; if (mats.TryGetValue(n, out var x)) return x; if (mats.TryGetValue(owner, out x)) return x; missing.Add($"{owner}:{n}"); return mats["WhitePlastic"]; }).ToArray(); }

        static GameObject Prop(string fbx, string name, string to, bool collider)
        {
            var src = Load<GameObject>(fbx); if (!src) { missing.Add(fbx); return null; } var root = new GameObject(name); var g = (GameObject)Object.Instantiate(src, root.transform); g.name = "Model"; Assign(g, name); foreach (var a in g.GetComponentsInChildren<Animator>()) Object.DestroyImmediate(a);
            if (collider) { var b = new Bounds(); bool first = true; foreach (var r in g.GetComponentsInChildren<Renderer>()) { if (first) { b = r.bounds; first = false; } else b.Encapsulate(r.bounds); } var c = root.AddComponent<BoxCollider>(); c.center = b.center; c.size = b.size; }
            var p = PrefabUtility.SaveAsPrefabAsset(root, $"{to}/{name}.prefab"); Object.DestroyImmediate(root); return p;
        }

        static GameObject Net<T>(string name, System.Action<GameObject, T> setup, bool owner) where T : NetworkBehaviour
        {
            var g = new GameObject(name); g.layer = 2; g.AddComponent<NetworkObject>(); var t = g.AddComponent<NetworkTransform>(); t.AuthorityMode = owner ? NetworkTransform.AuthorityModes.Owner : NetworkTransform.AuthorityModes.Server; t.SyncScaleX = t.SyncScaleY = t.SyncScaleZ = false; bool free = typeof(T) == typeof(DroppedItem); t.SyncRotAngleX = t.SyncRotAngleZ = free; t.PositionThreshold = .005f; t.RotAngleThreshold = .3f; t.UseHalfFloatPrecision = false; var c = g.AddComponent<T>(); setup(g, c); var p = PrefabUtility.SaveAsPrefabAsset(g, $"{Gen}/Prefabs/{name}.prefab"); Object.DestroyImmediate(g); return p;
        }

        [MenuItem("Backshots/1. Build all assets and the scene")]
        public static string BuildAll()
        {
            missing.Clear(); mats.Clear(); foreach (var d in new[] { Gen, Gen + "/Materials", Gen + "/Props", Gen + "/Prefabs", "Assets/Resources", "Assets/Resources/Icons" }) Dir(d); Materials(); AssetDatabase.SaveAssets(); Pipeline();
            var ga = Load<GameAssets>("Assets/Resources/GameAssets.asset"); if (!ga) { ga = ScriptableObject.CreateInstance<GameAssets>(); AssetDatabase.CreateAsset(ga, "Assets/Resources/GameAssets.asset"); } ga.materials = mats.Values.ToList(); ga.puff = mats["Puff"]; ga.puffDark = mats["PuffDark"]; ga.flashCookie = Cookie(); ga.props.Clear();
            foreach (var f in Directory.GetFiles(Props, "*.fbx")) { var p = Prop(f.Replace('\\', '/'), Path.GetFileNameWithoutExtension(f), Gen + "/Props", true); if (p) ga.props.Add(p); } foreach (var n in System.Enum.GetNames(typeof(MonsterKind))) { var p = Prop($"Assets/Art/Monsters/{n}.fbx", n, Gen + "/Props", false); if (p) ga.props.Add(p); }
            Hands(ga); ga.props.Add(Prop(LizardDir + "Lizard.fbx", "Lizard", Gen + "/Props", false)); var body = Prop("Assets/Art/Characters/Hazmat/Hazmat.fbx", "Hazmat", Gen + "/Props", false); Prop("Assets/Art/Characters/Hazmat/HazmatArms.fbx", "HazmatArms", "Assets/Resources", false); if (!body) { var b = new GameObject("Hazmat"); body = PrefabUtility.SaveAsPrefabAsset(b, Gen + "/Props/Hazmat.prefab"); Object.DestroyImmediate(b); } EditorUtility.SetDirty(ga);
            var player = Net<PlayerAvatar>("Player", (g, c) => { c.bodyPrefab = body; var cc = g.AddComponent<CharacterController>(); cc.height = 1.8f; cc.center = Vector3.up * .9f; cc.radius = .28f; cc.stepOffset = .3f; cc.skinWidth = .03f; cc.enabled = false; g.AddComponent<VoiceChat>(); }, true); var item = Net<DroppedItem>("DroppedItem", (g, c) => { var rb = g.AddComponent<Rigidbody>(); rb.mass = .4f; rb.angularDamping = 2; rb.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic; g.AddComponent<SphereCollider>().radius = .07f; }, false);
            var mon = System.Enum.GetValues(typeof(MonsterKind)).Cast<MonsterKind>().Select(k => Net<MonsterAI>("Monster_" + k, (g, c) => { c.kind = k; if (k == MonsterKind.SkinStealer) c.disguisePrefab = body; }, false)).ToArray();
            var list = Load<NetworkPrefabsList>(Gen + "/NetPrefabs.asset"); if (list) AssetDatabase.DeleteAsset(Gen + "/NetPrefabs.asset"); list = ScriptableObject.CreateInstance<NetworkPrefabsList>(); foreach (var p in mon.Append(player).Append(item)) list.Add(new NetworkPrefab { Prefab = p }); AssetDatabase.CreateAsset(list, Gen + "/NetPrefabs.asset"); Scene(player, item, mon, list); Player(); AssetDatabase.SaveAssets(); return "built; missing: " + (missing.Count == 0 ? "nothing" : string.Join(", ", missing));
        }

        /// <summary>Adds only the material of the little ghost, without rebuilding the scene.</summary>
        [MenuItem("Backshots/Update ghost only")]
        public static string BuildGhost() { var ga = Load<GameAssets>("Assets/Resources/GameAssets.asset"); var g = M("Ghost", "Backrooms/Ghost"); if (!ga.materials.Contains(g)) ga.materials.Add(g); EditorUtility.SetDirty(ga); AssetDatabase.SaveAssets(); return "ghost built"; }

        const string HandDir = "Assets/Art/Characters/Hands/";
        static void Hands(GameAssets ga) { ga.props.RemoveAll(x => !x || x.name.StartsWith("Hand")); foreach (var f in Directory.GetFiles(HandDir, "*.fbx")) { var p = Prop(f.Replace('\\', '/'), Path.GetFileNameWithoutExtension(f), Gen + "/Props", false); if (p) ga.props.Add(p); } }
        /// <summary>Adds or refreshes only the hands and the items they hold, without rebuilding the scene.</summary>
        [MenuItem("Backshots/Update hands only")]
        public static string BuildHands()
        {
            missing.Clear(); mats.Clear(); var ga = Load<GameAssets>("Assets/Resources/GameAssets.asset"); foreach (var m in ga.materials) if (m) mats[m.name] = m; Hands(ga); Prop(Props + "Medkit.fbx", "Medkit", Gen + "/Props", true); EditorUtility.SetDirty(ga); AssetDatabase.SaveAssets(); return "hands built; missing: " + (missing.Count == 0 ? "nothing" : string.Join(", ", missing));
        }

        const string LizardDir = "Assets/Art/Characters/Lizard/"; static Material LizardMat() => S("Lizard", "Lizard", null, 1, 1, 1, 0, LizardDir);
        /// <summary>Adds or refreshes only the lizard, without rebuilding the scene.</summary>
        [MenuItem("Backshots/Update lizard only")]
        public static string BuildLizard()
        {
            missing.Clear(); mats.Clear(); var ga = Load<GameAssets>("Assets/Resources/GameAssets.asset"); foreach (var m in ga.materials) if (m) mats[m.name] = m; var liz = LizardMat(); if (!ga.materials.Contains(liz)) ga.materials.Add(liz); var p = Prop(LizardDir + "Lizard.fbx", "Lizard", Gen + "/Props", false); ga.props.RemoveAll(x => !x || x.name == "Lizard"); if (p) ga.props.Add(p); EditorUtility.SetDirty(ga); AssetDatabase.SaveAssets(); return "lizard built; missing: " + (missing.Count == 0 ? "nothing" : string.Join(", ", missing));
        }

        static Texture2D Cookie()
        {
            const int N = 256; var t = new Texture2D(N, N, TextureFormat.RGBA32, false); for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) { float dx = (x + .5f) / N * 2 - 1, dy = (y + .5f) / N * 2 - 1, r = Mathf.Sqrt(dx * dx + dy * dy), a = Mathf.Atan2(dy, dx); float v = Mathf.SmoothStep(1, 0, (r - .3f) / .66f) * .72f + Mathf.Exp(-r * r * 16) * .5f; v *= .93f + .07f * Mathf.Sin(r * 46 + Mathf.Sin(a * 3)); v = Mathf.Clamp01(v) * Mathf.Clamp01((1 - r) * 12); t.SetPixel(x, y, new Color(v, v, v, v)); }
            var p = Gen + "/FlashCookie.png"; File.WriteAllBytes(p, t.EncodeToPNG()); AssetDatabase.ImportAsset(p); var i = (TextureImporter)AssetImporter.GetAtPath(p); i.wrapMode = TextureWrapMode.Clamp; i.sRGBTexture = false; i.mipmapEnabled = false; i.SaveAndReimport(); return Load<Texture2D>(p);
        }

        static void Feature<T>(UniversalRendererData r, string name) where T : ScriptableRendererFeature
        {
            if (r.rendererFeatures.Any(x => x is T)) return; var f = ScriptableObject.CreateInstance<T>(); f.name = name; AssetDatabase.AddObjectToAsset(f, r); AssetDatabase.TryGetGUIDAndLocalFileIdentifier(f, out _, out long id);
            var so = new SerializedObject(r); var l = so.FindProperty("m_RendererFeatures"); var m = so.FindProperty("m_RendererFeatureMap"); l.arraySize++; l.GetArrayElementAtIndex(l.arraySize - 1).objectReferenceValue = f; m.arraySize++; m.GetArrayElementAtIndex(m.arraySize - 1).longValue = id; so.ApplyModifiedPropertiesWithoutUndo();
        }

        static void Pipeline()
        {
            foreach (var g in AssetDatabase.FindAssets("t:UniversalRenderPipelineAsset", new[] { "Assets" })) { var a = Load<UniversalRenderPipelineAsset>(AssetDatabase.GUIDToAssetPath(g)); var so = new SerializedObject(a); void I(string n, int v) { var p = so.FindProperty(n); if (p == null) missing.Add("urp." + n); else if (p.propertyType == SerializedPropertyType.Boolean) p.boolValue = v != 0; else p.intValue = v; } I("m_RequireDepthTexture", 1); I("m_SupportsHDR", 1); I("m_AdditionalLightsRenderingMode", 1); I("m_AdditionalLightsPerObjectLimit", 8); I("m_AdditionalLightShadowsSupported", 1); I("m_AdditionalLightsShadowmapResolution", 4096); I("m_AdditionalLightsShadowResolutionTierHigh", 1024); I("m_AdditionalLightsShadowResolutionTierMedium", 512); I("m_SoftShadowsSupported", 1); I("m_MSAA", 1); so.FindProperty("m_ShadowDistance").floatValue = 32; so.ApplyModifiedPropertiesWithoutUndo(); EditorUtility.SetDirty(a); }
            foreach (var g in AssetDatabase.FindAssets("t:UniversalRendererData"))
            {
                var path = AssetDatabase.GUIDToAssetPath(g); if (!path.StartsWith("Assets/Settings")) continue; var r = Load<UniversalRendererData>(path); r.renderingMode = RenderingMode.ForwardPlus; var f = r.rendererFeatures.OfType<FullScreenPassRendererFeature>().FirstOrDefault(); if (!f) { f = ScriptableObject.CreateInstance<FullScreenPassRendererFeature>(); f.name = "VHS"; AssetDatabase.AddObjectToAsset(f, r); AssetDatabase.TryGetGUIDAndLocalFileIdentifier(f, out _, out long id); var so = new SerializedObject(r); var l = so.FindProperty("m_RendererFeatures"); var m = so.FindProperty("m_RendererFeatureMap"); l.arraySize++; l.GetArrayElementAtIndex(l.arraySize - 1).objectReferenceValue = f; m.arraySize++; m.GetArrayElementAtIndex(m.arraySize - 1).longValue = id; so.ApplyModifiedPropertiesWithoutUndo(); }
                Feature<LampShadowFeature>(r, "Lamp shadows"); var ao = r.rendererFeatures.FirstOrDefault(x => x && x.GetType().Name == "ScreenSpaceAmbientOcclusion");
                if (ao) { var so = new SerializedObject(ao); void P(string n, float v) { var p = so.FindProperty("m_Settings." + n); if (p == null) missing.Add("ao." + n); else if (p.propertyType == SerializedPropertyType.Float) p.floatValue = v; else p.intValue = (int)v; } P("Intensity", 1.5f); P("Radius", .45f); P("DirectLightingStrength", .3f); P("Falloff", 40); P("Samples", 0); so.ApplyModifiedPropertiesWithoutUndo(); EditorUtility.SetDirty(ao); }
                f.passMaterial = mats["VHS"]; f.passIndex = 0; f.fetchColorBuffer = true; f.injectionPoint = FullScreenPassRendererFeature.InjectionPoint.AfterRenderingPostProcessing; f.requirements = ScriptableRenderPassInput.None; EditorUtility.SetDirty(f); EditorUtility.SetDirty(r);
            }
        }

        static void Scene(GameObject player, GameObject item, GameObject[] mon, NetworkPrefabsList list)
        {
            var sc = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); var cg = new GameObject("Main Camera") { tag = "MainCamera" }; var cam = cg.AddComponent<Camera>(); cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Color.black; cam.nearClipPlane = .04f; cam.farClipPlane = 140; cg.AddComponent<AudioListener>(); cg.AddComponent<AudioReverbFilter>().reverbPreset = AudioReverbPreset.CarpetedHallway; var cd = cam.GetUniversalAdditionalCameraData(); cd.renderPostProcessing = true; cd.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing; cd.antialiasingQuality = AntialiasingQuality.High;
            var pp = Gen + "/Post.asset"; AssetDatabase.DeleteAsset(pp); var prof = ScriptableObject.CreateInstance<VolumeProfile>(); AssetDatabase.CreateAsset(prof, pp); T Add<T>() where T : VolumeComponent { var c = prof.Add<T>(true); c.name = typeof(T).Name; AssetDatabase.AddObjectToAsset(c, prof); return c; } var tm = Add<Tonemapping>(); tm.mode.value = TonemappingMode.Neutral; var bl = Add<Bloom>(); bl.threshold.value = 1.05f; bl.intensity.value = .6f; bl.scatter.value = .62f; bl.highQualityFiltering.value = true; var ca = Add<ColorAdjustments>(); ca.postExposure.value = .1f; ca.contrast.value = 14; ca.saturation.value = -4; ca.colorFilter.value = Color.white; ca.hueShift.value = 0; var v = new GameObject("Post").AddComponent<Volume>(); v.isGlobal = true; v.sharedProfile = prof;
            var ng = new GameObject("NetworkManager"); var nm = ng.AddComponent<NetworkManager>(); var utp = ng.AddComponent<UnityTransport>(); utp.MaxPacketQueueSize = 512; nm.NetworkConfig ??= new NetworkConfig(); nm.NetworkConfig.NetworkTransport = utp; nm.NetworkConfig.PlayerPrefab = player; nm.NetworkConfig.TickRate = 30; nm.NetworkConfig.ConnectionApproval = true; nm.NetworkConfig.EnableSceneManagement = true; nm.NetworkConfig.Prefabs.NetworkPrefabsLists = new List<NetworkPrefabsList> { list }; ng.AddComponent<GameSession>();
            var dg = new GameObject("GameDirector"); dg.AddComponent<NetworkObject>(); var gd = dg.AddComponent<GameDirector>(); gd.monsterPrefabs = mon; gd.itemPrefab = item;
            var ps = Load<PanelSettings>(Gen + "/Panel.asset"); if (!ps) { ps = ScriptableObject.CreateInstance<PanelSettings>(); AssetDatabase.CreateAsset(ps, Gen + "/Panel.asset"); } ps.themeStyleSheet = Load<ThemeStyleSheet>("Assets/UI/Game.tss"); ps.scaleMode = PanelScaleMode.ScaleWithScreenSize; ps.referenceResolution = new Vector2Int(1920, 1080); ps.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight; ps.match = 1; EditorUtility.SetDirty(ps); var ug = new GameObject("UI"); ug.AddComponent<UIDocument>().panelSettings = ps; ug.AddComponent<GameUI>();
            RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.black; RenderSettings.skybox = null; EditorSceneManager.SaveScene(sc, "Assets/Scenes/Game.unity");
            // The network id of an in-scene object only exists once the scene has a file: reopen, revalidate, save again.
            sc = EditorSceneManager.OpenScene("Assets/Scenes/Game.unity"); var no = Object.FindAnyObjectByType<GameDirector>().GetComponent<NetworkObject>(); typeof(NetworkObject).GetMethod("OnValidate", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic)?.Invoke(no, null); EditorUtility.SetDirty(no); EditorSceneManager.MarkSceneDirty(sc); EditorSceneManager.SaveScene(sc); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene("Assets/Scenes/Game.unity", true) };
        }

        static void Player() { PlayerSettings.productName = "Backshots"; PlayerSettings.companyName = "Janiruini"; PlayerSettings.runInBackground = true; PlayerSettings.colorSpace = ColorSpace.Linear; PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow; PlayerSettings.resizableWindow = true; PlayerSettings.SplashScreen.showUnityLogo = false; PlayerSettings.forceSingleInstance = false; }

        [MenuItem("Backshots/2. Render item icons")]
        public static string Icons() => Icons(null);
        public static string Icons(ItemType? only)
        {
            foreach (var (n, v) in new[] { ("_BRAmbient", new Vector4(.55f, .55f, .55f, 1)), ("_BRMisc", new Vector4(0, 3, 0, 1)), ("_BRFog", Vector4.zero), ("_BRFogLow", new Vector4(0, 1, 0, 0)) }) Shader.SetGlobalVector(n, v); Shader.SetGlobalTexture("_BRLight", Texture2D.blackTexture); Shader.SetGlobalTexture("_BRLampMap", Texture2D.blackTexture);
            var at = new Vector3(0, -500, 0); var cg = new GameObject("icon cam"); var cam = cg.AddComponent<Camera>(); cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0, 0, 0, 0); cam.fieldOfView = 24; var l1 = new GameObject("l").AddComponent<Light>(); l1.type = LightType.Point; l1.range = 9; l1.intensity = only == ItemType.Flashlight ? 26 : 6; l1.transform.position = at + new Vector3(1.2f, 1.6f, 1.6f); var rt = new RenderTexture(192, 192, 24, RenderTextureFormat.ARGB32); int done = 0;
            foreach (ItemType t in System.Enum.GetValues(typeof(ItemType))) { if (t == ItemType.None || only is { } o && o != t) continue; var pf = Load<GameObject>($"{Gen}/Props/{Items.Prop(t)}.prefab"); if (!pf) continue; var g = Object.Instantiate(pf, at, Quaternion.Euler(0, 24, t is ItemType.Glowstick or ItemType.Fuse ? 28 : 0) * Quaternion.Euler(0, t == ItemType.Flashlight ? 100 : 0, 0)); var b = new Bounds(at, Vector3.zero); bool f = true; foreach (var r in g.GetComponentsInChildren<Renderer>()) { if (f) { b = r.bounds; f = false; } else b.Encapsulate(r.bounds); } float s = b.extents.magnitude; cg.transform.position = b.center + new Vector3(.25f, .45f, 1).normalized * s * 5.1f; cg.transform.LookAt(b.center); cam.nearClipPlane = .01f; var q = new UniversalRenderPipeline.SingleCameraRequest { destination = rt }; RenderPipeline.SubmitRenderRequest(cam, q); RenderTexture.active = rt; var x = new Texture2D(192, 192, TextureFormat.RGBA32, false); x.ReadPixels(new Rect(0, 0, 192, 192), 0, 0);
                // the camera gives no usable alpha: whatever differs between a black and a white background is see-through
                cam.backgroundColor = Color.white; RenderPipeline.SubmitRenderRequest(cam, q); RenderTexture.active = rt; var wh = new Texture2D(192, 192, TextureFormat.RGBA32, false); wh.ReadPixels(new Rect(0, 0, 192, 192), 0, 0); RenderTexture.active = null; cam.backgroundColor = Color.clear; var px = x.GetPixels(); var pw = wh.GetPixels();
                for (int i = 0; i < px.Length; i++) { float a = Mathf.Clamp01(1 - (pw[i].g - px[i].g)), k = a > .02f ? 1 / a : 0; px[i] = new Color(px[i].r * k, px[i].g * k, px[i].b * k, a); } x.SetPixels(px); Object.DestroyImmediate(wh); File.WriteAllBytes($"Assets/Resources/Icons/{Items.Prop(t)}.png", x.EncodeToPNG()); Object.DestroyImmediate(g); done++; }
            Object.DestroyImmediate(cg); Object.DestroyImmediate(l1.gameObject); rt.Release(); AssetDatabase.Refresh(); return done + " icons";
        }

        static string Build(string dir, BuildOptions o) { Directory.CreateDirectory(dir); var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { "Assets/Scenes/Game.unity" }, locationPathName = dir + "/Backshots.exe", target = BuildTarget.StandaloneWindows64, options = o }); return $"{r.summary.result} errors={r.summary.totalErrors} size={r.summary.totalSize / 1048576} MB time={r.summary.totalTime.TotalSeconds:0}s"; }
        [MenuItem("Backshots/3. Windows test build")] public static string BuildDev() => Build("../Builds/Dev", BuildOptions.Development);
        [MenuItem("Backshots/4. Windows release build")] public static string BuildRelease() => Build("../Builds/Windows", BuildOptions.None);
    }
}
