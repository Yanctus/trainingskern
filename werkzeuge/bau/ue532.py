import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# E-Jugend-Spielform (eigene Übung nach Normans Beschreibung, Struktur aus öffentlichen Lehrunterlagen, keine Rohdaten), 11.12.2026.
# Funino-Grundfeld 25 x 20 m HOCHKANT: x 30.8-69.2 (20 m), y 4-52 (25 m), 1,92 Einheiten je Meter.
# Schusszonen 6 m = 11,52 Einheiten: gestrichelte Linien bei y 15.52 und 40.48; bemaßt wird nur die obere (links, x 25.8).
# Minitore je Grundlinie bei einem Viertel und drei Vierteln der Breite (x 40.4 und 59.6). Neon (2, 3, 4) greift oben an,
# Rot (5, 6, 7) unten. Trainer unten links (nicht neben der Zonen-Maßlinie).
# Annahme zur Regel: Es wartet immer nur einer. Wer trifft, geht hinter die eigene Grundlinie (Neon unten, Rot oben), und wer
# gerade gewartet hat, kommt wieder rein (das deckt auch den Treffer in Unterzahl ab). Nach einem Treffer dribbelt das Team an,
# das ihn kassiert hat, von seiner Grundlinie aus. Kein Sichtkegel (kein Schauen vor dem Pass im Text).
T = P("T", "c", 21, 47, "T")
ERSATZ = [B("s1", 18.5, 51.2), B("s2", 21.5, 52.2)]
X0, X1, Y0, Y1 = 30.8, 69.2, 4, 52
ZO, ZU = 15.52, 40.48
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def team(i): return {"n": "a", "r": "b"}[i[0]]
def sp(pos, **k):
    d = dict(pos); d.update(k)
    return [P(i, team(i), x, y, i[1:]) for i, (x, y) in d.items()] + [T]
LINES = [rect(X0, Y0, round(X1 - X0, 2), Y1 - Y0), line(X0, ZO, X1, ZO), line(X0, ZU, X1, ZU)]
CONES = ecken(X0, Y0, round(X1 - X0, 2), Y1 - Y0) + [C(X0, ZO), C(X1, ZO), C(X0, ZU), C(X1, ZU)]
TORE = [{"x": 40.4, "y": Y0, "side": "top"}, {"x": 59.6, "y": Y0, "side": "top"},
        {"x": 40.4, "y": Y1, "side": "bottom"}, {"x": 59.6, "y": Y1, "side": "bottom"}]
DIMS = dims(X0, X1, Y0, Y1, "20 m", "25 m") + [{"x1": 25.8, "y1": Y0, "x2": 25.8, "y2": ZO, "text": "6 m"}]
WARTE = (70.5, 55.5)  # hinter der unteren Grundlinie (Neon), neben dem Tor unten rechts
POS = {"r5": (37, 10), "r6": (56, 9), "r7": (46.5, 22), "n2": (35, 30), "n3": (50, 38), "n4": (63, 25)}
# Fassung 1: Neon zu zweit, der Wartende hinter der unteren Grundlinie, Rot greift an
POS1 = {"r5": (38, 29), "r6": (52, 26), "r7": (63, 31), "n2": (39, 46), "n3": (49, 42.5), "n4": WARTE}
# Fassung 2: vier gegen vier
POS2 = {"r5": (34, 9), "r6": (51, 8), "r9": (66, 11), "r7": (42.5, 25), "n2": (34, 27), "n8": (57, 25), "n3": (46, 42), "n4": (66, 41.5)}

