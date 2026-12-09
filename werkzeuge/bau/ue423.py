import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# PS-74 (U18+, Woche 3 Pre-Season). 30 x 35 Yards = 27 x 32 m (gerundet 25 x 30 m).
# UM 180 GRAD GEDREHT (nicht gespiegelt), damit das Tor oben steht: Start oben rechts, die Pendelbahn läuft nach unten,
# die Stangen stehen unten, der Abschluss geht oben links aufs große Tor.
# FELD IN DER BREITE GESTRECKT (x 21-79, y 9-53): Die vier Startplätze und das Großtor liegen an derselben Linie und brauchen
# zusammen den 3D-Abstand. Pendellinien nach sechs, zwölf und achtzehn Metern (im PDF je ein Fünftel der Länge).
# Nummern wie im PDF (9, 4, 8, 10, nur ein Team -> Team Neon), im Text nach der Reihenfolge benannt (der Erste, der Zweite ...).
# EIN TRAINER STATT ZWEI: Der Trainer spielt wie im Original die Bälle am Ende der Pendelbahn ein. Den Doppelpass vor dem
# Abschluss (im Original der zweite Trainer) spielt der zweite Torwart, der im Original neben dem Tor wartet; nach vier
# Schüssen tauschen die Torhüter ohnehin. Beide Torhüter neutral (TW).
# Stangen in einer geraden Reihe mit gleichem Abstand (im PDF leicht versetzt), damit der Slalom klar zu sehen ist.
# Ablauf nach PDF, Ton und Video (0:06-0:31): Pendeln zur ersten, zweiten, dritten Linie; immer wenn der Erste zurück am Start
# ist, läuft der Nächste los (jeder hängt einen Lauf hinter seinem Vordermann). Danach durchsprinten, Ball vom Trainer,
# ums Hütchen, Slalom, Doppelpass, Haken ums Hütchen, ein Kontakt, Abschluss, zurück zum Start.
# Keine Wertung im Original: Ziel statt Punkte.
# Fassungen: PDF Key Coaching Point 1 (nächste Runde erst, wenn der Letzte zurück ist; Torhüter tauschen nach vier Schüssen)
# und Key Coaching Point 2 (nach zwei Runden drei Minuten Pause, dann neue Reihenfolge; hier als Platztausch am Start gezeigt).
# Sichtkegel: Text „Head up before finishing“; im Video nicht eingezeichnet. Der Schütze schaut vor dem Schuss aufs Tor.
# Kein Zweikampf (keine Gegenspieler). Keine Dublette (UE-141 Pendelsprints mit Flanke, UE-100 Slalom ohne Pendeln).
FX0, FX1, FY0, FY1 = 21, 79, 9, 53
L1, L2, L3 = 18, 27, 36            # Pendellinien
BAHN = {"n9": 75.5, "n4": 67.2, "n8": 58.9, "n10": 50.6}
YS, YL = 4.5, 9.5                   # Startplatz hinter der Linie, Wendepunkt an der Startlinie
T = P("T", "c", 85.5, 49, "T")      # am Rand, wo die Pendelbahn endet (tiefer als im PDF: die Maßzahl rechts bleibt frei)
ERSATZ = [B("s1", 88.3, 49.5), B("s2", 90.8, 49.5)]
TOR_X = 33.5
POS = {"k1": (TOR_X, 12.5), "k2": (13.5, 38), "n9": (BAHN["n9"], YS), "n4": (BAHN["n4"], YS), "n8": (BAHN["n8"], YS), "n10": (BAHN["n10"], YS)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t" if i[0] == "k" else "a", x, y, "TW" if i[0] == "k" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kette(who, punkte, delay=None, ball=None):
    f = (lambda p, **k: dr(who, ball, list(p), **k)) if ball else (lambda p, **k: mv(who, list(p), **k))
    return [f(punkte[0], delay=delay)] + [f(p, after=True) for p in punkte[1:]]
def pendel(who, linie, delay=None, bahn=None):
    x = BAHN[bahn or who]  # bahn: nach dem Platztausch läuft der Spieler in der Bahn eines anderen
    return kette(who, [(x, linie), (x, YL)], delay)
RP = (73.5, 45.5)                   # hier kommt der Ball vom Trainer
WENDE = (66, 47)                    # Wendehütchen
STANGEN = [(x, 46) for x in (57, 51, 45, 39, 33, 27)]
SL = [(57, 49.2), (51, 42.8), (45, 49.2), (39, 42.8), (33, 49.2), (27, 42.8)]
UM = [(66, 50.6)] + SL              # ums Hütchen, dann Slalom
RP2 = (30.5, 34)                    # hier kommt der Doppelpass zurück
DREIECK = [(34.5, 34.5), (41.5, 26.5), (27.5, 26.5)]
D1, D2, D3 = (37.5, 30), (23.5, 29), (25, 22)
ECK = [41.5, 8.6]                   # langes Eck
HEIM = lambda who: [(49, 14.5), (BAHN[who], YS)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
TORE = [{"x": TOR_X, "y": FY0, "side": "top", "size": "gross"}]
CONES = [C(x, y) for x in (FX1, 46.5) for y in (FY0, L1, L2, L3)] + [C(*WENDE)] + [C(x, y, shape="stange") for x, y in STANGEN] \
    + [C(x, y) for x, y in DREIECK]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "30 m", rx=95)

u = {"title": "Pendelläufe, Slalom, Abschluss", "code": "UE-423", "kind": "Übungsform",
 "focuses": ["Kondition", "Dribbling", "Torschuss"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "tags": ["Vorbereitung"], "duration_minutes": 15, "players_min": 6, "players_max": 10,
 "field_size": "25 x 30 m",
 "description": "Ein Zirkel mit drei Stationen für die Vorbereitung. Zuerst wird über drei Linien gependelt, und jedes Mal, wenn der Erste zurück am Start ist, läuft ein Mitspieler mit los. Nach dem letzten Lauf kommt der Ball vom Trainer, dann geht es im Slalom durch sechs Stangen. Am Ende stehen ein Doppelpass, ein schneller Haken ums Hütchen und der Abschluss aufs große Tor.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 30 Metern mit einem großen Tor. Rechts markieren acht Hütchen die Startlinie und drei Linien nach sechs, zwölf und achtzehn Metern. Unten stehen ein Wendehütchen und sechs Stangen in einer Reihe, vor dem Tor liegen drei Hütchen als Dreieck.",
  "Verteilen: Vier bis sechs Spieler stehen nebeneinander am Start, die Tafel zeigt vier. Ein Torwart steht im Tor, der zweite steht außen am Rand und spielt den Doppelpass. Der Trainer wartet mit den Bällen am Ende der Pendelbahn.",
  "Ablauf: Der Erste pendelt zur ersten Linie und zurück, dann zur zweiten, dann zur dritten. Immer wenn er wieder am Start ist, läuft der Nächste los. Danach sprintet er durch, bekommt den Ball vom Trainer und dribbelt ums Hütchen und durch die Stangen. Es folgen der Doppelpass, ein Haken ums Hütchen und der Abschluss.",
  "Wechsel: Punkte gibt es keine, jeder zieht das Tempo bis zum Abschluss durch. Die zweite Runde startet erst, wenn der Letzte zurück am Start ist. Nach vier Schüssen tauschen die Torhüter. Nach zwei Runden gibt es drei Minuten Pause, danach geht es in neuer Reihenfolge weiter."],
 "organisation_show": ORG,
 "coaching_points": ["Jeden Pendellauf voll durchziehen", "Ball eng am Fuß durch die Stangen", "Doppelpass flach und genau", "Kopf hoch vor dem Abschluss"],
 "materials": ["12 Hütchen", "6 Stangen", "1 Großfeldtor", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Pendelläufe, Slalom, Abschluss. Ein Zirkel für die Vorbereitung mit drei Stationen. Erst wird gependelt, und bei jeder Rückkehr läuft ein Mitspieler mit los. Dann geht's mit Ball durch die Stangen, und am Ende wird aufs große Tor geschossen.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu(85.5, 49))] + ERSATZ,
  "steps": [
   S("Erste Linie und zurück", "Der Erste sprintet los. Bis zur ersten Hütchenlinie, abstoppen und zurück zum Start.",
     *pendel("n9", L1, delay=0.8)),
   S("Zweite Linie, der Zweite läuft mit", "Kaum ist er zurück, startet sein Nachbar. Der Erste läuft jetzt bis zur zweiten Linie, der Zweite bis zur ersten. Und beide wieder zurück.",
     *pendel("n9", L2, delay=1.2), *pendel("n4", L1, delay=1.2)),
   S("Dritte Linie, der Dritte kommt dazu", "Wieder am Start, und der Dritte läuft los. Vorn geht's jetzt bis zur dritten Linie. Jeder hängt immer genau einen Lauf hinter seinem Vordermann.",
     *pendel("n9", L3, delay=1.4), *pendel("n4", L2, delay=1.4), *pendel("n8", L1, delay=1.4)),
   S("Durchsprinten, Ball vom Trainer, Slalom", "Jetzt startet auch der Vierte. Der Erste zieht den Sprint durch bis ans Ende der Bahn. Dort spielt ihm der Trainer den Ball in den Lauf. Er dribbelt ums Hütchen herum und im Slalom durch die sechs Stangen, den Ball immer eng am Fuß.",
     mv("n9", list(RP), delay=3.4), ps("b1", fu(*RP), delay=4.8), dr("n9", "b1", list(UM[0]), after=True, delay=0.6), *[dr("n9", "b1", list(p), after=True) for p in UM[1:]],
     *pendel("n10", L1, delay=0.4), *pendel("n4", L3, delay=2.4), *pendel("n8", L2, delay=2.8)),
   S("Doppelpass, schneller Haken zur Seite", "Nach der letzten Stange spielt er flach nach außen auf den zweiten Torwart und läuft Richtung Tor. Der Ball kommt zurück in den Lauf. Er dribbelt aufs Hütchendreieck zu und legt den Ball mit einem schnellen Haken nach links, außen ums Hütchen. Hinter ihm hat der Zweite schon den Ball vom Trainer.",
     ps("b1", fu(*POS["k2"]), delay=2.0), mv("n9", list(RP2), delay=5.0), ps("b1", fu(*RP2), delay=5.6),
     dr("n9", "b1", list(D1), delay=8.4), dr("n9", "b1", list(D2), after=True),
     mv("n4", list(RP), delay=12.4), ps("s1", fu(*RP), delay=13.8),
     *pendel("n8", L3, delay=3.0), *pendel("n10", L2, delay=6.0)),
   S("Kopf hoch, Abschluss, zurück zum Start", "Ein Kontakt nach vorn, Kopf hoch, und Schuss ins lange Eck. Punkte gibt's keine, hier zählen Tempo und saubere Technik. Er trabt zurück zum Start. Ist auch der Letzte wieder da, startet der Erste in die zweite Runde.",
     dr("n9", "b1", list(D3), delay=0.3), bl("n9", ECK, dauer=1.1, after=True), ps("b1", ECK, after=True), mv("k1", [30, 12], delay=1.6),
     *kette("n9", HEIM("n9"), delay=7.6), *kette("n4", UM[:4], delay=1.0, ball="s1"), mv("n8", list(RP), delay=4.0), *pendel("n10", L3, delay=5.0))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Die nächste Runde startet erst, wenn der Letzte zurück ist.", "Alle zurück, dann Runde zwei",
    "Die zweite Runde beginnt erst, wenn auch der Letzte nach seinem Abschluss wieder am Start steht. So bekommt jeder eine kurze Pause, und die Reihenfolge bleibt gleich. Nach vier Schüssen tauschen die beiden Torhüter die Plätze.",
    sp(n10=D3), [B("b1", *fu(*D3))] + ERSATZ,
    [S("Der Letzte kommt zum Abschluss", "Drei sind schon wieder am Start und holen Luft. Der Vierte kommt als Letzter zum Abschluss. Kopf hoch, und Schuss ins lange Eck.",
       bl("n10", ECK, dauer=1.1, delay=5.4), ps("b1", ECK, after=True), mv("k1", [30, 12], delay=5.8)),
     S("Vier Schüsse: Torhüter tauschen", "Das war der vierte Schuss, also tauschen die Torhüter. Der eine geht raus an den Rand, der andere kommt ins Tor. Der Schütze trabt solange zurück.",
       mv("k1", list(POS["k2"]), delay=2.6, bend=4), mv("k2", list(POS["k1"]), delay=2.6, bend=4), *kette("n10", HEIM("n10"), delay=7.0)),
     S("Alle da: Der Erste startet neu", "Jetzt ist auch der Letzte wieder da. Erst jetzt startet der Erste in die zweite Runde. Wieder bis zur ersten Linie und zurück.",
       *pendel("n9", L1, delay=3.6))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Nach zwei Runden gibt's drei Minuten Pause, dann startet ein anderer.", "Pause, dann neue Reihenfolge",
    "Nach zwei kompletten Runden machen alle drei Minuten Pause. Danach geht es in neuer Reihenfolge weiter. Wer vorher als Letzter gestartet ist, läuft jetzt vorneweg. So ist jeder einmal vorn dran und einmal hinten.",
    sp(), [B("b1", *fu(85.5, 49))] + ERSATZ,
    [S("Drei Minuten Pause, Plätze tauschen", "Zwei Runden sind durch. Drei Minuten Pause, trinken, durchatmen. Dann werden die Plätze am Start neu verteilt. Der Erste und der Letzte tauschen, die beiden in der Mitte auch.",
       mv("n9", [BAHN["n10"], YS], delay=6.4, bend=3), mv("n10", [BAHN["n9"], YS], delay=6.4, bend=3),
       mv("n4", [BAHN["n8"], YS], delay=9.0, bend=2), mv("n8", [BAHN["n4"], YS], delay=9.0, bend=2)),
     S("Der neue Erste sprintet los", "Und weiter geht's. Jetzt läuft der los, der vorher Letzter war. Erste Linie und zurück.",
       *pendel("n10", L1, delay=1.4, bahn="n9")),
     S("Der Nächste läuft mit", "Kaum ist er zurück, startet der Nächste. Der Ablauf bleibt gleich, nur die Reihenfolge ist neu.",
       *pendel("n10", L2, delay=1.2, bahn="n9"), *pendel("n8", L1, delay=1.2, bahn="n4"))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
