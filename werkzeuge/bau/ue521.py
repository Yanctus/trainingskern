import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Neues Aufwärmen (Auftrag START_AUFWAERMEN.md, kein Original). 20 x 15 m, LANGES FELD QUER (x 20-80, y 8-53, 3 Einheiten je Meter).
# Mittellinie senkrecht (gestrichelt), Linie von Team Neon links, von Team Rot rechts. Drei Paare gezeigt.
# Abweichung: Partner stehen 8,4 Einheiten (knapp drei Meter) auseinander statt zwei Metern, sonst verdecken sie sich in 3D;
# im Text daher „zwei, drei Meter“. Trainer oben links außen mit zwei Ersatzbällen.
# Kein Sichtkegel (Reaktionsspiel). Kein Zweikampf-Baustein (fangen = berühren). Fassung 1: Umdrehen mit drehen().
T = P("T", "c", 8, 4, "T")
ERSATZ = [B("s1", 3.5, 4.6), B("s2", 3.5, 7.2)]
Y = {"1": 14, "2": 30.5, "3": 47}
POS = {"n1": (45.8, 14), "n2": (45.8, 30.5), "n3": (45.8, 47), "r11": (54.2, 14), "r12": (54.2, 30.5), "r13": (54.2, 47)}
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp(): return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in POS.items()] + [T]
BAELLE = [B("b" + i[1:], *fu(*POS[i])) for i in POS] + ERSATZ
LINES = [rect(20, 8, 60, 45), line(50, 8, 50, 53)]
DIMS = dims(20, 80, 8, 53, "20 m", "15 m")

