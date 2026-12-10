import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 11-P12 (U18+, Woche 38 Phase 4). Feld 50 x 80 Yards (46 x 73 m, gerundet 45 x 75 m) mit zwei großen Toren und Torhütern,
# in der Mitte ein Rondo-Quadrat von 20 Yards (im Text „etwa 18 mal 18 Meter“), außerhalb auf beiden Seiten je ein
# Angriffsdreier. LANGES FELD QUER (Verhältnis 1,6): PDF im Uhrzeigersinn gedreht (PDF oben = rechts, PDF links = oben),
# Feld x 9-89, y 4-52, Tore links und rechts, Strafräume wie im PDF schmaler als echt, nur die Längen-Maßlinie.
# massstab "gross" wegen 17 Figuren (wie UE-435). Mittelstreifen im Quadrat gestrichelt (dort stehen die drei von Neon).
# Teams: trainiert wird das erobernde Team (PDF pink) = Team Neon. Die drei im Quadrat: Sechser 6, Achter 8, Zehner 10
# (PDF 6, 8, 4). Angriffsdreier rechts 11 (oben), 9, 7 (unten) wie im PDF; der Dreier links trägt im PDF dieselben Nummern,
# hier 17 (oben), 19, 21 (unten), im Text nur „Flügel“ und „Spitze“. PDF blau (Rondo) = Team Rot 12, 13, 14, 15, 16, 18
# (plus zehn, die blaue 9 wird 15 wegen der Neon 19), im Text über den Ort angesprochen. Torhüter neutral (k1, k2).
# Ein Trainer statt zwei, unten an der Mittellinie; er spielt den zweiten Ball.
# Ablauf nach PDF, Ton und Video: Rot hält den Ball im Quadrat, Neon fängt einen Pass nach vorn ab, zwei von Neon greifen mit
# dem Dreier in Blickrichtung an (fünf gegen drei), der dritte holt den zweiten Ball vom Trainer und kontert mit dem anderen
# Dreier in die andere Richtung (vier gegen drei). Die drei Roten der jeweiligen Seite verteidigen.
# Wertung nach PDF: Treffer = Punkt für Team Neon; erobert Rot beim Verteidigen den Ball und spielt ihn zum Trainer, gibt
# das einen Punkt für Team Rot (im PDF „zu einem der Trainer“).
# Fassungen: Progression 1 (einer darf aus dem Mittelstreifen rauspressen, Auslöser langsamer Pass) und Progression 2
# (der Eroberer wählt die Seite: eine Seite zu, aufdrehen und auf die andere Seite).
# Sichtkegel: „Look forward quickly after regain“, „Awareness and Scanning“ -> beim Eroberer vor dem ersten Pass
# (Grundform, Steigerung 1), in Steigerung 2 schwenkt der Kegel nach dem Abfangen auf die freie Seite.
# Zweikampf: abnehmen() in Steigerung 1; in Grundform und Steigerung 2 abgefangene Pässe (mv + ps).
# Keine Dublette: UE-453 (08-P3, Konter aus der Tiefe), UE-460 (drei Felder, Pfiff), UE-432, UE-433 sind andere Formen.
FX0, FX1, FY0, FY1 = 9, 89, 4, 52
MX, MY = 49, 28
T = P("T", "c", 49, 55.3, "T")
ERSATZ = [B("s1", 52.5, 55.8), B("s2", 55, 55.8)]
POS = {"k1": (12, 28), "k2": (86, 28),
       "r18": (37, 16.5), "r14": (37, 28), "r16": (37, 39.5), "r13": (61, 16.5), "r15": (61, 28), "r12": (61, 39.5),
       "n6": (51, 18), "n8": (45, 28), "n10": (51, 38),
       "n11": (67.5, 6), "n9": (73, 28), "n7": (67.5, 50), "n17": (30.5, 6), "n19": (26, 28), "n21": (30.5, 50)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, y=None, **k):
    x, y = ((k.get(p) or POS[p]) if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kurz(von, nach, l=18):
    dx, dy = nach[0] - von[0], nach[1] - von[1]; f = min(1, l / (dx * dx + dy * dy) ** 0.5)
    return [round(von[0] + dx * f, 1), round(von[1] + dy * f, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1, dashed=False), {"type": "circle", "x": MX, "y": MY, "r": 9.8},
         rect(FX0, 14, 14, 28), rect(FX1 - 14, 14, 14, 28),
         rect(37, 16, 24, 24, dashed=True), line(43, 16, 43, 40), line(55, 16, 55, 40)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "75 m", "45 m")[:1]
FANG = (45, 32.1)    # dort fängt der Achter ab
TOR_L, TOR_R = [8.4, 24.8], [89.6, 31]

u = {"title": "Mitte erobern, zwei Konter", "code": "UE-484", "kind": "Spielform",
 "focuses": ["Umschalten", "Verteidigen", "Passspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 17, "players_max": 17,
 "field_size": "45 x 75 m",
 "description": "Sechs Rote halten im Quadrat in der Mitte den Ball gegen drei Mittelfeldspieler von Team Neon. Außen wartet auf beiden Seiten ein Angriffsdreier von Neon. Fängt Neon einen Pass nach vorn ab, greifen zwei sofort mit dem Dreier in Blickrichtung an. Der dritte holt sich beim Trainer einen zweiten Ball und kontert gleichzeitig in die andere Richtung.",
 "organisation": ["Aufbauen: Ein Feld von 45 mal 75 Metern mit zwei großen Toren und Strafräumen. In der Mitte ein Quadrat von etwa 18 mal 18 Metern, darin ein schmaler Mittelstreifen.",
  "Verteilen: Team Rot mit sechs Spielern am Rand des Quadrats. Team Neon mit Sechser, Achter und Zehner im Mittelstreifen und auf jeder Seite einem Dreier aus zwei Flügeln und einer Spitze. In beiden Toren ein Torwart. Der Trainer steht mit Bällen an der Mittellinie.",
  "Ablauf: Rot lässt den Ball von einer Seite zur anderen laufen und sucht den Pass nach vorn. Fängt Neon ab, greifen zwei mit dem Dreier in Blickrichtung an. Der dritte holt sich den zweiten Ball vom Trainer und kontert in die andere Richtung. Die drei Roten der jeweiligen Seite verteidigen.",
  "Wertung: Jeder Treffer gibt einen Punkt für Team Neon. Erobert Rot beim Verteidigen den Ball und spielt ihn zum Trainer, gibt das einen Punkt für Team Rot. Danach geht's wieder im Quadrat los."],
 "organisation_show": ORG,
 "coaching_points": ["Ball erobert? Sofort nach vorn schauen", "Wenig Kontakte, Tempo hochhalten", "Langsamer Pass heißt: jetzt drauf", "Mit nach vorn, mit Vollgas"],
 "materials": ["2 große Tore", "Hütchen für Feld und Quadrat", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Mitte erobern, zwei Konter. Sechs Rote halten im Quadrat den Ball, drei von Neon jagen ihn. Außen warten auf beiden Seiten drei Angreifer. Holt Neon den Ball, geht's sofort in zwei Richtungen nach vorn.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(),
  "balls": [B("b1", *fu("r18")), B("b2", 49.6, 55.9)] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Rot lässt laufen, Neon lauert", "Rot hält den Ball im Quadrat und will ihn auf die andere Seite bringen. Unsere drei im Mittelstreifen schieben mit und lauern auf den Pass nach vorn.",
     ps("b1", fu("r14"), delay=0.4), mv("n6", [49, 21], delay=3.2), mv("n10", [50, 35], delay=3.4)),
   S("Langsamer Pass, abgefangen", "Jetzt der Pass quer durchs Quadrat, aber zu langsam. Der Achter hat es gesehen, macht zwei Schritte und hat den Ball.",
     ps("b1", fu(FANG), delay=1.2), mv("n8", list(FANG), delay=1.6)),
   S("Sofort nach vorn, zweiter Ball", "Kopf hoch. Der Achter nimmt den Ball mit durch die Lücke und spielt raus auf den Flügel. Er und der Sechser laufen mit, fünf gegen drei. Gleichzeitig spielt der Trainer den Zehner an, und der kontert in die andere Richtung. Die Roten müssen zurück.",
     bl("n8", kurz(FANG, fu("n21")), delay=0.3), dr("n8", "b1", [35.5, 34], after=True), ps("b1", fu("n21"), after=True),
     mv("n6", [28, 21], delay=4.2), mv("n8", [27, 33], delay=4.6),
     mv("r18", [24, 19], delay=4.8), mv("r14", [22, 36], delay=5.0), mv("r16", [24, 40], delay=5.2),
     ps("b2", fu("n10", **{"n10": (50, 35)}), delay=7.6), mv("r13", [75, 16], delay=8.6), mv("r15", [78, 21], delay=8.8), mv("r12", [75, 39], delay=9.0)),
   S("Querpass auf die Spitze: Punkt", "Der Flügel zieht an, legt quer auf die Spitze, und die schiebt ins lange Eck. Das gibt einen Punkt für Team Neon.",
     dr("n21", "b1", [20, 46], delay=0.4), mv("n19", [15, 31], delay=1.2), ps("b1", fu(15, 31), after=True), mv("k1", [12.5, 32], delay=3.0),
     ps("b1", TOR_L, delay=3.8)),
   S("Konter auf der anderen Seite: Punkt", "Und drüben? Der Zehner treibt den zweiten Ball nach vorn und spielt außen auf den Flügel. Der bringt ihn scharf vors Tor, und die Spitze trifft. Auch das gibt einen Punkt für Team Neon. Danach geht's wieder im Quadrat los.",
     dr("n10", "b2", [62, 35], delay=0.4), ps("b2", fu("n7"), after=True), dr("n7", "b2", [76, 47], after=True), mv("n9", [80, 32.5], delay=5.0),
     ps("b2", fu(80, 32.5), delay=6.6), ps("b2", TOR_R, after=True))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Einer von Neon darf aus dem Mittelstreifen rausspringen und pressen.", "Einer springt raus",
    "Jetzt darf einer der drei von Neon den Mittelstreifen verlassen und den Ballführenden pressen. Der Auslöser ist ein langsamer oder schlechter Pass. Wer zu spät rausspringt, reißt nur ein Loch, durch das Rot die Seite wechselt. Wer im richtigen Moment geht, holt den Ball und spielt sofort nach vorn.",
    sp(), [B("b1", *fu("r14")), B("b2", 49.6, 55.9)] + ERSATZ,
    [S("Langsamer Pass, der Zehner springt", "Der Rote spielt quer, aber viel zu langsam. Das ist das Signal. Jetzt darf einer raus, und der Zehner springt sofort drauf.",
       ps("b1", fu("r16"), delay=1.0), mv("n10", [42.5, 36.5], delay=3.2)),
     S("Ball erobert", "Er ist dran, bevor der Rote den Ball unter Kontrolle hat, und nimmt ihn ihm ab.",
       abnehmen("n10", "b1", [43, 46], delay=1.0)),
     S("Kopf hoch, über außen: Punkt", "Kopf hoch, außen ist der Flügel frei. Der nimmt mit und legt quer, die Spitze schließt ab. Das gibt einen Punkt für Team Neon.",
       bl("n10", kurz((43, 46), fu("n21")), delay=0.3), ps("b1", fu("n21"), after=True), dr("n21", "b1", [20, 46], delay=2.4),
       mv("n19", [15, 31], delay=2.8), ps("b1", fu(15, 31), after=True), mv("k1", [12.5, 32], delay=5.2), ps("b1", TOR_L, delay=5.6))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung: Wer den Ball erobert, sucht sich die Seite aus.", "Zu? Dann andere Seite",
    "Nach dem Ballgewinn entscheidet der Eroberer, in welche Richtung es geht. Ist die Seite in Blickrichtung zu, dreht er auf und spielt auf die andere Seite. Dafür muss er schon vor dem Ballgewinn wissen, wo Platz ist. Die anderen zwei laufen sofort mit in die neue Richtung.",
    sp(), [B("b1", *fu("r14")), B("b2", 49.6, 55.9)] + ERSATZ,
    [S("Abgefangen, aber die Seite ist zu", "Wieder fängt der Achter den langsamen Pass ab. Aber auf dieser Seite sind die Roten schnell zurück und machen die Wege zu.",
       ps("b1", fu(FANG), delay=0.6), mv("n8", list(FANG), delay=1.0), mv("r16", [36, 43], delay=3.6), mv("r18", [32, 24], delay=3.8)),
     S("Aufdrehen, Seite wechseln", "Also dreht der Achter auf und schaut auf die andere Seite. Kurz zum Sechser, und der schickt den Flügel drüben sofort los.",
       bl("n8", kurz(FANG, fu("n6")), von=fu("r14"), dauer=1.3, delay=0.6), drehen("n8", fu("n6"), delay=1.0), ps("b1", fu("n6"), after=True),
       ps("b1", fu("n11"), after=True)),
     S("Über außen zum Abschluss: Punkt", "Der Flügel zieht an, die Spitze startet in die Mitte. Kurzer Pass, Abschluss. Das gibt einen Punkt für Team Neon.",
       mv("r13", [74, 17], delay=0.4), mv("r15", [76, 30], delay=0.6), dr("n11", "b1", [75, 9], delay=0.8), mv("n9", [80, 22], delay=1.4),
       ps("b1", fu(80, 22), delay=3.4), mv("k2", [86, 30.5], delay=4.6), ps("b1", [89.6, 24.5], delay=5.0))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
