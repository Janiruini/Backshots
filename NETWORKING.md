# Networking

| | |
|---|---|
| Unity | 6000.7.1f1 |
| Netcode for GameObjects | 3.2.1 |
| Multiplayer Services | 2.6.0 (Sessions + Relay, only used for online codes) |
| Topology | Listen server: one player hosts |
| Players | 1 to 6, checked in `GameSession.Approve` together with the game version |
| Requirement | Co-op, no competitive integrity needed; short stalls must not affect other players' movement |

## Who owns what

| State | Authority | Where |
|---|---|---|
| Player movement, look, flashlight, sanity | Owning client | `PlayerController`, owner `NetworkTransform` |
| Health, downed/dead/escaped, inventory | Server | `PlayerAvatar` |
| Doors, fuses, valves, crates, code, blackouts | Server, one bit per object | `GameDirector.Used`, `StepVar` |
| Reviving | The helper's owner says whom they hold `E` on (`Reviving`); the server counts helpers in range and advances `ReviveProg` | `PlayerAvatar.Lying` |
| Souls and the bring-back button | Server: one soul per dead player, `SoulsIn` counts those in the button. Who returns is drawn at random from the dead, so the item carries no owner | `GameDirector.SoulFor`, `BringBack` |
| Monsters | Server (NavMesh), clients see a `NetworkTransform` | `MonsterAI` |
| Level geometry | Nobody: every machine builds it from `(level, seed)` | `LevelGenerator` |
| Steam jets | Computed from the shared server clock | `Interactable.JetActive` |
| Voice | Unreliable packets, 16 kHz ADPCM, about 65 kbit/s per talking player. The receiver decides from the replicated life states whether it plays near, in the spectator room, as a ghost, or not at all | `VoiceChat` |
| Ghost messages (5 s, then a pause until 30 s after the start) | Server grants them: `GhostRpc` sets target, end and next start | `PlayerAvatar` |
| Whom a spectator watches | Owning client | `PlayerAvatar.Watch` |

Interactions are requests (`InteractRpc`). The server checks distance, life state and inventory before it changes anything.

The Entities netcode package comes in as a dependency. Its automatic bootstrap is turned off in `Assets/NetcodeConfig.asset`, because this game does not use it.

## Ports

UDP 7777 for the game, UDP 47791 for finding games on the local network.
