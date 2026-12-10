import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 51-P12 (U18+, Woche 25 Phase 1). Passmuster ohne Gegner mit Stangen und zwei Dummys, zwei Bälle gleichzeitig.
# Feld 20 x 30 Yards (18 x 27 m, gerundet 18 x 25 m). LANGES FELD QUER (Vorbild ue447.py): die lange Seite waagrecht,
# x 15-80, y 4-51 (etwa 2,6 Einheiten je Meter in beiden Richtungen). Gegenüber dem PDF (hochkant) im Uhrzeigersinn
# gedreht, nicht gespiegelt: PDF unten = Tafel links, PDF links = Tafel oben. Maßlinien unten und rechts (rechts bei x 94,
# weil der wartende Partner am rechten Start hinter der Endlinie steht).
# Aufbau punktsymmetrisch wie im PDF: je Seite Start (zwei Spieler), Mittelspieler am Pfosten, Innenverteidiger,
# Außenverteidiger am Dummy. Ablauf je Ball: Start -> Mittelspieler (löst sich vom Pfosten) -> zurück auf den
# Innenverteidiger -> die Linie runter auf den Außenverteidiger (löst sich vom Dummy) -> Start auf der anderen Seite.
# Jeder läuft seinem Pass hinterher (im PDF gleich nach dem Pass; hier gesammelt am Ende der Grundform, damit die Tafel
# lesbar bleibt; der erste Starter läuft schon nach seinem Pass los).
# Die Stangen stehen etwas versetzt neben den Passwegen (im PDF fast auf der Passlinie).
# NUMMERN: Mittelspieler 6 und 8 (Sechser, Achter), Innenverteidiger 4 und 5, Außenverteidiger 2 und 3, Starter 9 und 10,
# wartende Partner 7 und 11. Die Starter heißen im Text nach dem Ort („der Mann am Start“), die übrigen nach der Position
# wie im Original.
# Fassungen: Progression 1 (Muster im Uhrzeigersinn: Mittelspieler -> Außenverteidiger am Dummy -> Innenverteidiger ->
# Start; nur ein Ball gezeigt, im Text genannt) und Progression 2 (jeder Pass als Doppelpass; ein Ball, zwei Stationen
# gezeigt, der Rest im Text).
# Sichtkegel: im Original kein Scannen (Text, Ton und Video geprüft). „Körperstellung bei der Annahme“ steht nur als
# Coaching-Punkt; kein Kegel.
# Kein Zweikampf (keine Gegner). Keine Dublette: UE-447 (48-P3, Kreuzen mit Dummys in der Mitte), UE-409, UE-388
# (andere Muster), UE-235 (28-P12, Rundlauf an acht Stationen).
FX0, FX1, FY0, FY1 = 15, 80, 4, 51
def sym(p): return [round(96 - p[0], 1), round(55 - p[1], 1)]   # Punktsymmetrie um die Feldmitte
def fu(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
UNTEN = {"n9": (19.5, 31.5), "n7": (10.5, 26.5), "n6": (43.5, 23.5), "n4": (19.5, 47.5), "n2": (45.5, 47.5)}
PARTNER = {"n9": "n10", "n7": "n11", "n6": "n8", "n4": "n5", "n2": "n3"}
POS = dict(UNTEN); POS.update({PARTNER[k]: tuple(sym(v)) for k, v in UNTEN.items()})
T = P("T", "c", 30, 55.3, "T")
ERSATZ = [B("s1", 33.5, 55.8), B("s2", 36, 55.8)]
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
ST = [(19, 25), (29.5, 44), (44, 27)]                     # Stangen der linken Hälfte, die rechte punktsymmetrisch
CONES = [C(*p, shape="stange") for p in ST] + [C(*sym(p), shape="stange") for p in ST] + \
        [C(47.5, 42.5, shape="dummy"), C(*sym((47.5, 42.5)), shape="dummy")]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "18 m", rx=94)
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
# Stellen im Ablauf (linker Ball), der rechte Ball punktsymmetrisch
CM_L = (40, 18.5)          # dort zeigt sich der Sechser
AV_L = (50.5, 50)          # dort zeigt sich der Außenverteidiger
def beide(f, a, b, **k): return [f(a, **k), f(b, **k)]

