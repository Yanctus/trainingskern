import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 29-P11 (U18+, Woche 21 Phase 2). Ballbesitz im Sechseck: sieben gegen sieben innen, ein drittes Team mit sieben Springern
# (sechs außen an den Seiten des Sechsecks, einer in der Mitte). Fläche 40 x 40 Yards (= 37 m, gerundet 35 x 35 m).
# Ausrichtung wie im PDF (flache Seiten oben und unten). Das Feld ist in der Breite gestreckt (etwa 1,3-fach), sonst
# reicht der 3D-Abstand für so viele Figuren nicht.
# Seit 10.12.2026 ALLE 21 Spieler auf der Tafel (sieben gegen sieben plus sieben Springer) mit massstab "gross"
# (Figuren 0,72-mal so groß, 3D-Abstand |dx| >= 5,9 oder |dy| >= 11,2). Vorher stand nur vier gegen vier auf der Tafel. Team Neon = PDF gelb, Team Rot = PDF hellblau, Springer = PDF dunkelblau (team "t").
# Die Nummern sind keine Positionen (Ballbesitzspiel): im Text nach Rolle und Ort („der Springer oben“, „der Freie“).
# Ein Trainer statt zwei, unten links neben der Fläche (wie im PDF).
# Ablauf nach PDF, Ton und Übersicht: fünf Pässe am Stück = ein Punkt, Springer außen spielen direkt, nach fünf Minuten
# wechselt das Team von außen nach innen. Die Pässe der Grundform nach der PDF-Skizze (in die Mitte zum Springer,
# raus zum Springer außen, wieder rein).
# Fassungen: Progression 1 (je drei Außenspieler gehören zu einem Team, wer rausspielt, tauscht mit ihm den Platz) und
# Progression 2 (Minitore in den Ecken, nach zwei direkten Pässen durch je ein Paar Gegner darf man abschließen).
# Sichtkegel: „Continuous scanning“ und „scan to check spaces“ im Original. Annehmen und Aufdrehen beim Freien (Grundform
# Schritt 2-3), Blick vor dem Pass beim Spieler, der den fünften Pass spielt, in Fassung 1 beim Passgeber nach außen.
# Fassung 2: Minitore in den Ecken innerhalb der Fläche; der Springer der Mitte steht dort seitlich, damit die zwei Paare
# von Rot frei zu sehen sind.
# Kein Zweikampf (der Ballgewinn wird nur erwähnt). Keine Dublette: UE-316 (Ausbruch nach fünf Pässen), UE-211.
FX0, FX1, FY0, FY1 = 17, 83, 2, 52
T = P("T", "c", 10, 55.3, "T")
ERSATZ = [B("s1", 13.5, 55.8), B("s2", 16, 55.8)]
HEX = [(20, 27.5), (37, 6), (63, 6), (80, 27.5), (63, 49), (37, 49)]
OUT = {"k1": (50, 3.5), "k6": (79, 11), "k5": (79, 44), "k4": (50, 50.5), "k3": (21, 44), "k2": (21, 11)}
POS = {**OUT, "k7": (50, 27.5),
       "n2": (31, 20), "r12": (40, 20), "n3": (60, 20), "r13": (69, 20),
       "r14": (31, 35.5), "n4": (40, 35.5), "r15": (60, 35.5), "n5": (69, 35.5),
       **(INNEN3 := {"n9": (25, 27.5), "n10": (36.5, 8), "n11": (42, 47), "r19": (62, 8.5), "r20": (75, 27.5), "r21": (50, 39)})}
def team(i): return {"n": "a", "r": "b", "k": "t"}[i[0]]
def sp(pos=None, **k):
    d = dict(pos or POS); d.update(k)
    return [P(i, team(i), x, y, "F" if i[0] == "k" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, pos=None):
    x, y = (pos or POS)[p] if isinstance(p, str) else p
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)] + [line(*HEX[i], *HEX[(i + 1) % 6], dashed=False) for i in range(6)]
CONES = [C(x, y) for x, y in HEX]
DIMS = dims(FX0, FX1, FY0, FY1, "35 m", "35 m", rx=90)
# Grundform
N2 = (30, 15.5)        # dorthin läuft sich der Freie links oben frei
# Fassung 1: jeder Springer außen gehört zu einem Team
POS1 = {"n6": (50, 3.5), "r16": (79, 11), "n7": (79, 44), "r17": (50, 50.5), "n8": (21, 44), "r18": (21, 11), "k7": (50, 27.5),
        "n2": (31, 20), "r12": (40, 20), "n3": (60, 20), "r13": (69, 20),
        "r14": (31, 35.5), "n4": (40, 35.5), "r15": (60, 35.5), "n5": (69, 35.5), **INNEN3}
