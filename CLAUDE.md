# Trainingskern – Regeln und Stand für jeden Chat

Base44-App „Trainingskern" (App-ID `6afec076c6c4a55a7cb4995e`, live unter trainingskern.de):
ein Übungskatalog für Jugendfußball mit animierten, vertonten Einheiten und Trainingsplänen.
Der Nutzer ist Norman (Vereinskern). Der App-Code liegt in Base44, nicht in diesem Repo.

## So antwortest du

- Auf Deutsch, in einfachen Worten, Ergebnis zuerst.
- Immer sagen, was geprüft wurde und was nicht (alles hinter dem Login ist meist nicht prüfbar).
- Qualitätsanspruch: „awwward winning", so einfach und selbsterklärend wie möglich.

## Feste Regeln

- Fertige, geprüfte Arbeit darf direkt veröffentlicht werden (Normans Freigabe vom 9.12.2026),
  aber nur, wenn kein anderer Chat halbfertige Arbeit im Code hat. Kein Pull Request, außer er bittet darum.
- Sparsam mit Guthaben: keine Videos und keine Extra-Dateien, nur nötige Prüfungen.
- Daten-Änderungen gelten sofort. Code-Änderungen erst, wenn Norman in Base44 veröffentlicht.
- Nach Code-Änderungen: eslint (0 Fehler) → `npm run build` → Base44-Checkpoint.
- Nie löschen, nur ausblenden (`hidden` bei Einheiten, `ausgeblendet` bei Plänen).
- Nie selbst eine Tonaufnahme starten (kostet Geld). Nie „Alle fehlenden einsprechen"
  drücken oder empfehlen. Aufnahmen macht nur Norman über „Mit meiner Stimme einsprechen".
- Normans E-Mail nie an fremde Dienste geben. Geheime Schlüssel gehören in Base44-Secrets,
  nie in den Chat.
- Stripe nur mit OK. Keine Nachrichten an Trainer ohne OK.
- TouchTight-Material nicht kopieren. Fremde Pläne nur als Strukturvorlage.
- App-Quellcode nicht in dieses öffentliche Repo legen.

## Fachliche Regeln

- Mannschaftstraining: Aufwärmen/Aktivierung → Spielform → Übungsform → Spielform.
- Im Aufwärm-Block nur echte Aufwärmübungen (Fokus „Erwärmung“, im DFB-Sinn: alle in Bewegung, möglichst jeder mit Ball,
  keine Schlangen, locker steigernd), nie eine Übungsform mit Wartenden oder vollen Zweikämpfen (Norman, 10.12.2026).
- Ein Plan-Training pro Woche für alle normalen Tage; Athletik und Thementage laufen getrennt.
- Keine Übung doppelt innerhalb einer Saison.
- Einheiten mit Tag „Einzeltraining" oder „Torwart" nie für Mannschaften vorschlagen.
  Art „Taktik" bleibt aus Plänen heraus.
- Sprechtexte in Fußballsprache: kein „Spieler acht", nie „die Acht". Positionsnamen, wo die Rolle
  echt ist (der Sechser, der Achter, der Neuner, der Zehner, Innenverteidiger, Außenverteidiger,
  Rechtsaußen/Linksaußen, der Torwart; nie „der Siebener"/„der Elfer"), sonst Rolle oder Ort
  („der Erste", „der Nächste", „sein Partner", „der Verteidiger"). Teams: „Team Neon", „Team Rot".
- Dummys immer als Dummy zeichnen (`shape: "dummy"`), nie als Stange oder Hütchen.
- Neue Einheiten bleiben ausgeblendet (`hidden` + `wartet_auf_ton`), bis sie eingesprochen sind.
- Altersbereiche: U9-U11, U12-U14, U15-U17, U18+ (U18+ = A-Jugend und Amateure).
- Wörter in der Oberfläche: „Plan übernehmen", „Plan beenden", „Pause einlegen"
  (im Code heißt es weiter Abo: `PlanAbo`, `planAbonnieren`).

## Tarife

- Gast: 1 offene Einheit (UE-001). Frei (angemeldet): 10 Gratis-Einheiten.
- Pro 9,99 €: alle Einheiten, eigene Trainings planen, Platz-Modus.
- Pro Plus 12,99 €: zusätzlich fertige Trainingspläne übernehmen.

## Technik in Kürze

- TanStack Start (React 19, JSX, SSR), Entities in `base44/entities/*.jsonc`.
- Bearbeiten über die Base44-MCP-Werkzeuge; Änderungen als Python-Patch mit `assert`.
- `update_entities` braucht `{"$set": …}`; `create_entities` höchstens 100 pro Aufruf.
- CSS-Falle: Schriftfamilie immer als Variable schreiben (`var(--tk-f)`), sonst baut der
  Produktions-Build ein ungültiges `font:` und die Schrift fällt auf Arial zurück.
  Prüfung nach dem Build: `grep -oE "font:[0-9]+ [0-9.]+% " dist/client/assets/*.css` findet nichts.
- Vorschau auf der Live-Seite mit Playwright: Anfragen an
  `/analytics|app-logs|_serverFn|googletagmanager|google-analytics|visitor/` immer abbrechen,
  sonst werden Aufrufe mitgezählt.
- Ausgeblendete Einheiten geben auch für Admins 404 (bekannter Fehler, noch offen).

## Stand (10.12.2026 – kann veraltet sein, im Zweifel in der Datenbank nachsehen)

