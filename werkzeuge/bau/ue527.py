import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Eigene Spielform für die E-Jugend (Norman, 11.12.2026, Beschreibung in anleitung/START_E_SPIELFORMEN.md, keine Rohdaten).
# Feld 25 x 25 m: x 26-74, y 4-52, 1,92 Einheiten je Meter. Vier Stangentore (je 4 m = 7,7 Einheiten), eins nahe jeder Seite,
# schräg versetzt wie ein Windrad um die Mitte (50, 28): oben (Stangen x 40.2/47.8, y 14), rechts (x 64, y 18.2/25.8),
# unten (x 52.2/59.8, y 42), links (x 36, y 30.2/37.8). Kein Torwart. Neon 2-5, Rot 12-15. Trainer unten rechts.
# Grundform: Neon spielt nach rechts, dribbelt durchs rechte Tor (Punkt), bleibt am Ball, sucht ein anderes Tor; links erobert
# Rot den Ball (abnehmen) und dribbelt durchs linke Tor (Punkt für Rot). Kein Sichtkegel.
# Startplätze so, dass in 3D keine Figur eine Torstange verdeckt.
FX0, FX1, FY0, FY1 = 26, 74, 4, 52
T = P("T", "c", 91, 44, "T")
ERSATZ = [B("s1", 94, 47.5), B("s2", 89, 48.5)]
POS = {"n2": (30, 8), "n3": (47, 30), "n4": (57, 14), "n5": (68, 42),
       "r12": (66.5, 11), "r13": (33, 24), "r14": (58, 37), "r15": (44, 48)}
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def baelle(wer="n3"): return [B("b1", *fu(*POS[wer]))] + ERSATZ
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
STANGEN = [C(40.2, 14, shape="stange"), C(47.8, 14, shape="stange"), C(64, 18.2, shape="stange"), C(64, 25.8, shape="stange"),
           C(52.2, 42, shape="stange"), C(59.8, 42, shape="stange"), C(36, 30.2, shape="stange"), C(36, 37.8, shape="stange")]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + STANGEN
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "25 m")

