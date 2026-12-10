import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 79-P8 (U18+, Woche 17 Phase 3). 20 x 25 Yards = 18 x 23 m (nach der Meter-Regel 18 x 25 m), zwei große Tore mit Torwart.
# Ausrichtung wie im PDF: Team Neon greift nach oben an, Team Rot nach unten. Feld x 24-76, y 7-50 (in der Breite gestreckt,
# damit die Figuren den 3D-Abstand halten; das Verhältnis 1,25 ist noch kein langes Feld).
# Teams: PDF navy / Video blau -> Team Neon mit 11 (Start), 9 (Partner an der Seitenlinie) und 8 (der Dritte für die Steigerung),
# wie im PDF. PDF pink / Video gold -> Team Rot plus zehn, weil die Nummern doppelt sind: Verteidiger 6 -> 16, der Starter
# der zweiten Welle 9 -> 19. Beide Torhüter neutral (k1, k2). Von den Wartenden sind nur die zwei gezeichnet, die als Nächste
# eingreifen (3D-Abstand); die anderen stehen im Text. Ein Trainer statt zwei, links an der Seitenlinie.
# Ablauf nach PDF, Ton und Video (0:09-0:36): Pass auf den hinteren Fuß des Partners, der zieht nach innen und nimmt den
# Verteidiger mit, der Passgeber startet steil, Querpass, Abschluss. Danach dribbelt ein Roter mit neuem Ball ins Feld
# und greift mit dem Verteidiger von eben zwei gegen zwei aufs andere Tor an. Das Original widerspricht sich bei der
# zweiten Welle: Im PDF (Seite 2) greift Pink 8 mit an, im Video der Verteidiger 6. Gebaut nach Video und Ton.
# Fassungen: Coaching-Punkt aus dem PDF-Text („If the defenders win possession, they can counter“, „Quick Transition on
# Loss“): Verteidiger erobert den Ball und kontert, die Angreifer setzen sofort nach und holen ihn zurück (das Zurückholen
# ist ergänzt). Der im Video hervorgehobene Punkt „Verteidiger wegziehen“ steckt schon in der Grundform.
# Steigerung = PDF Progression (Phase 3): ein Dritter von Neon kommt mit neuem Ball, drei gegen zwei gegen die beiden Roten
# von eben; mit Ball auf die Lücke zwischen den Verteidigern (Video 1:25-1:33).
# Sichtkegel: im Video keiner eingezeichnet. Aus dem Ton („awareness and ability to exploit overloads“, „pass to the open
# teammate“): Der Ballführende schaut vor seinem Pass zum freien Mitspieler (Grundform Schritt 3, Steigerung Schritt 2).
# Zweikampf: abnehmen() im Coaching-Punkt (Verteidiger erobert den Ball, der Ballverlierer holt ihn zurück).
# Keine Dublette: UE-304 (drei Wellen mit Trainer-Ablage und Minitoren), UE-347 (zwei Zonen, zwei gegen eins, drei gegen zwei).
FX0, FX1, FY0, FY1 = 24, 76, 7, 50
T = P("T", "c", 15, 30, "T")  # links an der Seitenlinie
ERSATZ = [B("s1", 18.5, 30.5), B("s2", 11.5, 30.5)]
TW = [P("k1", "t", 50, 9.5, "TW"), P("k2", "t", 50, 47.5, "TW")]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]  # Ball am Fuß bzw. Pass zum Spieler
POS = {"n11": (62, 45.5), "n9": (71.5, 33), "r16": (58.5, 23), "r19": (32, 3.5), "n8": (73, 54)}
# Coaching-Punkt: Der Ball ist schon beim Partner an der Seitenlinie, der Verteidiger ist rausgerückt
POS1 = {"n11": (62, 45.5), "n9": (71.5, 33), "r16": (62, 24.5), "r19": (32, 3.5), "n8": (73, 54)}
# Steigerung: Die Roten haben gerade abgeschlossen, alle vier stehen noch vor dem unteren Tor
POS2 = {"r19": (31, 27), "n9": (40, 33), "r16": (58.5, 40), "n11": (67, 35), "n8": (73, 54)}
def sp(pos=POS):
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in pos.items()] + TW + [T]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
TORE = [{"x": 50, "y": FY0, "side": "top", "size": "gross"}, {"x": 50, "y": FY1, "side": "bottom", "size": "gross"}]
CONES = [C(65, 47.5), C(74.3, 35), C(55, 26.5)]  # Start, Partner an der Seitenlinie, Verteidiger
DIMS = dims(FX0, FX1, FY0, FY1, "18 m", "25 m")

