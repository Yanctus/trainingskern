import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Neues Aufwärmen (Auftrag START_AUFWAERMEN.md, kein Original). 20 x 20 m (Feld x 26-74, y 6-54, 1 m = 2,4 Einheiten).
# Ein Fänger (Rot, 11), acht Läufer (Neon) gezeigt, im Text „es dürfen gern mehr sein“. Gefangene laufen Hand in Hand
# (gleichzeitige, parallele Läufe dicht nebeneinander); sie bleiben Neon gezeichnet, weil die Tafel keine Farbwechsel kennt.
# Trainer links außen mit zwei Ersatzbällen. Kein Sichtkegel (Fangspiel, keine Pässe). Kein Zweikampf-Baustein:
# gefangen = berührt; in Fassung 2 rollt ein verlorener Ball über die Linie (ps).
T = P("T", "c", 16, 10, "T")
ERSATZ = [B("s1", 12, 10.6), B("s2", 12, 13.2)]
POS = {"n1": (30, 10), "n2": (44, 12), "n3": (60, 16), "n4": (40, 30), "n5": (30, 40), "n6": (40, 48), "n7": (64, 46),
       "n8": (73, 30), "r11": (50, 30)}
def sp(ohne=(), **k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items() if i not in ohne] + [T]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def baelle(pos, ohne=()):
    return [B("b" + i[1:], *fu(*pos[i])) for i in pos if i[0] == "n" and i not in ohne] + ERSATZ
LINES = [rect(26, 6, 48, 48)]
DIMS = dims(26, 74, 6, 54, "20 m", "20 m")
# Fassung 2: kleineres Feld 15 x 15 m (gestrichelt, x 32-68, y 12-48)
KL = rect(32, 12, 36, 36, dashed=True)
P2 = {"n1": (35, 15), "n2": (49, 14), "n3": (65, 19), "n4": (42, 31), "n5": (35, 47), "n6": (50, 47), "n7": (65, 40),
      "r11": (56, 30)}

