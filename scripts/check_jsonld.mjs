// Every JSON-LD block parses and carries the fields its type needs.
import fs from 'node:fs';
import path from 'node:path';
import { walk, parse } from './_dom.mjs';

const dist = path.resolve(process.argv[2] || 'dist');
const REQ = {
  Person: ['name', 'url'],
  ScholarlyArticle: ['headline', 'author', 'datePublished'],
  VideoObject: ['name', 'description', 'thumbnailUrl', 'uploadDate'],
  Service: ['name', 'provider', 'serviceType'],
  WebSite: ['name', 'url'],
  CollectionPage: ['name', 'url'],
  ItemList: ['itemListElement'],
  Dataset: ['name', 'creator'],
  Book: ['name'],
  ExhibitionEvent: ['name', 'startDate', 'location'],
  PodcastEpisode: ['name', 'url'],
  NewsArticle: ['headline'],
};
const errors = [];
let blocks = 0;
const check = (rel, node) => {
  if (Array.isArray(node)) return node.forEach((n) => check(rel, n));
  if (!node || typeof node !== 'object') return;
  const types = [].concat(node['@type'] || []);
  for (const t of types) for (const k of REQ[t] || []) if (node[k] === undefined || node[k] === null || node[k] === '') errors.push(`${rel}: ${t} missing ${k}`);
  if (node['@graph']) check(rel, node['@graph']);
};
for (const f of walk(dist)) {
  const rel = path.relative(dist, f);
  const doc = parse(fs.readFileSync(f, 'utf8'));
  const scripts = [...doc.querySelectorAll('script[type="application/ld+json"]')];
  if (!scripts.length) errors.push(`${rel}: no JSON-LD`);
  for (const s of scripts) {
    blocks++;
    try { check(rel, JSON.parse(s.textContent)); } catch (e) { errors.push(`${rel}: JSON-LD does not parse (${e.message})`); }
  }
}
for (const f of walk(dist, '.jsonld')) {
  try { check(path.relative(dist, f), JSON.parse(fs.readFileSync(f, 'utf8'))); blocks++; } catch (e) { errors.push(`${f}: ${e.message}`); }
}
if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
console.log(`check_jsonld: ${blocks} blocks OK`);
