import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# PS-62 (U18+, Woche 5 Pre-Season). Quadrat von 30 Yards = 27 m (gerundet 25 x 25 m), der Länge nach in zwei Bahnen
# geteilt, oben und unten je ein Streifen als Passzonen (vier Passzonen in den Ecken).
# Ausrichtung wie im PDF (hochkant, Bahnen von oben nach unten). Feld x 28-72, y 6-50.
# Acht Spieler: PDF navy / Video blau -> Team Neon in der linken Bahn (Nummern 4, 5, 6, 7 wie im Video),
# PDF pink / Video rot -> Team Rot in der rechten Bahn, neu nummeriert 8, 9, 10, 11 (im Video 2, 3, 7, 8, die 7 doppelt).
# Die Teams spielen nicht gegeneinander, die Farben trennen nur die beiden Bahnen. Trainer links am Rand wie im PDF.
# Ablauf nach PDF, Ton und Video (0:15-0:46): Direktpässe außen-innen, auf Pfiff drehen die Inneren um und sprinten zum
# Partner auf der anderen Seite; auf „Sprint und Wechsel“ sprinten die Inneren durchs Feld nach außen zum Ball, die
# Äußeren rücken rein (Video 0:36-0:44). Die Sprintwege sind leicht gebogen, damit die zwei einer Bahn aneinander
# vorbeikommen (im PDF zwei Linien nebeneinander).
# „Turn and sprint“: Drehpfeil drehen() vor dem Sprint, kein Sichtkegel.
# Kein Sichtkegel im Original (Text, Ton und Video geprüft; Reaktion auf Pfiff). Kein Zweikampf. Keine Wertung: Ziel statt Punkte.
# Fassungen: PDF Key Coaching Point (Direktpass genau, beide Füße, miteinander reden) und Progression (Leiter und drei
# Minihürden in jeder Bahn: von oben nach unten durch die Leiter, von unten nach oben über die Hürden, wie im Video 0:52-0:58).
# Keine Dublette: UE-139 (Direktpass und Koordination: Gruppen in Reihen mit Runde ums Feld) und UE-346 laufen anders ab.
FX0, FX1, FY0, FY1 = 28, 72, 6, 50
YA, YB = 15.2, 40.8  # Linien der Passzonen
T = P("T", "c", 15, 28, "T")
ERSATZ = [B("s1", 18.5, 28.5), B("s2", 21, 28.5)]
XN, XR = 39, 61
TO, TI, BI, BO = 3, 18.5, 37.5, 53.5  # oben außen, oben innen, unten innen, unten außen
POS = {"n4": (XN, TO), "n7": (XN, TI), "n6": (XN, BI), "n5": (XN, BO), "r8": (XR, TO), "r9": (XR, TI), "r10": (XR, BI), "r11": (XR, BO)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
BAELLE = [B("b1", *fu(XN, TO)), B("b2", *fu(XN, BO)), B("b3", *fu(XR, TO)), B("b4", *fu(XR, BO))]
def hinher(ball, x, aussen, innen, n, delay):
    # n Direktpässe: außen -> innen -> außen ...
    return [ps(ball, fu(x, innen if i % 2 == 0 else aussen), delay=delay if i == 0 else None, after=i > 0) for i in range(n)]
def alle_paare(n, delay, versatz=0.3):
    return hinher("b1", XN, TO, TI, n, delay) + hinher("b2", XN, BO, BI, n, delay + versatz) \
        + hinher("b3", XR, TO, TI, n, delay + 2 * versatz) + hinher("b4", XR, BO, BI, n, delay + 3 * versatz)
def pfiff(delay, lauf=1.4):
    # oben innen dreht um und sprintet nach unten, unten innen nach oben (jeder rechts am anderen vorbei)
    m = []
    for i, (oben, unten, x) in enumerate((("n7", "n6", XN), ("r9", "r10", XR))):
        m += [drehen(oben, [x, BI], delay=delay + 0.1 * i), drehen(unten, [x, TI], delay=delay + 0.1 * i),
              mv(oben, [x, BI], bend=3, delay=delay + lauf + 0.1 * i), mv(unten, [x, TI], bend=3, delay=delay + lauf + 0.1 * i)]
    return m
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(50, FY0, 50, FY1), line(FX0, YA, FX1, YA), line(FX0, YB, FX1, YB)]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "25 m")
# Steigerung: Leiter links, drei Minihürden rechts in jeder Bahn
LX, HX, HY = (32.5, 54.5), (45.5, 67.5), (22.5, 28, 33.5)
GERAET = [dict(leiter(x, 28, senkrecht=True), id=f"l{i + 1}") for i, x in enumerate(LX)] \
    + [C(x, y, shape="huerde_ou", id=f"h{i + 1}{j + 1}") for i, x in enumerate(HX) for j, y in enumerate(HY)]
