import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# PS-35 (U18+, Woche 5 Pre-Season). 20 x 35 Yards = 18 x 32 m (gerundet 18 x 30 m): großes Tor mit Torwart, in der Mitte
# eine Zone für das Zwei-gegen-zwei mit zwei Minitoren am Ende, ein drittes Minitor auf der Grundlinie gegenüber,
# links und rechts je eine Außenbahn mit fünf Hütchen im Zickzack und einer Leiter.
# LANGES FELD QUER (Verhältnis 1,75; Vorbild ue317.py): Das PDF steht hochkant (großes Tor unten), hier um 90 Grad im
# Uhrzeigersinn gedreht, nicht gespiegelt: großes Tor links, Team Neon greift nach rechts an, die linke Außenbahn liegt oben.
# Feld x 9-89, y 4-51, direkt in Tafelpunkten geplant. Die Strafraumlinien und der Mittelkreis des PDF sind nur
# Hintergrund (das Feld ist 18 m breit) und fehlen hier; die Zone ist gestrichelt.
# PDF pink / Video rot -> Team Neon: Torwart (im PDF grün, er spielt mit Neon), Achter und Zehner im Zentrum, die
# Außenverteidiger 2 und 3 in den Außenbahnen (Nummern wie im Video). PDF/Video blau -> Team Rot, neu nummeriert 18 und 20
# (Nummern doppelt, plus zehn), im Text nach Rolle. Ein Trainer unten an der Seitenlinie neben dem großen Tor.
# Ablauf nach PDF, Ton und Video (0:12-0:49): Torwart eröffnet, zwei gegen zwei auf die Minitore (Pass durch die Linie),
# Außenverteidiger laufen durch Hütchen und Leiter und zurück, je einmal anspielbar mit zwei Kontakten.
# Grundform-Kombination: Zehner raus auf den Außenverteidiger, der rein auf den Achter, Pass ins Minitor (im Video 10-8-Tor).
# Annahme: Die Außenverteidiger laufen innen an den Hütchen zurück (gestrichelte Linie im PDF) und bieten sich dort an.
# Fassungen: PDF Key Coaching Point 1 (Seitenwechsel über alle vier, dann Flanke und Abschluss zwei gegen eins aufs dritte
# Minitor) und Key Coaching Point 2 (Pass abgefangen, Konter zwei gegen zwei aufs große Tor).
# Sichtkegel: Text „Recognition of opportunities to switch play wide“; im Video nicht eingezeichnet, Richtung aus dem Sinn:
# Der Zehner schaut vor seinem Pass nach außen zum Außenverteidiger (Grundform Schritt 3 und Fassung 1 Schritt 1).
# Kein Zweikampf: Im PDF steht „Interception“, der abgefangene Pass bleibt mv() + ps().
# Keine Dublette: UE-352 (Rotieren im Mittelfeld, halbes Feld) und TA-005 (Taktik-Erklärung) laufen anders ab.
FX0, FX1, FY0, FY1 = 9, 89, 4, 51
ZX0, ZX1, ZY0, ZY1 = 32.5, 73, 16.5, 39  # Zone im Zentrum
T = P("T", "c", 14, 55.3, "T")  # unten an der Seitenlinie neben dem großen Tor
ERSATZ = [B("s1", 17.5, 55.8), B("s2", 20, 55.8)]
POS = {"n1": (20, 27.5), "n8": (43.5, 20.5), "n10": (48, 36), "n3": (70, 7.7), "n2": (70.5, 47.3), "r20": (61, 19.5), "r18": (62, 35.5)}
POS1 = dict(POS, n3=(56, 12.5), n2=(58, 42.5), r20=(64.5, 19), r18=(66.5, 34.5))  # Außenverteidiger sind schon zurück
def sp(pos=POS, **k):
    d = dict(pos); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, "TW" if i == "n1" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(x, y=None, pos=POS):
    x, y = pos[x] if y is None else (x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kette(who, punkte, delay=None):
    return [mv(who, punkte[0], delay=delay)] + [mv(who, p, after=True) for p in punkte[1:]]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), rect(ZX0, ZY0, ZX1 - ZX0, ZY1 - ZY0, dashed=True)]
TORE = [{"x": FX0, "y": 27.5, "side": "left", "size": "gross"}, {"x": ZX1, "y": 20, "side": "right"},
        {"x": ZX1, "y": 35.5, "side": "right"}, {"x": FX1, "y": 27.5, "side": "right"}]
HX = (62, 58.5, 55, 51.5, 48)
CONES = [C(x, 6.4 if i % 2 == 0 else 9.0) for i, x in enumerate(HX)] + [leiter(31, 7.7)] \
    + [C(x, 48.6 if i % 2 == 0 else 46.0) for i, x in enumerate(HX)] + [leiter(31, 47.3)]
