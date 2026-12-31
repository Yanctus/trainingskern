#!/usr/bin/env node
// Erzeugt data/tree.json: den Passive Tree aus Path of Building (PoE2), reduziert auf das, was die App braucht.
// Quelle: src/TreeData/<Version>/tree.json im PoB-Repository (MIT; Spieldaten © Grinding Gear Games).
//
// Aufruf: node packages/gamedata/scripts/tree.mjs            (Version und Stand aus data/meta.json)
//         node packages/gamedata/scripts/tree.mjs --ref <commit> --version 1_0
//         node packages/gamedata/scripts/tree.mjs --file <pfad/zu/tree.json>
//
// Die Lage eines Knotens ergibt sich wie in Path of Building aus Gruppe, Umlaufbahn und Platz auf der Bahn:
//   x = Gruppe.x + sin(Winkel) · Radius,  y = Gruppe.y − cos(Winkel) · Radius
import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const REPO = 'PathOfBuildingCommunity/PathOfBuilding-PoE2';
const dataDir = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'data');

/** Wandelt die Rohdaten von PoB in das kompakte Format der App. */
export function distillTree(raw, version) {
  const { orbitRadii, orbitAnglesByOrbit } = raw.constants;
  const groups = raw.groups;
  const nodes = [];
  const known = new Set(Object.keys(raw.nodes).map(Number));
  for (const n of Object.values(raw.nodes)) {
    const g = groups[n.group - 1]; // Gruppennummern zählen ab 1
    if (!g) continue;
    const r = orbitRadii[n.orbit] ?? 0;
    const a = orbitAnglesByOrbit[n.orbit]?.[n.orbitIndex] ?? 0;
    const kind = n.classesStart ? 'classStart' : n.isAscendancyStart ? 'ascStart' : n.isKeystone ? 'keystone' : n.isJewelSocket ? 'jewel' : n.isNotable ? 'notable' : n.isAttribute ? 'attribute' : 'small';
    const out = {
      id: n.skill,
      x: Math.round(g.x + Math.sin(a) * r),
      y: Math.round(g.y - Math.cos(a) * r),
      kind,
      name: n.name ?? '',
      stats: Array.isArray(n.stats) ? n.stats : [],
      out: [...new Set((n.connections ?? []).map((c) => c.id).filter((id) => known.has(id) && id !== n.skill))],
    };
    if (n.ascendancyName) out.asc = n.ascendancyName;
    if (n.classesStart) out.classes = n.classesStart;
    if (n.isOnlyImage) continue; // reine Schmuckbilder ohne Punkt
    nodes.push(out);
  }
  const kept = new Set(nodes.map((n) => n.id));
  for (const n of nodes) n.out = n.out.filter((id) => kept.has(id));
  nodes.sort((a, b) => a.id - b.id);
  const xs = nodes.map((n) => n.x);
  const ys = nodes.map((n) => n.y);
  const classes = raw.classes.map((c) => ({
    name: c.name,
    start: nodes.find((n) => n.classes?.includes(c.name))?.id ?? null,
    ascendancies: (c.ascendancies ?? []).map((a) => ({ name: a.name, start: nodes.find((n) => n.kind === 'ascStart' && n.asc === a.name)?.id ?? null })),
  }));
  return {
    version,
    bounds: { minX: Math.min(...xs), minY: Math.min(...ys), maxX: Math.max(...xs), maxY: Math.max(...ys) },
    classes,
    nodes,
  };
}

export async function buildTree({ ref, version, file }) {
  let text;
  if (file) text = await readFile(file, 'utf8');
  else {
    const url = `https://raw.githubusercontent.com/${REPO}/${ref}/src/TreeData/${version}/tree.json`;
    const res = await fetch(url);
    if (!res.ok) throw new Error(`Download fehlgeschlagen (${res.status}): ${url}`);
    text = await res.text();
  }
  const tree = distillTree(JSON.parse(text), version);
  await writeFile(path.join(dataDir, 'tree.json'), JSON.stringify(tree));
  return tree;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const argOf = (name) => { const i = process.argv.indexOf(name); return i >= 0 ? process.argv[i + 1] : undefined; };
  const meta = JSON.parse(await readFile(path.join(dataDir, 'meta.json'), 'utf8'));
  const version = argOf('--version') ?? meta.latestTreeVersion;
  const tree = await buildTree({ ref: argOf('--ref') ?? meta.source.ref, version, file: argOf('--file') });
  meta.counts.treeNodes = tree.nodes.length;
  meta.treeVersion = version;
  await writeFile(path.join(dataDir, 'meta.json'), JSON.stringify(meta, null, 2));
  console.log(`Passive Tree ${version}: ${tree.nodes.length} Knoten, ${tree.classes.length} Klassen → data/tree.json`);
}
