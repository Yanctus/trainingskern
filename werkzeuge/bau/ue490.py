import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 03-P11 (U18+, Woche 42 Phase 6). Acht gegen acht auf drei Vierteln des Platzes in voller Breite (75 x 65 m), zwei große Tore.
# GROSSFELD QUER (Vorbild ue437.py): Feld x 7-91, y 3-52, massstab "gross", Strafräume und Torräume in echter Größe (ohne Bogen).
# Trainiert wird das verteidigende Team (PDF pink, 1-2-3-2) = Team Neon: verteidigt das Tor LINKS, Konter nach rechts.
# Gegenüber dem PDF (Tor von Neon unten) im Uhrzeigersinn gedreht, nicht gespiegelt (PDF links = oben).
# Linien: das verteidigte Drittel von Neon als farbige Zone (im PDF grau unterlegt), die Linie für den kontrollierten Einstieg
# im Drittel von Rot gestrichelt (im PDF „1 goal for controlled entry“), Mittellinie und Mittelkreis.
# NUMMERN: Neon wie im PDF (Innenverteidiger 4 und 5, Außen 3 und 2, Sechser 6, Zehner 10, Achter 8). Rot (PDF navy, 3-1-3)
# nach Rolle plus zehn: Dreierkette 12, 15, 13; Sechser 16 (PDF 4); vorn 17, 19, 21 (PDF 8, 9, 10). Torhüter neutral.
# Ein Trainer statt zwei: unten an der Seitenlinie in der Hälfte von Rot, er spielt den roten Innenverteidiger an (wie im PDF).
# Ablauf nach PDF und Ton: Neon fällt aus dem 2-3-2 in eine flache Viererkette mit drei davor, lenkt Rot auf eine Seite,
# schließt die Mitte, holt sich beim Pass in die Spitze den Ball und kontert.
# Wertung: Rot ein Punkt je Treffer (ergänzt); Neon ein Punkt, wenn es nach dem Ballgewinn mit Ball am Fuß über die gestrichelte
# Linie kommt (Original „1 goal for controlled entry“, als kontrolliertes Andribbeln gedeutet).
# Fassungen: Key Coaching Point (Gegner auf einer Seite festhalten, der ballnahe Innenverteidiger sichert, der Sechser schnappt
# zu) und Progression (jede Minute fehlt Neon ein anderer Spieler; hier der Achter; verzögern oder pressen).
# Sichtkegel: im Original kein Scannen (Text und Ton geprüft). Nach der Kegel-Regel ergänzt: der Balleroberer vor dem Pass.
# Zweikampf: abnehmen() in der Grundform (Innenverteidiger gegen den Neuner) und in der Steigerung (Außenverteidiger gegen den
# Flügel nach dem Doppeln); in der ersten Fassung ein abgefangener Pass (mv + ps).
# Keine Dublette: UE-417 (03-P14, elf gegen elf, nach außen lenken) ist die Elf-gegen-elf-Form, UE-098 (eigenes Drittel, kleiner).
FX0, FX1, FY0, FY1 = 7, 91, 3, 52
MX, MY = 49, 27.5
T = P("T", "c", 66, 55.3, "T")
ERSATZ = [B("s1", 69.5, 55.8), B("s2", 72, 55.8)]
POS = {"k1": (12.5, 27.5), "n4": (21.5, 19.5), "n5": (21.5, 35.5), "n3": (36, 8), "n6": (36, 27.5), "n2": (36, 47),
       "n10": (48, 18), "n8": (48, 37),
       "r19": (29, 27.5), "r17": (42, 6), "r21": (42, 49), "r16": (54, 27.5), "r12": (58, 8), "r13": (58, 47),
       "r15": (64, 27.5), "k2": (85, 27.5)}
# flache Vier-drei nach dem Zurückfallen
FLACH = dict(n3=(27.5, 9), n2=(27.5, 46), n10=(40, 16), n8=(40, 39), n6=(34.5, 27.5))
def sp(ohne=(), **k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:])
            for i, (x, y) in d.items() if i not in ohne] + [T]
def fu(p, y=None):
    x, y = (POS[p] if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def schau(who, a, b, weit=18, **k): return bl(who, [round(v, 1) for v in __import__("halbfeld").richt(a, b, weit)], **k)
LEX = 63      # Linie für den kontrollierten Einstieg
LINES = [{"type": "zone", "x": FX0, "y": FY0, "w": 28, "h": FY1 - FY0},
         rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1, dashed=False), {"type": "circle", "x": MX, "y": MY, "r": 7},
         rect(FX0, 12.3, 18.5, 30.4), rect(FX1 - 18.5, 12.3, 18.5, 30.4), rect(FX0, 20.6, 6.2, 13.8), rect(FX1 - 6.2, 20.6, 6.2, 13.8),
         line(LEX, FY0, LEX, FY1)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "75 m", "65 m")[:1]
