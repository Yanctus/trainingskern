import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 51-P9 (U18+, Woche 14). 30 x 25 Yards = 27 x 23 m (gerundet 25 x 25 m). Mittellinie, an beiden Enden ein großes Tor mit
# Torwart, in der Mitte zwei Minitore Rücken an Rücken. Fünf gegen fünf plus fünf Springer (vier außen, einer im Feld).
# QUER GELEGT, um 90 Grad im Uhrzeigersinn gedreht (nicht gespiegelt): Das PDF steht hochkant. 17 Figuren halten hochkant
# den 3D-Abstand nicht, und die Minitore in der Mitte wären von den Figuren davor verdeckt (wie ue341.py: quer wegen 3D).
# Feld x 22-78, y 6-52 (Verhältnis 1,2 wie im Original), Tore links und rechts, die Springer an den Längsseiten oben und unten.
# Teams: PDF Gold (Ballbesitz) -> Team Neon mit 4, 5, 6, 9, 10 wie im PDF. PDF Navy (presst) -> Team Rot, Nummer plus zehn
# (3, 4, 5, 6, 8 -> 13, 14, 15, 16, 18). PDF Pink (Springer) -> neutrale Figuren mit "F". Beide Torhüter neutral.
# Ein Trainer statt zwei, unten rechts an der Seitenlinie (im PDF je einer an zwei Ecken).
# Ablauf nach PDF, Ton und Video (0:04-0:34): zehn Pässe in Folge, die Hälfte darf jederzeit gewechselt werden, dann Abschluss
# in ein Minitor. Die ersten sechs Pässe wie in der PDF-Skizze (Ecke, Springer außen, Springer Mitte, Sechser, Zehner, Springer),
# die Pässe sieben bis zehn und der Abschluss eigene Fortsetzung (im Video läuft der Ball frei weiter).
# Wechsel wie im Original (nach jedem Angriff mit Abschluss oder nach fester Zeit); die drei Minuten sind eine Annahme.
# Fassungen: Key Coaching Point 1 (Pass abgefangen, kurze Kombination, Abschluss am Torwart vorbei; Video 0:27-0:49) und
# Key Coaching Point 2 (ohne Ball bewegen, Anspielstationen für den Springer am Ball; Video 0:50-1:00, dünne Pfeile = opt).
# Kein Sichtkegel im Original (Text, Ton und Video geprüft).
# Kein Zweikampf-Baustein: Der Ball wird abgefangen (Lauf in die Passbahn), nicht im Zweikampf erobert.
# Keine Dublette (UE-091, UE-301, UE-354, UE-359, UE-369: andere Felder und andere Tore).
FX0, FX1, FY0, FY1, MX, MY = 22, 78, 6, 52, 50, 29
T = P("T", "c", 75.2, 55.5, "T")
ERSATZ = [B("s1", 78.4, 56), B("s2", 80.9, 56)]
POS = {"k1": (24.5, 29), "k2": (75.5, 29),
       "f1": (36, 3), "f2": (67, 3), "f3": (36, 54.8), "f4": (66.8, 54.8), "f5": (45.1, 22),
       "n5": (27.5, 12.5), "n6": (41.8, 38), "n4": (25, 46.5), "n10": (58.5, 43.5), "n9": (63, 18.5),
       "r15": (36.8, 19.5), "r18": (33.5, 35.5), "r14": (50, 48.5), "r13": (53.4, 12), "r16": (67, 34)}
# Zweite Fassung: Der Springer außen hat den Ball, Zehner und Neuner stehen jeweils genau hinter einem Roten
POS2 = {"k1": (24.5, 29), "k2": (75.5, 29),
        "f1": (36, 3), "f2": (67, 3), "f3": (36, 54.8), "f4": (66.8, 54.8), "f5": (37, 22),
        "n5": (27.5, 12.5), "n4": (25, 46.5), "n9": (48.3, 14.8), "n10": (66.7, 35.5), "n6": (58.4, 48.5),
        "r18": (33.5, 38), "r15": (41.8, 38), "r14": (50.1, 48.5), "r13": (56.7, 9.5), "r16": (66.9, 19)}
def sp(pos=POS):
    lab = lambda i: "TW" if i[0] == "k" else "F" if i[0] == "f" else i[1:]
    return [P(i, {"n": "a", "r": "b", "k": "t", "f": "t"}[i[0]], x, y, lab(i)) for i, (x, y) in pos.items()] + [T]
def fu(a, y=None, pos=POS):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = pos[a] if y is None else (a, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"},
        {"x": 46.8, "y": MY, "side": "right"}, {"x": 53.2, "y": MY, "side": "left"}]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + [C(MX, FY0), C(MX, FY1)]
