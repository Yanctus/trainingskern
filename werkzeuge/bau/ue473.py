import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 97-P10 (U18+, Woche 32 Phase 4). Fünf gegen vier plus zwei Torhüter auf 20 x 25 Yards = 18 x 23 m (gerundet 18 x 25 m),
# große Tore an beiden Enden, drei Zonen: hinten eine schmale Zone vor dem eigenen Tor, in der Mitte die Ballbesitzzone,
# vorn die Abschlusszone (Teilmaße nur beschrieben).
# LANGES FELD QUER (Verhältnis 1,25, wie ue471.py quer gelegt, damit elf Figuren Platz haben): PDF im Uhrzeigersinn gedreht
# (nicht gespiegelt, PDF oben = rechts, PDF links = oben). Feld x 12-86, y 4-51 (waagrecht leicht gestreckt).
# PDF pink (Aufbau im 3-2) -> Team Neon: Dreierkette 5 (oben, im PDF 5), 4 (Mitte, im PDF 3), 3 (unten, im PDF 2), davor Achter 8
# (im PDF 4) und Zehner 10 (im PDF 6). PDF navy (Pressing 1-2-1) -> Team Rot: Neuner 19 (PDF 9), zwei Außen 21 und 17 (PDF 11
# und 7), dahinter der Sechser 16 (PDF 8). Torhüter neutral (k1 vorn, k2 hinten). Ein Trainer statt zwei, unten neben dem
# eigenen Tor von Neon; er bringt die Bälle zur Dreierkette.
# Positionen gegenüber dem PDF leicht verschoben (3D-Abstand; die Mittelfeldspieler von Neon stehen etwas weiter außen).
# Ablauf nach PDF, Ton und Video: in der Ballbesitzzone einen freien Mittelfeldspieler finden, mit Pass oder erstem Kontakt
# (kein Dribbling) in die Abschlusszone, dann fünf Sekunden zum Abschluss. Wertung ergänzt: Treffer = Punkt für Neon,
# Konter von Rot nach Ballgewinn am Torwart vorbei = Punkt für Rot.
# Fassungen: Key Coaching Point 1 (enges Pressing: außen herum, Pass mit dem hinteren Fuß direkt in den Lauf) und Key Coaching
# Point 2 (breites Pressing: diagonal durch die Mitte auf den Mittelfeldspieler der anderen Seite, Körper offen nach vorn als
# Täuschung). Lösung 3 (tiefer Block, verlagern) steht nur im Coaching-Punkt.
# Sichtkegel: „Identify narrow/wide press“: der äußere Innenverteidiger schaut vor dem Pass in die Tiefe (Grundform), in
# Fassung 1 nach der Annahme zum Achter. Kein Zweikampf ausgespielt.
# Keine Dublette: UE-429, UE-430, UE-464, UE-470 sind andere Formen.
FX0, FX1, FY0, FY1 = 12, 86, 4, 51
MY = 27.5
ZA, ZB = 27, 55.7     # Grenzen der Zonen
T = P("T", "c", 22, 55.3, "T")
ERSATZ = [B("s1", 25.5, 55.8), B("s2", 28, 55.8)]
POS = {"k2": (15, 27.5), "n4": (29, 28), "n5": (32, 10), "n3": (36, 49), "r19": (38, 27.5), "r21": (45, 12),
       "r17": (46.5, 41), "n8": (53.5, 11), "r16": (55, 27.5), "n10": (55, 44), "k1": (79, 27.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None, **k):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = (k.get(i_or_x) or POS[i_or_x]) if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(ZA, FY0, ZA, FY1), line(ZB, FY0, ZB, FY1)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "18 m")[:1]   # nur die Länge, rechts steht ein Tor
N10 = (66, 46.5)      # Lauf des Zehners in die Abschlusszone
N8 = (70, 24)         # Lauf des Achters in die Abschlusszone
# Fassung 1: enges Pressing
V1 = dict(n4=(28, 28), r21=(45, 20), r17=(45, 36), r19=(36.5, 28))
N8a = (66, 8.5)
N10a = (70, 30)
# Fassung 2: breites Pressing
V2 = dict(r21=(44, 9), r17=(45, 45.5), r19=(38, 28))
N8b = (62, 13)
def kurz(von, nach, l=20):
    # Blickkegel höchstens l Einheiten lang, in Richtung nach
    dx, dy = nach[0] - von[0], nach[1] - von[1]; f = l / (dx * dx + dy * dy) ** 0.5
    return [round(von[0] + dx * f, 1), round(von[1] + dy * f, 1)]

