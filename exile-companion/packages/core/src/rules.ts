// Versionsbezogene Spielregeln. Jeder Wert trägt einen Beleg-Status; nichts davon ist fest verdrahtet –
// die Regeln werden in der Datenbank je Spielversion gespeichert und sind in den Einstellungen änderbar.
import type { GameRules } from './types.ts';

const POB = 'Path of Building PoE2 (Stand 18.12.2026, Quellcode gelesen)';
const NOTES_1_0 = 'Patch Notes 1.0.0 (Übersetzung, github.com/jackietieu/path-of-exile-2-1.0-patch-notes-en)';
const GUIDES = 'Drittquellen (Guides zu 1.0, nur über Suchtreffer gelesen)';

export const DEFAULT_RULES: GameRules = {
  version: '1.0.0c',
  league: 'Conquerors of Wraeclast',
  maxResistance: 75,
  resistanceHardCap: 90,
  endgameResistancePenalty: -60,
  lifePerStrength: 2,
  manaPerIntelligence: 2,
  accuracyPerDexterity: 6,
  levelCap: 100,
  maxCharmSlots: 6,
  maxPrefixes: 3,
  maxSuffixes: 3,
  deathXpLossPercent: 10,
  waystone: { minTier: 1, maxTier: 16, areaLevelOffset: 64, maxAreaLevel: 85 },
  tablet: {
    usesDefault: 10,
    slotsByWaystoneMods: [
      { minMods: 0, slots: 1 },
      { minMods: 3, slots: 2 },
      { minMods: 6, slots: 3 },
    ],
    types: [
      { id: 'breach', name: 'Breach Tablet', mechanic: 'Breach' },
      { id: 'delirium', name: 'Delirium Tablet', mechanic: 'Delirium' },
      { id: 'expedition', name: 'Expedition Tablet', mechanic: 'Expedition' },
      { id: 'ritual', name: 'Ritual Tablet', mechanic: 'Ritual' },
      { id: 'abyss', name: 'Abyss Tablet', mechanic: 'Abyss' },
      { id: 'temple', name: 'Temple Tablet', mechanic: 'Vaal Temple', note: 'fügt Vaal Beacons hinzu' },
      { id: 'overseer', name: 'Overseer Tablet', mechanic: 'Map Boss', note: 'verstärkt den Map-Boss; Freischaltung über Atlas' },
      { id: 'irradiated', name: 'Irradiated Tablet', mechanic: 'Irradiated', note: '+1 Area Level; Freischaltung über Atlas' },
    ],
  },
  xp: { penaltyFreeAreaLevel: 70, penaltyMultiplier: 0.06, maxEnemyLevel: 85 },
  notes: {
    maxResistance: { status: 'confirmed', source: POB },
    resistanceHardCap: { status: 'confirmed', source: POB },
    endgameResistancePenalty: { status: 'confirmed', source: POB },
    lifePerStrength: { status: 'confirmed', source: POB },
    manaPerIntelligence: { status: 'confirmed', source: POB },
    accuracyPerDexterity: { status: 'confirmed', source: POB },
    levelCap: { status: 'third-party', source: GUIDES },
    maxCharmSlots: { status: 'confirmed', source: NOTES_1_0 },
    deathXpLossPercent: { status: 'third-party', source: 'Wiki-Auszug, nicht auf 1.0 datiert' },
    'waystone.maxTier': { status: 'third-party', source: GUIDES },
    'waystone.areaLevelOffset': {
      status: 'conflicting',
      source: 'Guides: Area Level = 64 + Tier; PoB-Anzeige rechnet mit 67 + Tier. Im Spiel am Waystone-Tooltip prüfen (zeigt seit 1.0 das Monster Level).',
    },
    'tablet.slotsByWaystoneMods': { status: 'third-party', source: `${GUIDES}; nicht in den offiziellen Patch Notes` },
    'tablet.usesDefault': { status: 'third-party', source: GUIDES },
    'tablet.types': { status: 'third-party', source: GUIDES },
    xp: { status: 'confirmed', source: `${POB} – Formel der Level-Tooltip-Anzeige` },
  },
};

export const RULE_LABELS: Record<string, string> = {
  maxResistance: 'Maximale Resistenz (Standard)',
  resistanceHardCap: 'Harte Obergrenze für maximale Resistenz',
  endgameResistancePenalty: 'Resistenz-Malus im Endgame',
  lifePerStrength: 'Life pro Strength',
  manaPerIntelligence: 'Mana pro Intelligence',
  accuracyPerDexterity: 'Accuracy pro Dexterity',
  levelCap: 'Maximales Charakterlevel',
  maxCharmSlots: 'Maximale Charm-Slots',
  deathXpLossPercent: 'XP-Verlust bei Tod im Endgame (%)',
  'waystone.maxTier': 'Höchster Waystone-Tier',
  'waystone.areaLevelOffset': 'Area Level = Offset + Tier',
  'tablet.slotsByWaystoneMods': 'Tablet-Slots nach Waystone-Modifikatoren',
  'tablet.usesDefault': 'Nutzungen pro Tablet',
  'tablet.types': 'Tablet-Typen',
  xp: 'XP-Formel',
};

export const CLASSES: Record<string, string[]> = {
  Warrior: ['Titan', 'Warbringer', 'Smith of Kitava'],
  Ranger: ['Deadeye', 'Pathfinder'],
  Huntress: ['Amazon', 'Spirit Walker', 'Ritualist'],
  Mercenary: ['Tactician', 'Witchhunter', 'Gemling Legionnaire'],
  Sorceress: ['Stormweaver', 'Chronomancer', 'Disciple of Varashta'],
  Witch: ['Infernalist', 'Blood Mage', 'Lich'],
  Monk: ['Invoker', 'Acolyte of Chayula', 'Martial Artist'],
  Druid: ['Oracle', 'Shaman'],
  Duelist: ['Knight', 'Master at Arms'],
  Shadow: ['Assassin', 'Infiltrator'],
};
