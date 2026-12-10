import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 14-P9 (U18+, Woche 7 Phase 1). 40 x 45 Yards = 37 x 41 m (gerundet 35 x 40 m), in der Mitte eine Zone für die drei
# pressenden Spieler (im Ton 20 x 30 Yards, in der Skizze kleiner beschriftet: darum im Text beschrieben, nicht bemessen).
# Kein langes Feld (Verhältnis 1,1) und kein halber Platz (35 m breit, der Strafraum der Skizze ist nicht echt): Feld
# hochkant wie ue311.py, x 22-78, y 4-52, in der Breite gestreckt (3D-Abstand). Das PDF liegt quer (großes Tor links),
# hier um 90 Grad gedreht (nicht gespiegelt): großes Tor unten, Team Neon baut nach oben auf zwei Minitore auf.
# Die schrägen Minitore stehen gerade auf der Grundlinie. Strafraum und Halbkreis der Skizze weggelassen.
# PDF weiß/blau (Aufbau) -> Team Neon, grüne 1 -> Torwart von Team Neon, PDF rot (im Text „Blues“) -> Team Rot 17, 19, 21 (Rolle plus zehn; im PDF 7, 9, 11).
# Nummern von Team Neon der Sprache angepasst: Innenverteidiger 4 und 5 (im PDF 6 und 5), Sechser 6 und Achter 8
# (im PDF 4 und 8), Außenverteidiger 3 und 2 wie im PDF.
# Im PDF steht die 8 knapp in der Zone; nach Text und Video warten beide Mittelfeldspieler hinter der Zone.
# Ein Trainer statt zwei, links neben dem Feld. Wechsel der drei Roten nach einigen Minuten ist eine Annahme.
# Grundform nach PDF-Pfeilen und Video 0:07-0:22 (Torwart, Innenverteidiger, quer, diagonal durch die Zone, Ablage, Minitor).
# Fassungen: Progression 1 (Rot darf aus der Zone pressen; gezeigt mit Ballgewinn und Konter drei gegen drei, Video 0:22-0:35)
# und Progression 3 (ein Mittelfeldspieler lässt sich in die Zone fallen, Video 0:52-1:01). Progression 2 (Verteidiger rücken
# mit auf) ist nicht gezeigt, Progression 4 (beide Mittelfeldspieler) steht nur im Text.
# Sichtkegel: Text „Recognise and exploit spaces“, „recognise time to penetrate“; im Video nicht eingezeichnet, Richtung aus
# dem Sinn: Der Innenverteidiger schaut vor dem Pass durch die Zone in die Lücke. Zweite Steigerung: Annehmen und Aufdrehen
# des Sechsers mit Kegel-Schwenk und Drehpfeil (Vorbild ue300.py).
# Zweikampf: abnehmen() in der ersten Steigerung (der rote Neuner erobert den Ball beim Innenverteidiger).
# Keine Dublette: UE-171 (14-P6), UE-311, UE-351 und UE-387 haben keine feste Presszone mit Mittelfeldspielern dahinter.
FX0, FX1, FY0, FY1 = 22, 78, 4, 52
ZX0, ZX1, ZY0, ZY1 = 30, 70, 14, 31.5  # Zone der Roten
T = P("T", "c", 12, 43, "T")
ERSATZ = [B("s1", 15.6, 46.5), B("s2", 12, 46.5)]
POS = {"n1": (50, 49), "n4": (37, 40), "n5": (62.5, 40), "n3": (26, 22.7), "n2": (75, 23.7), "n8": (41.5, 8), "n6": (60, 8),
       "r19": (50, 28.5), "r17": (36, 24), "r21": (64, 24)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, "TW" if i == "n1" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None, **k):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = (k.get(i_or_x) or POS[i_or_x]) if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kette(who, punkte, delay=None):
    return [mv(who, list(punkte[0]), delay=delay)] + [mv(who, list(p), after=True) for p in punkte[1:]]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0),
         {"type": "zone", "x": ZX0, "y": ZY0, "w": ZX1 - ZX0, "h": ZY1 - ZY0, "color": "orange"},
         rect(ZX0, ZY0, ZX1 - ZX0, ZY1 - ZY0, dashed=True)]