REIN = (71, 29)        # dorthin dribbelt der Außenspieler nach dem Tausch
# Fassung 2: zwei Paare von Rot, Minitore in den Ecken
POS2 = {**OUT, "k7": (31, 44),
        "n4": (30, 27.5), "r12": (40, 19.5), "r14": (40, 35.5), "n3": (50, 27.5),
        "r13": (60, 19.5), "r15": (60, 35.5), "n5": (70, 27.5), "n2": (69, 44),
        "n9": (40, 8), "n10": (60, 8), "n11": (60, 47), "r19": (50, 15.5), "r20": (50, 39), "r21": (40, 47)}
MINI = [{"x": 26, "y": FY0 + 3, "side": "top"}, {"x": 74, "y": FY0 + 3, "side": "top"},
        {"x": 26, "y": FY1 - 3, "side": "bottom"}, {"x": 74, "y": FY1 - 3, "side": "bottom"}]
ABSCHLUSS = (71, 14)

u = {"title": "Fünf Pässe im Sechseck", "code": "UE-455", "kind": "Spielform",
 "focuses": ["Passspiel", "Zusammenspiel", "Bewegung"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 21, "players_max": 21,
 "field_size": "35 x 35 m",
 "description": "Sieben gegen sieben in einem Sechseck, dazu ein drittes Team mit sieben Springern. Sechs stehen außen an den Seiten, einer läuft in der Mitte. Das Team am Ball darf alle Springer anspielen und hat so viele Spieler mehr. Fünf Pässe am Stück geben einen Punkt, dafür braucht es saubere Pässe, ständiges Umschauen und Bewegung in engen Räumen.",
 "organisation": ["Aufbauen: Eine Fläche von 35 mal 35 Metern, darin ein Sechseck aus sechs Hütchen, das die Fläche fast ausfüllt.",
  "Verteilen: Team Neon und Team Rot mit je sieben Spielern im Sechseck. Das dritte Team stellt die Springer: sechs außen, an jeder Seite einer, und einer in der Mitte. Der Trainer steht mit Bällen außerhalb.",
  "Ablauf: Das Team am Ball spielt mit allen Springern gegen die anderen sieben. Die Springer außen spielen direkt. Wer den Ball verliert, presst sofort, und das andere Team zählt.",
  "Wertung: Fünf Pässe am Stück geben einen Punkt. Nach fünf Minuten gewinnt das Team mit den meisten Punkten, dann geht das Team von außen ins Sechseck, und ein Team wird zu Springern."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch, bevor der Ball kommt", "Raus aus dem Schatten, frei laufen", "Die Springer nutzen, wenn es eng wird", "Ball weg? Sofort draufgehen"],
 "materials": ["6 Hütchen", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Fünf Pässe im Sechseck. Innen spielen sieben gegen sieben, außen und in der Mitte stehen sieben Springer. Wer den Ball hat, spielt mit allen Springern. Für fünf Pässe am Stück gibt's einen Punkt.",
 "board": {"massstab": "gross", "lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n4"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Eins: in die Mitte zum Springer", "Team Neon hat den Ball. Der erste Pass geht flach in die Mitte zum Springer. Eins. Ein Roter läuft ihn sofort an.",
     ps("b1", fu("k7"), delay=1.6), mv("r12", [44.5, 24.5], delay=4.6)),
   S("Zwei: auf den Freien", "Der freie Neon-Spieler schaut schon zum Ball. Der Springer spielt direkt weiter zu ihm. Zwei.",
     bl("n3", fu("k7"), delay=0.4), ps("b1", fu("n3"), after=True)),
   S("Drei: aufdrehen, raus nach oben", "Jetzt geht der Blick nach oben, und er dreht auf. Der Rote kommt zu spät. Drei, raus zum Springer oben.",
     bl("n3", fu("k1"), von=fu("k7"), dauer=1.3), drehen("n3", fu("k1"), delay=0.4), ps("b1", fu("k1"), delay=3.8),
     mv("r13", [64.5, 23], delay=2.2)),
   S("Vier und fünf: Kopf hoch, zur Seite", "Links läuft sich einer frei. Der Springer oben spielt ihn direkt an. Vier. Er nimmt den Kopf hoch und findet den Springer an der Seite. Fünf.",
     mv("n2", list(N2), delay=0.4), ps("b1", fu(N2), delay=1.8), bl("n2", fu("k2"), delay=4.4), ps("b1", fu("k2"), after=True)),
   S("Fünf Pässe am Stück: Punkt", "Fünf Pässe am Stück. Das gibt einen Punkt für Team Neon. Neon bleibt am Ball und zählt von vorn. Holt Rot den Ball, zählt Rot.",
     ps("b1", fu(N2), delay=2.4), mv("r12", [37, 20], delay=2.6))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Jeder Springer außen spielt nur noch für ein Team.", "Drei Springer pro Team",
    "Außen gehören jetzt drei Springer zu Team Neon und drei zu Team Rot, nur der in der Mitte bleibt neutral. Wer seinen Mann außen anspielt, läuft raus und tauscht mit ihm den Platz. Der kommt mit dem Ball ins Sechseck. Jeder muss also immer wissen, wer gerade zu ihm gehört und wo er steht.",
    sp(POS1), [B("b1", *fu("n5", POS1))] + ERSATZ,
    [S("Nur zum eigenen Mann außen", "Jetzt zählt nur noch der eigene Mann außen. Der Neon-Spieler schaut, wer zu ihm gehört, und spielt ihn an.",
       bl("n5", fu("n7", POS1), delay=1.2), ps("b1", fu("n7", POS1), after=True)),
     S("Rauslaufen und Platz tauschen", "Nach dem Pass läuft er sofort raus und übernimmt den Platz außen. Sein Mitspieler kommt mit dem Ball rein ins Sechseck.",
       mv("n5", [81.5, 37], delay=0.6), dr("n7", "b1", list(REIN), delay=2.8)),
     S("Weiter mit dem Neuen innen", "Und schon geht's weiter. Der Neue innen spielt flach auf den Freien oben. Rot muss jetzt neu sortieren, wer wen hat.",
       ps("b1", fu("n3", POS1), delay=1.4), mv("r13", [66.5, 23.5], delay=3.6))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: In den Ecken stehen Minitore. Nach zwei Pässen durch die Roten darf Neon abschließen.", "Durchstecken, dann Minitor",
    "In jeder Ecke steht jetzt ein Minitor. Spielt ein Team zweimal direkt hintereinander durch ein Paar Gegner, darf es auf eines der Minitore abschließen. Das lockt mehr Pässe nach vorn, und es gibt mehr Ballverluste. Wer den Ball verliert, presst sofort.",
    sp(POS2), [B("b1", *fu("n4", POS2))] + ERSATZ,
    [S("Erster Pass durch das Paar", "Zwei Rote stehen nebeneinander. Der Neon-Spieler schaut hoch und spielt genau durch die Lücke. Der erste Pass ist durch.",
       bl("n4", fu("n3", POS2), delay=1.8), ps("b1", fu("n3", POS2), after=True)),
     S("Direkt durch das zweite Paar", "Und direkt weiter, durch das nächste Paar. Zwei Pässe durch die Roten, jetzt ist das Minitor frei.",
       ps("b1", fu("n5", POS2), delay=0.4), mv("r13", [63, 23], delay=1.6), mv("r15", [63, 32], delay=1.6)),
     S("Abschluss ins Minitor: Punkt", "Der Neon-Spieler nimmt den Ball mit Richtung Ecke und schiebt ins Minitor ein. Das gibt einen Punkt für Team Neon.",
       dr("n5", "b1", list(ABSCHLUSS), delay=0.4), ps("b1", [74, 4.2], after=True))],
    goals=MINI)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
