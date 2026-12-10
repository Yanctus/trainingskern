import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 14-P13 (U18+, Woche 13). 36 Yards tief, 28 + 14 Yards breit = 33 x 38 m (gerundet 40 x 35 m): eine Ecke des Platzes
# neben dem eigenen Tor, das Drittel direkt vor dem Tor ist als Streifen abgeteilt (28 und 14 Yards passen gerundet nicht
# zu 40 m, darum im Text „das Drittel vor dem Tor“ statt Meterangabe).
# Kein langes Feld (Verhältnis 1,2) und kein halber Platz (nur gut halbe Breite): Feld hochkant wie ue429.py, x 22-82,
# y 4-51, in der Breite leicht gestreckt (3D-Abstand). Das PDF liegt quer (großes Tor links), hier um 90 Grad gedreht
# (nicht gespiegelt): großes Tor unten, Team Neon baut nach oben auf das Minitor auf, die Seitenlinie ist der linke Rand.
# Strafraum, Torraum und Halbkreis der Skizze weggelassen (dort nicht maßstäblich, das Tor der App ist breiter als echt).
# Das Minitor steht ein Stück weiter innen als in der Skizze, damit das zweite Minitor der Fassung außen daneben passt.
# PDF pink (Aufbau) -> Team Neon, grüne 1 -> Torwart von Team Neon. Nummern der Sprache angepasst: Innenverteidiger 4
# (im PDF 6), Sechser 6 (im PDF 4), Außenverteidiger 2 wie im PDF. PDF navy -> Team Rot, Rolle plus zehn: Spitze 19,
# Flügelspieler 21, in der Steigerung der Achter 18. Ein Trainer statt zwei, unten neben dem Tor.
# Hütchen an drei Ecken und am oberen Ende der Streifenlinie (unten stehen dort die Pfosten des großen Tors).
# Grundform nach PDF-Pfeilen und Video 0:04-0:18: Torwart -> Außenverteidiger -> Sechser -> Minitor.
# Annahmen: Aufgebaut wird nur neben dem Streifen (im Original steht dort erst in einer späteren Steigerung ein Springer);
# neuer Ball vom Trainer zum Torwart; die Pressenden wechseln nach ein paar Minuten (alles im Original offen).
# Fassungen: Progression 2 (zweites Minitor, macht es leichter) steht hier als Coaching-Punkt VOR Progression 1 (dritter
# Roter, schwerer; Ballgewinn und Konter aufs große Tor wie im Video 0:18-0:28), damit es von leicht nach schwer geht und
# „Steigerung“ nicht über einer Erleichterung steht. Die weiteren Stufen aus dem Ton (Springer im Streifen, sechs Sekunden,
# zweiter Springer, zwei Kontakte) sind nicht gebaut.
# Sichtkegel: Text „good body shape and awareness“; im Video nicht eingezeichnet. Aus dem Sinn: Annehmen und Aufdrehen
# des Sechsers (Kegel schwenkt, Drehpfeil, Vorbild ue300.py), im Coaching-Punkt der Außenverteidiger vor dem Pass ins Minitor.
# Zweikampf: abnehmen() in der Steigerung (der rote Achter nimmt dem Sechser den Ball ab).
# Keine Dublette (verglichen mit UE-008, UE-145, UE-351, UE-429, UE-430).
FX0, FX1, FY0, FY1, ZX = 22, 82, 4, 51, 62
T = P("T", "c", 30, 55.3, "T")  # unten neben dem Tor
ERSATZ = [B("s1", 33.5, 55.8), B("s2", 36, 55.8)]
POS = {"n1": (59, 46.5), "n4": (40, 40), "n2": (26, 23.5), "n6": (49.5, 18), "r19": (58, 27.5), "r21": (39.5, 11)}
# Steigerung: der rote Achter steht vor dem Minitor, die anderen rücken dafür etwas auseinander
POS2 = {"n1": (59, 46.5), "n4": (40, 40), "n2": (26, 23.5), "n6": (52, 21.5), "r19": (60.5, 30), "r21": (34.5, 10.5),
        "r18": (43.5, 9)}
def sp(pos=POS):
    return [P(i, "a" if i[0] == "n" else "b", x, y, "TW" if i == "n1" else i[1:]) for i, (x, y) in pos.items()] + [T]
def fu(i_or_x, y=None):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = POS[i_or_x] if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0),
         {"type": "zone", "x": ZX, "y": FY0, "w": FX1 - ZX, "h": FY1 - FY0, "color": "orange"},
         line(ZX, FY0, ZX, FY1)]
