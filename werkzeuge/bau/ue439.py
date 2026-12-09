import json, math, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 46-P3 (U18+, Woche 11 Phase 3). 40 x 35 Yards = 37 x 32 m (gerundet 35 x 30 m): ein Feld in Strafraumbreite vor dem
# großen Tor, etwa doppelt so tief wie der Strafraum. Ausrichtung wie im PDF: Tor oben, gespielt wird nach oben.
# Kein halbes Feld quer (nur 32 m tief, nur Strafraumbreite), darum hochkant wie im Original: Feld x 24-76, y 6-51.
# Linien wie in der Skizze: Torraum, die Strafraumlinie über die ganze Feldbreite und der Strafraumbogen (als Linienstücke,
# die App kennt keine Bögen). Der Elfmeterpunkt der Skizze ist nicht gezeichnet.
# Ein Team (PDF pink, Video hellblau -> Team Neon), drei Dummys wie im PDF als shape "dummy", neutraler Torwart (PDF grün).
# NUMMERN NEU, damit sie zur Fußballsprache passen: Video 17 (Mittelfeldspieler) -> 8 (Achter), 47 (Flügel) -> 7
# (Rechtsaußen), 9 bleibt 9 (Neuner).
# Neuner und Achter stehen schräg hinter ihrem Dummy statt genau davor (im PDF direkt dahinter): So verdecken sie den Dummy
# in der 3D-Ansicht nicht, und die Pässe gehen frei vorbei. In der zweiten Steigerung steht der Achter wie im PDF links
# vom Dummy, sonst rechts (Video 0:10).
# Ein Trainer, unten an der Seitenlinie (im PDF rechts neben dem Feld, dort liegt hier die Maßlinie).
# Grundform nach PDF, Ton und Video (0:10-0:25): Achter -> Rechtsaußen -> direkt auf den Neuner -> raus in den Lauf des
# Rechtsaußen -> Neuner links um den Dummy in den Strafraum -> flache Flanke -> Abschluss. Der Achter rückt wie im Video nach.
# Fassung 1 = PDF Progression 1 (Doppelpass Achter/Flügel, Steckpass, Neuner geht rechts um den Dummy und schließt ab).
# Fassung 2 = PDF Progression 2 (Achter direkt auf den Neuner, raus auf den Flügel, Rückpass auf den Achter oder Flanke an
# den zweiten Pfosten). Gebaut ist der Rückpass wie im Video (0:33-0:40), die Flanke ist als Anspielstation (opt) gezeigt;
# der Torwart macht dazu einen Schritt in die Flanke (Zutat, damit man sieht, warum der Rückpass die bessere Wahl ist).
# Annahmen: Wartende in Dreiergruppen und Positionswechsel nach einigen Durchgängen (im Original nur drei Spieler, kein
# Wechsel genannt). Keine Wertung im Original: Ziel statt Punkte.
# Sichtkegel: Grundform und Fassung 1 ohne (Text, Ton und Video geprüft). Fassung 2: PDF „or look for the striker at the back
# post“; im Video nicht eingezeichnet, Richtung aus dem Sinn: Der Rechtsaußen schaut erst zum zweiten Pfosten, dann schwenkt
# derselbe Kegel in den Rückraum, wohin er danach passt.
# Zweikampf: keiner (kein Gegner, nur Dummys).
# Keine Dublette: UE-383 (Flügel und Spitze im 3 gegen 3) hat Gegenspieler und Minitore, UE-388 ist ein Passmuster ohne Tor.
FX0, FX1, FY0, FY1 = 24, 76, 6, 51
M = (FY1 - FY0) / 32   # Einheiten je Meter (Tiefe 32 m)
XM = 50
SR = round(FY0 + 16.5 * M, 1)   # Strafraumlinie
def bogen(n=6):
    # Strafraumbogen: Kreis um den Elfmeterpunkt (11 m, Radius 9,15 m), nur der Teil vor dem Strafraum
    w = math.acos(5.5 / 9.15)
    pts = [[round(XM + 9.15 * M * math.sin(-w + 2 * w * i / n), 1), round(FY0 + (11 + 9.15 * math.cos(-w + 2 * w * i / n)) * M, 1)] for i in range(n + 1)]
    return [line(*p, *q, dashed=False) for p, q in zip(pts, pts[1:])]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), rect(round(XM - 9.15 * M, 1), FY0, round(18.3 * M, 1), round(5.5 * M, 1)),
         line(FX0, SR, FX1, SR, dashed=False)] + bogen()
