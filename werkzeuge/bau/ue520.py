import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Neues Aufwärmen (Auftrag START_AUFWAERMEN.md, kein Original). 20 x 20 m (Feld x 26-74, y 6-54, 1 m = 2,4 Einheiten).
# Team Neon und Team Rot (je vier gezeigt, alle mit Ball) dribbeln gemischt. Ruft der Trainer eine Farbe, lässt dieses Team
# die Bälle liegen und fängt (berührt) die anderen. Trainer links außen mit zwei Ersatzbällen.
# Fassung 1: zwei gestrichelte Linien (Sicherheitslinien) bei x 32 und 68; hinter der Linie ist man sicher.
# Fassung 2: kleineres Feld 15 x 15 m gestrichelt. Kein Sichtkegel (Reaktionsspiel). Kein Zweikampf-Baustein (fangen = berühren).
T = P("T", "c", 16, 10, "T")
ERSATZ = [B("s1", 12, 10.6), B("s2", 12, 13.2)]
POS = {"n1": (30, 12), "r11": (40, 18), "n2": (50, 10), "r12": (60, 16), "n3": (70, 12),
       "r13": (32, 38), "n4": (42, 46), "r14": (54, 38)}
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp(pos):
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in pos.items()] + [T]
def baelle(pos): return [B("b" + i[1:], *fu(*pos[i])) for i in pos] + ERSATZ
LINES = [rect(26, 6, 48, 48)]
DIMS = dims(26, 74, 6, 54, "20 m", "20 m")
P1 = {"n1": (35, 12), "r11": (44, 18), "n2": (53, 12), "r12": (62, 18), "r13": (35, 38), "n3": (44, 46), "r14": (53, 38), "n4": (62, 46)}
P2 = {"n1": (35, 15), "r11": (44, 20), "n2": (53, 15), "r12": (62, 20), "r13": (35, 38), "n3": (44, 45), "r14": (53, 38), "n4": (62, 45)}

