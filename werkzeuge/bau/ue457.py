import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 07-P14 (U18+, Woche 23 Phase 3). 11 gegen 11 auf dem ganzen Platz (65 x 100 m wie UE-319/UE-437), vier Zonen.
# GROSSFELD QUER (Vorbilder ue319.py, ue437.py): PDF (Angriff nach oben) im Uhrzeigersinn gedreht, nicht gespiegelt
# (PDF links = oben). Team Neon (PDF navy, 4-3-3) greift nach rechts an, Team Rot (PDF pink, 3-5-2) verteidigt rechts.
# Feld x 7-91, y 3-52, massstab "gross", echte Platzlinien, nur die Längen-Maßlinie. Zonengrenzen nach PDF-Skizze:
# rund 30 m vor dem Neon-Tor und rund 25 m (PDF 27 m) vor dem Rot-Tor (gestrichelt), dazu die Mittellinie = vier Zonen.
# Die beiden „freien Zonen“ (No Pressure Zones) außen im letzten Viertel als graue Zonen, etwa 18 m breit.
# Nummern: Neon wie im PDF (passt zur Position: 6 Sechser, 8/10 Achter und Zehner, 7/11 Flügel, 9 Neuner).
# Rot = PDF-Nummer plus zehn (Innenverteidiger 14, 15, 16; Schienenspieler 12, 13; Sechser 18; Mittelfeld 17, 21;
# Spitzen 19, 20), im Text nur über die Rolle angesprochen. Beide Torhüter neutral (k1, k2).
# Ein Trainer, unten an der Seitenlinie in der Hälfte von Neon (im PDF an der Mittellinie links): er spielt den
# Innenverteidiger an statt den Außenverteidiger. Der Aufbau ist gekürzt: Rückpass zum Torwart, Verlagerung, Pass in den
# Sechser (im PDF läuft der Ball über die ganze Kette).
# Ablauf nach PDF, Ton und Video: Phase 1 sechs gegen vier bis zum Sechser, Phase 2 der Sechser dribbelt in die Überzahl
# und der Flügel wird in der freien Zone freigespielt, Phase 3 Flanke und Abschluss im Strafraum.
# Wertung ergänzt: Treffer von Rot nach dem Konter gibt einen Punkt für Rot (im Original nur der Konter genannt).
# Gegenpressing und Konter von Rot stehen nur in organisation und coaching_points (im Video als Standbild, nicht ausgespielt).
# Fassungen: Progression 1 (ein Verteidiger darf in die freie Zone, der Flügel geht ins Dribbling) und Progression 2
# (die Schienenspieler von Rot fallen ins Mittelfeld zurück, Neon spielt durch die Mitte und dann hinter sie).
# Sichtkegel: Grundform keiner im Original (Text, Ton und Video geprüft). Progression 1 „attackers need to assess this
# space“ -> der Linksaußen schaut nach dem Dribbling in den Strafraum und legt zurück.
# Drehen: der Sechser dreht nach der Annahme auf (drehen). Kein Zweikampf ausgespielt (Pressing nur angedeutet).
# Keine Dublette: UE-437 (12-P14, Verteidigen), UE-319 (08-P14), UE-199 (Fünf gegen drei am Strafraum, kleines Feld).
FX0, FX1, FY0, FY1 = 7, 91, 3, 52
MX, MY = (FX0 + FX1) / 2, (FY0 + FY1) / 2
Z1, Z2 = 33, 68.5        # Zonengrenzen: rund 30 m vor dem Neon-Tor, rund 25 m vor dem Rot-Tor
T = P("T", "c", 24, 55.3, "T")
ERSATZ = [B("s1", 27.5, 55.8), B("s2", 30, 55.8)]
POS = {"k1": (12, 27.5), "n5": (30.5, 18), "n4": (30.5, 37), "n3": (41, 8), "n2": (40, 47.5), "n6": (48, 28),
       "n8": (60, 15.5), "n10": (60, 39.5), "n11": (66, 5), "n7": (66, 50), "n9": (66, 27.5),
       "r19": (42, 20.5), "r20": (41.5, 35.5), "r12": (48.5, 6), "r13": (49, 50), "r17": (54, 19), "r21": (54, 37),
       "r18": (60, 27.5), "r16": (72, 17.5), "r15": (72, 38), "r14": (78.5, 27.5), "k2": (86, 27.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, y=None):
    x, y = (POS[p] if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def zone(x, y, w, h): return {"type": "zone", "x": x, "y": y, "w": w, "h": h}
LINES = [zone(Z2, FY0, FX1 - Z2, 13.5), zone(Z2, FY1 - 13.5, FX1 - Z2, 13.5),
         rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1, dashed=False), {"type": "circle", "x": MX, "y": MY, "r": 6.5},
         rect(FX0, MY - 15.5, 14, 31), rect(FX1 - 14, MY - 15.5, 14, 31), rect(FX0, MY - 7, 4.6, 14), rect(FX1 - 4.6, MY - 7, 4.6, 14),
         line(Z1, FY0, Z1, FY1), line(Z2, FY0, Z2, FY1)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "100 m", "65 m")[:1]
S6 = (44, 27.5)      # dort holt sich der Sechser den Ball
D6 = (52.5, 27)      # bis dorthin dribbelt er
L11 = (76, 6.5)      # Linksaußen in der freien Zone

u = {"title": "Überzahl bis in den Strafraum", "code": "UE-457", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Torschuss", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 22, "players_max": 22,
 "field_size": "65 x 100 m",
 "description": "Elf gegen elf auf dem ganzen Platz, Team Neon im 4-3-3 gegen Team Rot im 3-5-2. Neon spielt sich Zone für Zone nach vorn und nutzt dabei jedes Mal die Überzahl: hinten bis zum Sechser, im Mittelfeld bis auf den Flügel, vorn mit Flanke und Abschluss. Außen im letzten Viertel liegen zwei freie Zonen, in denen kein Roter stören darf. Verliert Neon den Ball, wird sofort nachgesetzt.",
 "organisation": ["Aufbauen: Der ganze Platz mit zwei großen Toren. Zwei gestrichelte Linien, rund 30 Meter vor dem Tor von Neon und rund 25 Meter vor dem Tor von Rot, teilen ihn mit der Mittellinie in vier Zonen. Im letzten Viertel liegt außen auf jeder Seite eine freie Zone.",
  "Verteilen: Team Neon mit Torwart im 4-3-3, Team Rot mit Torwart im 3-5-2, also Dreierkette, zwei Schienenspieler, drei im Mittelfeld und zwei Spitzen. Der Trainer steht mit vielen Bällen an der Seitenlinie in der Hälfte von Neon.",
  "Ablauf: Der Trainer spielt den Innenverteidiger an. Hinten spielt Neon sechs gegen vier bis zum Sechser, höchstens ein Rückpass zum Torwart. Der Sechser dribbelt ins Mittelfeld, dort spielt Neon fünf gegen drei, bis ein Flügelspieler in der freien Zone frei ist. Er flankt, im Strafraum ist es vier gegen drei.",
  "Wertung: Jeder Treffer von Neon gibt einen Punkt für Team Neon. Erobert Rot den Ball, will Neon ihn in drei Sekunden zurück. Schafft Rot es heraus, kontert Rot erst mit vier, dann mit fünf Spielern und am Ende über den ganzen Platz. Ein Treffer von Rot gibt einen Punkt für Team Rot. Danach spielt der Trainer neu ein."],
 "organisation_show": ORG,
 "coaching_points": ["Schnell spielen, solange wir mehr sind", "Mit Tempo in den Strafraum", "Ball weg? Sofort drauf, drei Sekunden", "Doppelpass, um hinter die Kette zu kommen"],
 "materials": ["2 Großfeldtore", "Viele Bälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Überzahl bis in den Strafraum. Elf gegen elf auf dem ganzen Platz, Team Neon im Vier-drei-drei gegen Team Rot mit Dreierkette. Neon spielt Zone für Zone nach vorn und sucht jedes Mal die Überzahl. Außen vor dem roten Tor liegen zwei freie Zonen, da darf kein Roter rein.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", 24.6, 55.9)] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Trainer spielt ein, einmal zurück", "Der Trainer spielt den Innenverteidiger an. Hinten ist Neon sechs gegen vier in Überzahl. Einmal darf der Ball zurück zum Torwart. Der verlagert sofort auf den anderen Innenverteidiger.",
     ps("b1", fu("n4"), delay=0.4), mv("r20", [36.5, 33.5], delay=2.4), ps("b1", fu("k1"), delay=4.6), ps("b1", fu("n5"), delay=7.6)),
   S("Der Sechser fällt rein und ist frei", "Die rote Spitze läuft an und macht den Weg nach außen zu. Der Sechser lässt sich zwischen die beiden Spitzen fallen. Da ist er frei, und der Ball kommt flach in seinen Fuß.",
     mv("r19", [35.5, 13], delay=0.4), mv("n6", list(S6), delay=3.4), ps("b1", fu(S6), delay=6.6)),
   S("Aufdrehen und ins Mittelfeld dribbeln", "Jetzt dreht er auf und dribbelt in die nächste Zone. Hier sind es fünf gegen drei. Der Achter bietet sich außen an, und der Ball geht zu ihm.",
     drehen("n6", [56, 27.5], delay=0.3), dr("n6", "b1", list(D6), delay=1.2), mv("r18", [57.5, 30], delay=2.2), mv("n8", [61, 12.5], delay=3.6),
     ps("b1", fu(61, 12.5), delay=5.8)),
   S("Linksaußen startet in die freie Zone", "Sofort startet der Linksaußen die Linie runter in die freie Zone. Der Achter spielt ihn in den Lauf. Da stört ihn keiner, er hat Zeit für die Flanke.",
     mv("n11", list(L11), delay=0.3), ps("b1", fu(L11), delay=2.6)),
   S("Flanke, vier gegen drei: Punkt", "Im Strafraum ist es jetzt vier gegen drei. Der Neuner geht an den ersten Pfosten, der Zehner an den zweiten. Die Flanke kommt hoch an den zweiten Pfosten, und der Zehner köpft ein. Das gibt einen Punkt für Team Neon. Danach spielt der Trainer den nächsten Ball zum Innenverteidiger.",
     mv("n9", [81, 20], delay=0.6), mv("n10", [83, 34], delay=1.4), mv("n7", [78, 44], delay=1.4), mv("n8", [73, 23], delay=1.8),
     mv("r16", [85, 17], delay=1.0), mv("r14", [78, 31], delay=1.6), mv("r15", [80, 40], delay=1.6),
     ps("b1", fu(83, 34), delay=6.0), ps("b1", [90.5, 29.5], delay=9.0))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Ein Verteidiger von Rot darf jetzt in die freie Zone und den Flügel stören.", "Verteidiger presst außen",
    "Jetzt darf ein roter Verteidiger in die freie Zone und den Ball führenden Flügelspieler angreifen. Neon muss schneller spielen. Der Flügelspieler geht ins Dribbling und zieht nach innen. Dadurch fehlt Rot ein Mann in der Mitte, und im Strafraum wird Platz frei.",
    sp(), [B("b1", *fu("n8"))] + ERSATZ,
    [S("Pass auf den Flügel, Rot kommt raus", "Der Achter spielt den Linksaußen in der freien Zone an. Aber jetzt kommt ein Innenverteidiger von Rot raus und greift ihn an.",
       mv("n11", list(L11), delay=0.3), ps("b1", fu(L11), delay=1.6), mv("r16", [79.5, 7.5], delay=3.4)),
     S("Ins Dribbling, nach innen vorbei", "Er nimmt das Duell an. Mit Tempo zieht er innen vorbei in den Strafraum. Der Torwart geht an den ersten Pfosten, und der Neuner läuft in die Lücke.",
       dr("n11", "b1", [76.5, 13], delay=0.4), dr("n11", "b1", [81, 16], after=True), mv("k2", [87.5, 24], delay=2.6),
       mv("r14", [85.5, 23.5], delay=2.8), mv("n9", [78.5, 26], delay=3.0)),
     S("Kopf hoch, zurücklegen: Punkt", "Kopf hoch, im Rückraum ist der Neuner frei. Er legt flach zurück, und der Neuner schiebt ein. Punkt für Team Neon.",
       bl("n11", fu(78.5, 26), delay=0.3), ps("b1", fu(78.5, 26), after=True), ps("b1", [90.5, 29.5], delay=3.4))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung: Die Schienenspieler von Rot fallen jetzt ins Mittelfeld zurück, wie im Spiel.", "Rot macht außen früh zu",
    "Die beiden Schienenspieler von Rot verteidigen jetzt im Mittelfeld mit. Außen ist es früh eng, Neon muss die Lücken zwischen den Linien finden. Rückt Rot in der Mitte zusammen, ist hinter dem Schienenspieler wieder Platz für den Flügel.",
    sp(r12=(58, 4), r13=(58, 51)), [B("b1", *fu("n6"))] + ERSATZ,
    [S("Außen zu, der Zehner zwischen den Linien", "Außen stehen jetzt die Schienenspieler. Also geht's durch die Mitte. Der Zehner löst sich zwischen die Linien und bekommt den Ball vom Sechser.",
       mv("n10", [65, 35], delay=2.6), ps("b1", fu(65, 35), delay=5.4)),
     S("Rot rückt rein, der Flügel startet", "Rot zieht sich zusammen. Ein Innenverteidiger kommt raus, der Schienenspieler rückt nach innen. Genau das ist das Zeichen für den Rechtsaußen. Er startet hinter den Schienenspieler.",
       mv("r15", [69.5, 32], delay=0.4), mv("r13", [61.5, 44], delay=1.6), mv("n7", [80, 47], delay=5.0)),
     S("Steil in den Lauf und quer: Punkt", "Der Zehner spielt ihn steil. Der Torwart geht mit rüber. Der Rechtsaußen legt quer zum Neuner, und der schiebt ein. Punkt für Team Neon.",
       ps("b1", fu(80, 47), delay=0.4), mv("k2", [87.5, 34], delay=1.6), mv("n9", [75, 30.5], delay=1.2), mv("n9", [83, 32], after=True),
       ps("b1", fu(83, 32), after=True), ps("b1", [90.5, 25.5], after=True))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