u = {"title": "Tag und Nacht mit Ball", "code": "UE-521", "kind": "Spielform",
 "focuses": ["Erwärmung", "Umschalten", "Schnelligkeit"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 6, "players_max": 20,
 "field_size": "20 x 15 m",
 "description": "Paare stehen sich an der Mittellinie gegenüber, jeder mit Ball. Der Trainer ruft Neon oder Rot. Das gerufene Team dribbelt hinter seine Linie, das andere lässt den Ball liegen und will fangen. Jeder Fang gibt einen Punkt.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 15 Metern mit Mittellinie. Die Linie von Team Neon ist auf der einen Seite, die von Team Rot auf der anderen.",
  "Verteilen: Paare aus Neon und Rot stehen sich an der Mittellinie gegenüber, zwei, drei Meter Abstand, jeder mit Ball. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Der Trainer ruft Neon oder Rot. Das gerufene Team dribbelt so schnell wie möglich hinter die eigene Linie. Der Partner lässt seinen Ball liegen und will ihn vorher fangen, also berühren.",
  "Wertung/Wechsel: Jeder Fang gibt einen Punkt. Danach zurück zur Mittellinie, neuer Ruf. Nach ein paar Rufen neue Paare. Jüngere: mehr Abstand zum Partner. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Beim Ruf sofort reagieren", "Erster Kontakt weg vom Partner", "Fänger: Ball liegen lassen, sofort Tempo", "Mit Tempo hinter die Linie, nicht abbremsen"],
 "materials": ["6 Hütchen", "1 Ball pro Spieler", "Leibchen in zwei Farben", "Ersatzbälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Tag und Nacht mit Ball. Ein Reaktionsspiel zu zweit. Auf den Ruf flieht einer mit Ball, und sein Partner will ihn fangen. Hier siehst du drei Paare, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "cones": ecken(20, 8, 60, 45) + [C(50, 8), C(50, 53)], "goals": [], "players": sp(), "balls": BAELLE,
  "steps": [
   S("Paare an der Mittellinie", "Die Paare stehen sich an der Mittellinie gegenüber, jeder mit Ball. Links ist die Linie von Team Neon, rechts die von Team Rot. Alle tippen den Ball locker mit der Sohle an.",
     *[dr(i, "b" + i[1:], [round(POS[i][0] + (-1.6 if i[0] == "n" else 1.6), 1), POS[i][1]], delay=7.4) for i in POS],
     *[dr(i, "b" + i[1:], list(POS[i]), delay=8.6) for i in POS]),
   S("Ruf Neon: weg zur Linie, Rot jagt", "Der Trainer ruft Neon. Team Neon dribbelt mit Tempo zur eigenen Linie. Die Roten lassen den Ball liegen und jagen hinterher.",
     dr("n1", "b1", [15, 14], delay=1.6), dr("n2", "b2", [28, 30.5], delay=1.6), dr("n3", "b3", [15, 47], delay=1.6),
     mv("r11", [24, 14], delay=2.6), mv("r12", [32, 31.5], delay=2.6), mv("r13", [25, 47], delay=2.6)),
   S("Gefangen vor der Linie: Punkt", "Zwei sind sicher hinter der Linie. Den in der Mitte erwischt sein Partner kurz davor. Gefangen, das gibt einen Punkt für Team Rot.",
     dr("n2", "b2", [23, 30], delay=1.6), mv("r12", [26, 31.5], delay=1.7)),
   S("Zurück zur Mitte, nächster Ruf", "Alle gehen locker zurück an die Mittellinie und holen sich ihren Ball. Dann kommt der nächste Ruf.",
     dr("n1", "b1", [45.8, 14], delay=0.3), dr("n2", "b2", [45.8, 30.5], delay=0.3), dr("n3", "b3", [45.8, 47], delay=0.3),
     mv("r11", [54.2, 14], delay=0.6), mv("r12", [54.2, 30.5], delay=0.6), mv("r13", [54.2, 47], delay=0.6))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Der Start kommt aus einer anderen Haltung, zum Beispiel mit dem Rücken zum Partner.", "Start mit Rücken zum Partner",
    "Die Paare starten jetzt aus anderen Haltungen: im Sitzen, im Liegen oder mit dem Rücken zum Partner. Auf den Ruf geht es blitzschnell los, die Fänger müssen sich erst umdrehen. Wer flieht, nimmt den Ball sofort mit.",
    sp(), BAELLE,
    [S("Rücken zum Partner, Neon dreht um", "Alle stehen mit dem Rücken zum Partner. Der Trainer ruft Rot. Die Fänger von Team Neon drehen sich blitzschnell um.",
       *[drehen(i, [60, POS[i][1]], delay=3.4) for i in POS if i[0] == "n"]),
     S("Rot flieht, ein Fang: Punkt", "Rot dribbelt zur eigenen Linie, Neon lässt den Ball liegen und jagt. Einer wird vorher gefangen. Das gibt einen Punkt für Team Neon.",
       dr("r11", "b11", [85, 14], delay=0.3), dr("r12", "b12", [70, 30.5], delay=0.3), dr("r13", "b13", [85, 47], delay=0.3),
       mv("n1", [76, 14], delay=1.2), mv("n2", [67.5, 31.5], delay=1.2), mv("n3", [75, 47], delay=1.2))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Die Fänger dribbeln auch mit Ball.", "Fänger auch mit Ball",
    "Jetzt behalten auch die Fänger ihren Ball. Sie dribbeln hinterher und müssen fangen, ohne den Ball zu verlieren. Ein Fang zählt nur mit Ball am Fuß. So wird die Ballführung bei hohem Tempo geschult.",
    sp(), BAELLE,
    [S("Ruf Rot: beide mit Ball", "Der Trainer ruft Rot. Rot dribbelt zur Linie, und die Fänger von Neon dribbeln mit Ball hinterher.",
       dr("r11", "b11", [85, 14], delay=1.6), dr("r12", "b12", [70, 30.5], delay=1.6), dr("r13", "b13", [85, 47], delay=1.6),
       dr("n1", "b1", [74, 14], delay=2.2), dr("n2", "b2", [64, 30.5], delay=2.2), dr("n3", "b3", [73, 47], delay=2.2)),
     S("Fang mit Ball am Fuß: Punkt", "In der Mitte reicht es. Der Fänger berührt ihn und hat den Ball noch am Fuß. Das gibt einen Punkt für Team Neon.",
       dr("r12", "b12", [76, 30.5], delay=0.3), dr("n2", "b2", [72.5, 32], delay=0.5))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
