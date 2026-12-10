import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung, kein Original, Stand 10.12.2026). Alle Altersstufen. Gassen 10 x 6 m, zwei Gassen gezeigt, quer gelegt
# (3 Einheiten je Meter): Gasse eins x 35-65, y 6-24, Gasse zwei x 35-65, y 32-50, Mittellinie jeder Gasse gestrichelt (x 50).
# Je Gasse ein Paar: Angreifer Neon mit Ball an der Mittellinie, Verteidiger Rot gegenüber, Endlinie hinter dem Verteidiger
# (rechts). Annahme: Nach drei Versuchen greift Rot von der Mitte auf die andere Endlinie an (so wird die ganze Gasse genutzt).
# Fassung 1: Der Verteidiger darf den Ball spielen (spitzeln in Gasse eins). Fassung 2 (Ältere): beide Endlinien zählen,
# der Verteidiger steht dem Angreifer quer gegenüber, Finte Pflicht (Annahme zur Auslegung von „links und rechts“).
# Kein Sichtkegel. Zweikampf: spitzeln() in Fassung 1.
T = P("T", "c", 20, 28, "T")
ERSATZ = [B("s1", 23.5, 28.5), B("s2", 16.5, 28.5)]
G = [(35, 6), (35, 32)]          # linke obere Ecke der Gassen
LINES = [rect(x, y, 30, 18) for x, y in G] + [line(50, y, 50, y + 18) for x, y in G]
CONES = [c for x, y in G for c in ecken(x, y, 30, 18)] + [C(50, y) for x, y in G] + [C(50, y + 18) for x, y in G]
DIMS = dims(35, 65, 32, 50, "10 m", "6 m", rx=73)
POS = {"n2": (47, 15), "r12": (57, 15), "n3": (47, 41), "r13": (57, 41)}
POS2 = {"n2": (46, 20), "r12": (54.5, 9), "n3": (46, 46), "r13": (54.5, 35)}
def sp(pos=POS): return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in pos.items()] + [T]
def bl0(pos=POS): return [B("b2", round(pos["n2"][0] + 0.6, 1), round(pos["n2"][1] + 0.6, 1)), B("b3", round(pos["n3"][0] + 0.6, 1), round(pos["n3"][1] + 0.6, 1))] + ERSATZ
END = 65 - 2.2   # so liegt der Ball nach dem Dribbling genau auf der Endlinie

