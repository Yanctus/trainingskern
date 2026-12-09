import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# 11-P14 (U18+, Woche 8 Phase 4). Elf gegen elf, beide Teams im 4-3-3, auf 50 Yards Länge (45 m, von Strafraum zu Strafraum)
# in voller Platzbreite (65 m), zwei große Tore mit Torhütern. In der Mitte eine Mittelzone: vor jedem Tor bleiben 10 Yards
# (9 m), an jeder Seitenlinie 15 Yards (14 m) frei. (Der Originaltext nennt für die Zone 30 x 20 Yards, die Zeichnung zeigt
# 30 Yards Länge und die Breite zwischen den beiden 15-Yard-Streifen: gebaut nach der Zeichnung, Zonenmaß nicht genannt.)
# FELD QUER wie im PDF (Tore links und rechts, nichts gedreht): Das Feld ist breiter als lang, darum in der Waagerechten
# gleichmäßig gestreckt wie beim halben Feld (bau/halbfeld.py mit fester Streckung: 45 m = x 13-87, 65 m = y 3-52).
# Keine Strafräume (die Tore stehen auf den Strafraumlinien), Mittellinie und runder Mittelkreis als Zierde wie im PDF.
# "massstab": "gross" wie bei jedem Elf gegen elf.
# Trainiert wird das pressende Mittelfeld: PDF pink -> Team Neon, verteidigt links und spielt nach dem Ballgewinn nach rechts.
# Nummern passend zur Sprache: Viererkette 3, 4 (im PDF die 6), 5, 2; Dreier-Mittelfeld 6 (zentral, im PDF die 4), 8, 10;
# vorn 11, 9, 7. PDF blau -> Team Rot, baut rechts über den Torwart auf, alle Nummern plus zehn (12-21).
# Beide Torhüter neutral (k1, k2, Label „TW“), sonst wäre das Label doppelt (wie ue319.py). Ein Trainer statt zwei.
# Ablauf nach PDF, Ton und Video (0:06-0:40): Das Team im Aufbau bekommt einen Punkt, wenn alle drei Mittelfeldspieler in der
# Mittelzone am Ball waren. Das pressende Mittelfeld geht deshalb früh eng an den Mann und lässt niemanden aufdrehen.
# Das Gegenbeispiel aus dem Video (einer lässt sich fallen, Rot kombiniert frei) steht nur als Coaching-Punkt im Text.
# Fassungen: Progression 1 (Flügelspieler rückt in die Tasche hinter dem Mittelfeld, Ablage mit einem Kontakt = Punkt;
# Video 1:00-1:20: Deckungsschatten) und Progression 2 (Verlagerung über einen Mittelfeldspieler = Punkt; laut Ton
# bekommt das verteidigende Team einen Punkt, wenn es 30 Sekunden lang jede Verlagerung und jeden Ball in die Tiefe verhindert).
# Sichtkegel: Ton zu Progression 1 „screen, scan and identify runners earlier“: In Fassung 1 schaut der Achter über die
# Schulter zum Flügelspieler in seinem Rücken, fängt dann den Pass ab und spielt selbst weiter (Kegel-Regel erfüllt).
# Dazu in der Grundform „Kopf hoch“ beim Balleroberer vor dem Steilpass.
# Zweikampf: abnehmen() in der Grundform (der Achter gewinnt den Ball bei der Annahme am Mann). In Fassung 1 wird ein Pass
# abgefangen (mv + ps), in Fassung 2 gibt es keinen Ballgewinn (Rot wird auf einer Seite festgehalten).
# Keine Dublette: UE-417 (11-P1x, Großfeld, nach außen lenken), UE-431 (11-P13) und UE-432 (11-P11) sind andere Formen.
F = hf.Halbfeld(tief=45, breit=65, tor="links", x_tor=13, x_mitte=87, s_tor=74 / 45)   # gleichmäßig: 1 m Länge = 1,64 Einheiten
def X(p): return F(*p)                 # Meter (Länge ab linkem Tor, Breite ab oberer Seitenlinie) -> Tafel
def fu(p): return hf.am_fuss(F(*p))    # Pass zum Spieler / Ball am Fuß
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
def schau(who, p, ziel, weit=18, **k): return h.bl(who, hf.richt(X(p), X(ziel), weit), **k)
T = h.P("T", "c", 50, 55.3, "T")       # unten an der Seitenlinie auf Höhe der Mittellinie
ERSATZ = [h.B("s1", 53.5, 55.8), h.B("s2", 56, 55.8)]
POS = {"k1": (2.5, 32.5), "n4": (7, 24), "n5": (7, 41), "n3": (11, 9), "n2": (11, 56),
       "r19": (11, 32.5), "r17": (15, 13), "r21": (15, 52), "n6": (17, 32.5),
       "n10": (21.5, 20), "n8": (21.5, 43), "r18": (25.5, 22), "r20": (25.5, 45), "r14": (30, 32.5),
       "r12": (31, 6), "r13": (31, 59), "n11": (35, 13), "n7": (35, 52), "n9": (37, 32.5),
       "r15": (39, 17.5), "r16": (39, 47.5), "k2": (42.5, 32.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, "t", *X(p), "TW") if i[0] == "k" else h.P(i, "a" if i[0] == "n" else "b", *X(p), i[1:]) for i, p in d.items()] + [T]
