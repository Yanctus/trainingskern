import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 98-P8 (U18+, Woche 23 Phase 3). Feld 30 x 36 Yards (= 27 x 33 m, gerundet 25 x 35 m), in drei gleich große Zonen
# geteilt, an den kurzen Seiten je ein großes Tor mit Torwart. LANGES FELD QUER (Vorbild ue317.py), im echten
# Verhältnis gezeichnet (x 22-78, y 6-52, etwa 1,7 Einheiten je Meter). PDF (Angriff nach unten) gegen den Uhrzeigersinn
# gedreht, nicht gespiegelt (PDF rechts = oben): Team Neon (PDF pink) greift zuerst nach rechts an, Team Rot (PDF navy)
# danach nach links. Beide Torhüter neutral (k1, k2).
# Gezeigt wird nur, was die Tafel braucht: drei Angreifer von Neon, zwei Verteidiger von Rot, der rote Passgeber neben dem
# Tor und der rote Flügelspieler außen; die übrigen Wartenden stehen nur im Text. Ein Trainer statt zwei, links unten
# neben dem Feld (er spielt nicht mit). Zwei Hütchen markieren, wo die Flügelspieler warten (wie im PDF).
# Nummern sind keine Positionen: im Text nach Rolle („der Erste“, „der Flügelspieler“, „sein Nebenmann“).
# Ablauf nach PDF, Ton und Video: Seitenwechsel auf den Flügel, drei gegen zwei, der Flügel zieht nach innen
# („drive inside to create space outside, delay for deep runners“), Ablage nach außen, Querpass, Abschluss. Wer
# abgeschlossen hat, geht raus, und Rot greift mit den beiden Verteidigern und seinem Flügelspieler an.
# Wertung ergänzt: jeder Treffer gibt einen Punkt (im Original nur „final action“).
# Widerspruch im Original: Bei Progression 1 sagt das PDF „Verteidiger berührt nach dem Umschalten die Pfosten“, der Ton
# „der Angreifer berührt nach dem Abschluss den Pfosten des gegnerischen Tores“. Gebaut nach dem Ton.
# Progression 2: drei gegen drei, ein dritter Roter kommt neben dem Tor sofort dazu (Ton: sofort Druck auf den Ball).
# Sichtkegel: „decision-making in the final third“ -> Grundform Schritt 3, der Flügelspieler schaut nach außen und legt
# ab; Steigerung 2 der Flügelspieler vor dem Doppelpass. Kein Zweikampf ausgespielt.
# Keine Dublette: UE-042 (3 gegen 2 über den Flügel, ohne Wellen und Seitenwechsel), UE-383 (3 gegen 3).
FX0, FX1, FY0, FY1 = 22, 78, 6, 52
MY = (FY0 + FY1) / 2
ZA, ZB = 40.7, 59.3
T = P("T", "c", 12, 50, "T")
ERSATZ = [B("s1", 15.5, 50.5), B("s2", 18, 50.5)]
POS = {"k1": (23.5, 29), "k2": (76.5, 29), "n4": (27, 45), "n8": (27, 13), "n11": (44.5, 3.5),
       "r14": (36, 40), "r15": (44.5, 28), "r16": (84, 5), "r17": (57, 54.8)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, y=None):
    x, y = (POS[p] if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(ZA, FY0, ZA, FY1), line(ZB, FY0, ZB, FY1)]
CONES = [C(ZA, FY0), C(ZB, FY1)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "35 m", "25 m")[:1]   # rechts steht das Tor, die Breite steht in field_size
BALLS = [B("b1", *fu("n4")), B("b2", *fu("r16"))] + ERSATZ
N11 = (44, 9.5)      # dort nimmt der Flügelspieler an
D11 = (52, 19)       # bis dorthin zieht er nach innen
A8 = (62, 9)         # Nebenmann hinterläuft außen
A4 = (60, 38)        # der Erste kommt durch die Mitte

