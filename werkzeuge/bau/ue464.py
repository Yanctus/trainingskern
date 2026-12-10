import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 92-P9 (U18+, Woche 27 Phase 2). Feld 25 x 20 Yards (= 23 x 18 m, gerundet 25 x 18 m) mit einer Mittelzone von 5 Yards
# (im Text nur „schmal“). Langes Feld quer: PDF (Aufbau von unten nach oben) im Uhrzeigersinn gedreht, nicht gespiegelt
# (PDF links = oben). Team Neon baut von links nach rechts auf. Feld x 10-80, y 4-51 (waagrecht etwas gestreckt, damit die
# fünf Reihen Platz haben). Mittelzone x 38-52 gestrichelt.
# Teams: Ballbesitz (PDF gelb unten, pink in der Zone und oben) = Team Neon, die fünf Presser (PDF navy) = Team Rot.
# Nummern passend zur Sprache: Dreierkette 5, 4, 3 (im Text „der mittlere/äußere Innenverteidiger“), Doppelsechs 6 und 8,
# die beiden Zehner in der Zone 10 und 11 (im Text nur „Zehner“; zwei gleiche Nummern gehen nicht), die drei auf der anderen
# Seite 2, 7, 9 (nur „die drei drüben“). Rot plus zehn: Neuner 19 und Flügel 17, 21 pressen die Kette, 16 und 18 die Zehner.
# Ein Trainer statt zwei, unten an der Mittelzone. Positionen gegenüber dem PDF in Reihen gestaffelt (3D-Abstand).
# Ablauf nach PDF-Skizze und Ton: mittlerer Innenverteidiger -> Achter -> Sechser (löst sich) -> Zehner in der Tasche, der
# dreht auf und spielt auf die andere Seite. Danach gehen die Zehner rüber, Sechser und Achter werden Zehner, Rot läuft rüber.
# Wertung ergänzt (im Original nur „Dribbeln aus dem Feld = Tor“ für Rot): jede Verlagerung über einen Zehner ein Punkt für
# Neon, Rot dribbelt nach Ballgewinn aus dem Feld = Punkt für Rot. Gegenpressing nur in organisation und coaching_points.
# Fassungen: Szenario 1 aus Ton und PDF (Ablage über den Achter auf den freien äußeren Innenverteidiger, wenn der rote Flügel
# den mittleren presst) und PDF Key Coaching Point 2 (der Zehner weicht gegen das enge Pressing nach außen, Pass direkt die
# Linie entlang). Szenario 2 (Sechser kippt ab zur Viererkette) ist nicht gebaut (nur zwei Fassungen erlaubt).
# Sichtkegel: „No. 10s scan early to turn quickly“ -> Annehmen und Aufdrehen beim Zehner (Kegel zum Passgeber, nach der
# Annahme schwenkt er zum Ziel, dazu drehen). In Fassung 1 schaut der äußere Innenverteidiger vor dem Pass in die Tasche.
# Kein Zweikampf ausgespielt. Keine Dublette: UE-387, UE-391, UE-426 sind andere Formen.
FX0, FX1, FY0, FY1 = 10, 80, 4, 51
ZX0, ZX1 = 38, 52
T = P("T", "c", 45, 55.3, "T")
ERSATZ = [B("s1", 48.5, 55.8), B("s2", 51, 55.8)]
POS = {"n5": (12.5, 9), "n4": (12.5, 27.5), "n3": (12.5, 46), "n6": (29.4, 19), "n8": (29.4, 36),
       "n10": (46.5, 19), "n11": (46.5, 36), "n2": (60, 9), "n9": (70, 27.5), "n7": (60, 46),
       "r17": (21, 11.5), "r19": (21, 27.5), "r21": (21, 43.5), "r16": (37.8, 17), "r18": (37.8, 38)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p):
    x, y = POS[p] if isinstance(p, str) else p
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(ZX0, FY0, ZX0, FY1), line(ZX1, FY0, ZX1, FY1)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + [C(ZX0, FY0), C(ZX1, FY0), C(ZX0, FY1), C(ZX1, FY1)]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "18 m", rx=88)
SECHS = (32.5, 24)     # dort löst sich der Sechser
# Fassung 1: der rote Flügel presst den mittleren Innenverteidiger, der äußere ist frei
FL1 = (15, 34)
AUS1 = (19, 48.5)      # dorthin dribbelt der äußere Innenverteidiger an
R18 = (30, 37)         # dorthin rückt der rote Mittelfeldspieler raus
# Fassung 2: enges Pressing, der Zehner weicht nach außen
V2 = dict(r16=(37.8, 21), r18=(37.8, 37), n3=(12.5, 48))
ZA = (47, 48.5)

