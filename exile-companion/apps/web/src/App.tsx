// Gerüst der Anwendung: Navigation, Kopfzeile mit Charakterwahl, Demo-Hinweis, Assistenten-Leiste und Routen.
import { createContext, useContext, useState, type ReactNode } from 'react';
import { NavLink, Navigate, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import { BarChart3, BookOpen, Bot, Coins, Crosshair, Gem, History, LayoutDashboard, Map, MessageSquare, Scale, Search, Settings as SettingsIcon, Shield, Sprout, Target, User, X } from 'lucide-react';
import { api, transport, useAct, useBootstrap, type Bootstrap, type CharacterMeta } from './api.ts';
import { Badge, Button, Loading, ErrorNote, PageBoundary, useRun } from './ui.tsx';
import { ChatPanel } from './chat.tsx';
import { Welcome } from './pages/Welcome.tsx';
import { Dashboard } from './pages/Dashboard.tsx';
import { CharacterPage } from './pages/Character.tsx';
import { EquipmentPage } from './pages/Equipment.tsx';
import { TargetPage } from './pages/Target.tsx';
import { OptimizerPage } from './pages/Optimizer.tsx';
import { TradePage } from './pages/Trade.tsx';
import { ComparePage } from './pages/Compare.tsx';
import { SkillsPage } from './pages/Skills.tsx';
import { LevelingPage } from './pages/Leveling.tsx';
import { FarmingPage } from './pages/Farming.tsx';
import { BudgetPage } from './pages/Budget.tsx';
import { AssistantPage } from './pages/Assistant.tsx';
import { HistoryPage } from './pages/History.tsx';
import { SettingsPage } from './pages/Settings.tsx';

interface AppCtx { boot: Bootstrap; character: CharacterMeta; characterId: string; openAssistant: (question?: string) => void }
const Ctx = createContext<AppCtx | null>(null);
/** Zugriff auf Startdaten und den aktiven Charakter (nur innerhalb der Charakter-Seiten). */
export function useApp(): AppCtx {
  const c = useContext(Ctx);
  if (!c) throw new Error('useApp außerhalb des App-Kontexts');
  return c;
}

const NAV: { label: string; items: { to: string; label: string; icon: ReactNode }[] }[] = [
  { label: 'Charakter', items: [
    { to: '/', label: 'Dashboard', icon: <LayoutDashboard /> },
    { to: '/charakter', label: 'Mein Charakter', icon: <User /> },
    { to: '/equipment', label: 'Equipment', icon: <Shield /> },
    { to: '/ziel-build', label: 'Ziel-Build', icon: <Target /> },
    { to: '/skills', label: 'Skills & Support Gems', icon: <Gem /> },
  ] },
  { label: 'Optimieren', items: [
    { to: '/optimizer', label: 'Gear-Optimizer', icon: <Crosshair /> },
    { to: '/trade', label: 'Trade-Suche', icon: <Search /> },
    { to: '/vergleich', label: 'Item-Vergleich', icon: <Scale /> },
    { to: '/budget', label: 'Budget', icon: <Coins /> },
  ] },
  { label: 'Endgame', items: [
    { to: '/leveling', label: 'Leveling', icon: <BarChart3 /> },
    { to: '/farming', label: 'Farming', icon: <Sprout /> },
  ] },
  { label: 'Begleiter', items: [
    { to: '/assistent', label: 'KI-Assistent', icon: <Bot /> },
    { to: '/historie', label: 'Historie', icon: <History /> },
    { to: '/einstellungen', label: 'Einstellungen', icon: <SettingsIcon /> },
  ] },
];

function Brand() {
  return (
    <div className="brand">
      <svg className="brand-mark" viewBox="0 0 32 32" aria-hidden>
        <path d="M16 3l11 13-11 13L5 16z" fill="none" stroke="var(--gold)" strokeWidth="1.5" />
        <path d="M16 9l6 7-6 7-6-7z" fill="var(--gold-wash)" stroke="var(--gold-dim)" strokeWidth="1" />
        <circle cx="16" cy="16" r="2.5" fill="var(--ice)" />
      </svg>
      <div><div className="brand-name">Exile Companion</div><div className="brand-sub">Path of Exile 2</div></div>
    </div>
  );
}

export function App() {
  const boot = useBootstrap();
  const [dock, setDock] = useState(false);
  const [seed, setSeed] = useState<{ text: string; n: number } | null>(null);
  const nav = useNavigate();
  const loc = useLocation();
  const onAssistantPage = loc.pathname === '/assistent';
  const run = useRun();
  const activate = useAct((id: string) => api(`/characters/${id}/activate`, { method: 'POST' }), { refresh: 'all' });
  const removeDemo = useAct(() => api('/demo', { method: 'DELETE' }), { refresh: 'all', onDone: () => nav('/') });

  if (boot.error && !boot.data) return <div className="content"><ErrorNote error={boot.error} /></div>;
  if (!boot.data) return <Loading label="Exile Companion startet …" />;
  const b = boot.data;
  const character = b.characters.find((c) => c.id === b.activeCharacterId) ?? null;
  const openAssistant = (question?: string) => { setDock(true); if (question) setSeed({ text: question, n: Date.now() }); };

  return (
    <div className={`shell${dock && character ? ' dock-open' : ''}`}>
      <nav className="nav" aria-label="Hauptnavigation">
        <Brand />
        {NAV.map((g) => (
          <div className="nav-group" key={g.label}>
            <div className="nav-label">{g.label}</div>
            {g.items.map((i) => <NavLink key={i.to} to={i.to} end={i.to === '/'} className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>{i.icon}{i.label}</NavLink>)}
          </div>
        ))}
        <div className="nav-foot">
          <div>Spieldaten: Patch {b.gameVersion.version}</div>
          <div className="en" lang="en">{b.gameVersion.league}</div>
          <div>App {b.appVersion} · {transport.local ? 'läuft im Browser' : 'läuft lokal'}</div>
        </div>
      </nav>

      <div className="main">
        {transport.local && (
          <div className="demo-banner info" role="note">
            <strong>Browser-Ausgabe</strong>
            <span>Die App läuft vollständig in diesem Fenster. Deine Daten bleiben nur in diesem Browser; die offizielle API und poe.ninja sind hier nicht erreichbar.</span>
          </div>
        )}
        {character?.isDemo && (
          <div className="demo-banner" role="status">
            <strong>Demo-Modus</strong>
            <span>„{character.name}“ ist ein Beispielcharakter mit erfundener Ausrüstung. Nichts davon stammt aus deinem Account.</span>
            <Button size="sm" className="push" busy={removeDemo.isPending} onClick={() => run(removeDemo.mutateAsync(), 'Demo-Daten entfernt.')}>Demo-Modus beenden</Button>
          </div>
        )}
        <header className="topbar">
          {character ? (
            <>
              <label className="sr-only" htmlFor="char-switch">Aktiver Charakter</label>
              <select id="char-switch" className="select auto capped" value={character.id} onChange={(e) => run(activate.mutateAsync(e.target.value))}>
                {b.characters.map((c) => <option key={c.id} value={c.id}>{c.name} · Level {c.level}{c.ascendancy || c.className ? ` ${c.ascendancy || c.className}` : ''}{c.isDemo ? ' (Demo)' : ''}</option>)}
              </select>
              <Badge>{character.league || b.gameVersion.league}</Badge>
              <div className="grow" />
              <Button icon={<BookOpen />} variant="ghost" onClick={() => nav('/charakter?import=1')}>Importieren</Button>
              {!onAssistantPage && <Button icon={<MessageSquare />} variant={dock ? 'default' : 'primary'} aria-expanded={dock} onClick={() => setDock(!dock)}>{dock ? 'Assistent ausblenden' : 'Assistent fragen'}</Button>}
            </>
          ) : <><span className="muted small">Noch kein Charakter angelegt</span><div className="grow" /></>}
        </header>
        <main className="content" key={character?.id ?? 'none'}>
          <PageBoundary resetKey={loc.pathname}>
          {character ? (
            <Ctx.Provider value={{ boot: b, character, characterId: character.id, openAssistant }}>
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/charakter" element={<CharacterPage />} />
                <Route path="/equipment" element={<EquipmentPage />} />
                <Route path="/ziel-build" element={<TargetPage />} />
                <Route path="/optimizer" element={<OptimizerPage />} />
                <Route path="/trade" element={<TradePage />} />
                <Route path="/vergleich" element={<ComparePage />} />
                <Route path="/skills" element={<SkillsPage />} />
                <Route path="/leveling" element={<LevelingPage />} />
                <Route path="/farming" element={<FarmingPage />} />
                <Route path="/budget" element={<BudgetPage />} />
                <Route path="/assistent" element={<AssistantPage />} />
                <Route path="/historie" element={<HistoryPage />} />
                <Route path="/einstellungen" element={<SettingsPage boot={b} />} />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </Ctx.Provider>
          ) : (
            <Routes>
              <Route path="/einstellungen" element={<SettingsPage boot={b} />} />
              <Route path="*" element={<Welcome boot={b} />} />
            </Routes>
          )}
          </PageBoundary>
        </main>
      </div>

      {dock && character && !onAssistantPage && (
        <aside className="dock" aria-label="KI-Assistent">
          <div className="dock-head">
            <Map size={16} className="gold" aria-hidden />
            <span className="dock-title grow">Assistent</span>
            <Button variant="ghost" iconOnly icon={<X />} onClick={() => setDock(false)}>Assistent schließen</Button>
          </div>
          <ChatPanel characterId={character.id} seed={seed} compact />
        </aside>
      )}
    </div>
  );
}
