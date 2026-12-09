import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# PS-116 (U18+, Woche 1 Pre-Season). 24 x 36 Yards = 22 x 33 m (gerundet 20 x 35 m): vier Eckfelder von 12 x 12 Yards,
# dazwischen ein Streifen mit sechs Stangen und einem Dummy in der Mitte.
# LANGES FELD QUER (Verhältnis 1,5; Vorbild ue317.py): Das PDF steht hochkant, hier um 90 Grad im Uhrzeigersinn gedreht
# (nicht gespiegelt). Feld x 9-89, y 4-51, Eckfelder links und rechts, der Parcours als Reihe von oben nach unten bei x 49.
# VIER TEAMS, ABER NUR DREI FARBEN AUF DER TAFEL (wie ue379.py, ue354.py, ue327.py: nicht alles zeigen, Rest im Text):
# Zwanzig Figuren halten in vier Feldern keinen 3D-Abstand, und ein viertes Team hätte keine eigene Farbe. Gezeigt werden
# darum nur die zwei unteren Felder, an denen man den ganzen Ablauf sieht (im Video die rechte Seite, 0:09-0:31):
# PDF hellblau -> Team Neon (2, 3, 4, 5 im eigenen Feld unten links, die 9 presst im nächsten Feld), PDF pink -> Team Rot
# im Feld unten rechts (neu nummeriert 6, 7, 8, 10, weil die Nummern doppelt sind; sein fünfter Mann presst oben rechts und
# ist nur im Text). Der Verteidiger im Feld von Neon kommt vom dritten Team (PDF navy): neutrale Figur mit der 13.
# Die zwei oberen Felder (drittes und viertes Team) bleiben leer und stehen nur im Text; die drei oberen Stangen sind gezeichnet.
# Farbige Zonen für die zwei gezeigten Felder (neon / orange), damit man sieht, wer wo zu Hause ist.
# Stangen in einer geraden Reihe mit gleichem Abstand (im PDF leicht versetzt), damit der Slalom klar zu sehen ist.
# Ein Trainer statt zwei, unten an der Seitenlinie (rechts neben der Stangenreihe, damit er in 3D keine Stange verdeckt).
# Ablauf nach PDF, Ton und Video: Ballverlust -> Sprint durch die drei Stangen der eigenen Seite, um den Dummy, ins nächste
# Feld; der abgelöste Verteidiger läuft außen zurück. Annahmen: Nach dem Ballgewinn gibt der Verteidiger den Ball zurück
# (im Original offen), Durchgänge von etwa drei Minuten (im Original keine Zeit). Keine Wertung im Original: Ziel statt Punkte.
# Fassungen: PDF Key Coaching Point (Umgebung im Blick, schnell zurück ins eigene Feld) und Progression (Verteidiger
# dribbelt den eroberten Ball aus dem Feld, dann läuft das ganze Team durch den Parcours; sofort nachsetzen).
# Sichtkegel: Text und Ton „scan … the wider practice area“; im Video (0:20-0:24) ist der Kegel beim Verteidiger
# eingezeichnet, der die Ablösung kommen sieht. Nach der Sichtkegel-Regel (nur wer danach selbst passt) liegt er hier beim
# Ballführenden von Team Rot: Er sieht den neuen Verteidiger aus der Mitte kommen und spielt dann von ihm weg.
# Zweikampf: abnehmen() beim Ballverlust in der Grundform (ohne to) und in der Steigerung (mit to, raus aus dem Feld).
# Keine Dublette: kein bestehendes Rondo mit vier Eckfeldern und Parcours (UE-313 hat drei Rondos ohne Parcours).
FX0, FX1, FY0, FY1 = 9, 89, 4, 51
XA, XB, YM = 35.7, 62.3, 27.5  # Grenzen der Eckfelder
SX = 49  # Reihe der Stangen
T = P("T", "c", 57, 55.3, "T")  # unten an der Seitenlinie
ERSATZ = [B("s1", 60.5, 55.8), B("s2", 63, 55.8)]
POS = {"n2": (13, 31.5), "n3": (32, 30.5), "n4": (31.5, 47.5), "n5": (12, 47.5), "t13": (22, 39),
       "r6": (66, 31), "r7": (85.5, 31.5), "r8": (85, 47.5), "r10": (66.5, 46.5), "n9": (76, 39.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, {"n": "a", "r": "b", "t": "t"}[i[0]], x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None, **k):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = (k.get(i_or_x) or POS[i_or_x]) if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0),
         {"type": "zone", "x": FX0, "y": YM, "w": round(XA - FX0, 1), "h": FY1 - YM},
         {"type": "zone", "x": XB, "y": YM, "w": round(FX1 - XB, 1), "h": FY1 - YM, "color": "orange"},
         line(XA, FY0, XA, FY1), line(XB, FY0, XB, FY1), line(FX0, YM, FX1, YM)]
