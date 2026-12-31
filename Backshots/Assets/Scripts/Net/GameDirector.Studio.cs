using System.Collections;
using System.Collections.Generic;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.AI;

namespace Backrooms
{
    /// <summary>
    /// Level 4, the Video Shoot. Whoever stays in the picture for five seconds is cut straight into a scene with somebody else:
    /// they stand in front of another player and give them a kiss. That costs the kisser 30 sanity.
    /// </summary>
    public partial class GameDirector
    {
        public const float FilmTime = 5, KissCost = 30; float nextFilm; public static event System.Action<PlayerAvatar, PlayerAvatar> Kissed;
        int Crew => 3 + (PlayerAvatar.All.Count > 3 ? 1 : 0) + (Difficulty > 1 ? 1 : 0);

        void Films()
        {
            if (Time.time < nextFilm) return; float dt = Mathf.Min(.1f + Time.time - nextFilm, .25f); nextFilm = Time.time + .1f;
            foreach (var p in PlayerAvatar.All)
            {
                MonsterAI by = null; if (p.Life == Life.Alive && !p.FilmBreak) foreach (var m in monsters) if (m && m.kind == MonsterKind.Cameraman && m.InShot(p, 1.12f)) { by = m; break; }
                p.film = p.Life != Life.Alive || p.FilmBreak ? 0 : by ? p.film + dt : Mathf.Max(0, p.film - dt * 1.6f); byte v = (byte)Mathf.Clamp(Mathf.CeilToInt(p.film / FilmTime * 50) * 2, 0, 100); if (p.Filmed.Value != v) p.Filmed.Value = v; if (p.film >= FilmTime) Scene(p, by);
            }
        }
        void Scene(PlayerAvatar p, MonsterAI by)
        {
            p.film = 0; p.Filmed.Value = 0; var with = PlayerAvatar.All.FindAll(q => q != p && q.Life == Life.Alive && !q.InScene); var q = with.Count > 0 ? with[Random.Range(0, with.Count)] : null; Vector3 at, face;
            if (q) { face = q.transform.position; at = Beside(q.transform.position, q.transform.eulerAngles.y, .82f); }
            else
            {   // nobody else is standing: then the couch gets the kiss
                var couches = World.data.props.FindAll(c => c.name == "LeatherCouch" && c.pos.y < .01f && c.euler.z == 0 && (c.pos - p.transform.position).magnitude > 9); if (couches.Count == 0) return; var c = couches[Random.Range(0, couches.Count)]; face = c.pos + Vector3.up * .5f; at = Beside(c.pos, c.euler.y, .95f);
            }
            var from = by ? by.transform.position + Vector3.up * 1.6f : p.Eye; foreach (var m in monsters) if (m && m.kind == MonsterKind.Cameraman && (m == by || m.TargetIs(p) || q && m.TargetIs(q))) m.Cut(m == by ? 9 : 4);
            p.Break(9); if (q) q.Break(7); var d = face - at; KissRpc(p.NetworkObjectId, q ? q.NetworkObjectId : 0, from, at + Vector3.up * .05f, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, face);
        }
        /// <summary>A free spot around a point, in front of it if possible, on the same side of every wall.</summary>
        Vector3 Beside(Vector3 c, float yaw, float dist)
        {
            foreach (float a in new[] { 0f, 35, -35, 70, -70, 110, -110, 150, -150, 180 }) { var w = c + Quaternion.Euler(0, yaw + a, 0) * Vector3.forward * dist; if (NavMesh.SamplePosition(w, out var h, .3f, NavMesh.AllAreas) && World.Sees(c, h.position)) return h.position; }
            return NavMesh.SamplePosition(c, out var n, 2, NavMesh.AllAreas) ? n.position : c;
        }

