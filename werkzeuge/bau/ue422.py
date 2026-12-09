import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# PS-86 (U18+, Woche 2 Pre-Season). Ganzer Platz (65 x 100 m), vier Hütchen am Mittelkreis, je drei Spieler an jeder Ecke.
# GROSSFELD QUER (Vorbild ue319.py): Tore links und rechts, echte Platzlinien, massstab "gross". Feld x 10-90, y 6-52 (etwas
# kleiner als bei ue319, damit die Wartenden außen an den Ecken auf die Tafel passen).
# Ablauf nach PDF, Ton und Video (0:11-0:20): Aus jeder Ecke startet einer, alle vier gleichzeitig. Sprint rein zu einem Hütchen
# am Mittelkreis und raus zur nächsten Ecke, gegen den Uhrzeigersinn. Nach drei Hütchen ist der Nächste dran.
# Mit Ball starten wie im Video die zwei Ecken schräg gegenüber (oben rechts und unten links); das PDF beschriftet nur
# „two with a ball and two without“. Annahme: Wer mit Ball ankommt, legt ihn an der Ecke ab (Original offen).
# Ein Team (Team Neon, Nummern 2-13), in der Steigerung zwei Teams: Team Neon 2-7 in der rechten Hälfte, Team Rot 12-17 links,
# zwei neutrale Torhüter. Der Trainer steht unten an der Seitenlinie auf Höhe der Mittellinie (im Video im Mittelkreis).
# Fassungen: PDF Key Coaching Point (Zeiten stoppen, Wettkampf) und Progression (Sprint zum Mittelkreis, ums Hütchen, Ablage
# von der anderen Ecke, Abschluss; Treffer zwei Punkte, Schuss aufs Tor ein Punkt, zuerst fertig fünf Punkte).
# In der Steigerung stehen die acht Zusatzhütchen 2,5 Einheiten neben der Laufbahn (im PDF genau auf der Linie).
# Kein Sichtkegel im Original (Text, Ton und Video geprüft). Kein Zweikampf.
FX0, FX1, FY0, FY1 = 10, 90, 6, 52
MX, MY = 50, 29
T = P("T", "c", 50, 55.3, "T")  # unten an der Seitenlinie auf Höhe der Mittellinie
ERSATZ = [B("s1", 53.5, 55.8), B("s2", 56, 55.8)]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sym(p): return [round(100 - p[0], 1), round(58 - p[1], 1)]  # Punktspiegelung an der Platzmitte
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1, dashed=False), {"type": "circle", "x": MX, "y": MY, "r": 6.8},
         rect(FX0, MY - 14.3, 13.2, 28.6), rect(FX1 - 13.2, MY - 14.3, 13.2, 28.6), rect(FX0, MY - 6.5, 4.4, 13), rect(FX1 - 4.4, MY - 6.5, 4.4, 13)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "100 m", "65 m")[:1]
KREIS = {"N": (50, 22.2), "W": (43.2, 29), "S": (50, 35.8), "E": (56.8, 29)}
AN = {"N": [50, 20], "W": [41, 29], "S": [50, 38], "E": [59, 29]}  # Wendepunkt außen am Hütchen
# Ecken: Startplatz und zwei Wartende außen daneben
ECKE = {"OR": (89, 7.5), "OL": (11, 7.5), "UL": (11, 50.5), "UR": (89, 50.5)}
WARTE = {"OR": [(95.5, 3.5), (82.5, 3)], "OL": [(4.5, 3.5), (17.5, 3)], "UL": [(4.5, 54.5), (17.5, 55.2)], "UR": [(95.5, 54.5), (82.5, 55.2)]}
# gegen den Uhrzeigersinn: Ecke -> Hütchen -> nächste Ecke
WEG = {"OR": ("N", "OL"), "OL": ("W", "UL"), "UL": ("S", "UR"), "UR": ("E", "OR")}
START = {"n2": "OR", "n5": "OL", "n8": "UL", "n11": "UR"}
BALL = {"n2": "b1", "n8": "b2"}
def sp():
    out, nr = [], 2
    for e in ("OR", "OL", "UL", "UR"):
        for x, y in [ECKE[e]] + WARTE[e]:
            out.append(P(f"n{nr}", "a", x, y, str(nr))); nr += 1
    return out + [T]
