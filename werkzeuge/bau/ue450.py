import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# 19-P13 (U18+, Woche 18 Phase 6). 50 x 50 Yards = 46 x 46 m (gerundet 45 x 45 m): großes Tor mit Strafraum, eine Querlinie
# 30 m vor dem Tor (im PDF bei 35 Yards), dahinter ein Streifen mit zwei Minitoren auf der Grundlinie. Zwischen Strafraum und
# Querlinie trennen zwei gestrichelte Linien die Mitte (vier gegen vier) von den zwei Außenbahnen (je ein Außenverteidiger
# und ein Flügelspieler, Kurzpässe über 10 Yards = 9 m).
# HALBES FELD QUER mit bau/halbfeld.py (Regel in AUFTRAG.md, Vorbild ue352.py / ue366.py / ue431.py):
# F = Halbfeld(tief=45, breit=45, tor="links"). Trainiert wird das verteidigende Team (PDF blau, Video gelb) = Team Neon.
# Es verteidigt das große Tor LINKS und kontert nach rechts auf die Minitore (Team Neon spielt wie überall nach rechts).
# Lage wie im PDF (Tor links), nichts gedreht oder gespiegelt. Der Strafraum ist in echter Größe gezeichnet (40 m breit), im
# PDF ist er nur etwa halb so breit wie das Feld. Darum beginnen die Bahnlinien hier erst am Strafraum (im PDF laufen sie bis
# zur Torlinie). Die zweite senkrechte Zonenlinie des PDF (10-Yards-Streifen vor dem Strafraum) und der Mittelkreis fehlen:
# Sie haben im Ablauf keine Aufgabe.
# Nummern passend zur Sprache: Team Neon Torwart, Außenverteidiger 2 und 3, Innenverteidiger 4 und 5 (im PDF 6 und 5),
# Sechser und Achter (im PDF 4 und 8). PDF pink (Angreifer) -> Team Rot, Rolle plus zehn: Sechser 16 (PDF 4), Achter 18 (PDF 8),
# Zehner 20 (PDF 10), Neuner 19, Rechtsaußen 17 (PDF 7), Linksaußen 21 (PDF 11).
# Ein Trainer statt zwei: unten an der Seitenlinie, nahe am roten Sechser, dem er jeden neuen Ball gibt.
# Ablauf nach PDF, Ton und Video (0:06-0:30): Kurzpässe außen, in der Mitte Sechser -> Zehner -> Sechser -> steil auf den
# Neuner -> Ablage auf den Achter -> raus in die Außenbahn, eins gegen eins, Flanke, Abschluss. Die Übungsbälle außen werden
# ins Aus gespielt, sobald der Spielball nach außen geht (im Video bleiben sie liegen).
# Wertung ergänzt: Treffer ins große Tor = Punkt für Team Rot, Treffer ins Minitor nach Ballgewinn = Punkt für Team Neon
# (im Original nur „finish in the mini-goal“). Die Zusatzregel „Außenverteidiger gewinnt das Duell, kontert aufs Minitor,
# der Trainer spielt sofort einen neuen Ball zum Flügelspieler, der trotzdem flankt“ (Text, Ton, Video 0:34-0:46) steht in
# organisation und in der Beschreibung, sie hat keine eigene Tafel (das PDF hat genau zwei Coaching-Punkte).
# Fassungen: die zwei „Key Coaching Point 1“ des PDF. Fassung 1 = Lücken klein halten (Sechser und Achter als Paar, Steilpass
# abgefangen, Minitor), Fassung 2 = nach dem Ballgewinn hinten sieben gegen sechs mit Torwart herausspielen (Video 0:54-1:06).
# Sichtkegel: Im Original kein Scannen (Text, Ton und Video geprüft; die Kreise im Video sind nur Hervorhebungen). Kein Kegel.
# Zweikampf: abnehmen() in Fassung 2 (der Innenverteidiger ist eng am roten Neuner und nimmt ihm den Ball ab, mit to weg
# vom Gegner). In Fassung 1 wird ein Pass abgefangen (mv + ps, kein Zweikampf).
# Keine Dublette: UE-333 (vier im Zentrum, ohne Außenbahnen), UE-308 (Flanken klären fünf gegen fünf) und UE-431
# (Dreierriegel in der Mittelzone) sind andere Formen.
F = hf.Halbfeld(tief=45, breit=45, tor="links")   # Tor links (x 10), Grundlinie mit Minitoren rechts (x 90), y 3-52
QL = 30                                            # Querlinie, Meter vor der Torlinie
B1, B2 = 12, 33                                    # Bahnlinien: Außenbahnen je 12 m, Mitte 21 m breit
def X(p): return F(*p)                 # Meter -> Tafel
def fu(p): return hf.am_fuss(F(*p))    # Pass zum Spieler / Ball am Fuß
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
T = h.P("T", "c", 72, 55.3, "T")       # unten an der Seitenlinie, auf Höhe des roten Sechsers
ERSATZ = [h.B("s1", 75.5, 55.8), h.B("s2", 78, 55.8)]
POS = {"n1": (2.5, 22.5), "n5": (19, 16.5), "n4": (18.5, 28), "n3": (21, 5), "n2": (21, 40),
       "n6": (26.5, 17), "n8": (26.5, 27.5),
       "r19": (22.5, 22), "r20": (30.5, 15.5), "r18": (30, 29.5), "r17": (30, 5), "r21": (30, 40), "r16": (38, 22.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, "a" if i[0] == "n" else "b", *X(p), "TW" if i == "n1" else i[1:]) for i, p in d.items()] + [T]