# Nur die Länge als Maßlinie (rechts steht ein Tor), die Breite steht in field_size
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "25 m")[:1]

u = {"title": "Zehn Pässe öffnen die Minitore", "code": "UE-443", "kind": "Spielform",
 "focuses": ["Passspiel", "Verteidigen", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 17, "players_max": 17,
 "field_size": "25 x 25 m",
 "description": "Fünf gegen fünf mit fünf Springern auf einem Feld mit zwei Hälften. Team Neon hält den Ball und darf nach zehn Pässen in Folge in eins der beiden Minitore an der Mittellinie abschließen. Team Rot presst als Block. Erobert es den Ball, kontert es sofort auf eins der beiden großen Tore.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 25 Metern mit Mittellinie. An beiden Enden steht ein großes Tor. Genau in der Mitte stehen zwei Minitore Rücken an Rücken, jedes zeigt in eine Hälfte.",
  "Verteilen: Team Neon und Team Rot spielen fünf gegen fünf. Dazu kommen fünf Springer, die immer mit dem Team am Ball spielen. Zwei stehen an jeder Seitenlinie, einer bewegt sich im Feld. In jedem großen Tor steht ein Torwart. Der Trainer steht mit Bällen am Rand.",
  "Ablauf: Team Neon hält den Ball und zählt die Pässe laut mit, auch die zu den Springern. Die Hälfte darf es jederzeit wechseln. Nach zehn Pässen in Folge sind beide Minitore frei. Team Rot presst gemeinsam. Erobert es den Ball, kombiniert es kurz und schließt auf eins der beiden großen Tore ab.",
  "Wertung und Wechsel: Ein Treffer ins Minitor nach zehn Pässen gibt einen Punkt, ein Treffer ins große Tor nach Ballgewinn auch. Nach jedem Angriff mit Abschluss tauschen die Teams die Aufgaben, spätestens nach drei Minuten."],
 "organisation_show": ORG,
 "coaching_points": ["Laut mitzählen, den zehnten Pass vorbereiten", "Wird's eng, raus in die andere Hälfte", "Ohne Ball bewegen, immer anspielbar sein", "Zusammen pressen, nach Ballgewinn sofort aufs Tor"],
 "materials": ["2 große Tore", "2 Minitore", "6 Hütchen", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zehn Pässe öffnen die Minitore. Fünf gegen fünf, dazu fünf Springer. Team Neon hält den Ball. Nach zehn Pässen in Folge darf es in eins der beiden Minitore in der Mitte abschließen. Team Rot presst und kontert nach Ballgewinn auf die großen Tore.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(),
  "balls": [B("b1", *fu("n5")), B("b2", *fu(75.2, 55.5))] + ERSATZ, "dims": DIMS,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Drei Pässe, Team Rot jagt hinterher", "Team Neon hat den Ball in der Ecke, ein Roter läuft schon an. Raus zum Springer an der Seitenlinie, rein zum Springer in der Mitte, weiter zum Sechser. Drei Pässe, und alle zählen laut mit.",
     mv("r15", [32, 15.5], delay=1.6), ps("b1", fu("f1"), delay=4.2), ps("b1", fu("f5"), delay=6.4), mv("r18", [38, 30], delay=6.8),
     ps("b1", fu("n6"), delay=8.4), mv("r14", [47, 45.5], delay=9.0)),
   S("Zu eng? Rüber in die andere Hälfte", "Rot macht die Hälfte eng. Kein Problem, Neon darf jederzeit rüber. Der Sechser spielt flach über die Mittellinie auf den Zehner. Der legt raus zum Springer, und der Neuner kommt ihm entgegen. Das sind sechs.",
     mv("r18", [39.5, 35], delay=0.3), mv("r15", [42.5, 30.5], delay=0.5), ps("b1", fu("n10"), delay=4.6), mv("r14", [55, 46.5], delay=5.4),
     ps("b1", fu("f4"), delay=8.2), mv("n9", [71.5, 39], delay=8.6), mv("r16", [63.5, 47.5], delay=8.7), mv("r13", [57.5, 21], delay=9.2),
     ps("b1", fu(71.5, 39), delay=10.6)),
   S("Sieben, acht, neun, zehn", "Der Neuner spielt in die Mitte auf den Zehner. Sieben. Raus zum Springer auf der anderen Seite. Acht. Der Neuner läuft hinterher und kriegt den Ball zurück. Neun. Und wieder rein zum Zehner. Das war der zehnte Pass, jetzt sind beide Minitore frei.",
     mv("n10", [62, 31], delay=0.2), mv("r16", [68.5, 43], delay=0.4), ps("b1", fu(62, 31), delay=2.0), mv("r14", [58.5, 37.5], delay=2.4),
     mv("r13", [58, 26], delay=2.6), ps("b1", fu("f2"), delay=4.8), mv("n9", [71, 17], delay=5.2), mv("r13", [63.5, 12.5], delay=6.0),
     ps("b1", fu(71, 17), delay=8.6), ps("b1", fu(62, 31), delay=11.2)),
   S("Zehn geschafft, Minitor: Punkt", "Der Zehner nimmt an und schiebt flach ins Minitor. Das gibt einen Punkt für Team Neon. Danach tauschen die Teams die Aufgaben. Der Trainer spielt den nächsten Ball zu Team Rot, und jetzt presst Neon.",
     mv("r14", [58.5, 34], delay=0.4), ps("b1", [52.2, 29.4], delay=1.6), ps("b2", fu(68.5, 43), delay=8.6))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Nach dem Ballgewinn geht es sofort aufs große Tor, ohne Umweg.", "Ballgewinn, sofort aufs Tor",
    "Fängt Team Rot einen Pass ab, ist Neon offen und weit auseinander. Genau dann geht es mit Tempo nach vorn. Zwei, drei schnelle Pässe, ein Lauf in den freien Raum und der Abschluss am Torwart vorbei. Welches der beiden großen Tore Rot angreift, ist egal. Wer erst quer spielt, gibt Neon Zeit zum Ordnen.",
    sp(), [B("b1", *fu("n6")), B("b2", *fu(75.2, 55.5))] + ERSATZ,
    [S("Pass gelesen, Ball abgefangen", "Neon hat schon acht Pässe und will rüber in die andere Hälfte. Der Sechser spielt quer auf den Zehner. Aber der Rote an der Mittellinie hat das kommen sehen. Er läuft in die Passbahn und fängt den Ball ab.",
       mv("r18", [38.5, 37], delay=0.5), ps("b1", [52.1, 42.3], delay=7.6), mv("r14", [51.5, 41.7], delay=7.4)),
     S("Sofort steil, mit einem Kontakt weiter", "Jetzt zählt jede Sekunde. Er spielt sofort nach vorn auf den roten Sechser, der kommt ihm entgegen. Mit einem Kontakt lässt der klatschen, und ein Mitspieler startet in den freien Raum.",
       mv("n10", [55.5, 45.5], delay=0.6), mv("r16", [63, 37], delay=1.4), ps("b1", fu(63, 37), delay=2.4),
       mv("r13", [58, 23], delay=5.6), mv("r13", [66.5, 25.5], after=True), ps("b1", fu(66.5, 25.5), delay=8.4)),
     S("Am Torwart vorbei: Punkt", "Er nimmt den Ball mit, der Neuner kommt nicht mehr ran. Flach am Torwart vorbei ins Eck. Das gibt einen Punkt für Team Rot. Auch danach tauschen die Teams die Aufgaben.",
       dr("r13", "b1", [70, 24.5], delay=0.3), mv("n9", [66.5, 20.5], delay=0.6), ps("b1", [78.9, 21.5], delay=4.0))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Ohne Ball bewegen, damit der Mann am Ball immer mehrere Anspielstationen hat.", "Freilaufen, Winkel schaffen",
    "Wer hinter einem Gegner stehen bleibt, ist nicht anspielbar. Ein paar Schritte zur Seite oder dem Ball entgegen reichen oft schon. Dann ist die Passbahn offen. Hat der Mann am Ball zwei oder drei Möglichkeiten, kommt das Pressing zu spät, und Neon bestimmt das Tempo.",
    sp(POS2), [B("b1", *fu("f2", pos=POS2)), B("b2", *fu(75.2, 55.5))] + ERSATZ,
    [S("Zugestellt? Raus aus dem Schatten", "Der Springer an der Seitenlinie hat den Ball. Zehner und Neuner stehen beide genau hinter einem Roten, da kommt kein Pass an. Also bewegen. Der Zehner löst sich nach innen, der Neuner kommt ein paar Schritte entgegen.",
       mv("n10", [58, 32.5], delay=8.6), mv("n9", [55.5, 20], delay=10.4),
       opt("f2", fu(58, 32.5), delay=11.6), opt("f2", fu(55.5, 20), delay=11.8)),
     S("Zwei Anspielstationen, weiter geht's", "Jetzt hat der Springer zwei Anspielstationen. Er nimmt den Zehner. Der rote Sechser kommt zu spät. Und der Zehner spielt gleich weiter auf den Sechser, der von hinten nachrückt. Der Ball bleibt bei Neon.",
       ps("b1", fu(58, 32.5), delay=3.6), mv("r16", [62, 28], delay=4.2), mv("n6", [62, 42.5], delay=6.0),
       ps("b1", fu(62, 42.5), delay=8.6))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
