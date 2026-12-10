import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 23-P10 (U18+, Woche 21 Phase 2). Acht gegen acht mit Torhütern auf 60 x 40 Yards (= 55 x 37 m, gerundet 55 x 35 m).
# LANGES FELD QUER (Vorbild ue317.py): Tore links und rechts, Feld x 9-89, y 4-51, nur die Längen-Maßlinie unten.
# Gegenüber dem PDF (Neon greift nach oben an) im Uhrzeigersinn gedreht, nicht gespiegelt: PDF links = Tafel oben.
# An beiden Seitenlinien in der Mitte eine Zone von 10 x 20 Yards (9 x 18 m), in die der Ball nicht darf; Spieler dürfen
# hinein. Gestrichelte Linien der Länge nach wie im PDF (Zonenkanten und Mitte).
# Trainiert wird Team 1 (PDF navy) = Team Neon im 1-1-3-3, Team Rot (PDF pink) verteidigt im 1-2-4-1.
# NUMMERN passend zur Fußballsprache: Neon Innenverteidiger 4 (PDF 16), zentraler Mittelfeldspieler 6 (PDF 8), die beiden
# äußeren Mittelfeldspieler 3 links und 2 rechts (PDF 21 und 17, im Text „der linke/rechte Mittelfeldspieler“), vorn
# Linksaußen 11 (PDF 7), Zehner 10 (PDF 10) und Rechtsaußen 7 (PDF 11). Rot nach Rolle plus zehn: Innenverteidiger 14 und 15
# (PDF 5 und 6), Sechser 16 und Achter 18 (PDF 4 und 8), außen 17 und 21 (PDF 2 und 3), Neuner 19 (PDF 10).
# Beide Torhüter neutral (k1, k2). Ein Trainer statt zwei, unten an der Seitenlinie.
# Positionen nach der PDF-Skizze, für den 3D-Abstand leicht verschoben.
# Ablauf nach PDF-Skizze und Video: Aufbau über den linken Mittelfeldspieler, der aus der Zone kommt, Pass durch die
# Mittelfeldreihe auf den Zehner zwischen den Linien, steil außen in den Lauf, Ablage und Abschluss.
# Wertung: jeder Treffer ein Punkt (im Original nicht genannt, ergänzt); die Fragen aus dem Ton (wie oft gelingt der direkte
# Pass um die Ecke, wie viele Vorlagen aus der Tiefe) als Zusatzaufgabe im Text.
# Fassungen: PDF Key Coaching Point 1 (zwischen den Linien anbieten, ein Verteidiger rückt raus, dahinter wird es frei) und
# Key Coaching Point 2 (ein Gegner springt drauf, direkter Pass um die Ecke).
# Sichtkegel: „Vision to see gaps“ und „stay alert to teammates' positioning“ im Original: Kegel beim Passgeber vor dem Pass
# durch die Reihe (Grundform, Fassung 1) und beim zentralen Mittelfeldspieler vor dem direkten Pass (Fassung 2).
# Kein Zweikampf. Keine Dublette: UE-290 (zwischen den Linien annehmen, Übungsform), keine andere Form mit Ballverbotszonen.
FX0, FX1, FY0, FY1 = 9, 89, 4, 51
MY = 27.5
T = P("T", "c", 24, 55.3, "T")
ERSATZ = [B("s1", 27.5, 55.8), B("s2", 30, 55.8)]
POS = {"k1": (12.7, 27.5), "n4": (24, 26.5), "n6": (41.5, 28.7), "n3": (39, 8), "n2": (40.5, 47),
       "n11": (64.5, 8.5), "n10": (64.5, 27.5), "n7": (64.5, 47.5),
       "r19": (32.8, 29.9), "r17": (47.5, 6), "r16": (56, 18), "r18": (52.5, 34), "r21": (49, 50),
       "r14": (73, 15), "r15": (73, 40), "k2": (86.7, 27.5)}
def team(i): return {"n": "a", "r": "b", "k": "t"}[i[0]]
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, team(i), x, y, "TW" if i[0] == "k" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, y=None):
    x, y = (POS[p] if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
ZL, ZR, ZB = 35.9, 62.1, 12.1          # Zonen: Länge x 35,9-62,1, Breite 12,1 (9 m)
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0),
         {"type": "zone", "x": ZL, "y": FY0, "w": round(ZR - ZL, 1), "h": ZB}, {"type": "zone", "x": ZL, "y": FY1 - ZB, "w": round(ZR - ZL, 1), "h": ZB},
         line(FX0, FY0 + ZB, FX1, FY0 + ZB), line(FX0, MY, FX1, MY), line(FX0, FY1 - ZB, FX1, FY1 - ZB)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "55 m", "35 m")[:1]