u = {"title": "Erst Überzahl, dann Gleichzahl", "code": "UE-448", "kind": "Spielform",
 "focuses": ["Umschalten", "Zusammenspiel", "Torschuss"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 14,
 "field_size": "18 x 25 m",
 "description": "Ein Wellenspiel auf zwei große Tore. Zuerst greifen zwei von Team Neon gegen einen roten Verteidiger an. Ist der Angriff vorbei, kommt sofort ein Roter mit neuem Ball und greift mit dem Verteidiger zu zweit aufs andere Tor an. Die Angreifer von eben müssen umschalten und selbst verteidigen.",
 "organisation": ["Aufbauen: Ein Feld von 18 mal 25 Metern mit zwei großen Toren. Ein Hütchen für den Start steht unten rechts im Feld, eins weiter vorn an der rechten Seitenlinie und eins in der Mitte für den Verteidiger.",
  "Verteilen: In jedem Tor steht ein Torwart. Team Neon wartet unten rechts neben dem Tor, zwei Spieler stehen an den Hütchen. Team Rot wartet mit Bällen oben neben dem Tor, ein Verteidiger steht am Hütchen in der Mitte. Der Trainer steht mit Ersatzbällen an der Seite.",
  "Ablauf: Der Erste von Neon spielt raus auf seinen Partner an der Seitenlinie, erst dann darf der Verteidiger los. Der Partner zieht mit Ball nach innen, der Passgeber läuft mit nach vorn, zwei gegen eins aufs obere Tor. Nach dem Abschluss dribbelt ein Roter mit neuem Ball ins Feld und greift mit dem Verteidiger zwei gegen zwei aufs untere Tor an.",
  "Wertung und Wechsel: Jeder Treffer gibt einen Punkt. Erobert der Verteidiger den Ball, darf er sofort aufs andere Tor kontern. Nach dem zwei gegen zwei gehen alle vier raus, und die Nächsten starten. Nach ein paar Minuten tauschen die Teams die Aufgaben."],
 "organisation_show": ORG,
 "coaching_points": ["Erster Kontakt nach innen, mit Tempo", "Erst starten, wenn der Verteidiger mitgeht", "Ball weg? Sofort umdrehen und nachsetzen", "Im zwei gegen zwei mutig aufs Tor ziehen"],
 "materials": ["2 große Tore", "3 Hütchen", "Viele Bälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Erst Überzahl, dann Gleichzahl. Zwei von Team Neon greifen gegen einen Verteidiger an. Direkt danach kommt Team Rot mit neuem Ball, und aus den Angreifern werden Verteidiger.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(),
  "balls": [B("b1", *fu(*POS["n11"])), B("b2", *fu(*POS["r19"])), B("b3", *fu(*POS["n8"]))] + ERSATZ, "dims": DIMS,
  "steps": [
   S("Pass raus auf den hinteren Fuß", "Unten rechts geht's los. Der Erste spielt flach raus auf seinen Partner an der Seitenlinie, und zwar auf den hinteren Fuß. Mit diesem Pass darf der rote Verteidiger los.",
     ps("b1", fu(71.5, 33), delay=2.0), mv("r16", [62, 25.5], delay=7.6)),
   S("Nach innen ziehen, Partner startet", "Der erste Kontakt geht nach innen, und dann mit Tempo quer durchs Feld. Der Verteidiger muss mit. Rechts startet der Passgeber steil nach vorn. Zwei gegen eins.",
     dr("n9", "b1", [44, 27.5], delay=0.4), mv("r16", [45.5, 21.5], delay=2.2), mv("n11", [65.5, 19], delay=5.0)),
   S("Querpass in den Lauf, Abschluss: Punkt", "Rechts ist jetzt alles frei. Kopf hoch, flacher Pass quer rüber, und der Partner schiebt ein. Das gibt einen Punkt für Team Neon.",
     bl("n9", [65.5, 19], delay=1.2), ps("b1", fu(65.5, 19), after=True, delay=0.3), ps("b1", [55, FY0 - 0.6], after=True, delay=0.7)),
   S("Neuer Ball von Rot: zwei gegen zwei", "Und sofort geht's andersrum. Oben neben dem Tor startet ein Roter mit neuem Ball und dribbelt ins Feld. Der Verteidiger von eben greift jetzt mit an. Die beiden von Neon drehen um und sprinten zurück. Zwei gegen zwei.",
     dr("r19", "b2", [32, 22], delay=1.8), mv("r16", [57, 32], delay=6.4), mv("n9", [36, 30.5], delay=9.4), mv("n11", [62, 28.5], delay=9.8)),
   S("Pass in den Lauf, Abschluss: Punkt", "Der Rote am Ball zieht einen Verteidiger auf sich. Dann kommt der Pass schräg in den Lauf. Sein Partner ist einen Schritt schneller und trifft. Das gibt einen Punkt für Team Rot. Danach gehen alle vier raus, und das nächste Paar von Neon startet.",
     dr("r19", "b2", [33, 26], delay=0.3), mv("n9", [34, 32.5], delay=0.6), mv("r16", [55, 40], delay=3.4), mv("n11", [60.5, 36.5], delay=3.8),
     ps("b2", fu(55, 40), delay=4.0), ps("b2", [56, FY1 + 0.6], after=True, delay=1.2))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Ball verloren, sofort nachsetzen.", "Ball weg? Sofort nachsetzen",
    "Gewinnt der Verteidiger im zwei gegen eins den Ball, darf er sofort aufs andere Tor kontern. Für die Angreifer gibt es dann keine Pause. Der Ballverlierer setzt direkt nach, sein Partner sprintet zurück und stellt den Weg zum Tor zu. So holen sie den Ball oft schon nach wenigen Metern zurück.",
    sp(POS1), [B("b1", *fu(*POS1["n9"])), B("b2", *fu(*POS1["r19"])), B("b3", *fu(*POS1["n8"]))] + ERSATZ,
    [S("Zu nah am Verteidiger: Ball weg", "Der Ball ist an der Seitenlinie angekommen. Der Angreifer zieht nach innen, aber er dribbelt zu nah am Verteidiger vorbei. Der geht dazwischen und nimmt ihm den Ball ab.",
       dr("n9", "b1", [61, 30.5], delay=2.6), mv("n11", [66.5, 31.5], delay=3.2), abnehmen("r16", "b1", [54.5, 33.5], delay=7.0)),
     S("Sofort nachsetzen, Partner zurück", "Jetzt kontert der Rote aufs andere Tor. Der Ballverlierer dreht sofort um und setzt nach. Sein Partner sprintet zurück und stellt sich ihm in den Weg.",
       dr("r16", "b1", [51.5, 38.5], delay=0.4), mv("n9", [57.5, 37], delay=2.6), mv("n11", [55.5, 43.5], delay=5.4)),
     S("Zu zweit den Ball zurückholen", "Vor dem Tor geht's für den Roten nicht weiter. Von der Seite kommt der Ballverlierer und holt sich den Ball zurück. Neon hat ihn wieder und greift gleich noch mal an.",
       abnehmen("n9", "b1", [46.5, 33], delay=2.6), mv("n11", [61, 35], delay=7.2))]),
  V("Steigerung", "Und jetzt die Steigerung: Nach dem zwei gegen zwei kommt eine dritte Welle, drei gegen zwei.", "Dann noch drei gegen zwei",
    "Nach dem Abschluss der Roten ist noch nicht Schluss. Ein dritter Spieler von Neon dribbelt mit neuem Ball ins Feld, und die zwei von eben greifen wieder mit an. Die beiden Roten, die gerade angegriffen haben, verteidigen jetzt zu zweit. Der Ballführende dribbelt auf die Lücke zwischen ihnen und hat so links und rechts eine Anspielstation.",
    sp(POS2), [B("b3", *fu(*POS2["n8"]))] + ERSATZ,
    [S("Der Dritte kommt mit neuem Ball", "Die Roten haben abgeschlossen. Sofort dribbelt unten rechts der Dritte von Neon mit neuem Ball ins Feld. Seine zwei Mitspieler drehen um und greifen mit an. Die beiden Roten müssen zurück, jetzt verteidigen sie.",
       dr("n8", "b3", [66, 43], delay=2.4), mv("n9", [36, 24], delay=6.6), mv("n11", [69, 24], delay=6.9),
       mv("r19", [43, 21], delay=9.6), mv("r16", [58, 22.5], delay=9.9)),
     S("Mit Ball auf die Lücke zu", "Der Mann am Ball dribbelt genau auf die Lücke zwischen den beiden Roten zu. Die rücken zusammen. Damit ist links einer frei und rechts auch. Kopf hoch. Wer steht besser?",
       dr("n8", "b3", [51, 33.5], delay=0.4), mv("r19", [46.5, 22], delay=3.6), mv("r16", [55.5, 21.5], delay=3.8),
       opt("n8", [36, 24], delay=7.2), bl("n8", [69, 24], delay=8.6)),
     S("Pass nach außen, Abschluss: Punkt", "Rechts ist mehr Platz. Flacher Pass nach außen in den Lauf, und der Schuss sitzt. Das gibt einen Punkt für Team Neon. Danach gehen alle raus, und die nächste Welle startet wieder mit zwei gegen eins.",
       mv("n11", [68, 17], delay=0.3), mv("r16", [61, 16.5], delay=2.0), ps("b3", fu(68, 17), delay=1.6),
       ps("b3", [57.5, FY0 - 0.6], after=True, delay=0.6))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
