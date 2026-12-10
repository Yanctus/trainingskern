import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 89-P7 (U18+, Woche 34 Phase 5). Drei Teams zu dritt in drei Zonen. Feld 24 x 30 Yards (22 x 27 m, gerundet 20 x 25 m),
# die 24 Yards in drei Zonen von 8 Yards geteilt (im Text nur „drei gleich breite Zonen“).
# FELD QUER: Die 30 Yards liegen waagrecht (x 14-84, y 5-51, waagrecht etwas gestreckt), die Zonen sind Streifen von oben
# nach unten. PDF (Zonen links/Mitte/rechts) im Uhrzeigersinn gedreht, nicht gespiegelt (PDF links = oben).
# Teams: das mittlere Team (PDF navy) = Team Neon, das obere Team (PDF pink) = Team Rot, das untere (PDF gold) = das dritte
# Team (team t, Nummern 14-16 wie bei UE-354). Neon als Mittelfeld-Dreier: Sechser 6 in der Mitte, Achter 8 und Zehner 10
# (PDF 5, 4, 6). Rot 11-13. Ein Trainer statt zwei, unten an der Zone des dritten Teams.
# Ablauf nach PDF, Ton und Video (0:13-0:31): Die äußeren Teams spielen sich den Ball zu und suchen den Pass durch die Mitte,
# Neon schiebt eng mit und fängt ab, danach Pass zum Endspieler des anderen äußeren Teams, das Team mit dem Ballverlust geht
# in die Mitte.
# Wertung ergänzt (im Original keine): Pass durch die Mitte = Punkt für das Team am Ball, abgefangen und zum Endspieler
# gespielt = Punkt für Team Neon.
# Fassungen: Key Coaching Point (eng stehen, Lücken schließen) und Progression (einer darf in der äußeren Zone pressen, die
# zwei anderen sichern; Ton 0:31-1:04 mit „Zeig links“, „Zeig rechts“).
# Sichtkegel: im Video keiner; ergänzt nach „Recognise moments to make interceptions“ beim Spieler, der nach dem Abfangen
# selbst zum Endspieler passt. Kein Zweikampf ausgespielt (Pässe werden abgefangen, mv + ps).
# Keine Dublette: UE-208 (zwei Viererketten, Minitore), UE-184 (Dreierkette mit Torwart) sind andere Formen.
FX0, FX1, FY0, FY1 = 14, 84, 5, 51
Z1, Z2 = 20.3, 35.7
T = P("T", "c", 10, 55.3, "T")
ERSATZ = [B("s1", 13.5, 55.8), B("s2", 16, 55.8)]
POS = {"r11": (22, 9), "r12": (49, 15), "r13": (76, 9),
       "n8": (37, 27), "n6": (49, 31), "n10": (61, 27),
       "t14": (24, 46), "t15": (49, 47), "t16": (74, 44)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, {"n": "a", "r": "b", "t": "t"}[i[0]], x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p):
    x, y = POS[p] if isinstance(p, str) else p
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(FX0, Z1, FX1, Z1), line(FX0, Z2, FX1, Z2)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + [C(FX0, Z1), C(FX1, Z1), C(FX0, Z2), C(FX1, Z2)]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "20 m", rx=91)
LINKS = {"n8": (31, 27), "n6": (43, 31), "n10": (55, 27)}
RECHTS = {"n8": (43, 27), "n6": (55, 31), "n10": (67, 27)}
AB = (74.5, 27)       # dort fängt der Zehner ab
# Coaching-Punkt: zu weit auseinander
WEIT = dict(n8=(28, 27), n10=(70, 27))
ENG = {"n8": (32, 28), "n6": (42, 31), "n10": (52, 28)}
# Steigerung
PRESS = (53, 18.5)
AB8 = (40, 28)