u = {"title": "Farbe rufen, Fänger wechseln", "code": "UE-520", "kind": "Spielform",
 "focuses": ["Erwärmung", "Umschalten", "Dribbling"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 20,
 "field_size": "20 x 20 m",
 "description": "Team Neon und Team Rot dribbeln gemischt durchs Feld. Ruft der Trainer eine Farbe, lässt dieses Team die Bälle liegen und fängt die anderen, die mit Ball fliehen. Nach zehn Sekunden holt jeder seinen Ball, und es geht weiter. Jeder Fang gibt einen Punkt.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern, die Ecken mit Hütchen markiert.",
  "Verteilen: Zwei Teams in Neon und Rot, jeder Spieler mit Ball, alle gemischt im Feld. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Alle dribbeln locker. Der Trainer ruft eine Farbe. Dieses Team lässt die Bälle sofort liegen und fängt zehn Sekunden lang die anderen, die mit Ball fliehen. Gefangen ist, wer berührt wird.",
  "Wertung/Wechsel: Jeder Fang gibt einen Punkt für das fangende Team. Danach holt jeder seinen Ball, der nächste Ruf kommt. Jüngere: größeres Feld, nur gehen statt sprinten beim Fliehen. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Beim Ruf sofort umschalten", "Fänger: den nächsten Gegner nehmen", "Mit Ball weg vom Fänger, Tempo rein", "Ball eng am Fuß führen"],
 "materials": ["4 Hütchen", "1 Ball pro Spieler", "Leibchen in zwei Farben", "Ersatzbälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Farbe rufen, Fänger wechseln. Zwei Teams dribbeln gemischt, und auf Zuruf wird ein Team zum Fänger. Hier siehst du acht Spieler, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "cones": ecken(26, 6, 48, 48), "goals": [], "players": sp(POS), "balls": baelle(POS),
  "steps": [
   S("Alle dribbeln gemischt", "Alle dribbeln locker durcheinander, Neon und Rot gemischt. Jeder hat seinen Ball.",
     dr("n1", "b1", [33, 20], delay=0.3), dr("r11", "b11", [42, 25], delay=0.3), dr("n2", "b2", [54, 14], delay=0.3),
     dr("r12", "b12", [63, 22], delay=0.3), dr("n3", "b3", [67, 8], delay=0.3), dr("r13", "b13", [36, 42], delay=0.3),
     dr("n4", "b4", [47, 50], delay=0.3), dr("r14", "b14", [57, 32], delay=0.3)),
   S("Ruf Rot: Bälle liegen lassen, jagen", "Der Trainer ruft Rot. Die Roten lassen sofort die Bälle liegen und jagen die anderen. Team Neon flieht mit Ball.",
     mv("r11", [37, 25], delay=2.2), mv("r12", [66, 15], delay=2.2), mv("r13", [43, 49], delay=2.2), mv("r14", [52, 22], delay=2.2),
     dr("n1", "b1", [29, 30], delay=3.4), dr("n3", "b3", [72, 9], delay=3.4), dr("n4", "b4", [56, 52], delay=3.4), dr("n2", "b2", [47, 9], delay=3.4)),
   S("Gefangen: Punkt für Team Rot", "Der Rote erwischt einen in der Ecke. Gefangen, das gibt einen Punkt für Team Rot.",
     mv("r12", [69.5, 11], delay=0.6)),
   S("Zehn Sekunden um, Bälle holen", "Nach zehn Sekunden holt sich jeder Rote seinen Ball, und alle dribbeln weiter. Gleich kommt der nächste Ruf, vielleicht Neon.",
     mv("r11", [42.4, 26.6], delay=0.3), mv("r12", [62.8, 23.4], delay=0.3), mv("r13", [36.6, 43.6], delay=0.3), mv("r14", [57.2, 30.4], delay=0.3))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Hinter den Linien ist man sicher.", "Über die Linie: sicher",
    "Links und rechts gibt es eine Linie. Wer vor dem Fänger mit Ball darüber dribbelt, ist sicher. Die Fänger müssen also schnell den Weg zur Linie zustellen. Nach zehn Sekunden kommen alle zurück in die Mitte.",
    sp(P1), baelle(P1),
    [S("Ruf Neon: Rot flieht zur Linie", "Der Trainer ruft Neon. Jetzt fliehen die Roten mit Ball zur nächsten Linie, Neon lässt die Bälle liegen und jagt.",
       dr("r11", "b11", [27, 16], delay=1.2), dr("r12", "b12", [72, 22], delay=1.2), dr("r13", "b13", [28, 42], delay=1.2),
       dr("r14", "b14", [60, 30], delay=1.2), mv("n1", [30, 12], delay=1.6), mv("n2", [60, 18], delay=1.6),
       mv("n3", [36, 44], delay=1.6), mv("n4", [63, 38], delay=1.6)),
     S("Vor der Linie gefangen: Punkt", "Drei sind hinter der Linie und sicher. Einer schafft es nicht, er wird vorher gefangen. Das gibt einen Punkt für Team Neon.",
       dr("r14", "b14", [64, 26], delay=0.6), mv("n4", [64.5, 29.5], delay=0.8))],
    lines=LINES + [line(32, 6, 32, 54), line(68, 6, 68, 54)], dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Nur noch fünf Sekunden, und das Feld wird kleiner.", "Fünf Sekunden, kleines Feld",
    "Das Feld schrumpft auf 15 mal 15 Meter. Nach dem Ruf hat das fangende Team nur noch fünf Sekunden. Umschalten muss also sofort passieren, ohne einen Schritt zu verschenken. Danach holen alle ihren Ball, und der nächste Ruf kommt gleich.",
    sp(P2), baelle(P2),
    [S("Ruf Neon, nur fünf Sekunden", "Der Trainer ruft Neon. Fünf Sekunden, keine Zeit zum Überlegen. Sofort lassen alle von Neon den Ball liegen und gehen drauf.",
       dr("r11", "b11", [48, 28], delay=1.4), dr("r14", "b14", [58, 31], delay=1.4), dr("r12", "b12", [65, 14], delay=1.4),
       dr("r13", "b13", [34, 32], delay=1.4), mv("n1", [43, 24], delay=2.4), mv("n4", [60, 37], delay=2.4),
       mv("n2", [60, 16], delay=2.4), mv("n3", [37, 36], delay=2.4)),
     S("Gefangen, Punkt, Ball holen", "Zwei erwischt, das gibt zwei Punkte für Team Neon. Dann holt jeder seinen Ball, und weiter geht's.",
       mv("n1", [46.5, 27], delay=0.3), mv("n4", [59, 33.5], delay=0.3), mv("n1", [35, 15], delay=2.4), mv("n4", [62, 45], delay=2.4))],
    lines=LINES + [rect(32, 12, 36, 36, dashed=True)], dims=dims(32, 68, 12, 48, "15 m", "15 m"))]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
