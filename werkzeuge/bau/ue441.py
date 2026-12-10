import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 51-P6 (U18+, Woche 13). 25 x 35 Yards = 23 x 32 m (gerundet 25 x 30 m), drei gleich große Zonen.
# LANGES FELD QUER (Verhältnis 1,4; Vorbild ue317.py): Das PDF steht hochkant mit dem Tor oben, hier um 90 Grad im
# Uhrzeigersinn gedreht (nicht gespiegelt): großes Tor rechts, Team Neon baut links auf und greift nach rechts an.
# Feld x 12-84, y 7-49 (nicht bis zum Tafelrand: außen an der Mittelzone stehen zwei Rote, neben dem Tor zwei Wandspieler).
# Teams: PDF blau -> Team Neon mit den Nummern des Originals (4, 5, 6 bauen auf, 8 in der Mitte, 9 und 10 als Wandspieler
# auf der Grundlinie neben dem Tor). PDF pink -> Team Rot, gleiche Rolle plus zehn, weil die Nummern doppelt sind:
# 9/10 -> 19/20 (laufen vorn an), 6 -> 15 (im Ton der zentrale Verteidiger, darum Innenverteidiger plus zehn; Mittelzone), 2/3 -> 12/13 (außen an der Mittelzone),
# der Torwart gehört zu Team Rot (r1, Label TW). Ein Trainer statt zwei, unten an der Seitenlinie.
# Hütchen an den Ecken und an den Enden der Zonenlinien (im Original sind nur Linien zu sehen).
# Ablauf nach PDF, Ton und Video (0:17-0:29): hinten drei gegen zwei, Pass durch die Lücke auf den Achter, der spielt
# direkt tief auf einen Wandspieler, dreht ab in die Torzone und schließt nach der Ablage ab.
# Annahmen: Nur der Achter und sein Gegenspieler dürfen in die Torzone (im Original nicht geregelt, im Video läuft es so);
# nach einem Abschluss baut Neon hinten neu auf; „Aufgaben tauschen“ nach ein paar Minuten (Original: „after a set period“).
# Fassungen: Key Coaching Point 1 (Verteidiger lässt sich fallen -> der Achter dreht auf und schließt selbst ab) und
# Key Coaching Point 2 (Rot erobert den Ball -> fünf gegen drei in der Mittelzone, zehn Pässe = Punkt; Neon holt den Ball
# zurück und kontert über den Wandspieler, Video 0:43-1:21). In Fassung 2 ist die Mittelzone zusätzlich farbig.
# Sichtkegel: Text „Outside players quick thinking and vision to play“; im Video ist kein Kegel eingezeichnet. Aus dem Sinn:
# der Wandspieler sieht den Lauf des Achters und legt ab; der Innenverteidiger schaut vor dem Pass in die Lücke; in
# Fassung 1 Annehmen und Aufdrehen des Achters (Kegel schwenkt, Drehpfeil); in Fassung 2 der Sechser vor dem Pass in die Tiefe.
# Zweikampf: abnehmen() in Fassung 2 (der rote Verteidiger nimmt dem Achter den Ball ab). Der Ballgewinn von Neon danach
# ist ein abgefangener Pass (mv + ps).
# Keine Dublette (verglichen mit UE-325, UE-396, UE-226, UE-050, UE-346).
FX0, FX1, FY0, FY1 = 12, 84, 7, 49
Z1, Z2, GY = 36, 60, 28
T = P("T", "c", 33.5, 55.3, "T")  # unten an der Seitenlinie
ERSATZ = [B("s1", 37, 55.8), B("s2", 39.5, 55.8)]
POS = {"n4": (12.5, 28), "n6": (22, 12), "n5": (22, 44), "r19": (31, 20), "r20": (31, 36),
       "n8": (47, 31), "r15": (56, 26), "r12": (48, 3.5), "r13": (48, 52.5),
       "r1": (81.5, GY), "n10": (85, 12), "n9": (85, 44)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, {"n": "a", "r": "b"}[i[0]], x, y, "TW" if i == "r1" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = POS[i_or_x] if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(Z1, FY0, Z1, FY1), line(Z2, FY0, Z2, FY1)]
MITTE = {"type": "zone", "x": Z1, "y": FY0, "w": Z2 - Z1, "h": FY1 - FY0, "color": "orange"}
TORE = [{"x": FX1, "y": GY, "side": "right", "size": "gross"}]
CONES = [C(FX0, FY0), C(FX1, FY0), C(FX0, FY1), C(FX1, FY1), C(Z1, FY0), C(Z1, FY1), C(Z2, FY0), C(Z2, FY1)]
# Nur die Länge als Maßlinie (rechts steht das Tor), die Breite steht in field_size
DIMS = dims(FX0, FX1, FY0, FY1, "30 m", "25 m")[:1]
KURZ = (43, 23)  # hier bietet sich der Achter in der Lücke an

