# Backshots

Koop-Horror in den Backrooms für 1 bis 6 Leute. Unity 6000.7.1f1, URP (Forward+), Netcode for GameObjects, UI Toolkit. Das Unity-Projekt liegt in `Backshots/`.

Weiterlesen, wenn es zur Aufgabe passt:
- [README.md](README.md): Ebenen, Steuerung, Regeln aus Spielersicht
- [NETWORKING.md](NETWORKING.md): wer welchen Zustand besitzt, Ports
- [docs/game-design.md](docs/game-design.md): Absichten, Monsterregeln, Balancing-Werte
- [docs/entscheidungen.md](docs/entscheidungen.md): was warum so ist. Vor größeren Umbauten lesen
- [docs/offene-punkte.md](docs/offene-punkte.md): Ungetestetes, offene Fragen, Playtest-Notizen

## Aufbau

`Backshots/Assets/Scripts/`:

| Ordner | Inhalt |
|---|---|
| `Core` | Items und Inventar, Einstellungen (`Prefs`), Übersetzung (`Loc`), `GameAssets` |
| `Level` | `LevelGenerator*` erzeugt `LevelData` (reine Daten), `LevelInstance` baut daraus die Welt, `LightGrid`/`NearLamps` machen das Licht, `Interactable*` alles Benutzbare |
| `Net` | `GameDirector*` (Spielablauf auf dem Server), `GameSession` (Hosten, Beitreten), `VoiceChat`, `DroppedItem` |
| `Monsters` | `MonsterAI` und Teile: `Patrol` (Umherlaufen, Abschütteln), `Bosses`, `Studio` |
| `Player` | `PlayerAvatar` (replizierter Zustand), `PlayerController` (nur Besitzer: Eingabe, Kamera, Verstand), `BodyRig` (Animation), `Grips` |
| `UI` | `GameUI*` baut die Oberfläche im Code, Aussehen in `Assets/UI/Game.uss` |
| `Dev` | `AutoTest`: Bots per Startparameter, nur in Editor und Testbuild |

`ArtSource/` enthält die Skripte, aus denen Modelle, Texturen und Sounds entstehen (Blender 5.3).

**Ebenen-Index ist nicht die Levelnummer:** 0 = Lobby-Raum, 1 = Level 0, 2 = Level 1, 3 = Level 2, 4 = Level 3 (Electrical Station), 5 = Level 4 (Video Shoot), 6 = Level 5 (Terror Hotel). Startparameter und Code benutzen immer den Index.

## Bauen und testen

In Git Bash, aus dem Projektordner:

```bash
bash ArtSource/build.sh dev        # Testbuild nach Builds/Dev, "release" nach Builds/Windows
bash ArtSource/mp.sh NAME 2 90 5   # Host + 2 Bots, 90 s, Index 5; Logs und Bilder in Captures/NAME
```

- `build.sh` benutzt einen offenen Unity-Editor, sonst den Batch-Modus.
- `source ArtSource/ed.sh` steuert den offenen Editor: `comp` (kompilieren, Fehler zeigen), `play`, `stop`, `code '<C#>'`, `shot NAME`, `errs`.
- Weitere Parameter für den Testbuild stehen oben in `Dev/AutoTest.cs` und in den Kommentaren dort: `-god`, `-nav N` (prüft N Zufallskarten je Ebene auf Erreichbarkeit), `-navfrom INDEX`, `-down T`, `-wipe T`, `-kill T`, `-talk`, `-altar`, `-film`.
- Es gibt keine Unit-Tests. Geprüft wird mit Bots: keine `Exception` in den Logs, und der Wert `LEVEL … hash=` muss auf allen Rechnern gleich sein.

**Playtests immer ohne Ton.** `play` und Bot-Starts schalten selbst stumm (`vol=0` in den `[TEST]`-Zeilen). Der Release-Build kennt die Bot-Parameter nicht: nur mit `-mute` starten und selbst beenden.

## Regeln

- **Level müssen deterministisch sein.** Jeder Rechner baut sie selbst aus `(index, seed)`. In `LevelGenerator*` nur dessen eigene Zufallsfunktionen benutzen, nie `UnityEngine.Random`.
- **Der Server entscheidet.** Clients schicken Anfragen (`InteractRpc`), der Server prüft Abstand, Lebenszustand und Inventar. Bewegung, Blick und Verstand gehören dem Besitzer.
- **`GameSession.Version` erhöhen**, sobald sich etwas ändert, das alle gleich haben müssen: Levelgenerator, Enums, `NetworkVariable`s, RPCs, Inventar. Sonst können unpassende Versionen einander beitreten.
- **Generiertes nicht von Hand ändern:** `Assets/Generated`, `Scenes/Game.unity` und `Resources/GameAssets.asset` kommen aus `Assets/Editor/GameBuilder.cs`. Nach neuen Props, Materialien oder Monstern Menü „Backshots/1. Build all assets and the scene“ (`GameBuilder.BuildAll`).
- **Enums nur hinten erweitern.** `ItemType`, `Kind`, `MonsterKind` und `State` werden als Zahl übertragen. `Kind` 0-4 entspricht `ItemType` - 1, `monsterPrefabs` ist nach `MonsterKind` sortiert.
- **Alle Spieltexte zweisprachig:** `Loc.T("deutsch", "english")`.
- Code und Kommentare sind englisch und sehr kompakt geschrieben, Doku ist deutsch.

## Stolperfallen

- Eine neue Ebene oder ein neues Monster betrifft viele Stellen mit `switch` über Index oder Art. Nach `Level ==`, `data.index` und `MonsterKind.` suchen, dazu `LastLevel`, `Need` und `LevelNumber`.
- Höchstens 256 benutzbare Objekte je Ebene (`Bits256`).
- `root.style.unityTextGenerator = Standard` in `GameUI` behalten, sonst ist die Schrift bei manchen Starts verzerrt.
- `GameBuilder.Icons()` überschreibt alle Item-Bilder. Für eines `Icons(ItemType.X)` aufrufen.
- Python ist nicht im PATH. Das von Blender benutzen: `C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe`.
- Viele Skripte in `ArtSource/` haben feste absolute Pfade. `monsters/run.sh`, `mlib.py`, `preview.py` und `fix_howler.py` speichern oder lesen `.blend`-Dateien in einem temporären Ordner, den es nicht mehr gibt: Pfad vor dem Benutzen anpassen. `hazmat/` nimmt den Ordner aus der Umgebungsvariable `HZ_WORK`.
- Oft arbeiten mehrere Chats im selben Ordner. Vor dem Bauen oder Zusammenführen prüfen, ob gerade ein anderer schreibt, und fremde, nicht committete Änderungen nie verwerfen.
- `Builds/` und `Captures/` sind nicht in Git. Zum Weitergeben braucht man den ganzen Ordner `Builds/Windows`, ohne `*_BackUpThisFolder_ButDontShipItWithYourGame`.

## Doku pflegen

Ändert sich eine Regel, ein Wert oder eine Absicht, die passende Datei in `docs/` im selben Zug anpassen. Begründungen nur eintragen, wenn sie belegt sind, sonst als offen markieren. Keine persönlichen Daten: Das Repository war beim letzten Hochladen öffentlich.
