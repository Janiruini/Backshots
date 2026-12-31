# Game Design

Was das Spiel erreichen soll und mit welchen Werten. Ebenen, Aufgaben und Steuerung stehen in der [README](../README.md), Gründe in [entscheidungen.md](entscheidungen.md).

Stand der Zahlen: 31.12.2026, Netzwerkversion 6. Im Zweifel gilt der Code.

## Leitlinien

- **Gruselig, aber fair.** Monster müssen nicht leicht abzuschütteln sein, aber es muss gehen. Der Grusel kommt daher, dass sie einem später wieder begegnen.
- **Zusammen spielen.** Wer stirbt, soll nicht lange nur zuschauen. Trotzdem darf es nicht zu einfach werden.
- **Passend zur Lore.** Ebenen und Bosse orientieren sich an den Backrooms-Wikis. Ausnahme mit Ansage: Level 4 ist ein Witz.
- **Raue Optik.** Die Oberfläche darf cool aussehen, aber nicht nach Hightech.

## Monster

Jedes Monster hat eine Regel, die man erkennen und ausnutzen kann.

| Monster | Regel | Gegenmittel | Schaden | Jagd (m/s) |
|---|---|---|---|---|
| Howler | jagt nach Sicht | Sichtlinie brechen, wegkommen | 42 | 4,75 |
| Smiler | lebt im Dunkeln | anschauen hält ihn an, Anleuchten macht ihn wütend, Licht vertreibt ihn | 33 | 2,3 (wütend 5,4) |
| Hound | jagt nach Gehör und Sicht | schleichen, anleuchten (bleibt 1,9 s stehen) | 27 | 5,25 |
| Skin-Stealer | sieht aus wie ein Mitspieler | zusammenbleiben, nicht zu nah herankommen lassen | 38 | 4,9 |
| Motte | fliegt auf brennende Taschenlampen | Lampe aus, Knicklicht werfen | 11 | 4,1 |
| Kabelmann (Boss) | jagt nach Gehör, sieht kaum | schleichen, unter die Spule locken | 36 | 4,55, je Treffer +0,22 |
| Bestie (Boss) | streift umher, springt durch den Raum | Kaminfeuer | 45 | 4,7, im Finale +0,35 |
| Kameramann | filmt nur, verletzt nie | gut eine Sekunde aus dem Bild gehen | - | geht 2,45 |

Zum Vergleich der Mensch: gehen 3,05, rennen 5,35, schleichen 1,45. Die Echse: gehen 3,3, rennen 6,2.

**Verfolgung** (`MonsterAI.Patrol.cs`): Ein Monster läuft Runden, bis es jemanden bemerkt. Danach kennt es seine Beute in einem Umkreis von 12 bis 14 m auch ohne Sicht. Außer Sicht schrumpft der Umkreis nach der ersten Sekunde bis zur sechsten auf die Hälfte, Schleichen verkleinert ihn weiter. Wer draußen ist oder 9 Sekunden nicht gesehen wurde, ist entkommen. Jeder dritte Weg einer Runde führt in die Nähe der Spieler, aber nie direkt zu ihnen.

## Spieler

- 100 Leben, 100 Verstand. Bei 0 Verstand stirbt man nicht sofort, sondern verliert alle 2 Sekunden Leben.
- Verstand sinkt immer langsam, im Dunkeln und in Monsternähe schneller, mit Mitspielern in der Nähe langsamer.
- Inventar: 8 Plätze, davon 4 für die Hand. Die Taschenlampe ist ein normales Item und leuchtet nur in der Hand. Auf jeder Ebene hat jeder wieder eine.
- **Echse:** schneller und leiser, dafür 20 % mehr Schaden und früher außer Atem.

## Sterben und zurückkommen

| Schritt | Wert |
|---|---|
| Am Boden bis zum Verbluten | 50 s, pausiert bei Hilfe |
| Aufhelfen allein / ab zwei Helfern | 10 s / 7 s, danach 45 Leben |
| Zurück über Seele und Rückholknopf | 60 Leben, 2,5 s unverwundbar |
| Ebene geschafft | alle sind wieder dabei |
| Alle am Boden oder tot | Ebene beginnt neu |

Eine Seele erscheint erst, wenn jemand wirklich tot ist. Wem sie gehört, sieht man nicht, bei mehreren Toten entscheidet der Zufall.

## Schwierigkeit

| | Leicht | Normal | Schwer | Albtraum |
|---|---|---|---|---|
| Schaden | × 0,6 | × 1 | × 1,35 | × 1,8 |
| Verstandverlust | × 0,45 | × 1 | × 1,4 | × 1,9 |
| Zeit bis zum nächsten Monster | × 1,5 | × 1 | × 0,75 | × 0,55 |
| Tempo der Jagd | × 0,88 | × 1 | × 1,05 | × 1,1 |
| Umkreis der Verfolgung | × 0,8 | × 1 | × 1,1 | × 1,2 |

## Level 4: The Video Shoot

- Drei Kameraleute, je einer mehr ab vier Spielern und ab „Schwer“. Sichtweite 7,5 m, Bildwinkel 62 Grad. Schleichen und Dunkelheit verkürzen die Sichtweite.
- Wer insgesamt 5 Sekunden im Bild ist, steht plötzlich vor einem zufälligen Mitspieler und küsst ihn. Das kostet den Küssenden 30 Verstand. Außerhalb des Bildes sinkt der Balken wieder.
- Danach wird man 9 Sekunden nicht gefilmt. Steht sonst niemand, trifft es eine Ledercouch.
- Es gibt keine Ankündigung, was passiert. Das ist Absicht.