u = {"title": "Drei in der Mitte fangen ab", "code": "UE-477", "kind": "Übungsform",
 "focuses": ["Verteidigen", "Passspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 9, "players_max": 9,
 "field_size": "20 x 25 m",
 "description": "Drei Teams zu dritt in drei Zonen. Die zwei äußeren Teams spielen sich den Ball zu und suchen den flachen Pass durch die Mitte. Team Neon steht als Mittelfeld-Dreier in der Mitte, schiebt eng zum Ball und fängt die Pässe ab. Wer den Ball verliert, geht in die Mitte.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 20 Metern, der Länge nach in drei gleich breite Zonen geteilt.",
  "Verteilen: In jeder Zone ein Team mit drei Spielern. Team Neon in der mittleren Zone, Team Rot und das dritte Team außen. Der Trainer steht mit Bällen an einer äußeren Zone.",
  "Ablauf: Der Trainer spielt ein äußeres Team an. Das verschiebt den Ball und sucht einen flachen Pass durch die Mitte zum Team auf der anderen Seite. Neon schiebt eng zum Ball und fängt ab. Nach dem Ballgewinn spielt Neon sofort einen Spieler des anderen äußeren Teams an.",
  "Wertung und Wechsel: Jeder Pass durch die Mitte gibt einen Punkt für das Team am Ball. Fängt Neon ab und spielt den Endspieler an, gibt das einen Punkt für Team Neon. Dann geht das Team mit dem Ballverlust in die Mitte, Neon nimmt seinen Platz außen ein."],
 "organisation_show": ORG,
 "coaching_points": ["Eng bleiben, keine Lücke lassen", "Zusammen zum Ball schieben", "Den Moment zum Abfangen erkennen", "Reden: Zeig links! Zeig rechts!"],
 "materials": ["8 Hütchen", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Drei in der Mitte fangen ab. Drei Teams, drei Zonen. Außen spielen Rot und das dritte Team und wollen den Ball durch die Mitte zum anderen Team bringen. In der Mitte steht Neon als Mittelfeld zu dritt und macht die Wege zu.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": [B("b1", 10.6, 55.9)] + ERSATZ,
  "steps": [
   S("Einspielen, Neon schiebt zum Ball", "Der Trainer spielt das dritte Team an. Sofort schiebt Neon zum Ball. Die drei bleiben eng zusammen.",
     ps("b1", fu("t14"), delay=0.4), *[mv(i, list(p), delay=1.6) for i, p in LINKS.items()]),
   S("Ball verlagern, Neon schiebt mit", "Das dritte Team verlagert. Der Ball läuft rüber auf die andere Seite, und Neon schiebt gemeinsam mit.",
     ps("b1", fu("t15"), delay=0.3), ps("b1", fu("t16"), after=True), *[mv(i, list(p), delay=1.4) for i, p in RECHTS.items()]),
   S("Steilpass, der Zehner fängt ab", "Jetzt der Pass durch die Mitte. Doch der Zehner hat's geahnt, geht in den Pass und fängt ihn ab.",
     mv("n10", list(AB), delay=0.3), ps("b1", fu(AB), delay=0.6)),
   S("Raus zum Endspieler: Punkt", "Kopf hoch und sofort zum Roten auf der anderen Seite. Das gibt einen Punkt für Team Neon. Das dritte Team hat den Ball verloren und geht jetzt in die Mitte, Neon geht raus.",
     bl("n10", fu("r13"), delay=0.3), ps("b1", fu("r13"), after=True),
     mv("n8", [32, 45], delay=4.4), mv("n6", [52, 45], delay=4.4), mv("n10", [72, 46], delay=4.4),
     mv("t14", [36, 28], delay=4.6), mv("t15", [46, 29], delay=4.6), mv("t16", [64, 29], delay=4.6))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Die drei in der Mitte stehen eng, dann kommt kein Pass durch.", "Eng stehen, Lücken zu",
    "Stehen die drei in der Mitte zu weit auseinander, geht der Pass einfach durch die Lücke. Also rücken sie eng zusammen und schieben gemeinsam zum Ball. Dann ist die Mitte zu, und der Ball muss außen herum laufen.",
    sp(**WEIT), [B("b1", *fu("r12"))] + ERSATZ,
    [S("Zu weit auseinander: der Pass geht durch", "So nicht. Die drei stehen zu weit auseinander. Der Rote spielt einfach durch die Lücke.",
       ps("b1", fu("t14"), delay=0.6)),
     S("Eng zusammen, die Mitte ist zu", "Jetzt rücken sie eng zusammen und schieben zum Ball. Durch die Mitte geht nichts mehr, also spielt das dritte Team quer.",
       *[mv(i, list(p), delay=0.3) for i, p in ENG.items()], ps("b1", fu("t15"), delay=2.4))]),
  V("Steigerung", "Und jetzt die Steigerung: Einer aus der Mitte darf in die äußere Zone pressen.", "Einer presst, zwei sichern",
    "Jetzt darf einer aus der Mitte raus in die äußere Zone und pressen. Das Zeichen ist ein schlechter Pass oder eine schlechte Annahme. Die anderen zwei sichern dahinter und reden: Zeig links! Zeig rechts! So wird der Rote zu einem schnellen Pass gezwungen, und der wird abgefangen.",
    sp(), [B("b1", *fu("r11"))] + ERSATZ,
    [S("Schlechter Pass, der Sechser presst", "Der Pass zum Roten in der Mitte ist zu langsam. Das ist das Zeichen. Der Sechser geht raus und presst, die zwei anderen sichern dahinter.",
       ps("b1", fu("r12"), delay=0.3), mv("n6", list(PRESS), delay=1.4), mv("n8", list(AB8), delay=1.8), mv("n10", [60, 28], delay=1.8)),
     S("Hektischer Pass, der Achter fängt ab", "Unter Druck spielt der Rote schnell zur Seite. Der Achter steht genau richtig und fängt ab.",
       ps("b1", fu(AB8), delay=0.4)),
     S("Zum Endspieler: Punkt", "Kopf hoch, und der Ball geht sofort zum dritten Team. Das gibt einen Punkt für Team Neon.",
       bl("n8", fu("t14"), delay=0.3), ps("b1", fu("t14"), after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