u = {"title": "Vier Dribbeltore, 4 gegen 4", "code": "UE-527", "kind": "Spielform",
 "focuses": ["Dribbling", "1 gegen 1", "Zusammenspiel"], "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend"],
 "altersbereiche": ["U9-U11"], "duration_minutes": 15, "players_min": 8, "players_max": 10, "field_size": "25 x 25 m",
 "description": "Vier gegen vier ohne Torwart, im Feld stehen vier Stangentore, eins nahe jeder Seite. Beide Teams dürfen durch jedes Tor dribbeln, aus beiden Richtungen. Ein Punkt zählt nur, wenn der Ball durchs Tor gedribbelt wird, nicht per Pass. Danach bleibt das Team am Ball und sucht ein anderes Tor.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 25 Metern. Im Feld vier Stangentore, je 4 Meter breit, eins nahe jeder Seite und schräg versetzt.",
  "Verteilen: Zwei Teams zu viert, Team Neon und Team Rot, ohne Torwart. Bei zehn Spielern fünf gegen fünf. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Beide Teams dürfen durch jedes der vier Tore dribbeln, aus beiden Richtungen. Ein Pass durchs Tor zählt nicht. Nach einem Punkt bleibt das Team am Ball und sucht das nächste Tor, aber nie zweimal hintereinander dasselbe.",
  "Wertung/Wechsel: Jedes Dribbling durchs Tor gibt einen Punkt. Spielzeit drei Minuten, dann eine Minute Pause. Jüngere: breitere Tore. Stärkere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch: Welches Tor ist frei?", "Ins freie Tor, nicht ins volle", "Mit Tempo durchs Tor, Ball eng am Fuß", "Ist ein Tor zu, schnell zum nächsten spielen"],
 "materials": ["8 Stangen", "4 Hütchen", "Ersatzbälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Vier Dribbeltore, vier gegen vier. Im Feld stehen vier Stangentore, und beide Teams dürfen durch jedes Tor dribbeln. Ein Punkt zählt nur per Dribbling, nicht per Pass.",
 "board": {"lines": LINES, "cones": CONES, "players": sp(), "balls": baelle(), "dims": DIMS,
  "steps": [
   S("Neon sucht ein freies Tor", "Neon hat den Ball und sucht ein freies Tor. Oben stellt sich ein Roter davor, also geht der Pass nach rechts.",
     mv("r13", [44, 19]), ps("b1", fu(57, 14), delay=2.6), mv("r12", [63, 11], delay=3.0)),
   S("Durchs Tor gedribbelt: Punkt", "Neon nimmt an, zieht nach innen und dribbelt durchs Tor. Das gibt einen Punkt für Team Neon.",
     dr("n4", "b1", [59, 22]), dr("n4", "b1", [70, 22], after=True), mv("r12", [69, 15], delay=0.8)),
   S("Am Ball bleiben, nächstes Tor", "Neon bleibt am Ball. Dasselbe Tor zählt jetzt nicht, also geht's zurück in die Mitte und weiter zum Tor auf der anderen Seite.",
     dr("n4", "b1", [67, 30]), ps("b1", fu(47, 30), after=True), dr("n3", "b1", [42, 33], after=True),
     mv("r15", [41, 40], delay=2.6)),
   S("Rot erobert, durchs Tor: Punkt", "Da kommt der Rote dazwischen, erobert den Ball und dribbelt selbst durchs Tor. Das gibt einen Punkt für Team Rot. Jetzt bleibt Rot am Ball und sucht das nächste Tor.",
     abnehmen("r15", "b1", to=[30, 33.5]))]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Mit einer Finte vor dem Tor gibt's zwei Punkte.", "Finte vor dem Tor",
    "Ein Dribbling durchs Tor gibt einen Punkt. Kommt vorher eine Finte, zum Beispiel ein Übersteiger oder eine Körpertäuschung, gibt es zwei Punkte. So lohnt es sich, den Verteidiger erst auszuspielen.",
    sp(), baelle("n4"),
    [S("Finte vor dem Tor", "Neon dribbelt aufs Tor zu. Kurz vorher täuscht er nach unten an, und der Rote geht mit.",
       dr("n4", "b1", [58, 21]), mv("r12", [62, 15], delay=0.4), mv("r12", [60, 27], after=True)),
     S("Andere Seite, durch: zwei Punkte", "Dann blitzschnell zur anderen Seite und durchs Tor. Mit Finte gibt das zwei Punkte für Team Neon.",
       dr("n4", "b1", [60, 20]), dr("n4", "b1", [70, 22.5], after=True), mv("r12", [62, 30], delay=0.6))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Erst drei Pässe im Team, dann darf gedribbelt werden.", "Erst drei Pässe",
    "Ein Team darf erst durch ein Tor dribbeln, wenn es vorher drei Pässe gespielt hat. Wer den Ball verliert, fängt wieder bei null an. Das Team ohne Ball versucht, die Pässe zu stören und die Tore zuzustellen.",
    sp(), baelle(),
    [S("Eins, zwei, drei Pässe", "Eins, zwei, drei. Neon zählt laut mit, der dritte Pass kommt in die Mitte zurück.",
       ps("b1", fu(57, 14)), ps("b1", fu(68, 42), after=True), mv("n4", [60, 30], delay=0.8), ps("b1", fu(60, 30), after=True)),
     S("Jetzt durchs Tor: Punkt", "Jetzt darf er dribbeln. Er zieht los und dribbelt durchs Tor. Das gibt einen Punkt für Team Neon.",
       dr("n4", "b1", [60, 22]), dr("n4", "b1", [70, 22], after=True), mv("r12", [69, 15], delay=0.8))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
