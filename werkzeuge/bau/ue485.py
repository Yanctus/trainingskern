import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 18-P14 (U18+, Woche 39 Phase 2). Elf gegen elf zwischen den beiden Strafräumen: volle Breite, etwa 67 m lang (gerundet
# 65 x 65 m), die großen Tore stehen auf den Strafraumlinien, je ein Torwart.
# FELD QUER: PDF im Uhrzeigersinn gedreht (PDF unten = links, PDF links = oben), Feld x 15-83, y 4-52 (waagrecht etwas
# gestreckt), Tore links und rechts an den Feldenden, Mittellinie und Mittelkreis. Die Strafräume liegen hinter den Toren
# außerhalb des Felds und sind nicht gezeichnet (im Text genannt). massstab "gross" (22 Figuren), Figuren auf Spalten im
# Abstand von 6,5. Nur die Längen-Maßlinie.
# Teams: PDF pink (baut zuerst ohne Gegner auf, im 4-3-3) = Team Neon, greift nach rechts an. Nummern passend zur Sprache:
# Innenverteidiger 4 und 5 (im PDF 6 und 5), Sechser 6 (im PDF 4), Achter 8, Zehner 10, Außenverteidiger 3 (oben) und 2,
# vorn 11, 9, 7. PDF blau = Team Rot plus zehn: Kette 12, 15, 14, 13, Sechser 16 (PDF 4), Achter 18, Flügel 17 und 21,
# vorn 19 und 20. Torhüter neutral (k1 links, k2 rechts). Ein Trainer statt zwei, unten an der Seitenlinie in der Hälfte
# von Rot; er spielt Rot zum Konter an.
# Ablauf nach PDF, Ton und Video: Neon baut ohne Gegner auf, jeder Feldspieler muss einmal am Ball sein, dann Abschluss.
# Danach spielt der Trainer Rot an, Rot kontert, Neon verteidigt. Tor oder Ballverlust: wieder Neon ohne Gegner. Nach vier
# Aufbauten Rollen tauschen. In der Grundform sind nur einige der Pässe zu sehen („so geht's weiter, bis jeder dran war“).
# Wertung ergänzt: jeder Treffer ein Punkt für das Team, das trifft.
# Fassungen: Key Coaching Point 1 (Rot nutzt aus, dass Neon nach dem eigenen Angriff noch hoch steht: Pass in die Spitze,
# direkt in den Lauf des Flügels hinter den aufgerückten Außenverteidiger) und Key Coaching Point 2 (Neon im Aufbau:
# Außenverteidiger hinterläuft, Flanke, Abschluss). Rot steht in beiden Fassungen wie im PDF still bzw. ist Konterteam.
# Sichtkegel: Kein Sichtkegel im Original (Text, Ton und Video geprüft). Kein Zweikampf ausgespielt.
# Keine Dublette: UE-370 (Halbfeld, Aufbau gegen Konter), UE-437, UE-457 (Elf gegen elf mit anderer Aufgabe).
FX0, FX1, FY0, FY1 = 15, 83, 4, 52
MX, MY = 49, 28
T = P("T", "c", 56.5, 55.3, "T")
ERSATZ = [B("s1", 60, 55.8), B("s2", 62.5, 55.8)]
POS = {"k1": (19.5, 27.5), "n4": (30.5, 18), "n5": (30.5, 37), "r19": (37, 22), "r20": (37, 41),
       "n3": (43.5, 6), "n6": (43.5, 28), "n2": (43.5, 49.5), "r17": (50, 6.5), "n10": (50, 18), "n8": (50, 38.5), "r21": (50, 50),
       "r16": (56.5, 23), "r18": (56.5, 35), "n11": (63, 9), "n9": (63, 28.5), "n7": (63, 46),
       "r12": (69.5, 6), "r15": (69.5, 19), "r14": (69.5, 34), "r13": (69.5, 48), "k2": (80.5, 27.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, y=None, **k):
    x, y = ((k.get(p) or POS[p]) if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1, dashed=False), {"type": "circle", "x": MX, "y": MY, "r": 6.8}]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "65 m", "65 m")[:1]
