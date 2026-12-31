using Unity.Netcode;
using UnityEngine;

namespace Backrooms
{
    /// <summary>Loose item or burning glowstick. Physics runs on the server.</summary>
    public class DroppedItem : NetworkBehaviour
    {
        public static readonly System.Collections.Generic.List<DroppedItem> All = new();
        public readonly NetworkVariable<byte> Item = new(); public readonly NetworkVariable<bool> Lit = new();
        ItemType startItem; bool startLit; Light glow; float born;
        public Vector3 Aim => Item.Value == (byte)ItemType.Soul ? transform.position + Vector3.up * SoulFx.Hover : transform.position;
        public void Prepare(ItemType t, bool lit) { startItem = t; startLit = lit; }

        public override void OnNetworkSpawn()
        {
            if (IsServer) { Item.Value = (byte)startItem; Lit.Value = startLit; } else GetComponent<Rigidbody>().isKinematic = true;
            All.Add(this); born = Time.time; Build(); Item.OnValueChanged += (_, _) => Build();
        }
        public override void OnNetworkDespawn() => All.Remove(this);

        void Build()
        {
            for (int i = transform.childCount - 1; i >= 0; i--) Destroy(transform.GetChild(i).gameObject); if (Item.Value == 0) return;
            if (Item.Value == (byte)ItemType.Soul) { SoulFx.Make(transform, 1, true); Sfx.Loop("whisper_loop", transform, .55f, 15); return; }
            var p = GameAssets.Prop(Items.Prop((ItemType)Item.Value)); if (p) { var g = Instantiate(p, transform); foreach (var c in g.GetComponentsInChildren<Collider>()) Destroy(c); g.transform.localPosition = Vector3.down * .05f; }
            if (!Lit.Value) return; var l = new GameObject("glow"); l.transform.SetParent(transform, false); glow = l.AddComponent<Light>(); glow.type = LightType.Point; glow.range = 8; glow.color = new Color(.45f, 1f, .35f); glow.intensity = 3.2f;
        }

        void Update()
        {
            if (glow) { float age = Time.time - born; glow.intensity = 3.2f * Mathf.Clamp01((110 - age) / 25) * (.93f + .07f * Mathf.PerlinNoise(Time.time * 5, 0)); if (IsServer && age > 110 && IsSpawned) NetworkObject.Despawn(); }
            if (IsServer && IsSpawned && transform.position.y < -7)
            {   // fuses and souls must never get lost, so a pit gives them back at the entrance
                if (Item.Value is (byte)ItemType.Fuse or (byte)ItemType.Soul && LevelInstance.Current) { var rb = GetComponent<Rigidbody>(); rb.linearVelocity = Vector3.zero; rb.position = LevelInstance.Current.data.spawn + Vector3.up; transform.position = rb.position; }
                else NetworkObject.Despawn();
            }
        }
        void OnCollisionEnter(Collision c) { if (IsServer && Lit.Value && c.relativeVelocity.magnitude > 2 && GameDirector.I) GameDirector.I.Noise(transform.position, 15); }
    }

    /// <summary>Short-lived world marker for the ping key.</summary>
    public class PingMarker : MonoBehaviour
    {
        public static readonly System.Collections.Generic.List<PingMarker> All = new(); public Color color; public string who; float until;
        public static void Show(Vector3 at, Color c, string who) { var g = new GameObject("ping"); g.transform.position = at; var p = g.AddComponent<PingMarker>(); p.color = c; p.who = who; p.until = Time.time + 5; All.Add(p); Sfx.Play("ping", at, .8f, 40); }
        void Update() { if (Time.time > until) Destroy(gameObject); }
        void OnDestroy() => All.Remove(this);
    }
}
