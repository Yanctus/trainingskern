import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# E-Jugend-Spielform (eigene Übung nach Normans Beschreibung, Struktur aus öffentlichen Lehrunterlagen, keine Rohdaten), 11.12.2026.
# Langes Feld QUER 35 x 20 m: x 10.5-87.5 (35 m), y 6.5-50.5 (20 m), 2,2 Einheiten je Meter. Ruhezone 6 m = 13,2 Einheiten in der
# Mitte (x 42.4-55.6), gestrichelt, bemaßt OBEN über dem Feld (y 4). Je zwei Minitore auf den kurzen Seiten (y 17.5 und 39.5).
# Drei Teams zu dritt: Neon (2, 3, 4) startet mit Ball in der Ruhezone, Rot (5, 6, 7) verteidigt links, Blau (8, 9, 10) rechts.
# Trainer unten an der Seitenlinie unter der rechten Hälfte (nicht neben der Zonen-Maßlinie), spielt nach einem Treffer den neuen
# Ball in die Ruhezone (Auftrag: „Neon holt einen neuen Ball“).
# Annahmen: Holt sich das angreifende Team den Ball zurück, bevor der Gegner in der Ruhezone ist, greift es weiter an. Ausball:
# Das Team, das diese Hälfte verteidigt, bekommt den Ball (wie nach einem Ballgewinn). Fassung 2: Wer länger als drei Sekunden in
# der Ruhezone bleibt, verliert den Ball an das Team, das die Seite verteidigt, die er angreifen wollte.
# Kein Sichtkegel (kein Schauen vor dem Pass im Text). Zuruf des Trainers in Fassung 2 mit ruf().
T = P("T", "c", 62, 55.3, "T")
ERSATZ = [B("s1", 65, 55.8), B("s2", 67.5, 55.8)]
X0, X1, Y0, Y1 = 10.5, 87.5, 6.5, 50.5
ZL, ZR = 42.4, 55.6
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def team(i): return {"n": "a", "r": "b", "d": "d"}[i[0]]
def sp(pos, **k):
    d = dict(pos); d.update(k)
    return [P(i, team(i), x, y, i[1:]) for i, (x, y) in d.items()] + [T]
LINES = [rect(X0, Y0, X1 - X0, Y1 - Y0), line(ZL, Y0, ZL, Y1), line(ZR, Y0, ZR, Y1)]
CONES = ecken(X0, Y0, X1 - X0, Y1 - Y0) + [C(ZL, Y0), C(ZR, Y0), C(ZL, Y1), C(ZR, Y1)]
TORE = [{"x": X0, "y": 17.5, "side": "left"}, {"x": X0, "y": 39.5, "side": "left"},
        {"x": X1, "y": 17.5, "side": "right"}, {"x": X1, "y": 39.5, "side": "right"}]
DIMS = dims(X0, X1, Y0, Y1, "35 m", "20 m", rx=95) + [{"x1": ZL, "y1": 4, "x2": ZR, "y2": 4, "text": "6 m"}]
BLAU = {"d8": (70, 13), "d9": (81, 28), "d10": (72, 38)}
POS = {"n2": (44, 22), "n3": (54, 30), "n4": (44, 42), "r5": (22, 12), "r6": (20, 36), "r7": (31, 24), **BLAU}
# Fassung 1: Neon greift links an, Rot verteidigt
POS1 = {"n2": (26, 10), "n3": (32, 30), "n4": (30, 46), "r5": (15, 20), "r6": (19, 37), "r7": (41, 18), **BLAU}

