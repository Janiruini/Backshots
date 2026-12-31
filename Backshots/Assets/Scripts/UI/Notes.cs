namespace Backrooms
{
    /// <summary>Texts of the pages lying around. All written for this game.</summary>
    public static class Notes
    {
        public static (string title, string body) Get(int i) => i switch
        {
            0 => (Loc.T("EINWEISUNG", "BRIEFING"), Loc.T(
                "Ihr seid sechs, der Weg führt nur tiefer. Sechs Ebenen, dann seid ihr draußen.\n\n1. Bleibt zusammen. Allein sinkt euer Verstand doppelt so schnell.\n2. Rennen hört man. Schleichen kaum.\n3. Zählt eure Leute. Wenn einer mehr da ist als vorher: weg.\n4. Mandelwasser hilft gegen das Flüstern.\n\nWer am Boden liegt, hat 50 Sekunden. Holt ihn hoch.",
                "There are six of you and the way only leads deeper. Six levels, then you are out.\n\n1. Stay together. Alone, your sanity drains twice as fast.\n2. Running is loud. Sneaking barely is.\n3. Count your people. If there is one more than before: leave.\n4. Almond water helps against the whispering.\n\nWhoever goes down has 50 seconds. Pick them up.")),
            1 => (Loc.T("TAG 2?", "DAY 2?"), Loc.T(
                "Der Teppich ist überall feucht. Das Summen hört nie auf.\n\nIch habe drei Kästen an den Wänden gefunden, in allen fehlt die Sicherung. Als Mia eine eingesetzt hat, wurde irgendwo eine Wand weich. Drei Kästen, dann ist sie dünn genug.",
                "The carpet is damp everywhere. The humming never stops.\n\nI found three boxes on the walls, each missing its fuse. When Mia put one in, a wall somewhere went soft. Three boxes and it should be thin enough.")),
            2 => (Loc.T("NICHT HINSEHEN REICHT NICHT", "LOOKING AWAY IS NOT ENOUGH"), Loc.T(
                "Im Dunkeln lächelt etwas.\n\nSchau es an, dann bleibt es stehen. Leuchte es NICHT an. Langsam rückwärts, bis du wieder unter einer Lampe stehst. Ins Licht kommt es nicht.",
                "Something smiles in the dark.\n\nLook at it and it stands still. Do NOT shine your light on it. Walk backwards, slowly, until you are under a lamp again. It does not come into the light.")),
            3 => (Loc.T("LANG UND SCHWARZ", "LONG AND BLACK"), Loc.T(
                "Es heult, wenn es dich sieht. Es ist langsamer als du, aber es wird nicht müde.\n\nUm Ecken laufen, nicht geradeaus. Lampe aus, hinter eine Wand, ducken. Es sucht eine Weile und geht dann weiter.",
                "It howls when it sees you. It is slower than you, but it does not get tired.\n\nTurn corners, never run straight. Light off, behind a wall, crouch. It searches for a while and then moves on.")),
            4 => (Loc.T("WARTUNGSPLAN EBENE 1", "MAINTENANCE, LEVEL 1"), Loc.T(
                "Aufzug nur mit Notstrom. Generator von Hand anwerfen.\n\nDer vierstellige Code steht verteilt an den Wänden. Die Striche über der Zahl sagen, an welcher Stelle sie kommt.\n\nNach der Eingabe braucht die Kabine knapp eine halbe Minute.",
                "The elevator needs emergency power. Start the generator by hand.\n\nThe four-digit code is spread across the walls. The tally marks above a number give its position.\n\nAfter entry the cabin needs just under half a minute.")),
            5 => (Loc.T("WENN DAS LICHT AUSGEHT", "WHEN THE LIGHTS GO OUT"), Loc.T(
                "Lauf zu den grünen Schildern. Dort brennt immer etwas.\n\nDie auf vier Beinen hören dich, lange bevor sie dich sehen. Halt ihnen die Lampe ins Gesicht, das gibt dir zwei Sekunden.",
                "Run to the green signs. Something always burns there.\n\nThe ones on four legs hear you long before they see you. Shine your light in their face, it buys you two seconds.")),
            6 => (Loc.T("WIR WAREN ZU VIERT", "THERE WERE FOUR OF US"), Loc.T(
                "Tom ging vor mir. Tom ging auch hinter mir.\n\nDer hinter mir hat nie geantwortet, wenn ich gefragt habe. Er hat nur nachgesprochen. Leuchtet eure Leute an. Der Echte beschwert sich.",
                "Tom walked in front of me. Tom also walked behind me.\n\nThe one behind me never answered questions. He only repeated things. Shine a light at your people. The real one complains.")),
            7 => (Loc.T("DRUCK", "PRESSURE"), Loc.T(
                "Die Tür am Ende ist hydraulisch verriegelt. Vier Ventile müssen zu.\n\nMit jedem Ventil sterben auch ein paar Dampfdüsen ab. Bei den übrigen: zählen. Drei Sekunden Dampf, drei Sekunden Ruhe.",
                "The door at the end is locked by hydraulics. Four valves have to be closed.\n\nEach valve also kills a few of the steam jets. For the rest: count. Three seconds of steam, three seconds of quiet.")),
            8 => (Loc.T("MOTTEN", "MOTHS"), Loc.T(
                "Sie wollen nur das Licht. Lampe aus und stehen bleiben.\n\nOder ein Knicklicht werfen und in die andere Richtung gehen.",
                "They only want the light. Turn it off and stand still.\n\nOr throw a glowstick and walk the other way.")),
            10 => (Loc.T("STÖRUNGSBUCH", "FAULT LOG"), Loc.T(
                "Drei Hauptschalter speisen die Spulen in den Hallen. Ohne alle drei bleiben die Hebel tot.\n\nNach dem Ziehen lädt die Spule gut eine Sekunde. Wer dann noch auf der Platte steht, steht danach nicht mehr.",
                "Three main switches feed the coils in the halls. Without all three, the levers stay dead.\n\nAfter you pull one, the coil charges for a good second. Whoever is still on the plate then will not be standing afterwards.")),
            11 => (Loc.T("KOLLEGE VON SCHICHT C", "COLLEAGUE FROM SHIFT C"), Loc.T(
                "Er wollte die Leitung nur kurz überbrücken. Mit den Händen.\n\nJetzt geht er noch immer seine Runde. Er sieht kaum etwas, aber er hört jeden Schritt. Schleichen hilft. Und er kommt immer, wenn jemand einen Hebel zieht.",
                "He only wanted to bridge the line for a moment. With his hands.\n\nHe still walks his round. He barely sees, but he hears every step. Sneaking helps. And he always comes when someone pulls a lever.")),
            12 => (Loc.T("DREIMAL", "THREE TIMES"), Loc.T(
                "Einmal unter die Spule hat nicht gereicht. Zweimal auch nicht. Danach war er nur schneller.\n\nStellt euch so an den Hebel, dass die Platte zwischen euch und ihm liegt. Dann wartet. Wartet länger, als ihr wollt.",
                "Once under the coil was not enough. Twice was not either. It only made him faster.\n\nStand at the lever so that the plate lies between you and him. Then wait. Wait longer than you want to.")),
            13 => (Loc.T("HAUSORDNUNG", "HOUSE RULES"), Loc.T(
                "Verehrte Gäste, der Heizungskeller hinter dem Ballsaal ist verschlossen. Die vier Schlüssel liegen in Zimmern, in denen noch Licht brennt.\n\nBitte entzünden Sie keine Kamine. Der Hausherr verträgt kein Feuer.",
                "Dear guests, the boiler room behind the ballroom is locked. The four keys are in rooms where a light still burns.\n\nPlease do not light the fireplaces. The owner cannot stand fire.")),
            14 => (Loc.T("DER HAUSHERR", "THE OWNER"), Loc.T(
                "Er sucht nicht. Er weiß es einfach. Ihr könnt euch nicht verstecken, nur Zeit gewinnen.\n\nEin Kamin brennt eine Dreiviertelminute. Er steht dann am Rand des Lichts und schaut, bis es ihm zu lange dauert.",
                "He does not search. He simply knows. You cannot hide, only win time.\n\nA fireplace burns for three quarters of a minute. He then stands at the edge of the light and watches until he grows tired of it.")),
            15 => (Loc.T("CHECK-OUT", "CHECK-OUT"), Loc.T(
                "Drei Kessel, dann springt die letzte Tür auf. Es wird warm, und das macht ihn rasend.\n\nHeizt die Kessel nicht nacheinander an, wenn ihr mehrere seid. Und wenn die Tür offen ist, dreht sich keiner mehr um.",
                "Three boilers, then the last door springs open. It gets warm, and that drives him mad.\n\nDo not stoke the boilers one by one if there are several of you. And once the door is open, nobody turns around.")),
            16 => (Loc.T("DREHPLAN", "CALL SHEET"), Loc.T(
                "Heute: alles. Morgen: alles noch mal.\n\nDas Team filmt jeden, der ins Bild läuft. Nach fünf Sekunden ist die Szene im Kasten, und dann wird geküsst. Wen, entscheidet die Regie.\n\nFünf Filmrollen liegen auf den kleinen Tischen. Ohne Material kein Film, ohne Film geht der Notausgang auf.",
                "Today: everything. Tomorrow: everything again.\n\nThe crew films whoever walks into the picture. After five seconds the scene is in the can, and then there is kissing. The director decides who.\n\nFive film reels lie on the small tables. No footage, no film. No film, and the emergency exit opens.")),
            17 => (Loc.T("AN DIE NÄCHSTEN", "TO WHOEVER COMES NEXT"), Loc.T(
                "Die Kameraleute sehen kaum acht Meter weit, und nur dahin, wo ihre Lampe leuchtet. Geht aus dem Licht, um eine Ecke, hinter eine Couch, dann haben sie euch nach einer Sekunde vergessen.\n\nSie tun euch nichts. Aber ich habe heute dreimal Kevin geküsst und weiß nicht mehr, wie ich heiße.\n\nWarum sind hier so viele Couches?",
                "The camera people barely see eight metres, and only where their lamp points. Step out of the light, around a corner, behind a couch, and they forget you after a second.\n\nThey do not hurt you. But I kissed Kevin three times today and no longer remember my own name.\n\nWhy are there so many couches in here?")),
            _ => (Loc.T("LETZTE SEITE", "LAST PAGE"), Loc.T(
                "Ich kann die Tür hören. Dahinter ist es still, richtig still, kein Summen.\n\nWenn du das liest und noch rennen kannst: renn.",
                "I can hear the door. Behind it, it is quiet. Truly quiet, no humming.\n\nIf you are reading this and can still run: run."))
        };
    }
}
