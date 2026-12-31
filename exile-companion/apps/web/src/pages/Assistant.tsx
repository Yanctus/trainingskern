// KI-Assistent als ganze Seite: Gespräch, Beispiel-Fragen, Status und offene Bestätigungen.
import { Link } from 'react-router-dom';
import { useApp } from '../App.tsx';
import { transport } from '../api.ts';
import { ChatPanel } from '../chat.tsx';
import { Badge, Note, Page, Panel } from '../ui.tsx';

export function AssistantPage() {
  const { characterId, boot } = useApp();
  const ai = boot.ai;
  const claude = ai.configured && ai.enabled;
  const viaAccount = ai.source === 'host';
  return (
    <Page title="KI-Assistent" sub="Fragen zu deinem Charakter, beantwortet aus deinen gespeicherten Daten. Zahlen kommen aus der Berechnungslogik der App – der Assistent erklärt und berät, er rechnet nicht selbst.">
      <div className="grid side">
        <Panel flush><ChatPanel characterId={characterId} /></Panel>
        <div className="stack">
          <Panel title="Modus">
            <div className="stack tight">
              <div><Badge tone={claude ? 'gold' : undefined}>{claude ? `Claude · ${ai.model}` : 'Lokaler Assistent (Regeln)'}</Badge></div>
              {claude
                ? <p className="small muted">{viaAccount
                  ? 'Deine Fragen und die dafür nötigen Charakterdaten gehen über dein Claude-Konto an Claude und zählen zu dessen Nutzung. Vor der ersten Frage wirst du um Zustimmung gebeten. Die Antworten stützen sich auf die Werkzeuge der App.'
                  : 'Deine Fragen und die dafür nötigen Charakterdaten gehen an die Claude API. Die Antworten stützen sich auf die Werkzeuge der App.'}</p>
                : <p className="small muted">{transport.local ? 'Es antwortet' : 'Ohne API-Schlüssel antwortet'} der lokale Assistent (Regeln): Er erkennt die gängigen Fragen und antwortet direkt aus der Berechnungslogik. Freie Formulierungen versteht er nur begrenzt. {ai.configured ? <>Der KI-Modus ist unter <Link to="/einstellungen">Einstellungen</Link> ausgeschaltet.</> : transport.local ? 'Claude steht in dieser Ansicht nicht zur Verfügung.' : <>Einen Schlüssel hinterlegst du unter <Link to="/einstellungen">Einstellungen</Link>.</>}</p>}
              <Note>Schlägt der Assistent eine Änderung an deiner Ausrüstung vor, erscheint sie als Vorschlag mit „Bestätigen und ausrüsten“ und „Verwerfen“. Ohne deine Bestätigung wird nichts gespeichert.</Note>
            </div>
          </Panel>
        </div>
      </div>
    </Page>
  );
}
