import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 42-P12 (U18+, Woche 15). 30 x 40 Yards = 27 x 37 m (gerundet 25 x 35 m). Zwei Teams mit je zehn Spielern:
# sechs innen, vier außen (je zwei an zwei gegenüberliegenden Seiten).
# LANGES FELD QUER (Verhältnis 1,33; Vorbild ue317.py): Das PDF steht hochkant, hier um 90 Grad im Uhrzeigersinn gedreht
# (nicht gespiegelt). Feld x 15-83, y 8,5-46,5; rundherum bleibt Platz für die Außenspieler.
# ALLE ZWANZIG SPIELER AUF DER TAFEL, darum massstab "gross" (ZUSATZ_U18: 11 gegen 11 und ähnlich große Formen), sonst
# halten zwanzig Figuren den 3D-Abstand nicht. Positionen wie im PDF, einzelne um wenige Einheiten verschoben (3D-Abstand).
# PDF navy (im Video gelb, am Ball) -> Team Neon, Außenspieler an den langen Seiten (oben und unten).
# PDF pink (im Video rot) -> Team Rot, Außenspieler an den kurzen Seiten (links und rechts), Nummern plus zehn (doppelt).
# Bei Team Neon sind 10/11 und 7/9 getauscht, damit innen Sechser, Achter, Neuner und Zehner stehen (Fußballsprache:
# kein „Elfer“, kein „Siebener“) und außen 4, 5, 7, 11.
# Ein Trainer statt zwei, unten an der Seitenlinie.
# Ablauf nach PDF, Ton und Video (0:19-0:45): von außen rein, innen zählen die Pässe, Außenspieler mit einem Kontakt,
# Rot fängt einen Pass ab (PDF „Interception“, darum mv + ps und kein Zweikampf-Baustein) und spielt über den eigenen
# Außenspieler weiter (PDF „Keep Possession“), dabei macht Rot das Feld groß (Ton 1:24-1:40).
# Annahmen (im Original offen): Nach einem Punkt zählt das Team von vorn; bei Aus neuer Ball vom Trainer zum anderen Team;
# Innen- und Außenspieler tauschen nach etwa vier Minuten.
# Fassungen: Progression 1 (Außenspieler legt direkt ab und läuft ins Feld, sein Passgeber übernimmt in drei Sekunden den
# Platz außen) und Progression 2 (Zonen). Bei den Zonen widersprechen sich PDF und Video: Das PDF tönt für den Spieler in
# der Ecke zwei Drittel der Feldlänge, das Video zeigt für einen zweiten Spieler zwei Streifen quer dazu und ein Raster aus
# neun Feldern. Hier gilt einfach die Regel aus dem PDF für alle: drei Zonen über die Länge, jeder darf in seine und die
# daneben. Annahme: Wer in der Mitte startet, legt sich vorher auf eine Seite fest.
# Sichtkegel: Text „Awareness of teammates positioning“, „Receive on the half turn“, Ton „open stance … see the full pitch“;
# im Video (0:22-0:28, 0:37) nur Kreise um Außenspieler und Ballführenden, kein Kegel. Aus dem Sinn: Annehmen und Aufdrehen
# beim Sechser (Blick zum Passgeber, nach der Annahme Schwenk zum Zehner, Drehpfeil) und der Außenspieler, der vor seinem
# direkten Pass die Lücke sieht.
# Keine Dublette: UE-091 und UE-160 sind kleine Rondos ohne eigene Außenspieler, UE-163 tauscht nur innen.
FX0, FX1, FY0, FY1 = 15, 83, 8.5, 46.5
Z1, Z2 = 37.7, 60.3  # Zonengrenzen der zweiten Steigerung (Drittel der Länge)
T = P("T", "c", 49.5, 55.3, "T")
ERSATZ = [B("s1", 53, 55.8), B("s2", 55.5, 55.8)]
POS = {"n4": (39, 4.5), "n5": (62, 4.5), "n7": (37, 50.5), "n11": (62, 50.5),          # Neon außen, lange Seiten
       "n2": (21.8, 20.3), "n9": (21.5, 37), "n8": (43, 27), "n10": (57, 34.3), "n6": (65.3, 18.8), "n3": (72, 27),
       "r14": (10.5, 18), "r12": (10.5, 35.5), "r17": (87.5, 19), "r18": (87.5, 36),    # Rot außen, kurze Seiten
       "r13": (33.5, 16), "r16": (27.9, 27.5), "r15": (51, 22.5), "r19": (46, 39), "r20": (76, 14.5), "r21": (68, 38.9)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, {"n": "a", "r": "b"}[i[0]], x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = POS[i_or_x] if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0)
