import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Eigene Spielform für die E-Jugend (Norman, 11.12.2026, Beschreibung in anleitung/START_E_SPIELFORMEN.md, keine Rohdaten).
# Feld 20 x 20 m: x 26-74, y 4-52, 2,4 Einheiten je Meter. Minitore oben und unten bei x 38 und 62 (5 m von der Seitenlinie).
# Vier kleine Hütchentore (2 m = 4,8 Einheiten) als Raute um die Mitte (50, 28): oben (y 19) und unten (y 37) waagrecht,
# links (x 40) und rechts (x 60) senkrecht. 3 gegen 3: Neon 2/3/4 greift oben an, Rot 12/13/14 unten. Trainer unten rechts.
# Startplätze so, dass in 3D keine Figur ein Hütchentor verdeckt.
# Grundform: Pass durchs rechte Hütchentor, Mitspieler nimmt dahinter an, Tore offen, Treffer oben rechts (Punkt). Danach holt
# Rot den Ball aus dem Tor und muss selbst erst durch ein Hütchentor. Annahme: Nach einem Treffer spielt das andere Team mit
# dem Ball aus dem Tor weiter (die Beschreibung sagt dazu nichts). Kein Sichtkegel.
FX0, FX1, FY0, FY1 = 26, 74, 4, 52
T = P("T", "c", 90, 46, "T")
ERSATZ = [B("s1", 93, 49.5), B("s2", 88, 50.5)]
POS = {"n2": (30, 30), "n3": (50, 35), "n4": (66, 38), "r12": (50, 9), "r13": (40, 48), "r14": (59, 22)}
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def baelle(): return [B("b1", *fu(*POS["n2"]))] + ERSATZ
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
HTORE = [C(47.6, 19), C(52.4, 19), C(47.6, 37), C(52.4, 37), C(40, 25.6), C(40, 30.4), C(60, 25.6), C(60, 30.4)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + HTORE
TORE = [{"x": 38, "y": FY0, "side": "top"}, {"x": 62, "y": FY0, "side": "top"},
        {"x": 38, "y": FY1, "side": "bottom"}, {"x": 62, "y": FY1, "side": "bottom"}]
DIMS = dims(FX0, FX1, FY0, FY1, "20 m", "20 m")

u = {"title": "Erst Hütchentor, dann Minitor", "code": "UE-528", "kind": "Spielform",
 "focuses": ["Dribbling", "Passspiel", "Zusammenspiel"], "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend"],
 "altersbereiche": ["U9-U11"], "duration_minutes": 15, "players_min": 6, "players_max": 8, "field_size": "20 x 20 m",
 "description": "Drei gegen drei auf vier Minitore, Team Neon greift oben an, Team Rot unten. In der Mitte stehen vier kleine Hütchentore. Die Minitore sind erst offen, wenn das Team am Ball durch ein Hütchentor gedribbelt oder gepasst hat. Dann gibt ein Treffer einen Punkt, und nach jedem Ballverlust beginnt es von vorn.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern, oben und unten je zwei Minitore. In der Mitte vier kleine Hütchentore, je 2 Meter breit, wie eine Raute.",
  "Verteilen: Drei gegen drei, Team Neon greift die Tore oben an, Team Rot die Tore unten. Bei acht Spielern vier gegen vier. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Erst durch ein Hütchentor dribbeln oder passen, beim Pass nimmt ein Mitspieler hinter dem Tor an. Dann sind die Minitore offen. Nach einem Treffer holt sich das andere Team den Ball aus dem Tor und muss selbst erst durch ein Hütchentor.",
  "Wertung/Wechsel: Jeder Treffer bei offenen Toren gibt einen Punkt. Nach jedem Ballverlust sind die Tore wieder zu. Jüngere: breitere Hütchentore. Stärkere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch: Welches Hütchentor ist frei?", "Hinter dem Tor anbieten, nicht davor", "Tore offen? Sofort Richtung Minitor", "Ball weg? Hütchentore zumachen"],
 "materials": ["4 Minitore", "12 Hütchen", "Ersatzbälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Erst Hütchentor, dann Minitor. Drei gegen drei auf vier Minitore, und in der Mitte stehen vier kleine Hütchentore. Erst wenn ein Team durch ein Hütchentor gedribbelt oder gepasst hat, darf es aufs Minitor schießen.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": baelle(), "dims": DIMS,
  "steps": [
   S("Minitore noch zu", "Neon hat den Ball, aber die Minitore sind noch zu. Erst muss der Ball durch eins der Hütchentore in der Mitte.",
     ps("b1", fu(50, 35), delay=1.2), mv("r14", [57, 25], delay=1.4)),
   S("Pass durchs Hütchentor", "Rechts läuft ein Mitspieler hinter das Hütchentor. Der Pass geht hindurch, und er nimmt an. Jetzt sind die Minitore offen.",
     mv("n4", [68, 27]), mv("n4", [68, 20], after=True), ps("b1", fu(68, 20), after=True), mv("r14", [62, 19], delay=1.6)),
   S("Tore offen, Treffer: Punkt", "Er zieht nach oben und schießt ins Minitor. Das gibt einen Punkt für Team Neon.",
     dr("n4", "b1", [66, 12]), ps("b1", [62, 3], after=True), mv("r12", [57, 8], delay=0.4)),
   S("Rot startet von vorn", "Jetzt holt sich Rot den Ball aus dem Tor. Auch Rot muss erst durch ein Hütchentor, bevor die Tore unten offen sind. Und nach jedem Ballverlust geht's wieder von vorn los.",
     mv("r12", [61.4, 5.4]), dr("r12", "b1", [50, 12], after=True), dr("r12", "b1", [50, 25], after=True),
     mv("n3", [44, 33], delay=2.4))]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Wer vor dem Abschluss durch zwei verschiedene Hütchentore kommt, dessen Treffer zählt doppelt.", "Zwei Hütchentore, doppelt",
    "Ein Hütchentor öffnet die Minitore wie gewohnt. Schafft das Team vor dem Abschluss zwei verschiedene Hütchentore, zählt der Treffer doppelt. Das Team entscheidet selbst, ob es schnell schießt oder noch ein Tor mitnimmt.",
    sp(), baelle(),
    [S("Erstes Hütchentor links", "Neon dribbelt links durchs Hütchentor. Die Minitore sind jetzt offen, aber er will noch eins mehr.",
       dr("n2", "b1", [34, 28]), dr("n2", "b1", [46, 28], after=True), mv("r13", [37, 38], delay=0.6)),
     S("Zweites Tor, Treffer: doppelt", "Gleich weiter durchs Hütchentor oben, und dann Schuss. Zwei verschiedene Hütchentore, das gibt zwei Punkte für Team Neon.",
       dr("n2", "b1", [50, 24]), dr("n2", "b1", [50, 14], after=True), ps("b1", [38, 3], after=True), mv("r12", [55, 11], delay=0.8))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Nur ein Pass durchs Hütchentor öffnet die Minitore. Dribbeln reicht nicht mehr.", "Nur ein Pass öffnet",
    "Durch ein Hütchentor dribbeln öffnet die Minitore nicht mehr. Der Ball muss durch ein Hütchentor gepasst werden, und ein Mitspieler nimmt dahinter an. Wer den Ball hat, braucht also einen Mitspieler, der sich hinter einem freien Tor anbietet.",
    sp(), baelle(),
    [S("Gedribbelt: Tore bleiben zu", "Neon dribbelt links durchs Hütchentor. Das zählt jetzt nicht, die Minitore bleiben zu.",
       dr("n2", "b1", [34, 28]), dr("n2", "b1", [46, 28], after=True), mv("r13", [37, 38], delay=0.6)),
     S("Pass durchs Tor, Treffer: Punkt", "Rechts bietet sich ein Mitspieler hinter dem Hütchentor an. Der Pass geht hindurch, die Tore sind offen, und er trifft. Das gibt einen Punkt für Team Neon.",
       mv("n4", [68, 27]), ps("b1", fu(68, 27), after=True), dr("n4", "b1", [66, 12], after=True), ps("b1", [62, 3], after=True),
       mv("r14", [62, 17], delay=1.8))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
