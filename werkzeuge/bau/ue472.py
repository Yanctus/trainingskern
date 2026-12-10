import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 88-P8 (U18+, Woche 32 Phase 4). 20 x 35 Yards = 18 x 32 m (gerundet 18 x 30 m): zwei Rondo-Quadrate von 15 Yards, dazwischen
# ein Streifen von 5 Yards (im Text nur beschrieben, die Teilmaße passen nicht zum gerundeten Gesamtmaß).
# LANGES FELD QUER (Verhältnis 1,75; Vorbild ue420.py): PDF im Uhrzeigersinn gedreht (nicht gespiegelt, PDF unten = links,
# PDF links = oben). Feld x 9-89, y 5-51, Quadrate über die Hütchen an den Ecken, der Streifen dazwischen gestrichelt.
# Trainiert wird das pressende Team: PDF pink -> Team Neon (drei Presser 2, 3, 4 im Quadrat links, zwei Wartende 8 und 9
# im Quadrat rechts, Nummern wie im PDF). PDF navy (fünf am Ball) -> Team Rot, plus zehn (12, 14, 18, 19, 20), im Text nur
# über Rolle oder Ort angesprochen. Ein Trainer statt zwei, unten am Streifen zwischen den Quadraten.
# Positionen gegenüber dem PDF auf ein Spaltenraster von 8,5 gelegt (3D-Abstand).
# Ablauf nach PDF, Ton und Video: fünf gegen drei, zehn Pässe gibt einen Punkt für Rot; erobert Neon den Ball, geht er auf die
# zwei Wartenden drüben, die drei Presser laufen mit rüber, drei Rote sprinten hinterher und pressen dort.
# Annahme: Für Neon gibt es keinen eigenen Punkt (wie im Original), das Ziel ist der Ballgewinn mit Verlagerung.
# Fassungen: Key Coaching Point (einer drückt, zwei stellen die Passwege zu, Pass abgefangen) und Progression 2 (Quadrate über
# die ganze Breite, Rot macht das Feld breit; Pressing-Auslöser schlechte Annahme aus dem Ton). Weitere Stufen aus dem Ton
# (weniger Pässe, zwei Kontakte, jeder muss beteiligt sein, ein Presser kommt erst nach fünf Pässen) nur als Coaching-Punkt.
# Sichtkegel: „Head up to see teammates positioning when transferring possession“ -> beim Balleroberer vor dem Pass rüber.
# Zweikampf: abnehmen() in der Grundform; in den Fassungen abgefangener Pass bzw. freier Ball nach schlechter Annahme (mv + ps).
# Keine Dublette: UE-375 (Doppel-Rondo mit Übergabe) und UE-420 (vier Rondos mit Parcours) sind andere Formen.
FX0, FX1, FY0, FY1 = 9, 89, 5, 51
QY0, QY1 = 11, 45                     # Quadrate (Grundform)
LX1, RX0 = 43.3, 54.7                 # Ende des linken / Anfang des rechten Quadrats
T = P("T", "c", 49, 55.3, "T")
ERSATZ = [B("s1", 52.5, 55.8), B("s2", 55, 55.8)]
POS = {"r12": (12, 28), "r14": (20.5, 12), "n2": (20.5, 28), "r18": (20.5, 44), "n4": (29, 20), "n3": (29, 36),
       "r19": (37.5, 12), "r20": (40, 37), "n8": (66, 22), "n9": (76, 36)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None, **k):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = (k.get(i_or_x) or POS[i_or_x]) if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(LX1, FY0, LX1, FY1), line(RX0, FY0, RX0, FY1)]   # Streifen; Quadrate über die Hütchen
