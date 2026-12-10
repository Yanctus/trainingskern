import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Neues Aufwärmen (Auftrag START_AUFWAERMEN.md, kein Original). Paare im Abstand von 6 m (20 Einheiten, 3,33 je Meter).
# Drei Paare gezeigt: Neon spielt mit dem Fuß, Rot wirft (Wurf wie ein Pass gezeichnet, Ball in den Händen = am Spieler).
# Kein Feld, keine Hütchen (nicht im Text); nur die Maßlinie 6 m. Trainer rechts außen mit zwei Ersatzbällen.
# Kein Sichtkegel, kein Zweikampf. Einbeinstand und Kniebeuge sind auf der Tafel nicht darstellbar, nur im Text.
T = P("T", "c", 84, 12, "T")
ERSATZ = [B("s1", 88, 12.6), B("s2", 88, 15.2)]
YS = (12, 30, 48)
NX, RX = 40, 60
def sp(): return [P("n%d" % (k + 1), "a", NX, y, str(k + 1)) for k, y in enumerate(YS)] + \
                 [P("r1%d" % (k + 1), "b", RX, y, "1%d" % (k + 1)) for k, y in enumerate(YS)] + [T]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
BAELLE = [B("b%d" % (k + 1), *fu(RX, y)) for k, y in enumerate(YS)] + ERSATZ
DIMS = [{"x1": NX, "y1": 58.6, "x2": RX, "y2": 58.6, "text": "6 m"}]
def hin(delay): return [ps("b%d" % (k + 1), fu(NX, y), delay=delay) for k, y in enumerate(YS)]
def her(delay): return [ps("b%d" % (k + 1), fu(RX, y), delay=delay) for k, y in enumerate(YS)]

u = {"title": "Auf einem Bein passen", "code": "UE-524", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Koordination", "Ballannahme"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 4, "players_max": 20,
 "field_size": "Paare, 6 m Abstand",
 "description": "Zwei Partner stehen sich in sechs Metern Abstand gegenüber, beide auf einem Bein. Einer wirft, der andere spielt mit der Innenseite zurück in die Hände, ohne den zweiten Fuß abzusetzen. Nach zehn Würfen wird das Bein gewechselt, dann die Rollen. Das schult Gleichgewicht und Stabilität in Knie und Sprunggelenk.",
 "organisation": ["Aufbauen: Kein Feld nötig. Die Paare verteilen sich mit genug Platz zueinander, Abstand zum Partner sechs Meter.",
  "Verteilen: Immer zwei Spieler mit einem Ball, einer von Team Neon, einer von Team Rot. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Beide stehen auf einem Bein. Rot wirft von unten, Neon spielt mit der Innenseite zurück in die Hände. Der zweite Fuß bleibt in der Luft.",
  "Wertung/Wechsel: Zehn Würfe, dann Bein wechseln, dann Rollen tauschen. Jüngere: kürzerer Abstand, kurz absetzen erlaubt. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Standbein leicht gebeugt", "Knie über dem Fuß, nicht nach innen", "Oberkörper ruhig, Bauch fest", "Genau in die Hände spielen"],
 "materials": ["1 Ball pro Paar", "Leibchen in zwei Farben", "Ersatzbälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Auf einem Bein passen. Ein Aufwärmen für Gleichgewicht und stabile Gelenke, immer zu zweit. Hier siehst du drei Paare, es dürfen gern mehr sein.",
 "board": {"lines": [], "cones": [], "goals": [], "players": sp(), "balls": BAELLE,
  "steps": [
   S("Beide auf einem Bein, Rot wirft", "Die Paare stehen sich in sechs Metern Abstand gegenüber, beide auf einem Bein. Der Rote wirft den Ball von unten zu.",
     *hin(5.4)),
   S("Innenseite zurück in die Hände", "Sein Partner spielt mit der Innenseite zurück, genau in die Hände. Der zweite Fuß bleibt in der Luft.",
     *her(0.4)),
   S("Zehn Würfe, dann wechseln", "So geht's zehnmal hin und her. Dann wird das Bein gewechselt, und danach tauschen die beiden die Rollen.",
     *hin(0.4), *her(2.2))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Flacher Pass statt Wurf.", "Flacher Pass statt Wurf",
    "Jetzt wird nicht mehr geworfen. Der Partner spielt flach in den Fuß, und auch er bleibt dabei auf einem Bein. Der andere nimmt auf einem Bein an und spielt zurück. Erst wenn der Ball ruhig liegt, kommt der Rückpass.",
    sp(), [B("b%d" % (k + 1), *fu(RX, y)) for k, y in enumerate(YS)] + ERSATZ,
    [S("Flach in den Fuß, annehmen", "Jetzt kommt der Ball flach in den Fuß. Er nimmt auf einem Bein an und legt ihn sich kurz vor.",
       *hin(0.4), *[dr("n%d" % (k + 1), "b%d" % (k + 1), [NX + 2, y], delay=2.4) for k, y in enumerate(YS)]),
     S("Rückpass, immer noch auf einem Bein", "Dann der Rückpass, immer noch auf einem Bein. Erst nach zehn Pässen wird gewechselt.",
       *her(0.4))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Vor jedem Pass eine kleine Kniebeuge auf einem Bein.", "Kniebeuge vor jedem Pass",
    "Vor jedem Rückpass geht der Spieler auf dem Standbein in eine kleine Kniebeuge und kommt wieder hoch. Das Knie zeigt dabei nach vorn, nicht nach innen. Dann kommt der Wurf, und er spielt sauber zurück.",
    sp(), BAELLE,
    [S("Kleine Kniebeuge, dann der Wurf", "Erst eine kleine Kniebeuge auf dem Standbein, das Knie zeigt nach vorn. Dann kommt der Wurf.",
       *hin(4.6)),
     S("Sauber zurück in die Hände", "Er spielt sauber zurück in die Hände und geht gleich in die nächste Kniebeuge.",
       *her(0.4))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
