import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung, kein Original, Stand 10.12.2026). Alle Altersstufen. 20 x 20 m, Feld x 26-74, y 4-52.
# Acht Spieler gezeigt (Text: es dürfen mehr sein), alle Team Neon, jeder mit Ball. Der Trainer ruft die Farben (keine Bewegung).
# Grundform: locker, Grün (Tempo), Gelb (Sohle zurück, Richtungswechsel), Rot (Sohle drauf), einer zu spät: fünf Sohlenkontakte.
# Fassung 1 Steigerung Blau = Übersteiger, Fassung 2 (Ältere) schwacher Fuß und fünf Meter Antritt nach Rot.
# Zuruf (10.12.2026): Sprechblase über dem Trainer bei jeder gerufenen Farbe (ruf).
# Kein Sichtkegel (niemand passt), kein Zweikampf.
FX0, FX1, FY0, FY1 = 26, 74, 4, 52
T = P("T", "c", 14, 40, "T")
ERSATZ = [B("s1", 17.5, 40.5), B("s2", 10.5, 40.5)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0)
DIMS = dims(FX0, FX1, FY0, FY1, "20 m", "20 m")
POS = {"n2": (31, 10), "n3": (65, 10), "n4": (39.5, 19), "n5": (56.5, 19), "n6": (48, 28), "n7": (31, 37), "n8": (65, 37), "n9": (48, 46)}
def sp(): return [P(i, "a", x, y, i[1:]) for i, (x, y) in POS.items()] + [T]
def bl0(): return [B("b" + i[1:], round(x + 0.6, 1), round(y + 0.6, 1)) for i, (x, y) in POS.items()] + ERSATZ
def alle(ziele, delay=0.6, bend=0):
    # Alle dribbeln gleichzeitig (gleicher delay) mit dem eigenen Ball
    return [dr(i, "b" + i[1:], list(p), delay=delay, bend=bend) for i, p in ziele.items()]
LOCKER = {"n2": (38, 14), "n3": (58, 13), "n4": (33, 25), "n5": (63, 24), "n6": (54, 31), "n7": (37, 33), "n8": (60, 43), "n9": (42, 42)}
GRUEN = {"n2": (52, 8), "n3": (69, 22), "n4": (29, 38), "n5": (66, 41), "n6": (42, 19), "n7": (37, 47), "n8": (51, 48), "n9": (54, 31)}
GELB = {"n2": (45, 12), "n3": (62, 16), "n4": (32, 30), "n5": (64, 33), "n6": (49, 25), "n7": (38, 39), "n8": (58, 44), "n9": (46, 36)}
ROT = {"n2": (42, 14), "n3": (59, 14), "n4": (33, 27), "n6": (51, 27), "n7": (38, 36), "n8": (61, 42), "n9": (43, 38)}
WEITER = {"n2": (36, 9), "n3": (66, 9), "n4": (30, 20), "n6": (57, 33), "n7": (31, 43), "n8": (67, 47), "n9": (47, 44)}

