import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 14-P10 (U18+, Woche 7 Phase 1). 30 x 25 Yards = 27 x 23 m (gerundet 25 x 25 m; im Ton und im Video 30 x 15 Yards,
# gebaut nach dem Text des PDF), in zwei Hälften geteilt. In jeder Hälfte zwei gegen zwei, dazu fünf Springer.
# Kein langes Feld (Verhältnis 1,2): hochkant, Team Neon baut nach oben auf. Das PDF/Video liegt quer, hier um 90 Grad
# gedreht (nicht gespiegelt): Start unten, Abschluss oben. In der Breite gestreckt (3D-Abstand), Feld x 24-76, y 6-49.
# PDF weiß (Aufbau) -> Team Neon, PDF blau -> Team Rot, Rolle plus zehn: 19, 20 in der hinteren, 17, 21 in der vorderen Hälfte (im PDF 9, 10, 7, 11).
# Nummern von Team Neon der Sprache angepasst: Innenverteidiger 4 und 5 (im PDF 6 und 5), Sechser 6 und Achter 8
# (im PDF 4 und 8). Die fünf Springer neutral mit „F“. Ein Trainer statt zwei.
# Grundform nach PDF-Pfeilen und Video 0:11-0:28: Springer hinten, beide Innenverteidiger, Springer außen, Sechser,
# Springer vorn, Ablage, Achter trifft direkt. Regeln aus den Einblendungen: beide Spieler einer Hälfte müssen an den Ball,
# Springer nicht zu Springer, Abschluss mit höchstens zwei Kontakten oder direkt nach Ablage.
# Fassungen: Progression 1 (Springer außen tauscht mit einem Feldspieler, Abschluss nur direkt, Video 0:28-0:33) und
# Progression 2 (Springer aus der Mitte lässt sich fallen, ein Verteidiger rückt nach, Überzahl nutzen, Video 0:33-0:56).
# Progression 3 (alle vier Roten pressen frei, Mittellinie als Abseitslinie) und die Umbauten (Dreierkette, weniger
# Spieler) stehen nur im Text. Wechsel der Springer nach einigen Minuten ist eine Annahme.
# Sichtkegel: Text „Encourage scanning and awareness“; im Video nicht eingezeichnet, Richtung aus dem Sinn. Grundform und
# zweite Steigerung: Der Sechser schaut zum Passgeber, nimmt an und dreht auf (Kegel-Schwenk, Drehpfeil, Vorbild ue300.py).
# Erste Steigerung: Der Innenverteidiger schaut vor dem Pass in den frei gewordenen Passweg.
# Zweikampf: keiner (kein Ballgewinn gezeigt).
# Keine Dublette: UE-408 (Rauten-Rondo über zwei Hälften), UE-403 und UE-118 haben anderen Aufbau und andere Regeln.
FX0, FX1, FY0, FY1, MY = 24, 76, 6, 49, 27.5
T = P("T", "c", 10, 47, "T")
ERSATZ = [B("s1", 13.6, 50.5), B("s2", 10, 50.5)]
POS = {"n4": (33, 43), "n5": (67, 43), "n6": (33, 20), "n8": (67, 20),
       "r19": (41.5, 34), "r20": (58.5, 34), "r17": (41.5, 12.5), "r21": (58.5, 12.5),
       "f1": (50, 51.5), "f2": (50, 3.5), "f3": (19.5, MY), "f4": (80.5, MY), "f5": (50, MY)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, {"n": "a", "r": "b", "f": "t"}[i[0]], x, y, "F" if i[0] == "f" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None, **k):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = (k.get(i_or_x) or POS[i_or_x]) if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kette(who, punkte, delay=None):
    return [mv(who, list(punkte[0]), delay=delay)] + [mv(who, list(p), after=True) for p in punkte[1:]]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(FX0, MY, FX1, MY)]
TORE = [{"x": 36, "y": FY0, "side": "top"}, {"x": 64, "y": FY0, "side": "top"},
        {"x": 36, "y": FY1, "side": "bottom"}, {"x": 64, "y": FY1, "side": "bottom"}]
# Keine Hütchen an der Mittellinie: Dort stehen die Springer, ihre Pässe liefen sonst über die Hütchen
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0)
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "25 m", rx=89)
MT_R = [64.6, 5.4]  # Abschluss ins rechte Minitor oben