BAELLE = [B("b1", *fu(*ECKE["OR"])), B("b2", *fu(*ECKE["UL"])), B("b3", *fu(*WARTE["OR"][0])), B("b4", *fu(*WARTE["OR"][1])),
          B("b5", *fu(*WARTE["UL"][0])), B("b6", *fu(*WARTE["UL"][1]))] + ERSATZ
def lauf(who, to, **k): return dr(who, BALL[who], to, **k) if who in BALL else mv(who, to, **k)
def strecke(ecken, rein=True, raus=True, runden=1, delay=None):
    # alle vier gleichzeitig: jeder von seiner Ecke rein zum Hütchen und/oder raus zur nächsten Ecke
    out = []
    for who, e in ecken.items():
        erst = True
        for _ in range(runden):
            h, ziel = WEG[e]
            if rein:
                out.append(lauf(who, AN[h], **({"delay": delay} if erst and delay else {"after": True} if not erst else {}))); erst = False
            if raus:
                out.append(lauf(who, list(ECKE[ziel]), **({"delay": delay} if erst and delay else {"after": True} if not erst else {}))); erst = False
                e = ziel
    return out
def weiter(ecken, n=1):
    d = dict(ecken)
    for _ in range(n): d = {w: WEG[e][1] for w, e in d.items()}
    return d

# Steigerung: Team Neon rechts, Team Rot links (punktgespiegelt), Torhüter neutral
PA, PB, PC, PD, RCV = [59, 31], [54.4, 29], [59, 27], [63.2, 24.3], [71, 19.2]  # Laufweg des ersten Neon-Läufers ab der Ecke unten rechts
def quer(p): return [p[0], round(58 - p[1], 1)]  # dieselbe Bahn von der oberen Ecke aus
ZUSATZ = [(78.3, 46.5), (68, 39.9), (78.3, 11.45), (68, 18.1)]
# Das dritte gespiegelte Hütchen liegt etwas weiter außen (21, 47.8 statt 21.7, 46.55): Die Ablage von Team Rot startet am Fuß
# (x + 0,6) und käme dem Hütchen sonst zu nah.
ZUSATZ_ROT = [tuple(sym(p)) for p in ZUSATZ[:2]] + [(21, 47.8), tuple(sym(ZUSATZ[3]))]
CONES2 = [C(x, y, id=f"c{i + 1}") for i, (x, y) in enumerate(list(KREIS.values()) + ZUSATZ + ZUSATZ_ROT)]
def sp2():
    out = [P("k1", "t", 11.5, MY, "TW"), P("k2", "t", 88.5, MY, "TW")]
    for nr, (x, y) in zip(range(2, 8), [ECKE["OR"]] + WARTE["OR"] + [ECKE["UR"]] + WARTE["UR"]):
        out.append(P(f"n{nr}", "a", x, y, str(nr)))
    for nr, (x, y) in zip(range(12, 18), [ECKE["OL"]] + WARTE["OL"] + [ECKE["UL"]] + WARTE["UL"]):
        out.append(P(f"r{nr}", "b", x, y, str(nr)))
    return out + [T]
BAELLE2 = [B("b1", *fu(*ECKE["OR"])), B("b2", *fu(*ECKE["UL"])), B("b3", *fu(*WARTE["OR"][0])), B("b4", *fu(*WARTE["OR"][1])),
           B("b5", *fu(*WARTE["UL"][0])), B("b6", *fu(*WARTE["UL"][1])), B("b7", *fu(*WARTE["UR"][0])), B("b8", *fu(*WARTE["UR"][1])),
           B("b9", *fu(*WARTE["OL"][0])), B("b10", *fu(*WARTE["OL"][1]))] + ERSATZ

