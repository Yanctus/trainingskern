import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# E-Jugend-Spielform (eigene Übung nach Normans Beschreibung, Struktur aus öffentlichen Lehrunterlagen, keine Rohdaten), 11.12.2026.
# Zwei Funino-Felder je 20 x 20 m nebeneinander, zusammen 40 x 20 m, langes Feld QUER: x 10-90 (40 m), y 6-46 (20 m),
# 2 Einheiten je Meter, Linie dazwischen bei x 50 (gestrichelt). Je Feld zwei Minitore oben und unten bei einem Viertel und drei
# Vierteln der Feldbreite (x 20/40 und 60/80). Keine Schusszonen (laut Auftrag, damit die Tafel lesbar bleibt), also auch keine
# Zonen-Maßlinie. Alle zwölf auf der Tafel mit massstab "gross" (3D-Abstand 5,9 quer oder 11,2 tief).
# Neon (2-7) greift in beiden Feldern oben an, Rot (8-13) unten. Linkes Feld: Neon 2, 3, 4 / Rot 8, 9, 10; rechtes Feld:
# Neon 5, 6, 7 / Rot 11, 12, 13. Trainer unten an der Linie zwischen den Feldern.
# Annahmen: Ohne Schusszone zählt ein Treffer von überall. Nach einem Treffer dribbelt das andere Team im selben Feld von seiner
# Grundlinie an. Kein Sichtkegel (kein Schauen vor dem Pass im Text).
T = P("T", "c", 50, 53.5, "T")
ERSATZ = [B("s1", 53, 54.2), B("s2", 55.5, 54.8)]
X0, XM, X1, Y0, Y1 = 10, 50, 90, 6, 46
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def team(i): return {"n": "a", "r": "b"}[i[0]]
def sp(pos=None, **k):
    d = dict(pos or POS); d.update(k)
    return [P(i, team(i), x, y, i[1:]) for i, (x, y) in d.items()] + [T]
LINES = [rect(X0, Y0, X1 - X0, Y1 - Y0), line(XM, Y0, XM, Y1)]
CONES = [C(X0, Y0), C(XM, Y0), C(X1, Y0), C(X0, Y1), C(XM, Y1), C(X1, Y1)]
TORE = [{"x": x, "y": y, "side": s} for y, s in ((Y0, "top"), (Y1, "bottom")) for x in (20, 40, 60, 80)]
DIMS = dims(X0, X1, Y0, Y1, "40 m", "20 m", rx=97)
POS = {"n2": (17, 26), "n3": (30, 34), "n4": (41, 24), "r8": (20, 13), "r9": (32, 19), "r10": (41, 12),
       "r11": (58, 24), "r12": (70, 16), "r13": (82, 26), "n5": (60, 37), "n6": (72, 33), "n7": (84, 39)}
BALLS = [B("b1", *fu(30, 34)), B("b2", *fu(70, 16))] + ERSATZ