# Coaching-Punkt 1: Neon steht nach dem eigenen Angriff hoch, der linke Außenverteidiger ist aufgerückt
V1 = dict(n3=(56.5, 6))
LAUF17 = (31, 9)
# Coaching-Punkt 2: Neon baut auf, Rot steht still mit enger Kette
V2 = dict(n3=(55.5, 4.5), n11=(62, 9), r17=(48.5, 6), r12=(68.5, 12.5), r15=(69.5, 24), r14=(69.5, 36), r13=(69.5, 48))
HINTER = (70, 4)
N9 = (75.5, 30)

u = {"title": "Jeder am Ball, dann Konter", "code": "UE-485", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Umschalten", "Passspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 22, "players_max": 22,
 "field_size": "65 x 65 m",
 "description": "Elf gegen elf zwischen den beiden Strafräumen, die Tore stehen auf den Strafraumlinien. Team Neon baut im Vier-drei-drei ohne Gegner auf, jeder Feldspieler muss einmal am Ball sein, dann wird abgeschlossen. Sofort spielt der Trainer Team Rot an, Rot kontert, und Neon muss verteidigen. Nach vier Aufbauten tauschen die Rollen.",
 "organisation": ["Aufbauen: Das Feld zwischen den beiden Strafräumen in voller Platzbreite, etwa 65 mal 65 Meter. Die großen Tore stehen auf den Strafraumlinien.",
  "Verteilen: Zwei Teams mit je zehn Feldspielern im Vier-drei-drei, in jedem Tor ein Torwart. Der Trainer steht mit Bällen an der Seitenlinie in der Hälfte von Rot.",
  "Ablauf: Neon baut über den Torwart auf, Rot bleibt dabei stehen. Erst wenn jeder Feldspieler von Neon am Ball war, darf Neon abschließen. Danach spielt der Trainer Rot an, Rot kontert, und Neon verteidigt. Fällt ein Tor oder geht der Ball verloren, baut Neon wieder ohne Gegner auf.",
  "Wertung: Jeder Treffer gibt einen Punkt für das Team, das trifft. Nach vier Aufbauten tauschen die Rollen, dann baut Rot ohne Gegner auf."],
 "organisation_show": ORG,
 "coaching_points": ["Im Aufbau jedes Mal etwas anderes probieren", "Breit stehen, gute Winkel anbieten", "Nach dem Abschluss sofort umschalten", "Laut reden, wer wen nimmt"],
 "materials": ["2 große Tore", "Hütchen für das Feld", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Jeder am Ball, dann Konter. Elf gegen elf zwischen den Strafräumen. Neon baut ohne Gegner auf, und jeder muss einmal am Ball sein. Nach dem Abschluss kontert Rot sofort, und Neon muss verteidigen.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(),
  "balls": [B("b1", *fu("k1")), B("b2", 57.1, 55.9)] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Torwart eröffnet, Rot steht still", "Der Torwart eröffnet auf den Innenverteidiger. Rot bleibt stehen und greift nicht ein. Der Innenverteidiger schiebt den Ball raus auf den Außenverteidiger.",
     ps("b1", fu("n4"), delay=0.4), ps("b1", fu("n3"), delay=5.8)),
   S("Durch die Mitte, jeder ist dran", "Jetzt durchs Mittelfeld. Zum Zehner, zurück auf den Sechser, rüber zum Achter. Jeder Feldspieler muss einmal am Ball gewesen sein.",
     ps("b1", fu("n10"), delay=0.6), ps("b1", fu("n6"), delay=2.6), ps("b1", fu("n8"), delay=4.4)),
   S("Alle waren dran, Abschluss: Punkt", "So geht's weiter, bis jeder dran war. Dann der Ball auf den Rechtsaußen, der legt quer auf den Neuner, und der schießt. Das gibt einen Punkt für Team Neon.",
     ps("b1", fu("n7"), delay=2.6), ps("b1", fu("n9"), delay=4.8), mv("k2", [80.5, 25], delay=6.4), ps("b1", [83.6, 31.5], delay=6.8)),
   S("Trainer spielt an, Rot kontert", "Sofort spielt der Trainer den roten Achter an. Jetzt darf Rot kontern, und Neon muss verteidigen. Der Achter spielt gleich raus auf den Flügel. Unser Achter läuft an, der Außenverteidiger rückt raus.",
     ps("b2", fu("r18"), delay=0.4), mv("n8", [53, 38], delay=3.4), ps("b2", fu("r21"), delay=5.6), mv("n2", [46, 44], delay=7.0)),
   S("Konter zum Abschluss: Punkt", "Der Flügel spielt innen auf die Spitze, die in den Raum startet. Ein Kontakt, Abschluss. Das gibt einen Punkt für Team Rot. Danach baut Neon wieder ohne Gegner auf.",
     mv("r20", [28, 44], delay=0.4), ps("b2", fu(28, 44), delay=1.4), mv("k1", [19.5, 33], delay=3.2), ps("b2", [14.4, 26], delay=3.6))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Steht Neon nach dem eigenen Angriff noch hoch, spielt Rot schnell und direkt in den freien Raum.", "Rot nutzt die Lücke",
    "Nach dem Abschluss steht Neon oft noch weit vorn, die Außenverteidiger sind aufgerückt. Genau das nutzt Rot. Mit wenigen schnellen Pässen durch die Linien und einem Lauf in den Rücken des Außenverteidigers ist Rot sofort frei vor dem Tor.",
    sp(**V1), [B("b1", 57.1, 55.9)] + ERSATZ,
    [S("Trainer spielt an, quer zum Sechser", "Neon hat gerade abgeschlossen, der Außenverteidiger steht noch weit vorn. Der Trainer spielt den roten Achter an, und der legt sofort quer zum Sechser.",
       ps("b1", fu("r18"), delay=3.4), ps("b1", fu("r16"), delay=6.4)),
     S("In die Spitze, direkt in den Lauf", "Flach auf die Spitze. Gleichzeitig startet der Flügel in den Rücken des Außenverteidigers. Die Spitze legt direkt in seinen Lauf.",
       ps("b1", fu("r19"), delay=0.4), mv("r17", list(LAUF17), delay=1.6), ps("b1", fu(*LAUF17), delay=4.6)),
     S("Nach innen und Abschluss: Punkt", "Der Flügel zieht nach innen und schließt ins lange Eck ab. Das gibt einen Punkt für Team Rot.",
       dr("r17", "b1", [23, 17], delay=0.4), mv("k1", [19.5, 21.5], delay=1.6), ps("b1", [14.4, 31], after=True))],
    dims=DIMS),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Im Aufbau hinterläuft der Außenverteidiger, und die Mitte greift die Flanke an.", "Hinterlaufen und Flanke",
    "Ohne Gegner kann Neon Abläufe wie im Spiel üben. Der Flügel zieht nach innen, der Außenverteidiger hinterläuft ihn außen und kriegt den Ball in den Lauf. Er flankt sofort, Neuner und Rechtsaußen gehen in den Strafraum. Wer zu früh startet, steht vor dem Ball.",
    sp(**V2), [B("b1", *fu("n10"))] + ERSATZ,
    [S("Flügel zieht rein, hinterlaufen", "Der Zehner spielt den Linksaußen an, der nach innen kommt. Außen hinterläuft ihn der Außenverteidiger mit Tempo.",
       ps("b1", fu("n11", **V2), delay=0.4), mv("n3", list(HINTER), delay=2.8)),
     S("In den Lauf, Flanke", "Der Linksaußen legt in den Lauf. Der Außenverteidiger flankt sofort. Neuner und Rechtsaußen starten in den Strafraum.",
       ps("b1", fu(*HINTER), delay=0.4), mv("n9", list(N9), delay=1.8), mv("n7", [76, 38], delay=2.0), ps("b1", fu(*N9), delay=3.8)),
     S("Kopfball: Punkt", "Der Neuner ist da und köpft ein. Das gibt einen Punkt für Team Neon.",
       ps("b1", [83.6, 33], delay=0.6))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
