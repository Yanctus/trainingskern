import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 20-P13 (U18+, Woche 29 Phase 3). Passmuster ohne Gegner: zwei Dreiergruppen auf einem Feld von 40 x 25 Yards
# (37 x 23 m, gerundet 35 x 25 m) mit zwei großen Toren und Torhütern, je Gruppe drei Dummys. Im Original arbeiten auf
# einem zweiten Feld zwei weitere Gruppen (nur im Text). Lage wie im PDF (Tore oben und unten an den langen Seiten),
# nichts gedreht oder gespiegelt: Feld x 17-83, y 4-51 (gleicher Maßstab in beiden Richtungen, 1,88 Einheiten je Meter).
# Die Felder sind in der Mitte längs geteilt (gestrichelt). Strafräume des PDF nicht maßstabsgetreu: nur die Torräume echt.
# Gruppe links (PDF navy, Video blau) = Team Neon, spielt auf das untere Tor („out to in“): Außenverteidiger 2 (aus Sicht
# des Angriffs nach unten rechts), Achter 8, Neuner 9 (Video 10). Gruppe rechts (PDF pink, Video rot) = Team Rot, spielt auf
# das obere Tor (Flügel): Außenverteidiger 12 (Video 66), Achter 18, Neuner 19. Beide Torhüter neutral (k1 oben, k2 unten).
# Wettbewerb zwischen den Gruppen (Video „competition between groups“): jeder Treffer gibt einen Punkt für das Team.
# Ein Trainer statt zwei: links neben dem Feld bei Neon wie im PDF (er presst im Coaching-Punkt).
# Ablauf nach PDF, Ton und Video (0:00-0:28): Neon: Torwart -> Neuner, Ablage auf den Achter und aufdrehen, Achter spielt den
# Außenverteidiger an, der von außen nach innen startet, Abschluss. Rot: Torwart -> Außenverteidiger -> Neuner -> Ablage auf
# den Achter, Achter schickt den hinterlaufenden Außenverteidiger die Linie hoch, Flanke, Neuner trifft.
# Dummys leicht versetzt (PDF), damit Läufe und Pässe an ihnen vorbeigehen.
# Fassungen: Key Coaching Point (Trainer presst halbaktiv, Doppelpass zum Lösen) als Coaching-Punkt und Progression
# bzw. Ton 0:28-0:41 (auf Zuruf eine andere Kombination: Flügel -> Achter -> Flügel, Flanke auf den Neuner) als Steigerung.
# Sichtkegel: Grundform keiner (Text, Ton und Video geprüft). Steigerung: PDF „improve players' awareness“ -> der
# Außenverteidiger schaut vor der Flanke zum Neuner.
# Drehen: der Neuner legt ab und dreht auf („touch to set and spin“). Zweikampf: keiner (der Trainer presst nur halbaktiv).
# Keine Dublette: UE-285 (innen und außen hinterlaufen), UE-439 (46-P3, eine Gruppe, ein Tor) sind andere Formen.
FX0, FX1, FY0, FY1 = 17, 83, 4, 51
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), rect(32.8, FY0, 34.4, 10.3), rect(32.8, FY1 - 10.3, 34.4, 10.3),
         line(50, FY0, 50, FY1)]
