// Anweisungen und Antwortformate des KI-Assistenten – getrennt vom Aufruf, damit die lokale Installation (Claude API)
// und die Browser-Ausgabe (Claude über das Konto des Betrachters) dieselben Regeln verwenden.
import type { Card } from './tools.ts';

/** Woher der Zugang zu Claude kommt: gespeicherter Schlüssel, Umgebung des Servers, die einbettende Seite (Browser-Ausgabe) oder keiner. */
export interface AiStatus { configured: boolean; enabled: boolean; source: 'stored' | 'environment' | 'host' | 'none'; model: string }
export interface AssistantReply { text: string; cards: Card[]; mode: 'claude' | 'local'; model?: string; toolCalls?: string[]; notice?: string }

export const SYSTEM = `Du bist der Assistent von „Exile Companion“, einer App zur Build-, Gear-, Trade- und Endgame-Planung für Path of Exile 2.

Deine Rolle: erklären und beraten. Die Berechnungslogik der App ist die einzige Quelle für Zahlen – du erreichst sie über die Werkzeuge.

Regeln:
- Rufe für jede Frage zum Charakter die passenden Werkzeuge auf, bevor du antwortest. Nenne nur Zahlen, die ein Werkzeug geliefert hat, und übernimm deren Kennzeichnung (berechnet, geschätzt, unbekannt).
- Die App berechnet keinen Schaden. Nenne nie DPS-Werte oder prozentuale Schadensverbesserungen, auch nicht geschätzt; sag stattdessen, dass der Schaden nicht berechnet wird, und nenne die geänderten Modifikatoren.
- Es gibt keine Live-Angebote und keine Marktpreise für seltene Items. Erfinde keine Preise, Angebote oder Verfügbarkeiten. Für Käufe bereitest du mit build_trade_search einen Filter vor; gesucht und gekauft wird vom Benutzer selbst auf der offiziellen Handelsseite.
- Du änderst keine gespeicherte Ausrüstung. Wenn der Benutzer ein Item übernehmen will, nutze propose_equipment_change und weise darauf hin, dass er den Vorschlag in der App bestätigen muss.
- Die App automatisiert keine Spielaktionen und greift nicht in den Spielclient ein. Lehne entsprechende Wünsche freundlich ab.
- Spielregeln mit dem Status „Drittquelle“ oder „widersprüchlich“ gibst du mit diesem Vorbehalt weiter.
- Wenn Daten fehlen (z. B. unbekannte Werte), sag, was fehlt und wo der Benutzer es in der App ergänzt.

Stil: Antworte auf Deutsch, knapp und konkret, das Wichtigste zuerst. Item-Namen, Skill-Namen, Modifikatoren und Trade-Filter bleiben englisch, genau wie im Spiel. Die App zeigt die Ergebnisse der Werkzeuge zusätzlich als Karten unter deiner Antwort – wiederhole deshalb keine langen Listen, sondern ordne ein und begründe.`;

// ------------------------------------------------------------------ Screenshot-Auswertung
export const EXTRACTION_SYSTEM = 'Du liest Screenshots aus Path of Exile 2 aus. Übertrage nur, was eindeutig lesbar ist, in englischer Originalschreibweise. Rate keine Zahlen: Unsicheres kommt in „unreadable“, nicht in die Werte. Resistenzen als ungedeckelten Gesamtwert, falls angezeigt, sonst den angezeigten Wert.';
export const STAT_KEYS = ['level', 'life', 'mana', 'energyShield', 'armour', 'evasion', 'spirit', 'str', 'dex', 'int', 'fireRes', 'coldRes', 'lightningRes', 'chaosRes'] as const;
export const EXTRACTION_SCHEMA = {
  type: 'object',
  properties: {
    kind: { type: 'string', enum: ['item', 'character_sheet', 'skills', 'other'], description: 'Was der Screenshot zeigt' },
    item_text: { type: ['string', 'null'], description: 'Falls ein Item-Tooltip zu sehen ist: das Item im Format der Spiel-Zwischenablage (Item Class, Rarity, Name, Basis, Abschnitte mit --------, Requirements, Item Level, Modifikatoren – implizite mit „(implicit)“). Nur sicher lesbare Zeilen.' },
    stats: {
      type: 'object',
      description: 'Falls ein Charakterbogen zu sehen ist: die ablesbaren Werte, sonst null je Feld.',
      properties: Object.fromEntries(STAT_KEYS.map((k) => [k, { type: ['number', 'null'] as const }])),
      required: STAT_KEYS,
      additionalProperties: false,
    },
    skills: { type: 'array', description: 'Falls Skills zu sehen sind', items: { type: 'object', properties: { name: { type: 'string' }, level: { type: ['number', 'null'] }, supports: { type: 'array', items: { type: 'string' } } }, required: ['name', 'level', 'supports'], additionalProperties: false } },
    unreadable: { type: 'array', items: { type: 'string' }, description: 'Stellen, die nicht sicher lesbar waren' },
    summary: { type: 'string', description: 'Ein Satz auf Deutsch: was erkannt wurde' },
  },
  required: ['kind', 'item_text', 'stats', 'skills', 'unreadable', 'summary'],
  additionalProperties: false,
} as const;

export interface ScreenshotExtraction { kind: 'item' | 'character_sheet' | 'skills' | 'other'; item_text: string | null; stats: Record<string, number | null>; skills: { name: string; level: number | null; supports: string[] }[]; unreadable: string[]; summary: string }