        [Rpc(SendTo.Everyone)] void KissRpc(ulong who, ulong with, Vector3 camera, Vector3 at, float yaw, Vector3 face) => StartCoroutine(PlayKiss(PlayerAvatar.ById(who), PlayerAvatar.ById(with), camera, at, yaw, face));
        IEnumerator PlayKiss(PlayerAvatar a, PlayerAvatar b, Vector3 camera, Vector3 at, float yaw, Vector3 face)
        {
            Sfx.Play("camera_snap", camera, .9f, 20); if (!a) yield break; Kissed?.Invoke(a, b); int seed = Key.Value.seed; a.KissScene(BodyRig.Pose.Kiss, 1.7f); if (b) b.KissScene(BodyRig.Pose.Kissed, 1.7f);
            if (a.IsOwner) { a.Teleport(at, yaw); if (a.Control) a.Control.OnScene(b ? b.transform : null, face, true); } if (b && b.IsOwner && b.Control) b.Control.OnScene(a.transform, at, false);
            yield return new WaitForSeconds(.62f); if (!a || Key.Value.seed != seed) yield break; var mid = b ? Vector3.Lerp(a.Eye, b.Eye, .5f) : a.Eye + a.transform.forward * .35f + Vector3.down * .3f; Sfx.Play("kiss", mid, 1, 22); Hearts.Pop(mid); if (a.IsOwner && a.Control) a.Control.OnKiss(KissCost);
        }
    }

    /// <summary>A handful of small red hearts that float up and vanish.</summary>
    public class Hearts : MonoBehaviour
    {
        static Mesh mesh; static Material mat; float t; Vector3 v; float size, spin;
        public static void Pop(Vector3 at)
        {
            if (!mesh) Build(); if (!mat) { mat = new Material(GameAssets.Mat("EmissiveRed")); mat.SetColor("_BaseColor", new Color(.8f, .02f, .08f)); mat.SetColor("_EmissionColor", new Color(.75f, .015f, .06f)); } for (int i = 0; i < 9; i++) { var g = new GameObject("heart"); g.transform.position = at + Random.insideUnitSphere * .14f; g.AddComponent<MeshFilter>().sharedMesh = mesh; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; var h = g.AddComponent<Hearts>(); h.v = new Vector3(Random.Range(-.35f, .35f), Random.Range(.35f, .8f), Random.Range(-.35f, .35f)); h.size = Random.Range(.025f, .055f); h.spin = Random.Range(0, 6.28f); h.t = -i * .04f; g.transform.localScale = Vector3.zero; }
        }
        static void Build()
        {
            const int N = 28; var v = new List<Vector3>(); var n = new List<Vector3>(); var ix = new List<int>();
            for (int s = 0; s < 2; s++) { float z = s == 0 ? .28f : -.28f; int c = v.Count; v.Add(new Vector3(0, .1f, z)); n.Add(new Vector3(0, 0, Mathf.Sign(z))); for (int i = 0; i <= N; i++) { float a = i * Mathf.PI * 2 / N, x = 16 * Mathf.Pow(Mathf.Sin(a), 3), y = 13 * Mathf.Cos(a) - 5 * Mathf.Cos(2 * a) - 2 * Mathf.Cos(3 * a) - Mathf.Cos(4 * a); var p = new Vector3(x, y, 0) / 16; v.Add(p); n.Add((p + Vector3.forward * Mathf.Sign(z)).normalized); } for (int i = 0; i < N; i++) { if (s == 0) ix.AddRange(new[] { c, c + 2 + i, c + 1 + i }); else ix.AddRange(new[] { c, c + 1 + i, c + 2 + i }); } }
            mesh = new Mesh { name = "Heart" }; mesh.SetVertices(v); mesh.SetNormals(n); mesh.SetTriangles(ix, 0); mesh.RecalculateBounds();
        }
        void Update()
        {
            t += Time.deltaTime; if (t < 0) return; if (t > 1.7f) { Destroy(gameObject); return; } v *= Mathf.Exp(-Time.deltaTime * .9f); transform.position += (v + new Vector3(Mathf.Sin(t * 5 + spin), 0, Mathf.Cos(t * 5 + spin)) * .12f) * Time.deltaTime;
            transform.localScale = Vector3.one * (size * Mathf.SmoothStep(0, 1, t * 6) * Mathf.SmoothStep(0, 1, (1.7f - t) * 2)); if (Camera.main) transform.rotation = Quaternion.LookRotation(Camera.main.transform.position - transform.position) * Quaternion.Euler(0, Mathf.Sin(t * 3 + spin) * 35, Mathf.Sin(t * 4 + spin) * 12);
        }
    }
}