u = {"title": "Aufbau über zwei Hälften", "code": "UE-430", "kind": "Spielform",
 "focuses": ["Passspiel", "Zusammenspiel", "Ballannahme"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 10, "players_max": 13,
 "field_size": "25 x 25 m",
 "description": "Ein enges Feld mit zwei Hälften, in jeder Hälfte spielen zwei gegen zwei. Fünf Springer mit einem Kontakt helfen dem Team am Ball: je einer an beiden Grundlinien, zwei an den Seiten und einer in der Mitte. Der Ball muss durch beide Hälften, und in jeder Hälfte müssen beide Spieler am Ball gewesen sein. Am Ende steht der Abschluss auf eines von zwei Minitoren.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 25 Metern, durch eine Mittellinie in zwei Hälften geteilt. An jeder Grundlinie stehen zwei Minitore.",
  "Verteilen: In jeder Hälfte stehen zwei Spieler von Team Neon und zwei von Team Rot, sie bleiben in ihrer Hälfte. Fünf Springer verteilen sich: je einer an beiden Grundlinien zwischen den Minitoren, je einer außen an der Mittellinie und einer in der Mitte. Der Trainer steht mit Bällen am Rand.",
  "Ablauf: Der Springer an der eigenen Grundlinie eröffnet. In jeder Hälfte müssen beide Spieler den Ball berühren, erst dann darf er weiter. Die Springer haben einen Kontakt und spielen nie zu einem anderen Springer. Abgeschlossen wird mit höchstens zwei Kontakten oder direkt nach einer Ablage. Erobert das andere Team den Ball, baut es in die Gegenrichtung auf.",
  "Wertung und Wechsel: Ein Treffer in ein Minitor gibt einen Punkt. Nach einem Treffer startet das andere Team bei seinem Springer. Nach einigen Minuten tauschen die Springer mit einem der beiden Teams."],
 "organisation_show": ORG,
 "coaching_points": ["Nach vorn spielen oder Geduld haben: Was ist offen?", "Pässe scharf, flach und genau in den Fuß", "Freilaufen und Passwege für den Mitspieler öffnen", "Vor dem Ball schauen: Wo geht ein Raum auf?"],
 "materials": ["4 Minitore", "4 Hütchen", "Flache Markierungen für die Mittellinie", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Aufbau über zwei Hälften. In jeder Hälfte spielen zwei gegen zwei, dazu kommen fünf Springer mit einem Kontakt. Team Neon baut von hinten auf, spielt sich durch beide Hälften und schließt auf die Minitore ab.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("f1"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Der Springer eröffnet", "Der Springer hinten eröffnet flach auf den rechten Innenverteidiger. Der rote Zehner läuft an. Quer rüber zum zweiten Innenverteidiger. Jetzt waren beide am Ball, und erst dann darf er raus aus der Hälfte.",
     ps("b1", fu("n5"), delay=1.6), mv("r20", [60.5, 39.5], delay=4.2), ps("b1", fu("n4"), delay=6.0), mv("r19", [41, 38.5], delay=6.6)),
   S("Über den Springer in die nächste Hälfte", "Der Innenverteidiger spielt raus auf den Springer an der Seite. Der Sechser schaut zum Ball und steht offen. Ein Kontakt, und der Springer leitet direkt weiter zu ihm.",
     ps("b1", fu("f3"), delay=3.4), bl("n6", fu("f3"), delay=4.0, dauer=2.6), ps("b1", fu("n6"), after=True), mv("r17", [41.5, 19.5], delay=7.0)),
   S("Aufdrehen und steil nach vorn", "Mit dem ersten Kontakt dreht der Sechser auf, der Blick geht nach vorn. Steil auf den Springer an der Grundlinie, und der Achter startet durch.",
     bl("n6", fu("f2"), von=fu("f3"), dauer=1.3), drehen("n6", fu("f2"), delay=0.4), ps("b1", fu("f2"), after=True, delay=2.8),
     mv("r21", [55, 16.5], delay=1.6), mv("n8", [67, 15], delay=6.0)),
   S("Ablage, Direktabschluss: Punkt", "Der Springer legt mit einem Kontakt ab, und der Achter schiebt direkt ins Minitor. In beiden Hälften waren beide am Ball, also zählt der Treffer. Das gibt einen Punkt für Team Neon.",
     ps("b1", fu(67, 15), delay=1.6), ps("b1", MT_R, delay=2.9))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Ein Springer an der Seite und ein Spieler aus dem Feld dürfen die Plätze tauschen.", "Außen und innen tauschen",
    "Die Springer an der Seite dürfen jetzt mit einem Spieler aus dem Feld tauschen: Der Spieler zieht raus an die Linie, der Springer kommt dafür ins Feld. So gehen neue Passwege auf, wenn der Moment stimmt. Wer außen steht, hat einen Kontakt. Abgeschlossen wird nur noch direkt.",
    sp(), [B("b1", *fu("f1"))] + ERSATZ,
    [S("Innenverteidiger raus, Springer rein", "Der Springer hinten eröffnet auf den rechten Innenverteidiger. Im selben Moment tauschen links zwei die Plätze: Der Innenverteidiger zieht raus an die Linie, der Springer kommt dafür ins Feld. Der rote Neuner geht mit nach außen.",
       ps("b1", fu("n5"), delay=1.0), mv("r20", [60, 38], delay=3.4), *kette("n4", [[21, 41], [17.5, 27.5]], delay=6.4),
       mv("f3", [35, 37], delay=8.8), mv("r19", [26.5, 31.5], delay=12.2)),
     S("Kopf hoch: Der Passweg ist frei", "Der Innenverteidiger hebt den Kopf: Der Weg zum Springer ist frei. Flacher Pass in den Fuß, und der Springer leitet mit einem Kontakt weiter auf den Sechser.",
       bl("n5", fu(35, 37), delay=0.6, dauer=3.0), ps("b1", fu(35, 37), after=True), ps("b1", fu("n6"), delay=5.8), mv("r17", [41.5, 16.5], delay=6.4)),
     S("Quer, Direktabschluss: Punkt", "Der Sechser legt quer auf den Achter, und der schließt mit dem ersten Kontakt ab. In dieser Stufe zählt nur der direkte Abschluss. Das gibt einen Punkt für Team Neon.",
       ps("b1", fu("n8"), delay=0.8), mv("r21", [60, 16], delay=1.0), ps("b1", MT_R, delay=2.6))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Der Springer in der Mitte darf sich zum Ball fallen lassen.", "Der Springer kommt entgegen",
    "Der Springer in der Mitte darf sich jetzt in die Hälfte fallen lassen, in der der Ball ist, und hilft dort als Anspielstation. Dafür darf ein Verteidiger aus der anderen Hälfte nachrücken und ihn anlaufen. Team Neon nutzt die Überzahl vorn schnell aus, bevor der Verteidiger wieder zurück ist. Als letzte Stufe pressen alle vier Roten frei, und die Mittellinie gilt als Abseitslinie.",
    sp(), [B("b1", *fu("n5"))] + ERSATZ,
    [S("Der Springer lässt sich fallen", "Der Ball läuft quer zum linken Innenverteidiger, der rote Neuner läuft im Bogen an. Jetzt lässt sich der Springer aus der Mitte fallen. Sofort rückt ein Roter aus der vorderen Hälfte nach.",
       ps("b1", fu("n4"), delay=0.6), *kette("r19", [[44, 39], [41, 43.5]], delay=2.6), mv("f5", [50, 33.5], delay=5.4), mv("r17", [55, 27.5], delay=8.4)),
     S("Pass auf den Springer, direkt weiter", "Der Innenverteidiger spielt flach auf den Springer. Der Sechser vorn ist jetzt frei und schaut zum Ball. Ein Kontakt, und der Springer lässt klatschen.",
       ps("b1", fu(50, 33.5), delay=2.6), bl("n6", fu(50, 33.5), delay=3.4, dauer=2.4), ps("b1", fu("n6"), after=True)),
     S("Aufdrehen: zwei gegen eins", "Der Sechser dreht auf, der Blick geht nach vorn. Vor ihm ist nur noch ein Roter, das ist zwei gegen eins. Er dribbelt an, bis der Rote rausrückt.",
       bl("n6", fu(42, 13.5), von=fu(50, 33.5), dauer=1.3), drehen("n6", fu(42, 13.5), delay=0.4), dr("n6", "b1", [42, 13.5], after=True, delay=4.6),
       mv("r17", [47, 22], delay=3.0), mv("n8", [65, 13.5], delay=5.0), mv("r21", [48.5, 9.5], delay=7.0)),
     S("Querpass, Abschluss: Punkt", "Der Rote muss raus, also quer auf den Achter. Der schiebt direkt ein, bevor der zweite Rote zurück ist. Das gibt einen Punkt für Team Neon.",
       ps("b1", fu(65, 13.5), delay=1.4), ps("b1", MT_R, delay=2.9))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
