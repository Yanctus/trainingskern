import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 61-P7 (U18+, Woche 9 Phase 2). 30 x 35 Yards = 27 x 32 m (gerundet 25 x 30 m), zwölf Zonen (vier nebeneinander, drei
# hintereinander), je zwei Minitore an beiden Grundlinien. Ausrichtung wie im PDF (Torwart unten, Neuner oben), Feld x 25-75, y 4-54.
# ELF GEGEN VIER AUF KLEINEM FELD: 15 Figuren plus Trainer, darum `massstab: "gross"` (kleinere Figuren, 3D-Abstand
# |dx| >= 5,9 oder |dy| >= 11,2). Alle Spieler sind zu sehen.
# PDF pink (ballbesitzendes Team, 4-3-3) -> Team Neon, PDF blau (vier Pressende) -> Team Rot.
# NUMMERN NEU, damit sie zur Fußballsprache passen: PDF 5 und 6 (Innenverteidiger) -> 4 und 5, PDF 4 (vor der Abwehr) -> 6
# (Sechser); 2, 3, 7, 8, 9, 10, 11 wie im PDF, Torwart 1 -> TW. Team Rot ist doppelt nummeriert, darum plus zehn:
# 4 -> 14, 8 -> 18, 9 -> 19, 10 -> 20 (im Text nur „ein Roter“, „die Roten“).
# Rot 20 steht rechts unter dem Achter statt genau unter ihm, Rot 18 und 19 leicht versetzt (3D-Abstand).
# Ein Trainer statt zwei, rechts unten neben dem Feld.
# Grundform nach PDF (Linien 1 -> 6 -> 2 -> 4 -> 8, dann abgefangener Pass und Abschluss ins Minitor), Ton und Video:
# hier erst zehn Pässe am Stück (Punkt für Neon), dann der abgefangene Steilpass (Punkt für Rot). Im PDF fängt Rot den
# Pass des Achters ab, hier den Steilpass des Sechsers auf den Neuner (gleiche Stelle im Feld).
# Annahmen: Nach einem Treffer bringt der Trainer einen neuen Ball zum Torwart; die vier Pressenden wechseln nach ein paar
# Minuten (im Original nicht genannt).
# Fassung 1 = PDF Key Coaching Point (nach Ballverlust sofort gemeinsam pressen; im PDF gehen Sechser, Außenverteidiger
# und Innenverteidiger auf den Roten am Ball). Fassung 2 = PDF Progression (zehn Pässe zählen nur mit Platztausch; nach
# PDF und Ton: Außenverteidiger rückt ein, Zehner geht nach außen, Sechser kippt links ab, Außenverteidiger schiebt hoch).
# Sichtkegel: Text „awareness of positioning“, „awareness“ (Progression), Video „recognise when to switch positions“; im
# Video nicht eingezeichnet, Richtung aus dem Sinn. Grundform: Der Sechser schaut zum Passgeber, nimmt an, der Kegel
# schwenkt zum Achter auf der anderen Seite, er dreht auf (Seitenwechsel aus den Coaching-Punkten). Fassung 2: Der
# Innenverteidiger sieht den eingerückten Außenverteidiger frei und spielt ihn an.
# Zweikampf: Fassung 1, der Sechser nimmt dem Roten den Ball wieder ab (abnehmen ohne to). In der Grundform läuft der
# Rote nur in die Passbahn (mv + ps, kein Zweikampf).
# Keine Dublette: UE-039 (Vier-Zonen-Passspiel 5 gegen 5) und UE-395 (Positionsrondo) haben andere Organisation.
FX0, FX1, FY0, FY1 = 25, 75, 4, 54
XS, YS = (37.5, 50, 62.5), (20.7, 37.3)
T = P("T", "c", 82, 44, "T")
ERSATZ = [B("s1", 85, 45.5), B("s2", 83, 47.5)]
POS = {"n1": (51, 50.5), "n4": (41.5, 42.5), "n5": (65, 44), "n3": (28.5, 35), "n2": (72, 33), "n6": (51.5, 34.5),
       "n8": (39.5, 22.5), "n10": (59, 21.8), "n11": (28.5, 13.5), "n7": (70, 15.5), "n9": (51, 7),
       "r14": (50, 18.5), "r20": (45.5, 30), "r18": (65, 28.5), "r19": (57.5, 41)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, "TW" if i == "n1" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None, **k):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = (k.get(i_or_x) or POS[i_or_x]) if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)] + [line(x, FY0, x, FY1) for x in XS] + [line(FX0, y, FX1, y) for y in YS]
TORE = [{"x": 34, "y": FY0, "side": "top"}, {"x": 66, "y": FY0, "side": "top"},
        {"x": 34, "y": FY1, "side": "bottom"}, {"x": 66, "y": FY1, "side": "bottom"}]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "30 m", rx=91)
