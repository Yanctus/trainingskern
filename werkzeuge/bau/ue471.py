import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 54-P9 (U18+, Woche 31 Phase 1). Vier gegen vier plus drei Springer auf 20 x 25 Yards = 18 x 23 m (gerundet 18 x 25 m),
# zwei Minitore an jedem Ende, das Feld in vier gleich große Viertel geteilt (Mittellinie und Längslinie gestrichelt).
# LANGES FELD QUER (Verhältnis 1,25, wie ue464.py quer gelegt, damit elf Figuren Platz haben): PDF im Uhrzeigersinn gedreht
# (nicht gespiegelt, PDF oben = rechts, PDF links = oben). Feld x 14-82, y 4-51 (waagrecht leicht gestreckt).
# PDF gelb (am Ball, je einer pro Viertel) -> Team Neon: hinten die Innenverteidiger 4 und 5 (im PDF 3 und 5), vorn Achter 8
# und Zehner 10. PDF navy (Springer 4, 6, 9) -> neutrale Springer (team t, Label F): hinten, Mitte, vorn.
# PDF pink -> Team Rot, plus zehn (12, 13 hinten, 18, 19 vorn), im Text nur über den Ort angesprochen.
# Ein Trainer statt zwei, unten an der Seitenlinie an der Mittellinie.
# Ablauf nach PDF-Skizze und Ton: mindestens fünf Pässe, dann über den Springer vorn kombinieren und ins Minitor. Pässe in der
# Grundform: hinterer Springer -> Innenverteidiger -> Springer Mitte -> anderer Innenverteidiger -> Achter -> Zehner, dann
# Springer vorn, Ablage, Abschluss (PDF-Skizze mit weniger Pässen, hier auf fünf aufgefüllt).
# Annahme: Erobert Rot den Ball, kontert es mit einem Springer auf die zwei Minitore hinter Neon (das Original sagt nur „mit
# dem Springer am Ende kombinieren“). Wertung: Treffer = Punkt (im Original „finish“).
# Fassungen: Key Coaching Point (Pressing anlocken, den Freien direkt oder über einen Springer finden) und Progression (zwei
# zusätzliche Längslinien, vier Bahnen; Passgeber und Empfänger stehen nie in derselben Bahn, Auslegung von „on different
# lines when receiving“).
# Sichtkegel: „Always scan for floaters“ und „awareness“: Zehner vor dem Pass auf den Springer vorn (Grundform), Springer in
# der Mitte vor dem Pass auf den Freien (Fassung 1), Achter vor dem Pass nach vorn (Fassung 2). Kein Zweikampf ausgespielt.
# Keine Dublette: UE-464 (Zehner in der Mittelzone), UE-391, UE-395 sind andere Formen.
FX0, FX1, FY0, FY1 = 14, 82, 4, 51
MX, MY = 48, 27.5
GY0, GY1 = 14.2, 40.8   # Minitore an jedem Ende
B0, B1 = 14.1, 40.9     # zusätzliche Längslinien in Fassung 2
T = P("T", "c", 48, 55.3, "T")
ERSATZ = [B("s1", 51.5, 55.8), B("s2", 54, 55.8)]
POS = {"f1": (14, 27.5), "n4": (31, 11), "n5": (31, 44), "r13": (22.5, 33), "r12": (39.5, 21), "f2": (48, 27.5),
       "r19": (56.5, 19), "r18": (56.5, 36), "n10": (65, 12), "n8": (65, 44), "f3": (82, 27.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, {"n": "a", "r": "b", "f": "t"}[i[0]], x, y, "F" if i[0] == "f" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None, **k):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = (k.get(i_or_x) or POS[i_or_x]) if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1), line(FX0, MY, FX1, MY)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0)
TORE = [{"x": FX0, "y": GY0, "side": "left"}, {"x": FX0, "y": GY1, "side": "left"},
        {"x": FX1, "y": GY0, "side": "right"}, {"x": FX1, "y": GY1, "side": "right"}]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "18 m")[:1]   # nur die Länge, rechts stehen Tore