u = {"title": "Eckensprints zum Mittelkreis", "code": "UE-422", "kind": "Übungsform",
 "focuses": ["Kondition", "Schnelligkeit", "Torschuss"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "tags": ["Vorbereitung"], "duration_minutes": 15, "players_min": 12, "players_max": 14,
 "field_size": "65 x 100 m",
 "description": "Ein Tempolauf über den ganzen Platz für die Vorbereitung. An jeder Ecke stehen drei Spieler, am Mittelkreis vier Hütchen. Vier starten gleichzeitig, sprinten rein zu einem Hütchen und wieder raus zur nächsten Ecke, zwei von ihnen mit Ball. Nach drei Hütchen übernimmt der Nächste.",
 "organisation": ["Aufbauen: Der ganze Platz mit zwei Toren. Am Mittelkreis stehen vier Hütchen, je eins in Richtung jeder Seitenlinie und jedes Tores. An zwei Ecken, die sich schräg gegenüberliegen, liegen die Bälle.",
  "Verteilen: An jeder Ecke stehen drei Spieler. Der Trainer steht mit Ersatzbällen an der Seitenlinie auf Höhe der Mittellinie.",
  "Ablauf: Aus jeder Ecke startet einer, alle vier gleichzeitig. Sprint rein zum Hütchen am Mittelkreis und raus zur nächsten Ecke, immer gegen den Uhrzeigersinn. Wer an einer Ecke mit Bällen startet, dribbelt die ganze Strecke.",
  "Wechsel: Nach drei Hütchen klatscht jeder an seiner Ecke den Nächsten ab. Wer mit Ball ankommt, legt ihn dort ab. Waren alle dran, gibt es eine lange Pause, dann geht es von vorn los."],
 "organisation_show": ORG,
 "coaching_points": ["Tempo halten bis zur letzten Ecke", "Mit Ball weit vorlegen, dann hinterher", "Ablage mit Gefühl in den Lauf", "Auch mit schweren Beinen ruhig abschließen"],
 "materials": ["2 Großfeldtore", "12 Hütchen", "Viele Bälle", "Stoppuhr", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Eckensprints zum Mittelkreis. Ein Tempolauf über den ganzen Platz. Rein zum Hütchen, raus zur nächsten Ecke, dreimal hintereinander. Und zwei von vier haben dabei den Ball am Fuß.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [C(x, y) for x, y in KREIS.values()], "players": sp(),
  "balls": BAELLE, "dims": DIMS,
  "steps": [
   S("Vier starten, rein zum Mittelkreis", "Aus jeder Ecke startet einer, alle vier gleichzeitig. Zwei haben den Ball am Fuß, zwei laufen ohne. Vollgas rein zum Mittelkreis, jeder an sein Hütchen.",
     *strecke(START, raus=False, delay=3.4)),
   S("Und raus zur nächsten Ecke", "Am Hütchen geht's sofort wieder raus, gegen den Uhrzeigersinn zur nächsten Ecke. Mit Ball heißt das: weit vorlegen und hinterher.",
     *strecke(START, rein=False, delay=0.8)),
   S("Zweites Hütchen, wieder raus", "Zweites Hütchen. Wieder rein, wieder raus, und alle sind noch eine Ecke weiter. Jetzt zeigt sich, wer das Tempo hält.",
     *strecke(weiter(START), delay=1.2)),
   S("Drittes Hütchen, dann abklatschen", "Das dritte Hütchen, die Beine brennen. Trotzdem durchziehen bis zur Ecke. Dort klatscht jeder den Nächsten ab, und die nächsten vier starten. Sind alle durch, gibt's eine lange Pause.",
     *strecke(weiter(START, 2), delay=1.6))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Mit der Stoppuhr wird aus dem Lauf ein Wettkampf.", "Auf Zeit laufen",
    "Der Trainer stoppt die Zeit jeder Vierergruppe, vom Start bis der Letzte an seiner dritten Ecke abklatscht. Jede Gruppe will die Bestzeit. Wer mag, bildet feste Teams und zählt die Zeiten zusammen. So bleibt das Tempo bis zum letzten Hütchen hoch.",
    sp(), BAELLE,
    [S("Start auf Pfiff, die Uhr läuft", "Der Trainer pfeift und drückt die Stoppuhr. Vier starten, rein zum ersten Hütchen und raus zur nächsten Ecke. Keiner will der Langsamste sein.",
       *strecke(START, delay=2.8)),
     S("Tempo halten bis zur letzten Ecke", "Zweites Hütchen, drittes Hütchen. Wer jetzt nachlässt, kostet seine Gruppe Sekunden. Erst wenn der Letzte abklatscht, stoppt der Trainer die Zeit.",
       *strecke(weiter(START), runden=2, delay=0.6))]),
  V("Steigerung", "Und jetzt die Steigerung: Nach dem Sprint zum Mittelkreis wird aufs Tor geschossen.", "Sprint, Ablage, Abschluss",
    "Zwei Teams, jedes arbeitet in seiner Hälfte, in jedem Tor steht ein Torwart. An den beiden Ecken jeder Hälfte stehen je drei Spieler. Einer sprintet ohne Ball an den Hütchen entlang zum Mittelkreis, ums Hütchen und auf der anderen Seite Richtung Tor. Von der Ecke dort kommt die Ablage in seinen Lauf, und er schließt ab. Dann startet der Nächste von der anderen Seite. Ein Treffer gibt zwei Punkte, ein Schuss aufs Tor einen Punkt. Das Team, das zuerst durch ist, bekommt fünf Punkte dazu.",
    sp2(), BAELLE2,
    [S("Ohne Ball zum Mittelkreis", "Zwei Teams, jedes in seiner Hälfte, in jedem Tor ein Torwart. Der Erste sprintet ohne Ball an den Hütchen entlang bis zum Mittelkreis. Team Rot macht drüben dasselbe.",
       mv("n5", PA, delay=4.6), mv("r12", sym(PA), delay=4.6)),
     S("Ums Hütchen, Richtung Tor", "Am Mittelkreis geht's eng ums Hütchen herum. Dann geht's auf der anderen Seite mit Tempo zurück in Richtung Tor, der Ecke entgegen.",
       mv("n5", PB, delay=0.4), mv("n5", PC, after=True), mv("n5", PD, after=True, delay=1.2),
       mv("r12", sym(PB), delay=0.4), mv("r12", sym(PC), after=True), mv("r12", sym(PD), after=True, delay=1.2)),
     S("Ablage, Abschluss: Punkte", "Von der Ecke kommt die Ablage flach in den Lauf. Ein Kontakt Richtung Tor, dann der Schuss. Der Neon-Spieler trifft, das gibt zwei Punkte für Team Neon. Drüben hält der Torwart, das gibt einen Punkt für Team Rot.",
       mv("n5", RCV, delay=0.4), ps("b1", fu(*RCV), delay=0.6), mv("r12", sym(RCV), delay=0.4), ps("b2", fu(*sym(RCV)), delay=0.6),
       dr("n5", "b1", [76.5, 22.5], delay=3.4), ps("b1", [90.6, 25.8], after=True, delay=0.3),
       dr("r12", "b2", sym([76.5, 22.5]), delay=3.4), ps("b2", fu(11.5, MY), after=True, delay=0.3)),
     S("Der Nächste von der anderen Seite", "Der Passgeber startet sofort selbst, jetzt von der anderen Seite. Seine Ablage kommt gleich von gegenüber. Das Team, das zuerst durch ist, bekommt fünf Punkte dazu.",
       mv("n2", quer(PA), delay=0.6), mv("r15", sym(quer(PA)), delay=0.6),
       mv("n5", list(ECKE["OR"]), delay=2.4), mv("r12", list(ECKE["UL"]), delay=2.4))],
    cones=CONES2)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
