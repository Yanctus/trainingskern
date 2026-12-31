// Einstellungen: Trade-Links, KI, offizielle API, Datenquellen, Spielversion und Regeln, Demo-Modus, Grenzen der App.
// Läuft auch ohne aktiven Charakter und nutzt deshalb nur den Startzustand (boot), nicht den Charakter-Kontext.
import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { ExternalLink, KeyRound, Plus, RefreshCw, RotateCcw, Save, Trash2 } from 'lucide-react';
import type * as C from '@exile/core';
import { api, transport, useAct, type Bootstrap, type DataSource, type GameVersion, type Settings } from '../api.ts';
import { Badge, Button, Checkbox, Confirm, CopyButton, ErrorNote, Note, NumField, Page, Panel, SelectField, TextField, currency, fmtDate, useAsk, useRun } from '../ui.tsx';
import { VerifyBadge } from './Leveling.tsx';

interface SettingsView { settings: Settings; redirectUri: string }
const SOURCE_STATUS: Record<string, { label: string; tone?: 'up' | 'warn' | 'down' }> = { ok: { label: 'bereit', tone: 'up' }, unknown: { label: 'noch nicht abgerufen' }, error: { label: 'Fehler', tone: 'down' }, 'rate-limited': { label: 'Rate-Limit erreicht', tone: 'warn' }, schema: { label: 'unerwartetes Format', tone: 'down' }, local: { label: 'lokal', tone: 'up' } };
const SOURCE_KIND: Record<string, string> = { lokal: 'lokal', online: 'online', browser: 'öffnet im Browser', manuell: 'von Hand' };

function TradeSettings({ s }: { s: Settings }) {
  const [mode, setMode] = useState(s.tradeLinkMode);
  const [ref, setRef] = useState(s.referenceCurrency);
  const run = useRun();
  const save = useAct(() => api('/settings', { method: 'PATCH', body: { tradeLinkMode: mode, referenceCurrency: ref.trim() || 'divine' } }), { refresh: 'all' });
  return (
    <Panel title="Trade-Suche und Währung">
      <form className="stack" onSubmit={(e) => { e.preventDefault(); run(save.mutateAsync(), 'Einstellungen gespeichert.'); }}>
        <div className="form-grid wide">
          <SelectField label="Filter an die offizielle Handelsseite übergeben" value={mode} onChange={setMode} options={[{ value: 'none', label: 'Nicht übergeben – Seite öffnen, Filter von Hand eintragen (Standard)' }, { value: 'q-param', label: 'Als Link-Parameter „q“ (nicht verifiziert)' }, { value: 'path-gzip', label: 'Als komprimierter Pfad (nicht verifiziert)' }]} />
          <TextField label="Referenzwährung" value={ref} onChange={setRef} list="ref-currencies" hint="In dieser Währung rechnet die Seite „Budget“." />
          <datalist id="ref-currencies">{['divine', 'exalted', 'chaos'].map((c) => <option key={c} value={c}>{currency(c)}</option>)}</datalist>
        </div>
        <Note tone={mode === 'none' ? 'info' : 'warn'}>
          Für vorbefüllte Suchlinks gibt es keine offiziell dokumentierte Methode. Die beiden Link-Formate stammen aus dem Quelltext von Path of Building und wurden mit dieser App nicht gegen die Handelsseite getestet. {mode === 'none' ? 'Deshalb öffnet „Auf PoE Trade suchen“ in der Standardeinstellung nur die Suchseite deiner Liga; die vollständigen Filter stehen daneben zum Übertragen.' : 'Wenn der Link bei dir keine oder falsche Filter setzt, stelle hier auf „Nicht übergeben“ zurück. Die Filterliste zum Übertragen von Hand bleibt immer sichtbar.'} Die App ruft in keinem Fall Angebote ab.
        </Note>
        <div className="form-actions"><Button type="submit" variant="primary" icon={<Save />} busy={save.isPending}>Speichern</Button></div>
      </form>
    </Panel>
  );
}

