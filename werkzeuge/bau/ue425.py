import json, math, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# PS-10 (U18+, Woche 5 Pre-Season). Kreis mit 40 Yards = 36,6 m Durchmesser (gerundet 35 m), in der Mitte ein Spielfeld
# mit zwei Minitoren (im Original ohne Maß, im PDF etwa 22 Yards = 20 m). Drei Teams zu fünft: zwei spielen fünf gegen fünf,
# das dritte läuft außen auf dem Kreis einen Zirkel. Wer einen Treffer kassiert, tauscht mit dem Team außen.
# Ausrichtung wie im PDF: Minitore oben und unten, Zirkel gegen den Uhrzeigersinn (Start unten, Hürden unten rechts,
# Stangen rechts oben, Dummy oben, Gehzone links). Kreis r 27 um (50, 30).
# Farben: Video rot (im PDF pink) -> Team Neon (Nummern 4, 7, 8, 9, 10 wie im Video), Video gold (PDF navy) -> Team Rot,
# neu nummeriert 2, 3, 5, 6, 11 (Nummern doppelt), Video blau -> „das dritte Team“, neutrale Figuren 12-16.
# ABWEICHUNGEN: Das Spielfeld ist auf der Tafel etwas größer als im PDF (34 x 35 Einheiten statt etwa 30) und die zehn
# Feldspieler stehen in vier Spalten, sonst halten sie keinen 3D-Abstand. Team Neon greift nach oben an (im Video trifft
# Rot nach unten); die Kombination vor dem Treffer ist darum eine eigene (steil, Ablage, direkt). Die fünf Spieler außen
# stehen so, dass oben keiner vor dem Tor steht (im PDF einer oben rechts): Start, nach den Hürden, vor den Stangen,
# in der Gehzone, vor dem Tempolauf. Die zwei Hütchen am Dummy liegen wie im PDF auf dem Kreis, die vier Hütchen links
# bilden zwei Gassen. Trainer links außerhalb des Kreises (im PDF im Kreis; dort verdeckt er in 3D die Spieler links).
# Annahmen: Der Seitwärtslauf am Dummy geht von Hütchen zu Hütchen (im Original nur „side shuffles through mannequin“).
# Nach dem Wechsel steigt jeder dort in den Zirkel ein, wo er aus dem Feld kommt (wie im Video 0:27-0:30).
# Fassungen: PDF Key Coaching Point 1 (schnell kombinieren, Platz schaffen; Wechsel nach einem oder zwei Treffern) und
# Key Coaching Point 2 (als Block verteidigen, Passwege zustellen, abfangen).
# Kein Sichtkegel im Original (Text, Ton und Video geprüft). Kein Zweikampf: abgefangener Pass bleibt mv() + ps().
# Keine Dublette: UE-129 (Kreis, aber Rundenlauf ins 4 gegen 4) und UE-330 (Zirkel neben 8 gegen 8) laufen anders ab.
MX, MY, RK = 50, 30, 27
def kr(a, r=RK): return [round(MX + r * math.cos(math.radians(a)), 1), round(MY - r * math.sin(math.radians(a)), 1)]
def bogen(who, a0, a1, delay=None, teil=24):
    # Lauf auf dem Kreis von Winkel a0 nach a1 (gegen den Uhrzeigersinn = a wächst), in Stücken mit Krümmung
    n = max(1, math.ceil(abs(a1 - a0) / teil)); d = (a1 - a0) / n
    b = round(2 * RK * (1 - math.cos(math.radians(d / 2))), 2) * (1 if d > 0 else -1)
    return [mv(who, kr(a0 + d * (i + 1)), bend=b, delay=delay if i == 0 else None, after=i > 0) for i in range(n)]
def kette(who, punkte, delay=None):
    return [mv(who, punkte[0], delay=delay)] + [mv(who, p, after=True) for p in punkte[1:]]