MX, MX2 = 46, 29  # Minitor der Grundform, zweites Minitor der Fassung
TORE = [{"x": 72, "y": FY1, "side": "bottom", "size": "gross"}, {"x": MX, "y": FY0, "side": "top"}]
CONES = [C(FX0, FY0), C(FX1, FY0), C(FX0, FY1), C(ZX, FY0)]
# Nur die Längen-Maßlinie rechts: unten steht das große Tor, dort ist für die Breite kein Platz (sie steht in field_size)
DIMS = dims(FX0, FX1, FY0, FY1, "40 m", "35 m", rx=90)[1:]
FREI = (43, 23.5)  # hier zeigt sich der Sechser in der Lücke

u = {"title": "Druck lösen vor dem eigenen Tor", "code": "UE-442", "kind": "Spielform",
 "focuses": ["Passspiel", "Zusammenspiel", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 6, "players_max": 7,
 "field_size": "40 x 35 m",
 "description": "Vier gegen zwei im eigenen Drittel, auf der Seite neben dem Tor. Der Torwart baut mit Innenverteidiger, Außenverteidiger und Sechser auf, zwei Rote pressen. Ziel ist der flache Pass ins Minitor, das für den nächsten Mittelfeldspieler steht. Erobert Team Rot den Ball, kontert es sofort aufs große Tor.",
 "organisation": ["Aufbauen: Ein Feld von 40 mal 35 Metern in einer Ecke des Platzes, die Seitenlinie ist der Rand. Unten steht das große Tor, oben gegenüber ein Minitor. Vor dem großen Tor ist über die ganze Länge ein Streifen abgeteilt, ein Drittel der Feldbreite.",
  "Verteilen: Team Neon baut auf. Der Torwart steht neben dem Tor am Rand des Streifens, vor ihm der Innenverteidiger, außen der Außenverteidiger und weiter vorn der Sechser. Zwei Rote pressen, eine Spitze und ein Flügelspieler. Der Trainer steht mit Bällen neben dem Tor.",
  "Ablauf: Der Torwart eröffnet. Team Neon spielt sich vier gegen zwei frei und passt flach ins Minitor. Aufgebaut wird nur neben dem Streifen. Die zwei Roten schützen das Minitor und suchen den richtigen Moment zum Pressen. Erobern sie den Ball, kontern sie sofort aufs große Tor.",
  "Wertung und Wechsel: Jeder Pass ins Minitor gibt einen Punkt für Team Neon, jeder Treffer ins große Tor gibt einen Punkt für Team Rot. Danach kommt ein neuer Ball vom Trainer zum Torwart. Nach ein paar Minuten wechseln die Pressenden."],
 "organisation_show": ORG,
 "coaching_points": ["Offen stehen, mit dem hinteren Fuß annehmen", "Kurz, flach und scharf passen", "Dem Mann am Ball immer zwei Anspielstationen geben", "Kopf hoch, wo geht die Lücke nach vorn auf?"],
 "materials": ["1 großes Tor", "2 Minitore", "4 Hütchen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Druck lösen vor dem eigenen Tor. Vier gegen zwei im eigenen Drittel. Der Torwart baut mit drei Mitspielern auf, zwei Rote pressen, und am Ende geht der Ball flach ins Minitor.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n1"))] + ERSATZ, "dims": DIMS,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde), damit Bild und Satz zusammenpassen
   S("Torwart am Ball, Spitze stellt zu", "Der Torwart hat den Ball neben dem Tor. Vor ihm stehen der Innenverteidiger, der Außenverteidiger und der Sechser. Die rote Spitze läuft an und stellt den Innenverteidiger zu.",
     mv("r19", [46.5, 42.5], delay=6.6)),
   S("Flach raus auf den Außenverteidiger", "Also eröffnet der Torwart nach außen, flach und scharf auf den Außenverteidiger. Sofort läuft der rote Flügelspieler an.",
     ps("b1", fu("n2"), delay=1.2), mv("r21", [31, 18], delay=4.6)),
   S("Der Sechser zeigt sich in der Lücke", "Der Sechser löst sich und zeigt sich in der Mitte. Er schaut zum Ball, und der Außenverteidiger spielt ihn flach an.",
     mv("n6", list(FREI), delay=0.4), bl("n6", fu("n2"), delay=3.2), ps("b1", fu(*FREI), after=True), mv("r19", [47, 34], delay=4.2)),
   S("Aufdrehen, flach ins Minitor: Punkt", "Er nimmt mit dem hinteren Fuß an und dreht auf. Vor ihm ist alles frei. Flach ins Minitor, und das gibt einen Punkt für Team Neon. Der nächste Ball kommt vom Trainer zum Torwart.",
     bl("n6", [MX, 5], von=fu("n2"), dauer=1.3, delay=0.6), drehen("n6", [MX, 5], delay=1.0), ps("b1", [MX + 0.6, 3.4], delay=4.6),
     mv("r21", [37, 16], delay=4.9), ps("s2", fu("n1"), delay=8.4))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Mit einem zweiten Minitor heißt es Kopf hoch, welches ist frei?", "Zweites Minitor, Kopf hoch",
    "Ein zweites Minitor macht es dem Aufbauteam leichter. Zwei Rote können nicht beide Tore schützen und gleichzeitig pressen. Wer den Ball hat, schaut vor dem Pass, welches Minitor offen ist. Stellt Rot das eine zu, geht der Ball ins andere.",
    sp(), [B("b1", *fu("n1"))] + ERSATZ,
    [S("Kurz auf den Innenverteidiger", "Oben stehen jetzt zwei Minitore. Die rote Spitze läuft diesmal den Torwart an. Der bleibt ruhig und spielt kurz auf den freien Innenverteidiger.",
       mv("r19", [57, 38.5], delay=2.4), ps("b1", fu("n4"), delay=6.2)),
     S("Weiter nach außen, Rot schiebt", "Der Innenverteidiger spielt gleich weiter auf den Außenverteidiger. Die Spitze kommt nicht mehr hin. Der rote Flügelspieler bleibt in der Mitte und schützt dort das Minitor.",
       ps("b1", fu("n2"), delay=0.6), mv("r19", [48, 36], delay=3.2), mv("r21", [43, 12.5], delay=6.4)),
     S("Kopf hoch, freies Minitor: Punkt", "Kopf hoch. Vor dem einen Minitor steht ein Roter, das andere ist offen. Der Außenverteidiger passt flach ins freie Minitor, und das gibt einen Punkt für Team Neon.",
       bl("n2", [MX2, 5], delay=0.3), ps("b1", [MX2 + 0.6, 3.4], after=True, delay=3.0), mv("r21", [36, 10], delay=5.0))],
    goals=TORE + [{"x": MX2, "y": FY0, "side": "top"}]),
  V("Steigerung", "Und jetzt die Steigerung: Ein dritter Roter presst mit, und jeder Ballverlust wird teuer.", "Dritter Roter presst mit",
    "Ein roter Achter kommt dazu. Draußen heißt es jetzt drei gegen drei, nur über den Torwart ist Neon noch in Überzahl. Das Aufbauteam muss sich besser freilaufen, schneller entscheiden und genauer passen. Erobert Rot den Ball, geht es sofort aufs große Tor.",
    sp(POS2), [B("b1", *fu("n1"))] + ERSATZ,
    [S("Wieder nach außen, Rot schiebt", "Der Torwart eröffnet wieder auf den Außenverteidiger. Der rote Flügelspieler läuft sofort an und macht außen zu. Die Spitze schiebt in die Mitte nach.",
       ps("b1", fu("n2"), delay=1.0), mv("r21", [31, 17.5], delay=3.4), mv("r19", [56, 35], delay=6.8)),
     S("Der rote Achter nimmt den Ball ab", "Dem Außenverteidiger bleibt nur der Pass auf den Sechser. Darauf hat der rote Achter gewartet. Er geht von hinten drauf und nimmt ihm den Ball ab.",
       ps("b1", fu(52, 21.5), delay=1.2), abnehmen("r18", "b1", [51, 29], delay=5.4)),
     S("Konter aufs große Tor: Punkt", "Sofort steil auf die Spitze. Die läuft in den Streifen vor dem Tor und schiebt am Torwart vorbei ein. Das gibt einen Punkt für Team Rot. So teuer ist ein Ballverlust vor dem eigenen Tor.",
       mv("r19", [67, 41], delay=0.4), mv("n1", [66, 48.5], delay=1.0), ps("b1", fu(67, 41), delay=1.0),
       ps("b1", [77, 51.6], after=True, delay=0.8), mv("n4", [52, 43], delay=1.6))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