function AiSettings({ boot }: { boot: Bootstrap }) {
  const [model, setModel] = useState(boot.settings.aiModel);
  const [enabled, setEnabled] = useState(boot.settings.aiEnabled);
  const [key, setKey] = useState('');
  const [confirmDel, setConfirmDel] = useState(false);
  const run = useRun();
  const save = useAct(() => api('/settings', { method: 'PATCH', body: { aiModel: model.trim(), aiEnabled: enabled } }), { refresh: 'all' });
  const saveKey = useAct(() => api('/secrets/anthropic', { method: 'PUT', body: { value: key.trim() } }), { refresh: 'all', onDone: () => setKey('') });
  const delKey = useAct(() => api('/secrets/anthropic', { method: 'DELETE' }), { refresh: 'all', onDone: () => setConfirmDel(false) });
  const ai = boot.ai;
  // Browser-Ausgabe: kein Schlüssel, kein wählbares Modell – Claude kommt über das Konto des Betrachters.
  const hosted = Boolean(transport.local);
  return (
    <Panel title="KI-Assistent">
      <div className="stack">
        <div className="row tight">
          <Badge tone={ai.configured && ai.enabled ? 'gold' : undefined}>{ai.configured && ai.enabled ? `Claude aktiv · ${ai.model}` : 'Lokaler Assistent (Regeln) aktiv'}</Badge>
          <Badge tone={ai.configured ? 'up' : undefined}>{ai.source === 'host' ? 'Zugang über dein Claude-Konto' : hosted ? 'Claude in dieser Ansicht nicht verfügbar' : ai.source === 'stored' ? `Schlüssel hinterlegt${boot.aiKey.updatedAt ? ` am ${fmtDate(boot.aiKey.updatedAt)}` : ''}` : ai.source === 'environment' ? 'Zugang aus der Umgebung des Servers' : 'kein Schlüssel hinterlegt'}</Badge>
        </div>
        <form className="stack" onSubmit={(e) => { e.preventDefault(); run(save.mutateAsync(), 'KI-Einstellungen gespeichert.'); }}>
          <Checkbox label="Claude für den Assistenten und die Screenshot-Auswertung verwenden, wenn ein Zugang vorhanden ist" checked={enabled} onChange={setEnabled} />
          {!hosted && <div className="form-grid wide"><TextField label="Modell" value={model} onChange={setModel} hint="Modell-ID der Claude API, z. B. claude-opus-5-5" /></div>}
          <div className="form-actions"><Button type="submit" variant="primary" icon={<Save />} busy={save.isPending}>Speichern</Button></div>
        </form>
        {!hosted && <form className="stack" onSubmit={(e) => { e.preventDefault(); if (key.trim().length >= 20) run(saveKey.mutateAsync(), 'Schlüssel verschlüsselt gespeichert.'); }}>
          <div className="form-grid wide"><TextField label="API-Schlüssel der Claude API" type="password" value={key} onChange={setKey} placeholder={boot.aiKey.set ? 'Neuen Schlüssel eintragen, um den alten zu ersetzen' : 'sk-ant-…'} hint="Wird verschlüsselt in der lokalen Datenbank abgelegt und nie wieder angezeigt." /></div>
          <div className="form-actions">
            {boot.aiKey.set && <Button variant="danger" icon={<Trash2 />} onClick={() => setConfirmDel(true)}>Schlüssel löschen</Button>}
            <Button type="submit" icon={<KeyRound />} busy={saveKey.isPending} disabled={key.trim().length < 20}>Schlüssel speichern</Button>
          </div>
        </form>}
        <Note>{hosted
          ? 'Mit Claude gehen deine Frage und die dafür nötigen Charakterdaten über dein Claude-Konto an Claude und zählen zu dessen Nutzung; vor dem ersten Mal wirst du um Zustimmung gebeten. Einen API-Schlüssel braucht und speichert diese Ausgabe nicht. Ohne Claude bleibt alles in diesem Browser: Der regelbasierte Assistent beantwortet die gängigen Fragen direkt aus der Berechnungslogik. Screenshots kann nur Claude auslesen.'
          : 'Mit Claude gehen deine Frage und die dafür nötigen Charakterdaten an die Claude API von Anthropic. Ohne Schlüssel bleibt alles lokal: Der regelbasierte Assistent beantwortet die gängigen Fragen direkt aus der Berechnungslogik. Screenshots kann nur Claude auslesen.'}</Note>
      </div>
      <Confirm open={confirmDel} danger title="Schlüssel löschen?" confirmLabel="Löschen" busy={delKey.isPending} onClose={() => setConfirmDel(false)} onConfirm={() => run(delKey.mutateAsync(), 'Schlüssel gelöscht.')}>Der gespeicherte API-Schlüssel wird entfernt. Der Assistent arbeitet danach mit den lokalen Regeln weiter.</Confirm>
    </Panel>
  );
}

