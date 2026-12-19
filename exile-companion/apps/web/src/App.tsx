// Gerüst der Anwendung: Navigation, Kopfzeile mit Charakterwahl, Demo-Hinweis, Befehlssuche, Assistenten-Leiste und Routen.
import { createContext, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { NavLink, Navigate, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import { BookOpen, BookOpenText, ClipboardPaste, CornerDownLeft, FlaskConical, Map, Menu, MessageSquare, Search, X } from 'lucide-react';
import { resolveBuildLink } from '@exile/core/buildLinks';
import { api, transport, useAct, useBootstrap, type Bootstrap, type CharacterMeta } from './api.ts';
import { Badge, Button, Empty, Loading, ErrorNote, PageBoundary, useAsk, useRun, useToast } from './ui.tsx';
import { NAV, TABBAR } from './nav.tsx';
import { ChatPanel } from './chat.tsx';
import { Ambient, useNavIndicator, useSpotlight } from './fx.tsx';
import { Welcome } from './pages/Welcome.tsx';
import { Dashboard } from './pages/Dashboard.tsx';
import { CharacterPage } from './pages/Character.tsx';
import { EquipmentPage } from './pages/Equipment.tsx';
import { TargetPage } from './pages/Target.tsx';
import { OptimizerPage } from './pages/Optimizer.tsx';
import { TradePage } from './pages/Trade.tsx';
import { ComparePage } from './pages/Compare.tsx';
import { SkillsPage } from './pages/Skills.tsx';
import { TreePage } from './pages/Tree.tsx';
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

// ---------------------------------------------------------------- Befehlssuche
interface Command { id: string; group: string; label: string; icon: ReactNode; keywords?: string; run: () => void }
const IS_MAC = typeof navigator !== 'undefined' && /Mac|iPhone|iPad/.test(navigator.platform);
const SHORTCUT = IS_MAC ? '⌘ K' : 'Strg K';

/** Sucht Seiten und Aktionen; eine Frage ohne Treffer geht an den Assistenten. */
function Palette({ commands, onClose, onAsk }: { commands: Command[]; onClose: () => void; onAsk?: (question: string) => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  const [q, setQ] = useState('');
  const [at, setAt] = useState(0);
  useEffect(() => { if (ref.current && !ref.current.open) ref.current.showModal(); }, []);
  const hits = useMemo(() => {
    const words = q.toLowerCase().split(/\s+/).filter(Boolean);
    const found = commands.filter((c) => words.every((w) => `${c.label} ${c.group} ${c.keywords ?? ''}`.toLowerCase().includes(w)));
    if (q.trim().length > 2 && onAsk) found.push({ id: 'ask', group: 'Assistent', label: `Assistent fragen: „${q.trim()}“`, icon: <MessageSquare />, run: () => onAsk(q.trim()) });
    return found;
  }, [q, commands, onAsk]);
  const pick = (c: Command | undefined) => { if (!c) return; onClose(); c.run(); };
  const move = (d: number) => {
    const n = hits.length ? (at + d + hits.length) % hits.length : 0;
    setAt(n);
    ref.current?.querySelector(`[data-i="${n}"]`)?.scrollIntoView({ block: 'nearest' });
  };
  return (
    <dialog ref={ref} className="palette" aria-label="Suchen und springen" onClose={onClose} onClick={(e) => { if (e.target === ref.current) onClose(); }}>
      <div className="palette-input">
        <Search aria-hidden />
        <input autoFocus value={q} placeholder="Seite, Aktion oder Frage …" aria-label="Seite, Aktion oder Frage" role="combobox" aria-expanded aria-controls="palette-list" aria-activedescendant={hits[at] ? `cmd-${hits[at].id}` : undefined}
          onChange={(e) => { setQ(e.target.value); setAt(0); }}
          onKeyDown={(e) => {
            if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
            else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
            else if (e.key === 'Enter') { e.preventDefault(); pick(hits[at]); }
          }} />
        <span className="kbd">Esc</span>
      </div>
      <div className="palette-list" id="palette-list" role="listbox" aria-label="Treffer">
        {hits.map((c, i) => (
          <div key={c.id} className="contents">
            {(i === 0 || hits[i - 1].group !== c.group) && <div className="palette-group item-section-title" role="presentation">{c.group}</div>}
            <button type="button" role="option" id={`cmd-${c.id}`} data-i={i} aria-selected={i === at} className="palette-item" onMouseMove={() => setAt(i)} onClick={() => pick(c)}>
              {c.icon}<span className="grow">{c.label}</span>{i === at && <CornerDownLeft aria-hidden />}
            </button>
          </div>
        ))}
        {!hits.length && <Empty title="Nichts gefunden">Versuche einen Seitennamen wie „Budget“ oder „Trade“.</Empty>}
      </div>
      <div className="palette-foot">
        <span><span className="kbd">↑</span> <span className="kbd">↓</span> wählen</span>
        <span><span className="kbd">↵</span> öffnen</span>
        <span className="push">Tipp: Item im Spiel mit Strg+C kopieren, hier mit Strg+V einfügen.</span>
      </div>
    </dialog>
  );
}

/** Erkennt den Text, den das Spiel bei Strg+C auf einem Item in die Zwischenablage legt. */
const looksLikeItem = (text: string) => /^(Item Class|Rarity|Gegenstandsklasse|Seltenheit):/m.test(text) && text.includes('--------');
/** Path-of-Building-Code (zlib, Base64 – beginnt mit „eJ“/„eN“) oder PoB-XML. */
const looksLikePob = (text: string) => { const t = text.trim(); return /^e[JN][A-Za-z0-9_\-+/=\s]{300,}$/.test(t) || /^<\?xml[^>]*>\s*<PathOfBuilding|^<PathOfBuilding/.test(t); };
const NOTE_KEY = 'exile-companion:browser-note';
const noteSeen = () => { try { return localStorage.getItem(NOTE_KEY) === '1'; } catch { return false; } };

export function App() {
  const boot = useBootstrap();
  const [dock, setDock] = useState(false);
  const [drawer, setDrawer] = useState(false);
  const [palette, setPalette] = useState(false);
  const [noteHidden, setNoteHidden] = useState(noteSeen);
  const [seed, setSeed] = useState<{ text: string; n: number } | null>(null);
  const nav = useNavigate();
  const loc = useLocation();
  const toast = useToast();
  const ask = useAsk();
  const onAssistantPage = loc.pathname === '/assistent';
  const run = useRun();
  const activate = useAct((id: string) => api(`/characters/${id}/activate`, { method: 'POST' }), { refresh: 'all' });
  const removeDemo = useAct(() => api('/demo', { method: 'DELETE' }), { refresh: 'all', onDone: () => nav('/') });
  const loadDemo = useAct(() => api('/demo/load', { method: 'POST' }), { refresh: 'all', onDone: () => nav('/') });
  const hasCharacter = !!boot.data?.characters.some((c) => c.id === boot.data?.activeCharacterId);

  // Seitenwechsel schließt die Schublade; Strg/⌘+K öffnet die Suche.
  useEffect(() => { setDrawer(false); }, [loc.pathname]);
  const navRef = useRef<HTMLElement>(null);
  const activeClass = boot.data?.characters.find((c) => c.id === boot.data?.activeCharacterId)?.className ?? '';
  // Die Klasse des aktiven Charakters färbt die Lichter der Seite (Werte in theme.css).
  useEffect(() => { document.documentElement.dataset.aura = activeClass; }, [activeClass]);
  useSpotlight();
  useNavIndicator(navRef, `${loc.pathname}|${boot.data?.activeCharacterId ?? ''}|${boot.data ? 1 : 0}`);
  const drawerButton = useRef<HTMLElement | null>(null);
  // Offene Schublade: Fokus hinein, Esc schließt, danach zurück zum Auslöser; im breiten Fenster gibt es sie nicht.
  useEffect(() => {
    if (!drawer) return;
    drawerButton.current = document.activeElement as HTMLElement | null;
    navRef.current?.querySelector<HTMLElement>('.nav-link.active, .nav-link')?.focus();
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') setDrawer(false); };
    const wide = matchMedia('(min-width: 1101px)');
    const onWide = () => { if (wide.matches) setDrawer(false); };
    addEventListener('keydown', onKey);
    wide.addEventListener('change', onWide);
    return () => { removeEventListener('keydown', onKey); wide.removeEventListener('change', onWide); drawerButton.current?.focus(); };
  }, [drawer]);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); setPalette((v) => !v); } };
    addEventListener('keydown', onKey);
    return () => removeEventListener('keydown', onKey);
  }, []);
  // Ein im Spiel kopiertes Item lässt sich überall einfügen (außer in Eingabefeldern) und landet im Item-Vergleich;
  // ein Path-of-Building-Code oder Build-Link (poe.ninja, pobb.in …) öffnet die Änderungsprüfung des Charakters (ohne Charakter: das Anlegen auf der Startseite).
  useEffect(() => {
    const onPaste = (e: ClipboardEvent) => {
      const t = e.target as HTMLElement | null;
      if (t && (t.closest('input, textarea, select, [contenteditable="true"]') || t.closest('dialog'))) return;
      const text = e.clipboardData?.getData('text') ?? '';
      const link = resolveBuildLink(text);
      if (link || looksLikePob(text)) {
        e.preventDefault();
        const what = link ? `Build-Link von ${link.site}` : 'Path-of-Building-Code';
        nav(hasCharacter ? '/charakter' : '/', { state: { importText: text.trim() } });
        toast(hasCharacter ? `${what} erkannt – prüfe die Änderungen, dann übernehmen.` : `${what} erkannt – prüfe das Ergebnis, dann den Charakter anlegen.`);
        return;
      }
      if (!hasCharacter || !looksLikeItem(text)) return;
      e.preventDefault();
      nav('/vergleich', { state: { paste: text } });
      toast('Item erkannt – prüfe Slot und Preis, dann zum Vergleich hinzufügen.');
    };
    addEventListener('paste', onPaste);
    return () => removeEventListener('paste', onPaste);
  }, [hasCharacter, nav, toast]);

  if (boot.error && !boot.data) return <div className="content"><ErrorNote error={boot.error} /></div>;
  if (!boot.data) return <Loading label="Exile Companion startet …" />;
  const b = boot.data;
  const character = b.characters.find((c) => c.id === b.activeCharacterId) ?? null;
  const openAssistant = (question?: string) => {
    if (onAssistantPage) return;
    setDock(true);
    if (question) setSeed({ text: question, n: Date.now() });
  };
  const endDemo = async () => {
    if (await ask({ title: 'Demo-Modus beenden?', text: <p>Der Beispielcharakter und alle Änderungen daran werden entfernt. Du kannst die Demo jederzeit neu laden.</p>, confirmLabel: 'Demo-Modus beenden' })) run(removeDemo.mutateAsync(), 'Demo-Daten entfernt.');
  };
  const hideNote = () => { setNoteHidden(true); try { localStorage.setItem(NOTE_KEY, '1'); } catch { /* ohne Speicher erscheint der Hinweis beim nächsten Besuch wieder */ } };

  const commands: Command[] = character
    ? [
        { id: 'paste', group: 'Aktionen', label: 'Item einfügen und vergleichen', icon: <ClipboardPaste />, keywords: 'kandidat angebot strg v', run: () => nav('/vergleich', { state: { paste: '' } }) },
        { id: 'import', group: 'Aktionen', label: 'Charakter aktualisieren', icon: <BookOpen />, keywords: 'importieren import json api screenshot verbinden konto poe.ninja poe ninja pob code', run: () => nav('/charakter?import=1') },
        { id: 'guide', group: 'Aktionen', label: 'Ziel-Build aus einem Guide übernehmen', icon: <BookOpenText />, keywords: 'guide build link mobalytics maxroll pob import', run: () => nav('/ziel-build', { state: { guide: true } }) },
        ...(onAssistantPage ? [] : [{ id: 'assistant', group: 'Aktionen', label: 'Assistent fragen', icon: <MessageSquare />, keywords: 'ki claude chat hilfe', run: () => openAssistant() }]),
        ...(character.isDemo ? [{ id: 'demo-off', group: 'Aktionen', label: 'Demo-Modus beenden', icon: <FlaskConical />, run: () => void endDemo() }] : []),
        ...NAV.flatMap((g) => g.items.map((i) => ({ id: i.to, group: g.label, label: i.label, icon: i.icon, keywords: i.keywords, run: () => nav(i.to) }))),
      ]
    : [
        { id: 'demo-on', group: 'Aktionen', label: 'Demo-Modus starten', icon: <FlaskConical />, keywords: 'beispiel ausprobieren', run: () => void run(loadDemo.mutateAsync(), 'Demo-Charakter geladen.') },
        { id: '/', group: 'Seiten', label: 'Start', icon: NAV[0].items[0].icon, run: () => nav('/') },
        { id: '/einstellungen', group: 'Seiten', label: 'Einstellungen', icon: NAV[3].items[2].icon, run: () => nav('/einstellungen') },
      ];

  return (
    <div className={`shell${dock && character ? ' dock-open' : ''}${drawer ? ' nav-open' : ''}`}>
      <Ambient />
      <nav className="nav" aria-label="Hauptnavigation" ref={navRef}>
        <span className="nav-ind" aria-hidden />
        <Brand />
        <button type="button" className="nav-search" onClick={() => { setDrawer(false); setPalette(true); }}>
          <Search aria-hidden /><span className="grow">Suchen …</span><span className="kbd">{SHORTCUT}</span>
        </button>
        {character && NAV.map((g) => (
          <div className="nav-group" key={g.label}>
            <div className="nav-label">{g.label}</div>
            {g.items.map((i) => <NavLink key={i.to} to={i.to} end={i.to === '/'} className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>{i.icon}{i.label}</NavLink>)}
          </div>
        ))}
        {!character && (
          <div className="nav-group">
            <NavLink to="/" end className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>{NAV[0].items[0].icon}Start</NavLink>
            <NavLink to="/einstellungen" className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>{NAV[3].items[2].icon}Einstellungen</NavLink>
          </div>
        )}
        <div className="nav-foot">
          <div>Spieldaten: Patch {b.gameVersion.version} · <span className="en" lang="en">{b.gameVersion.league}</span></div>
          <div>App {b.appVersion} · {transport.local ? 'läuft im Browser' : 'läuft lokal'}</div>
        </div>
      </nav>
      <button type="button" className="nav-scrim" aria-label="Navigation schließen" onClick={() => setDrawer(false)} />

      <div className="main" inert={drawer}>
        <header className="topbar">
          <Button className="only-compact" variant="ghost" iconOnly icon={<Menu />} aria-expanded={drawer} onClick={() => setDrawer(true)}>Navigation öffnen</Button>
          {character ? (
            <>
              <label className="sr-only" htmlFor="char-switch">Aktiver Charakter</label>
              <select id="char-switch" className="select auto capped" value={character.id} onChange={(e) => run(activate.mutateAsync(e.target.value))}>
                {b.characters.map((c) => <option key={c.id} value={c.id}>{c.name} · Level {c.level}{c.ascendancy || c.className ? ` ${c.ascendancy || c.className}` : ''}{c.isDemo ? ' (Demo)' : ''}</option>)}
              </select>
              <span className="hide-narrow"><Badge>{character.league || b.gameVersion.league}</Badge></span>
              <div className="grow only-wide" />
              <Button className="only-compact" variant="ghost" iconOnly icon={<Search />} onClick={() => setPalette(true)}>Suchen</Button>
              <Button className="only-wide" icon={<BookOpen />} variant="ghost" onClick={() => nav('/charakter?import=1')}>Charakter aktualisieren</Button>
              {!onAssistantPage && <Button className="only-wide" icon={<MessageSquare />} variant={dock ? 'default' : 'primary'} aria-expanded={dock} onClick={() => setDock(!dock)}>{dock ? 'Assistent ausblenden' : 'Assistent fragen'}</Button>}
              {!onAssistantPage && <Button className="only-compact" icon={<MessageSquare />} iconOnly variant={dock ? 'default' : 'primary'} aria-expanded={dock} onClick={() => setDock(!dock)}>{dock ? 'Assistent ausblenden' : 'Assistent fragen'}</Button>}
            </>
          ) : <><span className="muted small grow">Noch kein Charakter angelegt</span><Button className="only-compact" variant="ghost" iconOnly icon={<Search />} onClick={() => setPalette(true)}>Suchen</Button></>}
        </header>
        {character?.isDemo && (
          <div className="demo-banner" role="status">
            <strong>Demo-Modus</strong>
            <span className="grow"><span className="hide-narrow">„{character.name}“ ist ein </span>Beispielcharakter mit erfundener Ausrüstung.<span className="hide-narrow"> Nichts davon stammt aus deinem Account.</span></span>
            <Button size="sm" busy={removeDemo.isPending} onClick={endDemo}>Demo-Modus beenden</Button>
          </div>
        )}
        {transport.local && !noteHidden && (
          <div className="demo-banner info" role="note">
            <strong>Browser-Ausgabe</strong>
            <span className="grow">Deine Daten bleiben nur in diesem Browser<span className="hide-narrow">; die offizielle API und die Kurse von poe.ninja sind hier nicht erreichbar</span>.</span>
            <Button size="sm" variant="ghost" iconOnly icon={<X />} onClick={hideNote}>Hinweis ausblenden</Button>
          </div>
        )}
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
                <Route path="/passive-tree" element={<TreePage />} />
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

      {character && (
        <nav className="tabbar" aria-label="Schnellzugriff" inert={drawer}>
          {TABBAR.map((i) => <NavLink key={i.to} to={i.to} end={i.to === '/'} className={({ isActive }) => `tabbar-item${isActive ? ' active' : ''}`}>{i.icon}<span>{i.label.replace('Gear-', '').replace('Item-', '')}</span></NavLink>)}
          <button type="button" className="tabbar-item" aria-expanded={drawer} onClick={() => setDrawer(true)}><Menu aria-hidden /><span>Mehr</span></button>
        </nav>
      )}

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
      {palette && <Palette commands={commands} onClose={() => setPalette(false)} onAsk={character && !onAssistantPage ? (question) => openAssistant(question) : undefined} />}
    </div>
  );
}