def kette(who, punkte, delay=None):
    return [mv(who, punkte[0], delay=delay)] + [mv(who, p, after=True) for p in punkte[1:]]

u = {"title": "Direktpass, Pfiff, Sprint", "code": "UE-427", "kind": "Übungsform",
 "focuses": ["Passspiel", "Schnelligkeit", "Kondition"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "tags": ["Vorbereitung"], "duration_minutes": 15, "players_min": 8, "players_max": 8,
 "field_size": "25 x 25 m",
 "description": "Acht Spieler arbeiten in zwei Bahnen. In jeder Bahn stehen zwei außen mit Ball und zwei innen, und jedes Paar spielt direkt hin und her. Auf den Pfiff drehen sich die Inneren um und sprinten zum Partner auf der anderen Seite, dort geht es sofort mit Direktpässen weiter. Auf Kommando tauschen Innere und Äußere die Rollen.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 25 Metern, der Länge nach in zwei Bahnen geteilt. Oben und unten trennt je eine Linie einen Streifen ab, das sind die vier Passzonen.",
  "Verteilen: Vier Spieler pro Bahn, links Team Neon, rechts Team Rot. Je einer steht oben und unten mit Ball außerhalb des Feldes. Zwei stehen innen an den Linien, jeder mit dem Gesicht zu seinem Partner außen. Der Trainer steht mit Pfeife und Ersatzbällen am Rand.",
  "Ablauf: Jedes Paar spielt mit einem Kontakt hin und her. Auf den Pfiff drehen sich die Inneren um, sprinten auf die andere Seite und spielen dort mit dem anderen Partner weiter. So geht es von Pfiff zu Pfiff.",
  "Wechsel: Auf das Kommando Sprint und Wechsel sprinten die Inneren durchs Feld nach außen zum Ball auf der anderen Seite. Die Äußeren rücken rein und sind die neuen Sprinter. Nach einer festen Zeit gibt es zwei bis drei Minuten Pause, dann folgt der nächste Durchgang."],
 "organisation_show": ORG,
 "coaching_points": ["Flach und genau auf den Fuß, mit einem Kontakt", "Beide Füße benutzen", "Auf den Pfiff sofort drehen und lossprinten", "Voll durchziehen bis zum Partner"],
 "materials": ["Bälle", "2 Koordinationsleitern", "6 Minihürden", "Leibchen"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Direktpass, Pfiff, Sprint. Vier Paare spielen sich den Ball direkt zu. Auf den Pfiff drehen sich die Inneren um und sprinten zum Partner auf der anderen Seite. Dort geht es sofort weiter.",
 "board": {"lines": LINES, "goals": [], "cones": [], "players": sp(), "balls": BAELLE + ERSATZ,
  "steps": [
   S("Vier Paare, immer direkt", "Vier Paare, vier Bälle. Die Äußeren spielen flach rein, und die Inneren lassen den Ball direkt zurückprallen. Hin und her, immer mit einem Kontakt.",
     *alle_paare(4, 1.6)),
   S("Pfiff: umdrehen und sprinten", "Dann pfeift der Trainer. Die vier Inneren drehen sich sofort um und sprinten auf die andere Seite. Die Bälle warten so lange außen.",
     *pfiff(1.6)),
   S("Drüben sofort weiterpassen", "Drüben kommt gleich der erste Ball. Wieder direkt zurück, hin und her, obwohl der Puls oben ist. Beim nächsten Pfiff geht es genauso zurück.",
     *alle_paare(4, 0.4)),
   S("Sprint und Wechsel: Rollen tauschen", "Irgendwann ruft der Trainer: Sprint und Wechsel. Die Inneren sprinten durchs ganze Feld zum Ball auf der anderen Seite. Die Äußeren rücken rein und sind jetzt die Sprinter. Nach einer festen Zeit gibt es zwei bis drei Minuten Pause, dann kommt der nächste Durchgang.",
     mv("n6", [XN, BO], bend=4, delay=3.4), mv("n7", [XN, TO], bend=4, delay=3.4), mv("r9", [XR, BO], bend=4, delay=3.5), mv("r10", [XR, TO], bend=4, delay=3.5),
     mv("n4", [XN, TI], bend=2, delay=7.4), mv("n5", [XN, BI], bend=2, delay=7.4), mv("r8", [XR, TI], bend=2, delay=7.5), mv("r11", [XR, BI], bend=2, delay=7.5),
     *alle_paare(2, 10.6))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Genau passen, mit einem Kontakt, und dabei miteinander reden.", "Genau passen, laut ansagen",
    "Direkt spielen klappt nur, wenn der Pass genau kommt. Flach, auf den Fuß und mit dem richtigen Tempo. Beide Füße benutzen, mal rechts, mal links. Dazu reden die Partner miteinander, beim Anspielen und beim Zurückspielen. Nach dem Sprint zählt der erste Pass am meisten, denn da ist der Kopf noch beim Laufen.",
    sp(), BAELLE + ERSATZ,
    [S("Flach auf den Fuß, direkt zurück", "Der Pass kommt flach und genau auf den Fuß, sonst geht direkt gar nichts. Mal mit rechts, mal mit links. Und beide reden dabei, beim Anspielen und beim Zurückspielen.",
       *alle_paare(6, 0.6)),
     S("Nach dem Sprint: erster Pass genau", "Pfiff, umdrehen, Sprint. Jetzt wird es schwer, denn die Beine sind schnell und der Ball soll trotzdem ruhig bleiben. Kurz abbremsen, ansagen, und der erste Pass kommt wieder genau.",
       *pfiff(0.3, lauf=1.2), *alle_paare(2, 8.4))]),
  V("Steigerung", "Und jetzt die Steigerung: Auf dem Sprintweg liegt eine Leiter und stehen drei Hürden.", "Mit Leiter und Hürden",
    "In jeder Bahn liegt jetzt zwischen den Passzonen eine Leiter, daneben stehen drei Minihürden. Wer von oben nach unten sprintet, läuft durch die Leiter. Wer von unten nach oben sprintet, springt über die Hürden. Die Schritte bleiben kurz und schnell. Der Pass danach soll trotzdem genau kommen.",
    sp(), BAELLE + ERSATZ,
    [S("Durch die Leiter, über die Hürden", "Wieder der Pfiff, wieder umdrehen. Aber jetzt läuft keiner mehr geradeaus. Wer von oben kommt, geht mit schnellen Schritten durch die Leiter. Wer von unten kommt, springt über die drei Hürden.",
       drehen("n7", [XN, BI], delay=1.0), drehen("n6", [XN, TI], delay=1.0), drehen("r9", [XR, BI], delay=1.1), drehen("r10", [XR, TI], delay=1.1),
       *kette("n7", [[LX[0], 19.5], [LX[0], 36.5]], delay=5.0), *kette("r9", [[LX[1], 19.5], [LX[1], 36.5]], delay=5.1),
       *kette("n6", [[HX[0], 36.5], [HX[0], 19.5]], delay=8.6), *kette("r10", [[HX[1], 36.5], [HX[1], 19.5]], delay=8.7)),
     S("Raus aus dem Gerät, direkt weiter", "Raus aus der Leiter, runter von der letzten Hürde, und schon ist der Partner da. Der Ball kommt sofort, und wieder geht es direkt hin und her.",
       mv("n7", [XN, BI], delay=0.3), mv("n6", [XN, TI], delay=0.3), mv("r9", [XR, BI], delay=0.4), mv("r10", [XR, TI], delay=0.4),
       *alle_paare(4, 3.6))],
    cones=GERAET)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
