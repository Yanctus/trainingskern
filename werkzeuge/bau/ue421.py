import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# PS-54 (U18+, Woche 2 Pre-Season). 30 x 40 Yards = 27 x 37 m (gerundet 25 x 35 m).
# LANGES FELD QUER (Verhältnis 1,33; Vorbild ue317.py): Tore links und rechts, Team Neon greift nach rechts an. Feld x 14-84,
# y 7-50 (nicht ganz bis zum Tafelrand, weil außen um das Feld gelaufen wird: Laufbahn hinter den Toren bei x 5,5 und 92,5,
# an der oberen Seitenlinie bei y 2,5). Der Streifen fürs Eins-gegen-eins (im PDF rechts) liegt quer unten: y 38,5-50,
# mit je einem Minitor an den Enden und zwei Endzonen (gestrichelt). Breite des Streifens (etwa 7 m) und Tiefe der Endzonen
# (gut 4 m) sind aus der Skizze abgemessen, im Text des Originals stehen sie nicht.
# Teams: 5 gegen 5 plus zwei neutrale Torhüter (k1, k2). Im Original tragen die festen Gegenspieler dieselbe Nummer; hier
# Team Neon 4, 6, 7, 8, 9 und Team Rot jeweils plus zehn (14, 16, 17, 18, 19), der Partner ist der direkte Gegenspieler.
# Ein Trainer statt zwei: Er steht unten am Streifen und spielt den Ball fürs Duell ein. Im Hauptfeld geht es mit dem Torwart
# weiter, der den Treffer kassiert hat (im Original nicht geregelt, dort steht ein zweiter Trainer mit Bällen).
# Ablauf nach PDF, Ton und Video (0:12-0:44): Treffer im Hauptfeld -> Torschütze und sein fester Gegenspieler in den Streifen,
# Ball vom Trainer, Eins-gegen-eins aufs Minitor in Spielrichtung (wie im Video; die PDF-Skizze zeigt es zur anderen Seite),
# zehn Sekunden. Treffer im Minitor: Angreifer spielt wieder mit, Verteidiger läuft außen eine halbe Runde bis zum Hütchen
# an der Mitte der anderen Seitenlinie. Annahme: Trifft der Angreifer in zehn Sekunden nicht, läuft er selbst (Original offen).
# Fassungen: Key Coaching Point 1 (Treffer im Hauptfeld vor dem Ende des Duells: beide laufen, jeder um seine Hälfte) und
# Key Coaching Point 2 (drei Treffer: das andere Team läuft eine ganze Runde, dann ein bis zwei Minuten Pause).
# Sichtkegel: Text „Awareness to recognise overloads and take advantage of this space“; im Video nicht eingezeichnet. Aus dem
# Sinn: In der zweiten Fassung läuft ein Roter noch seine halbe Runde, der Achter schaut zum freien Neuner und spielt ihn an.
# Kein Zweikampf-Baustein (spitzeln/abnehmen): Im Duell setzt sich der Angreifer im Dribbling durch, es gibt keinen Ballgewinn.
FX0, FX1, FY0, FY1, KY = 14, 84, 7, 50, 38.5
GY, MINI = 22.8, 44.2
OBEN = 2.5  # Laufbahn außen an der oberen Seitenlinie
T = P("T", "c", 40, 55.3, "T")  # unten am Streifen
ERSATZ = [B("s1", 36.5, 55.8), B("s2", 34, 55.8)]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
POS = {"k1": (16.5, GY), "k2": (81.5, GY),
       "n4": (24.8, 22), "r14": (33.1, 25), "n6": (41.4, 13), "n8": (41.4, 31), "r16": (49.7, 14), "r18": (49.7, 29.5),
       "n7": (58, 9.5), "n9": (58, 26), "r17": (66.3, 11.5), "r19": (66.3, 27.5)}
# Fassung 1: Duell läuft im Streifen, Team Rot hat im Hauptfeld den Ball
POS1 = {"k1": (16.5, GY), "k2": (81.5, GY),
        "n4": (24.8, 20), "r14": (33.1, 15), "n6": (41.4, 17.5), "n8": (36.5, 33.5), "r16": (49.7, 16), "r18": (45, 33.2),
        "n7": (58, 20), "r17": (66.3, 12), "n9": (53.5, 45), "r19": (62, 44.5)}