CONES = [C(x, y) for x in (FX0, LX1, RX0, FX1) for y in (QY0, QY1)]
DIMS = dims(FX0, FX1, FY0, FY1, "30 m", "18 m", rx=95)
AB = (34, 17.5)        # dorthin geht der Presser mit dem eroberten Ball
FANG = (27, 33.2)      # dort fängt der Dritte den Pass ab (Fassung 1)
# Fassung 2: Quadrate über die ganze Breite (Hütchen an den Feldecken, Linien wie in der Grundform)
CONES2 = [C(x, y, id=f"c{i}") for i, (x, y) in enumerate([(x, y) for x in (FX0, LX1, RX0, FX1) for y in (FY0, FY1)])]
V2 = dict(r14=(21, 7.5), r18=(21, 48), n2=(21, 25), r19=(38, 9), r20=(39.5, 46), n4=(29.5, 18), n3=(29.5, 35))
LOSE = (35.5, 13.5)
def kurz(von, nach, l=20):
    # Blickkegel höchstens l Einheiten lang, in Richtung nach
    dx, dy = nach[0] - von[0], nach[1] - von[1]; f = l / (dx * dx + dy * dy) ** 0.5
    return [round(von[0] + dx * f, 1), round(von[1] + dy * f, 1)]    # dorthin verspringt der Ball nach der schlechten Annahme

