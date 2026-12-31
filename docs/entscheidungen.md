# Entscheidungen

Was so gebaut ist und warum. Neue Einträge oben in den passenden Abschnitt.

Woher die Begründung stammt:
- **Wunsch**: vom Auftraggeber so vorgegeben
- **Umsetzung**: beim Bauen entschieden, Grund ist in Code oder Abschlussbericht belegt
- **Offen**: Grund nicht belegt, bitte ergänzen

## Spielregeln

**Monster kann man abschütteln** (31.12.2026, Wunsch)
Vorher liefen sie einem nach dem ersten Kontakt dauernd hinterher. Jetzt jagen sie erst bei Sichtkontakt und kennen einen nur innerhalb eines Umkreises. Es ist gruseliger, wenn ein abgeschütteltes Monster später wieder auftaucht.
*Folge (Umsetzung):* Schritte hören nur noch Hound und Kabelmann. Die Bestie weiß nur noch im Finale, wo alle sind.

**Taschenlampe ist ein normales Item** (31.12.2026, Wunsch)
Sie muss ausgewählt werden, Linksklick schaltet sie. Alle Items werden gleich bedient, es gibt nur den rechten Arm. Die Tasten F und G sind entfallen.

**Wiederbeleben und Zurückholseelen** (31.12.2026, Wunsch)
In einem anderen Spiel hat gestört, dass man sich nicht vernünftig wiederbeleben konnte und am Ende nicht mehr zusammen spielte. Deshalb gibt es Aufhelfen, Seelen mit Rückholknopf und die Rückkehr aller nach einer geschafften Ebene. Zu einfach soll es nicht werden.
*Umsetzung:* Die Seele erscheint erst beim Verbluten, weil man vorher noch direkt helfen kann. Wer eine trägt, sieht den Weg zum Knopf, damit die Suche nicht nervt.

**Level 4 ist der Videodreh** (31.12.2026, Wunsch)
Zwischen Level 3 und 5 fehlte eine Ebene. Sie ist bewusst ironisch gemeint, mit schwarzen Ledercouches überall. Kameraleute sehen schlecht und sind leicht abzuschütteln. Der Kuss kostet Verstand, tötet aber nicht.
*Umsetzung:* Die Aufgabe mit den fünf Filmrollen und der Kuss für die Couch, wenn man allein ist.

**Level 3 und 5 mit Bossen aus der Lore** (31.12.2026, Wunsch: möglichst passend zur Lore)
Aufbau und Bestie stammen aus den Backrooms-Wikis. Der Kabelmann ist passend zu Level 3 erfunden.

**Proximity-Chat, Zuschauerraum und Geisterstimme** (30.12.2026, Wunsch)
Etwas Hall je nach Raum, aber nicht zu viel. Tote sehen zu und dürfen alle 30 Sekunden 5 Sekunden lang als kleiner Geist mit Namen sprechen.

**Die Echse bleibt** (31.12.2026, Wunsch)
Sie entstand vermutlich aus einem Hörfehler: Gemeint war eine „Exe“. Als Easter Egg soll sie drinbleiben.

**Schaden pro Treffer** (Offen)
Beim Wiederbeleben war von „1 bis 2 Schlägen“ die Rede. So eine Regel gab es nicht: Auf „Normal“ sind es drei bis vier Treffer, bei Motten zehn. Ob das so bleiben soll, steht unter [Offene Punkte](offene-punkte.md).

## Technik

**Jeder Rechner baut die Ebene selbst** (Umsetzung)
Übertragen werden nur Index und Seed. Dafür muss der Generator überall exakt dasselbe liefern.

**Ein Spieler ist Host, kein eigener Server** (Umsetzung)
Es ist ein Koop-Spiel ohne Wettkampf. Kurze Aussetzer dürfen die Bewegung der anderen nicht stören, deshalb gehört die Bewegung dem jeweiligen Spieler. Details in [NETWORKING.md](../NETWORKING.md).

**Licht: vorberechnetes Raster und echte Schatten in der Nähe** (Umsetzung)
`LightGrid` berechnet das Licht aller Lampen mit Wänden, auch die Monster lesen es. Es kennt aber nur Wände, daher bekommen die nächsten Lampen zusätzlich echte Schatten (`NearLamps`).
*Wunsch vom 31.12.2026:* Unbeleuchtete Orte sollen dunkler sein. Licht und Schatten sollen weich ineinander übergehen, vorher endeten sie blockartig wie in Minecraft. Deshalb rechnet das Raster mit Lampenflächen statt Punkten.

**Jede Hand ist ein eigenes Modell** (Umsetzung)
Die alte Hand sah verkrüppelt aus. Jetzt schließen sich die Finger im Modell um jeden Gegenstand, es wird nichts verformt und kann deshalb nicht einknicken.

**Szene und Prefabs kommen aus `GameBuilder`** (Offen)
Der Ablauf ist belegt, der ursprüngliche Grund nicht.

**Schriften kommen von Windows** (Offen, warum keine eigenen beiliegen)
Sie werden einmal je Start erzeugt und bleiben geladen. Vorher blieben nach einem Szenenwechsel manchmal Texte leer. Der einfache Textgenerator ist Absicht, der neuere hat Schrift manchmal verzerrt.