TORE = [{"x": XM, "y": FY0, "side": "top", "size": "gross"}]
DM, DF, DA = (49, 27), (69.5, 33), (58, 44.5)   # Dummys: Mitte (Neuner), Flügel, Achter
CONES = [C(*DM, shape="dummy"), C(*DF, shape="dummy"), C(*DA, shape="dummy")]
T = P("T", "c", 72.5, 55.3, "T")  # unten an der Seitenlinie
ERSATZ = [B("s1", 76, 55.8), B("s2", 78.5, 55.8)]
POS = {"k": (50, 8.5), "n9": (54, 32.5), "n7": (73.5, 37), "n8": (63, 49)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t" if i == "k" else "a", x, y, "TW" if i == "k" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = POS[i_or_x] if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kette(who, punkte, delay=None):
    return [mv(who, punkte[0], delay=delay)] + [mv(who, p, after=True) for p in punkte[1:]]
AUSSEN = (72.5, 17.5)                              # dort bekommt der Rechtsaußen den Ball in den Lauf
LINKS = [[44, 30], [42, 22], [45.5, 15]]       # Neuner links um den Dummy in den Strafraum
RECHTS = [[57, 27.5], [59, 22], [59.5, 17.5]]    # Neuner rechts um den Dummy in die Tiefe
RUECK = (60.5, 31.5)                               # Achter im Rückraum

u = {"title": "Zu dritt um die Dummys zum Tor", "code": "UE-439", "kind": "Übungsform",
 "focuses": ["Passspiel", "Torschuss", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 4, "players_max": 13,
 "field_size": "35 x 30 m",
 "description": "Achter, Rechtsaußen und Neuner kombinieren sich vor dem Strafraum durch und schließen aufs große Tor ab. Drei Dummys stehen für die Gegenspieler, um die sich die Angreifer lösen. In der Grundform geht es über den Flügel mit flacher Flanke auf den Neuner. Danach kommen ein Steckpass durch die Mitte und ein Rückpass in den Rückraum dazu.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 30 Metern vor dem großen Tor, so breit wie der Strafraum und etwa doppelt so tief. Drei Dummys stehen rund um die Strafraumgrenze, einer in der Mitte, einer rechts außen und einer weiter hinten.",
  "Verteilen: Der Neuner steht am mittleren Dummy, der Rechtsaußen neben dem äußeren, der Achter mit Ball hinter dem hinteren. Im Tor steht ein Torwart. Die übrigen Spieler warten in Dreiergruppen hinter dem Feld, der Trainer steht mit Bällen am Rand.",
  "Ablauf: Der Achter spielt raus auf den Rechtsaußen, der direkt rein auf den Neuner. Der Neuner legt außen in den Lauf, dreht um seinen Dummy ab und läuft in den Strafraum. Der Rechtsaußen flankt flach, der Neuner schließt ab.",
  "Wechsel: Punkte gibt es keine, jeder Angriff endet mit einem Abschluss. Danach startet die nächste Dreiergruppe. Nach einigen Durchgängen tauschen die drei die Positionen."],
 "organisation_show": ORG,
 "coaching_points": ["Flach und scharf passen, mit einem Kontakt weiter", "Den Pass in den Lauf dosieren, nicht in den Rücken", "Erst weg vom Dummy, dann mit Tempo in den Raum", "Den Abschluss kontrolliert ins Eck schieben"],
 "materials": ["1 großes Tor", "3 Dummys", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zu dritt um die Dummys zum Tor. Achter, Rechtsaußen und Neuner spielen sich vor dem Strafraum durch. Jeder hat einen Dummy als Gegenspieler vor sich, und am Ende wird immer aufs große Tor abgeschlossen.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n8"))] + ERSATZ,
  "dims": dims(FX0, FX1, FY0, FY1, "35 m", "30 m", rx=87),
  "steps": [
   S("Raus auf den Flügel", "Der Achter hat den Ball, vor ihm steht sein Dummy. Er spielt flach raus auf den Rechtsaußen.",
     ps("b1", fu("n7"), delay=3.4)),
   S("Direkt rein auf den Neuner, dann los", "Der Rechtsaußen spielt mit einem Kontakt rein auf den Neuner. Und sofort startet er außen an seinem Dummy vorbei Richtung Grundlinie.",
     ps("b1", fu("n9"), delay=0.6), mv("n7", [74, 28], delay=3.6)),
   S("Raus in den Lauf, ab um den Dummy", "Der Neuner legt gleich wieder raus, genau in den Lauf. Dann löst er sich im Bogen links um seinen Dummy und zieht in den Strafraum. Hinten rückt der Achter nach.",
     ps("b1", fu(*AUSSEN), delay=0.5), mv("n7", list(AUSSEN), delay=0.7), *kette("n9", LINKS, delay=3.4),
     mv("n8", list(RUECK), delay=8.0)),
   S("Flache Flanke und Abschluss", "Jetzt die Flanke, flach und scharf vors Tor. Der Neuner kommt im richtigen Moment und schiebt ein. Danach startet die nächste Dreiergruppe.",
     ps("b1", fu(45.5, 15), delay=1.0), ps("b1", [46.5, 5.4], after=True, delay=1.6))]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Doppelpass mit dem Flügel, dann der Steckpass auf den Neuner.", "Doppelpass und Steckpass",
    "Der Achter spielt raus auf den Flügel und läuft nach innen. Der Rechtsaußen legt ihm den Ball in den Lauf, und damit ist der Weg durch die Mitte offen. Der Neuner löst sich rechts an seinem Dummy vorbei und startet erst, wenn der Achter den Kopf oben hat. Zu früh gestartet heißt Abseits, zu spät heißt, der Pass ist weg.",
    sp(), [B("b1", *fu("n8"))] + ERSATZ,
    [S("Raus und gleich wieder rein", "Wieder geht der Ball raus auf den Rechtsaußen. Der Achter läuft nach seinem Pass nach innen, und der Ball kommt mit einem Kontakt zurück in seinen Lauf.",
       ps("b1", fu("n7"), delay=0.6), *kette("n8", [[56.5, 49.5], [53, 41]], delay=2.6), ps("b1", fu(53, 41), delay=5.6)),
     S("Neuner startet, Steckpass", "Vorn löst sich der Neuner. Diesmal geht er rechts an seinem Dummy vorbei und startet in die Tiefe. Der Achter steckt durch, genau in seinen Lauf.",
       *kette("n9", RECHTS, delay=1.0), ps("b1", fu(59.5, 17.5), delay=5.6)),
     S("Mitnehmen und einschieben", "Der Neuner nimmt den Ball mit dem ersten Kontakt mit. Mit dem zweiten schiebt er ihn am Torwart vorbei flach ins Eck.",
       dr("n9", "b1", [58, 13.5], delay=0.4), ps("b1", [54, 5.4], delay=3.6))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Der Rechtsaußen geht bis zur Grundlinie und hat zwei Möglichkeiten.", "Flanke oder Rückpass",
    "Der Achter spielt gleich steil auf den Neuner, und der schickt den Rechtsaußen außen durch. Jetzt laufen zwei Mann mit. Der Neuner geht an den zweiten Pfosten, der Achter kommt in den Rückraum. Der Rechtsaußen nimmt den Kopf hoch und spielt den an, der frei ist.",
    sp(n8=(53.5, 49)), [B("b1", *fu(53.5, 49))] + ERSATZ,
    [S("Steil auf den Neuner", "Diesmal spielt der Achter gleich steil auf den Neuner. Außen läuft der Rechtsaußen schon an seinem Dummy vorbei.",
       ps("b1", fu("n9"), delay=0.8), mv("n7", [74, 28], delay=3.4)),
     S("Raus in den Lauf, zwei rücken nach", "Der Neuner spielt mit einem Kontakt raus in den Lauf. Dann dreht er links um den Dummy ab und läuft an den zweiten Pfosten. Der Achter kommt hinterher bis an den Strafraum.",
       ps("b1", fu(*AUSSEN), delay=0.5), mv("n7", list(AUSSEN), delay=0.7), *kette("n9", [[44, 30], [41, 22], [43, 15.5]], delay=3.2),
       *kette("n8", [[54, 42], list(RUECK)], delay=7.6)),
     S("Kopf hoch: Pfosten oder Rückraum?", "Der Rechtsaußen nimmt den Kopf hoch. Am zweiten Pfosten wartet der Neuner, aber der Torwart geht schon in die Flanke. Im Rückraum ist der Achter frei. Also flach zurück.",
       bl("n7", list(RUECK), von=[53.5, 16.2], dauer=4.0, delay=1.0), opt("n7", [43, 15.5], delay=2.6), mv("k", [47.5, 12.5], delay=4.6),
       ps("b1", fu(*RUECK), delay=8.2)),
     S("Abschluss aus dem Rückraum", "Der Achter läuft in den Ball und schießt direkt, flach ins Eck. Bleibt der Torwart auf der Linie, kommt stattdessen die Flanke an den zweiten Pfosten.",
       ps("b1", [54, 5.4], delay=1.2))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