- Live: „Saisonplan E-Jugend – 1 Training pro Woche" `6b181031e00aeacf4624d3af` und
  „Saisonplan D-Jugend – 1 Training pro Woche" `6b181031e00aeacf4624d3b0` (je 42 Wochen).
- Live seit 26.12.2026: „Saisonplan B-Jugend" `6b2fff45315369d042d78a93`, „Saisonplan A-Jugend" `6b2fff45315369d042d78a94` und
  „Saisonplan Herren" `6b2fff45315369d042d78a95` (je „– 1 Training pro Woche", 42 Wochen). Altersklasse in der Datenbank „Amateure",
  auf den Plan-Seiten „Herren" (`altersName` in einheitMeta.js). Wochen und Übungen: werkzeuge/BERICHT.md.
- Ausgeblendet: alte Saisonpläne E `6b040218358632543aff31b0` und D `6b040221bd8f8c77cf85e05f`.
  Drei Abos hängen noch am alten E-Plan; neu erzeugen erst nach dem Code-Umbau und mit OK.
- Weitere Pläne: 6 Wochen Ballspaß (F), 6 Wochen Spielverständnis (D), 8 Wochen Grundlagen (E),
  14 Wochen Tempo und Entscheidungen (C+B), 6 Wochen Einzeltraining, 4 Wochen Torwarttraining.
- U18+ (10.12.2026): 73 neue Einheiten UE-420…UE-492, ausgeblendet mit `wartet_auf_ton`;
  99 bestehende Übungen zusätzlich als U18+ markiert. GK-10 („DO NOT PUBLISH") nicht gebaut.
  Bericht: werkzeuge/BERICHT.md, Abschnitt U18+.
- Aufwärmen (10.12.2026): 32 neue Aufwärmübungen UE-493…UE-524 (alle Altersbereiche), eingesprochen und sichtbar.
  11.12.2026: in allen 6 Mannschaftsplänen jeder unpassende Aufwärm-Block ersetzt (96 Blöcke, je Plan keine doppelt);
  jetzt hat jeder erste Block den Fokus „Erwärmung“. Bericht: werkzeuge/BERICHT.md.
- DFB-Check (11.12.2026): 59 Blöcke getauscht, jetzt steht in jeder Spielform eine echte Spielform (keine Staffel,
  kein Wettlauf, kein Duell nacheinander); 16 Übungen von Spielform auf Übungsform umgestellt. UE-497 heißt „Linie erobern zu zweit“
  (4 Sätze warten auf Neueinsprechen).
- Neue Spielformen U9-U11 (11.12.2026): UE-525…UE-535 eingesprochen und sichtbar, in den Plänen eingebaut
  (11 im Saisonplan E, 2 in „8 Wochen Grundlagen“). Rundenkarten in runden.js eingetragen (12.12.2026, Checkpoint 6b1cec58…).
  Nächster freier Code: UE-536.
- Maßlinien (11.12.2026): eckige Felder zeigen Länge und Breite (96 Einheiten ergänzt; ohne Platz „100 × 65 m“ auf einer Linie).
  regeln.py meldet eine einzelne Maßlinie.
  Zonen (11.12.2026): 173 Einheiten haben Zonenmaße; jede Kette ergibt genau das Gesamtmaß. Hälften, Strafraum und
  Halbfeld bewusst ohne. Rest siehe BERICHT.md, Abschnitt „Zonen bemaßen“.
  Neue Einheiten bemaßen jede Zonentiefe gleich mit (nie über dem Feld, sonst verdecken Figuren in 3D die Zahl).
- Zuruf (10.12.2026): Bewegung `ruf` zeigt eine Sprechblase über dem Trainer (Farbe, Zahl, Kommando, Pfiff);
  in 63 Einheiten eingetragen. Neue Einheiten mit Zurufen bekommen sie gleich mit (`ruf()` in bau/hilfe.py).
- Ballprüfung (26.12.2026): UE-237 neu gezeichnet, 52 weitere Einheiten korrigiert (Ball startete vor dem Zuspiel). In `moves` steht ein
  Pass mit `after` immer direkt hinter der Bewegung, auf die er wartet; wer passt, läuft erst danach los. Neue Einheiten mit
  `werkzeuge/ballpruefung.mjs` prüfen. Alle Verdachtsfälle erledigt; 18 gewollte Funde stehen in BERICHT.md.
- Durchsicht (26.12.2026): 51 Einheiten korrigiert (Minitore der Steigerung in der Materialliste, Rollenwechsel im vierten Aufbau-Punkt,
  Maße in Text und Zeichnung gleich). Neue Einheiten bekommen das gleich mit. BERICHT.md, Abschnitt „Durchsicht aller Übungen“.
- VereinsKern lädt Platz und Ton live, kopiert aber die Texte in den zugewiesenen Plan (dort „Neuen Stand holen“).
- Ton (Stand 9.12. plus U18+): 300 Einheiten sichtbar mit Ton, 228 warten auf Ton
  (123 + 73 neue U18+ + 32 Aufwärmen), 15 ohne Ton ausgeblendet.
  Bei 119 älteren (UE-074…UE-200, UE-205) sagt der Ton noch „Neon/Rot"; neu einsprechen nur mit OK.

## Offene Code-Arbeit

1. Abo-Logik: ein Plan-Training pro Kalenderwoche statt eines pro Trainingstag.
2. Admins sollen ausgeblendete Einheiten öffnen können.
3. Optional: Knopf, der nur die 119 „Neon/Rot"-Einheiten neu einspricht (nur auf Normans Klick).