u = {"title": "Kurz kommen, tief gehen", "code": "UE-441", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Torschuss", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 12, "players_max": 12,
 "field_size": "25 x 30 m",
 "description": "Sechs gegen sechs in drei Zonen auf ein großes Tor. Team Neon baut hinten in Überzahl auf, findet den Achter in der Mitte und kommt über die Wandspieler neben dem Tor zum Abschluss. Gewinnt Team Rot den Ball, hält es ihn in der Mittelzone fünf gegen drei, zehn Pässe in Folge geben einen Punkt. Holt Neon den Ball zurück, geht es sofort wieder Richtung Tor.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 30 Metern in drei gleich große Zonen teilen, Hütchen an die Ecken und an die Zonenlinien. Hinter der letzten Zone steht ein großes Tor.",
  "Verteilen: Team Neon greift an. Drei Aufbauspieler stehen in der ersten Zone gegen zwei Rote, in der Mittelzone spielt der Achter gegen einen roten Verteidiger. Im Tor steht der Torwart von Rot. Neben dem Tor warten zwei Wandspieler von Neon auf der Grundlinie, zwei weitere Rote stehen außen an der Mittelzone. Der Trainer steht mit Bällen am Rand.",
  "Ablauf: Neon spielt sich hinten drei gegen zwei frei und sucht den Achter. Der spielt tief auf einen Wandspieler, startet in die Torzone und schließt nach der Ablage ab. In die Torzone dürfen nur der Achter und sein Gegenspieler. Erobert Rot den Ball, hält es ihn in der Mittelzone, mit den beiden Außenspielern fünf gegen drei.",
  "Wertung und Wechsel: Jeder Treffer gibt einen Punkt für Team Neon, zehn Pässe in Folge geben einen Punkt für Team Rot. Holt Neon den Ball zurück, greift es sofort wieder an. Nach einem Abschluss baut Neon hinten neu auf. Nach ein paar Minuten werden die Aufgaben getauscht, bis jeder jede Rolle gespielt hat."],
 "organisation_show": ORG,
 "coaching_points": ["Hinten Geduld, bis die Lücke aufgeht", "Kurz kommen, direkt tief spielen, hinterher", "Wandspieler: anbieten, nicht stehen bleiben", "Abschluss mit dem ersten oder zweiten Kontakt"],
 "materials": ["1 großes Tor", "8 Hütchen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Kurz kommen, tief gehen. Sechs gegen sechs in drei Zonen. Neon baut hinten drei gegen zwei auf, sucht den Achter in der Mitte und kommt über den Wandspieler neben dem Tor zum Abschluss.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n4"))] + ERSATZ, "dims": DIMS,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde), damit Bild und Satz zusammenpassen
   S("Drei gegen zwei im Aufbau", "Hinten spielt Team Neon drei gegen zwei. Der Innenverteidiger spielt raus auf den Sechser, und sofort läuft ein Roter an. Also wieder zurück. Jetzt kommt der zweite Rote raus, und zwischen den beiden geht die Lücke auf.",
     ps("b1", fu("n6"), delay=2.6), mv("r19", [26.5, 16], delay=4.6), ps("b1", fu("n4"), delay=7.2), mv("r20", [20.5, 33.5], delay=8.6)),
   S("Der Achter kommt kurz in die Lücke", "Der Achter löst sich von seinem Gegenspieler und kommt kurz. Der Innenverteidiger nimmt den Kopf hoch, sieht ihn in der Lücke und spielt flach durch.",
     mv("n8", list(KURZ), delay=0.6), mv("r15", [50.5, 26.5], delay=1.4), bl("n4", [34, 24.5], delay=3.8), ps("b1", fu(*KURZ), after=True)),
   S("Direkt tief, dann abdrehen", "Der Achter spielt direkt weiter, tief auf den Wandspieler neben dem Tor. Sein Gegenspieler klebt noch an ihm. Genau jetzt dreht der Achter ab und startet hinter ihm in die Torzone.",
     ps("b1", fu("n10"), delay=0.8), mv("n8", [50, 33.5], delay=6.6), mv("n8", [70, 31], after=True), mv("r15", [61, 27.5], delay=8.2)),
   S("Ablage in den Lauf, Abschluss: Punkt", "Der Wandspieler sieht den Lauf und legt flach in die Torzone ab. Der Achter schießt direkt. Das gibt einen Punkt für Team Neon. Danach baut Neon hinten neu auf.",
     bl("n10", fu(70, 31), delay=0.4), ps("b1", fu(70, 31), after=True), ps("b1", [84.6, 33.5], after=True, delay=1.2), mv("r15", [66, 29.5], delay=1.6))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Lässt sich der Verteidiger fallen, geht der Achter selbst.", "Platz da? Selbst gehen",
    "Geht der Verteidiger nicht mit raus, sondern lässt sich Richtung Tor fallen, braucht der Achter keinen Wandspieler. Er dreht mit dem ersten Kontakt auf, geht mit Tempo in die Torzone und schließt selbst ab. Rückt der Verteidiger beim nächsten Mal wieder eng ran, ist der Weg über den Wandspieler der richtige.",
    sp(), [B("b1", *fu("n4"))] + ERSATZ,
    [S("Der Verteidiger lässt sich fallen", "Wieder kommt der Achter kurz. Diesmal geht sein Gegenspieler nicht mit, er lässt sich Richtung Tor fallen. Der Achter schaut zum Ball, und der Pass kommt flach in den Fuß.",
       mv("n8", list(KURZ), delay=0.4), mv("r15", [63.5, 27], delay=2.4), bl("n8", [22, 26.5], delay=6.4), ps("b1", fu(*KURZ), after=True)),
     S("Aufdrehen, selbst gehen: Punkt", "Kein Gegner im Rücken. Also dreht er auf und nimmt den Kopf hoch. Der Weg in die Torzone ist frei. Er geht mit Tempo rein und schießt selbst, flach ins Eck. Das gibt einen Punkt für Team Neon.",
       bl("n8", [64, 30], von=[22, 26.5], dauer=1.3, delay=1.4), drehen("n8", [64, 30], delay=1.8), dr("n8", "b1", [66, 35], delay=6.2),
       ps("b1", [84.6, 34.5], after=True), mv("r15", [67.5, 30.5], delay=7.0))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Erobert Rot den Ball, heißt es in der Mittelzone fünf gegen drei.", "Fünf gegen drei in der Mitte",
    "Gewinnt Team Rot den Ball, spielt es in der Mittelzone auf Ballbesitz. Die beiden Roten von vorn kommen dazu, die zwei Außenspieler machen mit, also fünf gegen drei. Zehn Pässe in Folge geben einen Punkt für Team Rot. Team Neon presst mit dem Achter und zwei Aufbauspielern. Holt Neon den Ball zurück, geht es sofort wieder tief auf einen Wandspieler.",
    sp(n8=KURZ, r15=(51.5, 26)), [B("b1", *fu(*KURZ))] + ERSATZ,
    [S("Rot erobert den Ball", "Der Achter hat den Ball, aber diesmal ist der rote Verteidiger eng dran. Er geht dazwischen und nimmt ihm den Ball ab. Sofort kommen die zwei Roten von vorn in die Mittelzone, und Neon rückt mit zwei Mann nach.",
       abnehmen("r15", "b1", [50, 30], delay=4.4), mv("r19", [41, 13], delay=7.0), mv("r20", [41, 43], delay=7.2), mv("n8", [45, 28], delay=7.4),
       mv("n6", [38, 21], delay=9.4), mv("n5", [38, 35], delay=9.6)),
     S("Fünf gegen drei, Rot zählt mit", "Jetzt hält Rot den Ball, fünf gegen drei, und zählt laut mit. Raus an die Seite, weiter zum Außenspieler an der Linie und wieder rein in die Mitte. Neon läuft hinterher. Zehn Pässe in Folge geben einen Punkt für Team Rot.",
       ps("b1", fu(41, 43), delay=3.8), mv("n5", [39.5, 38], delay=4.2), ps("b1", fu("r13"), delay=5.6), mv("r15", [54, 36], delay=5.8),
       mv("n5", [46, 40.5], delay=6.0), mv("n8", [49.5, 31.5], delay=6.4), ps("b1", fu(54, 36), delay=7.4), mv("n6", [44, 24], delay=8.0)),
     S("Der Sechser fängt den Pass ab", "Der nächste Pass soll quer rüber auf die andere Seite. Den ahnt der Sechser. Er läuft dazwischen und hat den Ball.",
       ps("b1", [51.9, 22], delay=2.2), mv("n6", [51.3, 21.4], delay=2.3)),
     S("Sofort tief, Ablage: Punkt", "Kopf hoch und sofort tief auf den Wandspieler neben dem Tor. Der Achter sprintet los, kriegt die Ablage in den Lauf und schießt direkt. Das gibt einen Punkt für Team Neon. So schnell kann's nach dem Ballgewinn gehen.",
       bl("n6", [69.6, 33.6], delay=0.3), ps("b1", fu("n9"), after=True), mv("n8", [70, 29], delay=3.4),
       ps("b1", fu(70, 29), delay=5.4), ps("b1", [84.6, 22], after=True, delay=0.5), mv("r15", [62, 33], delay=4.2))],
    lines=LINES + [MITTE])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