u = {"title": "Touchdown zu zweit", "code": "UE-497", "kind": "Spielform",
 "focuses": ["Erwärmung", "1 gegen 1", "Dribbling"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 4, "players_max": 20,
 "field_size": "Gassen 10 x 6 m",
 "description": "Paare spielen in Gassen nebeneinander eins gegen eins. Der Angreifer startet mit Ball an der Mittellinie und will den Ball auf der Endlinie hinter dem Verteidiger stoppen, das ist ein Touchdown. Der Verteidiger spiegelt ihn erst nur, mit halbem Tempo. Nach drei Versuchen tauschen die Rollen.",
 "organisation": ["Aufbauen: Gassen von 10 mal 6 Metern nebeneinander, mit Hütchen an den Ecken und an der Mittellinie.",
  "Verteilen: In jeder Gasse ein Paar. Der Angreifer von Team Neon steht mit Ball an der Mittellinie, der Verteidiger von Team Rot ihm gegenüber. Hier siehst du zwei Gassen, es dürfen gern mehr sein. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Der Angreifer dribbelt los und will den Ball auf der Endlinie hinter dem Verteidiger stoppen. Der Verteidiger spiegelt nur seine Bewegung und geht nicht an den Ball, erst mit halbem Tempo, dann etwas schneller.",
  "Wertung/Wechsel: Ein Touchdown gibt einen Punkt. Nach drei Versuchen tauschen die Rollen, und Rot greift von der Mitte auf die andere Endlinie an. Jüngere: breitere Gassen. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Auf den Verteidiger zu, dann Tempo", "Finte, und weg zur anderen Seite", "Ball nah am Fuß, kurz vor der Linie Sohle drauf", "Verteidiger: seitlich, Füße nicht kreuzen"],
 "materials": ["12 Hütchen für zwei Gassen", "1 Ball pro Paar"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Touchdown zu zweit. Eins gegen eins in einer Gasse. Wer den Ball auf der Endlinie hinter dem Verteidiger stoppt, macht einen Touchdown. Hier siehst du zwei Gassen, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "cones": CONES, "players": sp(), "balls": bl0(), "dims": DIMS,
  "steps": [
   S("Halbes Tempo, der Verteidiger spiegelt", "Der Angreifer dribbelt an der Mittellinie los, erst mit halbem Tempo. Der Verteidiger geht nicht an den Ball, er spiegelt nur jede Bewegung.",
     dr("n2", "b2", [51, 11], delay=1.0), mv("r12", [58, 10], delay=1.4), dr("n3", "b3", [51, 45], delay=1.0), mv("r13", [58, 46], delay=1.4)),
   S("Antäuschen, dann vorbei", "Jetzt kommt die Finte. Kurz antäuschen, dann geht's auf die andere Seite am Verteidiger vorbei. Der kommt einen Schritt zu spät.",
     dr("n2", "b2", [55, 20], delay=0.8), mv("r12", [60, 16], delay=1.3), dr("n3", "b3", [55, 36], delay=0.8), mv("r13", [60, 40], delay=1.3)),
   S("Touchdown: Punkt, später Rollentausch", "Weiter bis zur Endlinie, und dort Sohle drauf. Touchdown, das gibt einen Punkt für Team Neon. Dann zurück zur Mitte, und nach drei Versuchen tauschen die Rollen.",
     dr("n2", "b2", [END, 19], delay=0.4), mv("r12", [62, 14], delay=0.6), dr("n3", "b3", [END, 36], delay=0.4), mv("r13", [62, 41], delay=0.6))]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Der Verteidiger darf jetzt an den Ball.", "Verteidiger spielt mit",
    "Der Verteidiger spiegelt nicht mehr nur, er darf den Ball spielen. Spitzelt er ihn weg oder aus der Gasse, gibt es keinen Punkt, und der nächste Versuch startet an der Mittellinie. Der Angreifer braucht jetzt eine echte Finte und Tempo.",
    sp(), bl0(),
    [S("Der Verteidiger geht drauf", "Oben geht der Verteidiger drauf und spitzelt den Ball aus der Gasse. Kein Punkt. Unten täuscht der Angreifer an und geht vorbei.",
       dr("n2", "b2", [52, 12], delay=0.6), spitzeln("r12", "b2", [55, 2], delay=1.4), dr("n3", "b3", [52, 45], delay=0.6), dr("n3", "b3", [56, 36], after=True), mv("r13", [59, 44], delay=1.8)),
     S("Touchdown unten, neuer Versuch oben", "Unten liegt der Ball auf der Endlinie. Touchdown, das gibt einen Punkt für Team Neon. Oben holt der Angreifer den Ball, und es geht von der Mitte neu los.",
       dr("n3", "b3", [END, 36], delay=0.4), mv("r13", [62, 41], delay=0.6), mv("n2", [54.4, 4], delay=0.8))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Beide Endlinien zählen. Der Angreifer wählt die Seite, und ohne Finte zählt nichts.", "Zwei Endlinien, mit Finte",
    "Jetzt zählen die Endlinien auf beiden Seiten der Gasse. Der Verteidiger steht dem Angreifer in der Mitte gegenüber. Der Angreifer täuscht eine Seite an und dribbelt zur anderen Endlinie. Ein Touchdown ohne Finte zählt nicht.",
    sp(POS2), bl0(POS2),
    [S("Finte zur einen Seite", "Oben täuscht der Angreifer nach rechts an, unten nach links. Beide Verteidiger gehen mit.",
       dr("n2", "b2", [51, 18], delay=0.6), mv("r12", [58, 12], delay=1.0), dr("n3", "b3", [41, 44], delay=0.6), mv("r13", [47, 38], delay=1.0)),
     S("Andere Seite: Touchdown", "Und dann geht's blitzschnell zur anderen Endlinie. Touchdown, das gibt einen Punkt für Team Neon. Nach drei Versuchen tauschen die Rollen.",
       dr("n2", "b2", [37.2, 17], delay=0.4), mv("r12", [48, 11], delay=0.9), dr("n3", "b3", [END, 42], delay=0.4), mv("r13", [56, 39], delay=0.9))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
