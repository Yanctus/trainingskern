import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 46-P6 (U18+, Woche 29 Phase 3). Fünf Angreifer plus Torwart gegen vier Feldspieler plus Torwart, 40 x 40 Yards
# (37 x 37 m, gerundet 35 x 35 m), zwei große Tore. Vor dem Tor von Rot eine Torzone (rund 11 m tief, im PDF hinter der
# „Abseitslinie“), in die der Ball nur per Pass hinein darf; die Verteidiger dürfen erst hinein, wenn der Ball drin ist.
# Kein halbes Feld (nur 35 m breit) und kein langes Feld (quadratisch): Feld x 25,5-74,5, y 3-52 (1,4 Einheiten je Meter),
# normale Figuren. Quer gelegt, damit Team Neon wie üblich nach rechts angreift: gegenüber dem PDF (Angriff nach oben) im
# Uhrzeigersinn gedreht, nicht gespiegelt (PDF links = oben). Linien: Torzone gestrichelt, Torraum vor dem Tor von Rot
# (im PDF ein Kasten etwa in Torraumgröße); Mittellinie und Bogen des PDF weggelassen (ohne Aufgabe im Ablauf).
# PDF blau = Team Neon: Torwart (neutral k1) spielt als tiefer Mittelfeldspieler mit, Achter und Zehner (Video 8 und 17),
# vorn Linksaußen 11 (Video 10), Neuner 9, Rechtsaußen 7 (Video 47). PDF pink = Team Rot plus zehn: Innenverteidiger 14 und
# 15, Sechser 16 und Achter 18 („box four“). Beide Torhüter neutral (k1 Neon, k2 Rot). Ein Trainer statt zwei, unten an der
# Seitenlinie in der Hälfte von Neon (dort liegen die Bälle).
# Ablauf nach PDF, Ton und Video (0:00-0:40): Torwart auf den Zehner, raus auf den Rechtsaußen, rein zum Neuner, Ablage auf
# den nachgerückten Zehner, direkt in die Zone für den Rechtsaußen, Abschluss.
# Wertung ergänzt: Treffer von Neon = Punkt für Team Neon, Konter-Treffer von Rot = Punkt für Team Rot. Zeitgrenze 10 bis
# 15 Sekunden je Angriff (Ton) in organisation.
# Fassungen: die zwei Key Coaching Points des PDF (Seitenwechsel auf den freien Mann; Pass zwischen die Linien, direkt
# durch auf den Neuner).
# Sichtkegel: Ton „get their heads up, look for teammates“, PDF KCP 2 „awareness“. Kegel beim Zehner vor dem Steckpass
# (Grundform, nach der Annahme mit von), beim Linksaußen nach dem Seitenwechsel (Fassung 1), beim Achter vor dem Pass
# zwischen die Linien und beim Zehner danach (Fassung 2).
# Zweikampf: keiner ausgespielt (das Original zeigt nur den Angriff; der Konter von Rot steht im Text).
# Keine Dublette: UE-439 (46-P3, Dummys), UE-089 (Überzahl im letzten Drittel, kleines Feld ohne Torzone).
FX0, FX1, FY0, FY1 = 25.5, 74.5, 3, 52
ZL = round(FX1 - 11 * 1.4, 1)          # Torzone: 11 m vor dem Tor von Rot
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), rect(round(FX1 - 7.7, 1), 14.7, 7.7, 25.6), line(ZL, FY0, ZL, FY1)]
TORE = [{"x": FX0, "y": 27.5, "side": "left", "size": "gross"}, {"x": FX1, "y": 27.5, "side": "right", "size": "gross"}]
DIMS = [{"x1": FX0, "y1": 58.6, "x2": FX1, "y2": 58.6, "text": "35 m"}]
T = P("T", "c", 41.5, 55.3, "T")
ERSATZ = [B("s1", 45, 55.8), B("s2", 47.5, 55.8)]
POS = {"k1": (28.3, 27.6), "n8": (31.5, 12), "n10": (33, 43.5), "n11": (50, 5), "n9": (50, 27.5), "n7": (50, 50.5),
       "r16": (40.3, 19.9), "r18": (41.3, 37.2), "r14": (58.3, 19), "r15": (58.5, 35), "k2": (72.1, 27.4)}
