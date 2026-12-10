import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# PS-107 (U18+, Woche 6 Pre-Season). 20 x 30 Yards = 18 x 27 m (gerundet 18 x 25 m), in der Mitte geteilt: eine Hälfte
# Spielfeld (4 gegen 4 auf zwei Minitore), eine Hälfte Parcours (Leiter, sechs Minihürden, vier Ringe, vier Stangen als Viereck).
# LANGES FELD QUER (Verhältnis 1,5; Vorbild ue317.py/ue420.py): Das PDF steht hochkant, hier um 90 Grad gegen den Uhrzeigersinn
# gedreht (nicht gespiegelt): Parcours links, Spielfeld rechts, Minitore oben und unten, Trainer unten an der Mittellinie.
# DREI TEAMS: PDF pink -> Team Neon (3, 6, 7, 9), PDF navy -> Team Rot (neu nummeriert 2, 4, 5, 8, weil die Nummern doppelt
# sind), PDF gelb (Parcours) -> das dritte Team als neutrale Figuren (10, 11, 12, 14).
# Der Torschütze trägt die 9 (im PDF die 3), damit er im Text „der Neuner“ heißen kann.
# TENNISBÄLLE wie im Original: acht Tennisbälle (shape "tennisball", mit id, sie werden getragen: Lauf mit ball="k1").
# Seit 10.12.2026 kennt die Tafel Tennisbälle (vorher standen hier Hütchen).
# Ablauf nach PDF, Ton und Video (0:25-0:50): Treffer -> Sprint in den Parcours -> der nächste Parcours-Spieler will fangen ->
# im Stangenviereck sicher -> Hütchen ans eigene Tor. Das Spiel läuft mit einem neuen Ball vom Trainer weiter (Video 0:33).
# Laufrichtung im Parcours im Original offen: hier Leiter, an der Mittellinie hoch, Hürden, Ringe, immer im Kreis.
# Positionen im Spielfeld im Raster (3D-Abstand), Team Rot so gestellt, dass keine Passbahn zugestellt ist.
# Fassungen: PDF Key Coaching Point (Lücke zwischen den Fängern erkennen, im Viereck sicher) und Progression (statt Hütchen
# ein Ball vom Trainer und eins gegen eins auf ein drittes Minitor an der Grundlinie; Hütchen und Ringe sind wie im PDF weg).
# Sichtkegel: Text und Ton „scan and identify the best route“, „scanning for gaps“; im PDF/Video (0:50-0:53) ist der Kegel
# beim Torschützen eingezeichnet, der die Lücke sucht. Er ist dort ein Läufer ohne Ball: nach der Sichtkegel-Regel (nie bei
# Läufern) kein Kegel im Coaching-Punkt. Der Kegel steht in der Steigerung: Der Neuner schaut zum Trainer, nimmt den Ball an,
# der Kegel schwenkt nach vorn (dazu Drehpfeil), dann geht er ins Eins gegen eins.
# Zweikampf: keiner mit abnehmen()/spitzeln(), im Eins gegen eins setzt sich der Angreifer durch (wie im PDF).
# Keine Dublette: UE-112 und UE-214 (Hütchen holen) haben keinen Parcours mit Fängern und kein 4 gegen 4 mit drittem Team.
FX0, FX1, FY0, FY1, MX = 9, 89, 4, 51, 49
T = P("T", "c", 52.5, 55.3, "T")  # unten an der Seitenlinie, neben der Mittellinie
ERSATZ = [B("s1", 56, 55.8), B("s2", 58.5, 55.8)]
START_L, ENDE_L, START_H, ENDE_H = (17.5, 46.5), (44, 41), (43.5, 9), (14, 11.5)  # Stationen im Parcours
POS = {"n6": (69.5, 10), "n3": (52.5, 25), "n7": (86.5, 24), "n9": (78, 38),
       "r8": (61, 27), "r5": (78, 22), "r2": (61, 43), "r4": (69.5, 43),
       "t10": START_L, "t11": ENDE_L, "t12": START_H, "t14": ENDE_H}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, {"n": "a", "r": "b", "t": "t"}[i[0]], x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None, **k):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = (k.get(i_or_x) or POS[i_or_x]) if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kette(who, punkte, delay=None, **k):
    return [mv(who, list(punkte[0]), delay=delay, **k)] + [mv(who, list(p), after=True, **k) for p in punkte[1:]]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1)]