function PoeSettings({ boot, view }: { boot: Bootstrap; view: SettingsView | undefined }) {
  const [clientId, setClientId] = useState(boot.settings.poeClientId);
  const [contact, setContact] = useState(boot.settings.poeContact);
  const qc = useQueryClient();
  const run = useRun();
  const save = useAct(() => api('/settings', { method: 'PATCH', body: { poeClientId: clientId.trim(), poeContact: contact.trim() } }), { refresh: 'all' });
  const start = useAct(() => api<{ url: string }>('/oauth/poe/start', { body: {} }), { refresh: 'none', onDone: (r) => { window.open(r.url, '_blank', 'noopener'); } });
  const disconnect = useAct(() => api('/oauth/poe/disconnect', { body: {} }), { refresh: 'all' });
  const ready = boot.settings.poeClientId.trim().length > 0 && boot.settings.poeContact.trim().length > 0;
  return (
    <Panel title="Offizielle Path-of-Exile-API (OAuth)">
      <div className="stack">
        <div className="row tight">
          <Badge tone={boot.poe.connected ? 'up' : undefined}>{boot.poe.connected ? `Verbunden${boot.poe.username ? ` als ${boot.poe.username}` : ''}` : 'Nicht verbunden'}</Badge>
          {boot.poe.connected && boot.poe.expiresAt && <Badge>Zugang gültig bis {fmtDate(boot.poe.expiresAt)}</Badge>}
        </div>
        <Note>Für die offizielle API brauchst du eine eigene, bei Grinding Gear Games registrierte OAuth-Anwendung (Client-ID). GGG vergibt sie auf Anfrage; ohne sie funktioniert die App vollständig über Einfügen, Datei-Import und manuelle Eingabe. Die Anmeldung läuft mit PKCE im Browser – die App sieht dein Passwort nie. Der Ablauf ist nach der offiziellen Dokumentation umgesetzt, konnte aber ohne Client-ID nicht live getestet werden.</Note>
        <form className="stack" onSubmit={(e) => { e.preventDefault(); run(save.mutateAsync(), 'API-Einstellungen gespeichert.'); }}>
          <div className="form-grid wide">
            <TextField label="Client-ID deiner OAuth-Anwendung" value={clientId} onChange={setClientId} />
            <TextField label="Kontakt für den User-Agent" value={contact} onChange={setContact} placeholder="z. B. eine E-Mail-Adresse" hint="GGG verlangt eine Kontaktangabe im User-Agent jeder Anfrage. Sie wird nur an die offizielle API gesendet." />
          </div>
          {view && <div className="row tight"><span className="small muted">Redirect-URI für die Registrierung:</span><code className="en small">{view.redirectUri}</code><CopyButton text={view.redirectUri} /></div>}
          <div className="form-actions">
            {boot.poe.connected
              ? <Button variant="danger" busy={disconnect.isPending} onClick={() => run(disconnect.mutateAsync(), 'Verbindung getrennt, Zugangsdaten gelöscht.')}>Verbindung trennen</Button>
              : <Button icon={<ExternalLink />} busy={start.isPending} disabled={!ready} onClick={() => run(start.mutateAsync(), 'Anmeldung im neuen Tab geöffnet.')}>Mit Path of Exile verbinden</Button>}
            <Button icon={<RefreshCw />} onClick={() => run(qc.invalidateQueries(), 'Status aktualisiert.')}>Status aktualisieren</Button>
            <Button type="submit" variant="primary" icon={<Save />} busy={save.isPending}>Speichern</Button>
          </div>
          {!ready && !boot.poe.connected && <p className="xs faint">Zum Verbinden zuerst Client-ID und Kontakt speichern.</p>}
        </form>
      </div>
    </Panel>
  );
}

