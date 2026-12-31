// Einstieg der Browser-Ausgabe: erst die Fachlogik starten, dann dieselbe Oberfläche wie in der lokalen Installation zeigen.
import { StrictMode, useEffect } from 'react';
import { createRoot } from 'react-dom/client';
import { MemoryRouter, useLocation, useNavigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import '@fontsource-variable/fraunces/full.css';
import '@fontsource-variable/fraunces/full-italic.css';
import '@fontsource-variable/hanken-grotesk';
import '@fontsource-variable/jetbrains-mono';
import '../../web/src/styles/theme.css';
import '../../web/src/styles/app.css';
import { hostFeatures } from './backend.ts';
import { App } from '../../web/src/App.tsx';
import { ToastProvider } from '../../web/src/ui.tsx';

// Im Artefakt ist nur ein einfacher #name als Adresse erlaubt: jede Seite bekommt einen.
const VIEWS: Record<string, string> = { '/': 'dashboard', '/charakter': 'charakter', '/equipment': 'equipment', '/ziel-build': 'ziel-build', '/optimizer': 'optimizer', '/trade': 'trade', '/vergleich': 'vergleich', '/skills': 'skills', '/passive-tree': 'passive-tree', '/leveling': 'leveling', '/farming': 'farming', '/budget': 'budget', '/assistent': 'assistent', '/historie': 'historie', '/einstellungen': 'einstellungen' };
const pathOf = (hash: string) => Object.entries(VIEWS).find(([, name]) => `#${name}` === hash)?.[0];

function HashSync() {
  const loc = useLocation();
  const nav = useNavigate();
  useEffect(() => {
    const name = VIEWS[loc.pathname];
    if (name && location.hash !== `#${name}`) { try { history.replaceState(null, '', `#${name}`); } catch { /* Adresse lässt sich nicht setzen: die Seite funktioniert trotzdem */ } }
  }, [loc.pathname]);
  useEffect(() => {
    const onHash = () => { const p = pathOf(location.hash); if (p) nav(p); };
    addEventListener('hashchange', onHash);
    return () => removeEventListener('hashchange', onHash);
  }, [nav]);
  return null;
}

const client = new QueryClient({ defaultOptions: { queries: { staleTime: 15_000, retry: 0, refetchOnWindowFocus: false } } });
// Der Status des Assistenten steht in mehreren Antworten: nach einer Änderung alles neu laden.
hostFeatures.onChange = () => void client.invalidateQueries();

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[pathOf(location.hash) ?? '/']}>
        <ToastProvider>
          <HashSync />
          <App />
        </ToastProvider>
      </MemoryRouter>
    </QueryClientProvider>
  </StrictMode>,
);