# Fassung 2: der rote Gegenspieler des Neuners läuft außen noch seine halbe Runde
POS2 = {"k1": (16.5, GY), "k2": (81.5, GY),
        "n4": (24.8, 22), "r14": (33.1, 25), "n6": (41.4, 13), "n8": (41.4, 31), "r16": (49.7, 10.5), "r18": (49.7, 26.5),
        "n7": (58, 9.5), "n9": (60, 27.5), "r17": (66.3, 11.5), "r19": (78, OBEN)}
def sp(pos=POS):
    return [P(i, {"n": "a", "r": "b", "k": "t"}[i[0]], x, y, "TW" if i[0] == "k" else i[1:]) for i, (x, y) in pos.items()] + [T]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), {"type": "zone", "x": FX0, "y": KY, "w": FX1 - FX0, "h": FY1 - KY},
         line(FX0, KY, FX1, KY), line(22.5, KY, 22.5, FY1), line(75.5, KY, 75.5, FY1)]
TORE = [{"x": FX0, "y": GY, "side": "left", "size": "gross"}, {"x": FX1, "y": GY, "side": "right", "size": "gross"},
        {"x": FX0, "y": MINI, "side": "left"}, {"x": FX1, "y": MINI, "side": "right"}]
CONES = [C(49, 5), C(49, 52.3)]  # Wiedereinstieg: außen an der Mitte beider Längsseiten
# Nur die Länge als Maßlinie (rechts stehen Tore, dahinter wird gelaufen), die Breite steht in field_size
DIMS = dims(FX0, FX1, FY0, FY1, "35 m", "25 m")[:1]
def runde_rechts(who, ziel, delay=None):
    # aus dem Streifen über die Grundlinie neben dem Minitor, hinter dem großen Tor vorbei, oben außen bis zum Hütchen
    return [mv(who, [87, 48.5], delay=delay), mv(who, [92.5, 40], after=True), mv(who, [92.5, 8], after=True),
            mv(who, [88, OBEN], after=True), mv(who, [53.5, OBEN], after=True), mv(who, ziel, after=True)]
def runde_links(who, ziel, delay=None):
    return [mv(who, [30, 47], delay=delay), mv(who, [11.5, 48.5], after=True), mv(who, [5.5, 42], after=True), mv(who, [5.5, 8], after=True),
            mv(who, [10, OBEN], after=True), mv(who, [44.5, OBEN], after=True), mv(who, ziel, after=True)]