const SWITCHABLE = ['poe-api', 'poe-ninja', 'anthropic', 'pob-bridge'];
function rateLimitText(rl: unknown): string {
  if (!rl || typeof rl !== 'object') return '–';
  const e = Object.entries(rl as Record<string, unknown>).filter(([, v]) => v != null && v !== '');
  return e.length ? e.map(([k, v]) => `${k}: ${String(v)}`).join(' · ') : '–';
}

function Sources({ sources }: { sources: DataSource[] }) {
  const run = useRun();
  const toggle = useAct((v: { key: string; enabled: boolean }) => api(`/datasources/${v.key}`, { method: 'PATCH', body: { enabled: v.enabled } }), { refresh: 'all' });
  return (
    <Panel title="Datenquellen" flush tip="Jede Quelle mit ihrem Prüfstand. Die App nutzt nur dokumentierte oder von dir gelieferte Daten und umgeht keine Zugriffs- oder Bot-Schutzmaßnahmen.">
      <div className="table-wrap"><table className="table">
        <thead><tr><th>Quelle</th><th>Prüfstand</th><th>Status</th><th>Rate-Limit (zuletzt gemeldet)</th><th>Aktiv</th></tr></thead>
        <tbody>{sources.map((s) => { const st = SOURCE_STATUS[s.status] ?? { label: s.status }; return (
          <tr key={s.key}>
            <td><div className="row tight"><strong className="small">{s.name}</strong><Badge>{SOURCE_KIND[s.kind] ?? s.kind}</Badge></div><div className="xs muted">{s.description}</div>{s.docsUrl && <a className="xs" href={s.docsUrl} target="_blank" rel="noreferrer">Dokumentation</a>}</td>
            <td className="xs">{s.verification}</td>
            <td><Badge tone={st.tone}>{st.label}</Badge><div className="xs faint">{s.lastSuccessAt ? `Erfolg: ${fmtDate(s.lastSuccessAt)}` : s.lastCheckedAt ? `Geprüft: ${fmtDate(s.lastCheckedAt)}` : ''}</div>{s.lastError && <div className="xs down">{s.lastError}</div>}</td>
            <td className="xs en">{rateLimitText(s.rateLimit)}</td>
            <td>{SWITCHABLE.includes(s.key) ? <Checkbox label={<span className="sr-only">{s.name} aktiv</span>} checked={s.enabled} onChange={(enabled) => run(toggle.mutateAsync({ key: s.key, enabled }), `${s.name} ${enabled ? 'aktiviert' : 'deaktiviert'}.`)} /> : <span className="xs faint">immer</span>}</td>
          </tr>
        ); })}</tbody>
      </table></div>
    </Panel>
  );
}