u = {"title": "Ampel-Dribbling", "code": "UE-493", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Dribbling", "Koordination"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 6, "players_max": 20,
 "field_size": "20 x 20 m",
 "description": "Jeder hat einen Ball und dribbelt frei im Feld, der Trainer ist die Ampel. Bei Grün geht es mit Tempo los, bei Gelb wird der Ball mit der Sohle zurückgezogen und die Richtung gewechselt, bei Rot steht der Ball sofort. Wer zu spät steht, macht fünf schnelle Sohlenkontakte und ist gleich wieder dabei. Erst locker, dann kommen die Farben immer schneller.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern, an jeder Ecke ein Hütchen.",
  "Verteilen: Jeder Spieler hat einen Ball und steht irgendwo im Feld. Hier siehst du acht Spieler, es dürfen gern mehr sein. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Alle dribbeln frei. Der Trainer ruft Farben: Grün heißt Tempo, Gelb heißt Ball mit der Sohle zurückziehen und weg in eine neue Richtung, Rot heißt Sohle auf den Ball, Fuß drauf, Kopf hoch.",
  "Wertung/Wechsel: Wer bei Rot nicht sofort steht, macht fünf schnelle Sohlenkontakte und spielt gleich weiter, niemand scheidet aus. Erst locker, dann kommen die Farben schneller, dazwischen eine ruhige Runde. Jüngere: größeres Feld, nur Grün und Rot. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Ball eng am Fuß, viele kleine Kontakte", "Kopf hoch, Ohren auf", "Bei Rot sofort Sohle drauf", "Nach dem Richtungswechsel schnell weg"],
 "materials": ["4 Hütchen", "1 Ball pro Spieler"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Ampel-Dribbling. Jeder hat einen Ball, und der Trainer ist die Ampel. Er ruft eine Farbe, und alle reagieren sofort. Hier siehst du acht Spieler, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "cones": CONES, "players": sp(), "balls": bl0(), "dims": DIMS,
  "steps": [
   S("Alle dribbeln locker los", "Jeder dribbelt locker durchs Feld, kreuz und quer. Viele kleine Kontakte, der Ball bleibt nah am Fuß.", *alle(LOCKER)),
   S("Grün: mit Tempo", "Der Trainer ruft „Grün“. Jetzt geht's mit Tempo durchs Feld. Trotzdem Kopf hoch, damit keiner zusammenstößt.", ruf("T", "Grün", "gruen", delay=1.0), *alle(GRUEN, delay=1.4)),
   S("Gelb: Sohle zurück und weg", "Bei „Gelb“ zieht jeder den Ball mit der Sohle zurück. Umdrehen, und weg in die andere Richtung.", ruf("T", "Gelb", "gelb", delay=0.2), *alle(GELB, delay=1.2, bend=3)),
   S("Rot: Sohle drauf, Kopf hoch", "Dann kommt „Rot“. Sohle drauf, der Ball steht, Kopf hoch. Nur einer rollt noch ein Stück weiter.",
     ruf("T", "Rot", "rot", delay=0.6), *alle(ROT, delay=0.8), dr("n5", "b5", [62, 27], delay=0.8), dr("n5", "b5", [59, 23], after=True)),
   S("Zu spät: fünf Sohlenkontakte", "Wer zu spät steht, macht fünf schnelle Sohlenkontakte und ist sofort wieder dabei. Keiner scheidet aus. Dann geht's weiter, und die Farben kommen immer schneller.",
     dr("n5", "b5", [61, 23], delay=0.5), dr("n5", "b5", [59, 23], after=True), dr("n5", "b5", [61, 23], after=True),
     *alle(WEITER, delay=3.6), dr("n5", "b5", [66, 17], delay=3.6))]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Eine neue Farbe kommt dazu. Bei „Blau“ macht jeder einen Übersteiger und dribbelt in die andere Richtung.", "Blau heißt Übersteiger",
    "Zu Grün, Gelb und Rot kommt Blau dazu. Bei Blau macht jeder einen Übersteiger und nimmt den Ball mit der Außenseite in die andere Richtung mit. Der Trainer mischt die Farben, mal schnell hintereinander, mal mit einer Pause.",
    sp(), bl0(),
    [S("Alle dribbeln, der Trainer ruft Blau", "Alle dribbeln locker durchs Feld. Jetzt ruft der Trainer „Blau“.", *alle(LOCKER), ruf("T", "Blau", "blau", delay=3.4)),
     S("Übersteiger, in die andere Richtung", "Jeder macht einen Übersteiger und nimmt den Ball mit der Außenseite mit, in die andere Richtung. Dann wieder Tempo.",
       *alle({i: POS[i] for i in POS}, delay=0.4, bend=4))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Nur noch der schwache Fuß. Und nach „Rot“ geht's sofort fünf Meter mit Ball nach vorn.", "Schwacher Fuß und Antritt",
    "Alle dribbeln nur mit dem schwachen Fuß. Bei Rot steht der Ball wie gehabt, und gleich danach kommt ein Antritt über fünf Meter mit Ball. Danach locker weiter, bis die nächste Farbe kommt.",
    sp(), bl0(),
    [S("Schwacher Fuß, bei Rot steht der Ball", "Alle dribbeln nur mit dem schwachen Fuß. Bei „Rot“ steht der Ball, Sohle drauf.", *alle(LOCKER), ruf("T", "Rot", "rot", delay=2.8)),
     S("Antritt, fünf Meter mit Ball", "Und sofort der Antritt. Fünf Meter mit Ball, so schnell es geht. Danach wieder locker.",
       *[dr(i, "b" + i[1:], list(p), delay=0.6) for i, p in {"n2": (44, 23), "n3": (46, 15), "n4": (33, 37), "n5": (64, 37), "n6": (60, 20), "n7": (37, 45), "n8": (48, 43), "n9": (30, 40)}.items()])])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
