import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 28-P11 (U18+, Woche 31 Phase 1). Acht gegen acht mit Torhütern auf 60 x 40 Yards = 55 x 37 m (gerundet 35 x 55 m),
# zwei große Tore mit Strafraum.
# LANGES FELD QUER (Verhältnis 1,5; Vorbild ue432.py): PDF im Uhrzeigersinn gedreht (nicht gespiegelt, PDF unten = links,
# PDF links = oben). Feld x 9-89, y 4-51, große Tore links und rechts, Strafräume wie im PDF als Rechtecke.
# PDF blau (Aufbau im 3-4-3) -> Team Neon, baut links über den Torwart auf. Nummern passend zur Sprache: Dreierkette 5 (oben),
# 4 (Mitte, im PDF die 4), 3 (unten, im PDF die 6), Doppelsechs 6 (oben, im PDF die 11) und 8, vorn 10 (oben, im PDF die 9;
# er ist der „Zehner“ aus Lösung 3) und 9 (im PDF die 7). PDF pink -> Team Rot, plus zehn nach Rolle: Neuner 19, Flügel 17
# und 21, Mittelfeld 16 und 18, Innenverteidiger 14 und 15. Beide Torhüter neutral (k1, k2), sonst doppeltes Label.
# Figuren auf einem Spaltenraster im Abstand von etwa 8,5 (3D-Abstand bei normal großen Figuren). Ein Trainer statt zwei,
# unten an der Seitenlinie neben dem Strafraum von Neon; er bringt die Bälle zum Torwart.
# Ablauf nach PDF-Skizze und Video (0:08-0:25): Torwart -> Achter (kommt kurz) -> quer zum Sechser -> aufdrehen -> steil.
# Wertung ergänzt: jeder Treffer ein Punkt für das Team, das trifft (das Original nennt nur „score“ und das Umschalten).
# Fassungen: Key Coaching Point 1 (Lösung 1: der rote Flügel presst den Torwart, Ablage über den Achter auf den freien
# äußeren Innenverteidiger) und Key Coaching Point 2 (Lösung 2: Mann gegen Mann, der Torwart lockt den roten Neuner, Ablage
# über den Sechser auf den mittleren Innenverteidiger, der ins Loch rückt). Lösung 3 (Zehner legt für den Sechser ab) steht
# nur im Coaching-Punkt (nur zwei Fassungen erlaubt).
# Sichtkegel: Original „Recognise scenario taking place“. Nach der Kegel-Regel: Annehmen und Aufdrehen beim Sechser in der
# Grundform, in Fassung 1 der Torwart vor dem Pass zum Achter, in Fassung 2 der mittlere Innenverteidiger vor dem Pass nach außen.
# Kein Zweikampf ausgespielt. Keine Dublette: UE-429, UE-430, UE-442, UE-464 sind andere Formen.
FX0, FX1, FY0, FY1 = 9, 89, 4, 51
MX, MY = 49, 27.5
T = P("T", "c", 21.5, 55.3, "T")
ERSATZ = [B("s1", 25, 55.8), B("s2", 27.5, 55.8)]
POS = {"k1": (13, 31), "n4": (21.5, 20), "n5": (30, 7), "n3": (30, 47.5), "r19": (31, 27.5),
       "r17": (39, 9.5), "r21": (38.5, 45), "n6": (47.5, 19), "n8": (47.5, 36.5),
       "r16": (56, 20.5), "r18": (56, 36.5), "n10": (64.5, 13), "n9": (64.5, 41),
       "r14": (73, 20), "r15": (73, 36), "k2": (85.5, 27.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None, **k):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = (k.get(i_or_x) or POS[i_or_x]) if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1, dashed=False),
         rect(FX0, 15.3, 14, 24.4), rect(FX1 - 14, 15.3, 14, 24.4)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "55 m", "35 m")[:1]   # nur die Länge, rechts steht ein Tor
A8 = (39.5, 36)        # dorthin kommt der Achter kurz
N9 = (69, 44)          # dort bekommt der Neuner den Ball in den Lauf
def kurz(von, nach, l=20):
    # Blickkegel höchstens l Einheiten lang, in Richtung nach
    dx, dy = nach[0] - von[0], nach[1] - von[1]; f = l / (dx * dx + dy * dy) ** 0.5
    return [round(von[0] + dx * f, 1), round(von[1] + dy * f, 1)]
