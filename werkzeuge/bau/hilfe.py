# Bausteine für Einheiten-JSON (kurz halten, keine null-Felder: die Datenbank füllt sie selbst)
def P(i, t, x, y, l): return {"id": i, "team": t, "x": x, "y": y, "label": l}
def B(i, x, y): return {"id": i, "x": x, "y": y}
def mv(who, to, typ="lauf", delay=None, after=None, bend=0, ball=None):
    m = {"who": who, "to": to, "type": typ}
    if bend: m["bend"] = bend
    if delay: m["delay"] = delay
    if after: m["after"] = True
    if ball: m["ball"] = ball
    return m
def dr(who, ball, to, **k): return mv(who, to, "dribbling", ball=ball, **k)
def ps(ball, to, **k): return mv(ball, to, "pass", **k)
# Aufdrehen: Drehpfeil im Bogen um den Spieler, endet in der Richtung to, in die er aufdreht. gegen=True dreht gegen den
# Uhrzeigersinn. NICHT den Blickkegel fürs Aufdrehen nehmen: bl() ist nur fürs Schauen/Scannen.
def drehen(who, to, gegen=False, **k):
    m = mv(who, to, "dreh", **k)
    if gegen: m["bend"] = -1
    return m
# Blickkegel: Kegel vom Spieler in Richtung to (Länge = Abstand).
# von=[x, y]: Der Spieler schaut ZUERST dorthin (z. B. zum Passgeber), dann schwenkt derselbe Kegel hinüber nach to
# (dorthin, wohin er als Nächstes spielt) und bleibt dort mittig stehen. Für "erst hier schauen, dann dort" IMMER
# einen Kegel mit von nehmen, nie zwei Kegel hintereinander (Inhaber, 24.11.2026).
def bl(who, to, weite=None, dauer=None, von=None, **k):
    m = mv(who, to, "blick", **k)
    if von: m["von"] = list(von)
    if weite: m["weite"] = weite
    if dauer: m["dauer"] = dauer
    return m
# Anspielstation: dünner Pfeil vom Ballführer who zu einem möglichen Passziel to (z. B. einem Mitspieler). Bewegt niemanden.
# Für Taktik-Erklärungen: zeigt, dass es immer mehrere Möglichkeiten gibt, bevor der eigentliche Pass kommt.
def opt(who, to, **k): return mv(who, to, "option", **k)
# Zweikampf um den Ball (App ab 9.12.2026, README der App „Zweikampf um den Ball“). who = der Spieler, der angreift,
# ball = der Ball, um den es geht. Den Lauf zum Ball NICHT zusätzlich als mv() und den Ball NICHT zusätzlich als ps() eintragen.
# spitzeln: kurzer Stich, Stern am Ball, der Ball rollt frei nach to aus und gehört niemandem (z. B. ins Aus).
# abnehmen: who gewinnt den Ball (Ring in seiner Farbe). Mit to dribbelt er gleich dorthin weiter; ohne to bleibt er stehen und
#           der nächste Schritt geht mit dr(who, ball, ...) oder ps(ball, ...) weiter.
# Nur bei einem echten Zweikampf am Ballführer. Abgefangene Pässe und freie Bälle bleiben mv()/ps().
def spitzeln(who, ball, to, **k): return mv(who, to, "spitzeln", ball=ball, **k)
def abnehmen(who, ball, to=None, **k):
    m = mv(who, to, "abnehmen", ball=ball, **k)
    if to is None: del m["to"]
    return m
def S(label, say, *moves): return {"label": label, "say": say, "moves": list(moves)}
def V(label, say, title, text, players, balls, steps, **extra):
    b = {"players": players, "balls": balls, "steps": steps}
    b.update(extra)
    return {"label": label, "say": say, "title": title, "text": text, "board": b}
def rect(x, y, w, h, dashed=False):
    r = {"type": "rect", "x": x, "y": y, "w": w, "h": h}
    if dashed: r["dashed"] = True
    return r
def line(x1, y1, x2, y2, dashed=True): return {"type": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "dashed": dashed}
def C(x, y, c="orange", **k): return {"x": x, "y": y, "color": c, **k}
# Geräte: C(x, y, shape="stange") Stange · "huerde"/"huerde_ou" Minihürde · "leiter" Koordinationsleiter (16 x 5 Einheiten,
# Mitte bei x/y, läuft von links nach rechts) · "leiter_ou" Leiter senkrecht (von oben nach unten) · "ring" Koordinationsring.
# "dummy" Dummy/Mannequin (steht für einen Gegner; nie als Stange oder Hütchen zeichnen).
def leiter(x, y, senkrecht=False, c="orange"): return C(x, y, c, shape="leiter_ou" if senkrecht else "leiter")
def ring(x, y, c="orange"): return C(x, y, c, shape="ring")
def tennis(x, y, **k): return C(x, y, "neon", shape="tennisball", **k)  # Tennisball (seit 10.12.2026)
# Teams: "a" Neon, "b" Rot, "d" Blau, "e" Pink (seit 10.12.2026, z. B. Paare in vier Farben), "t" neutral, "c" Trainer (genau einer)
def ecken(x, y, w, h): return [C(x, y), C(x + w, y), C(x, y + h), C(x + w, y + h)]
def dims(x1, x2, y1, y2, tb, tr, rx=None):
    return [{"x1": x1, "y1": 58.6, "x2": x2, "y2": 58.6, "text": tb}, {"x1": rx or x2 + 8, "y1": y1, "x2": rx or x2 + 8, "y2": y2, "text": tr}]
ORG = ["lines", "cones", "players", "balls,arrows"]
# Zuruf (App ab 10.12.2026): Sprechblase über dem Kopf von who, z. B. ruf("T", "Grün", "gruen"). farbe: gruen, gelb, rot (Ampel),
# orange (= Team Rot), neon, blau, pink; ohne farbe weiß (Zahlen, „Pfiff“, „Wechsel“). Ohne dauer steht sie bis zum Schrittende.
# delay so wählen, dass die Blase kommt, wenn der Satz den Ruf nennt. Was danach mit after kommt, startet 0,4 s nach dem Ruf.
def ruf(who, text, farbe=None, **k):
    m = {"who": who, "type": "ruf", "text": text}
    if farbe: m["farbe"] = farbe
    m.update({a: b for a, b in k.items() if b is not None})
    return m
