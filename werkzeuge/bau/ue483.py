import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# P4 (U18+, Woche 38 Phase 4). Drei Teams zu sechst in drei Zonen. Feld 35 x 30 Yards (32 x 27 m, gerundet 30 x 25 m),
# die 35 Yards waagrecht wie im PDF (nicht gedreht), Zonen von links nach rechts: Zone von Rot, Mittelzone, Zone des dritten
# Teams. Teilmaße nur beschrieben (Mittelzone schmaler als die äußeren Zonen, wie im PDF).
# Feld x 14-84, y 5-51 (waagrecht etwas gestreckt wie ue477.py), massstab "gross" wegen 18 Spielern (wie UE-435).
# Teams: das verteidigende Team (PDF gold) = Team Neon im 4-2-3-1-Block: Viererkette in der Mittelzone (2 oben, 5, 4, 3 unten,
# Blick nach links), Sechser 6 und Achter 8 dürfen in die Zone von Rot pressen. PDF blau (am Ball) = Team Rot, plus zehn
# (12, 13, 14, 15, 16, 18), im Text über den Ort angesprochen. PDF pink = das dritte Team (team t, 22-28).
# Ein Trainer statt zwei, unten an der Zone von Rot. Der erste Ball liegt wie im PDF schon bei Rot.
# Ablauf nach PDF, Ton und Video (0:07-0:30): Rot braucht drei Pässe, dann darf es durch die Mitte zum dritten Team spielen.
# Sechser und Achter pressen und lenken, die Kette schiebt mit und fängt ab. Nach dem Ballgewinn geht der Ball sofort zum
# dritten Team, Rot wird verteidigendes Team (sprintet in die Mitte), Neon geht in die Zone von Rot.
# Wertung ergänzt: Pass durch die Mitte nach drei Pässen = Punkt für das Team am Ball, Ballgewinn = Punkt für das
# verteidigende Team (im Original nur Rollentausch). Belastung 5 Minuten, 1 Minute Pause (aus dem PDF).
# Fassungen: Key Coaching Point (Stellung der zwei im Zentrum lenkt das Spiel nach außen, die Kette liest den nächsten Pass)
# und Progression (ein Verteidiger darf mit rauspressen).
# Sichtkegel: im Original kein Scannen (Text, Ton und Video geprüft). Ergänzt nach der Kegel-Regel beim Balleroberer vor dem
# Pass zum dritten Team. Zweikampf: abnehmen() in der Steigerung; in Grundform und Coaching-Punkt abgefangene Pässe (mv + ps).
# Keine Dublette: UE-477 (drei Teams zu dritt), UE-354 (Zonenrondo mit Toren), UE-438, UE-451 sind andere Formen.
FX0, FX1, FY0, FY1 = 14, 84, 5, 51
Z1, Z2 = 42.3, 59.4
T = P("T", "c", 41, 55.3, "T")
ERSATZ = [B("s1", 44.5, 55.8), B("s2", 47, 55.8)]
POS = {"r12": (24.5, 7.5), "r15": (18, 22), "r16": (37.5, 22), "r14": (18, 35), "r18": (37.5, 35), "r13": (27.5, 47.5),
       "n6": (30.5, 13), "n8": (29, 29), "n2": (51, 9), "n5": (51, 21), "n4": (51, 33), "n3": (51, 45),
       "t22": (72, 7), "t25": (67, 20), "t26": (78, 20), "t24": (65, 34), "t28": (79, 36), "t23": (72.5, 47.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, {"n": "a", "r": "b", "t": "t"}[i[0]], x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, **k):
    x, y = (k.get(p) or POS[p]) if isinstance(p, str) else p
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kurz(von, nach, l=18):
    dx, dy = nach[0] - von[0], nach[1] - von[1]; f = min(1, l / (dx * dx + dy * dy) ** 0.5)
    return [round(von[0] + dx * f, 1), round(von[1] + dy * f, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(Z1, FY0, Z1, FY1), line(Z2, FY0, Z2, FY1)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + [C(Z1, FY0), C(Z1, FY1), C(Z2, FY0), C(Z2, FY1)]
DIMS = dims(FX0, FX1, FY0, FY1, "30 m", "25 m", rx=91)
FANG = (49.5, 48)      # dort fängt der Außenverteidiger unten ab
# Coaching-Punkt: Ball oben, die zwei im Zentrum machen innen zu
CP = dict(n6=(31, 16), n8=(30, 28))
FANG1 = (49.5, 6.5)
# Steigerung: ein Verteidiger rückt mit raus
EROB = (41, 15)

u = {"title": "Doppelsechs lenkt, Kette fängt", "code": "UE-483", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 18, "players_max": 18,
 "field_size": "25 x 30 m",
 "description": "Drei Teams zu sechst in drei Zonen. Team Neon verteidigt wie im Vier-zwei-drei-eins: die Viererkette in der Mittelzone, davor zwei Sechser, die in die Zone von Rot pressen. Rot braucht drei Pässe, dann darf es durch die Mitte zum dritten Team spielen. Holt Neon den Ball, geht er sofort rüber, und Rot muss in die Mitte und verteidigen.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 30 Metern, in drei Zonen nebeneinander geteilt. Die Mittelzone ist etwas schmaler als die beiden äußeren.",
  "Verteilen: Team Rot mit sechs Spielern in der ersten Zone am Ball. Team Neon mit Viererkette in der Mittelzone und zwei Sechsern davor in der Zone von Rot. Das dritte Team wartet mit sechs Spielern in der letzten Zone. Der Trainer steht mit Bällen an der Seite.",
  "Ablauf: Rot spielt sich den Ball zu und darf nach drei Pässen durch die Mitte zum dritten Team spielen. Die zwei Sechser pressen und lenken, die Kette schiebt mit und fängt ab. Holt Neon den Ball oder geht er ins Aus, tauschen die Rollen: Das Team, das den Ball verloren hat, verteidigt jetzt in der Mitte.",
  "Wertung: Ein Pass durch die Mitte nach drei Pässen gibt einen Punkt für das Team am Ball. Jeder Ballgewinn gibt einen Punkt für das verteidigende Team. Fünf Minuten Vollgas, dann eine Minute Pause."],
 "organisation_show": ORG,
 "coaching_points": ["Schräg anlaufen, nach außen zeigen", "Ball weg? Sofort in die Mitte sprinten", "Kette, redet und schiebt zusammen", "Erst rausrücken, wenn der Pass kommt"],
 "materials": ["Hütchen für Feld und Zonen", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Doppelsechs lenkt, Kette fängt. Drei Teams, drei Zonen. Team Neon verteidigt in der Mitte mit Viererkette und zwei Sechsern davor. Rot will nach drei Pässen durch die Mitte zum dritten Team. Die zwei Sechser lenken, die Kette fängt ab.",
 "board": {"massstab": "gross", "lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": [B("b1", *fu("r12"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Rot zählt, der Sechser presst", "Rot hat den Ball und braucht drei Pässe. Der erste geht runter auf den linken Spieler. Sofort presst unser Sechser, schräg von innen. Also weiter nach unten, das ist der zweite Pass.",
     ps("b1", fu("r15"), delay=2.8), mv("n6", [24, 18], delay=4.4), ps("b1", fu("r14"), delay=8.2)),
   S("Der Achter lenkt nach außen", "Jetzt kommt der Achter von innen und zeigt nach außen. Der dritte Pass geht an die Linie. Die Kette schiebt mit zur Ballseite.",
     mv("n8", [26, 36.5], delay=0.4), ps("b1", fu("r13"), delay=3.4), mv("n2", [51, 15], delay=5.2), mv("n5", [51, 26], delay=5.4),
     mv("n4", [51, 37.5], delay=5.6)),
   S("Pass durch die Mitte, abgefangen", "Innen ist zu. Also versucht es Rot an der Linie entlang zum dritten Team. Unser Außenverteidiger hat genau darauf gewartet. Ein Schritt, und der Ball ist weg.",
     ps("b1", fu(FANG), delay=2.6), mv("n3", list(FANG), delay=2.8)),
   S("Ball rüber, Rollen tauschen: Punkt", "Kopf hoch, und der Ball geht sofort rüber zum dritten Team. Das gibt einen Punkt für Team Neon. Jetzt tauschen die Rollen. Rot sprintet in die Mitte und verteidigt, Neon geht in die erste Zone.",
     bl("n3", kurz(FANG, fu("t24")), delay=0.3), ps("b1", fu("t24"), after=True),
     mv("r12", [56, 9], delay=5.6), mv("r16", [56, 21], delay=5.8), mv("r18", [56, 31], delay=6.0), mv("r13", [57, 42], delay=6.2),
     mv("n2", [33, 12], delay=6.6), mv("n5", [31, 28.5], delay=6.8), mv("n4", [33, 41], delay=7.0), mv("n3", [40, 47], delay=7.2))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Wie die zwei Sechser stehen, entscheidet, wohin Rot spielen muss.", "Innen zu, außen fangen",
    "Sechser und Achter stellen sich so, dass jeder Pass nach innen zu ist. Sie laufen schräg an und zeigen nach außen. Rot bleibt nur der Pass zur Seite und dann die Linie entlang. Weil die Kette weiß, wohin der Ball muss, kann der Außenverteidiger früh rausrücken und abfangen.",
    sp(**CP), [B("b1", *fu("r15"))] + ERSATZ,
    [S("Innen zu, nur nach außen", "Der Rote links hat den Ball. Unser Sechser steht schräg vor ihm, der Achter macht den Weg in die Mitte zu. Bleibt nur der Pass nach außen.",
       mv("n6", [24, 18.5], delay=0.4), mv("n8", [31, 24.5], delay=2.4), ps("b1", fu("r12"), delay=5.6)),
     S("Die Kette liest den Pass", "Der Außenverteidiger sieht, wohin der Ball muss. Der Pass geht an der Linie entlang, und er ist schon da.",
       mv("n2", [51, 11.5], delay=0.4), ps("b1", fu(FANG1), delay=2.6), mv("n2", list(FANG1), delay=3.0)),
     S("Ball rüber: Punkt", "Kopf hoch und rüber zum dritten Team. Das gibt einen Punkt für Team Neon.",
       bl("n2", kurz(FANG1, fu("t25")), delay=0.3), ps("b1", fu("t25"), after=True))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die Steigerung: Ein Verteidiger aus der Kette darf mit rauspressen.", "Einer rückt mit raus",
    "Jetzt darf ein Verteidiger aus der Kette mit nach vorn pressen. In der Zone von Rot stehen damit drei gegen sechs, und der Druck kommt früher. Die drei hinten schieben zusammen und machen die Mitte zu. Rot muss schneller spielen, macht Fehler, und Neon holt sich den Ball.",
    sp(), [B("b1", *fu("r18"))] + ERSATZ,
    [S("Der Innenverteidiger rückt raus", "Rot hat den Ball vorn an der Mittelzone. Diesmal rückt der Innenverteidiger sofort raus und läuft ihn an. Die anderen drei schieben zusammen.",
       mv("n4", [43.5, 33], delay=2.8), mv("n5", [51, 25], delay=4.8), mv("n3", [51, 40], delay=5.0)),
     S("Querpass, der Sechser ist dran", "Unter Druck spielt er quer zum Nebenmann. Darauf hat unser Sechser gewartet. Er ist sofort da und nimmt ihm den Ball ab.",
       ps("b1", fu("r16"), delay=1.0), abnehmen("n6", "b1", list(EROB), delay=3.4)),
     S("Ball rüber: Punkt", "Kopf hoch, und rüber zum dritten Team. Das gibt einen Punkt für Team Neon. Danach tauschen die Rollen wie gehabt.",
       bl("n6", kurz(EROB, fu("t25")), delay=0.3), ps("b1", fu("t25"), after=True))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
