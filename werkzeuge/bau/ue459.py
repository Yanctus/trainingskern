import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# WU-25 (U18+, Woche 24 Phase 6), Aufwärmen für Verteidiger. Feld 15 x 25 Yards (= 14 x 23 m, gerundet 14 x 25 m), drei
# gleiche Bahnen. LANGES FELD QUER (Vorbild ue317.py): Das PDF (Bahnen von links nach rechts, übereinander) ist gegen den
# Uhrzeigersinn gedreht, nicht gespiegelt: Start unten, Dummy oben, die Bahnen nebeneinander. Feld x 9-89, y 4-52.
# Jede Bahn: Startstange (neon), links ein oranges, rechts ein gelbes Hütchen (Original rot und gelb; neon Hütchen,
# Ruf „Gelb“ wie UE-3xx), eine Stange mit Ball (der „Gegner“), ein Dummy am Ende.
# Nur ein Verteidiger je Bahn gezeichnet (3D-Abstand), sein Partner wartet laut Text am Start. Ein Trainer statt zwei,
# unten zwischen den Bahnen; in der Steigerung steht er oben neben dem Dummy der mittleren Bahn und wirft zum Kopfball.
# Nummern wie im PDF (3, 2, 8 laufen), keine Positionen: im Text „die Verteidiger“, „der Verteidiger“.
# Ablauf nach PDF, Ton und Video: Farbruf, Sprint ums Hütchen, seitlich stellen vor der Stange mit Ball, auf Ruf um den
# Dummy und außen zurück zum Start (Rückweg außen am gelben Hütchen vorbei; im PDF läuft er darüber).
# Fassungen: Key Coaching Point (tief bleiben, Arme raus, seitlich) als Coaching-Punkt, Progression (Kopfball über den
# Dummy zum Trainer) als Steigerung; dort nur die mittlere Bahn mit Spieler, der Kopfball geht knapp am Dummy vorbei
# (Linienprüfung, der Ball fliegt im Bogen darüber). Mehrfarben-Rufe (Ton) nur im Text.
# Sichtkegel: keiner (Reaktion auf Zuruf, kein Pass nach Blick; Text, Ton und Video geprüft). Kein Zweikampf (Stange mit Ball).
# Keine Dublette: UE-280 (Kopfball und Sprint auf Zuruf, ein Spieler, Stangen-Ruf ohne Stellen).
FX0, FX1, FY0, FY1 = 9, 89, 4, 52
LX = [22.3, 49, 75.7]                 # Mitte der drei Bahnen
WER = ["n3", "n2", "n8"]
T = P("T", "c", 35.6, 55.3, "T")
ERSATZ = [B("s1", 38.6, 55.8), B("s2", 41.1, 55.8)]
def start(L): return (L - 2.5, 48.5)
def jock(L): return (round(L + 2.6, 1), 28.8)
CONES = []
for L in LX:
    CONES += [C(L, 46, "neon", shape="stange"), C(L - 8, 35), C(L + 8, 35, "neon"), C(L, 23.5, shape="stange"), C(L + 1, 11, shape="dummy")]
