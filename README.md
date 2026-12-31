# Backshots

Koop-Horror in den Backrooms für 1 bis 6 Leute. Unity 6000.7.1f1, URP, Netcode for GameObjects.

Sechs Ebenen, danach seid ihr draußen:

| Ebene | Aufgabe | Was dort lebt |
|---|---|---|
| 0, The Lobby | Sicherungen suchen, drei Kästen reparieren, durch die dünne Wand gehen | Howler, Smiler |
| 1, Habitable Zone | Generator starten, vier Zahlen finden, Code am Aufzug eingeben, durchhalten | Hounds, Skin-Stealer, Smiler bei Stromausfall |
| 2, Pipe Dreams | Vier Ventile schließen, Dampf ausweichen, zum Ausgang rennen | Hounds, Smiler, Skin-Stealer, Motten |
| 3, Electrical Station | Drei Hauptschalter umlegen, dann den Boss dreimal unter eine Spule locken und den Hebel ziehen | **Der Kabelmann** (jagt nach Gehör), Smiler, Hounds, Motten |
| 4, The Video Shoot | Fünf Filmrollen von den Tischen klauen, dann zum Notausgang | **Kameraleute**. Sie tun niemandem weh, aber wer fünf Sekunden im Bild ist, wird vor einen anderen Spieler geschnitten und küsst ihn (kostet 30 Verstand). Allein trifft es die nächste Ledercouch |
| 5, Terror Hotel | Vier Zimmerschlüssel finden, drei Kessel anheizen, raus | **Die Bestie** (streift durch die Gänge, meidet Kaminfeuer), Smiler |

Die Ebenen werden bei jedem Durchgang neu gewürfelt.

## Spielen

1. `Builds/Windows/Backshots.exe` starten (oder das Projekt `Backshots/` in Unity öffnen, Szene `Assets/Scenes/Game.unity`, Play).
2. Einer klickt **Spiel hosten**, die anderen **Beitreten**.
   - Im selben Netzwerk taucht das Spiel automatisch auf.
   - Sonst per IP. Der Host sieht seine Adresse in der Lobby. Port: UDP 7777. Über das Internet braucht der Host eine Portfreigabe, oder alle nutzen ein VPN wie Tailscale oder Radmin.
   - Online-Codes erscheinen, sobald das Projekt mit Unity Cloud verknüpft und Relay aktiviert ist (Edit > Project Settings > Services).
3. Der Host stellt mit **K** die Schwierigkeit ein und öffnet die Tür. Allein spielen geht genauso.

Windows fragt beim ersten Hosten nach der Firewall: für private Netzwerke erlauben.

Im Hauptmenü oder in der Lobby (Taste L) wählt jeder seine Figur. Die **Echse** ist schneller und leiser und passt sich der Farbe des Spielers an, hält aber weniger aus und ist früher außer Atem.

## Wiederbeleben

- Wer keine Leben mehr hat, liegt am Boden und verblutet nach 50 Sekunden. Mit **E** (halten) hilft man ihm auf: allein in 10 Sekunden, zu zweit oder mehr in 7. Solange jemand hilft, pausiert das Verbluten.
- Wer verblutet, ist tot. Für jeden Toten erscheint irgendwo auf der Ebene eine **Zurückholseele**. Sie leuchtet und flüstert, verrät aber nicht, wem sie gehört.
- Auf jeder Ebene hängt an einer Wand ein **Rückholknopf**. Seele einlegen, Knopf drücken, und ein toter Spieler steht wieder daneben. Wer eine Seele trägt, sieht, wo der Knopf ist.
- Ist eine Ebene geschafft, sind auf der nächsten alle wieder dabei. Sind alle gleichzeitig am Boden oder tot, beginnt die Ebene von vorn.

## Monster

Monster laufen Runden durch die Gänge und jagen erst, wenn sie jemanden sehen (Hounds und der Kabelmann auch, wenn sie jemanden hören). Danach kennen sie euren Aufenthaltsort in einem Umkreis von 12 bis 14 Metern auch ohne Sichtkontakt. Außer Sicht schrumpft dieser Umkreis in sechs Sekunden auf die Hälfte. Wer hinauskommt, ist sie los, bis zur nächsten Begegnung. Schleichen hilft, und Hounds bleiben im Strahl der Taschenlampe kurz stehen.

## Steuerung

| Taste | Aktion |
|---|---|
| WASD, Shift, Strg/C, Leertaste | Laufen, Rennen, Schleichen, Springen |
| E | Benutzen (bei Geräten halten) |
| 1-4 oder Mausrad | Gegenstand in die Hand nehmen (auch die Taschenlampe) |
| Linksklick | Gegenstand in der Hand benutzen, Taschenlampe an und aus |
| Q | Gegenstand in der Hand fallen lassen |
| Tab | Inventar: anklicken und Q, oder aus dem Fenster ziehen, lässt fallen; auf ein Feld ziehen tauscht |
| Mausrad-Klick | Stelle für alle markieren |
| V, T | Sprechen (Monster hören mit), Text-Chat |
| Im Zuschauerraum: Klick oder A / D | Zu einem anderen Spieler springen |
| Im Zuschauerraum: B | 5 Sekunden als Geist mit dem beobachteten Spieler sprechen, alle 30 Sekunden |
| 5-8 | Winken, Zeigen, Tanzen, Hinsetzen |
| L (Lobby), R | Mensch oder Echse, Kamera der Echse wechseln |
| Esc | Pause und Einstellungen |

## Stimmen

- Wer lebt, wird leiser, je weiter er weg ist (bis 28 m), und klingt hinter Wänden dumpf. Der Hall hängt vom Raum ab: wenig auf Teppich, mehr in Betonhallen und Rohrtunneln.
- Wer tot oder schon draußen ist, sitzt im Zuschauerraum und redet dort mit **V** nur mit den anderen, die auch dort sind.
- Tote können dem beobachteten Spieler als Geist etwas sagen. Er hört eine Geisterstimme und sieht einen kleinen Geist mit Namen.

## Entwicklung

- Menü **Backshots** in Unity: 1. Assets und Szene bauen, 2. Icons, 3. Testbuild, 4. Release-Build. Schritt 1 erzeugt `Assets/Generated` und die Szene neu; Änderungen gehören in `Assets/Editor/GameBuilder.cs`.
- `ArtSource/` enthält die Skripte, aus denen Modelle, Texturen und Sounds entstanden sind (Blender und Python).
- Die Hände: `ArtSource/hands/hands.py` in Blender, danach in Unity `GameBuilder.BuildHands()`. Wie ein Gegenstand in der Hand liegt, steht in `Assets/Scripts/Player/Grips.cs`.
- Netzwerk: siehe [NETWORKING.md](NETWORKING.md). Quellen: siehe [CREDITS.md](CREDITS.md).