type RulePath = { key: string; note: string; get: (r: C.GameRules) => number; set: (r: C.GameRules, v: number) => C.GameRules; step?: number; label?: string };
const top = (k: 'maxResistance' | 'resistanceHardCap' | 'endgameResistancePenalty' | 'lifePerStrength' | 'manaPerIntelligence' | 'accuracyPerDexterity' | 'levelCap' | 'maxCharmSlots' | 'deathXpLossPercent'): RulePath => ({ key: k, note: k, get: (r) => r[k], set: (r, v) => ({ ...r, [k]: v }) });
const slotRule = (i: number): RulePath => ({ key: `tablet.slots.${i}`, note: 'tablet.slotsByWaystoneMods', label: `${i + 1} Tablet-Slot${i ? 's' : ''} ab so vielen Waystone-Modifikatoren`, get: (r) => r.tablet.slotsByWaystoneMods[i]?.minMods ?? 0, set: (r, v) => ({ ...r, tablet: { ...r.tablet, slotsByWaystoneMods: r.tablet.slotsByWaystoneMods.map((s, j) => (j === i ? { ...s, minMods: v } : s)) } }) });
const RULES: RulePath[] = [
  top('maxResistance'), top('resistanceHardCap'), top('endgameResistancePenalty'), top('lifePerStrength'), top('manaPerIntelligence'), top('accuracyPerDexterity'), top('levelCap'), top('maxCharmSlots'), top('deathXpLossPercent'),
  { key: 'waystone.maxTier', note: 'waystone.maxTier', get: (r) => r.waystone.maxTier, set: (r, v) => ({ ...r, waystone: { ...r.waystone, maxTier: v } }) },
  { key: 'waystone.areaLevelOffset', note: 'waystone.areaLevelOffset', get: (r) => r.waystone.areaLevelOffset, set: (r, v) => ({ ...r, waystone: { ...r.waystone, areaLevelOffset: v } }) },
  { key: 'tablet.usesDefault', note: 'tablet.usesDefault', get: (r) => r.tablet.usesDefault, set: (r, v) => ({ ...r, tablet: { ...r.tablet, usesDefault: v } }) },
  slotRule(1), slotRule(2),
  { key: 'xp.penaltyFreeAreaLevel', note: 'xp', label: 'XP-Formel: Area Level, ab dem die Toleranz nicht weiter wächst', get: (r) => r.xp.penaltyFreeAreaLevel, set: (r, v) => ({ ...r, xp: { ...r.xp, penaltyFreeAreaLevel: v } }) },
  { key: 'xp.penaltyMultiplier', note: 'xp', label: 'XP-Formel: Faktor des Abzugs', step: 0.01, get: (r) => r.xp.penaltyMultiplier, set: (r, v) => ({ ...r, xp: { ...r.xp, penaltyMultiplier: v } }) },
  { key: 'xp.maxEnemyLevel', note: 'xp', label: 'XP-Formel: höchstes Monster-Level', get: (r) => r.xp.maxEnemyLevel, set: (r, v) => ({ ...r, xp: { ...r.xp, maxEnemyLevel: v } }) },
];

function RulesEditor({ gv, labels }: { gv: GameVersion; labels: Record<string, string> }) {
  const [rules, setRules] = useState<C.GameRules>(gv.rules);
  const [changed, setChanged] = useState<Set<string>>(new Set());
  const [reset, setReset] = useState(false);
  const run = useRun();
  const save = useAct(() => {
    const stamp = `Von dir eingetragen am ${fmtDate(new Date().toISOString())}`;
    const notes = { ...rules.notes };
    for (const r of RULES) if (changed.has(r.key)) notes[r.note] = { status: 'confirmed', source: stamp };
    return api('/game-versions', { body: { id: gv.id, version: gv.version, patch: gv.patch ?? undefined, league: gv.league, rules: { ...rules, notes } } });
  }, { refresh: 'all', onDone: () => setChanged(new Set()) });
  const doReset = useAct(() => api(`/game-versions/${gv.id}/reset-rules`, { body: {} }), { refresh: 'all', onDone: () => setReset(false) });
  return (
    <form className="stack" onSubmit={(e) => { e.preventDefault(); run(save.mutateAsync(), 'Regeln gespeichert.'); }}>
      <Note>Die Regeln steuern Resistenz-Obergrenzen, XP-Rechnung und Tablet-Slots. „Drittquelle“ und „widersprüchlich“ heißt: nicht aus einer offiziellen Quelle belegt – prüfe den Wert im Spiel und trage ihn hier ein. Ein von dir geänderter Wert gilt danach als von dir geprüft.</Note>
      <div className="form-grid">
        {RULES.map((r) => { const n = rules.notes[r.note]; return (
          <NumField key={r.key} label={r.label ?? labels[r.key] ?? r.key} step={r.step} value={r.get(rules)} onChange={(v) => { if (v == null) return; setRules(r.set(rules, v)); setChanged(new Set(changed).add(r.key)); }}
            hint={<span className="row tight">{changed.has(r.key) ? <Badge tone="warn">ungespeicherte Änderung</Badge> : <VerifyBadge status={n?.status ?? 'unverified'} source={n?.source} />}<span className="xs faint">{n?.source}</span></span>} />
        ); })}
      </div>
      <p className="small muted"><strong>{labels['tablet.types'] ?? 'Tablet-Typen'}:</strong> <span className="en" lang="en">{rules.tablet.types.map((t) => t.name).join(', ')}</span> <VerifyBadge status={rules.notes['tablet.types']?.status ?? 'unverified'} source={rules.notes['tablet.types']?.source} /></p>
      <div className="form-actions">
        <Button icon={<RotateCcw />} onClick={() => setReset(true)}>Auf Standard zurücksetzen</Button>
        <Button type="submit" variant="primary" icon={<Save />} busy={save.isPending} disabled={changed.size === 0}>Regeln speichern</Button>
      </div>
      <Confirm open={reset} title="Regeln zurücksetzen?" confirmLabel="Zurücksetzen" danger busy={doReset.isPending} onClose={() => setReset(false)} onConfirm={() => run(doReset.mutateAsync(), 'Regeln auf den mitgelieferten Stand zurückgesetzt.')}><p>Alle Regeln dieser Spielversion werden auf die mitgelieferten Werte und Prüfstände zurückgesetzt. Deine eigenen Einträge gehen dabei verloren.</p></Confirm>
    </form>
  );
}