# Mittelzone: 9 m vor jedem Tor und 14 m an jeder Seitenlinie bleiben frei
Z0, Z1 = X((9, 14)), X((36, 51))
MX, MY = X((22.5, 32.5))
LINES = F.linien(strafraum=False, bogen=False, mittelkreis=False) + [
         {"type": "zone", "x": Z0[0], "y": Z0[1], "w": round(Z1[0] - Z0[0], 1), "h": round(Z1[1] - Z0[1], 1)},
         line(MX, 3, MX, 52, dashed=False), {"type": "circle", "x": MX, "y": MY, "r": 6.9},
         line(Z0[0], 3, Z0[0], 52), line(Z1[0], 3, Z1[0], 52), line(13, Z0[1], 87, Z0[1]), line(13, Z1[1], 87, Z1[1])]
TORE = [F.tor(), {"x": 87, "y": MY, "side": "right", "size": "gross"}]
DIMS = F.masslinie("45 m")
N8_BALL = (27.5, 38)       # dorthin nimmt der Achter den eroberten Ball mit
N9_TIEF = (40, 36)         # dort bekommt der Neuner den Steilpass
TASCHE = (15.5, 42.5)      # Fassung 1: der rote Flügelspieler im Rücken des Achters
FANG = (23, 37.3)          # dort geht der Achter in den Pass
R14_AUSSEN = (31, 24)      # Fassung 2: der rote Sechser bietet sich auf der Ballseite an