def tm(i): return "t" if i[0] == "k" else ("a" if i[0] == "n" else "b")
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, tm(i), *p, "TW" if i[0] == "k" else i[1:]) for i, p in d.items()] + [T]
def fu(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
def zu(ball, p, **k): return ps(ball, fu(p), **k)
BALL = [B("b1", *fu(POS["k1"]))] + ERSATZ
# Grundform
N9A = (49, 30.5)       # der Neuner kommt entgegen
N10A = (44, 37)        # der Zehner rückt für die Ablage nach
N7Z = (63, 42)         # Lauf des Rechtsaußen in die Zone
# Fassung 1: Seitenwechsel
V1R = {"r16": (43, 30), "r18": (45, 43), "r15": (60, 40), "r14": (60, 28.5)}
N9Z = (64, 21)
# Fassung 2: Pass zwischen die Linien
N10L = (47, 38)
N9Z2 = (65, 24)

u = {"title": "Nur per Pass in die Torzone", "code": "UE-468", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Torschuss", "Passspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 11, "players_max": 11,
 "field_size": "35 x 35 m",
 "description": "Team Neon greift mit fünf Feldspielern und dem Torwart als tiefem Mann gegen vier Feldspieler von Team Rot an. Vor dem Tor von Rot liegt eine Torzone, in die der Ball nur per Pass hinein darf. Neon kombiniert schnell mit wenigen Kontakten und spielt den Steckpass in die Zone, wenn ein Mitspieler hinter die Kette startet. Erobert Rot den Ball, kontert es auf das Tor von Neon.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 35 Metern mit zwei großen Toren. Elf Meter vor dem Tor von Rot eine Linie quer über das Feld, dahinter liegt die Torzone.",
  "Verteilen: Team Neon mit Achter, Zehner, zwei Flügelspielern und einem Neuner, dazu der Torwart als tiefer Mittelfeldspieler. Team Rot mit zwei Innenverteidigern und zwei zentralen Mittelfeldspielern als Viereck, dazu ein Torwart. Der Trainer steht mit Bällen an der Seitenlinie bei Neon.",
  "Ablauf: Der Torwart von Neon eröffnet jeden Angriff. In die Torzone darf niemand hineindribbeln, der Ball muss hineingespielt werden, und die Verteidiger dürfen erst nach dem Ball hinein. Neon hat je nach Ansage des Trainers zehn bis fünfzehn Sekunden für den Abschluss.",
  "Wertung: Ein Treffer von Team Neon gibt einen Punkt für Team Neon. Erobert Rot den Ball und trifft im Konter, gibt das einen Punkt für Team Rot. Danach bringt der Trainer den nächsten Ball zum Torwart von Neon."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch, wer ist frei?", "Schnell und direkt kombinieren", "Steckpass scharf und genau in den Lauf", "Lauf mit dem Pass, nicht vorher"],
 "materials": ["2 große Tore", "Hütchen für die Linie", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Nur per Pass in die Torzone. Neon greift mit fünf gegen vier an, der Torwart spielt hinten mit. Vor dem Tor von Rot liegt eine Zone, und da kommt der Ball nur per Pass hinein. Also schnell kombinieren und den Steckpass zur richtigen Zeit spielen.",
 "board": {"lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": BALL,
  "steps": [
   S("Torwart eröffnet über den Zehner", "Der Torwart von Neon eröffnet und spielt flach auf den Zehner. Der Achter von Rot schiebt rüber.",
     zu("b1", POS["n10"], delay=0.6), mv("r18", (39, 40.5), delay=2.2)),
   S("Raus auf den Flügel, rein zum Neuner", "Der Zehner legt raus auf den Rechtsaußen. Der Neuner kommt entgegen, und der Ball geht sofort rein zu ihm. Sein Innenverteidiger geht mit raus.",
     zu("b1", POS["n7"], delay=0.4), mv("r18", (42, 46), delay=1.8), mv("n9", N9A, delay=2.0), zu("b1", N9A, delay=3.0), mv("r15", (56, 33.5), delay=3.4)),
   S("Ablage, Kopf hoch, Steckpass in die Zone", "Der Neuner legt mit dem ersten Kontakt ab auf den Zehner, der nachgerückt ist. Kopf hoch! Der Rechtsaußen startet, und der Zehner spielt ihn direkt in die Zone an.",
     mv("n10", N10A, delay=0.2), bl("n10", fu(N9A), after=True), zu("b1", N10A, after=True),
     bl("n10", [62, 41.4], von=fu(N9A), dauer=1.3, after=True), mv("n7", N7Z, after=True), zu("b1", N7Z, delay=7.0),
     mv("r15", (60.5, 37.5), delay=7.6)),
   S("Abschluss: Punkt", "Der Rechtsaußen ist vor dem Verteidiger am Ball und schließt flach ab. Das gibt einen Punkt für Team Neon. Danach eröffnet wieder der Torwart von Neon.",
     dr("n7", "b1", [66, 40], delay=0.4), ps("b1", [75.1, 31.5], after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Steht Rot auf einer Seite, schnell auf die andere Seite zum freien Mann.", "Seitenwechsel, freier Mann",
    "Neon spielt auf einer Seite, und Rot schiebt mit allen dorthin. Auf der anderen Seite ist dann der Flügelspieler frei. Mit schnellen, direkten Pässen über Zehner und Achter kommt der Ball zu ihm. Er spielt sofort in die Zone, bevor Rot wieder rüberschiebt.",
    sp(), [B("b1", *fu(POS["n7"]))] + ERSATZ,
    [S("Rot schiebt zur Ballseite", "Der Ball ist beim Rechtsaußen. Rot schiebt mit allen vier zur Ballseite. Auf der anderen Seite steht unser Linksaußen jetzt ganz allein.",
       *[mv(i, p, delay=0.6 + 0.3 * n) for n, (i, p) in enumerate(V1R.items())]),
     S("Schneller Seitenwechsel", "Jetzt schnell. Zurück auf den Zehner, quer zum Achter, und der spielt den Linksaußen an. Drei schnelle Pässe, und der Ball ist auf der anderen Seite.",
       zu("b1", POS["n10"], delay=0.4), zu("b1", POS["n8"], after=True), zu("b1", POS["n11"], after=True)),
     S("Steil in die Zone: Punkt", "Kopf hoch. Der Neuner startet hinter die Kette, und der Linksaußen spielt ihn in der Zone an. Der Neuner schließt ab. Das gibt einen Punkt für Team Neon.",
       bl("n11", [62, 19.5], von=fu(POS["n8"]), dauer=1.3, delay=0.3), mv("n9", N9Z, delay=1.4), zu("b1", N9Z, delay=2.4),
       ps("b1", [75.1, 24.5], delay=5.0))], dims=DIMS),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Ein Pass durch die Linie zwischen die Ketten, dann direkt durch auf den Neuner.", "Zwischen die Linien, direkt",
    "Der Zehner läuft sich zwischen den Mittelfeldspielern und den Innenverteidigern von Rot frei. Der Achter spielt ihn genau dort an. Der Zehner hat vorher geschaut und spielt mit dem ersten Kontakt in den Lauf des Neuners hinter die Kette. Der Neuner startet erst mit dem Pass, so steht er nicht im Abseits.",
    sp(), [B("b1", *fu(POS["n8"]))] + ERSATZ,
    [S("Pass zwischen die Linien", "Der Zehner läuft sich zwischen die Linien frei. Der Achter schaut hoch und spielt ihn durch die Lücke an.",
       mv("n10", N10L, delay=0.4), bl("n8", [41.5, 29.3], after=True), zu("b1", N10L, after=True)),
     S("Direkt durch auf den Neuner: Punkt", "Der Zehner hat den Neuner schon gesehen. Ein Kontakt, und der Ball geht durch die Kette. Der Neuner startet mit dem Pass und schließt ab. Das gibt einen Punkt für Team Neon.",
       bl("n10", [63, 25.5], von=fu(POS["n8"]), dauer=1.3, delay=0.2), mv("n9", N9Z2, delay=1.4), zu("b1", N9Z2, delay=1.6),
       ps("b1", [75.1, 23], delay=4.4))], dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