u = {"title": "Zwei Zehner zwischen den Linien", "code": "UE-464", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Passspiel", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 15, "players_max": 15,
 "field_size": "25 x 18 m",
 "description": "Aufbau aus der Dreierkette gegen fünf Presser. Team Neon spielt sich auf einer Seite frei und sucht einen der beiden Zehner in der schmalen Mittelzone. Der dreht auf und spielt auf die andere Seite, dort geht es weiter. Erobert Rot den Ball, will es aus dem Feld dribbeln, und Neon presst sofort nach.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 18 Metern. Quer durch die Mitte läuft eine schmale Mittelzone, so entstehen zwei gleich große Felder.",
  "Verteilen: Auf einer Seite stehen eine Dreierkette, Sechser und Achter von Team Neon, dazu die fünf Presser von Team Rot. In der Mittelzone warten zwei Zehner von Neon, auf der anderen Seite drei weitere Neon-Spieler. Der Trainer steht mit Bällen an der Mittelzone.",
  "Ablauf: Neon spielt um die fünf Roten herum und sucht einen Zehner in der Mittelzone. Der dreht auf und spielt auf die andere Seite. Die Zehner gehen mit rüber, zwei aus dem Aufbau werden die neuen Zehner, und Rot läuft rüber zum Pressen.",
  "Wertung: Jede Verlagerung über einen Zehner gibt einen Punkt für Team Neon. Erobert Rot den Ball und dribbelt aus dem Feld, gibt das einen Punkt für Team Rot. Nach einem Ballverlust presst Neon sofort gemeinsam nach. Geht der Ball ins Aus, bringt der Trainer einen neuen."],
 "organisation_show": ORG,
 "coaching_points": ["Früh schauen, dann sofort aufdrehen", "Presst der Flügel innen, ist außen frei", "Gegen enges Pressing breit werden", "Ball weg? Alle sofort nachpressen"],
 "materials": ["8 Hütchen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zwei Zehner zwischen den Linien. Team Neon baut aus der Dreierkette auf, fünf Rote pressen. In der Mittelzone warten zwei Zehner. Wer einen von ihnen findet, verlagert auf die andere Seite.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n4"))] + ERSATZ,
  "steps": [
   S("Der Neuner presst, Ball zum Achter", "Der mittlere Innenverteidiger hat den Ball. Der rote Neuner läuft ihn an, also geht der Ball flach zum Achter.",
     mv("r19", [17, 24.5], delay=0.4), ps("b1", fu("n8"), delay=3.6)),
   S("Der Sechser löst sich", "Der Sechser löst sich von seinem Gegenspieler und kommt in den freien Raum. Der Achter spielt ihn sofort an.",
     mv("n6", list(SECHS), delay=0.4), ps("b1", fu(SECHS), delay=3.8)),
   S("Der Zehner zeigt sich in der Tasche", "Der Zehner in der Mittelzone hat das kommen sehen. Er steht offen, und der Sechser spielt ihn zwischen den Linien an.",
     bl("n11", list(SECHS), delay=0.3), ps("b1", fu("n11"), delay=3.4)),
   S("Aufdrehen und rüber auf die andere Seite", "Mit der Annahme dreht er auf. Und sofort geht der Ball auf die andere Seite.",
     bl("n11", fu("n7"), von=fu(SECHS), dauer=1.3), drehen("n11", fu("n7"), delay=0.4), ps("b1", fu("n7"), after=True)),
   S("Verlagert: Punkt für Team Neon", "Der Ball ist drüben. Das gibt einen Punkt für Team Neon. Die Zehner gehen mit rüber, Sechser und Achter werden die neuen Zehner. Rot läuft hinterher, und drüben geht's weiter.",
     mv("n10", [57, 21], delay=2.4), mv("n11", [56, 34], delay=2.4), mv("n6", [45, 19], delay=4.4), mv("n8", [45, 32], delay=4.4),
     mv("r16", [63, 18], delay=6.2), mv("r18", [66, 38], delay=6.2), mv("r19", [35, 27], delay=6.4), mv("r17", [30, 10], delay=6.4), mv("r21", [30, 45], delay=6.4))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Presst der rote Flügel nach innen, ist der äußere Innenverteidiger frei.", "Ablage auf den Freien",
    "Läuft der rote Flügel den mittleren Innenverteidiger an, ist außen einer frei. Der Achter lässt den Ball auf ihn prallen. Der Freie dribbelt mit Blick nach vorn an und zieht den Roten aus der Mitte. Genau dann ist der Zehner frei, und der Ball geht in die Tasche.",
    sp(), [B("b1", *fu("n4"))] + ERSATZ,
    [S("Der Flügel presst innen", "Der rote Flügel läuft den mittleren Innenverteidiger an. Der spielt den Achter an.",
       mv("r21", list(FL1), delay=0.4), ps("b1", fu("n8"), delay=2.8)),
     S("Ablage auf den Freien außen", "Jetzt die Ablage. Der Achter lässt den Ball direkt auf den äußeren Innenverteidiger prallen. Der ist frei.",
       ps("b1", fu("n3"), delay=1.6)),
     S("Andribbeln, der Rote kommt raus", "Er dribbelt mit Blick nach vorn an. Der rote Mittelfeldspieler muss raus. Und damit lässt er den Zehner allein.",
       dr("n3", "b1", list(AUS1), delay=0.3), mv("r18", list(R18), delay=2.4)),
     S("Kopf hoch, Pass in die Tasche", "Kopf hoch, der Zehner ist frei. Der Ball geht flach in die Tasche.",
       bl("n3", [40, 41], delay=0.3), ps("b1", fu("n11"), after=True))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Pressen die Roten eng, weicht ein Zehner nach außen aus.", "Zehner weicht nach außen",
    "Machen die Roten die Mitte eng zu, kommt kein Pass in die Tasche. Dann geht ein Zehner nach außen, auf die Seite, die der Presser nicht sieht. Der äußere Innenverteidiger öffnet sich und spielt direkt die Linie entlang. So läuft der Ball um das Pressing herum.",
    sp(**V2), [B("b1", *fu("n4"))] + ERSATZ,
    [S("Rot macht die Mitte zu", "Die Roten stehen eng in der Mitte. Der mittlere Innenverteidiger spielt raus auf den äußeren.",
       ps("b1", fu(V2["n3"]), delay=2.2)),
     S("Der Zehner weicht aus, direkt an der Linie", "Der Zehner weicht nach außen aus, in den Rücken der Roten. Der Innenverteidiger spielt direkt die Linie entlang.",
       mv("n11", list(ZA), delay=0.4), ps("b1", fu(ZA), delay=3.4)),
     S("Annehmen, aufdrehen, rüber", "Der Zehner hat Platz, dreht auf und spielt auf die andere Seite.",
       bl("n11", fu("n7"), von=fu(V2["n3"]), dauer=1.3), drehen("n11", fu("n7"), gegen=True, delay=0.4), ps("b1", fu("n7"), after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