function Versions({ boot }: { boot: Bootstrap }) {
  const [sel, setSel] = useState(boot.gameVersion.id);
  const [version, setVersion] = useState('');
  const [patch, setPatch] = useState('');
  const [league, setLeague] = useState('');
  const run = useRun();
  const gv = boot.gameVersions.find((g) => g.id === sel) ?? boot.gameVersion;
  const activate = useAct(() => api('/game-versions', { body: { id: gv.id, version: gv.version, patch: gv.patch ?? undefined, league: gv.league, rules: gv.rules, activate: true } }), { refresh: 'all' });
  const add = useAct(() => api<GameVersion>('/game-versions', { body: { version: version.trim(), patch: patch.trim() || undefined, league: league.trim(), rules: { ...boot.gameVersion.rules, version: version.trim(), league: league.trim() }, activate: false } }), { refresh: 'all', onDone: (g) => { setSel(g.id); setVersion(''); setPatch(''); setLeague(''); } });
  const gd = boot.gamedata ?? {};
  const src = gd.source ?? {};
  return (
    <Panel title="Spielversion, Liga und Regeln">
      <div className="stack loose">
        <div className="row bottom">
          <SelectField label="Spielversion" value={sel} onChange={setSel} options={boot.gameVersions.map((g) => ({ value: g.id, label: `${g.version}${g.patch ? ` (${g.patch})` : ''} · ${g.league}${g.isActive ? ' – aktiv' : ''}` }))} />
          {!gv.isActive && <Button busy={activate.isPending} onClick={() => run(activate.mutateAsync(), `Version ${gv.version} ist jetzt aktiv.`)}>Diese Version aktivieren</Button>}
          <span className="xs faint">Zuletzt geändert: {fmtDate(gv.updatedAt)}</span>
        </div>
        <p className="small muted">Spieldaten (Basen, Modifikatoren, Gems): {src.name ?? 'Path of Building (PoE2)'}{src.pobVersion ? ` · PoB ${src.pobVersion}` : ''}{src.commitDate ? ` · Stand ${fmtDate(src.commitDate)}` : ''}{gd.generatedAt ? ` · eingebunden ${fmtDate(gd.generatedAt)}` : ''}{gd.counts ? ` · ${gd.counts.mods} Modifikatoren, ${gd.counts.bases} Basen, ${gd.counts.gems} Gems` : ''}. Empfehlungen, Modifikator-Stufen und Regeln beziehen sich immer auf die aktive Version.</p>
        <RulesEditor key={`${gv.id}:${gv.updatedAt}`} gv={gv} labels={boot.ruleLabels} />
        <form className="stack" onSubmit={(e) => { e.preventDefault(); if (version.trim() && league.trim()) run(add.mutateAsync(), 'Spielversion angelegt. Regeln wurden von der aktiven Version übernommen.'); }}>
          <div className="item-section-title">Neue Spielversion oder Liga anlegen</div>
          <div className="form-grid">
            <TextField label="Version" value={version} onChange={setVersion} placeholder="z. B. 1.1.0" />
            <TextField label="Patch (optional)" value={patch} onChange={setPatch} placeholder="z. B. 1.1.0b" />
            <TextField label="Liga" value={league} onChange={setLeague} placeholder="Name der Liga" />
          </div>
          <div className="form-actions"><Button type="submit" icon={<Plus />} busy={add.isPending} disabled={!version.trim() || !league.trim()}>Version anlegen</Button></div>
        </form>
      </div>
    </Panel>
  );
}

