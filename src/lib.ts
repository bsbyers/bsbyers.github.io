// Shared helpers for pages.
import writing from './data/generated/writing.json';
import papers from './data/generated/papers.json';

export const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
export const longDate = (d: string) => {
  const [y, m, day] = d.split('-');
  if (!m) return y;
  if (!day) return `${MONTHS[+m - 1]} ${y}`;
  return `${+day} ${MONTHS[+m - 1]} ${y}`;
};
export const dotDate = (d: string) => d.slice(0, 7).replace('-', '·');
export const latestVersions = () =>
  (writing.series as any[]).map((s) => ({ ...s.versions[s.versions.length - 1], slug: s.slug, versions: s.versions }));
export const latestFirstAuthorPapers = (n = 4) =>
  (papers.papers as any[]).filter((p) => p.first_author && p.type !== 'dataset').slice(0, n);
export const paper = (id: string) => (papers.papers as any[]).find((p) => p.id === id);
export const VENUE_CHIP: Record<string, string> = {
  linkedin: 'LinkedIn', medium: 'Medium', 'zurich-institute': 'Zurich Institute',
};
// obfuscated mail: the address is assembled in the browser from reversed parts
export const mailParts = (email: string) => {
  const [u, d] = email.split('@');
  return { u: [...u].reverse().join(''), d: [...d].reverse().join('') };
};
