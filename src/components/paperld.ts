import { SITE } from '../config';
export const paperLd = (p: any) => {
  const authors = p.authors.map((a: any) => (a.me ? { '@type': 'Person', '@id': `${SITE}/#person`, name: a.name } : { '@type': 'Person', name: a.name, ...(a.orcid ? { sameAs: `https://orcid.org/${a.orcid}` } : {}) }));
  const base = { name: p.title, url: `${SITE}/papers/${p.id}/`, ...(p.doi ? { identifier: `https://doi.org/${p.doi}`, sameAs: `https://doi.org/${p.doi}` } : {}), ...(p.abstract ? { abstract: p.abstract } : {}) };
  if (p.type === 'dataset') return { '@context': 'https://schema.org', '@type': 'Dataset', ...base, creator: authors, datePublished: p.date || String(p.year), description: p.abstract || p.title, publisher: { '@type': 'Organization', name: p.venue } };
  return { '@context': 'https://schema.org', '@type': 'ScholarlyArticle', ...base, headline: p.title.slice(0, 110), author: authors, datePublished: p.date || String(p.year),
    isPartOf: { '@type': 'Periodical', name: p.venue }, ...(p.keywords?.length ? { keywords: p.keywords } : {}), ...(p.oa_pdf_url ? { isAccessibleForFree: true } : {}) };
};