u = {"title": "Zwei Bälle, fünf Stationen", "code": "UE-461", "kind": "Übungsform",
 "focuses": ["Passspiel", "Ballannahme", "Bewegung"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 10, "players_max": 10,
 "field_size": "25 x 18 m",
 "description": "Ein festes Passmuster wie im Spielaufbau, auf beiden Seiten gleichzeitig mit zwei Bällen. Der Mittelspieler löst sich vom Pfosten, legt auf den Innenverteidiger zurück, der spielt die Linie runter auf den Außenverteidiger. Von dort geht der Ball zum Start auf der anderen Seite. Jeder läuft seinem Pass hinterher auf die nächste Station.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 18 Metern. Sechs Stangen und zwei Dummys werden punktgleich auf beide Hälften verteilt: je eine Stange am Start, am Innenverteidiger und in der Mitte, dazu ein Dummy vor jedem Außenverteidiger.",
  "Verteilen: Zehn Spieler, auf jeder Seite fünf. Zwei stehen am Start, einer als Mittelspieler am Pfosten, einer als Innenverteidiger und einer als Außenverteidiger hinter dem Dummy. Die beiden Starter haben je einen Ball.",
  "Ablauf: Der Mann am Start spielt den Mittelspieler an, der sich vom Pfosten löst. Er legt zurück auf den Innenverteidiger, der spielt die Linie runter auf den Außenverteidiger. Der spielt zum Start auf der anderen Seite. Beide Seiten laufen gleichzeitig.",
  "Wechsel: Jeder läuft seinem Pass hinterher auf die nächste Station. So kommt jeder Spieler auf jede Position."],
 "organisation_show": ORG,
 "coaching_points": ["Scharf und genau, auf den richtigen Fuß", "Spät und schnell vom Pfosten lösen", "Halb offen annehmen, erster Kontakt nach vorn", "Wenn es geht, direkt spielen"],
 "materials": ["6 Stangen", "2 Dummys", "Hütchen für das Feld", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zwei Bälle, fünf Stationen. Ein festes Passmuster aus dem Spielaufbau, auf beiden Seiten gleichzeitig. Die Spieler lösen sich von Stangen und Dummys, spielen weiter und laufen ihrem Pass hinterher.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(),
  "balls": [B("b1", *fu(POS["n9"])), B("b2", *fu(POS["n10"]))] + ERSATZ,
  "steps": [
   S("Vom Pfosten lösen, erster Pass", "Zwei Bälle, auf beiden Seiten dasselbe Muster. Der Sechser und der Achter lösen sich spät vom Pfosten und zeigen sich. Sofort kommt der flache Pass vom Start.",
     *beide(lambda w, **k: mv(w, CM_L if w == "n6" else sym(CM_L), **k), "n6", "n8", delay=2.6),
     ps("b1", fu(CM_L), delay=5.6), ps("b2", fu(sym(CM_L)), delay=5.6)),
   S("Zurück auf den Innenverteidiger", "Mit einem Kontakt legen sie zurück auf den Innenverteidiger. Und der Mann am Start? Läuft seinem Pass hinterher zum Pfosten, sein Partner rückt an den Start.",
     ps("b1", fu(POS["n4"]), delay=1.0), ps("b2", fu(POS["n5"]), delay=1.0),
     mv("n9", POS["n6"], delay=4.6), mv("n10", POS["n8"], delay=4.6),
     mv("n7", POS["n9"], delay=6.6), mv("n11", POS["n10"], delay=6.6)),
   S("Die Linie runter auf den Außen", "Jetzt löst sich der Außenverteidiger vom Dummy und geht breit. Der Innenverteidiger spielt ihn die Linie runter an, scharf und auf den Fuß, der weiter vom Dummy weg ist.",
     mv("n2", AV_L, delay=0.6), mv("n3", sym(AV_L), delay=0.6),
     ps("b1", fu(AV_L), delay=3.4), ps("b2", fu(sym(AV_L)), delay=3.4)),
   S("Zum Start gegenüber, alle rücken weiter", "Mit zwei Kontakten geht's quer übers Feld zum Start auf der anderen Seite. Dort beginnt der Nächste sofort von vorn. Und jeder läuft seinem Pass hinterher, eine Station weiter.",
     ps("b1", fu(POS["n10"]), delay=1.0), ps("b2", fu(POS["n9"]), delay=1.0),
     mv("n4", POS["n2"], delay=5.2), mv("n5", POS["n3"], delay=5.2),
     mv("n6", POS["n4"], delay=6.4), mv("n8", POS["n5"], delay=6.4),
     mv("n2", POS["n11"], delay=7.6), mv("n3", POS["n7"], delay=7.6))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Das Muster läuft andersherum, im Uhrzeigersinn.", "Andersherum im Kreis",
    "Das Muster läuft jetzt im Uhrzeigersinn. Der Mittelspieler löst sich zur anderen Seite, spielt den Außenverteidiger am anderen Dummy an, und der Ball geht über den Innenverteidiger zum Start gegenüber. So ändern sich alle Winkel, und jeder muss mit dem anderen Fuß annehmen und spielen. Auf der anderen Seite läuft der zweite Ball genauso.",
    sp(), [B("b1", *fu(POS["n9"]))] + ERSATZ,
    [S("Sechser löst sich zur anderen Seite", "Hier siehst du einen der zwei Bälle. Der Sechser löst sich diesmal zur anderen Seite vom Pfosten, und der Mann am Start spielt ihn an.",
       mv("n6", (52, 20), delay=2.4), ps("b1", fu((52, 20)), delay=4.4)),
     S("Auf den Außen am anderen Dummy", "Jetzt geht der Ball zum Außenverteidiger am anderen Dummy. Der löst sich breit, nimmt mit dem ersten Kontakt mit und spielt den Innenverteidiger an.",
       mv("n3", (55, 6), delay=0.4), ps("b1", fu((55, 6)), delay=1.4), ps("b1", fu(POS["n5"]), delay=5.6)),
     S("Über den Innenverteidiger zum Start", "Der Innenverteidiger spielt direkt weiter zum Start. Alle Winkel sind neu, also auch mal mit dem schwächeren Fuß.",
       ps("b1", fu(POS["n10"]), delay=0.8))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung: Jeder Pass wird zum Doppelpass.", "Jeder Pass ein Doppelpass",
    "Vor jedem Weiterspielen kommt ein Doppelpass. Der Passgeber spielt an, bekommt den Ball direkt zurück und spielt den Mitspieler noch einmal in die Bewegung. Das gibt doppelt so viele Ballkontakte. Gefragt sind kurze, scharfe Pässe und ein schnelles Lösen nach dem Abspiel.",
    sp(), [B("b1", *fu(POS["n9"]))] + ERSATZ,
    [S("Doppelpass mit dem Sechser", "Hier wieder nur ein Ball. Der Mann am Start spielt den Sechser am Pfosten an und bekommt den Ball direkt zurück. Der Sechser löst sich, und er spielt ihn noch einmal an.",
       ps("b1", fu(POS["n6"]), delay=1.0), ps("b1", fu(POS["n9"]), delay=3.4), mv("n6", CM_L, delay=4.6), ps("b1", fu(CM_L), delay=6.2)),
     S("Doppelpass mit dem Innenverteidiger", "Weiter zum Innenverteidiger. Der lässt den Ball direkt zum Sechser zurückprallen und bekommt ihn sofort wieder.",
       ps("b1", fu(POS["n4"]), delay=0.4), ps("b1", fu(CM_L), delay=3.4), ps("b1", fu(POS["n4"]), delay=5.2)),
     S("So geht es an jeder Station weiter", "Dann zum Außenverteidiger, wieder mit Doppelpass, und von dort zum Start gegenüber. Kurze, scharfe Pässe, und nach jedem Abspiel sofort lösen.",
       mv("n2", AV_L, delay=0.4), ps("b1", fu(AV_L), delay=1.6), ps("b1", fu(POS["n4"]), delay=3.8), ps("b1", fu(AV_L), delay=5.2),
       ps("b1", fu(POS["n10"]), after=True))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