DIMS = dims(FX0, FX1, FY0, FY1, "30 m", "18 m")[:1]
# Runde der Außenverteidiger: im Zickzack um die Hütchen, durch die Leiter, innen an den Hütchen zurück
RUNDE3 = [[x, 9.4 if i % 2 == 0 else 6.0] for i, x in enumerate(HX)] + [[40.5, 7.7], [21.5, 7.7], [24, 13], [56, 12.5]]
RUNDE2 = [[x, 45.6 if i % 2 == 0 else 49.0] for i, x in enumerate(HX)] + [[40.5, 47.3], [21.5, 47.3], [24, 42], [58, 42.5]]

u = {"title": "Zwei im Zentrum, zwei außen", "code": "UE-426", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Passspiel", "Kondition"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "tags": ["Vorbereitung"], "duration_minutes": 15, "players_min": 7, "players_max": 10,
 "field_size": "18 x 30 m",
 "description": "Der Achter und der Zehner spielen im Zentrum zwei gegen zwei und wollen mit einem Pass durch die Linie eines der beiden Minitore treffen. Der Torwart eröffnet und bleibt als Anspielstation hinter ihnen. In den Außenbahnen laufen die beiden Außenverteidiger durch Hütchen und Leiter und helfen mit zwei Kontakten beim Seitenwechsel. Gewinnt Team Rot den Ball, kontert es auf das große Tor.",
 "organisation": ["Aufbauen: Ein Feld von 18 mal 30 Metern mit einem großen Tor. In der Mitte liegt eine Zone, etwa halb so breit wie das Feld, an ihrem Ende stehen zwei Minitore. Ein drittes Minitor steht auf der Grundlinie gegenüber. In jeder Außenbahn stehen fünf Hütchen im Zickzack, dahinter liegt eine Leiter.",
  "Verteilen: Der Achter und der Zehner von Team Neon spielen in der Zone gegen zwei von Team Rot. Die beiden Außenverteidiger von Neon stehen in den Außenbahnen, der Torwart im großen Tor. Der Trainer steht mit Bällen neben dem Tor.",
  "Ablauf: Der Torwart eröffnet ins Zentrum, dort ist es zwei gegen zwei auf die beiden Minitore. Die Außenverteidiger laufen ohne Pause durch Hütchen und Leiter und wieder zurück. Jeder von ihnen darf pro Angriff einmal angespielt werden und hat zwei Kontakte. Waren alle vier am Ball, darf ein Außenverteidiger flanken, und die beiden aus dem Zentrum schließen auf das dritte Minitor ab.",
  "Wertung: Ein Pass ins Minitor gibt einen Punkt für Team Neon, ein Treffer nach der Flanke auch. Erobert Team Rot den Ball, kontert es zwei gegen zwei auf das große Tor, ein Treffer gibt einen Punkt für Team Rot. Danach eröffnet der Torwart neu."],
 "organisation_show": ORG,
 "coaching_points": ["Sauber passen, auch unter Druck", "Ohne Ball lösen und anspielbar sein", "Kopf hoch, ist außen einer frei?", "Wird es eng, zurück zum Torwart und neu aufbauen"],
 "materials": ["1 großes Tor", "3 Minitore", "2 Koordinationsleitern", "10 Hütchen", "Bälle", "Leibchen"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zwei im Zentrum, zwei außen. Der Achter und der Zehner aus dem Drei-Vier-Drei spielen im Zentrum zwei gegen zwei auf zwei Minitore. Außen arbeiten die Außenverteidiger an Hütchen und Leiter und helfen beim Seitenwechsel.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n1"))] + ERSATZ,
  "steps": [
   S("Torwart eröffnet, zwei gegen zwei", "Der Torwart eröffnet flach ins Zentrum auf den Zehner. Dort ist es zwei gegen zwei. Ein Roter läuft sofort an, der andere sichert vor den Minitoren.",
     ps("b1", fu("n10"), delay=0.6), mv("r18", [54, 36], delay=5.0), mv("r20", [60, 22.5], delay=7.4)),
   S("Außen: Slalom, Leiter, zurück", "Außen arbeiten die beiden Außenverteidiger, und zwar ohne Pause. Im Zickzack um die Hütchen, dann durch die Leiter. Im Zentrum halten Achter und Zehner so lange den Ball. Danach sprinten die beiden außen wieder hoch und bieten sich an.",
     *kette("n3", RUNDE3[:7], delay=3.6), *kette("n2", RUNDE2[:7], delay=3.8),
     ps("b1", fu("n8"), delay=8.4), mv("r20", [51, 21.5], delay=8.8), ps("b1", fu("n10"), delay=11.0),
     *kette("n3", RUNDE3[7:], delay=11.6), *kette("n2", RUNDE2[7:], delay=11.8)),
   S("Kopf hoch, raus auf die Seite", "Der Zehner nimmt den Kopf hoch. Vor ihm ist es eng, aber außen steht der Außenverteidiger frei. Also raus zu ihm. Team Rot schiebt rüber. Der Außenverteidiger hat zwei Kontakte und spielt gleich wieder rein auf den Achter.",
     bl("n10", fu(58, 42.5), dauer=2.4, delay=0.4), ps("b1", fu(58, 42.5), delay=5.4), mv("r18", [60.5, 37], delay=6.6), mv("r20", [58, 26.5], delay=6.8),
     mv("n8", [51, 21], delay=7.2), ps("b1", fu(51, 21), delay=10.6)),
   S("Durch die Linie ins Minitor: Punkt", "Jetzt ist die andere Seite offen. Der Achter spielt scharf durch die Linie ins freie Minitor. Das gibt einen Punkt für Team Neon. Danach eröffnet der Torwart neu, und die Außenverteidiger laufen ihre nächste Runde.",
     ps("b1", [75.2, 20.3], delay=2.4), mv("n3", POS["n3"], delay=8.6), mv("n2", POS["n2"], delay=8.8))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Über beide Seiten spielen, dann darf geflankt werden.", "Seitenwechsel, dann Flanke",
    "Spielt Neon über beide Außenverteidiger von einer Seite auf die andere, waren alle vier am Ball. Dann darf der Außenverteidiger aus seiner Bahn nach vorn und flanken. Achter und Zehner laufen zwischen den Minitoren durch und schließen auf das dritte Minitor ab. Nur ein Roter darf mit zurück, vorn ist es also zwei gegen eins. Der Ball muss dafür schnell laufen.",
    sp(POS1), [B("b1", *fu("n10"))] + ERSATZ,
    [S("Raus, zwei Kontakte, wieder rein", "Der Zehner schaut nach außen und spielt den Außenverteidiger an. Team Rot schiebt hinterher. Zwei Kontakte, und der Ball ist wieder im Zentrum beim Achter.",
       bl("n10", fu("n2", pos=POS1), dauer=1.8, delay=0.2), ps("b1", fu("n2", pos=POS1), delay=2.6), mv("r18", [61, 37], delay=3.4), mv("r20", [61, 26], delay=3.6),
       mv("n8", [50, 23], delay=4.0), ps("b1", fu(50, 23), delay=6.2)),
     S("Weiter auf die andere Seite", "Der Achter spielt gleich weiter auf die andere Seite. Jetzt waren alle vier am Ball. Der Außenverteidiger darf los und dribbelt nach vorn. Achter und Zehner starten zwischen den Minitoren durch.",
       ps("b1", fu("n3", pos=POS1), delay=0.6), mv("r20", [56, 22.5], delay=1.0), dr("n3", "b1", [79, 10], delay=6.0),
       *kette("n8", [[71.5, 26], [81, 23.5]], delay=8.4), *kette("n10", [[71.5, 30], [79, 33]], delay=8.6)),
     S("Flanke, zwei gegen eins: Punkt", "Ein Roter kommt noch mit zurück, aber er kann nur einen decken. Die Flanke kommt flach auf den freien Mann, und der schiebt direkt ein. Das gibt einen Punkt für Team Neon.",
       *kette("r20", [[71.5, 28], [83, 29.5]], delay=0.2), ps("b1", fu(81, 23.5), delay=5.2), ps("b1", [91, 27], delay=7.6))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Nach dem Ballgewinn sofort kontern.", "Abfangen und kontern",
    "Fängt Team Rot einen Pass ab, geht es sofort in die andere Richtung, zwei gegen zwei auf das große Tor. Der erste Pass geht nach vorn, der zweite Mann sprintet in den freien Raum. Dann kommt schnell der Abschluss, bevor Achter und Zehner wieder hinter dem Ball sind. Für Neon heißt das: sofort nachsetzen.",
    sp(), [B("b1", *fu("n8"))] + ERSATZ,
    [S("Pass ins Zentrum, abgefangen", "Der Achter will quer auf den Zehner spielen. Der Rote dahinter ahnt den Pass, läuft in den Passweg und fängt den Ball ab.",
       mv("n10", [56, 32], delay=0.4), mv("r18", [52.5, 29.5], delay=4.6), ps("b1", fu(52.5, 29.5), delay=4.8)),
     S("Sofort nach vorn, zwei gegen zwei", "Jetzt geht's schnell. Der zweite Rote sprintet los, und der Pass kommt sofort in seinen Lauf. Achter und Zehner setzen nach.",
       mv("r20", [34, 22.5], delay=1.6), ps("b1", fu(34, 22.5), delay=3.0), mv("n10", [50, 31], delay=5.4), mv("n8", [40.5, 24], delay=5.6)),
     S("Abschluss aufs große Tor: Punkt", "Er nimmt den Ball mit und schließt schnell ab, flach am Torwart vorbei. Das gibt einen Punkt für Team Rot. Danach eröffnet wieder der Torwart von Neon.",
       dr("r20", "b1", [27, 24.5], delay=0.4), ps("b1", [8, 21], delay=3.4))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