N5 = (40, 39)          # dorthin schiebt der Innenverteidiger in seinem Viertel
N10 = (73.5, 16.5)     # dorthin startet der Zehner zum Abschluss
# Fassung 1: Pressing anlocken
V1 = dict(f1=(21, 27.5), r13=(39.5, 38), n4=(22.5, 11), r12=(39.5, 18))
F1v = (21, 27.5)
N4v = (35, 13)         # dorthin löst sich der Innenverteidiger, wenn sein Roter rausrückt
# Fassung 2: vier Bahnen
LINES2 = LINES + [line(FX0, B0, FX1, B0), line(FX0, B1, FX1, B1)]
V2 = dict(n4=(31, 8.5), n5=(31, 46), r12=(39.5, 24.5), r13=(22.5, 34.5), f2=(48, 20.5), r19=(56.5, 31), r18=(56.5, 47),
          n10=(65, 22), n8=(65, 46.5))
N8v = (70, 34)         # der Achter kommt in die innere Bahn

u = {"title": "Fünf Pässe, dann zum Springer", "code": "UE-471", "kind": "Spielform",
 "focuses": ["Passspiel", "Zusammenspiel", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 11, "players_max": 11,
 "field_size": "18 x 25 m",
 "description": "Vier gegen vier plus drei Springer auf einem kleinen Feld mit zwei Minitoren an jedem Ende. Team Neon hat in jedem Viertel einen Spieler, die Springer helfen hinten, in der Mitte und vorn. Nach mindestens fünf Pässen geht der Ball auf den Springer vorn, und mit ihm wird abgeschlossen. Erobert Rot den Ball, kontert es sofort mit einem Springer.",
 "organisation": ["Aufbauen: Ein Feld von 18 mal 25 Metern in vier gleich große Viertel teilen. An jedem Ende stehen zwei Minitore.",
  "Verteilen: Team Neon mit vier Spielern, je einer pro Viertel, hinten zwei Innenverteidiger, vorn Achter und Zehner. Team Rot mit vier Spielern, die überall pressen dürfen. Drei Springer, einer hinten auf der Grundlinie, einer in der Mitte, einer vorn. Der Trainer steht mit Bällen an der Seitenlinie.",
  "Ablauf: Neon bleibt in seinen Vierteln und spielt mit den Springern mindestens fünf Pässe. Danach darf der Ball auf den Springer vorn, und mit ihm wird kombiniert und abgeschlossen. Rot und die Springer bewegen sich frei.",
  "Wertung: Ein Treffer von Neon ins Minitor nach fünf Pässen gibt einen Punkt für Team Neon. Erobert Rot den Ball und trifft mit einem Springer schnell ins Minitor hinter Neon, gibt das einen Punkt für Team Rot. Danach bringt der Trainer den nächsten Ball zum hinteren Springer."],
 "organisation_show": ORG,
 "coaching_points": ["Rot anlocken, dann den Freien finden", "Breit und tief stehen, Passwege offen halten", "Kopf hoch, wo ist der Springer?", "Geduld, erst nach vorn, wenn es passt"],
 "materials": ["4 Minitore", "Hütchen für Feld und Viertel", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Fünf Pässe, dann zum Springer. Vier gegen vier, dazu drei Springer. Neon hat in jedem Viertel einen Spieler und braucht fünf Pässe. Erst dann geht der Ball auf den Springer vorn, und mit ihm geht's ins Minitor.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("f1"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Eins, zwei, drei: Der Ball läuft hinten", "Der hintere Springer eröffnet auf den Innenverteidiger. Der spielt in die Mitte zum Springer, und der verlagert gleich auf den anderen Innenverteidiger. Drei Pässe.",
     ps("b1", fu("n4"), delay=0.4), mv("r13", [27.5, 22], delay=1.6), ps("b1", fu("f2"), delay=3.4), mv("r12", [41, 31], delay=4.6),
     mv("n5", list(N5), delay=5.6), ps("b1", fu(*N5), delay=6.6)),
   S("Vier, fünf: Achter und Zehner", "Der Innenverteidiger spielt nach vorn auf den Achter. Der Rote kommt, also geht der Ball quer rüber zum Zehner. Das sind fünf.",
     ps("b1", fu("n8"), delay=0.6), mv("r18", [60, 40], delay=2.2), ps("b1", fu("n10"), delay=4.4)),
   S("Kopf hoch, auf den Springer vorn", "Jetzt darf der Springer vorn mitspielen. Der Zehner hebt den Kopf, spielt ihn an und startet sofort Richtung Minitor.",
     bl("n10", fu("f3"), delay=0.6), ps("b1", fu("f3"), after=True), mv("n10", list(N10), delay=0.4)),
   S("Ablage und rein: Punkt", "Der Springer legt direkt ab, und der Zehner schiebt ins Minitor. Das gibt einen Punkt für Team Neon. Danach bringt der Trainer den nächsten Ball zum hinteren Springer.",
     ps("b1", fu(*N10), delay=0.3), ps("b1", [82.8, 14.8], after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Rot anlocken und dann den Freien finden.", "Rot anlocken, Freien finden",
    "Neon spielt den Ball bewusst dorthin, wo ein Roter rausrücken muss. Geht er drauf, lässt er seinen Mann stehen. Der wird gefunden, direkt oder über einen Springer. Dafür muss jeder vorher schauen, wer gerade frei wird.",
    sp(**V1), [B("b1", *fu("n4", **V1))] + ERSATZ,
    [S("Ball zum Springer, der Rote geht drauf", "Der Innenverteidiger spielt zurück auf den hinteren Springer. Der Rote vor ihm geht mit und presst den Springer.",
       ps("b1", fu(*F1v), delay=0.4), mv("r12", [29.5, 21.5], delay=2.6)),
     S("Der Innenverteidiger ist frei", "Damit ist der Innenverteidiger frei. Er löst sich in seinem Viertel. Der Springer spielt in die Mitte, und der mittlere Springer schaut schon zu ihm.",
       mv("n4", list(N4v), delay=0.4), ps("b1", fu("f2"), delay=3.0), bl("f2", fu(*N4v), delay=6.0)),
     S("Über den Springer zum Freien", "Ein Kontakt, und der Ball ist beim Freien. Der Rote kommt zu spät, und Neon spielt in Ruhe nach vorn.",
       ps("b1", fu(*N4v), delay=0.3), mv("r12", [31, 18.5], delay=1.6), ps("b1", fu("n10"), delay=3.6))]),
  V("Steigerung", "Und jetzt die Steigerung: Zwei Linien mehr, jetzt gibt es vier Bahnen.", "Vier Bahnen, nie dieselbe",
    "Zwei zusätzliche Längslinien teilen das Feld in vier Bahnen. Wer den Ball bekommt, steht in einer anderen Bahn als der Passgeber. So stehen die Spieler breiter, die Passwinkel werden besser, und Rot kann nicht alle Wege auf einmal zumachen.",
    sp(**V2), [B("b1", *fu("n4", **V2))] + ERSATZ,
    [S("Bahn wechseln mit jedem Pass", "Der Innenverteidiger steht außen und spielt schräg in die Mitte zum Springer. Der legt auf den anderen Innenverteidiger, wieder eine andere Bahn.",
       ps("b1", fu("f2", **V2), delay=0.4), ps("b1", fu("n5", **V2), delay=3.8)),
     S("Der Achter kommt nach innen", "Der Achter kommt aus der äußeren Bahn nach innen. Der Innenverteidiger spielt ihn an, so geht der Pass nicht an der Linie entlang.",
       mv("n8", list(N8v), delay=0.4), ps("b1", fu(*N8v), delay=3.2)),
     S("Kopf hoch, auf den Springer vorn", "Kopf hoch. Der Springer vorn steht frei, und der Achter spielt ihn an.",
       bl("n8", fu("f3"), delay=0.3), ps("b1", fu("f3"), after=True))],
    lines=LINES2)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
