// /llms-full.txt: every essay (latest and earlier versions) and every paper abstract, concatenated as Markdown.
import fs from 'node:fs';
import path from 'node:path';
import writing from '../data/generated/writing.json';
import papers from '../data/generated/papers.json';
import { SITE } from '../config';
import { SUMMARY, WELCOME } from '../llmsIntro';

export function GET() {
  const parts: string[] = [
    `# Brandon S. Byers, D.Sc.: full text\n\n${SUMMARY}\n\n${WELCOME}\nBelow: all essays as published here (Markdown with front matter, exactly as served at each essay.md URL), followed by every paper abstract. Generated at build time.\n`,
    '# Essays\n',
  ];
  for (const s of writing.series as any[]) {
    for (const v of [...s.versions].reverse()) {
      const file = path.join(process.cwd(), 'public', 'writing', s.slug, `v${v.v}`, 'essay.md');
      parts.push(`\n<!-- source: ${SITE}${v.url}essay.md · sha256 ${v.sha256} -->\n\n` + fs.readFileSync(file, 'utf8'));
    }
  }
  parts.push('\n# Papers\n');
  for (const p of papers.papers as any[]) {
    const authors = p.authors.map((a: any) => a.name).join(', ') + (p.authors_truncated ? ', et al.' : '');
    parts.push(`\n## ${p.title}\n\n${authors}. ${p.venue}, ${p.year}.${p.doi ? ` DOI: ${p.doi}.` : ''} Page: ${SITE}/papers/${p.id}/\n\n${p.abstract || '(No abstract available.)'}\n`);
  }
  return new Response(parts.join('\n'), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
}
