import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung nach Normans Beschreibung, keine Vorlage), Stand 10.12.2026. Alle Altersstufen.
# Feld 20 x 20 m: x 26-74, y 4-52. Gezeigt vier gegen vier (Neon 2-5, Rot 12-15), im Text bis acht gegen acht.
# Startplätze in drei Reihen (y 9-10.5 / 26.5-27 / 44), damit sich in 3D niemand verdeckt.
# Grundform: Rot verteidigt nur durch Stellen und Abfangen (abgefangener Pass = mv + ps, kein Zweikampf).
# Fassung 1: Zweikampf erlaubt (abnehmen). Fassung 2: höchstens zwei Kontakte, Ball bleibt nach dem Punkt beim Team.
# Kein Sichtkegel (keine Scan-Aufgabe in der Beschreibung).
AGES = ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"]
ALT = ["U9-U11", "U12-U14", "U15-U17", "U18+"]
T = P("T", "c", 16, 20, "T")
ERSATZ = [B("s1", 13.5, 24.5), B("s2", 16.5, 25.5)]
POS = {"n2": (32, 10), "r12": (47, 9), "n3": (64, 10.5),
       "r13": (34, 27), "n4": (51, 26.5), "r14": (67, 27),
       "n5": (40, 44), "r15": (58, 44)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(26, 4, 48, 48)]
CONES = ecken(26, 4, 48, 48)

u = {"title": "Zehn Pässe im Team", "code": "UE-509", "kind": "Spielform",
 "focuses": ["Erwärmung", "Zusammenspiel", "Passspiel"], "age_groups": AGES, "altersbereiche": ALT,
 "duration_minutes": 15, "players_min": 8, "players_max": 16, "field_size": "20 x 20 m",
 "description": "Zwei Teams, ein Ball, ein Feld. Wer den Ball hat, lässt ihn im Team laufen, und zehn Pässe am Stück geben einen Punkt. Am Anfang verteidigt das andere Team nur durch Stellen und Abfangen, ohne Zweikampf. So kommen alle locker in Bewegung, bevor es richtig zur Sache geht.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern, vier Hütchen an den Ecken.",
  "Verteilen: Zwei gleich große Teams, Team Neon und Team Rot, gemischt im Feld, dazu ein Ball. Der Trainer steht mit Ersatzbällen am Rand. Hier siehst du vier gegen vier, es dürfen gern bis zu acht gegen acht sein.",
  "Ablauf: Das Team mit Ball passt sich den Ball zu und zählt laut mit. Das andere Team läuft in die Passwege und fängt Pässe ab, aber ohne Zweikampf. Wer den Ball erobert, zählt von vorn.",
  "Wertung/Wechsel: Zehn Pässe am Stück geben einen Punkt, danach bekommt das andere Team den Ball. Nach drei Minuten eine Minute locker, dann die nächste Runde. Jüngere: größeres Feld und nur Stellen. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Nach dem Pass sofort neu anbieten", "Breit machen und das ganze Feld nutzen", "Flach und genau passen, laut mitzählen", "Ohne Ball in den Passweg laufen, nicht in den Zweikampf"],
 "materials": ["4 Hütchen", "1 Ball und Ersatzbälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zehn Pässe im Team. Zwei Teams, ein Ball. Wer zehn Pässe am Stück schafft, holt sich einen Punkt. Hier siehst du vier gegen vier, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": [B("b1", *fu(32, 10))] + ERSATZ,
  "steps": [
   S("Neon passt, alle zählen mit", "Team Neon hat den Ball. Flach zum freien Mann in der Mitte, und alle zählen laut mit. Eins! Die anderen laufen sich gleich frei.",
     ps("b1", fu(51, 26.5)), mv("n3", [66, 17], delay=0.5), mv("n5", [43, 46], delay=0.5), mv("n2", [37, 18], delay=0.7),
     mv("r12", [45, 15], delay=0.9), mv("r15", [57, 40], delay=0.9)),
   S("Rot stellt nur zu, kein Zweikampf", "Rot verteidigt erst nur mit Stellen. Kein Zweikampf, die Roten laufen in die Passwege. Also sucht Neon den freien Weg. Zwei!",
     mv("r13", [43, 24]), mv("r14", [60, 21]), ps("b1", fu(43, 46), after=True)),
   S("Abgefangen, jetzt zählt Rot", "Der nächste Pass ist zu ungenau. Der Rote läuft dazwischen und fängt ihn ab. Jetzt hat Rot den Ball und zählt von vorn.",
     mv("r13", [37, 37]), ps("b1", fu(37, 37), delay=0.35)),
   S("Zehn Pässe am Stück: Punkt", "Rot lässt den Ball laufen. Neun, zehn! Zehn Pässe am Stück, das gibt einen Punkt für Team Rot. Danach geht der Ball an Team Neon, und die zählen von vorn.",
     ps("b1", fu(57, 40)), ps("b1", fu(60, 21), after=True), ps("b1", fu(66, 17), after=True),
     mv("n4", [50, 30], delay=0.3))],
  "dims": dims(26, 74, 4, 52, "20 m", "20 m")},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Jetzt darf Rot richtig verteidigen, mit Zweikampf.", "Jetzt mit Zweikampf",
    "Das Team ohne Ball darf jetzt in den Zweikampf gehen und den Ball erobern. Die Pässe müssen schneller kommen, und wer den Ball hat, schirmt ihn ab. Erst wenn alle warm sind.",
    sp(), [B("b1", *fu(32, 10))] + ERSATZ,
    [S("Pass in die Mitte", "Neon spielt wieder in die Mitte. Doch jetzt rückt der Rote von außen sofort raus.",
       ps("b1", fu(51, 26.5)), mv("r14", [60, 28], delay=0.4)),
     S("Rot erobert den Ball", "Er geht in den Zweikampf und erobert den Ball. Sofort spielt er zum freien Mitspieler, und Rot zählt.",
       abnehmen("r14", "b1", to=[56, 34]), ps("b1", fu(58, 44), after=True))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Höchstens zwei Kontakte, und nach dem Punkt bleibt der Ball beim Team.", "Zwei Kontakte, Ball bleibt",
    "Jeder hat höchstens zwei Kontakte: annehmen und weiterspielen. Schafft ein Team zehn Pässe, bekommt es den Punkt und behält den Ball. Es zählt sofort wieder bei eins los.",
    sp(), [B("b1", *fu(32, 10))] + ERSATZ,
    [S("Annehmen und weiter", "Annehmen, weiterspielen, mehr Kontakte gibt's nicht. Der Ball läuft schnell durch die Reihen.",
       ps("b1", fu(51, 26.5)), ps("b1", fu(64, 10.5), after=True), mv("n4", [52, 38], delay=0.6), mv("n2", [36, 18], delay=0.4)),
     S("Punkt, Neon behält den Ball", "Zehn! Das gibt einen Punkt für Team Neon. Der Ball bleibt bei Neon, und es geht sofort mit eins weiter.",
       ps("b1", fu(52, 38)), ps("b1", fu(36, 18), after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