# Fassung 1: der rote Flügel presst den Torwart, der äußere Innenverteidiger ist frei
V1 = dict(k1=(13, 33))
A8b = (38, 35)
N3b = (44, 48.5)
# Fassung 2: Mann gegen Mann
V2 = dict(k1=(13, 33), n6=(39, 24.5), r16=(47.5, 25), r19=(30, 30.5), n8=(49, 41.5), r18=(57.5, 41), r17=(38.5, 8),
          r21=(38.5, 44.5), n9=(66, 41), r15=(74.5, 36))
S6 = (32, 31)          # dorthin lässt sich der Sechser fallen
IV = (36, 20)          # dorthin rückt der mittlere Innenverteidiger
N5 = (44.5, 5.5)       # dorthin schiebt der äußere Innenverteidiger hoch

u = {"title": "Torwart lockt, Ablage befreit", "code": "UE-470", "kind": "Spielform",
 "focuses": ["Passspiel", "Zusammenspiel", "Ballannahme"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 16, "players_max": 16,
 "field_size": "35 x 55 m",
 "description": "Acht gegen acht mit Torhütern auf zwei große Tore. Team Neon baut im Drei-vier-drei von hinten auf und nimmt den Torwart als zusätzlichen Mann dazu. Team Rot presst hoch, mal mit dem Flügel auf den Torwart, mal Mann gegen Mann. Neon erkennt, wie Rot presst, spielt sich mit Ablagen frei und schließt ab, und erobert Rot den Ball, kontert es sofort.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 55 Metern mit zwei großen Toren, Strafräumen und Mittellinie.",
  "Verteilen: Zwei Teams mit je sieben Feldspielern und Torwart. Team Neon mit Dreierkette, Sechser und Achter und vorn Zehner und Neuner. Team Rot mit zwei Innenverteidigern, zwei Mittelfeldspielern, zwei Flügeln und einem Neuner. Der Trainer steht mit Bällen an der Seitenlinie neben dem Strafraum von Neon.",
  "Ablauf: Jeder Angriff beginnt beim Torwart von Neon. Rot presst sofort, Neon spielt sich mit Torwart, Dreierkette und den beiden Sechsern aus dem Pressing und greift das Tor von Rot an. Erobert Rot den Ball, schaltet es sofort um und schließt ab.",
  "Wertung: Jeder Treffer gibt einen Punkt für das Team, das trifft. Danach bringt der Trainer den nächsten Ball zum Torwart von Neon."],
 "organisation_show": ORG,
 "coaching_points": ["Erst schauen, wie Rot presst", "Wer kurz kommt, legt direkt ab", "Der Torwart spielt mit, ganz ruhig", "Alles zu? Über den Zehner, Sechser läuft ein"],
 "materials": ["2 große Tore", "Hütchen für Feld und Strafräume", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Torwart lockt, Ablage befreit. Acht gegen acht auf zwei große Tore. Neon baut im Drei-vier-drei von hinten auf, der Torwart spielt mit. Rot presst hoch, und Neon muss erkennen, wo der freie Mann ist.",
 "board": {"lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", 22.1, 55.9)] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Trainer spielt ein, Rot presst hoch", "Der Trainer spielt den Torwart an. Sofort presst Rot. Der rote Neuner läuft auf den mittleren Innenverteidiger, die Flügel schieben auf die äußeren.",
     ps("b1", fu("k1"), delay=0.4), mv("r19", [26, 22.5], delay=2.6), mv("r17", [35, 9], delay=5.0), mv("r21", [35, 45.5], delay=5.0)),
   S("Der Achter kommt kurz", "Der Achter kommt dem Torwart ein paar Meter entgegen. Sein Gegenspieler läuft mit. Der Torwart spielt ihn flach an.",
     mv("n8", list(A8), delay=0.4), mv("r18", [48.5, 37.5], delay=1.6), ps("b1", fu(*A8), delay=4.2)),
   S("Quer zum Sechser", "Der Achter hat den Roten im Rücken. Also direkt quer zum Sechser, der steht offen und schaut zum Ball.",
     bl("n6", fu(*A8), delay=0.4), ps("b1", fu("n6"), delay=2.6)),
   S("Aufdrehen und steil auf den Neuner", "Mit der Annahme dreht der Sechser auf. Vorn startet der Neuner, und der Ball kommt steil in seinen Lauf.",
     bl("n6", kurz(POS["n6"], fu(*N9)), von=fu(*A8), dauer=1.3), drehen("n6", fu(*N9), gegen=True, delay=0.4), mv("n9", list(N9), delay=0.6),
     ps("b1", fu(*N9), after=True)),
   S("Abschluss: Punkt", "Der Neuner zieht zum Tor und schließt flach ab. Das gibt einen Punkt für Team Neon. Danach bringt der Trainer den nächsten Ball zum Torwart.",
     dr("n9", "b1", [78, 39], delay=0.3), mv("k2", [86, 30.5], delay=1.6), ps("b1", [89.6, 32], after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Läuft der rote Flügel den Torwart an, ist außen einer frei.", "Flügel presst den Torwart",
    "Verlässt der rote Flügel seinen Mann und läuft den Torwart an, ist der äußere Innenverteidiger frei. Der Torwart spielt nicht direkt zu ihm, der Flügel steht im Weg. Er spielt den Achter an, der kurz kommt und direkt nach außen ablegt. Der Freie dribbelt an und spielt nach vorn.",
    sp(**V1), [B("b1", *fu("n4"))] + ERSATZ,
    [S("Zum Torwart, der Flügel läuft an", "Der mittlere Innenverteidiger spielt zurück zum Torwart. Jetzt verlässt der rote Flügel seinen Mann und läuft den Torwart an.",
       ps("b1", fu("k1", **V1), delay=0.4), mv("r21", [19, 40.5], delay=3.6)),
     S("Torwart sieht es, Achter kommt kurz", "Der Torwart sieht ihn kommen. Außen ist jetzt einer frei, aber der Weg ist zu. Also kommt der Achter kurz, und der Torwart spielt ihn an.",
       mv("n8", list(A8b), delay=2.0), bl("k1", fu(*A8b), delay=3.0), ps("b1", fu(*A8b), after=True)),
     S("Ablage nach außen, raus aus dem Druck", "Der Achter legt direkt ab, raus auf den äußeren Innenverteidiger. Der ist frei, dribbelt an, und Neon ist aus dem Pressing raus.",
       ps("b1", fu("n3"), delay=0.4), dr("n3", "b1", list(N3b), delay=3.6))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Presst Rot Mann gegen Mann, lockt der Torwart den roten Neuner heraus.", "Rot presst Mann gegen Mann",
    "Rot geht Mann gegen Mann, jeder hat einen Gegenspieler. Dann lockt der Torwart mit dem Ball den roten Neuner heraus, und der mittlere Innenverteidiger wird frei. Der Sechser lässt sich fallen und legt direkt auf ihn ab. Der Innenverteidiger rückt in das Loch, das der Sechser gelassen hat, zieht den nächsten Roten auf sich und spielt den Freien an.",
    sp(**V2), [B("b1", *fu("n4"))] + ERSATZ,
    [S("Zum Torwart, der Neuner folgt", "Jeder Rote hat seinen Mann. Also spielt der mittlere Innenverteidiger zum Torwart. Der rote Neuner läuft hinterher und presst den Torwart.",
       ps("b1", fu("k1", **V2), delay=2.6), mv("r19", [17.5, 26], delay=5.0)),
     S("Sechser fällt, Innenverteidiger rückt", "Der Sechser lässt sich fallen, sein Gegenspieler geht mit. Der Torwart spielt ihn an, und er legt direkt ab. Der Innenverteidiger rückt in das Loch und kriegt den Ball in den Lauf.",
       mv("n6", list(S6), delay=0.4), mv("r16", [40, 30], delay=1.2), ps("b1", fu(*S6), delay=3.4), mv("n4", list(IV), delay=4.6),
       ps("b1", fu(*IV), delay=6.6)),
     S("Der Flügel kommt, außen ist frei", "Jetzt muss der rote Flügel einrücken und ihn stellen. Der Innenverteidiger hebt den Kopf. Außen ist sein Nebenmann frei und schon hochgeschoben, und genau da geht der Ball hin.",
       mv("r17", [41.5, 22], delay=0.6), mv("n5", list(N5), delay=1.0), bl("n4", fu(*N5), delay=3.4), ps("b1", fu(*N5), after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