CONES = [C(SX, y, shape="stange") for y in (9, 15, 21)] + [C(SX, YM, shape="dummy")] + [C(SX, y, shape="stange") for y in (34, 40, 46)]
DIMS = dims(FX0, FX1, FY0, FY1, "35 m", "20 m", rx=94)
# Slalom von außen nach innen: links an der unteren Stange vorbei, rechts an der mittleren, links an der oberen, dann zum Dummy
SL = [[45.5, 46], [52.5, 40], [45.5, 34], [44.5, 28.5]]
RUND = [[49, 22.5], [54, 27.5]]  # über den Dummy hinweg auf die andere Seite
def kette(who, punkte, delay=None):
    return [mv(who, punkte[0], delay=delay)] + [mv(who, p, after=True) for p in punkte[1:]]
HEIM = [[72, 49.6], [37, 49.6], [31.5, 47.5]]  # außen an der Seitenlinie zurück ins eigene Feld

u = {"title": "Vier Rondos, ein Parcours", "code": "UE-420", "kind": "Übungsform",
 "focuses": ["Passspiel", "Umschalten", "Kondition"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "tags": ["Vorbereitung"], "duration_minutes": 15, "players_min": 16, "players_max": 20,
 "field_size": "20 x 35 m",
 "description": "Vier Teams spielen in vier Eckfeldern Rondo, überall vier gegen eins. Jedes Team stellt den Verteidiger im nächsten Feld, immer reihum. Wer den Ball verliert, sprintet durch die Stangen und um den Dummy in der Mitte und löst im nächsten Feld den Verteidiger seines Teams ab. Der Abgelöste sprintet zurück, bis dahin spielen seine Mitspieler mit einem weniger.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 35 Metern in drei gleich breite Streifen teilen. Die beiden äußeren Streifen halbieren, das ergibt vier Eckfelder. Im mittleren Streifen stehen sechs Stangen in einer Reihe, genau in der Mitte steht ein Dummy.",
  "Verteilen: Vier Teams mit je fünf Spielern, in jedem Eckfeld eins. Vier halten den Ball, der fünfte presst als Verteidiger im nächsten Feld, immer reihum. Die Tafel zeigt zwei Felder mit Team Neon und Team Rot, in den anderen beiden spielen das dritte und das vierte Team genauso. Der Trainer steht mit Bällen am Rand.",
  "Ablauf: In jedem Feld läuft der Ball vier gegen eins. Wer den Ball verliert, sprintet im Slalom durch die drei Stangen auf seiner Seite, um den Dummy und weiter ins nächste Feld. Dort löst er den Verteidiger seines Teams ab, und der sprintet außen zurück ins eigene Feld.",
  "Wechsel: Punkte gibt es keine, jedes Team hält den Ball so lange wie möglich. Der Verteidiger bleibt im fremden Feld, bis ihn ein Mitspieler ablöst. Nach etwa drei Minuten gibt es eine kurze Pause."],
 "organisation_show": ORG,
 "coaching_points": ["Ball weg? Sofort lossprinten", "Offen stehen, mit dem hinteren Fuß annehmen", "Als Verteidiger eine Seite zumachen und draufgehen", "Laut ansagen, wenn die Ablösung kommt"],
 "materials": ["6 Stangen", "1 Dummy", "Viele Bälle", "Leibchen in vier Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Vier Rondos, ein Parcours. Vier Teams, vier Felder, überall vier gegen eins. Wer den Ball verliert, sprintet durch die Stangen, um den Dummy und presst danach im nächsten Feld. Hier siehst du zwei der vier Felder, in den anderen beiden läuft es genauso.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n2")), B("b2", *fu("r8"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde), damit Bild und Satz zusammenpassen
   S("Vier gegen eins, der Ball läuft", "Team Neon hält im eigenen Feld den Ball. Vier gegen einen, der Verteidiger kommt vom dritten Team. Gegenüber spielt Team Rot, und dort presst der fünfte Mann von Neon. In beiden Feldern läuft der Ball, die Verteidiger jagen hinterher.",
     ps("b1", fu("n3"), delay=0.6), mv("t13", [26, 34.5], delay=3.0), ps("b2", fu("r7"), delay=6.2), mv("n9", [80.5, 36], delay=7.6),
     ps("b1", fu("n4"), delay=10.2), mv("t13", [28.5, 43], delay=10.5), ps("b2", fu("r6"), delay=11.0), mv("n9", [71.5, 35], delay=11.3)),
   S("Zu lange am Ball: Ball weg", "Jetzt aufs Feld von Neon schauen. Der Mann in der Ecke braucht zu lange. Der Verteidiger geht drauf und nimmt ihm den Ball ab.",
     abnehmen("t13", "b1", delay=4.4)),
   S("Sofort raus und durch die Stangen", "Ball verloren heißt: sofort los. Raus aus dem Feld und im Slalom durch die drei Stangen bis zum Dummy. Der Verteidiger gibt den Ball zurück, und Neon spielt so lange zu dritt weiter.",
     *kette("n4", SL, delay=0.8), ps("b1", fu("n5"), delay=6.4), mv("t13", [20, 43], delay=6.9), ps("b1", fu("n2"), delay=8.4), mv("t13", [17, 37.5], delay=8.7),
     ps("b2", fu("r10"), delay=9.2), mv("n9", [71.5, 41.5], delay=9.5)),
   S("Um den Dummy, rein ins nächste Feld", "Einmal um den Dummy, dann rein ins Feld von Rot. Da presst er jetzt für sein Team. Der alte Verteidiger sieht die Ablösung und sprintet außen zurück ins eigene Feld.",
     *kette("n4", RUND + [[67, 38]], delay=0.3), ps("b2", fu("r8"), delay=3.2), mv("n4", [78, 42.5], delay=3.5),
     *kette("n9", HEIM, delay=5.2), ps("b1", fu("n3"), delay=7.6), mv("t13", [25, 35], delay=7.9)),
   S("Wieder komplett, weiter geht's", "Er ist zurück und kriegt gleich den Ball. Neon ist wieder komplett, vier gegen eins. Punkte gibt's keine, der Ball soll einfach so lange wie möglich im Team bleiben. Und wer ihn als Nächster verliert, sprintet los.",
     ps("b1", fu(31.5, 47.5), delay=0.8), mv("t13", [27.5, 41.5], delay=1.2), ps("b1", fu("n5"), delay=3.4), mv("t13", [20.5, 44], delay=3.7),
     ps("b2", fu("r7"), delay=5.0), mv("n4", [80.5, 36.5], delay=5.3), ps("b1", fu("n2"), delay=6.4), mv("t13", [17.5, 38], delay=6.7),
     ps("b2", fu("r6"), delay=8.2), mv("n4", [72, 34.5], delay=8.5), ps("b1", fu("n3"), delay=10.2), mv("t13", [25.5, 34.5], delay=10.5))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Kopf hoch, auch über das eigene Feld hinaus.", "Kopf hoch, wer kommt rein?",
    "Der Blick auf den Ball reicht im Rondo nicht. Wer den Kopf hochnimmt, sieht früh, dass aus der Mitte ein neuer Verteidiger kommt, und spielt von ihm weg. Für den Verteidiger gilt das auch. Kommt die Ablösung, sprintet er sofort zurück, denn bis dahin fehlt er seinem Team.",
    sp(n4=(41, 31)), [B("b1", *fu("n2")), B("b2", *fu("r10"))] + ERSATZ,
    [S("Kopf hoch: Da kommt der Neue", "Team Rot hat den Ball in der Ecke. Kopf hoch! Aus der Mitte kommt schon der neue Verteidiger. Also weg von ihm, flach rüber auf die andere Seite.",
       mv("n9", [72, 42], delay=0.4), bl("r10", [56, 30.5], weite=50, dauer=2.8, delay=2.0), *kette("n4", RUND + [[62.5, 36.5]], delay=2.6),
       ps("b2", fu("r8"), delay=5.8)),
     S("Abgelöst? Vollgas zurück", "Der alte Verteidiger ist abgelöst. Kein Austraben, Vollgas außen zurück. Drüben spielen seine Mitspieler nur zu dritt. Er bietet sich in der freien Ecke an, und schon kommt der Ball.",
       mv("n4", [77.5, 43.5], delay=0.3), *kette("n9", HEIM, delay=2.0), ps("b2", fu("r7"), delay=3.0),
       ps("b1", fu("n5"), delay=4.8), mv("t13", [18.5, 42], delay=5.1), ps("b1", fu(31.5, 47.5), delay=8.8))]),
  V("Steigerung", "Und jetzt die Steigerung: Der Verteidiger dribbelt den eroberten Ball aus dem Feld.", "Ballgewinn und raus",
    "Erobert der Verteidiger den Ball, will er damit aus dem Feld dribbeln. Schafft er das, muss das ganze Team durch den Parcours. Wer den Ball verloren hat, presst danach im nächsten Feld. Also sofort nachsetzen, alle zusammen. Holt sich das Team den Ball noch im eigenen Feld zurück, geht es normal weiter.",
    sp(t13=(22, 41)), [B("b1", *fu("n4")), B("b2", *fu("r6"))] + ERSATZ,
    [S("Ball erobert, raus aus dem Feld", "Der Verteidiger nimmt dem Mann in der Ecke den Ball ab und dribbelt sofort raus aus dem Feld. Neon setzt nach. Zwei jagen hinterher, aber sie kommen zu spät.",
       abnehmen("t13", "b1", [25.5, 53.2], delay=2.0), mv("n5", [19.5, 49], delay=5.0), mv("n3", [30.5, 41], delay=5.2)),
     S("Das ganze Team durch die Stangen", "Der Ball ist draußen. Jetzt muss ganz Neon in den Parcours. Alle vier sprinten los und gehen im Slalom durch die Stangen. Vorneweg der, der den Ball verloren hat.",
       *kette("n4", SL, delay=3.0), *kette("n3", SL[:2] + [[46, 34.5]], delay=3.5), *kette("n5", [SL[0], [52.5, 40.5]], delay=3.9), mv("n2", [45, 46.5], delay=4.3),
       ps("b2", fu("r7"), delay=7.6), mv("n9", [79.5, 36.5], delay=7.9)),
     S("Einer presst, drei zurück ins Feld", "Am Dummy trennen sich die Wege. Der Erste läuft weiter ins Feld von Rot und löst dort den Verteidiger ab. Die anderen drei drehen am Dummy um und sprinten zurück. Der Verteidiger spielt ihnen den Ball wieder rein, und weiter geht's.",
       *kette("n4", RUND + [[67, 38]], delay=1.6), *kette("n9", HEIM, delay=4.4), *kette("n3", [SL[3], [13, 31.5]], delay=5.4),
       *kette("n5", [SL[2], [44.5, 29], [12, 47.5]], delay=5.7), *kette("n2", [SL[1], SL[2], [44.5, 29.5], [32, 30.5]], delay=6.0),
       ps("b1", fu("n5"), delay=10.6), mv("t13", [22, 42], delay=11.2))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
