// Seitenverzeichnis: eine Quelle für Navigation, Befehlssuche, Fußleiste und die Rubrik über dem Seitentitel.
import type { ReactNode } from 'react';
import { BarChart3, Bot, Coins, Crosshair, Gem, History, LayoutDashboard, Scale, Search, Settings as SettingsIcon, Shield, Sprout, Target, User, Waypoints } from 'lucide-react';

export interface NavItem { to: string; label: string; icon: ReactNode; keywords?: string }
export const NAV: { label: string; items: NavItem[] }[] = [
  { label: 'Charakter', items: [
    { to: '/', label: 'Dashboard', icon: <LayoutDashboard />, keywords: 'übersicht start home' },
    { to: '/charakter', label: 'Mein Charakter', icon: <User />, keywords: 'werte import export bogen' },
    { to: '/equipment', label: 'Equipment', icon: <Shield />, keywords: 'ausrüstung items gear slots' },
    { to: '/ziel-build', label: 'Ziel-Build', icon: <Target />, keywords: 'build guide pob' },
    { to: '/skills', label: 'Skills & Support Gems', icon: <Gem />, keywords: 'gems spirit' },
    { to: '/passive-tree', label: 'Passive Tree', icon: <Waypoints />, keywords: 'talentbaum passivbaum skillbaum punkte skillen' },
  ] },
  { label: 'Optimieren', items: [
    { to: '/optimizer', label: 'Gear-Optimizer', icon: <Crosshair />, keywords: 'upgrade empfehlung' },
    { to: '/trade', label: 'Trade-Suche', icon: <Search />, keywords: 'handel filter suche' },
    { to: '/vergleich', label: 'Item-Vergleich', icon: <Scale />, keywords: 'kandidat angebot kauf' },
    { to: '/budget', label: 'Budget', icon: <Coins />, keywords: 'währung kurse divine exalted' },
  ] },
  { label: 'Endgame', items: [
    { to: '/leveling', label: 'Leveling', icon: <BarChart3 />, keywords: 'level xp' },
    { to: '/farming', label: 'Farming', icon: <Sprout />, keywords: 'maps strategie' },
  ] },
  { label: 'Begleiter', items: [
    { to: '/assistent', label: 'KI-Assistent', icon: <Bot />, keywords: 'claude chat frage' },
    { to: '/historie', label: 'Historie', icon: <History />, keywords: 'verlauf snapshots käufe' },
    { to: '/einstellungen', label: 'Einstellungen', icon: <SettingsIcon />, keywords: 'daten regeln schlüssel' },
  ] },
];
/** Rubrik einer Adresse, z. B. „Optimieren“ für /trade. */
export const groupOf = (path: string) => NAV.find((g) => g.items.some((i) => i.to === path))?.label;
/** Die vier Ziele der Fußleiste auf schmalen Bildschirmen. */
export const TABBAR = ['/', '/equipment', '/optimizer', '/vergleich'].map((to) => NAV.flatMap((g) => g.items).find((i) => i.to === to)!);
