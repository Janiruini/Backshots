# Offene Punkte

Erledigtes löschen. Wird daraus eine Regel oder Begründung, gehört sie nach [entscheidungen.md](entscheidungen.md).

## Zu entscheiden

- [ ] Soll man auf „Normal“ schon nach zwei Treffern am Boden liegen? Derzeit sind es drei bis vier, bei Motten zehn.
- [ ] Ist der Hound zu hart? Nur durch Wegrennen entkam ein Testbot in etwa 1 von 10 Fällen, bei Howler, Bestie und Kabelmann in etwa der Hälfte.
- [ ] Online-Codes brauchen Unity Cloud mit Relay. Einrichten, oder reicht das lokale Netzwerk mit VPN?

## Muss ein Mensch ausprobieren

Bots haben alles ohne Ton gespielt. Nicht beurteilt sind:

- [ ] Klang der neuen Geräusche: Level 3, Level 5 und Level 4 (Schmatzer, Kamerasurren, Hintergrund)
- [ ] Hall und Geisterstimme mit echtem Mikrofon
- [ ] Schwierigkeit der Bosse
- [ ] Hound mit Schleichen und Anleuchten abschütteln
- [ ] Als Tote per Klick oder A / D zwischen Spielern wechseln
- [ ] Release-Build mit mehreren echten Mitspielern

## Technik

- [ ] `ArtSource/monsters` (`run.sh`, `mlib.py`, `preview.py`, `fix_howler.py`) benutzt einen temporären Ordner, den es nicht mehr gibt. Die Monster lassen sich damit vermutlich nicht neu erzeugen (nicht ausprobiert). Die fertigen Modelle im Spiel sind nicht betroffen. Bei `ArtSource/hazmat` hilft die Umgebungsvariable `HZ_WORK`.
- [ ] In Level 5 lagen auf 54 Zufallskarten zwei Knicklichter unerreichbar. Man braucht sie nicht zum Gewinnen.

## Ideen

Noch leer.

## Playtest-Notizen

Neueste zuerst. Vorlage:

> **Datum, Version, Anzahl Spieler, Schwierigkeit**
> - Was war gut?
> - Was hat genervt?
> - Was war unklar?
> - Fehler (Ebene, was gerade passierte)

Noch keine Einträge.