u = {"title": "Nach dem Treffer ins Duell", "code": "UE-421", "kind": "Spielform",
 "focuses": ["1 gegen 1", "Umschalten", "Kondition"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "tags": ["Vorbereitung"], "duration_minutes": 15, "players_min": 12, "players_max": 12,
 "field_size": "25 x 35 m",
 "description": "Fünf gegen fünf auf zwei große Tore, jeder hat einen festen Gegenspieler. Nach jedem Treffer sprintet der Torschütze in den Streifen neben dem Hauptfeld und spielt dort eins gegen eins aufs Minitor, sein Gegenspieler verteidigt. Wer das Duell verliert, läuft außen eine halbe Runde ums Feld, und drinnen fehlt er so lange. Nach drei Treffern läuft das unterlegene Team eine ganze Runde.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 35 Metern mit zwei großen Toren. An einer Längsseite ist ein Streifen von etwa 7 Metern Breite abgeteilt, an seinen beiden Enden steht ein Minitor. Vor jedem Minitor liegt eine Endzone, gut 4 Meter tief. Außen an der Mitte beider Längsseiten steht ein Hütchen.",
  "Verteilen: Team Neon und Team Rot spielen fünf gegen fünf, in jedem großen Tor steht ein Torwart. Jeder Feldspieler hat einen festen Gegenspieler. Der Trainer steht mit vielen Bällen außen am Streifen.",
  "Ablauf: Freies Spiel im Hauptfeld. Nach einem Treffer sprintet der Torschütze in den Streifen, bekommt vom Trainer einen Ball und greift das Minitor in seiner Spielrichtung an. Sein Gegenspieler verteidigt, darf aber nicht in die Endzone zurückweichen. Zehn Sekunden hat der Angreifer. Im Hauptfeld läuft das Spiel so lange weiter.",
  "Wertung und Wechsel: Jeder Treffer im Hauptfeld gibt einen Punkt. Trifft der Angreifer ins Minitor, spielt er sofort wieder mit, und der Verteidiger läuft außen eine halbe Runde bis zum Hütchen auf der anderen Seite. Trifft er in zehn Sekunden nicht, läuft er selbst. Fällt vorher im Hauptfeld ein Treffer, laufen beide. Nach drei Punkten läuft das andere Team eine ganze Runde, dann gibt es ein bis zwei Minuten Pause."],
 "organisation_show": ORG,
 "coaching_points": ["Dein Gegenspieler geht raus? Sofort hinterher", "Im Duell mit Tempo auf den Verteidiger zu", "Einer mehr? Kopf hoch und den freien Mann finden", "Außen voll durchsprinten, drinnen wirst du gebraucht"],
 "materials": ["2 große Tore", "2 Minitore", "2 Hütchen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Nach dem Treffer ins Duell. Fünf gegen fünf auf zwei große Tore. Wer trifft, muss gleich danach im Streifen ins Eins-gegen-eins, und der Verlierer läuft außen ums Feld.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(),
  "balls": [B("b1", *fu(41.4, 13)), B("b2", *fu(40, 55.3))] + ERSATZ, "dims": DIMS,
  "steps": [
   S("Fünf gegen fünf, Neon kombiniert", "Fünf gegen fünf im Hauptfeld, jeder hat seinen festen Gegenspieler. Neon baut auf. Der Sechser spielt steil auf den Neuner. Der kommt kurz und lässt klatschen auf den Achter.",
     mv("n9", [55, 23.5], delay=4.9), mv("r19", [61, 25.5], delay=5.2), mv("n8", [49, 22.5], delay=6.6),
     ps("b1", fu(55, 23.5), delay=5.2), ps("b1", fu(49, 22.5), after=True, delay=2.0)),
   S("Durchgesteckt, Abschluss: Punkt", "Der Neuner dreht ab und startet in die Tiefe. Der Achter steckt durch, und der Neuner schiebt flach ins Eck. Das gibt einen Punkt für Team Neon.",
     mv("n9", [71, 19.5], delay=1.6), mv("r19", [68.5, 24], delay=2.0), ps("b1", fu(71, 19.5), delay=2.4),
     ps("b1", [84.6, 18.8], after=True, delay=1.0)),
   S("Torschütze und Gegenspieler raus", "Sofort sprintet der Torschütze raus in den Streifen, und sein Gegenspieler muss hinterher. Der Trainer spielt den neuen Ball rein. Drinnen holt der Torwart den Ball aus dem Netz. Weiter geht's, vier gegen vier.",
     mv("n9", [53, 44.5], delay=0.5), mv("r19", [64, 44.5], delay=2.6), ps("b2", fu(53, 44.5), delay=5.2),
     mv("k2", [83.2, 19.6], delay=7.2), ps("b1", fu(66.3, 11.5), after=True, delay=0.6)),
   S("Eins gegen eins, zehn Sekunden", "Jetzt eins gegen eins aufs Minitor. Der Neuner geht mit Tempo auf den Verteidiger zu, legt den Ball an ihm vorbei und schiebt ins Minitor. Zehn Sekunden hat er dafür. Und der Verteidiger darf nicht in die Endzone vor dem Tor zurück, er muss vorher stören.",
     dr("n9", "b2", [60, 45.5], delay=2.2), mv("r19", [65.5, 46], delay=2.6), dr("n9", "b2", [67.5, 41.2], delay=5.0),
     mv("r19", [71, 44.5], delay=5.5), dr("n9", "b2", [74, 42.5], delay=6.3), ps("b2", [84.6, MINI], after=True),
     mv("k2", [81.5, GY], delay=8.0), mv("n7", [62.5, 10], delay=8.5), ps("b1", fu(49.7, 29.5), delay=9.5)),
   S("Verteidiger läuft die halbe Runde", "Getroffen. Der Neuner ist sofort wieder im Spiel. Sein Gegenspieler muss raus und läuft die halbe Runde, hinter dem Tor vorbei bis zum Hütchen auf der anderen Seite. Erst dort darf er wieder rein, so lange ist Neon einer mehr. Beim nächsten Treffer im Hauptfeld geht das nächste Paar in den Streifen.",
     mv("n9", [66, 31], delay=1.0), *runde_rechts("r19", [52.5, 8.5], delay=3.4), mv("n8", [50, 25.5], delay=11.0))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Fällt drinnen ein Treffer, bevor das Duell entschieden ist, laufen beide.", "Treffer drin, beide laufen",
    "Das Duell im Streifen läuft noch, da fällt im Hauptfeld ein Treffer. Damit ist das Duell sofort vorbei. Beide sprinten raus, jeder um seine Hälfte, und kommen am Hütchen auf der anderen Seite wieder rein. Wer sein Duell schnell entscheidet, spart sich den Lauf.",
    sp(POS1), [B("b1", *fu(45, 33.2)), B("b2", *fu(53.5, 45))] + ERSATZ,
    [S("Treffer im Hauptfeld: Punkt", "Im Streifen läuft das Duell noch, keiner kommt vorbei. Da spielt Team Rot im Hauptfeld steil auf seinen Stürmer, und der trifft. Das gibt einen Punkt für Team Rot.",
       dr("n9", "b2", [56, 43.5], delay=0.4), mv("r19", [61, 42.5], delay=0.7),
       mv("r14", [27, 12.5], delay=3.6), ps("b1", fu(27, 12.5), delay=3.8), ps("b1", [13.4, 19.5], after=True, delay=0.7)),
     S("Duell vorbei, beide laufen", "Damit ist das Duell vorbei. Der Ball geht zurück zum Trainer, und beide müssen raus. Jeder läuft um seine Hälfte, hinter dem Tor vorbei, und kommt am Hütchen auf der anderen Seite wieder rein.",
       ps("b2", fu(40, 55.3), delay=1.4), *runde_links("n9", [45, 9.5], delay=2.6), *runde_rechts("r19", [53, 9.5], delay=2.6)),
     S("Das nächste Paar im Streifen", "Und schon ist das nächste Paar dran. Der rote Torschütze sprintet in den Streifen, sein Gegenspieler hinterher. Der Trainer spielt den Ball rein, und Rot greift jetzt das andere Minitor an.",
       mv("r14", [30, 34], delay=1.4), mv("r14", [41, 44.5], after=True), mv("n4", [32.5, 44.5], delay=3.0), ps("b2", fu(41, 44.5), delay=6.0))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Drei Treffer entscheiden den Durchgang, und die Verlierer laufen eine ganze Runde.", "Drei Treffer, ganze Runde",
    "Wer zuerst drei Treffer im Hauptfeld hat, gewinnt den Durchgang. Das andere Team läuft sofort eine ganze Runde ums Feld, auf Zeit. Danach gibt es ein bis zwei Minuten Pause, dann startet der nächste Durchgang. Bis dahin gilt: Läuft ein Gegner noch außen, bist du mit deinem Team einer mehr. Kopf hoch und den freien Mann anspielen.",
    sp(POS2), [B("b1", *fu(41.4, 31))] + ERSATZ,
    [S("Einer mehr: Kopf hoch, freier Mann", "Es steht zwei zu zwei. Ein Roter läuft außen noch seine halbe Runde, also ist Neon einer mehr. Der Achter nimmt den Kopf hoch, sieht den freien Neuner und spielt ihn flach an.",
       mv("r19", [62, OBEN], delay=1.6), bl("n8", [60, 27.5], delay=5.6), ps("b1", fu(60, 27.5), after=True, delay=0.6)),
     S("Dritter Treffer: Punkt", "Der Neuner zieht Richtung Tor, keiner stört ihn. Flach ins Eck. Das gibt den dritten Punkt für Team Neon, und der Durchgang ist entschieden.",
       dr("n9", "b1", [70, 25], delay=0.3), mv("r17", [71, 18.5], delay=0.8), mv("r19", [53.5, OBEN], delay=0.3), ps("b1", [84.6, 27], delay=3.4)),
     S("Team Rot läuft die ganze Runde", "Team Rot muss sofort raus und läuft eine ganze Runde ums Feld, auf Zeit. Team Neon holt so lange Luft. Danach gibt's ein bis zwei Minuten Pause für alle, und der nächste Durchgang startet bei null.",
       mv("r19", [10, OBEN], delay=0.8), mv("r19", [5.5, 8], after=True), mv("r19", [5.5, 46], after=True),
       mv("r14", [28, OBEN], delay=1.0), mv("r14", [10, OBEN], after=True), mv("r14", [5.5, 8], after=True), mv("r14", [5.5, 33], after=True),
       mv("r16", [44, OBEN], delay=1.0), mv("r16", [10, OBEN], after=True), mv("r16", [5.5, 8], after=True), mv("r16", [5.5, 20], after=True),
       mv("r18", [55.5, OBEN], delay=1.2), mv("r18", [22, OBEN], after=True),
       mv("r17", [70, OBEN], delay=1.2), mv("r17", [34, OBEN], after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