# Grundform
AB = (27, 13.5)        # dorthin kommt der linke Mittelfeldspieler aus der Zone
Z10 = (58, 27)         # dort bietet sich der Zehner zwischen den Linien an
LAUF7 = (80, 48)       # Lauf des Rechtsaußen hinter die Kette
LAUF10 = [(64, 36), (77, 37)]
# Fassung 1: der zentrale Mittelfeldspieler hat den Ball
Z10A = (60, 26)
LAUF11 = (80, 12)
# Fassung 2: der rechte Mittelfeldspieler hat den Ball, der rote Achter springt auf den Sechser
POS2 = dict(n2=(33, 46.5))
DRAUF = (44, 33)       # dorthin springt der rote Achter
Z10B = (61, 24)        # dort bietet sich der Zehner an

u = {"title": "Lücken finden, steil spielen", "code": "UE-456", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Passspiel", "Torschuss"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 16, "players_max": 16,
 "field_size": "35 x 55 m",
 "description": "Acht gegen acht mit Torhütern auf zwei große Tore. Team Neon greift im Eins-eins-drei-drei an, Team Rot verteidigt kompakt im Eins-zwei-vier-eins. An beiden Seiten liegt in der Mitte eine Zone, in die der Ball nicht darf, die Spieler aber schon. Neon sucht die Lücken in der roten Reihe und spielt den Pass, der die Abwehr aufreißt.",
 "organisation": ["Aufbauen: Ein Feld von 55 mal 35 Metern mit zwei großen Toren. An beiden Seitenlinien liegt in der Mitte eine Zone von 9 mal 18 Metern, in die der Ball nicht darf. Gestrichelte Linien teilen das Feld der Länge nach.",
  "Verteilen: Team Neon mit Torwart, einem Innenverteidiger, drei Mittelfeldspielern und drei Angreifern, die beiden äußeren Mittelfeldspieler starten in den Zonen. Team Rot mit Torwart, zwei Innenverteidigern, einer Viererreihe im Mittelfeld und einem Neuner. Der Trainer steht mit Bällen an der Seitenlinie.",
  "Ablauf: Neon baut vom Torwart aus auf und sucht den Pass durch die Reihen von Rot. Die Spieler dürfen in die Zonen laufen und ziehen so Gegner auseinander, der Ball darf dort nicht hin. Rot verteidigt und kontert nach Ballgewinn.",
  "Wertung: Jeder Treffer gibt einen Punkt für das Team, das trifft. Zusatzaufgabe für Neon: Wie oft gelingt der direkte Pass um die Ecke, und wie viele Vorlagen kommen aus der Tiefe? Nach jedem Angriff beginnt wieder der Torwart von Neon."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch, wo ist die Lücke?", "Zwischen den Linien anbieten", "Außen breit bleiben, Gegner auseinanderziehen", "Springt einer drauf? Direkt um die Ecke"],
 "materials": ["2 große Tore", "Hütchen für Feld und Zonen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Lücken finden, steil spielen. Acht gegen acht auf zwei große Tore. Team Neon greift an, Team Rot steht kompakt. In die Zonen an der Seite darf der Ball nicht, die Spieler schon. Neon sucht den Pass, der durch die Reihen von Rot geht.",
 "board": {"lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", *fu("k1"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Der Linke kommt aus der Zone", "Unser Torwart hat den Ball. Der linke Mittelfeldspieler kommt aus der Zone heraus und holt ihn sich ab. Hinter ihm bleibt die Zone leer, da darf der Ball eh nicht hin.",
     mv("n3", list(AB), delay=1.6), ps("b1", fu(AB), delay=4.4)),
   S("Kopf hoch, Pass durch die Reihe", "Vorn lässt sich der Zehner zwischen die Linien fallen. Der Linke nimmt den Kopf hoch und sieht die Lücke. Flach und scharf geht der Ball durch die rote Mittelfeldreihe.",
     mv("n10", list(Z10), delay=0.4), bl("n3", [45.3, 21.7], delay=3.0), ps("b1", fu(Z10), after=True)),
   S("Innenverteidiger rückt ein, steil außen", "Der rote Innenverteidiger rückt ein und macht die Mitte zu. Genau darauf hat unser Rechtsaußen gewartet. Er startet hinter die Kette, und der Zehner spielt ihn direkt an.",
     mv("r15", [70, 30], delay=0.6), mv("n7", list(LAUF7), delay=3.0), ps("b1", fu(LAUF7), delay=5.6)),
   S("Der Zehner geht mit, Ablage", "Der Zehner bleibt nicht stehen und läuft vors Tor nach. Der Torwart schiebt zum kurzen Pfosten. Der Rechtsaußen legt flach zurück.",
     mv("n10", list(LAUF10[0]), delay=0.4), mv("n10", list(LAUF10[1]), after=True), mv("k2", [87.5, 33], delay=3.0),
     ps("b1", fu(LAUF10[1]), delay=5.2)),
   S("Direkt ins lange Eck: Punkt", "Der Zehner schiebt direkt ins lange Eck. Das gibt einen Punkt für Team Neon. Danach beginnt wieder unser Torwart mit dem nächsten Ball.",
     ps("b1", [89.5, 23.5], delay=0.4))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Der Zehner bietet sich zwischen den Linien an, die Außen halten die Breite.", "Zwischen den Linien",
    "Die Angreifer stellen sich zwischen die Mittelfeldreihe und die Abwehr von Rot, genau in die Lücken. Die Flügelspieler bleiben breit, so stehen die roten Innenverteidiger weit auseinander. Kommt der Ball zum Zehner, muss einer von ihnen raus. Hinter ihm ist dann Platz für den nächsten Pass.",
    sp(), [B("b1", *fu("n6"))] + ERSATZ,
    [S("Der Zehner in der Lücke", "Der Sechser hat den Ball. Der Zehner lässt sich in die Lücke zwischen den Reihen fallen. Der Sechser sieht ihn und spielt flach hinein.",
       mv("n10", list(Z10A), delay=1.2), bl("n6", fu(Z10A), delay=3.4), ps("b1", fu(Z10A), after=True)),
     S("Der Innenverteidiger muss raus", "Jetzt muss ein roter Innenverteidiger raus auf den Zehner. Hinter ihm ist plötzlich Platz. Unser Linksaußen startet genau dort hinein.",
       mv("r14", [62, 19], delay=0.8), mv("n11", list(LAUF11), delay=3.6)),
     S("Steil in den Lauf: Punkt", "Der Zehner spielt den Ball steil in seinen Lauf. Der Linksaußen nimmt ihn mit und trifft ins kurze Eck. Das gibt einen Punkt für Team Neon.",
       ps("b1", fu(LAUF11), delay=0.6), ps("b1", [89.5, 23], delay=4.2))],
    dims=DIMS),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Springt ein Gegner drauf, geht der Ball direkt um die Ecke.", "Direkt um die Ecke",
    "Ein roter Mittelfeldspieler springt auf unseren Sechser, sobald der Pass zu ihm kommt. Der Sechser hat vorher schon geschaut, wo seine Leute stehen. Er nimmt den Ball nicht erst an, sondern spielt ihn mit dem ersten Kontakt schräg am Gegner vorbei zum Zehner. So ist das Pressing überspielt, und Neon bleibt im Tempo.",
    sp(**POS2), [B("b1", *fu(POS2["n2"]))] + ERSATZ,
    [S("Pass rein, der Rote springt drauf", "Vorn bietet sich der Zehner an. Der rechte Mittelfeldspieler spielt in die Mitte zum Sechser, und sofort springt der rote Achter auf ihn drauf.",
       mv("n10", list(Z10B), delay=0.4), bl("n6", fu(POS2["n2"]), delay=2.0), ps("b1", fu("n6"), after=True), mv("r18", list(DRAUF), delay=5.6)),
     S("Erster Kontakt um die Ecke", "Der Sechser hat vorher geschaut, wo der Zehner steht. Darum geht der Ball direkt weiter, schräg am Achter vorbei. Pressing überspielt.",
       bl("n6", fu(Z10B), von=fu(POS2["n2"]), dauer=1.3, delay=0.3), ps("b1", fu(Z10B), delay=4.4)),
     S("Der Zehner dreht auf", "Der Zehner nimmt den Ball mit dem Blick nach vorn an und dreht auf. Jetzt läuft Neon mit Tempo auf die rote Abwehr zu.",
       drehen("n10", [72, 26], delay=1.0), dr("n10", "b1", [66.5, 25.5], delay=2.6))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