u = {"title": "Drei Teams, eine Ruhezone", "code": "UE-535", "kind": "Spielform",
 "focuses": ["Umschalten", "Zusammenspiel", "Verteidigen"], "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend"],
 "altersbereiche": ["U9-U11"], "duration_minutes": 15, "players_min": 9, "players_max": 9, "field_size": "35 x 20 m",
 "description": "Drei Teams zu dritt auf einem langen Feld, in der Mitte eine Ruhezone, in der niemand angegriffen werden darf. Ein Team startet dort mit Ball und greift eine Seite an, das zweite verteidigt sie, das dritte wartet auf der anderen Seite. Wer trifft, greift sofort die andere Seite an. Wer den Ball erobert, muss erst in die Ruhezone und greift dann die andere Seite an.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 20 Metern, auf jeder kurzen Seite zwei Minitore. In der Mitte eine Ruhezone von sechs Metern, mit gestrichelten Linien markiert.",
  "Verteilen: Drei Teams zu dritt, Team Neon, Team Rot und Team Blau. Neon startet mit Ball in der Ruhezone, Rot verteidigt die linke Hälfte, Blau die rechte. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: In der Ruhezone darf niemand angegriffen werden. Trifft das angreifende Team, spielt der Trainer einen neuen Ball in die Ruhezone, und es greift sofort die andere Seite an. Erobert der Verteidiger den Ball, muss er erst in die Ruhezone und greift dann die andere Seite an. Das Team mit dem Ballverlust will das verhindern und verteidigt danach diese Hälfte. Ausball gilt wie ein Ballgewinn für das verteidigende Team.",
  "Wertung/Wechsel: Jeder Treffer gibt einen Punkt für das Team. Nach fünf Minuten wird zusammengezählt. Jüngere: größeres Feld, breitere Ruhezone. Stärkere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Nach dem Ballgewinn schnell in die Ruhezone", "In der Ruhezone kurz ordnen, dann Tempo", "Ball verloren? Sofort hinterher und stören", "Wer wartet, steht schon richtig"],
 "materials": ["4 Minitore", "8 Hütchen", "Leibchen in drei Farben", "Ersatzbälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Drei Teams, eine Ruhezone. Drei gegen drei, und ein drittes Team wartet schon auf der anderen Seite. In der Ruhezone in der Mitte darf niemand angegriffen werden. Wer trifft, greift sofort die andere Seite an.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(POS),
  "balls": [B("b1", *fu(54, 30)), B("b2", *fu(62, 55.3))] + ERSATZ,
  "steps": [
   S("Neon startet aus der Ruhezone", "Neon hat den Ball in der Ruhezone, dort darf niemand angreifen. Jetzt dribbelt Neon raus nach links, gegen Rot. Team Blau wartet in der anderen Hälfte.",
     dr("n3", "b1", [39, 27], delay=3.4), mv("n2", [32, 10], delay=3.6), mv("n4", [34, 42], delay=3.6), mv("r7", [32.5, 25], delay=4.0)),
   S("Pass nach außen: Punkt", "Ein Pass zum Mitspieler unten, und der schießt ins Tor. Das gibt einen Punkt für Team Neon.",
     ps("b1", fu(34, 42), delay=0.3), ps("b1", [8.8, 40.2], after=True)),
   S("Neuer Ball, andere Seite", "Sofort spielt der Trainer einen neuen Ball in die Ruhezone. Neon holt ihn und greift rechts an, gegen Blau. Rot wartet jetzt in seiner Hälfte.",
     ps("b2", fu(51.4, 41.4), delay=0.3), mv("n3", [51.4, 41.4], delay=0.3), dr("n3", "b2", [63, 36], after=True, delay=1.0),
     mv("n2", [62, 12], delay=3.8), mv("n4", [60, 47], delay=3.8)),
   S("Blau erobert den Ball", "Blau geht dazwischen und nimmt Neon den Ball ab. Jetzt muss Blau erst in die Ruhezone, und Neon will das verhindern.",
     abnehmen("d10", "b2", [60, 26], delay=0.4), mv("n3", [58, 32], delay=3.4), mv("n4", [56, 38], delay=3.6)),
   S("Ruhezone, dann gegen Rot", "Blau ist in der Ruhezone und dort sicher. Dann geht's sofort nach links, gegen Rot. Neon bleibt in dieser Hälfte und verteidigt sie ab jetzt. Trifft Blau, gibt das einen Punkt für Team Blau, und Blau greift wieder die andere Seite an.",
     dr("d10", "b2", [50, 24]), dr("d10", "b2", [42, 20], after=True, delay=0.8),
     mv("d8", [58, 18], delay=2.6), mv("d8", [42, 12], after=True),
     mv("d9", [67, 21], delay=2.6), mv("d9", [46, 34], after=True),
     mv("n2", [67, 15], delay=5.0), mv("n3", [66, 29], delay=5.0), mv("n4", [67, 42], delay=5.0))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Nach dem Ballgewinn sofort raus aus dem Gedränge und in die Ruhezone.", "Raus aus dem Gedränge",
    "Wer den Ball erobert, dribbelt nicht ins Gedränge und sucht nicht gleich den Abschluss. Sofort weg vom Gegner und auf dem kürzesten Weg in die Ruhezone, am besten mit einem Pass zu einem Mitspieler, der schon dort steht. Erst dort ist der Ball sicher.",
    sp(POS1), [B("b1", *fu(32, 30)), B("b2", *fu(62, 55.3))] + ERSATZ,
    [S("Rot erobert den Ball", "Neon greift links an. Der Rote geht dazwischen und nimmt den Ball ab. Gleichzeitig läuft sein Mitspieler sofort in die Ruhezone.",
       dr("n3", "b1", [26, 27], delay=0.6), abnehmen("r5", "b1", [23, 21], delay=2.4), mv("r7", [48.5, 22], delay=4.0)),
     S("Pass in die Ruhezone", "Nicht ins Gedränge dribbeln. Ein schneller Pass in die Ruhezone, und der Ball ist sicher. Von dort greift Rot sofort rechts an, gegen Blau.",
       ps("b1", fu(48.5, 22), delay=1.4), dr("r7", "b1", [62, 24], after=True, delay=1.6), mv("n2", [36, 14], delay=2.0))]),
  V("Steigerung", "Und jetzt die Steigerung: In der Ruhezone darf ein Team höchstens drei Sekunden bleiben.", "Höchstens drei Sekunden",
    "Der Trainer zählt laut mit, sobald ein Team mit Ball in der Ruhezone ist. Bei drei muss es raus sein und angreifen. Wer länger bleibt, verliert den Ball an das Team, das diese Seite verteidigt. So bleibt keine Zeit zum Ausruhen, und das Spiel wird schneller.",
    sp(POS), [B("b1", *fu(54, 30)), B("b2", *fu(62, 55.3))] + ERSATZ,
    [S("Der Trainer zählt mit", "Neon hat den Ball in der Ruhezone. Ab jetzt zählt der Trainer laut: eins, zwei, drei.",
       dr("n3", "b1", [54, 25], delay=0.8), ruf("T", "Eins", delay=2.9, dauer=0.6), ruf("T", "Zwei", delay=3.6, dauer=0.6), ruf("T", "Drei!", delay=4.3)),
     S("Bei drei raus und angreifen", "Bei drei ist Neon schon draußen und greift rechts an, gegen Blau. Blau hat kaum Zeit, sich zu ordnen. Wer zu lange bleibt, verliert den Ball.",
       dr("n3", "b1", [63, 24], delay=0.3), mv("n2", [62, 10], delay=0.4), mv("n4", [61, 46], delay=0.4), mv("d10", [70, 32], delay=1.4))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
