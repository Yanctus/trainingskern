import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 97-P11 (U18+, Woche 33 Phase 2). Feld 50 x 40 Yards (46 x 37 m, gerundet 45 x 35 m) in drei Zonen, je zwei Minitore an
# beiden Enden. Wie ue336.py: kein Großfeld, Feld quer (x 9-89, y 4-51), Figuren normal groß, keine Platzlinien.
# PDF (Aufbau von unten nach oben) im Uhrzeigersinn gedreht, nicht gespiegelt (PDF links = oben). Neon greift nach rechts an.
# Teams: Ballbesitz (PDF pink, 4-4-1) = Team Neon, Verteidiger (PDF navy, 2-3-2 plus zwei draußen) = Team Rot.
# NUMMERN passend zur Sprache: Neon Kette 3, 4, 5, 2 (im PDF Innenverteidiger 6 und 5 -> 4 und 5), Mittelfeld 8 und 10,
# Flügel 11 und 7, Neuner 9. Rot nach Rolle plus zehn: Spitzen 19 und 20, Mittelfeld 17, 16, 18, Innenverteidiger 14, 15,
# die zwei Wartenden draußen 12 und 13. Zonen: hinten vier gegen zwei, Mitte vier gegen drei, vorn drei gegen zwei.
# Ein Trainer statt zwei, unten an der Seitenlinie bei der Aufbauzone. Die zwei wartenden Roten stehen oben und unten an
# der Seitenlinie im letzten Drittel (wie im PDF).
# Ablauf nach PDF, Ton und Video (0:00-0:30): Einspielen auf den Innenverteidiger, raus auf den Außenverteidiger, flach in
# die Mittelzone, der Zehner dreht auf und spielt in den letzten Raum, die Flügel rücken nach, drei gegen zwei, Abschluss.
# Wechsel nach jedem Treffer oder Ballverlust laut PDF: zwei von Neon raus, die zwei Roten rein, Rot hat dann die Überzahl
# und spielt auf die anderen zwei Minitore. Wertung: Treffer ins Minitor = Punkt (im Original nur „finish“).
# Fassungen: Key Coaching Point „Switch play to free player“ (Video 0:38-0:43) als Coaching-Punkt, Progression 1
# (Pass durch die rote Linie = Punkt, Ton 0:43-1:09) als Steigerung. Progression 2 bis 4 (Zielspieler, Torhüter, drei
# gegen drei vorn) nicht gebaut (nur zwei Fassungen erlaubt).
# Sichtkegel: „Recognise space to play penetrating passes“ -> Kegel beim Außenverteidiger vor dem Pass ins Mittelfeld und
# beim Innenverteidiger in der Steigerung; der Zehner bzw. Achter nimmt an und dreht auf (bl mit von, drehen).
# Kein Zweikampf ausgespielt. Keine Dublette: UE-325, UE-402, UE-411 sind andere Formen.
FX0, FX1, FY0, FY1 = 9, 89, 4, 51
Z1, Z2 = 35.7, 62.3
T = P("T", "c", 12, 55.3, "T")
ERSATZ = [B("s1", 15.5, 55.8), B("s2", 18, 55.8)]
POS = {"n4": (14, 17), "n5": (14, 38), "n3": (23, 7), "n2": (23, 47), "n8": (41, 14), "n10": (41, 37),
       "n11": (58.5, 6.5), "n7": (58.5, 48.5), "n9": (67, 27.5),
       "r19": (31.5, 20), "r20": (31.5, 36), "r17": (50, 11.5), "r16": (50, 27.5), "r18": (50, 43.5),
       "r14": (76, 19), "r15": (76, 36), "r12": (71, 2), "r13": (71, 55.3)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p):
    x, y = POS[p] if isinstance(p, str) else p
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(Z1, FY0, Z1, FY1), line(Z2, FY0, Z2, FY1)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + [C(Z1, FY0), C(Z2, FY0), C(Z1, FY1), C(Z2, FY1)]
TORE = [{"x": FX0, "y": 13, "side": "left"}, {"x": FX0, "y": 42, "side": "left"},
        {"x": FX1, "y": 13, "side": "right"}, {"x": FX1, "y": 42, "side": "right"}]
