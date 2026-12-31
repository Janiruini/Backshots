using System;
using System.Collections.Generic;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading.Tasks;
using Unity.Netcode;
using Unity.Netcode.Transports.UTP;
using Unity.Services.Authentication;
using Unity.Services.Core;
using Unity.Services.Multiplayer;
using UnityEngine;

namespace Backrooms
{
    /// <summary>Starts and ends games: LAN with discovery, direct IP, or a join code over Unity Relay.</summary>
    [DefaultExecutionOrder(-50)] public class GameSession : MonoBehaviour
    {
        public const int MaxPlayers = 6; public const ushort Port = 7777, BeaconPort = 47791; public const string Version = "6";
        public static GameSession I { get; private set; } static string carried = ""; public string Status = "", JoinCode = ""; public bool Busy; public event Action Ended;
        public class Found { public string name, ip; public ushort port; public int players; public float seen; } public readonly List<Found> Games = new();
        NetworkManager nm; UnityTransport utp; ISession online; UdpClient beacon, listener; float nextBeacon; bool leaving; ushort port = Port;
        public bool OnlineAvailable => !string.IsNullOrEmpty(Application.cloudProjectId); public bool Running => nm && (nm.IsListening || nm.IsClient);

        void Awake()
        {
            I = this; Status = carried; carried = ""; nm = GetComponent<NetworkManager>(); utp = GetComponent<UnityTransport>(); Application.runInBackground = true; nm.NetworkConfig.ConnectionApproval = true; nm.NetworkConfig.ConnectionData = Encoding.UTF8.GetBytes(Version); nm.ConnectionApprovalCallback = Approve;
            nm.OnClientStopped += _ => OnStopped(); nm.OnServerStopped += _ => OnStopped(); nm.OnClientConnectedCallback += id => { if (id == nm.LocalClientId) { Busy = false; Status = ""; } }; nm.OnClientDisconnectCallback += id => promised.Remove(id); nm.OnTransportFailure += () => { Status = Loc.T("Netzwerkfehler.", "Network failure."); Leave(); };
        }
        /// <summary>Approved players join the connected list a little later, so their seats are counted from the approval on.</summary>
        readonly System.Collections.Generic.Dictionary<ulong, float> promised = new();
        int Seats() { int n = nm.ConnectedClientsIds.Count; foreach (var p in promised) if (Time.unscaledTime - p.Value < 15 && !System.Linq.Enumerable.Contains(nm.ConnectedClientsIds, p.Key)) n++; return n; }
        void Approve(NetworkManager.ConnectionApprovalRequest q, NetworkManager.ConnectionApprovalResponse r)
        {
            bool host = q.ClientNetworkId == NetworkManager.ServerClientId, ok = q.Payload != null && Encoding.UTF8.GetString(q.Payload) == Version, room = Seats() < MaxPlayers; r.Approved = host || (ok && room); if (r.Approved) promised[q.ClientNetworkId] = Time.unscaledTime; r.CreatePlayerObject = r.Approved; r.Position = LevelInstance.Current ? LevelInstance.Current.data.spawn : Vector3.zero; r.Reason = !ok ? "version" : !room ? "full" : "";
        }

        // ------------------------------------------------------------------ LAN / direct
        public bool HostLan(ushort p = Port)
        {
            if (Busy || Running) return false; port = p; StopListening(); utp.SetConnectionData("127.0.0.1", p, "0.0.0.0"); if (!nm.StartHost()) { Status = Loc.T($"Port {p} ist belegt.", $"Port {p} is in use."); return false; } JoinCode = ""; try { beacon = new UdpClient { EnableBroadcast = true }; } catch (Exception) { beacon = null; } return true;
        }
        public bool JoinDirect(string address)
        {
            if (Busy || Running) return false; address = address.Trim(); ushort p = Port; int c = address.LastIndexOf(':'); if (c > 0 && ushort.TryParse(address[(c + 1)..], out var q)) { p = q; address = address[..c]; }
            if (!IPAddress.TryParse(address, out _)) { try { foreach (var a in Dns.GetHostAddresses(address)) if (a.AddressFamily == AddressFamily.InterNetwork) { address = a.ToString(); break; } } catch (Exception) { Status = Loc.T("Adresse nicht gefunden.", "Address not found."); return false; } }
            StopListening(); utp.SetConnectionData(address, p); Busy = true; Status = Loc.T("Verbinde…", "Connecting…"); if (nm.StartClient()) return true; Busy = false; Status = Loc.T("Verbindung fehlgeschlagen.", "Connection failed."); return false;
        }

        // ------------------------------------------------------------------ online by code
        async Task Login() { if (UnityServices.State != ServicesInitializationState.Initialized) await UnityServices.InitializeAsync(); if (!AuthenticationService.Instance.IsSignedIn) await AuthenticationService.Instance.SignInAnonymouslyAsync(); }
        public async void HostOnline() => await Guard(async () => { await Login(); var s = await MultiplayerService.Instance.CreateSessionAsync(new SessionOptions { MaxPlayers = MaxPlayers, IsPrivate = true, Name = "Backshots" }.WithRelayNetwork()); online = s; JoinCode = s.Code; });
        public async void JoinOnline(string code) => await Guard(async () => { await Login(); online = await MultiplayerService.Instance.JoinSessionByCodeAsync(code.Trim().ToUpperInvariant()); JoinCode = online.Code; });
        async Task Guard(Func<Task> a)
        {
            if (Busy || Running) return; if (!OnlineAvailable) { Status = Loc.T("Online-Codes brauchen eine Unity-Cloud-Verknüpfung (siehe README).", "Online codes need the Unity Cloud link (see README)."); return; } Busy = true; StopListening(); Status = Loc.T("Verbinde…", "Connecting…");
            try { await a(); Status = ""; } catch (Exception e) { Debug.LogWarning("Online session failed: " + e.Message); Status = Loc.T("Online-Verbindung fehlgeschlagen. Code prüfen.", "Online connection failed. Check the code."); if (Running) nm.Shutdown(); } Busy = false;
        }

        public async void Leave()
        {
            if (leaving) return; leaving = true; var s = online; online = null; try { if (s != null) await s.LeaveAsync(); } catch (Exception) { } if (nm && nm.IsListening) nm.Shutdown(); leaving = false; if (!nm || !nm.ShutdownInProgress) OnStopped();
        }
        void OnStopped()
        {
            if (Busy && Status == Loc.T("Verbinde…", "Connecting…")) Status = nm.DisconnectReason switch { "full" => Loc.T("Die Lobby ist voll (6/6).", "The lobby is full (6/6)."), "version" => Loc.T("Andere Spielversion.", "Different game version."), _ => Loc.T("Host nicht erreichbar.", "Host unreachable.") }; else if (!nm.IsServer && !leaving && Status == "" && JoinCode != "left") Status = Loc.T("Verbindung beendet.", "Disconnected.");
            Busy = false; JoinCode = ""; beacon?.Close(); beacon = null; Ended?.Invoke(); if (!ending) { ending = true; StartCoroutine(Restart()); }
        }

        /// <summary>A fresh scene after every session keeps leftovers of the last one out of the next.</summary>
        bool ending; System.Collections.IEnumerator Restart()
        {
            while (nm && nm.ShutdownInProgress) yield return null; yield return null; carried = Status; listener?.Close(); listener = null; Destroy(gameObject); UnityEngine.SceneManagement.SceneManager.LoadScene(0);
        }

        // ------------------------------------------------------------------ LAN discovery
        public void StartListening() { if (listener != null) return; try { listener = new UdpClient(); listener.Client.SetSocketOption(SocketOptionLevel.Socket, SocketOptionName.ReuseAddress, true); listener.Client.Bind(new IPEndPoint(IPAddress.Any, BeaconPort)); } catch (Exception) { listener = null; } }
        public void StopListening() { listener?.Close(); listener = null; Games.Clear(); }
        void Update()
        {
            if (beacon != null && nm.IsServer && Time.unscaledTime > nextBeacon) { nextBeacon = Time.unscaledTime + 1; var msg = Encoding.UTF8.GetBytes($"BKSH|{Version}|{port}|{nm.ConnectedClientsIds.Count}|{Prefs.Name.Replace("|", "")}"); try { beacon.Send(msg, msg.Length, new IPEndPoint(IPAddress.Broadcast, BeaconPort)); } catch (Exception) { } }
            if (listener == null) return; Games.RemoveAll(g => Time.unscaledTime - g.seen > 4);
            try { while (listener.Available > 0) { IPEndPoint from = null; var p = Encoding.UTF8.GetString(listener.Receive(ref from)).Split('|'); if (p.Length < 5 || p[0] != "BKSH" || p[1] != Version || !ushort.TryParse(p[2], out var pt) || !int.TryParse(p[3], out var n)) continue; var ip = from.Address.ToString(); var g = Games.Find(x => x.ip == ip && x.port == pt); if (g == null) Games.Add(g = new Found { ip = ip, port = pt }); g.name = p[4].Length > 24 ? p[4][..24] : p[4]; g.players = n; g.seen = Time.unscaledTime; } } catch (Exception) { }
        }
        void OnDestroy() { listener?.Close(); beacon?.Close(); }
        public static string LocalIp() { try { using var s = new Socket(AddressFamily.InterNetwork, SocketType.Dgram, 0); s.Connect("10.255.255.255", 1); return ((IPEndPoint)s.LocalEndPoint).Address.ToString(); } catch (Exception) { return "127.0.0.1"; } }
    }
}
