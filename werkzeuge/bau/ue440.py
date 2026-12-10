import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 06-P11 (U18+, Woche 12 Phase 6). 45 x 40 Yards = 41 x 37 m (gerundet 40 x 35 m), drei Zonen quer, keine Tore.
# Ausrichtung wie im PDF: Das Team in Ballbesitz baut unten auf, das verteidigende Team steht im 1-4-1 mit dem Neuner unten.
# Feld x 18-82, y 4-51 (in der Breite leicht gestreckt wie bei ue300.py, damit 17 Figuren Platz haben). Die Platzlinien der
# Skizze (Mittelkreis, Strafraumbogen) gehören zur Vorlage des Originals und sind nicht gezeichnet, nur Feld und Zonenlinien.
# ELF GEGEN SECHS: 17 Figuren plus Trainer, darum `massstab: "gross"` (wie ue435.py; 3D-Abstand |dx| >= 5,9 oder |dy| >= 11,2).
# PDF pink / Video orange (verteidigt im 1-4-1, um dieses Team geht es) -> Team Neon, Nummern wie im PDF: 9 (Neuner, erste
# Zone), 7, 8, 10, 11 (Viererkette im Mittelfeld), 6 (Sechser dahinter). Neon schaut nach unten: die 7 steht auf der Tafel
# links, die 11 rechts. PDF navy / Video blau (Ballbesitz) -> Team Rot, gleiche Rollen plus zehn: 6 -> 16, 7 -> 17, 8 -> 18,
# 9 -> 19, 10 -> 20, 11 -> 21. Fünf Springer (PDF gelb, Video rot) als neutrale Figuren „F“.
# Positionen nach dem Video (Kette auf einer Linie; im PDF stehen 8 und 10 höher), für den 3D-Abstand leicht versetzt.
# Ein Trainer statt zwei, unten an der Seitenlinie.
# Grundform nach PDF, Ton und Video (0:19-0:44): Rot spielt hinten quer, der Neuner lenkt auf eine Seite und stellt den
# Rückpass zu, die Kette schiebt und rückt vor, Ballgewinn im Mittelfeld, dann wechseln die Rollen (Neon fächert auf, Rot
# ordnet sich im 1-4-1). Im PDF fängt der Zehner einen Diagonalpass ab, im Video erobert der Zehner den Ball rechts; hier
# erobert der Achter den Ball auf der Seite, auf die der Neuner gelenkt hat (gleiche Idee, ein durchgehender Ablauf).
# Fassung 1 = PDF Key Coaching Point 1 (Rückpass zustellen, Mittelfeld rückt vor, Ballgewinn weit vorn; hier am roten
# Linksaußen an der Linie). Fassung 2 = PDF Key Coaching Point 2 (gemeinsam pressen, Feld abschneiden). Im PDF und Video
# verteidigt dort schon das andere Team; hier bleibt Neon das verteidigende Team, damit man derselben Kette zusieht.
# Annahmen: Die Zonen sind Orientierung für das 1-4-1 (im Original keine Zonenregel genannt); geht der Ball ins Aus, spielt
# der Trainer einen neuen ein. Keine Wertung im Original: Ziel statt Punkte.
# Sichtkegel: keiner. Text und Ton nur „recognise“ (Zeitpunkt zum Pressen erkennen). Im Video (0:32-0:39) ist ein Kegel beim
# Sechser hinter der Kette eingezeichnet („Communication“): Er beobachtet und dirigiert, spielt aber keinen Ball, nach der
# Sichtkegel-Regel (nie bei beobachtenden Verteidigern) also kein Kegel. Sein Dirigieren steht im Text.
# Zweikampf: abnehmen() in der Grundform (Achter gegen den roten Zehner), in Fassung 1 (Mann außen gegen den roten
# Linksaußen) und in Fassung 2 (Zehner gegen den roten Achter).
# Keine Dublette: UE-333 (fünf Zonen, Minitore), UE-204 und UE-203 (Minitore) und UE-435 (elf gegen vier in zwölf Zonen)
# haben eine andere Organisation.
FX0, FX1, FY0, FY1 = 18, 82, 4, 51
Z1, Z2 = 18, 37  # Zonenlinien
T = P("T", "c", 62, 55.3, "T")  # unten an der Seitenlinie
ERSATZ = [B("s1", 65.5, 55.8), B("s2", 68, 55.8)]
POS = {"f1": (27, 9), "n6": (46, 7.5), "r19": (53, 13), "f2": (73, 9),
       "r21": (22, 20.5), "r17": (78, 20.5),
       "n7": (28.5, 27), "n8": (41, 25.5), "n10": (59.5, 25.5), "n11": (71.5, 27), "f3": (50, 30),
       "r20": (35, 34.5), "r18": (65.5, 34.5),
       "n9": (43, 42), "r16": (50, 47.5), "f4": (24, 48), "f5": (76, 48)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, {"n": "a", "r": "b", "f": "t"}[i[0]], x, y, "F" if i[0] == "f" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None, **k):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = (k.get(i_or_x) or POS[i_or_x]) if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kette(who, punkte, delay=None):
    return [mv(who, punkte[0], delay=delay)] + [mv(who, p, after=True) for p in punkte[1:]]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(FX0, Z1, FX1, Z1), line(FX0, Z2, FX1, Z2)]