u = {"title": "Hilf im Nachbarfeld", "code": "UE-534", "kind": "Spielform",
 "focuses": ["Umschalten", "Verteidigen", "Zusammenspiel"], "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend"],
 "altersbereiche": ["U9-U11"], "duration_minutes": 15, "players_min": 12, "players_max": 12, "field_size": "2 Felder je 20 x 20 m",
 "description": "Zweimal Funino nebeneinander, also in jedem Feld drei gegen drei auf vier Minitore. Jeder darf jederzeit ins Nachbarfeld wechseln und dort beim Angreifen oder Verteidigen helfen. Dann ist dort Überzahl und im eigenen Feld Unterzahl. Die Punkte aus beiden Feldern zählen zusammen.",
 "organisation": ["Aufbauen: Zwei Felder von je 20 mal 20 Metern direkt nebeneinander, zusammen 40 mal 20 Meter, mit einer Linie dazwischen. In jedem Feld stehen je zwei Minitore an der oberen und an der unteren Grundlinie.",
  "Verteilen: Zwei Teams zu sechst, je drei in jedem Feld. Team Neon greift in beiden Feldern die Tore oben an, Team Rot die Tore unten. Der Trainer steht mit Ersatzbällen an der Linie zwischen den Feldern.",
  "Ablauf: In beiden Feldern läuft gleichzeitig drei gegen drei ohne Torwart, geschossen wird von überall. Jeder darf jederzeit über die Linie ins Nachbarfeld und dort helfen, und genauso wieder zurück. Nach einem Treffer dribbelt das andere Team im selben Feld von seiner Grundlinie an, nach einem Ausball dribbelt der Gegner ein.",
  "Wertung/Wechsel: Jeder Treffer gibt einen Punkt, die Punkte aus beiden Feldern zählen zusammen. Nach fünf Minuten die Spieler neu auf die Felder verteilen. Jüngere: größere Felder. Stärkere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Rüber, wo Hilfe gebraucht wird", "Wer wechselt, sprintet", "Fehlt einer, rücken die anderen eng zusammen", "Brennt es im eigenen Feld, sofort zurück"],
 "materials": ["8 Minitore", "6 Hütchen", "Leibchen in zwei Farben", "Ersatzbälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Hilf im Nachbarfeld. Zweimal Funino nebeneinander, also in jedem Feld drei gegen drei auf vier Minitore. Jeder darf jederzeit ins Nachbarfeld wechseln und dort helfen. Die Punkte aus beiden Feldern zählen zusammen.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": BALLS,
  "steps": [
   S("Zweimal drei gegen drei", "In beiden Feldern spielen drei gegen drei. Links dribbelt Neon nach oben, rechts greift Rot nach unten an.",
     dr("n3", "b1", [29, 28], delay=2.0), mv("r9", [30, 22], delay=2.3),
     dr("r12", "b2", [69, 23], delay=3.8), mv("n6", [70.5, 30], delay=4.1)),
   S("Wechsel ins Nachbarfeld", "Jetzt schau nach rechts unten. Der Neon-Spieler sprintet über die Linie ins linke Feld. Links heißt es jetzt vier gegen drei, rechts nur noch zwei gegen drei.",
     mv("n5", [46, 31], delay=1.6)),
   S("Überzahl links: Punkt", "Der Pass geht sofort zum Freien. Er dribbelt nach vorn und trifft. Das gibt einen Punkt für Team Neon.",
     ps("b1", fu(46, 31), delay=0.3), dr("n5", "b1", [47.5, 15], delay=1.6), ps("b1", [41.5, 4.5], after=True),
     mv("r9", [37, 20], delay=1.8)),
   S("Unterzahl rechts: Punkt für Rot", "Rechts nutzt Rot die Überzahl. Ein Pass in die Lücke, und der Rote trifft unten. Das gibt einen Punkt für Team Rot. Beide Felder zählen zusammen, also eins zu eins, und es geht sofort weiter.",
     mv("r11", [57.5, 35], delay=1.2), ps("b2", fu(57.5, 35), delay=2.6), ps("b2", [59.5, 47.6], after=True),
     mv("n6", [66, 34], delay=2.8))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Wechseln darf nur, wessen Team im eigenen Feld gerade nicht am Ball ist.", "Wechseln nur ohne Ball",
    "Hat das eigene Team im eigenen Feld den Ball, bleiben alle drei dort und spielen den Angriff zu Ende. Ist der Gegner am Ball, darf einer rüber und drüben helfen. So muss jeder abwägen, ob er drüben mehr hilft, als er hier fehlt.",
    sp(), BALLS,
    [S("Rot links ohne Ball: darf rüber", "Links hat Neon den Ball, also bleiben die drei von Neon drin. Die Roten links sind nicht am Ball. Einer von ihnen läuft rüber und hilft rechts beim Angriff.",
       dr("n3", "b1", [29, 28], delay=0.8), mv("r10", [53.5, 19], delay=5.0)),
     S("Überzahl rechts: Punkt", "Rechts heißt es jetzt vier gegen drei. Der Pass kommt zum Helfer, er dribbelt durch und trifft unten. Das gibt einen Punkt für Team Rot.",
       ps("b2", fu(53.5, 19), delay=1.8), dr("r10", "b2", [53, 38], after=True), ps("b2", [57.5, 47.6], after=True))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Trifft einer, der gerade gewechselt hat, zählt das doppelt.", "Wechsler trifft doppelt",
    "Ein Tor von einem Spieler, der gerade ins Nachbarfeld gewechselt ist, zählt doppelt. Das lockt zum Wechseln, aber im eigenen Feld fehlt dann einer. Wer zurück will, darf jederzeit wieder rüber.",
    sp(), BALLS,
    [S("Wechsel ins Nachbarfeld", "Rechts unten sprintet ein Neon-Spieler über die Linie ins linke Feld. Der Ballführende hebt den Kopf und sieht ihn.",
       mv("n5", [46, 31], delay=0.4), bl("n3", [46, 31], delay=3.4)),
     S("Wechsler trifft: zwei Punkte", "Er bekommt den Ball, dribbelt nach vorn und trifft. Er hat gerade gewechselt, also gibt das zwei Punkte für Team Neon.",
       ps("b1", fu(46, 31)), dr("n5", "b1", [47.5, 15], after=True), ps("b1", [41.5, 4.5], after=True), mv("r9", [37, 20], delay=1.0))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