TORE = [{"x": 69, "y": FY0, "side": "top"}, {"x": 69, "y": FY1, "side": "bottom"}]
TOR3 = {"x": FX0, "y": 27.5, "side": "left"}  # Steigerung: drittes Minitor an der Grundlinie hinter dem Parcours
STANGEN = [(21.5, 17), (38, 17), (21.5, 38), (38, 38)]
HUERDEN = [(x, 8.5) for x in (39, 35.5, 32, 28.5, 25, 21.5)]
RINGE = [(13.5, 18), (16.5, 23.5), (13.5, 29), (16.5, 34.5)]
BEUTE = {"k1": (33.5, 29.5), "k2": (26, 22.5), "k3": (31, 22), "k4": (28.5, 26.5), "k5": (25, 30), "k6": (30, 31.5),
         "k7": (34, 25), "k8": (27.5, 34)}
CONES = [C(x, y, shape="stange") for x, y in STANGEN] + [leiter(29, 46.5)] + [C(x, y, shape="huerde") for x, y in HUERDEN] \
    + [ring(x, y) for x, y in RINGE] + [C(x, y, "neon", id=i, shape="tennisball") for i, (x, y) in BEUTE.items()]
# Steigerung: eigene Geräte (alle mit id), ohne Ringe und ohne Tennisbälle
CONES2 = [C(x, y, shape="stange", id=f"st{i}") for i, (x, y) in enumerate(STANGEN, 1)] + [dict(leiter(29, 46.5), id="le1")] \
    + [C(x, y, shape="huerde", id=f"hu{i}") for i, (x, y) in enumerate(HUERDEN, 1)]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "18 m", rx=94)
# Wege im Parcours (gegen den Uhrzeigersinn): Leiter, an der Mittellinie hoch, Hürden, Ringe
W_LEITER = [(21, 46.5), (37, 46.5), ENDE_L]
W_HOCH = [START_H]
W_HUERDEN = [(40.5, 8.5), (20, 8.5), ENDE_H]
W_RINGE = RINGE + [START_L]
REIN = [[66, 36], [50, 31], [35.5, 30.5]]  # vom Minitor quer durchs Feld bis an den ersten Tennisball im Viereck
HEIM = [[41, 19.5], [63.5, 7]]  # zurück ans eigene Tor (oben)