TORE = [{"x": 50, "y": FY0, "side": "top", "size": "gross"}, {"x": 50, "y": FY1, "side": "bottom", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "35 m", "25 m")
CONES = [C(40, 19.5, shape="dummy"), C(25, 26.5, shape="dummy"), C(32.7, 37, shape="dummy"),
         C(58.5, 20.5, shape="dummy"), C(57, 27, shape="dummy"), C(72.3, 35.6, shape="dummy")]
T = P("T", "c", 10, 30, "T")
ERSATZ = [B("s1", 9.5, 34), B("s2", 9.5, 36.5)]
POS = {"k1": (49, 8.5), "k2": (50, 47.5), "n2": (21, 20.9), "n8": (33.3, 17.4), "n9": (37.5, 33.5),
       "r19": (64, 17.8), "r18": (58.8, 34), "r12": (77.7, 38)}
def tm(i): return "t" if i[0] == "k" else ("a" if i[0] == "n" else "b")
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, tm(i), *p, "TW" if i[0] == "k" else i[1:]) for i, p in d.items()] + [T]
def fu(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
def zu(ball, p, **k): return ps(ball, fu(p), **k)
BALLS = [B("b1", *fu(POS["k1"])), B("b2", *fu(POS["k2"]))] + ERSATZ
N2Z = (41, 30.5)       # dorthin startet der Außenverteidiger von außen nach innen
R12Z = (76.5, 15)      # dorthin hinterläuft der rote Außenverteidiger
R19Z = (55, 11)        # dort trifft der rote Neuner die Flanke
N9D = (46, 37)         # Neuner nach dem Doppelpass

u = {"title": "Zu dritt, der Außen geht mit", "code": "UE-469", "kind": "Übungsform",
 "focuses": ["Zusammenspiel", "Torschuss", "Passspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 16,
 "field_size": "35 x 25 m",
 "description": "Zwei Dreiergruppen aus Außenverteidiger, Achter und Neuner spielen feste Passmuster an Dummys vorbei. Jede Gruppe bekommt den Ball vom Torwart und schließt auf das andere Tor ab. Einmal startet der Außenverteidiger von außen nach innen, einmal hinterläuft er und flankt. Die Gruppen spielen gegeneinander um die meisten Treffer.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 25 Metern mit zwei großen Toren, in der Mitte längs geteilt. In jeder Hälfte stehen drei Dummys. Mit mehr Spielern ein zweites Feld daneben.",
  "Verteilen: In jeder Hälfte eine Dreiergruppe mit Außenverteidiger, Achter und Neuner, beide Gruppen spielen gleichzeitig. Dazu ein Torwart in jedem Tor. Team Neon spielt auf das untere Tor, Team Rot auf das obere. Der Trainer steht mit Bällen an der Seite.",
  "Ablauf: Der Torwart spielt die Gruppe an, sie spielt ihr Muster an den Dummys vorbei bis zum Abschluss. Neon: Neuner legt ab, Achter schickt den Außenverteidiger von außen nach innen. Rot: über den Neuner zum Achter, der Außenverteidiger hinterläuft und flankt.",
  "Wertung und Wechsel: Jeder Treffer gibt einen Punkt für das Team. Nach jedem Durchgang die Positionen in der Gruppe tauschen, nach einigen Minuten die Muster und die Felder wechseln."],
 "organisation_show": ORG,
 "coaching_points": ["Ablage mit einem Kontakt, dann aufdrehen", "Pass genau in den Lauf", "Mit Tempo in den freien Raum", "Flanke scharf vors Tor"],
 "materials": ["2 große Tore", "6 Dummys", "Hütchen für das Feld", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zu dritt, der Außen geht mit. Zwei Dreiergruppen, jede mit Außenverteidiger, Achter und Neuner. Sie spielen feste Muster an den Dummys vorbei und schließen ab. Und der Außenverteidiger ist jedes Mal vorn mit dabei.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": BALLS,
  "steps": [
   S("Neon: Torwart auf den Neuner, Ablage", "Wir fangen mit Neon an. Der Torwart spielt den Neuner an. Der lässt den Ball mit einem Kontakt zum Achter prallen und dreht sofort auf.",
     zu("b1", POS["n9"], delay=0.6), zu("b1", POS["n8"], after=True), drehen("n9", [40, 44], gegen=True, delay=4.6),
     mv("n9", (39, 41), delay=5.6)),
   S("Von außen nach innen: Punkt", "Jetzt startet der Außenverteidiger von außen nach innen. Der Achter spielt ihn in den Lauf, und er schließt ab. Das gibt einen Punkt für Team Neon.",
     mv("n2", (30, 23), delay=0.4), mv("n2", N2Z, after=True), zu("b1", N2Z, delay=1.6), ps("b1", [46, 51.6], delay=4.4)),
   S("Rot: über den Neuner zum Achter", "Auf der anderen Seite spielt Rot sein eigenes Muster. Der Torwart spielt den Außenverteidiger an, der spielt steil auf den Neuner. Ablage auf den Achter.",
     zu("b2", POS["r12"], delay=0.6), zu("b2", POS["r19"], after=True), zu("b2", POS["r18"], after=True),
     drehen("r19", [58, 8], gegen=True, delay=7.4)),
   S("Hinterlaufen, Flanke: Punkt", "Der Außenverteidiger hinterläuft die Linie hoch. Der Achter schickt ihn, er flankt, und der Neuner trifft. Das gibt einen Punkt für Team Rot. Danach tauschen die Spieler die Positionen.",
     mv("r12", R12Z, delay=0.3), zu("b2", R12Z, delay=1.0), mv("r19", R19Z, delay=2.2), zu("b2", R19Z, delay=4.0),
     ps("b2", [52.5, 3.4], after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Der Trainer setzt halbaktiv Druck, und die Gruppe löst sich mit einem Doppelpass.", "Doppelpass gegen den Trainer",
    "Der Trainer kommt jetzt halbaktiv auf den Neuner zu. Er greift nicht richtig an, aber er steht im Weg. Der Neuner löst sich mit einem schnellen Doppelpass mit dem Achter. Danach legt er dem Außenverteidiger den Ball in den Lauf.",
    sp(), BALLS, [
     S("Trainer presst, Doppelpass", "Der Torwart spielt den Neuner an. Sofort kommt der Trainer und macht Druck. Der Neuner prallt zum Achter, löst sich vom Trainer und kriegt den Ball zurück.",
       zu("b1", POS["n9"], delay=0.4), mv("T", (31, 31), delay=1.4), zu("b1", POS["n8"], delay=3.8), mv("n9", N9D, delay=4.2),
       zu("b1", N9D, delay=5.6)),
     S("In den Lauf, Abschluss: Punkt", "Kopf hoch. Der Außenverteidiger startet von außen nach innen, und der Neuner legt ihm den Ball hin. Abschluss. Das gibt einen Punkt für Team Neon.",
       bl("n9", [40.8, 31], von=fu(POS["n8"]), dauer=1.3, delay=0.2), mv("n2", (30, 23), delay=0.6), mv("n2", N2Z, after=True),
       zu("b1", N2Z, delay=3.0), ps("b1", [44.5, 51.6], delay=5.0))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die Steigerung: Auf Zuruf des Trainers spielt die Gruppe ein anderes Muster.", "Auf Zuruf ein anderes Muster",
    "Der Trainer ruft vor jedem Ball ein Muster. Hier geht der Ball vom Außenverteidiger zum Achter und wieder zurück zum Außenverteidiger. Der geht außen durch und flankt auf den Neuner. So muss jeder schnell umdenken und den Kopf oben haben.",
    sp(n2=(21, 14)), BALLS, [
     S("Über außen zum Achter und zurück", "Der Trainer ruft ein neues Muster. Der Torwart spielt den Außenverteidiger an, der spielt zum Achter. Der Achter schickt ihn sofort die Seite runter.",
       zu("b1", (21, 14), delay=0.6), zu("b1", POS["n8"], after=True), mv("n2", (19.5, 42), delay=4.4), zu("b1", (19.5, 42), delay=5.0)),
     S("Kopf hoch, Flanke auf den Neuner: Punkt", "Kopf hoch, wo ist der Neuner? Der startet zum Tor, und die Flanke kommt flach in seinen Lauf. Das gibt einen Punkt für Team Neon.",
       bl("n2", [37, 44], von=fu(POS["n8"]), dauer=1.3, delay=0.2), mv("n9", (41, 44), delay=0.8), zu("b1", (41, 44), delay=2.4),
       ps("b1", [45.5, 51.6], after=True))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