Q0, Q1 = X((QL, 0)), X((QL, 45))
S0, S1 = X((16.5, B1)), X((16.5, B2))
LINES = F.linien(mittelkreis=False) + [line(Q0[0], Q0[1], Q1[0], Q1[1]),
         line(S0[0], S0[1], Q0[0], S0[1]), line(S1[0], S1[1], Q0[0], S1[1])]
MT = (6, 39)                           # Minitore auf der Grundlinie (q in Metern)
TORE = [F.tor()] + F.minitore(*MT)
MT_OBEN, MT_UNTEN = X((45.4, MT[0])), X((45.4, MT[1]))   # Ball im Minitor
DIMS = F.masslinie("45 m")
AUS_OBEN, AUS_UNTEN = [X((23, 0))[0], 1.4], [X((23, 0))[0], 53.6]   # Übungsbälle ins Aus
def kurz(n, t0=0.5, takt=2.2, start="r"):
    # Kurzpässe in beiden Außenbahnen: n Pässe, abwechselnd zum Außenverteidiger und zurück zum Flügelspieler
    out = []
    for i in range(n):
        zum_av = (i % 2 == 0) == (start == "r")
        out += [zu("b2", POS["n3"] if zum_av else POS["r17"], delay=round(t0 + i * takt, 1)),
                zu("b3", POS["n2"] if zum_av else POS["r21"], delay=round(t0 + 0.2 + i * takt, 1))]
    return out
R16V = (35, 22.5)      # der rote Sechser rückt für den Rückpass ein Stück vor
N6RAUS = (28.5, 16)    # unser Sechser rückt zum roten Zehner raus
FL = (25, 40)          # dort nimmt der Linksaußen den Ball in der Außenbahn an
GL = (6, 40)           # von dort kommt die Flanke
NAH = (6.5, 26.5)      # der rote Neuner am ersten Pfosten
FANG = (29, 22.8)      # Fassung 1: dort fängt der Achter den Steilpass ab