# Nur die Länge als Maßlinie: rechts stehen Außenspieler, die Breite steht in field_size
DIMS = dims(FX0, FX1, FY0, FY1, "35 m", "25 m")[:1]
G = (27.5, 12)      # Lücke, in die der Neon-Spieler vorn startet
AB = (24.5, 25.5)   # hier fängt der rote Sechser den Pass ab
N5 = (55, 14.5)     # Steigerung 1: hierhin läuft der Außenspieler ins Feld
M9 = (39.5, 33)     # Steigerung 2: der Neuner löst sich in die mittlere Zone
L8 = (26, 33)       # Steigerung 2: der Achter rückt in die Zone des Neuners nach

u = {"title": "Zehn gegen zehn, außen hilft", "code": "UE-446", "kind": "Spielform",
 "focuses": ["Passspiel", "Zusammenspiel", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 20, "players_max": 20,
 "field_size": "25 x 35 m",
 "description": "Zwei Teams mit je zehn Spielern kämpfen um den Ball. Sechs spielen innen, vier stehen außen und helfen mit einem Kontakt. Zehn Pässe der Innenspieler am Stück geben einen Punkt. Erobert das andere Team den Ball, macht es das Feld groß und zählt sofort selbst.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 35 Metern mit vier Hütchen an den Ecken. Der Trainer steht mit vielen Bällen an der Seitenlinie.",
  "Verteilen: Team Neon und Team Rot mit je zehn Spielern. Von jedem Team spielen sechs im Feld. Die vier anderen stehen außen, zwei an jeder Seite. Bei Team Neon sind das die langen Seiten, bei Team Rot die kurzen.",
  "Ablauf: Das Team am Ball lässt ihn laufen, innen und über die eigenen Außenspieler. Die Außenspieler haben nur einen Kontakt. Erobert das andere Team den Ball, macht es das Feld sofort groß und spielt selbst.",
  "Wertung und Wechsel: Gezählt werden nur die Pässe der Innenspieler. Zehn am Stück geben einen Punkt, danach zählt das Team von vorn. Geht der Ball ins Aus, spielt der Trainer einen neuen zum anderen Team. Nach etwa vier Minuten tauschen Innen- und Außenspieler."],
 "organisation_show": ORG,
 "coaching_points": ["Innen in die Lücke, damit außen direkt spielen kann", "Offen stehen und mit dem ersten Kontakt aufdrehen", "Ball erobert? Sofort breit und tief machen", "Unter Druck mit dem Mitspieler den Platz tauschen"],
 "materials": ["8 Hütchen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zehn gegen zehn, außen hilft. Sechs von jedem Team spielen innen, vier stehen außen und helfen mit einem Kontakt. Schaffen die Innenspieler zehn Pässe am Stück, gibt das einen Punkt.",
 "board": {"massstab": "gross", "lines": LINES, "goals": [], "cones": CONES, "players": sp(),
  "balls": [B("b1", *fu("n5"))] + ERSATZ, "dims": DIMS,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Sechs innen, vier außen", "Team Neon hat den Ball. Seine vier Außenspieler stehen an den langen Seiten, die von Rot an den kurzen. Innen steht der Sechser offen und schaut zum Ball. Von außen kommt der Pass rein, und ein Roter geht sofort drauf.",
     bl("n6", fu("n5"), delay=6.2), ps("b1", fu("n6"), after=True), mv("r20", [70.5, 16.5], delay=10.6)),
   S("Aufdrehen und quer: Pass eins", "Der Sechser nimmt mit dem hinteren Fuß an, dreht weg vom Gegner und spielt quer auf den Zehner. Das ist Pass eins. Gezählt wird nur, was die Innenspieler passen.",
     bl("n6", fu("n10"), von=fu("n5"), dauer=1.3, delay=0.5), drehen("n6", fu("n10"), gegen=True, delay=0.9), ps("b1", fu("n10"), after=True),
     mv("r15", [54, 28], delay=5.6)),
   S("Zwei, drei, und außen legt direkt ab", "Weiter auf den Achter, zwei. Der wird angelaufen. Auf der anderen Seite startet ein Mitspieler schon in die Lücke, und sein Außenspieler hat ihn im Blick. Der Achter spielt raus, drei. Und von außen geht's mit einem Kontakt rein, dieser Pass zählt nicht mit.",
     ps("b1", fu("n8"), delay=0.3), mv("r19", [44.5, 33], delay=1.6), mv("n2", list(G), delay=4.2),
     bl("n4", fu(*G), delay=6.4), ps("b1", fu("n4"), delay=8.4), ps("b1", fu(*G), after=True)),
   S("Zu ungenau: Rot fängt den Pass ab", "Jetzt wird's eng. Ein Roter geht drauf, und der lange Pass quer durchs Feld kommt zu ungenau. Der rote Sechser läuft dazwischen und hat den Ball.",
     mv("r13", [31.5, 14], delay=1.0), ps("b1", fu(*AB), delay=3.6), mv("r16", list(AB), delay=3.4)),
   S("Rot macht breit und zählt jetzt selbst", "Sofort machen die Roten das Feld groß. Raus zum eigenen Außenspieler, direkt wieder rein, und jetzt zählt Rot. Zehn Pässe der Innenspieler am Stück geben einen Punkt, dann zählt das Team von vorn. Geht der Ball ins Aus, spielt der Trainer einen neuen zum anderen Team.",
     mv("r20", [78, 11.5], delay=0.3), mv("r15", [51, 14], delay=0.4), mv("r19", [48, 42.5], delay=0.5), mv("r21", [73, 42.5], delay=0.6),
     mv("r13", [21.5, 21], delay=0.8), ps("b1", fu("r14"), delay=2.6), ps("b1", fu(21.5, 21), after=True),
     mv("r16", [31, 31.5], delay=3.6), mv("n2", [24, 17.5], delay=5.4), ps("b1", fu(31, 31.5), delay=7.4),
     mv("n8", [37, 29.5], delay=8.4), ps("b1", fu(48, 42.5), delay=10.4), mv("n10", [53, 38], delay=11.4))]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Der Außenspieler läuft nach seinem Pass ins Feld, und der Passgeber geht für ihn raus.", "Außen und innen tauschen",
    "Wird ein Außenspieler angespielt, legt er mit einem Kontakt ab und läuft selbst ins Feld. Der Mitspieler, der ihn angespielt hat, übernimmt dafür seinen Platz außen. Drei Sekunden hat er Zeit. Für die Verteidiger wird es schwerer, denn sie müssen jeden Tausch erkennen und sich neu zuordnen.",
    sp(), [B("b1", *fu("n6"))] + ERSATZ,
    [S("Raus gespielt, direkt abgelegt", "Der Sechser spielt raus zu seinem Außenspieler. Der legt mit einem Kontakt auf den Zehner ab.",
       ps("b1", fu("n5"), delay=1.8), ps("b1", fu("n10"), after=True)),
     S("Platztausch in drei Sekunden", "Und jetzt tauschen die zwei. Der Außenspieler läuft ins Feld. Der Sechser geht raus und übernimmt seinen Platz, drei Sekunden hat er dafür. Sein Gegenspieler läuft noch ein Stück mit.",
       mv("n5", list(N5), delay=1.6), mv("n6", [62, 4.5], delay=3.2, bend=-2.5), mv("r20", [70, 12], delay=8.2)),
     S("Der Neue ist frei", "Den Neuen im Feld hat bei Rot keiner auf dem Zettel. Der Zehner spielt ihn sofort an, und dieser Pass zählt. Die Roten müssen sich neu zuordnen.",
       ps("b1", fu(*N5), delay=3.0), mv("r15", [52.5, 19], delay=6.6), mv("r20", [72, 16.5], delay=7.0))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Drei Zonen, und jeder Innenspieler darf nur noch in zwei davon.", "Drei Zonen, zwei erlaubt",
    "Vier weitere Hütchen markieren zwei Linien, die das Feld in drei gleich große Zonen teilen. Jeder Innenspieler darf nur noch in seiner Zone und in der Zone daneben spielen. Wer in der Mitte startet, legt sich vorher auf eine Seite fest. Lange Wege zum Ball gibt es nicht mehr. Dafür müssen die Spieler klug tauschen, denn geht einer aus seiner Zone, rückt ein Mitspieler nach.",
    sp(), [B("b1", *fu("n10"))] + ERSATZ,
    [S("Zwei Zonen sind offen, eine ist zu", "Schau auf den Neuner von Neon, er startet in der Zone ganz links. Die farbige Fläche zeigt, wo er hin darf. Das sind seine Zone und die in der Mitte, die dritte ist für ihn zu. Er löst sich also bis in die Mitte, und der Zehner spielt ihn flach an.",
       mv("n9", list(M9), delay=10.8), ps("b1", fu(*M9), delay=12.8)),
     S("Einer geht raus, der Nächste rückt nach", "Der Neuner ist aus seiner Zone raus. Also rückt der Achter nach und besetzt sie. Der Neuner dreht auf und spielt ihm den Ball in den Lauf. So bleibt jede Zone besetzt, und die Roten müssen neu sortieren.",
       mv("n8", list(L8), delay=2.6), drehen("n9", fu(*L8), delay=5.4), ps("b1", fu(*L8), after=True), mv("r16", [30, 29.5], delay=9.4))],
    lines=LINES + [{"type": "zone", "x": FX0, "y": FY0, "w": round(Z2 - FX0, 1), "h": FY1 - FY0}, line(Z1, FY0, Z1, FY1), line(Z2, FY0, Z2, FY1)],
    cones=[C(x, y, id=f"h{i}") for i, (x, y) in enumerate([(FX0, FY0), (FX1, FY0), (FX0, FY1), (FX1, FY1), (Z1, FY0), (Z1, FY1), (Z2, FY0), (Z2, FY1)])])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