u = {"title": "Treffer zählt nur mit Tennisball", "code": "UE-428", "kind": "Spielform",
 "focuses": ["Umschalten", "Schnelligkeit", "Koordination"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "tags": ["Vorbereitung"], "duration_minutes": 15, "players_min": 12, "players_max": 15,
 "field_size": "18 x 25 m",
 "description": "Drei Teams auf einem geteilten Feld. In der einen Hälfte spielen Team Neon und Team Rot vier gegen vier auf zwei Minitore, in der anderen läuft das dritte Team durch einen Parcours mit Leiter, Hürden und Ringen. Wer trifft, sprintet sofort in den Parcours und holt einen Tennisball aus dem Stangenviereck in der Mitte. Fängt ihn ein Spieler aus dem Parcours vorher, zählt der Treffer nicht.",
 "organisation": ["Aufbauen: Ein Feld von 18 mal 25 Metern mit einer Mittellinie. Die eine Hälfte ist das Spielfeld mit zwei Minitoren. In der anderen liegen eine Leiter, sechs Minihürden und vier Ringe. In ihrer Mitte bilden vier Stangen ein Viereck, darin liegen acht Tennisbälle.",
  "Verteilen: Drei Teams mit je vier Spielern. Team Neon und Team Rot spielen vier gegen vier, das dritte Team läuft durch den Parcours. Der Trainer steht mit Bällen an der Mittellinie.",
  "Ablauf: Das dritte Team läuft im Kreis durch Leiter, Hürden und Ringe. Wer im Spiel trifft, sprintet in den Parcours und holt einen Tennisball aus dem Viereck. Die Spieler im Parcours versuchen, ihn vorher zu fangen. Im Viereck und auf dem Rückweg ist er sicher. Der Trainer spielt sofort den nächsten Ball ein.",
  "Wertung und Wechsel: Jeder Tennisball am eigenen Tor gibt einen Punkt. Wird der Torschütze gefangen, zählt sein Treffer nicht. Nach zwei Minuten geht das Team mit weniger Tennisbällen in den Parcours, das dritte Team spielt."],
 "organisation_show": ORG,
 "coaching_points": ["Nach dem Treffer sofort umschalten und lossprinten", "Kopf hoch: Wo ist die Lücke zwischen den Fängern?", "Im Parcours wach bleiben, der Nächste am Mann fängt", "Ball weg? Sofort nachsetzen und zurücklaufen"],
 "materials": ["2 Minitore", "4 Stangen", "1 Koordinationsleiter", "6 Minihürden", "4 Ringe", "8 Tennisbälle", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Treffer zählt nur mit Tennisball. Vier gegen vier auf zwei Minitore, und nebenan läuft das dritte Team durch den Parcours. Wer trifft, sprintet rüber und holt einen Tennisball aus der Mitte. Wird er vorher gefangen, zählt der Treffer nicht.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n6"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Vier gegen vier, nebenan der Parcours", "Team Neon und Team Rot spielen vier gegen vier auf die Minitore. Nebenan arbeitet das dritte Team. Durch die Leiter, an der Mittellinie hoch, über die Hürden und durch die Ringe. Immer im Kreis.",
     ps("b1", fu("n3"), delay=0.6), mv("r8", [57.5, 27.5], delay=0.9), ps("b1", fu("n6"), delay=2.8), mv("r8", [61, 24], delay=3.1),
     *kette("t10", W_LEITER, delay=5.6), *kette("t11", W_HOCH, delay=6.0), *kette("t12", W_HUERDEN, delay=6.4), *kette("t14", W_RINGE, delay=6.8)),
   S("Treffer ins Minitor", "Jetzt geht's schnell. Neon spielt raus auf den Flügel und von da steil in die Spitze. Der Neuner schiebt ins Minitor ein. Der Treffer zählt aber noch nicht.",
     ps("b1", fu("n7"), delay=1.2), mv("r5", [82, 20.5], delay=1.5), mv("n9", [78, 44], delay=2.6), ps("b1", fu(78, 44), delay=3.2),
     ps("b1", [69.8, 52.4], delay=5.6)),
   S("Sofort rüber in den Parcours", "Der Neuner schaltet sofort um und sprintet rüber in den Parcours. Der Nächste vom dritten Team will ihn fangen, kommt aber zu spät. Im Stangenviereck ist der Neuner sicher. Und der Trainer spielt schon den nächsten Ball zu Team Rot.",
     *kette("n9", REIN, delay=1.0), *kette("t10", [[46.5, 34.5], [41.5, 33.5]], delay=2.7),
     ps("s1", fu("r2"), delay=11.0)),
   S("Tennisball ans eigene Tor: Punkt", "Er schnappt sich einen Tennisball und läuft zurück. Fangen darf ihn jetzt keiner mehr. Den Tennisball legt er neben das eigene Tor, und das gibt einen Punkt für Team Neon. Rot greift mit dem neuen Ball schon an.",
     *kette("n9", HEIM, delay=1.2, ball="k1"), ps("s1", fu("r4"), delay=9.5), mv("r8", [63, 34], delay=9.8), mv("n6", [68, 18], delay=10.0))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Erst die Lücke sehen, dann Vollgas.", "Lücke sehen, dann Vollgas",
    "Nach dem Treffer nicht blind losrennen. Kopf hoch: Wo stehen die Fänger, und wo ist die Lücke zwischen ihnen? Dann mit einem Antritt mitten durch. Im Stangenviereck ist der Torschütze sicher, und zurück läuft er frei.",
    sp(n9=(78, 44)), [B("b1", 69.8, 52.4)] + ERSATZ,
    [S("Kopf hoch: Wo stehen die Fänger?", "Treffer für Neon, der Neuner läuft los. Aber nicht blind. Kopf hoch! An der Mittellinie kommen ihm zwei Fänger entgegen, von jeder Seite einer. Dazwischen ist die Lücke.",
       *kette("n9", [[66, 36], [57.5, 32]], delay=1.6), mv("t11", [45.5, 38], delay=6.2), mv("t12", [45, 21.5], delay=6.5)),
     S("Antritt mitten durch", "Jetzt der Antritt, mit Vollgas mitten durch. Beide greifen ins Leere. Zwischen den Stangen ist er sicher.",
       *kette("n9", [[50, 30.5], [35.5, 30.5]], delay=0.8), mv("t11", [43.5, 34], delay=1.6), mv("t12", [43.5, 26], delay=1.6)),
     S("Frei zurück: Punkt", "Tennisball nehmen und zurück. Auf dem Rückweg darf ihn keiner mehr fangen. Er legt den Tennisball ans eigene Tor, und das gibt einen Punkt für Team Neon.",
       *kette("n9", HEIM, delay=1.0, ball="k1"))]),
  V("Steigerung", "Und jetzt die Steigerung: Statt Tennisbällen gibt's ein Eins gegen eins im Parcours.", "Eins gegen eins im Parcours",
    "Die Tennisbälle und die Ringe kommen raus, an die Grundlinie hinter dem Parcours kommt ein drittes Minitor. Wer im Spiel trifft, bekommt vom Trainer einen neuen Ball und geht ins Eins gegen eins gegen den nächsten Spieler aus dem Parcours. Trifft er auch dort, zählt sein Treffer. Verliert er den Ball oder schießt er vorbei, ist der Treffer weg.",
    sp(n9=(78, 43), t11=(38.5, 46.5), t14=(16, 20)), [B("b1", *fu(78, 43))] + ERSATZ,
    [S("Treffer, aber noch nicht sicher", "Der Neuner trifft ins Minitor. Sicher ist der Treffer damit noch nicht. Er sprintet rüber an die Mittellinie.",
       ps("b1", [69.8, 52.4], delay=0.5), *kette("n9", [[66, 36], [46, 31]], delay=3.0)),
     S("Neuer Ball vom Trainer", "Blick zum Trainer, und der spielt ihm einen neuen Ball zu. Aus dem Parcours kommt schon der Nächste und stellt sich ihm in den Weg.",
       bl("n9", [52.5, 55.3], delay=0.3), ps("s1", fu(46, 31), after=True), mv("t14", [28, 28], delay=4.2)),
     S("Aufdrehen und ins Duell", "Er dreht auf, der Blick geht nach vorn. Mit Tempo auf den Verteidiger zu, kurz antäuschen und außen an ihm vorbei.",
       bl("n9", [28, 30], von=[52.5, 55.3], dauer=1.3), drehen("n9", [28, 30], delay=0.4), dr("n9", "s1", [36, 30.5], after=True),
       dr("n9", "s1", [29, 35], after=True), dr("n9", "s1", [20.5, 30], after=True), mv("t14", [30.5, 30.5], delay=3.4), mv("t14", [25, 31], after=True)),
     S("Abschluss: Treffer gesichert", "Abschluss ins Minitor an der Grundlinie. Jetzt erst zählt der Treffer, und das gibt einen Punkt für Team Neon. Hätte er das Duell verloren, wäre auch sein Treffer weg.",
       ps("s1", [8.2, 27.8], delay=0.4))],
    cones=CONES2, goals=TORE + [TOR3])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