u = {"title": "Kettenfangen", "code": "UE-518", "kind": "Spielform",
 "focuses": ["Erwärmung", "Verteidigen", "Bewegung"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 20,
 "field_size": "20 x 20 m",
 "description": "Ein Fänger jagt alle anderen. Wen er fängt, der fasst ihn an der Hand, und die Kette fängt gemeinsam weiter. Sind es vier, teilt sich die Kette in zwei Paare. Wer zuletzt übrig ist, ist der neue Fänger.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern, die Ecken mit Hütchen markiert.",
  "Verteilen: Ein Fänger mit Leibchen, alle anderen verteilen sich im Feld. Der Trainer steht mit Bällen am Rand.",
  "Ablauf: Der Fänger fängt durch Berühren. Der Gefangene fasst ihn an der Hand, beide fangen zusammen. Bei vier teilt sich die Kette in zwei Paare. Die Kette lässt nicht los und stellt den Läufern die Wege zu.",
  "Wertung/Wechsel: Wer zuletzt übrig ist, gewinnt und ist in der nächsten Runde der Fänger. Jüngere: größeres Feld, die Kette darf schon bei drei teilen. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Kette: zusammen laufen, nicht ziehen", "Läufer in die Ecke drängen", "Läufer: in die Lücken laufen", "Kurze Haken statt langer Sprints"],
 "materials": ["4 Hütchen", "1 Leibchen", "1 Ball pro Spieler für die Fassungen"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Kettenfangen. Ein Fänger fängt den Ersten, dann laufen beide Hand in Hand und fangen gemeinsam weiter. Hier siehst du acht Läufer, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "cones": ecken(26, 6, 48, 48), "goals": [], "players": sp(), "balls": list(ERSATZ),
  "steps": [
   S("Ein Fänger, alle laufen los", "Alle laufen locker durchs Feld. Der Rote ist der Fänger. Er läuft los und sucht sich einen aus.",
     mv("n1", [32, 18], delay=0.3), mv("n4", [44, 24], delay=0.3), mv("n5", [36, 34], delay=0.3), mv("n6", [46, 42], delay=0.3),
     mv("n7", [58, 52], delay=0.3), mv("n8", [70, 40], delay=0.3), mv("r11", [57, 24], delay=2.4), mv("n3", [66, 12], delay=2.6)),
   S("Gefangen, er fasst die Hand", "Eine Berührung reicht, gefangen. Jetzt fasst er den Fänger an der Hand.",
     mv("n3", [69, 9], delay=0.2), mv("r11", [66.5, 11.5], delay=0.4)),
   S("Zu zweit den Weg zustellen", "Zu zweit geht's weiter. Die Kette drängt den Nächsten an den Rand, stellt ihm den Weg zu und fängt ihn. Jetzt sind es drei.",
     mv("n8", [71, 46], delay=1.6), mv("r11", [64, 44], delay=1.2), mv("n3", [67.5, 41.5], delay=1.2)),
   S("Die Kette fängt den Vierten", "Zu dritt wird der Platz eng. Die Kette läuft quer und fängt den Vierten.",
     mv("n7", [52, 51], delay=0.3), mv("r11", [53, 46], delay=0.6), mv("n3", [56, 42], delay=0.6), mv("n8", [55, 50.5], delay=0.6)),
   S("Zwei Paare, der Letzte wird Fänger", "Jetzt sind es vier, also teilt sich die Kette in zwei Paare. So geht es weiter, bis nur noch einer übrig ist. Der ist in der nächsten Runde der Fänger.",
     mv("r11", [44, 32], delay=0.3), mv("n7", [47.5, 33.5], delay=0.3), mv("n3", [58, 32], delay=0.3), mv("n8", [61.5, 33.5], delay=0.3))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Alle Läufer dribbeln mit Ball.", "Läufer mit Ball",
    "Jetzt hat jeder Läufer einen Ball und dribbelt. Wer gefangen wird, lässt seinen Ball liegen und geht mit in die Kette. Die Läufer müssen den Ball eng führen und trotzdem schnell die Richtung wechseln.",
    sp(), baelle(POS),
    [S("Alle dribbeln, der Fänger kommt", "Jeder Läufer hat jetzt einen Ball. Alle dribbeln, und der Fänger kommt.",
       dr("n1", "b1", [34, 18], delay=0.3), dr("n4", "b4", [36, 24], delay=0.3), dr("n6", "b6", [46, 44], delay=0.3),
       dr("n7", "b7", [60, 52], delay=0.3), dr("n3", "b3", [66, 10], delay=0.3), mv("r11", [48, 18], delay=1.4)),
     S("Gefangen: Ball liegen lassen", "Gefangen. Er lässt den Ball liegen und fasst den Fänger an der Hand. Jetzt jagen sie zu zweit die anderen.",
       dr("n2", "b2", [50, 8], delay=0.2), mv("r11", [50.5, 10.5], delay=0.4),
       mv("r11", [58, 26], delay=3.0), mv("n2", [61, 23], delay=3.0))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Das Feld wird kleiner, und wer den Ball verliert, ist auch gefangen.", "Kleines Feld, Ball verloren",
    "Das Feld schrumpft auf 15 mal 15 Meter, alle Läufer dribbeln. Gefangen ist, wer berührt wird oder den Ball aus dem Feld verliert. Dann geht er ohne Ball mit in die Kette. Die Kette wird so schneller lang, die Läufer brauchen saubere Haken.",
    sp(ohne=("n8",), **P2), baelle(P2),
    [S("Enges Feld, alle mit Ball", "Das Feld ist jetzt kleiner, alle dribbeln. Der Fänger macht Druck, ein Läufer weicht mit Tempo aus.",
       dr("n1", "b1", [41, 18], delay=0.3), dr("n6", "b6", [46, 36], delay=0.3), dr("n3", "b3", [62, 28], delay=0.3),
       mv("r11", [52, 41], delay=1.0), dr("n5", "b5", [35, 41], delay=1.4)),
     S("Ball verloren, auch gefangen", "Dabei rollt ihm der Ball über die Linie. Das zählt auch als gefangen. Er geht ohne Ball zum Fänger und fasst ihn an der Hand.",
       ps("b5", [28, 44], delay=0.3), mv("n5", [49.5, 43.5], delay=2.6))],
    lines=LINES + [KL], dims=dims(32, 68, 12, 48, "15 m", "15 m"))]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