u = {"title": "Drei pressen, dann der Wechsel", "code": "UE-472", "kind": "Übungsform",
 "focuses": ["Verteidigen", "Umschalten", "Passspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 10, "players_max": 10,
 "field_size": "18 x 30 m",
 "description": "Zwei Rondo-Quadrate mit einem schmalen Streifen dazwischen. Im einen Quadrat spielt Team Rot fünf gegen drei Presser von Team Neon, im anderen warten zwei weitere Neon-Spieler. Neon presst als Einheit, erobert den Ball und spielt ihn sofort rüber. Dann wechseln die Rollen, und drei Rote sprinten hinüber zum Pressen.",
 "organisation": ["Aufbauen: Ein Feld von 18 mal 30 Metern. An beiden Enden steht ein Quadrat aus vier Hütchen, dazwischen bleibt ein schmaler Streifen frei.",
  "Verteilen: Team Rot mit fünf Spielern im ersten Quadrat. Team Neon mit drei Pressern im selben Quadrat und zwei Spielern, die im anderen Quadrat warten. Der Trainer steht mit Bällen am Streifen.",
  "Ablauf: Rot hält den Ball, die drei von Neon pressen gemeinsam. Erobern sie ihn, spielen sie sofort rüber zu ihren zwei Mitspielern und laufen hinterher. Dort hält Neon jetzt zu fünft den Ball, und drei Rote sprinten rüber und pressen.",
  "Wertung: Zehn Pässe am Stück geben einen Punkt für das Team am Ball. Geht der Ball ins Aus, bringt der Trainer einen neuen ins Quadrat, in dem gerade gespielt wird."],
 "organisation_show": ORG,
 "coaching_points": ["Einer drückt, zwei stellen die Wege zu", "Schlechte Annahme? Jetzt alle drauf", "Kopf hoch vor dem Pass rüber", "Sofort hinterher, drüben wird jeder gebraucht"],
 "materials": ["8 Hütchen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Drei pressen, dann der Wechsel. Fünf Rote halten den Ball, drei von Neon pressen. Drüben warten zwei Mitspieler. Ist der Ball erobert, geht er sofort rüber, und die Rollen wechseln.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": [B("b1", *fu("r12"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Fünf gegen drei, Rot lässt laufen", "Rot hält den Ball und lässt ihn außen laufen. Die drei von Neon schieben mit und bleiben eng zusammen.",
     ps("b1", fu("r14"), delay=0.4), ps("b1", fu("r19"), delay=2.4), mv("n4", [33, 17], delay=3.2), mv("n2", [26, 22], delay=3.4),
     mv("n3", [31, 30], delay=3.6)),
   S("Einer drückt, zwei stellen zu", "Jetzt geht der Erste auf den Ball. Die anderen zwei stellen die Wege zu, einer zurück, einer in die Mitte. Der Rote hat keine Anspielstation mehr.",
     mv("n4", [35, 15.5], delay=0.6), mv("n2", [29.5, 13.5], delay=2.4), mv("n3", [38.8, 25], delay=3.4)),
   S("Ball erobert", "Er zögert einen Moment zu lang. Der Presser ist dran und nimmt ihm den Ball ab.",
     abnehmen("n4", "b1", list(AB), delay=1.0)),
   S("Kopf hoch und rüber", "Kopf hoch. Drüben stehen die zwei Mitspieler bereit, und der Ball geht sofort hinüber.",
     bl("n4", kurz(AB, fu("n8")), delay=0.4), ps("b1", fu("n8"), after=True)),
   S("Rollen wechseln, drei sprinten rüber", "Rot hat keine zehn Pässe geschafft, also gibt's keinen Punkt. Jetzt laufen die drei Presser rüber und halten dort mit ihren Mitspielern den Ball. Drei Rote sprinten hinterher und pressen.",
     mv("n3", [78, 43], delay=4.4), mv("n2", [62, 42], delay=4.6), mv("n9", [80, 13], delay=4.6),
     mv("r19", [70, 29], delay=7.2), mv("r20", [74, 36.5], delay=7.4), mv("r18", [64, 31.5], delay=7.6), mv("n4", [62, 31], delay=4.2), mv("n4", [85, 28], after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Einer setzt den Ball unter Druck, die anderen zwei stellen die Passwege zu.", "Einer drückt, zwei sichern",
    "Pressen die drei einzeln, spielt Rot sich leicht heraus. Also presst einer den Ball, die anderen zwei stellen sich in die Passwege. Rot bleibt nur der Pass durch die Mitte, und genau dort wartet der Dritte und fängt ab. Danach den Ball schnell rüber und hinterher, sonst steht es drüben drei gegen zwei.",
    sp(), [B("b1", *fu("r12"))] + ERSATZ,
    [S("Druck auf den Ball, zwei stellen zu", "Der Rote außen hat den Ball. Der Erste presst ihn so an, dass der Weg zur einen Seite zu ist. Der Zweite stellt den Pass zur anderen Seite zu, der Dritte lauert in der Mitte.",
       mv("n2", [16, 24], delay=0.4), mv("n3", [18.5, 38], delay=4.6), mv("n4", [26, 25], delay=6.6)),
     S("Pass durch die Mitte abgefangen", "Bleibt nur der Pass durch die Mitte. Der Dritte hat es kommen sehen und geht dazwischen.",
       ps("b1", list(FANG), delay=1.0), mv("n4", [26.4, 32.6], delay=1.2)),
     S("Kopf hoch, rüber und hinterher", "Kopf hoch, der Ball geht sofort rüber. Und dann alle drei hinterher, sonst stehen die zwei drüben allein gegen drei.",
       bl("n4", kurz(FANG, fu("n8")), delay=0.4), ps("b1", fu("n8"), after=True), mv("n2", [60, 42], delay=3.6), mv("n3", [78, 44], delay=3.8),
       mv("n4", [85, 28], delay=4.0))]),
  V("Steigerung", "Und jetzt die Steigerung: Die Quadrate gehen über die ganze Breite, es gibt mehr Platz.", "Größeres Feld, mehr laufen",
    "Die Quadrate werden größer und gehen über die ganze Breite. Rot macht das Feld breit, und die drei Presser haben mehr Raum zu verteidigen. Sie schieben als Block mit, reden viel und warten auf den Auslöser, zum Beispiel eine schlechte Annahme. Dann gehen alle sofort drauf.",
    sp(**V2), [B("b1", *fu("r12"))] + ERSATZ,
    [S("Rot macht das Feld breit", "Rot nutzt die ganze Breite. Der Ball geht nach außen und gleich weiter. Neon schiebt als Block mit.",
       ps("b1", fu("r14", **V2), delay=0.4), ps("b1", fu("r19", **V2), delay=2.6), mv("n2", [25.5, 13.5], delay=3.4),
       mv("n4", [32, 19], delay=3.6), mv("n3", [31, 28], delay=3.8)),
     S("Schlechte Annahme, alle drauf", "Die Annahme springt ihm vom Fuß. Das ist der Auslöser. Der Nächste ist sofort am Ball.",
       ps("b1", list(LOSE), delay=0.4), mv("n4", [34.9, 13.9], delay=1.4), mv("n2", [30, 10.5], delay=1.8)),
     S("Kopf hoch und rüber", "Kopf hoch, drüben sind die zwei frei. Der Ball geht rüber, und Neon sprintet hinterher.",
       bl("n4", kurz((34.9, 13.9), fu("n8")), delay=0.3), ps("b1", fu("n8"), after=True), mv("n3", [78, 44], delay=3.4), mv("n2", [62, 42], delay=3.6))],
    cones=CONES2)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