u = {"title": "Pressing lesen, frei spielen", "code": "UE-473", "kind": "Spielform",
 "focuses": ["Passspiel", "Zusammenspiel", "Torschuss"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 11, "players_max": 11,
 "field_size": "18 x 25 m",
 "description": "Fünf gegen vier mit zwei Torhütern auf einem kurzen Feld mit drei Zonen. Team Neon baut mit Dreierkette und zwei Mittelfeldspielern auf, vier Rote pressen. Neon erkennt, ob Rot eng oder breit presst, findet den freien Mittelfeldspieler und kommt mit Pass oder erstem Kontakt in die Abschlusszone. Dort bleiben fünf Sekunden für den Treffer.",
 "organisation": ["Aufbauen: Ein Feld von 18 mal 25 Metern mit zwei großen Toren. Es hat drei Zonen: hinten eine schmale Zone vor dem Tor von Neon, in der Mitte die Ballbesitzzone, vorn die Abschlusszone.",
  "Verteilen: Team Neon mit Dreierkette, Achter und Zehner in der Ballbesitzzone. Team Rot mit vier Spielern, vorn der Neuner, zwei außen und dahinter der Sechser. In beiden Toren ein Torwart. Der Trainer steht mit Bällen neben dem Tor von Neon.",
  "Ablauf: Neon startet in der Ballbesitzzone und sucht einen freien Mittelfeldspieler. In die Abschlusszone geht es nur mit einem Pass oder dem ersten Kontakt, nicht mit Dribbling. Ab dann hat Neon fünf Sekunden für den Abschluss.",
  "Wertung: Ein Treffer in fünf Sekunden gibt einen Punkt für Team Neon. Fängt Rot den Ball ab und trifft im Konter am Torwart vorbei, gibt das einen Punkt für Team Rot. Danach bringt der Trainer den nächsten Ball zur Dreierkette."],
 "organisation_show": ORG,
 "coaching_points": ["Eng gepresst? Außen herum spielen", "Breit gepresst? Durch die Mitte", "Tief gestanden? Festmachen und verlagern", "Scharf und genau in den Lauf"],
 "materials": ["2 große Tore", "Hütchen für Feld und Zonen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Pressing lesen, frei spielen. Fünf gegen vier mit zwei Torhütern. Neon baut mit Dreierkette, Achter und Zehner auf, vier Rote pressen. Wer erkennt, wie Rot presst, findet den freien Mann und hat dann fünf Sekunden zum Abschluss.",
 "board": {"lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", *fu("n4"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Der Neuner presst, Ball nach außen", "Der mittlere Innenverteidiger hat den Ball. Der rote Neuner läuft ihn an, also geht der Ball raus zum äußeren Innenverteidiger.",
     mv("r19", [33.5, 31], delay=0.4), ps("b1", fu("n3"), delay=4.4)),
   S("Zehner startet, Pass in die Tiefe", "Vorn startet der Zehner hinter die Roten. Der Innenverteidiger sieht den Lauf und spielt scharf in die Abschlusszone. Ab jetzt laufen fünf Sekunden.",
     mv("n10", list(N10), delay=0.4), bl("n3", kurz(POS["n3"], fu(*N10)), delay=1.6), ps("b1", fu(*N10), after=True)),
   S("Quer und Abschluss: Punkt", "Der Achter läuft mit ein. Der Zehner legt quer, und der Achter schiebt am Torwart vorbei. Das gibt einen Punkt für Team Neon. Danach bringt der Trainer den nächsten Ball zur Dreierkette.",
     mv("n8", list(N8), delay=0.3), ps("b1", fu(*N8), delay=2.4), mv("k1", [80, 30], delay=3.6), ps("b1", [86.9, 23.5], after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Presst Rot eng durch die Mitte, spielt Neon außen herum.", "Enges Pressing: außen herum",
    "Rot macht die Mitte zu und steht eng. Dann ist außen Platz. Der äußere Innenverteidiger lässt den Ball an seinem Körper vorbei laufen und spielt mit dem hinteren Fuß direkt in den Lauf. Der Mittelfeldspieler startet im Rücken des ersten Roten, weg vom roten Sechser. Je schärfer der Pass, desto weniger Zeit hat Rot zum Verschieben.",
    sp(**V1), [B("b1", *fu("n4", **V1))] + ERSATZ,
    [S("Rot steht eng, Ball nach außen", "Rot macht die Mitte dicht. Also spielt der mittlere Innenverteidiger außen herum auf seinen Nebenmann.",
       ps("b1", fu("n5"), delay=2.6)),
     S("Direkt in den Lauf des Achters", "Der Achter startet im Rücken der Roten in die Abschlusszone. Der Innenverteidiger spielt direkt mit dem hinteren Fuß in seinen Lauf.",
       mv("n8", list(N8a), delay=0.4), bl("n5", kurz(POS["n5"], fu(*N8a)), delay=2.8), ps("b1", fu(*N8a), after=True)),
     S("Quer auf den Zehner und rein", "Der Zehner läuft mit ein. Der Achter legt quer, und der Zehner schiebt ein.",
       mv("n10", list(N10a), delay=0.3), ps("b1", fu(*N10a), delay=2.0), mv("k1", [80, 25], delay=3.0), ps("b1", [86.9, 33], after=True))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Presst Rot breit, geht der Pass durch die Mitte.", "Breit gepresst: mittendurch",
    "Rot stellt außen zu und lässt die Mitte offen. Jetzt geht der Pass diagonal durch die Lücke auf den Mittelfeldspieler der anderen Seite. Der Passgeber steht dabei offen nach vorn, als wollte er gerade spielen. So kann der rote Sechser nicht beide Mittelfeldspieler zugleich abdecken. Mit dem ersten Kontakt geht es in die Abschlusszone.",
    sp(**V2), [B("b1", *fu("n4"))] + ERSATZ,
    [S("Rot presst breit, Ball nach außen", "Die Roten stehen breit. Der Ball geht raus zum äußeren Innenverteidiger, und der rote Außen läuft ihn an.",
       ps("b1", fu("n3"), delay=1.6), mv("r17", [44, 47], delay=4.2)),
     S("Diagonal durch die Mitte", "Er steht offen nach vorn, als ginge der Ball geradeaus. Dann spielt er diagonal durch die Mitte auf den Achter. Der rote Sechser kommt nicht mehr dran.",
       ps("b1", fu("n8"), delay=3.4), mv("r16", [52, 24], delay=4.2)),
     S("Erster Kontakt nach vorn, Abschluss", "Mit dem ersten Kontakt nimmt der Achter den Ball mit in die Abschlusszone und schließt sofort ab.",
       dr("n8", "b1", list(N8b), delay=0.3), ps("b1", [86.9, 24.5], after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