u = {"title": "Wer trifft, macht Pause", "code": "UE-532", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Umschalten", "Verteidigen"], "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend"],
 "altersbereiche": ["U9-U11"], "duration_minutes": 15, "players_min": 6, "players_max": 8, "field_size": "25 x 20 m",
 "description": "Funino, also drei gegen drei auf vier Minitore. Wer trifft, geht sofort hinter die eigene Grundlinie und macht Pause, sein Team spielt zu zweit gegen drei. Trifft der Gegner, darf er wieder rein, und dafür geht dessen Torschütze raus. So lernt das Team in Führung, auch in Unterzahl gut zu verteidigen.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 20 Metern, an jeder Grundlinie zwei Minitore nahe den Ecken. Sechs Meter vor jeder Grundlinie eine gestrichelte Linie, bis dahin reicht die Schusszone.",
  "Verteilen: Drei gegen drei ohne Torwart. Team Neon greift die beiden Tore oben an, Team Rot die beiden unten. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Ein Tor zählt nur aus der Schusszone. Wer trifft, geht sofort hinter die eigene Grundlinie und wartet, sein Team spielt in Unterzahl. Es wartet immer nur einer: Fällt das nächste Tor, kommt der Wartende wieder rein, und der neue Torschütze geht raus. Nach einem Treffer dribbelt der Gegner von seiner Grundlinie an, nach einem Ausball dribbelt der Gegner ein.",
  "Wertung/Wechsel: Jeder Treffer gibt einen Punkt. Nach vier Minuten neue Teams. Jüngere: größeres Feld. Stärkere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Zu zweit eng zusammen, die Mitte zu", "In Überzahl den freien Mitspieler finden", "Erst in die Schusszone, dann schießen", "Nach dem Treffer schnell raus, nicht trödeln"],
 "materials": ["4 Minitore", "8 Hütchen", "Leibchen in zwei Farben", "Ersatzbälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Wer trifft, macht Pause. Funino, also drei gegen drei auf vier Minitore. Wer trifft, geht hinter die eigene Grundlinie und wartet. Sein Team spielt dann zu zweit gegen drei, bis der Gegner trifft.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(POS), "balls": [B("b1", *fu(50, 38))] + ERSATZ,
  "steps": [
   S("Neon spielt in die Schusszone", "Team Neon greift nach oben an. Der Ballführende dribbelt an, rechts startet sein Mitspieler in die Schusszone, und der Pass kommt genau in den Lauf.",
     dr("n3", "b1", [49, 30], delay=1.8), mv("r7", [46, 25], delay=2.2), mv("n4", [64, 13], delay=3.6), mv("r6", [56.5, 7.5], delay=4.0),
     ps("b1", fu(64, 13), delay=6.0)),
   S("Schuss aus der Schusszone: Punkt", "Er schießt aus der Schusszone ins Tor. Das gibt einen Punkt für Team Neon. Und jetzt macht er Pause.",
     ps("b1", [60.5, 3.2])),
   S("Torschütze geht raus, Rot dribbelt an", "Sofort läuft der Torschütze außen herum hinter die eigene Grundlinie, nach unten. Rot holt den Ball und dribbelt von oben an. Die zwei von Neon laufen zurück.",
     mv("n4", [73.5, 12], delay=0.2), mv("n4", [73.5, 48], after=True), mv("n4", list(WARTE), after=True),
     mv("r6", [59.9, 2.6], delay=4.6), dr("r6", "b1", [55, 16], after=True),
     mv("n3", [50, 38], delay=6.6), mv("n2", [39, 40], delay=6.6)),
   S("Zwei gegen drei", "Jetzt heißt es zwei gegen drei. Der Rote dribbelt durch die Mitte auf die Abwehr zu, rechts läuft sein Mitspieler frei in die Schusszone. Zu zweit kann Neon nicht alle decken, und der Pass kommt.",
     dr("r6", "b1", [53, 30], delay=1.9), mv("n3", [50.5, 35.5], delay=2.3), mv("r5", [36, 31], delay=2.2), mv("n2", [38, 37], delay=2.6),
     mv("r7", [63, 43], delay=5.0), ps("b1", fu(63, 43), delay=9.0)),
   S("Rot trifft: Punkt, Wechsel", "Der Rote schießt aus der Schusszone ins Tor. Das gibt einen Punkt für Team Rot. Jetzt darf der Wartende von Neon wieder rein und holt sich den Ball. Dafür macht der rote Torschütze Pause, hinter seiner Grundlinie oben.",
     ps("b1", [60.5, 54.2]),
     mv("n4", [59.9, 53.6], delay=4.8), dr("n4", "b1", [64, 46.5], after=True),
     mv("r7", [73.5, 44], delay=8.6), mv("r7", [73.5, 8], after=True), mv("r7", [70.5, 1.8], after=True))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Tore in Unterzahl zählen doppelt.", "Unterzahl-Treffer doppelt",
    "Wer gerade zu zweit spielt, bekommt für einen Treffer zwei Punkte. Das macht Mut, in Unterzahl nach dem Ballgewinn schnell nach vorn zu gehen. Auch hier gilt: Wer trifft, macht Pause, und der Wartende kommt wieder rein.",
    sp(POS1), [B("b1", *fu(52, 26))] + ERSATZ,
    [S("In Unterzahl den Ball erobern", "Neon ist zu zweit, einer wartet hinter der Grundlinie. Der Rote dribbelt an, und der Neon-Spieler in der Mitte nimmt ihm den Ball ab. Sofort geht's nach vorn.",
       dr("r6", "b1", [50, 35], delay=3.2), abnehmen("n3", "b1", [45, 30], delay=4.9)),
     S("Treffer in Unterzahl: zwei Punkte", "Er dribbelt bis in die Schusszone und trifft. Das gibt zwei Punkte für Team Neon. Jetzt macht er Pause, und der Wartende kommt wieder rein.",
       dr("n3", "b1", [44, 14]), ps("b1", [41, 3.2], after=True),
       mv("n4", [72.5, 49], delay=5.4), mv("n4", [64, 46], after=True),
       mv("n3", [28, 20], delay=5.0), mv("n3", [28, 50], after=True), mv("n3", [29.5, 55.5], after=True))],
    ),
  V("Steigerung", "Und jetzt die zweite Steigerung: Vier gegen vier auf demselben Feld.", "Vier gegen vier",
    "Mit acht Spielern geht's vier gegen vier. Wer trifft, geht wie gewohnt raus, dann heißt es drei gegen vier. Das Feld bleibt gleich groß, also wird es enger, und die Pässe müssen schneller kommen.",
    sp(POS2), [B("b1", *fu(46, 42))] + ERSATZ,
    [S("Vier gegen vier: Punkt", "Vier gegen vier. Rechts startet ein Neon-Spieler in die Schusszone, der Pass kommt, und er trifft. Das gibt einen Punkt für Team Neon.",
       mv("n8", [58, 14], delay=1.0), ps("b1", fu(58, 14), delay=3.2), ps("b1", [60, 3.2], after=True)),
     S("Pause, jetzt drei gegen vier", "Er läuft außen herum hinter die eigene Grundlinie und wartet. Rot holt den Ball und dribbelt an, jetzt sind es drei gegen vier.",
       mv("n8", [73, 20], delay=0.2), mv("n8", [73, 48], after=True), mv("n8", list(WARTE), after=True),
       mv("r6", [59.4, 2.6], delay=3.6), dr("r6", "b1", [54, 16], after=True))],
    )]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