EROB = (33, 22)        # dorthin geht der Innenverteidiger mit dem eroberten Ball
N10A = (50, 15.5)      # der Zehner startet nach vorn
# Fassung 1: Ball außen beim roten Rechtsaußen
V1 = dict(FLACH, r17=(36, 4.5), r19=(28, 24), r16=(46, 22), r21=(34, 49), r12=(52, 8), r13=(55, 46), r15=(62, 27.5))
FANG1 = (40, 17)
# Fassung 2: der Achter fehlt
V2 = dict(FLACH, r16=(46, 30), r21=(34, 49.5), r13=(55, 46), r17=(34, 4), r12=(53, 8), r19=(28.5, 22), r15=(62, 27.5))

u = {"title": "Acht gegen acht, Mitte dicht", "code": "UE-490", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 16, "players_max": 16,
 "field_size": "65 x 75 m",
 "description": "Acht gegen acht auf drei Vierteln des Platzes mit zwei großen Toren. Team Neon verteidigt im Zwei-drei-zwei und fällt beim Angriff von Rot in eine flache Viererkette mit drei Mittelfeldspielern davor. So bleibt die Mitte dicht, Rot muss nach außen. Kommt der Pass in die Spitze, schnappt Neon zu und kontert.",
 "organisation": ["Aufbauen: Drei Viertel des Platzes in voller Breite, also etwa 65 mal 75 Meter, mit zwei großen Toren. Das eigene Drittel von Team Neon ist markiert, im Drittel von Rot eine Linie quer über das Feld.",
  "Verteilen: Team Neon mit Torwart, zwei Innenverteidigern, einem Sechser, zwei Außen und zwei vorn. Team Rot mit Torwart, Dreierkette, Sechser und drei Angreifern. Der Trainer steht mit vielen Bällen an der Seitenlinie in der Hälfte von Rot.",
  "Ablauf: Der Trainer spielt Rot an, Rot greift an. Neon fällt zurück, die Außen gehen in die Kette, drei machen davor die Mitte zu. Neon lenkt Rot auf eine Seite, erobert den Ball und kontert sofort.",
  "Wertung: Ein Treffer von Rot gibt einen Punkt für Team Rot. Kommt Neon nach dem Ballgewinn mit dem Ball am Fuß über die Linie im Drittel von Rot, gibt das einen Punkt für Team Neon. Danach bringt der Trainer den nächsten Ball."],
 "organisation_show": ORG,
 "coaching_points": ["Kette und Mittelfeld eng zusammen", "Erst Mitte zu, dann zur Seite schieben", "Pass in die Spitze? Sofort drauf", "Nach dem Konter schnell zurück in die Form"],
 "materials": ["2 Großfeldtore", "Hütchen für die Linien", "Viele Bälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Acht gegen acht, Mitte dicht. Team Rot greift an, Team Neon verteidigt das eigene Drittel. Aus dem Zwei-drei-zwei wird eine flache Viererkette mit drei davor. Rot muss nach außen, und beim Pass in die Spitze holt sich Neon den Ball.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", 66.6, 55.9)] + ERSATZ,
  "steps": [
   S("Trainer spielt ein, Neon fällt zurück", "Der Trainer spielt den roten Innenverteidiger an. Sofort fällt Neon zurück. Die beiden Außen gehen in die Kette, davor machen drei die Mitte zu. Aus Zwei-drei-zwei wird eine flache Vier-drei.",
     ps("b1", fu("r15"), delay=0.4), mv("r16", [47, 27.5], delay=3.0), mv("n3", list(FLACH["n3"]), delay=4.4), mv("n2", list(FLACH["n2"]), delay=4.6),
     mv("n10", list(FLACH["n10"]), delay=6.8), mv("n8", list(FLACH["n8"]), delay=7.0), mv("n6", list(FLACH["n6"]), delay=7.2),
     mv("r17", [35, 5.5], delay=8.6), mv("r21", [35, 49.5], delay=8.8)),
   S("Ball auf den Flügel, Neon schiebt", "Durch die Mitte geht nichts. Also spielt Rot lang auf den Flügel. Neon schiebt zur Ballseite. Der Außenverteidiger geht drauf, der Achter macht den Weg nach innen zu.",
     ps("b1", fu(35, 49.5), delay=1.8), mv("n2", [31, 47.5], delay=4.2), mv("n8", [37.5, 41], delay=4.4), mv("n5", [23, 38], delay=4.8),
     mv("n6", [34, 31], delay=5.0), mv("n4", [22, 27], delay=5.2), mv("n3", [26, 18], delay=5.4), mv("n10", [40, 24], delay=5.6)),
   S("Pass in die Spitze, Ball erobert", "Bleibt nur der Pass nach innen auf den Neuner. Das ist das Zeichen. Der Sechser macht vorn zu, der Innenverteidiger geht von hinten drauf und nimmt ihm den Ball ab.",
     ps("b1", fu("r19"), delay=1.8), mv("n6", [32.5, 30], delay=4.0), abnehmen("n4", "b1", list(EROB), delay=5.6)),
   S("Konter, über die Linie: Punkt", "Kopf hoch, und sofort nach vorn. Der Zehner startet, kriegt den Ball und geht mit Tempo über die Linie. Das gibt einen Punkt für Team Neon. Danach bringt der Trainer den nächsten Ball zu Rot.",
     schau("n4", EROB, N10A, delay=0.3), mv("n10", list(N10A), delay=1.0), ps("b1", fu(N10A), delay=2.2),
     dr("n10", "b1", [66, 14], delay=4.4))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Rot auf einer Seite festhalten und dann zuschnappen.", "Auf einer Seite festhalten",
    "Neon hält Rot auf der Seite fest. Der Außenverteidiger geht auf den Ballführenden, der Zehner stellt den Rückpass zu, der ballnahe Innenverteidiger bleibt eng am Neuner. Kommt der Pass nach innen, schnappt der Sechser zu und holt sich den Ball.",
    sp(**V1), [B("b1", *fu(V1["r17"]))] + ERSATZ,
    [S("Seite zu, Rückpass zu", "Rot hat den Ball außen. Unser Außenverteidiger geht drauf. Der Zehner stellt den Rückpass zu, und der Innenverteidiger klebt am Neuner. Der rote Sechser kommt kurz.",
       mv("n3", [31.5, 6.5], delay=1.4), mv("n10", [44, 9], delay=3.2), mv("n4", [24.5, 22], delay=5.4), mv("r16", [43.5, 20], delay=7.6)),
     S("Pass nach innen, Sechser schnappt zu", "Der Rote spielt nach innen. Darauf hat unser Sechser gewartet. Er geht in den Pass und hat den Ball.",
       ps("b1", fu(FANG1), delay=1.6), mv("n6", list(FANG1), delay=1.8))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die Steigerung: Jede Minute nimmt der Trainer einen anderen Spieler von Neon raus. Rot hat dann irgendwo einen Mann mehr.", "Einer fehlt, wer hilft?",
    "Der Trainer nimmt jede Minute einen anderen Spieler von Neon heraus. Rot hat so immer an einer anderen Stelle einen Mann mehr. Neon muss klären, wer verzögert und wer schiebt. Hier fehlt der Achter. Der Außenverteidiger stellt sich, wartet auf Hilfe, und erst dann gehen beide drauf.",
    sp(ohne=("n8",), **V2), [B("b1", *fu(V2["r16"]))] + ERSATZ,
    [S("Ohne Achter: Rot auf die freie Seite", "Der Achter ist draußen. Der rote Sechser spielt sofort auf den Flügel, wo der Achter fehlt. Der rote Außenverteidiger rückt mit nach.",
       ps("b1", fu(V2["r21"]), delay=2.6), mv("r13", [45, 47], delay=4.6)),
     S("Verzögern, bis Hilfe kommt", "Unser Außenverteidiger rennt nicht blind rein. Er stellt sich und verzögert. Jetzt schiebt der Sechser rüber, und der Innenverteidiger rückt nach.",
       mv("n2", [30, 47], delay=1.6), mv("n6", [33.5, 39], delay=3.6), mv("n5", [23, 38], delay=5.2)),
     S("Jetzt zu zweit: Ball erobert", "Jetzt sind sie zu zweit. Der Sechser macht innen zu, und der Außenverteidiger nimmt dem Roten den Ball ab.",
       mv("n6", [35, 44], delay=0.6), abnehmen("n2", "b1", [30, 42], delay=2.6))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