u = {"title": "Flügelwellen im Drei gegen zwei", "code": "UE-458", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Umschalten", "Torschuss"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 14, "players_max": 16,
 "field_size": "25 x 35 m",
 "description": "Zwei Teams greifen im Wechsel auf zwei große Tore an, immer drei gegen zwei. Jeder Angriff beginnt mit einem Seitenwechsel auf den Flügel. Der Flügelspieler zieht nach innen, damit außen Platz für die Nachrücker entsteht. Nach dem Abschluss geht es sofort in die andere Richtung.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 35 Metern, in drei gleich große Zonen geteilt. An den kurzen Seiten steht je ein großes Tor mit Torwart. Zwei Hütchen an den Seitenlinien markieren, wo die Flügelspieler warten.",
  "Verteilen: Jedes Team steht in drei Reihen, zwei neben dem eigenen Tor und eine außen an der Seitenlinie. Zwei Rote verteidigen im Feld. Der Trainer steht mit Bällen an der Ecke.",
  "Ablauf: Neon spielt den Seitenwechsel auf den Flügelspieler gegenüber, der kommt ins Feld, und Neon greift drei gegen zwei an. Der Angriff endet mit einem Abschluss oder einem Ballverlust.",
  "Wertung und Wechsel: Jeder Treffer gibt einen Punkt. Wer abgeschlossen hat, geht raus. Sofort greift Rot mit seinen zwei Verteidigern und dem eigenen Flügelspieler gegen die zwei übrigen von Neon an. Erobert das verteidigende Team den Ball, kontert es auf das andere Tor."],
 "organisation_show": ORG,
 "coaching_points": ["Mit Ball nach innen ziehen", "Flügel, bleib breit und starte spät", "Überzahl schnell ausspielen", "Abschluss, und sofort umschalten"],
 "materials": ["2 große Tore", "2 Hütchen", "Viele Bälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Flügelwellen im Drei gegen zwei. Zwei Teams greifen im Wechsel auf zwei große Tore an. Jeder Angriff beginnt mit einem Seitenwechsel auf den Flügel, und dann ist es drei gegen zwei.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": BALLS,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Seitenwechsel auf den Flügel", "Der Erste spielt den Seitenwechsel, weit rüber auf den Flügel. Der Flügelspieler kommt ins Feld und nimmt an. Jetzt ist es drei gegen zwei.",
     ps("b1", fu(N11), delay=0.6), mv("n11", list(N11), delay=1.4), mv("r15", [47.5, 24], delay=4.4), mv("r14", [44, 36], delay=4.6)),
   S("Nach innen ziehen, die anderen rücken nach", "Er zieht mit Ball nach innen. Ein Verteidiger muss raus zu ihm. Dadurch wird außen Platz frei. Von hinten kommen die beiden anderen nach, einer außen, einer durch die Mitte.",
     dr("n11", "b1", list(D11), delay=0.4), mv("r15", [56.5, 28], delay=1.6), mv("r14", [52, 33], delay=2.2),
     mv("n8", list(A8), delay=4.6), mv("n4", list(A4), delay=5.4)),
   S("Ablage außen, quer und Abschluss", "Kopf hoch, außen ist sein Nebenmann frei. Ablage nach außen. Der legt flach quer, und der Erste zieht ab.",
     bl("n11", fu(A8), delay=0.3), ps("b1", fu(A8), after=True), ps("b1", fu(A4), delay=3.0), ps("b1", [77.5, 33], delay=5.4)),
   S("Punkt, dann greift Rot an", "Das gibt einen Punkt für Team Neon. Der Schütze geht raus. Sofort ist Rot dran, mit einem Seitenwechsel auf den eigenen Flügel. Die zwei Roten aus der Abwehr greifen mit an, und die zwei von Neon verteidigen.",
     mv("n4", [52, 55.5], delay=1.8), ps("b2", fu(59, 50), delay=4.0), mv("r17", [59, 50], delay=4.4),
     mv("r15", [47, 22], delay=6.6), mv("r14", [45, 38], delay=6.8), mv("n11", [38, 24], delay=8.6), mv("n8", [40, 12], delay=8.8))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Nach dem Abschluss muss ein Angreifer erst den Pfosten am gegnerischen Tor berühren. Erst dann sprintet er zurück.", "Erst Pfosten, dann zurück",
    "Nach dem Abschluss muss ein Angreifer erst den Pfosten am gegnerischen Tor berühren, bevor er wieder verteidigen darf. Rot hat dadurch kurz einen Mann mehr. Der Pfostenläufer muss mit vollem Tempo zurück und hinter den Ball kommen.",
    sp(n4=(63, 38), n8=(66, 10), n11=(52, 8), r15=(52, 26), r14=(43, 38)), [B("b1", *fu(66, 10)), B("b2", *fu("r16"))] + ERSATZ,
    [S("Abschluss, dann ab zum Pfosten", "Der Nebenmann zieht ab. Der Erste sprintet sofort zum Pfosten und berührt ihn.",
       ps("b1", [77.5, 25.5], delay=0.6), mv("n4", [76.5, 35.5], delay=1.8)),
     S("Rot greift an, einer verteidigt allein", "Der Schütze geht raus. Rot spielt sofort den Seitenwechsel. Vorn verteidigt erst mal nur einer von Neon, und der Pfostenläufer sprintet zurück.",
       mv("n8", [70, 2.5], delay=0.4), ps("b2", fu(59, 50), delay=1.6), mv("r17", [59, 50], delay=1.8), mv("n11", [40, 26], delay=3.4),
       mv("n4", [50, 31], after=True)),
     S("Schnell spielen, bevor er zurück ist", "Rot spielt schnell. Der Flügelspieler legt in die Mitte, und der Rote schießt, bevor Neon wieder zu zweit ist. Punkt für Team Rot.",
       dr("r17", "b2", [50, 46], delay=0.4), ps("b2", fu(42, 36), delay=2.2), mv("r14", [42, 36], delay=0.6), ps("b2", [22.5, 33], delay=4.6))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung: Rot bekommt einen dritten Verteidiger, jetzt ist es drei gegen drei.", "Drei gegen drei",
    "Ein dritter Roter kommt neben dem Tor sofort ins Feld, und Rot setzt den Ball gleich unter Druck. Neon hat keine Überzahl mehr. Jetzt hilft nur schnelles Zusammenspiel oder ein gewonnenes Eins gegen eins.",
    sp(r13=(84, 46)), [B("b1", *fu("n4")), B("b2", *fu("r16"))] + ERSATZ,
    [S("Seitenwechsel, Rot geht sofort drauf", "Der Seitenwechsel kommt auf den Flügel. Rot geht sofort drauf, und der dritte Rote läuft von hinten ins Feld.",
       ps("b1", fu(N11), delay=0.6), mv("n11", list(N11), delay=1.4), mv("r15", [47, 14], delay=3.6), mv("r13", [62, 38], delay=4.0),
       mv("n8", [50, 6.5], delay=4.4), mv("n4", [40, 47], delay=4.8), mv("r14", [44, 40], delay=5.0)),
     S("Doppelpass am Verteidiger vorbei", "Kopf hoch. Er spielt seinen Nebenmann an und läuft am Verteidiger vorbei. Der Ball kommt direkt zurück in den Lauf.",
       bl("n11", fu(50, 6.5), delay=0.3), ps("b1", fu(50, 6.5), after=True), mv("n11", [43.5, 17], delay=2.6), mv("n11", [53, 19], after=True), ps("b1", fu(53, 19), delay=3.8)),
     S("Abschluss: Punkt", "Er nimmt den Ball mit Richtung Tor und schießt. Punkt für Team Neon.",
       dr("n11", "b1", [63, 23.5], delay=0.4), ps("b1", [77.5, 25.5], after=True))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