FX0, FX1, FY0, FY1 = 33, 67, 12.5, 47.5
T = P("T", "c", 10.5, 30, "T")  # links außerhalb des Kreises
ERSATZ = [B("s1", 14, 30.5), B("s2", 16.5, 30.5)]
A_START, A_HUERDEN, A_STANGEN, A_HUT = -92, (-78, -68, -58, -48), (18, 28, 38, 48), (78, 102)
AUSSEN = {"t12": A_START, "t13": -28, "t14": 8, "t15": 152, "t16": 207}
POS = {"n4": (35.5, 46), "n7": (35.5, 30.5), "n8": (64, 46), "n9": (44, 18.5), "n10": (52.5, 33),
       "r2": (35.5, 15), "r3": (64, 15), "r5": (64, 30.5), "r6": (44, 36.5), "r11": (52.5, 17.5)}
POS.update({i: tuple(kr(a)) for i, a in AUSSEN.items()})
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, {"n": "a", "r": "b", "t": "t"}[i[0]], x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None):
    x, y = POS[i_or_x] if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [{"type": "circle", "x": MX, "y": MY, "r": RK}, rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
TORE = [{"x": 50, "y": FY0, "side": "top"}, {"x": 50, "y": FY1, "side": "bottom"}]
GASSE = [kr(170, 24.2), kr(170, 29.8), kr(190, 24.2), kr(190, 29.8)]
CONES = [C(*kr(a), shape="huerde") for a in A_HUERDEN] + [C(*kr(a), shape="stange") for a in A_STANGEN] \
    + [C(*kr(a)) for a in A_HUT] + [C(50, 7.3, shape="dummy")] + [C(*p) for p in GASSE]
DIMS = [{"x1": 86, "y1": 3, "x2": 86, "y2": 57, "text": "35 m"}]
# Slalom: außen an der ersten Stange vorbei, innen an der zweiten, außen, innen, dann zurück auf den Kreis
SLALOM = [kr(18, 29.6), kr(28, 24.4), kr(38, 29.6), kr(48, 24.4), kr(55)]

u = {"title": "Fünf gegen fünf mit Außenzirkel", "code": "UE-425", "kind": "Spielform",
 "focuses": ["Kondition", "Zusammenspiel", "Koordination"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "tags": ["Vorbereitung"], "duration_minutes": 15, "players_min": 15, "players_max": 18,
 "field_size": "Kreis, 35 m Durchmesser",
 "description": "Drei Teams zu je fünf Spielern in einem großen Kreis. Zwei spielen in der Mitte fünf gegen fünf auf zwei Minitore, ein Treffer zählt nur mit dem ersten Kontakt. Das dritte Team läuft außen auf dem Kreis einen Zirkel mit Hürden, Stangen, Dummy, Gehpause und Tempolauf. Wer einen Treffer kassiert, tauscht sofort mit dem Team außen.",
 "organisation": ["Aufbauen: Ein Kreis mit 35 Metern Durchmesser, in der Mitte ein Spielfeld von etwa 20 mal 20 Metern mit zwei Minitoren. Auf dem Kreis stehen vier Minihürden, vier Stangen, ein Dummy zwischen zwei Hütchen und vier Hütchen für die Gehpause.",
  "Verteilen: Drei Teams mit je fünf Spielern. Team Neon und Team Rot spielen im Feld, das dritte Team verteilt sich außen auf dem Kreis. Der Trainer steht mit Bällen am Rand.",
  "Ablauf: Im Feld läuft fünf gegen fünf, treffen darf man nur direkt. Außen geht es gegen den Uhrzeigersinn. Beidbeinig über die Hürden, Sprint, mit schnellen Schritten durch die Stangen, Sprint, seitlich am Dummy vorbei, gehen und im zügigen Tempo zurück zum Start.",
  "Wechsel: Jeder Treffer gibt einen Punkt. Das Team, das ihn kassiert, tauscht sofort mit dem Team außen. Fällt länger kein Treffer, wechselt der Trainer ein Team aus. Gespielt wird über eine feste Zeit."],
 "organisation_show": ORG,
 "coaching_points": ["Breit stehen und den Ball schnell laufen lassen", "Vor dem Minitor direkt abschließen", "Eng verteidigen und Passwege zustellen", "Außen sauber arbeiten und Abstand halten"],
 "materials": ["2 Minitore", "4 Minihürden", "4 Stangen", "1 Dummy", "6 Hütchen", "Viele Bälle", "Leibchen in drei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Fünf gegen fünf mit Außenzirkel. Drei Teams, zwei spielen in der Mitte auf Minitore, das dritte arbeitet außen auf dem Kreis. Wer einen Treffer kassiert, muss raus und tauscht mit dem Team außen.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n4"))] + ERSATZ,
  "steps": [
   S("Fünf gegen fünf, Treffer nur direkt", "In der Mitte spielen Team Neon und Team Rot, fünf gegen fünf auf zwei Minitore. Neon lässt den Ball hinten laufen und spielt dann rein in die Mitte. Ein Treffer zählt nur mit dem ersten Kontakt.",
     ps("b1", fu("n8"), delay=4.6), mv("r6", [47.5, 38.5], delay=5.0), mv("r5", [62, 34.5], delay=5.2),
     ps("b1", fu("n10"), delay=7.4), mv("r6", [48, 35.5], delay=7.9), mv("r11", [52.5, 21], delay=8.0)),
   S("Außen: Hürden, Sprint, Stangen", "Außen arbeitet das dritte Team, immer gegen den Uhrzeigersinn. Vom Start geht's beidbeinig über die vier Hürden. Dahinter wird gesprintet, und dann mit schnellen Schritten im Slalom durch die Stangen.",
     *bogen("t12", A_START, -40, delay=3.6), *kette("t14", SLALOM, delay=7.2), *bogen("t13", -28, 8, delay=7.6)),
   S("Seitlich am Dummy, dann Gehpause", "Nach den Stangen kommt der nächste Sprint, bis zum Hütchen. Von da geht's seitlich am Dummy vorbei zum zweiten Hütchen. Dahinter wird gegangen, das ist die Pause. Und das letzte Stück bis zum Start läuft jeder zügig, aber nicht im Sprint.",
     *bogen("t14", 55, 78, delay=0.4), mv("t14", kr(102), after=True), *bogen("t15", 152, 180, delay=8.6), *bogen("t16", 207, 268, delay=11.6)),
   S("Steil, Ablage, direkt rein: Punkt", "Zurück ins Feld. Der Zehner spielt steil auf den Neuner, und zwei Rote gehen drauf. Der Neuner legt quer ab. Der Zehner ist durchgelaufen und schiebt direkt ein. Das gibt einen Punkt für Team Neon.",
     mv("r6", [44, 36.5], delay=0.3), ps("b1", fu("n9"), delay=1.6), mv("n10", [57, 22], delay=2.2), mv("r11", [47, 16], delay=2.6), mv("r2", [39.5, 16.5], delay=2.6),
     ps("b1", fu(57, 22), delay=5.2), ps("b1", [51.5, 11.4], delay=7.6)),
   S("Rot raus in den Zirkel, Dritte rein", "Der Punkt geht an Neon, also muss Team Rot raus in den Zirkel. Jeder steigt da ein, wo er aus dem Feld kommt. Das dritte Team kommt sofort rein. Der Trainer spielt den neuen Ball zu Neon, und weiter geht's.",
     mv("r2", kr(140), delay=2.6), mv("r11", kr(112), delay=2.8), mv("r3", kr(62), delay=3.0), mv("r5", kr(-8), delay=3.2), mv("r6", kr(238), delay=3.4),
     mv("t14", [41, 15], delay=7.4), mv("t15", [41, 25], delay=7.6), *kette("t16", [[43.5, 50.5], [42, 40.5]], delay=7.8),
     mv("t13", [60, 27], delay=8.0), mv("t12", [60, 37], delay=8.2), ps("s2", fu("n7"), delay=10.4))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Breit stehen und den Ball schnell laufen lassen.", "Breit stehen, direkt treffen",
    "Das Feld ist eng. Platz gibt es nur, wenn das Team am Ball die ganze Breite nutzt. Läuft der Ball schnell von einer Seite zur anderen, kommt die Abwehr nicht hinterher, und vor dem Minitor geht eine Lücke auf. Der Abschluss kommt direkt, also schon vor dem Pass wissen, wohin der Ball soll. Der Trainer legt vorher fest, ob nach einem oder nach zwei Treffern gewechselt wird.",
    sp(), [B("b1", *fu("n8"))] + ERSATZ,
    [S("Breit stehen, Rot nach links locken", "Neon steht breit, bis an die Linien. Der Ball geht hinten nach links und dann die Linie hoch. Team Rot schiebt mit rüber.",
       ps("b1", fu("n4"), delay=2.4), mv("r6", [40.5, 37.5], delay=3.0), mv("r5", [56.5, 34.5], delay=3.2), mv("r3", [59, 17], delay=3.4),
       ps("b1", fu("n7"), delay=5.0), mv("r2", [36.5, 22], delay=5.4), mv("r11", [49.5, 19], delay=5.6)),
     S("Schnell rüber, direkt rein: Punkt", "Jetzt schnell auf die andere Seite. Der Ball geht in die Mitte zum Zehner und mit einem Kontakt weiter nach rechts. Dort ist der Mann von hinten nachgerückt und schießt direkt. Das gibt einen Punkt für Team Neon.",
       mv("n8", [58.5, 24], delay=0.6), ps("b1", fu("n10"), delay=2.6), ps("b1", fu(58.5, 24), delay=5.0), ps("b1", [52, 11.4], delay=8.4))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Eng verteidigen und Passwege zustellen.", "Eng stehen, Pass abfangen",
    "Team Rot verteidigt als Block. Alle fünf schieben zur Ballseite und bleiben eng zusammen. So bleibt für Neon nur der Pass nach außen, der Weg in die Mitte ist zu. Kommt der Pass trotzdem, steht ein Roter schon im Passweg und fängt ihn ab. Dann geht es sofort nach vorn.",
    sp(), [B("b1", *fu("n8"))] + ERSATZ,
    [S("Rot schiebt eng zur Ballseite", "Neon spielt hinten nach links und dann die Linie hoch. Team Rot schiebt geschlossen mit und macht die Mitte dicht. Keiner läuft allein raus.",
       ps("b1", fu("n4"), delay=0.6), mv("r6", [41, 34.5], delay=1.2), mv("r5", [56, 29.5], delay=1.4), mv("r3", [57, 18], delay=1.6),
       ps("b1", fu("n7"), delay=3.2), mv("r2", [37, 21], delay=3.6), mv("r11", [47, 21], delay=3.8)),
     S("Passweg zu, Ball abgefangen", "Der Pass in die Mitte auf den Zehner kommt trotzdem. Ein Roter steht schon im Passweg, macht einen Schritt und fängt den Ball ab.",
       mv("r6", [44.5, 32.3], delay=3.2), ps("b1", fu(44.5, 32.3), delay=3.4)),
     S("Sofort nach vorn, direkt: Punkt", "Jetzt geht's schnell. Er spielt sofort nach vorn, sein Mitspieler läuft in den Ball und schießt direkt ins Minitor. Das gibt einen Punkt für Team Rot, und Neon muss raus in den Zirkel.",
       mv("r5", [56, 41], delay=1.0), ps("b1", fu(56, 41), delay=1.6), mv("n10", [54.5, 37], delay=2.0), ps("b1", [51.5, 48.6], delay=4.4))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