TOR_OR = [66, 2.6]  # Ball im Minitor oben rechts
# Fassung 1: Rot hat den Ball rechts in der Mitte erobert
V1 = {"n6": (53, 31.5), "n2": (72, 27.5), "n5": (65, 43), "r19": (65.5, 31), "r18": (59, 40)}
# Fassung 2: neue Plätze nach dem Tausch
N2I, N10A, N6L, N3H = (60.5, 34), (71.5, 25), (31.5, 42), (32, 24.5)

u = {"title": "Elf gegen vier in zwölf Zonen", "code": "UE-435", "kind": "Spielform",
 "focuses": ["Passspiel", "Zusammenspiel", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 15, "players_max": 15,
 "field_size": "25 x 30 m",
 "description": "Elf gegen vier auf engem Raum. Team Neon hält im Vier-drei-drei den Ball, vier Spieler von Team Rot pressen. Das Feld ist in zwölf Zonen geteilt, und in keiner Zone dürfen mehr als zwei Spieler von Team Neon stehen. Zehn Pässe am Stück geben einen Punkt, nach einem Ballgewinn schließt Team Rot sofort auf eines der vier Minitore ab.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 30 Metern, mit Linien in zwölf gleich große Zonen geteilt, vier nebeneinander und drei hintereinander. An beiden Grundlinien stehen je zwei Minitore.",
  "Verteilen: Team Neon mit elf Spielern im Vier-drei-drei, vom Torwart unten bis zum Neuner oben. Team Rot presst mit vier Spielern in der Mitte. Der Trainer steht mit Bällen am Rand.",
  "Ablauf: Der Torwart eröffnet, Team Neon lässt den Ball laufen und bleibt in seiner Ordnung. In keiner Zone stehen mehr als zwei Spieler von Team Neon. Team Rot presst gemeinsam und schließt nach einem Ballgewinn sofort auf eines der vier Minitore ab.",
  "Wertung und Wechsel: Zehn Pässe am Stück geben einen Punkt für Team Neon. Jeder Treffer in ein Minitor gibt einen Punkt für Team Rot. Danach bringt der Trainer einen neuen Ball zum Torwart. Nach ein paar Minuten pressen vier andere."],
 "organisation_show": ORG,
 "coaching_points": ["In der Ordnung bleiben und das Feld groß machen", "Ein, zwei Kontakte, der Ball macht die Arbeit", "Stellt Rot eine Seite zu, raus auf die andere", "Ball weg? Sofort gemeinsam drauf"],
 "materials": ["4 Minitore", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Elf gegen vier in zwölf Zonen. Team Neon steht im Vier-drei-drei und hält den Ball, vier Rote jagen. In jeder Zone dürfen höchstens zwei von Neon stehen. Zehn Pässe am Stück geben einen Punkt. Holen sich die Roten den Ball, schließen sie sofort auf eines der vier Minitore ab.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", *fu("n1"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Aufbau über rechts: eins, zwei, drei", "Der Torwart eröffnet auf den Innenverteidiger, und der spielt gleich raus auf den Außenverteidiger. Die vier Roten schieben rüber. Der Sechser schaut zum Ball und bekommt ihn in die Mitte. Das waren drei Pässe.",
     ps("b1", fu("n5"), delay=0.6), mv("r19", [61.5, 42.5], delay=1.0), ps("b1", fu("n2"), delay=3.6), mv("r18", [68.5, 30], delay=4.2),
     mv("r20", [52, 28.5], delay=5.6), mv("r14", [54.5, 21], delay=5.8), bl("n6", fu("n2"), dauer=1.4, delay=7.6), ps("b1", fu("n6"), after=True)),
   S("Aufdrehen und verlagern: vier, fünf", "Er dreht auf, weg vom Druck. Der Blick geht nach links, und der Ball hinterher auf den Achter. Vier. Der legt raus auf den Linksaußen. Fünf. Die Roten müssen den ganzen Weg zurück.",
     bl("n6", fu("n8"), von=fu("n2"), dauer=1.3, delay=0.4), drehen("n6", fu("n8"), gegen=True, delay=0.8), ps("b1", fu("n8"), after=True),
     mv("r14", [44.5, 20.5], delay=3.6), mv("r20", [46, 28.5], delay=3.8), ps("b1", fu("n11"), delay=6.2),
     mv("r18", [63, 28], delay=8.0), mv("r19", [57, 40.5], delay=8.2)),
   S("Sechs bis zehn: Punkt", "Und weiter. Vom Linksaußen auf den Neuner, sechs. Ablage auf den Zehner, sieben. Raus zum Rechtsaußen, acht. Zurück auf den Außenverteidiger, neun. Und der zehnte Pass kommt beim Innenverteidiger an. Das gibt einen Punkt für Team Neon.",
     ps("b1", fu("n9"), delay=1.0), mv("r14", [45, 13], delay=1.8), mv("r20", [47, 22], delay=2.6), ps("b1", fu("n10"), delay=3.8),
     mv("r18", [62.5, 27], delay=4.6), ps("b1", fu("n7"), delay=5.8), ps("b1", fu("n2"), delay=8.0), mv("r18", [67.5, 30], delay=8.8),
     ps("b1", fu("n5"), delay=10.6), mv("r19", [59, 45.5], delay=11.2)),
   S("Abgefangen, Minitor: Punkt", "Team Neon spielt weiter, über den Innenverteidiger auf den Sechser. Der will steil auf den Neuner. Aber ein Roter hat's geahnt und läuft in den Pass. Sofort der Abschluss ins Minitor, und das gibt einen Punkt für Team Rot. Danach spielt der Trainer einen neuen Ball zum Torwart.",
     ps("b1", fu("n6"), delay=1.6), mv("r20", [51.5, 21], delay=6.6), ps("b1", fu(51.5, 21), delay=6.8), ps("b1", TOR_OR, delay=9.6))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Ball weg? Dann sofort gemeinsam drauf.", "Ball weg? Sofort drauf",
    "Verliert Team Neon den Ball, gibt es kein Abwinken. Die drei, die am nächsten stehen, gehen sofort drauf und machen den Weg zu den Minitoren zu. Einer greift an, die anderen stellen die Passwege zu. Ist der Ball zurück, spielt Neon raus aus dem Gedränge und zählt von vorn.",
    sp(**V1), [B("b1", *fu("r19", **V1))] + ERSATZ,
    [S("Ball weg: Drei gehen sofort drauf", "Ein Roter hat den Ball erobert und sucht das Minitor. Kein Abwinken, kein Stehenbleiben. Die drei Nächsten gehen sofort drauf. Der Sechser von innen, der Außenverteidiger von außen, der Innenverteidiger von hinten.",
       mv("n6", [59.5, 31], delay=6.4), mv("n2", [70.5, 28.5], delay=8.6), mv("n5", [65.5, 36.5], delay=10.4)),
     S("Zugemacht und abgenommen", "Jetzt ist von drei Seiten zu. Der Rote findet keinen Weg mehr. Der Sechser geht in den Zweikampf und nimmt ihm den Ball ab.",
       abnehmen("n6", "b1", delay=5.2)),
     S("Raus aus dem Druck, neu zählen", "Und sofort raus aus dem Gedränge. Der Sechser spielt flach auf die freie Seite, zum Innenverteidiger links. Neon hat den Ball wieder, und gezählt wird von vorn.",
       ps("b1", fu("n4"), delay=2.4), mv("r20", [44, 35], delay=4.0), mv("n5", list(V1["n5"]), delay=6.0), mv("n2", list(V1["n2"]), delay=6.0))]),
  V("Steigerung", "Und jetzt die Steigerung: Zehn Pässe zählen nur, wenn dabei mindestens einmal die Plätze getauscht wurden.", "Zehn Pässe mit Platztausch",
    "Team Neon bekommt den Punkt nur noch, wenn innerhalb der zehn Pässe mindestens zwei Spieler die Plätze getauscht haben. Der Außenverteidiger rückt ein, ein Mittelfeldspieler geht dafür raus an die Linie, oder der Sechser lässt sich nach hinten fallen. Die Ordnung bleibt gleich, nur die Spieler wechseln. Die Zonenregel gilt weiter.",
    sp(), [B("b1", *fu("n1"))] + ERSATZ,
    [S("Platztausch: einrücken, rausgehen", "Der Torwart spielt auf den Innenverteidiger. Jetzt der Platztausch auf der rechten Seite. Der Außenverteidiger rückt ein in die Mitte, und der Zehner geht dafür raus an die Linie. Ein Roter geht mit ihm mit.",
       ps("b1", fu("n5"), delay=0.6), mv("n2", list(N2I), delay=5.6), mv("n10", list(N10A), delay=8.4), mv("r18", [68, 27.5], delay=10.8)),
     S("Kopf hoch: Innen ist einer frei", "Der Innenverteidiger nimmt den Kopf hoch. Der Zehner ist außen zugestellt, aber innen steht der eingerückte Außenverteidiger frei. Flach rein zu ihm, und gleich weiter auf den Sechser.",
       bl("n5", fu(*N2I), dauer=4.6, delay=0.4), ps("b1", fu(*N2I), delay=7.4), ps("b1", fu("n6"), delay=9.2)),
     S("Links kippt der Sechser ab: Punkt", "Links dasselbe Spiel. Der Sechser spielt auf den Innenverteidiger und lässt sich nach hinten links fallen. Der Außenverteidiger schiebt dafür hoch. So läuft der Ball weiter bis zum zehnten Pass. Getauscht wurde auch, also gibt das einen Punkt für Team Neon.",
       ps("b1", fu("n4"), delay=1.2), mv("n6", list(N6L), delay=3.4), mv("n3", list(N3H), delay=6.6),
       ps("b1", fu(*N6L), delay=8.6), ps("b1", fu(*N3H), delay=10.2))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