u = {"title": "Mitte zu, Flanke klären", "code": "UE-450", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 13, "players_max": 13,
 "field_size": "45 x 45 m",
 "description": "Team Neon verteidigt mit Torwart und sechs Feldspielern das große Tor gegen sechs Angreifer von Team Rot. In der Mitte will Rot steil auf seinen Neuner spielen und von dort raus auf den Flügel. Sechser und Achter von Neon sollen genau diesen Pass verhindern. Kommt der Ball doch nach außen, wird die Flanke im Strafraum verteidigt. Nach jedem Ballgewinn kontert Neon auf zwei Minitore.",
 "organisation": ["Aufbauen: Ein Feld von 45 mal 45 Metern mit großem Tor und Strafraum, gegenüber stehen auf der Grundlinie zwei Minitore. 30 Meter vor dem großen Tor liegt eine Querlinie. Zwischen Strafraum und Querlinie trennen zwei Linien die Mitte von zwei Außenbahnen, jede 12 Meter breit.",
  "Verteilen: Team Neon mit Torwart, zwei Innenverteidigern, Sechser und Achter in der Mitte, dazu je ein Außenverteidiger in den Außenbahnen. Team Rot mit Sechser, Achter, Zehner und Neuner in der Mitte und je einem Flügelspieler außen. Jedes Paar außen hat einen eigenen Ball. Der Trainer steht mit Bällen an der Seitenlinie.",
  "Ablauf: Außen spielen sich Flügelspieler und Außenverteidiger den Ball direkt zu, über etwa 9 Meter. In der Mitte baut Rot auf, Achter und Zehner sollen den Ball berühren, dann geht er steil auf den Neuner und von dort nach außen. Jetzt gilt es. Der Flügelspieler geht ins Eins-gegen-eins und flankt, alle anderen verteidigen oder stürmen den Strafraum.",
  "Wertung: Ein Treffer ins große Tor gibt einen Punkt für Team Rot. Erobert Team Neon den Ball und trifft ein Minitor, gibt das einen Punkt für Team Neon. Gewinnt der Außenverteidiger sein Duell, kontert er allein aufs Minitor, und der Trainer spielt sofort einen neuen Ball zum Flügelspieler, der trotzdem flankt. Nach jedem Angriff bekommt der rote Sechser den nächsten Ball."],
 "organisation_show": ORG,
 "coaching_points": ["Sechser und Achter: eng bleiben, kein Pass durch die Mitte", "Außen innen stehen und nur die Grundlinie anbieten", "Bei der Flanke zwischen Gegner und Tor, auf der Ballseite", "Laut reden: wer geht drauf, wer sichert?"],
 "materials": ["1 großes Tor", "2 Minitore", "Hütchen für die Linien", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Mitte zu, Flanke klären. Team Neon verteidigt das große Tor, sieben gegen sechs mit Torwart. Rot will durch die Mitte auf seinen Neuner und dann raus zur Flanke. Wir machen die Mitte zu, und wenn die Flanke doch kommt, klären wir sie im Strafraum.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(),
  "balls": [h.B("b1", *fu(POS["r16"])), h.B("b2", *fu(POS["r17"])), h.B("b3", *fu(POS["r21"]))] + ERSATZ,
  "steps": [
   S("Außen Kurzpässe, in der Mitte baut Rot auf", "Außen spielen sich Flügelspieler und Außenverteidiger den Ball direkt zu, immer hin und her. In der Mitte baut Team Rot auf. Der rote Sechser spielt den Zehner an und bekommt den Ball gleich zurück. Unser Sechser rückt dabei zum Zehner raus.",
     *kurz(6), zu("b1", POS["r20"], delay=8.0), lauf("n6", N6RAUS, delay=8.3), lauf("r16", R16V, delay=8.6),
     zu("b1", R16V, delay=10.6)),
   S("Lücke zu groß: steil auf den Neuner", "Jetzt steht unser Achter zu weit weg vom Sechser. Die Lücke zwischen den beiden ist zu groß. Der rote Sechser spielt flach durch, steil auf den Neuner. Der Achter will noch dazwischen, kommt aber zu spät.",
     *kurz(4), zu("b1", POS["r19"], delay=7.6), lauf("n8", (28.5, 25), delay=8.0), lauf("n5", (20.5, 20), delay=8.8)),
   S("Ablage, raus auf den Flügel", "Der Neuner lässt klatschen auf den roten Achter. Der spielt sofort raus in die Außenbahn, in den Lauf vom Linksaußen. Das ist das Signal. Die Übungsbälle außen gehen ins Aus, ab jetzt spielen alle mit.",
     zu("b1", POS["r18"], delay=0.5), h.ps("b3", AUS_UNTEN, delay=3.2), h.ps("b2", AUS_OBEN, delay=3.4),
     lauf("r21", FL, delay=3.4), zu("b1", FL, delay=3.8), lauf("n2", (20, 38.5), delay=4.4)),
   S("Eins gegen eins außen, alle in den Strafraum", "Der Linksaußen geht ins Eins-gegen-eins. Unser Außenverteidiger bleibt innen und lässt ihn nur zur Grundlinie. In der Mitte sprinten alle in den Strafraum. Die Innenverteidiger wollen zwischen Gegner und Tor stehen, und zwar auf der Ballseite. Drüben rückt der zweite Außenverteidiger ein.",
     h.dr("r21", "b1", X((14, 41.5)), delay=0.4), h.dr("r21", "b1", X(GL), after=True),
     lauf("n2", (14.5, 37.5), delay=0.7), lauf("n2", (9, 36), after=True),
     lauf("r19", NAH, delay=4.6), lauf("n4", (8.5, 23.5), delay=5.0), lauf("n1", (1.5, 25), delay=5.0),
     lauf("r20", (9.5, 17), delay=5.2), lauf("n5", (6, 19), delay=5.4), lauf("r18", (17.5, 31), delay=5.6), lauf("n8", (14.5, 26.5), delay=5.8),
     lauf("n6", (14, 20.5), delay=6.0), lauf("r17", (13.5, 10), delay=9.6), lauf("n3", (9, 11.5), delay=9.9), lauf("r16", (27, 22.5), delay=10.2)),
   S("Flanke, Neuner trifft: Punkt", "Die Flanke kommt flach an den ersten Pfosten. Diesmal ist der rote Neuner einen Schritt schneller als sein Innenverteidiger und drückt den Ball über die Linie. Das gibt einen Punkt für Team Rot. Danach gehen alle zurück auf ihre Plätze, und der Trainer spielt den nächsten Ball zum roten Sechser.",
     zu("b1", NAH, delay=0.5), h.ps("b1", [9.4, 35], after=True, delay=0.3))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Sechser und Achter bleiben eng zusammen.", "Sechser und Achter eng",
    "Sechser und Achter von Team Neon verteidigen als Paar. Der Abstand zwischen ihnen bleibt so klein, dass kein flacher Pass auf den Neuner durchgeht. Rückt einer zum Ball raus, schiebt der andere sofort schräg hinter ihn. So muss Team Rot außen herum spielen oder den Pass riskieren. Fängt das Paar ihn ab, geht es ohne Umweg auf ein Minitor.",
    sp(), [h.B("b1", *fu(POS["r16"])), h.B("b2", *fu(POS["r17"])), h.B("b3", *fu(POS["r21"]))] + ERSATZ,
    [S("Einer rückt raus, der andere schiebt nach", "Gleiche Lage. Der rote Sechser spielt den Zehner an, und unser Sechser rückt raus. Diesmal schiebt der Achter sofort mit, schräg hinter seinen Partner. Der Ball geht zurück, aber die Lücke ist zu.",
       *kurz(5), zu("b1", POS["r20"], delay=1.6), lauf("n6", N6RAUS, delay=1.9), lauf("r16", R16V, delay=2.4),
       lauf("n8", (26, 22.5), delay=6.2), zu("b1", R16V, delay=9.6)),
     S("Steilpass abgefangen", "Der rote Sechser versucht es trotzdem und spielt steil Richtung Neuner. Der Achter hat darauf gewartet. Zwei Schritte nach vorn, und er hat den Ball.",
       *kurz(3, start="n"), zu("b1", FANG, delay=3.6), lauf("n8", FANG, delay=4.0)),
     S("Ohne Umweg ins Minitor: Punkt", "Jetzt schnell. Der Achter geht mit dem ersten Kontakt am roten Sechser vorbei und dribbelt über die Querlinie. Von dort schiebt er flach ins Minitor. Das gibt einen Punkt für Team Neon.",
       *kurz(4, start="r", takt=2.4), h.dr("n8", "b1", X((34, 28.5)), delay=1.4), lauf("r16", (36.5, 26), delay=1.8),
       h.dr("n8", "b1", X((40.5, 34)), delay=4.6), h.ps("b1", MT_UNTEN, after=True, delay=0.3))],
    dims=DIMS),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Ball erobert? Dann spielen wir uns mit dem Torwart in Überzahl hinten raus.", "Hinten raus in Überzahl",
    "Erobert Team Neon den Ball vor dem eigenen Tor, spielen sofort alle mit. Mit dem Torwart sind es sieben gegen sechs. Die Außenverteidiger gehen breit, der Torwart ist immer anspielbar. Neon lässt den Ball laufen, bis eine Lücke aufgeht, spielt dann durch und schließt in einem der beiden Minitore ab.",
    sp(r16=R16V), [h.B("b1", *fu(R16V)), h.B("b2", *fu(POS["r17"])), h.B("b3", *fu(POS["r21"]))] + ERSATZ,
    [S("Eng am Neuner: Ball erobert", "Der Steilpass kommt durch. Aber der Innenverteidiger ist früh eng am roten Neuner dran. Der kann nicht aufdrehen, und der Innenverteidiger nimmt ihm den Ball ab. Außen gehen die Übungsbälle sofort ins Aus.",
       zu("b1", POS["r19"], delay=0.6), abnehmen("n4", "b1", X((17, 30.5)), delay=5.4),
       h.ps("b3", AUS_UNTEN, delay=9.4), h.ps("b2", AUS_OBEN, delay=9.6)),
     S("Zurück zum Torwart, außen breit", "Erst mal raus aus dem Druck. Der Ball geht zurück zum Torwart, und der rote Neuner läuft hinterher. Beide Außenverteidiger gehen breit bis an die Seitenlinie. Jetzt sind wir einer mehr.",
       zu("b1", POS["n1"], delay=1.6), lauf("r19", (9, 23.5), delay=3.4), lauf("n2", (17.5, 42.5), delay=5.2), lauf("n3", (17.5, 2.5), delay=5.4),
       lauf("r21", (26.5, 40), delay=7.0), lauf("r17", (24.5, 5), delay=7.2)),
     S("Torwart nach außen, rein in die Mitte", "Der Torwart spielt flach raus zum Außenverteidiger. Der Linksaußen von Rot läuft an. Vorher ist der Ball schon wieder weg, rein in die Mitte zum Achter, der sich in der Lücke anbietet.",
       zu("b1", (17.5, 42.5), delay=0.6), lauf("r21", (22.5, 41.5), delay=2.6), lauf("n8", (25, 34.5), delay=3.4),
       zu("b1", (25, 34.5), delay=6.6), lauf("r18", (27, 38), delay=8.4)),
     S("Durch die Lücke, Minitor: Punkt", "Auf der anderen Seite startet unser Sechser in den freien Raum hinter der Querlinie. Der Achter spielt durch die Lücke genau in seinen Lauf. Noch zwei Schritte, dann schiebt der Sechser ins Minitor. Das gibt einen Punkt für Team Neon.",
       lauf("n6", (37, 11.5), delay=0.6), zu("b1", (37, 11.5), delay=4.0), lauf("r20", (33, 14), delay=4.4),
       h.dr("n6", "b1", X((41.5, 8)), delay=7.4), h.ps("b1", MT_OBEN, after=True, delay=0.3))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