DIMS = dims(FX0, FX1, FY0, FY1, "40 m", "35 m", rx=90)

u = {"title": "Neuner lenkt, Kette greift zu", "code": "UE-440", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 17, "players_max": 17,
 "field_size": "40 x 35 m",
 "description": "Elf gegen sechs im Ballbesitz, ohne Tore. Ein Team hält mit fünf Springern den Ball, das andere verteidigt kompakt im 1-4-1. Der Neuner lenkt das Spiel auf eine Seite, die Viererkette im Mittelfeld schiebt rüber und greift gemeinsam zu, dahinter sichert der Sechser. Wer den Ball erobert, hält ihn sofort selbst mit den Springern, und das andere Team muss sich ordnen.",
 "organisation": ["Aufbauen: Ein Feld von 40 mal 35 Metern, mit zwei Linien quer in drei Zonen geteilt. Tore gibt es keine.",
  "Verteilen: Team Neon und Team Rot mit je sechs Spielern, dazu fünf Springer, die immer mit dem Team in Ballbesitz spielen. Das verteidigende Team steht im 1-4-1, der Neuner in der ersten Zone, die Viererkette in der Mitte, der Sechser dahinter. Der Trainer steht mit Bällen am Rand.",
  "Ablauf: Das Team in Ballbesitz lässt den Ball mit den Springern laufen, elf gegen sechs. Der Neuner des verteidigenden Teams lenkt das Spiel auf eine Seite und stellt den Rückpass zu. Dann schiebt die Kette rüber, rückt vor und greift gemeinsam zu.",
  "Wertung und Wechsel: Punkte gibt es keine. Wer den Ball erobert, macht das Feld breit und hält ihn mit den Springern. Das andere Team ordnet sich sofort im 1-4-1. Geht der Ball ins Aus, spielt der Trainer einen neuen ein."],
 "organisation_show": ORG,
 "coaching_points": ["Als Neuner im Bogen anlaufen, eine Seite zumachen", "Abstände in der Kette klein halten", "Erst lenken, dann alle zusammen drauf", "Ball erobert? Sofort breit machen"],
 "materials": ["Hütchen für Feld und Zonen", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Neuner lenkt, Kette greift zu. Elf gegen sechs im Ballbesitz, ohne Tore. Team Rot hält mit fünf Springern den Ball, Team Neon verteidigt im Eins-Vier-Eins. Erobert Neon den Ball, wechseln sofort die Rollen.",
 "board": {"massstab": "gross", "lines": LINES, "goals": [], "cones": [], "players": sp(), "balls": [B("b1", *fu("f5"))] + ERSATZ, "dims": DIMS,
  "steps": [
   S("Elf gegen sechs, Neon im Eins-Vier-Eins", "Team Rot hält mit den fünf Springern den Ball, elf gegen sechs. Neon steht im Eins-Vier-Eins. Vorn der Neuner, dahinter die Viererkette, ganz hinten der Sechser. Rot spielt hinten quer, vom Springer über den roten Sechser auf die andere Seite. Die Kette schiebt mit.",
     ps("b1", fu("r16"), delay=9.8), mv("n9", [46, 44.5], delay=10.2), ps("b1", fu("f4"), delay=12.0),
     mv("n7", [26.5, 28], delay=13.6), mv("n8", [38.5, 27], delay=13.6), mv("n10", [56.5, 26.5], delay=13.6), mv("n11", [68, 27.5], delay=13.6),
     mv("n6", [43.5, 8], delay=13.9)),
   S("Neuner läuft im Bogen an, Rückpass zu", "Jetzt läuft der Neuner an, im Bogen von innen. Damit ist der Rückpass auf den roten Sechser zu, und der Ball bleibt auf dieser Seite. Das ist das Zeichen für die Kette. Alle vier schieben rüber und rücken vor.",
     *kette("n9", [[41.5, 47.5], [34, 47.5]], delay=0.6),
     mv("n7", [26, 32], delay=9.6), mv("n8", [37.5, 30], delay=9.6), mv("n10", [55, 28.5], delay=9.6), mv("n11", [66, 29.5], delay=9.6),
     mv("n6", [42, 9], delay=9.9)),
   S("Pass ins Zentrum, die Kette greift zu", "Dem Springer bleibt nur der Pass nach vorn auf den roten Zehner. Darauf hat Neon gewartet. Der Mann außen und der Neuner machen zu, und der Achter geht drauf. Er nimmt dem roten Zehner den Ball ab.",
     ps("b1", fu("r20"), delay=1.6), mv("n7", [31, 33], delay=5.6), mv("n9", [37.5, 39.5], delay=5.8), abnehmen("n8", "b1", delay=8.2)),
   S("Ball erobert, die Rollen wechseln", "Ball erobert, und sofort wechseln die Rollen. Der Achter spielt auf den Springer in der Mitte, und Neon macht das Feld breit. Team Rot muss sich jetzt selbst im Eins-Vier-Eins ordnen. Punkte gibt's keine. Neon hält den Ball mit den Springern, bis Rot ihn zurückholt.",
     ps("b1", fu("f3"), delay=2.8), mv("n8", [33, 40], delay=4.4), mv("n7", [21.5, 32], delay=4.6), mv("n11", [78.5, 31], delay=4.6),
     mv("n10", [61, 21.5], delay=4.8), mv("n9", [44, 46], delay=4.8),
     mv("r21", [26.5, 25], delay=7.4), mv("r20", [41, 27.5], delay=7.4), mv("r18", [59, 27.5], delay=7.4), mv("r17", [73.5, 25], delay=7.4),
     mv("r16", [50, 40], delay=7.7))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Der Neuner stellt den Rückpass zu, erst dann geht die Kette drauf.", "Rückpass zustellen",
    "Der Neuner läuft nicht gerade auf den Ball zu. Er kommt im Bogen von innen und nimmt dem Ballführenden den Pass zurück auf den roten Sechser und auf die andere Seite. Jetzt weiß die Kette, wohin das Spiel geht. Sie rückt vor, greift früh zu und holt den Ball weit vorn.",
    sp(), [B("b1", *fu("f4"))] + ERSATZ,
    [S("Im Bogen anlaufen, nicht gerade", "Der Springer hat den Ball. Der Neuner läuft ihn nicht gerade an, er kommt im Bogen von innen. So steht er genau im Rückpass auf den roten Sechser, und der Weg auf die andere Seite ist zu.",
       *kette("n9", [[41, 46.5], [34, 47.5]], delay=2.4)),
     S("Die Kette schiebt rüber und rückt vor", "Jetzt weiß jeder, wo der Ball bleibt. Die Kette schiebt rüber und rückt ein paar Meter vor. Die Abstände bleiben klein, der Sechser schiebt hinten mit und dirigiert.",
       mv("n7", [26, 31.5], delay=2.6), mv("n8", [37.5, 29.5], delay=2.6), mv("n10", [55, 28.5], delay=2.6), mv("n11", [66, 29.5], delay=2.6),
       mv("n6", [42.5, 8.5], delay=7.6)),
     S("Früh zugreifen, Ball weit vorn erobert", "Der rote Linksaußen kommt an der Linie entgegen und kriegt den Ball. Aber der Neon-Spieler außen ist sofort da und nimmt ihm den Ball ab. Weit vorn erobert, und zurück konnte Rot nicht mehr.",
       mv("r21", [21.5, 36.5], delay=0.4), ps("b1", fu(21.5, 36.5), delay=3.0), abnehmen("n7", "b1", delay=5.4))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Gemeinsam pressen und das Feld abschneiden.", "Feld abschneiden",
    "Ist der Ball außen, presst die ganze Kette zusammen. Der Mann außen läuft an, der Nächste sichert schräg dahinter, der Sechser schiebt mit. So bleibt für Rot nur ein kleines Stück Feld. Dann kommt der Pass, auf den Neon wartet.",
    sp(r17=(78, 30.5)), [B("b1", *fu("f5"))] + ERSATZ,
    [S("Ball nach außen, alle schieben rüber", "Der Springer spielt außen auf den roten Rechtsaußen. Sofort läuft ihn der Neon-Spieler außen von innen an. Die ganze Kette schiebt mit rüber, und der Neuner macht den Weg zurück durch die Mitte zu.",
       ps("b1", fu(78, 30.5), delay=0.8), mv("n11", [75.5, 26.5], delay=3.4),
       mv("n10", [66.5, 27.5], delay=6.8), mv("n8", [51.5, 25.5], delay=6.8), mv("n7", [38, 27], delay=6.8), mv("n9", [56, 43.5], delay=9.0)),
     S("Sichern, und das Feld wird klein", "Der Zehner sichert schräg dahinter. Hinten schiebt der Sechser rüber und macht die Linie zu. Nach vorn geht für den Roten nichts mehr, ihm bleibt nur ein kleines Stück Feld.",
       mv("n10", [69.5, 30], delay=0.4), mv("n6", [64, 10.5], delay=2.6)),
     S("Der Pass kommt, der Zehner greift zu", "Also spielt er quer auf den roten Achter. Genau auf den Pass hat der Zehner gewartet. Er geht drauf und nimmt ihm den Ball ab.",
       ps("b1", fu("r18"), delay=0.8), abnehmen("n10", "b1", delay=4.6))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