function Demo({ boot }: { boot: Bootstrap }) {
  const run = useRun();
  const has = boot.characters.some((c) => c.isDemo);
  const load = useAct(() => api('/demo/load', { body: {} }), { refresh: 'all' });
  const ask = useAsk();
  const remove = useAct(() => api('/demo', { method: 'DELETE' }), { refresh: 'all' });
  return (
    <Panel title="Demo-Modus">
      <div className="stack">
        <p className="small muted">Der Demo-Charakter ist ein erfundenes Beispiel, mit dem du jede Funktion ausprobieren kannst. Er ist überall als Demo gekennzeichnet; seine Preise sind Beispielwerte, keine Marktdaten.</p>
        <div className="form-actions">
          {has
            ? <Button variant="danger" icon={<Trash2 />} busy={remove.isPending} onClick={async () => { if (await ask({ title: 'Demo-Modus beenden?', text: <p>Der Beispielcharakter und alle Änderungen daran werden entfernt. Du kannst die Demo jederzeit neu laden.</p>, confirmLabel: 'Demo-Modus beenden' })) run(remove.mutateAsync(), 'Demo-Daten entfernt.'); }}>Demo-Modus beenden</Button>
            : <Button variant="primary" busy={load.isPending} onClick={() => run(load.mutateAsync(), 'Demo-Charakter geladen.')}>Demo-Modus starten</Button>}
        </div>
      </div>
    </Panel>
  );
}

export function SettingsPage({ boot }: { boot: Bootstrap }) {
  const view = useQuery({ queryKey: ['settings'], queryFn: () => api<SettingsView>('/settings') });
  const s = boot.settings;
  return (
    <Page title="Einstellungen" sub={`Exile Companion ${boot.appVersion} · ${transport.local ? 'alle Daten liegen nur in diesem Browser.' : 'alle Daten liegen lokal auf diesem Rechner.'}`}>
      <ErrorNote error={view.error} />
      <TradeSettings key={`t:${s.tradeLinkMode}:${s.referenceCurrency}`} s={s} />
      <AiSettings key={`a:${s.aiModel}:${s.aiEnabled}`} boot={boot} />
      <PoeSettings key={`p:${s.poeClientId}:${s.poeContact}`} boot={boot} view={view.data} />
      <Sources sources={boot.dataSources} />
      <Versions boot={boot} />
      <Demo boot={boot} />
      <Panel title="Was die App nicht tut">
        <ul className="bullets">
          <li className="small">Sie automatisiert keine Spielaktionen, greift nicht in den Spielclient oder dessen Speicher ein und liest keine Spieldateien zur Laufzeit.</li>
          <li className="small">Sie kauft nichts und schreibt niemanden an. „Kauf simulieren“ und „Als gekauft anlegen“ ändern nur deine gespeicherten Daten.</li>
          <li className="small">Sie zeigt keine Live-Angebote und erfindet keine Preise oder DPS-Werte. Wo eine Rechengrundlage fehlt, steht „unbekannt“.</li>
          <li className="small">Sie nutzt keine undokumentierten privaten Schnittstellen und umgeht keinen Zugriffs- oder Bot-Schutz.</li>
          <li className="small">API-Zugänge und Schlüssel liegen verschlüsselt in der lokalen Datenbank und werden nie an die Oberfläche zurückgegeben.</li>
        </ul>
      </Panel>
    </Page>
  );
}