LBALLS = [B(f"b{i+1}", round(L + 2.6, 1), 25) for i, L in enumerate(LX)]
def sp(T=T, **k):
    d = {w: start(L) for w, L in zip(WER, LX)}; d.update(k)
    return [P(i, "a", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "14 m")
def alle(f, d=0.4):
    # gleiche Bewegung in allen drei Bahnen, jede Kette startet mit delay und läuft mit after=True weiter
    out = []
    for w, L in zip(WER, LX):
        pts = [(round(x, 1), round(y, 1)) for x, y in f(L)]
        out += [mv(w, list(pts[0]), delay=d)] + [mv(w, list(p), after=True) for p in pts[1:]]
    return out
UMS_HUETCHEN = lambda L: [(L - 11.5, 36.5), (L - 10, 31), jock(L)]
STELLEN = lambda L: [(L + 5, 28.8), (L + 0.5, 28.8), jock(L)]
UM_DEN_DUMMY = lambda L: [(L - 4, 22), (L - 3, 7), (L + 5, 7)]
ZURUECK = lambda L: [(L + 12, 37), (L + 4, 50.5), start(L)]

u = {"title": "Auf Zuruf stellen und sprinten", "code": "UE-459", "kind": "Übungsform",
 "focuses": ["Verteidigen", "Schnelligkeit", "Erwärmung"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 10, "players_min": 6, "players_max": 9,
 "field_size": "14 x 25 m",
 "description": "Ein Aufwärmen nur für Verteidiger, in drei gleichen Bahnen. Auf den Farbruf des Trainers sprinten sie um ein Hütchen, stellen dann den Ball an der Stange und gehen nicht rein. Erst auf den nächsten Ruf geht es mit kurzen Schritten um den Dummy und zurück zum Start. Trainiert werden Reaktion, Stellungsspiel und Antritt.",
 "organisation": ["Aufbauen: Ein Feld von 14 mal 25 Metern mit drei gleichen Bahnen. In jeder Bahn steht unten eine Startstange, davor links ein oranges und rechts ein gelbes Hütchen, weiter vorn eine Stange mit einem Ball und am Ende ein Dummy.",
  "Verteilen: An jeder Startstange warten zwei oder drei Verteidiger. Der Trainer steht unten zwischen den Bahnen.",
  "Ablauf: Der Trainer ruft Orange oder Gelb. Die Ersten sprinten um das Hütchen dieser Farbe und stellen den Ball an der Stange wie einen Gegenspieler. Auf den nächsten Ruf sprinten sie um den Dummy und außen zurück zum Start. Später ruft er auch zwei Farben hintereinander.",
  "Wechsel: Am Start ist sofort der Nächste dran. Wer zurück ist, erholt sich kurz. Nach zehn Minuten ist Schluss."],
 "organisation_show": ORG,
 "coaching_points": ["Sofort los, wenn die Farbe kommt", "Tief bleiben, Arme raus", "Seitlich stehen, nicht reingehen", "Kurze Schritte um den Dummy"],
 "materials": ["6 Stangen", "3 orange Hütchen", "3 gelbe Hütchen", "3 Dummys", "Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Auf Zuruf stellen und sprinten. Ein Aufwärmen für Verteidiger in drei gleichen Bahnen. Der Ball an der Stange ist der Gegenspieler. Den stellst du, aber du gehst nicht rein.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": LBALLS + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Farbruf: Sprint ums Hütchen", "Der Trainer ruft eine Farbe, hier Orange. Sofort sprinten alle drei Verteidiger los, einmal ums orange Hütchen herum und dann zum Ball an der Stange.",
     *alle(UMS_HUETCHEN, d=2.4)),
   S("Seitlich stellen, nicht reingehen", "Jetzt stellen sie den Ball. Seitlich stehen, tief bleiben, auf den Fußballen. Mit kleinen Schritten hin und her, aber nicht reingehen.",
     *alle(lambda L: STELLEN(L) + [(L + 5, 28.8), jock(L)], d=1.6)),
   S("Nächster Ruf: um den Dummy und zurück", "Auf den nächsten Ruf geht's sofort los. Mit kurzen Schritten um den Dummy herum und außen zurück zum Start. Dort ist gleich der Nächste dran.",
     *alle(lambda L: UM_DEN_DUMMY(L) + ZURUECK(L), d=0.8))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Beim Stellen tief bleiben, die Arme raus und seitlich stehen.", "Tief bleiben, Arme raus",
    "Wer aufrecht steht, ist zu langsam. Die Verteidiger bleiben tief in den Knien, die Arme leicht raus für das Gleichgewicht, und sie stehen seitlich zum Ball. So können sie jederzeit die Richtung wechseln, wie im Spiel gegen einen Stürmer. Erst auf den Ruf geht es los.",
    sp(**{w: jock(L) for w, L in zip(WER, LX)}), LBALLS + ERSATZ,
    [S("Tief und seitlich hin und her", "Tief in die Knie, Arme leicht raus. Sie stehen seitlich und schieben mit kleinen, schnellen Schritten hin und her. Die Füße kreuzen nie.",
       *alle(lambda L: STELLEN(L) + [(L + 5, 28.8), jock(L)], d=1.4)),
     S("Ruf: kurze Schritte um den Dummy", "Jetzt kommt der Ruf. Sofort umdrehen und mit kurzen Schritten eng um den Dummy herum.",
       *alle(UM_DEN_DUMMY, d=1.2))]),
  V("Steigerung", "Und jetzt die Steigerung: Am Dummy wirft der Trainer den Ball hoch, und der Verteidiger köpft ihn über den Dummy zurück.", "Kopfball über den Dummy",
    "Der Trainer steht neben dem Dummy und wirft nacheinander in jede Bahn. Hier siehst du die mittlere Bahn. Der Verteidiger köpft den Ball im Bogen über den Dummy genau zurück zum Trainer, mal kurz, mal weit. Danach sprintet er um den Dummy und zurück zum Start.",
    [P("n2", "a", *jock(49), "2"), P("T", "c", 62, 6, "T")], LBALLS + [B("t1", 62.6, 6.6), B("s1", 65.5, 5.5), B("s2", 68, 5.5)],
    [S("Hoch geworfen, Kopfball zurück", "Der Verteidiger kommt nach vorn. Der Trainer wirft den Ball hoch, und er köpft ihn im Bogen über den Dummy zurück in seine Hände.",
       mv("n2", [46, 24], delay=0.4), mv("n2", [45, 17], after=True), ps("t1", [45.6, 17.6], delay=2.4), ps("t1", [62.6, 6.6], after=True)),
     S("Um den Dummy und zurück zum Start", "Dann sofort um den Dummy herum und außen zurück zum Start. Der Nächste wartet schon.",
       mv("n2", [46, 7], delay=0.3), mv("n2", [54, 7], after=True), *[mv("n2", list(p), after=True) for p in ZURUECK(49)])])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