TORE = [{"x": 50, "y": FY1, "side": "bottom", "size": "gross"}, {"x": 36, "y": FY0, "side": "top"}, {"x": 64, "y": FY0, "side": "top"}]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0)
# Nur die Längen-Maßlinie rechts: unten steht das große Tor, dort ist für die Breite kein Platz (sie steht in field_size)
DIMS = dims(FX0, FX1, FY0, FY1, "35 m", "40 m", rx=87)[1:]
MT_L = [36.6, 3.4]  # Abschluss ins linke Minitor

u = {"title": "Aufbau durch die Pressingzone", "code": "UE-429", "kind": "Spielform",
 "focuses": ["Passspiel", "Zusammenspiel", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 10, "players_max": 10,
 "field_size": "35 x 40 m",
 "description": "Team Neon baut vom Torwart aus auf, mit vier Verteidigern gegen drei rote Angreifer. Die Roten pressen nur in ihrer Zone in der Mitte und sollen den Pass durch die Zone verhindern. Dahinter warten der Sechser und der Achter: Kommt der Ball bei ihnen an, kombinieren sie direkt und schließen auf ein Minitor ab. Erobert Team Rot den Ball, kontert es drei gegen drei auf das große Tor.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 40 Metern. Unten steht ein großes Tor, oben stehen zwei Minitore. In der Mitte ist eine breite Zone markiert, links und rechts davon bleibt je ein schmaler Streifen frei.",
  "Verteilen: Team Neon stellt den Torwart, zwei Innenverteidiger vor der Zone und zwei Außenverteidiger in den Streifen daneben. Der Sechser und der Achter warten hinter der Zone. Drei Spieler von Team Rot stehen in der Zone. Der Trainer steht mit Bällen am Rand.",
  "Ablauf: Jeder Angriff beginnt beim Torwart. Die Abwehr lässt den Ball laufen, bis in der Zone eine Lücke aufgeht. Dann kommt der Pass durch die Zone auf den Sechser oder den Achter. Die beiden kombinieren direkt und schließen auf ein Minitor ab. Die Roten bleiben in ihrer Zone.",
  "Wertung und Wechsel: Ein Treffer ins Minitor gibt einen Punkt für Team Neon. Erobert Team Rot den Ball, kontert es drei gegen drei aufs große Tor, und ein Treffer gibt einen Punkt für Team Rot. Nach einigen Minuten kommen drei neue Spieler in die Zone."],
 "organisation_show": ORG,
 "coaching_points": ["Geduld im Aufbau, bis die Lücke aufgeht", "Kopf hoch: Wohin schiebt Rot, wo wird es frei?", "Abstände und Winkel zum Mitspieler halten", "Ist der Pass durch, sofort Tempo machen"],
 "materials": ["1 großes Tor", "2 Minitore", "4 Hütchen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Aufbau durch die Pressingzone. Team Neon baut vom Torwart aus auf, drei Rote pressen in ihrer Zone in der Mitte. Der Ball soll durch die Zone zum Sechser oder zum Achter, und die schließen auf die Minitore ab.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n1"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Der Torwart eröffnet", "Der Torwart hat den Ball und spielt flach raus auf den rechten Innenverteidiger. Die drei Roten schieben rüber. Raus aus ihrer Zone dürfen sie nicht.",
     ps("b1", fu("n5"), delay=1.6), mv("r19", [54.5, 29.5], delay=4.6), mv("r21", [65.5, 27], delay=4.8), mv("r17", [39, 25], delay=5.0)),
   S("Geduldig von Seite zu Seite", "Durch die Mitte ist kein Weg, also Geduld. Quer rüber auf den linken Innenverteidiger, raus auf den Außenverteidiger und wieder zurück. Rot schiebt jedes Mal mit.",
     ps("b1", fu("n4"), delay=2.8), mv("r19", [46, 30], delay=3.1), mv("r17", [35, 27], delay=3.2), mv("r21", [60, 25], delay=3.3),
     ps("b1", fu("n3"), delay=5.6), mv("r17", [31.5, 24], delay=5.9), mv("r19", [42.5, 28.5], delay=6.0),
     ps("b1", fu("n4"), delay=7.8)),
   S("Kopf hoch: Die Lücke ist auf", "Der rote Neuner rückt weit raus zur Ballseite. Kopf hoch! Zwischen ihm und dem Flügelspieler drüben ist die Lücke auf. Jetzt kommt der scharfe Pass durch die Zone, diagonal auf den Sechser.",
     mv("r19", [40, 30.5], delay=0.4), bl("n4", [50.5, 22], delay=3.2), ps("b1", fu("n6"), delay=8.6)),
   S("Direkt kombinieren: Punkt", "Der Sechser lässt direkt klatschen auf den Achter, und der schiebt mit dem ersten Kontakt ins Minitor. Das gibt einen Punkt für Team Neon. Der nächste Ball startet wieder beim Torwart.",
     ps("b1", fu("n8"), delay=0.5), mv("r21", [58.5, 16], delay=0.6), ps("b1", MT_L, delay=3.4))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Rot darf raus aus der Zone und überall pressen.", "Rot presst überall",
    "Die drei Roten dürfen ihre Zone jetzt verlassen und die Verteidiger anlaufen. Team Neon muss schneller spielen und sich früher anbieten. Wer zu lange wartet, verliert den Ball, und dann kontert Team Rot drei gegen drei auf das große Tor.",
    sp(), [B("b1", *fu("n1"))] + ERSATZ,
    [S("Rot läuft an", "Der Torwart spielt auf den linken Innenverteidiger. Jetzt kommt der rote Neuner raus aus der Zone und läuft ihn im Bogen an. Die beiden anderen rücken nach.",
       ps("b1", fu("n4"), delay=0.8), *kette("r19", [[47, 34], [42.5, 36.5]], delay=3.6), mv("r17", [31, 26.5], delay=8.0), mv("r21", [59, 31], delay=8.2)),
     S("Zu lange gewartet: Ball weg", "Der Innenverteidiger schaut zu lange. Der Neuner ist da und nimmt ihm den Ball ab.",
       abnehmen("r19", "b1", delay=2.4)),
     S("Konter drei gegen drei: Punkt", "Sofort geht's aufs große Tor, drei gegen drei. Der Neuner zieht nach innen und legt quer. Der Flügelspieler schiebt ein, und das gibt einen Punkt für Team Rot.",
       dr("r19", "b1", [43.5, 42.5], delay=0.6), mv("r21", [58, 42], delay=0.8), mv("r17", [34, 37], delay=0.9), mv("n5", [51, 37], delay=1.2),
       ps("b1", fu(58, 42), delay=4.6), ps("b1", [56.5, 53], delay=6.6))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Der Sechser darf sich in die Zone fallen lassen.", "Sechser kommt in die Zone",
    "Einer der beiden Mittelfeldspieler darf jetzt in die Zone kommen. Er löst sich in den Rücken der roten Angreifer und bietet sich dort kurz an. Mit dem ersten Kontakt dreht er auf und spielt den Achter frei. Als nächste Stufe dürfen sich beide Mittelfeldspieler fallen lassen.",
    sp(), [B("b1", *fu("n5"))] + ERSATZ,
    [S("Der Sechser löst sich", "Der Ball läuft quer zum linken Innenverteidiger, und der rote Neuner schiebt mit. In seinem Rücken kommt der Sechser in die Zone.",
       ps("b1", fu("n4"), delay=0.6), mv("r19", [40.5, 30.5], delay=2.6), mv("n6", [51, 21], delay=5.2)),
     S("Anbieten, Pass in den Fuß", "Der Sechser schaut zum Ball und zeigt an, dass er frei ist. Der Pass kommt flach am Neuner vorbei.",
       bl("n6", [37, 40], delay=0.3), ps("b1", fu(51, 21), after=True)),
     S("Aufdrehen, Achter trifft: Punkt", "Mit dem ersten Kontakt dreht er auf, der Blick geht nach vorn. Pass auf den Achter, und der schiebt direkt ins Minitor. Das gibt einen Punkt für Team Neon.",
       bl("n6", fu("n8"), von=[37, 40], dauer=1.3), drehen("n6", fu("n8"), delay=0.4), ps("b1", fu("n8"), after=True),
       mv("r21", [57, 22.5], delay=1.0), ps("b1", MT_L, delay=5.6))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