u = {"title": "Elf gegen elf, früh eng am Mann", "code": "UE-433", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 22, "players_max": 22,
 "field_size": "65 x 45 m",
 "description": "Elf gegen elf auf einem kurzen Feld in voller Platzbreite, beide Teams im 4-3-3. Wer aufbaut, bekommt einen Punkt, wenn alle drei Mittelfeldspieler in der Mittelzone am Ball waren. Das andere Mittelfeld muss deshalb früh eng an den Mann und darf niemanden aufdrehen lassen. So holt es sich den Ball im Zentrum und hat nur einen kurzen Weg zum Tor.",
 "organisation": ["Aufbauen: Ein Feld von 45 Metern Länge in voller Platzbreite, von Strafraum zu Strafraum, mit zwei großen Toren. In der Mitte ist eine Mittelzone markiert: Vor jedem Tor bleibt ein Streifen von 9 Metern frei, an beiden Seitenlinien ein Streifen von 14 Metern.",
  "Verteilen: Zwei Teams mit je zehn Feldspielern und Torwart, beide im 4-3-3. Die Mittelzone zählt nur für die Wertung, alle dürfen sich frei bewegen. Der Trainer steht mit Bällen an der Seitenlinie.",
  "Ablauf: Es wird frei gespielt, jeder Angriff beginnt beim Torwart. Das Team am Ball baut durch die Mitte auf und will alle drei Mittelfeldspieler in der Mittelzone ins Spiel bringen. Das andere Team geht früh eng an den Mann, stellt die Passwege zu und erobert den Ball im Zentrum. Danach schaltet es sofort um.",
  "Wertung: Jeder Treffer gibt einen Punkt. Waren im Aufbau alle drei Mittelfeldspieler in der Mittelzone am Ball, gibt das ebenfalls einen Punkt. Nach einem Treffer oder wenn der Ball im Aus ist, geht es beim Torwart weiter."],
 "organisation_show": ORG,
 "coaching_points": ["Früh eng am Mann, keiner dreht auf", "Erst Passweg zustellen, dann draufgehen", "Schulterblick: Wer läuft in meinem Rücken?", "Ball erobert? Sofort Richtung Tor"],
 "materials": ["2 große Tore", "Hütchen für die Mittelzone", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Elf gegen elf, früh eng am Mann. Gespielt wird von Strafraum zu Strafraum in voller Breite, beide Teams im Vier-drei-drei. Wer aufbaut, will alle drei Mittelfeldspieler in der Mittelzone an den Ball bringen, denn das gibt einen Punkt. Unser Mittelfeld will genau das verhindern und sich den Ball in der Mitte holen.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [h.B("b1", *fu(POS["k2"]))] + ERSATZ,
  "steps": [
   S("Rot baut auf, jeder nimmt seinen Mann", "Der rote Torwart eröffnet auf seinen Innenverteidiger. Rot will alle drei Mittelfeldspieler an den Ball bringen. Also nimmt sich jeder von unseren dreien seinen Mann. Unser Sechser schiebt hoch, und vorn läuft der Neuner an.",
     zu("b1", POS["r15"], delay=0.6), lauf("n6", (26, 32.5), delay=9.4), lauf("n9", (35.5, 25), delay=11.2)),
   S("Der erste Rote ist am Ball", "Der erste rote Mittelfeldspieler kommt kurz und wird angespielt. Unser Zehner geht sofort mit und steht ihm im Rücken. Aufdrehen geht nicht, also lässt der Rote klatschen. Einer von dreien war am Ball.",
     lauf("r18", (29.5, 20.5), delay=0.6), zu("b1", (29.5, 20.5), delay=2.2), lauf("n10", (25.5, 19.5), delay=4.0),
     zu("b1", POS["r15"], delay=8.4)),
   S("Der zweite: Der rote Sechser", "Rot spielt quer zum anderen Innenverteidiger und sucht von dort den Sechser in der Mitte. Unser Sechser ist schon da und lässt ihn nicht aufdrehen. Wieder geht der Ball nur zurück. Zwei waren am Ball, einer fehlt noch.",
     zu("b1", POS["r16"], delay=0.4), zu("b1", POS["r14"], delay=3.6), zu("b1", POS["r16"], delay=8.4)),
   S("Der dritte fehlt noch: Zweikampf", "Alle wissen, wer jetzt kommen muss, auch unser Achter. Der Pass geht auf den dritten Mittelfeldspieler. Der Achter ist mit der Annahme am Mann, nimmt ihm den Ball ab und geht mit dem ersten Kontakt nach vorn.",
     zu("b1", POS["r20"], delay=3.2), abnehmen("n8", "b1", X(N8_BALL), delay=7.0)),
   S("Kopf hoch und steil: Punkt", "Ballgewinn mitten im Zentrum, und der Weg zum Tor ist kurz. Kopf hoch! Der Neuner startet zwischen die Innenverteidiger und bekommt den Ball in den Lauf. Er schiebt ein, und das gibt einen Punkt für Team Neon. Weiter geht's beim Torwart.",
     schau("n8", N8_BALL, N9_TIEF, delay=3.2), lauf("n9", N9_TIEF, delay=4.4), zu("b1", N9_TIEF, delay=6.4),
     h.ps("b1", [87.6, 31.6], delay=9.0))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Ein Flügelspieler darf nach innen kommen, in den Rücken unseres Mittelfelds.", "Flügel kommt in die Tasche",
    "Ein Flügelspieler des Teams am Ball darf nach innen rücken und sich im Rücken der pressenden Mittelfeldspieler anbieten. Bekommt er dort den Ball und legt ihn mit einem Kontakt auf einen nachrückenden Mittelfeldspieler ab, gibt das einen Punkt. Einfach draufgehen reicht jetzt nicht mehr. Erst kommt der Blick über die Schulter, dann wird der Passweg zugestellt, und erst dann wird gepresst.",
    sp(), [h.B("b1", *fu(POS["r14"]))] + ERSATZ,
    [S("Der Flügel schleicht in die Tasche", "Der rote Sechser hat den Ball. Von außen kommt der Flügelspieler nach innen, genau in die Tasche hinter unserem Achter. Bekommt er dort den Ball und legt direkt auf einen Mittelfeldspieler ab, gibt das einen Punkt für Team Rot.",
       lauf("r21", TASCHE, delay=2.2), lauf("r20", (21.5, 48.5), delay=8.6)),
     S("Schulterblick: Wer ist in meinem Rücken?", "Unser Achter rennt nicht blind los. Erst der Blick über die Schulter: Da ist einer in meinem Rücken. Also stellt er sich in den Passweg und nimmt den Flügelspieler in seinen Deckungsschatten. Unser Sechser macht Druck auf den Ball.",
       schau("n8", POS["n8"], TASCHE, delay=2.2), lauf("n8", (22, 39.5), delay=6.0), lauf("n6", (25.5, 31), delay=10.6)),
     S("Pass in die Tasche abgefangen", "Der Rote versucht es trotzdem. Ein Schritt, und der Achter hat den Ball. Sofort raus auf den Flügel, und Neon greift an.",
       zu("b1", FANG, delay=0.6), lauf("n8", FANG, delay=1.0), zu("b1", POS["n7"], delay=4.2))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung: Eine schnelle Verlagerung über die Mitte gibt jetzt einen Punkt.", "Seite zu, keine Verlagerung",
    "Wird ein Mittelfeldspieler in der Mitte angespielt und verlagert das Spiel schnell von einem Flügel auf den anderen, gibt das einen Punkt für sein Team. Das andere Team hält dagegen. Verhindert es dreißig Sekunden lang jede Verlagerung und jeden Ball in die Tiefe, gibt das einen Punkt für die Verteidiger. Dafür muss das Mittelfeld früh eng am Mann sein, zusammenbleiben und das Spiel auf einer Seite festhalten.",
    sp(), [h.B("b1", *fu(POS["r12"]))] + ERSATZ,
    [S("Ball außen, Neon schiebt rüber", "Der rote Außenverteidiger hat den Ball. Unser Flügelspieler stellt ihm den Weg nach vorn zu. Der rote Sechser bietet sich an, er will auf die andere Seite verlagern. Unser Sechser geht früh mit.",
       lauf("n11", (27.5, 8.5), delay=2.6), lauf("r14", R14_AUSSEN, delay=5.4), lauf("n6", (27, 26.5), delay=8.4)),
     S("Früh eng dran, kein Aufdrehen", "Der Pass kommt in die Mitte. Unser Sechser ist mit der Annahme da, und der Rote kann nicht aufdrehen. Die Verlagerung ist zu, der Ball muss zurück nach außen. Der Achter rückt dahinter ein.",
       zu("b1", R14_AUSSEN, delay=0.4), zu("b1", POS["r12"], delay=6.6), lauf("n8", (22, 35), delay=8.8)),
     S("Seite zu, Rot kommt nicht rüber", "Rot versucht es hintenrum und spielt zurück zum Innenverteidiger. Der Neuner läuft sofort an und stellt den Querpass zu. Rot bleibt auf einer Seite eingesperrt. Hält Neon das dreißig Sekunden durch, gibt das einen Punkt für Team Neon.",
       zu("b1", POS["r15"], delay=1.6), lauf("n9", (38, 26), delay=4.2))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