DIMS = dims(FX0, FX1, FY0, FY1, "45 m", "35 m")[:1]
B1 = B("b1", 12.6, 55.9)
Z10 = (42, 41)        # dort zeigt sich der Zehner
N7 = (75, 46)         # Flügel rückt nach
N11 = (72, 10)
# Fassung 1: Rot schiebt zur Ballseite, oben ist der Flügel frei
V1 = dict(r17=(50, 21), r16=(50, 33), r18=(50, 46))
# Fassung 2: Lücke zwischen den Spitzen
L10 = (41, 30)

u = {"title": "Durch die Drittel in Überzahl", "code": "UE-474", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Passspiel", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 18, "players_max": 18,
 "field_size": "35 x 45 m",
 "description": "Team Neon baut mit Viererkette, vier Mittelfeldspielern und einem Neuner auf und spielt sich durch drei Zonen. Hinten heißt es vier gegen zwei, in der Mitte vier gegen drei, vorn drei gegen zwei. Neon nutzt die Breite, verlagert auf den Freien und spielt im richtigen Moment in die nächste Zone. Nach jedem Treffer oder Ballverlust wechselt die Überzahl.",
 "organisation": ["Aufbauen: Ein Feld von 45 mal 35 Metern, quer in drei gleich große Zonen geteilt. An beiden Enden stehen zwei Minitore.",
  "Verteilen: Team Neon mit neun Spielern, vier hinten, vier in der Mitte, der Neuner vorn. Team Rot mit zwei Spitzen, drei im Mittelfeld und zwei Innenverteidigern, zwei weitere Rote warten an der Seitenlinie. Der Trainer steht mit Bällen an der Aufbauzone.",
  "Ablauf: Der Trainer spielt einen Innenverteidiger an. Neon spielt sich Zone für Zone nach vorn und schließt vorn im Drei gegen zwei auf eines der zwei Minitore ab. Erobert Rot den Ball, kontert es auf die anderen zwei Minitore.",
  "Wertung und Wechsel: Jeder Treffer gibt einen Punkt. Nach jedem Treffer oder Ballverlust gehen zwei von Neon raus, die zwei wartenden Roten kommen rein. Dann hat Rot die Überzahl und baut auf."],
 "organisation_show": ORG,
 "coaching_points": ["Breit stehen, außen ist Platz", "Rot schiebt rüber? Verlagern", "Erst die Lücke, dann der Pass", "Nachrücken, vorn zu dritt"],
 "materials": ["4 Minitore", "8 Hütchen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Durch die Drittel in Überzahl. Team Neon baut mit neun Spielern auf, Rot verteidigt mit sieben. Hinten heißt es vier gegen zwei, in der Mitte vier gegen drei, vorn drei gegen zwei. Neon spielt sich Zone für Zone nach vorn.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B1] + ERSATZ,
  "steps": [
   S("Einspielen, die Spitze läuft an", "Der Trainer spielt den Innenverteidiger an. Hinten steht's vier gegen zwei. Die rote Spitze läuft sofort an.",
     ps("b1", fu("n5"), delay=0.4), mv("r20", [22, 35], delay=2.6)),
   S("Raus auf den Außenverteidiger", "Also geht der Ball raus auf den Außenverteidiger. Der steht ganz breit und hat Zeit.",
     ps("b1", fu("n2"), delay=0.3)),
   S("Kopf hoch, flach in die Mittelzone", "Der Zehner löst sich von seinem Gegenspieler. Der Außenverteidiger sieht ihn und spielt flach in die Mittelzone.",
     mv("n10", list(Z10), delay=0.3), bl("n2", fu(Z10), after=True), ps("b1", fu(Z10), after=True)),
   S("Aufdrehen, die Flügel rücken nach", "Mit der Annahme dreht der Zehner auf und spielt den Neuner an. Gleichzeitig sprinten beide Flügel nach vorn.",
     bl("n10", fu("n9"), von=fu("n2"), dauer=1.3), drehen("n10", fu("n9"), delay=0.4), ps("b1", fu("n9"), after=True),
     mv("n7", list(N7), delay=1.2), mv("n11", list(N11), delay=1.2)),
   S("Drei gegen zwei, Abschluss: Punkt", "Vorn sind's jetzt drei gegen zwei. Der Neuner legt raus, und der Flügel schießt ins Minitor. Das gibt einen Punkt für Team Neon. Danach gehen zwei von Neon raus, die zwei Roten kommen rein, und Rot hat die Überzahl.",
     ps("b1", fu(N7), delay=0.4), ps("b1", [89.5, 42], after=True),
     mv("n7", [84, 55.3], delay=6.5), mv("n11", [82, 2], delay=6.5), mv("r13", [66, 44], delay=7), mv("r12", [66, 12], delay=7))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Schiebt Rot zur Ballseite, ist drüben einer frei.", "Verlagern auf den Freien",
    "Hat der Zehner unten den Ball, schieben die drei Roten im Mittelfeld zu ihm rüber. Dann ist auf der anderen Seite der Flügel frei. Der Ball geht quer zum Achter, der dreht auf und verlagert. Der Flügel dribbelt in die Lücke, die Rot offen gelassen hat.",
    sp(), [B("b1", *fu("n10"))] + ERSATZ,
    [S("Rot schiebt zur Ballseite", "Der Zehner hat den Ball. Die drei Roten im Mittelfeld schieben alle zu ihm rüber.",
       mv("r18", list(V1["r18"]), delay=0.4), mv("r16", list(V1["r16"]), delay=0.4), mv("r17", list(V1["r17"]), delay=0.4)),
     S("Quer zum Achter", "Der Achter steht offen und schaut zum Ball. Der Zehner spielt ihn quer an.",
       bl("n8", fu("n10"), delay=0.3), ps("b1", fu("n8"), after=True)),
     S("Aufdrehen und verlagern", "Er dreht auf und sieht den freien Flügel. Sofort geht der Ball rüber.",
       bl("n8", fu("n11"), von=fu("n10"), dauer=1.3), drehen("n8", fu("n11"), gegen=True, delay=0.4), ps("b1", fu("n11"), after=True)),
     S("Der Flügel dribbelt in die Lücke", "Der Flügel hat Platz und dribbelt ins letzte Drittel. Da ist jetzt die Lücke.",
       dr("n11", "b1", [70, 10], delay=0.3))]),
  V("Steigerung", "Und jetzt die Steigerung: Ein Pass durch die rote Linie gibt schon einen Punkt.", "Pass durch die Linie",
    "Spielt Neon einen Pass durch eine rote Linie, gibt das schon einen Punkt. Läuft eine Spitze an, geht zwischen den beiden eine Lücke auf. Der Innenverteidiger spielt flach hindurch. Rot muss dann enger stehen, und außen wird es frei.",
    sp(), [B("b1", *fu("n4"))] + ERSATZ,
    [S("Die Spitze läuft an, die Lücke geht auf", "Der Innenverteidiger hat den Ball. Die rote Spitze läuft ihn an, und zwischen den beiden Spitzen geht eine Lücke auf. Der Zehner stellt sich genau da rein.",
       mv("r19", [22, 12.5], delay=0.4), mv("n10", list(L10), delay=2.6)),
     S("Durch die Lücke: Punkt", "Kopf hoch, flach durch die Lücke. Das gibt einen Punkt für Team Neon.",
       bl("n4", fu(L10), delay=0.3), ps("b1", fu(L10), after=True)),
     S("Rot macht eng, außen wird's frei", "Jetzt schieben die Spitzen eng zusammen. Dafür ist außen Platz. Der Zehner legt raus zum Außenverteidiger.",
       mv("r20", [32, 33], delay=0.3), mv("r19", [30, 21], delay=0.3), ps("b1", fu("n2"), delay=2.4))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
