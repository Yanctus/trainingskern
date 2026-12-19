// Build-Links von Seiten, die einen Path-of-Building-Code unter einer festen Adresse bereitstellen.
// Die Zuordnung Link → Code-Adresse stammt aus Path of Building PoE2 (src/Modules/BuildSiteTools.lua) –
// es sind dieselben Adressen, die Path of Building bei „Import from website“ abruft.
// Guide-Seiten ohne eine solche Adresse (z. B. Mobalytics) stehen bewusst nicht hier und werden nie abgerufen.

export interface BuildLink { site: string; id: string; pageUrl: string; rawUrl: string }

const ID = '([A-Za-z0-9_-]{1,64})';
const SITES: { site: string; key: string; re: RegExp; page: (id: string) => string; raw: (id: string) => string }[] = [
  { site: 'poe.ninja', key: 'poeninja', re: new RegExp(`^(?:https?://)?(?:www\\.)?poe2?\\.ninja/(?:poe2/)?pob/${ID}/?$`, 'i'), page: (id) => `https://poe.ninja/poe2/pob/${id}`, raw: (id) => `https://poe.ninja/poe2/pob/raw/${id}` },
  { site: 'pobb.in', key: 'pobbin', re: new RegExp(`^(?:https?://)?pobb\\.in/${ID}/?$`, 'i'), page: (id) => `https://pobb.in/${id}`, raw: (id) => `https://pobb.in/pob/${id}` },
  { site: 'Maxroll', key: 'maxroll', re: new RegExp(`^(?:https?://)?maxroll\\.gg/poe2/pob/${ID}/?$`, 'i'), page: (id) => `https://maxroll.gg/poe2/pob/${id}`, raw: (id) => `https://maxroll.gg/poe2/api/pob/${id}` },
  { site: 'pob.codes', key: 'pobcodes', re: new RegExp(`^(?:https?://)?pob\\.codes/b/${ID}/?$`, 'i'), page: (id) => `https://pob.codes/b/${id}`, raw: (id) => `https://api.pob.codes/${id}/raw` },
  { site: 'poe2db.tw', key: 'poe2db', re: new RegExp(`^(?:https?://)?poe2db\\.tw/pob/${ID}/?$`, 'i'), page: (id) => `https://poe2db.tw/pob/${id}`, raw: (id) => `https://poe2db.tw/pob/${id}/raw` },
  { site: 'Pastebin', key: 'pastebin', re: new RegExp(`^(?:https?://)?pastebin\\.com/${ID}/?$`, 'i'), page: (id) => `https://pastebin.com/${id}`, raw: (id) => `https://pastebin.com/raw/${id}` },
  { site: 'Rentry', key: 'rentry', re: new RegExp(`^(?:https?://)?rentry\\.co/${ID}/?$`, 'i'), page: (id) => `https://rentry.co/${id}`, raw: (id) => `https://rentry.co/paste/${id}/raw` },
];

/** Namen der Seiten, deren Build-Links aufgelöst werden können. */
export const BUILD_LINK_SITES = SITES.map((s) => s.site);

/** Erkennt einen Build-Link (auch „pob2://poeninja/…“) und liefert die Adresse des Codes; sonst null. */
export function resolveBuildLink(text: string): BuildLink | null {
  const t = text.trim();
  if (!t || /\s/.test(t)) return null;
  const proto = new RegExp(`^pob2:/*([a-z0-9]+)/+${ID}/?$`, 'i').exec(t);
  if (proto) {
    const s = SITES.find((x) => x.key === proto[1]!.toLowerCase());
    return s ? { site: s.site, id: proto[2]!, pageUrl: s.page(proto[2]!), rawUrl: s.raw(proto[2]!) } : null;
  }
  for (const s of SITES) {
    const m = s.re.exec(t);
    if (m) return { site: s.site, id: m[1]!, pageUrl: s.page(m[1]!), rawUrl: s.raw(m[1]!) };
  }
  return null;
}
