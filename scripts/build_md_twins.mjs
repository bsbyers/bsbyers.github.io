// Postbuild: write a Markdown twin next to every HTML page (/papers/ -> /papers/index.md).
// Essay pages declare <meta name="md-source"> and get their exact source file instead of a conversion.
import fs from 'node:fs';
import path from 'node:path';
import TurndownService from 'turndown';

const dist = path.resolve(process.argv[2] || 'dist');
const SITE = 'https://bsbyers.github.io';

const td = new TurndownService({ headingStyle: 'atx', codeBlockStyle: 'fenced', bulletListMarker: '-', emDelimiter: '*' });
td.remove(['script', 'style', 'svg', 'canvas', 'button', 'iframe', 'noscript', 'template', 'form']);
td.addRule('hidden', {
  filter: (node) =>
    node.nodeType === 1 &&
    (node.getAttribute('aria-hidden') === 'true' || node.hasAttribute('data-md-skip') || node.hasAttribute('hidden') ||
      /\b(sr-agent|skip)\b/.test(node.getAttribute('class') || '')),
  replacement: () => '',
});
td.addRule('summary', { filter: 'summary', replacement: (c) => `\n**${c.trim()}**\n\n` });
td.addRule('absLinks', {
  filter: (node) => node.nodeName === 'A' && node.getAttribute('href'),
  replacement: (content, node) => {
    let href = node.getAttribute('href');
    if (href.startsWith('/')) href = SITE + href;
    if (href.startsWith('#') || !content.trim()) return content;
    return `[${content.trim()}](${href})`;
  },
});

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else if (e.name.endsWith('.html')) out.push(p);
  }
  return out;
}

let n = 0;
for (const file of walk(dist)) {
  const html = fs.readFileSync(file, 'utf8');
  const target = file.endsWith('index.html') ? file.replace(/index\.html$/, 'index.md') : file.replace(/\.html$/, '.md');
  const rel = '/' + path.relative(dist, file).replace(/index\.html$/, '').replace(/\\/g, '/');
  const src = html.match(/<meta name="md-source" content="([^"]+)"/);
  if (src) {
    fs.copyFileSync(path.join(dist, src[1]), target);
    n++;
    continue;
  }
  const title = (html.match(/<title>([^<]*)<\/title>/) || [, ''])[1].replace(/&amp;/g, '&').replace(/&#39;/g, "'");
  const desc = (html.match(/<meta name="description" content="([^"]*)"/) || [, ''])[1].replace(/&amp;/g, '&').replace(/&#39;/g, "'");
  const main = (html.match(/<main[^>]*>([\s\S]*)<\/main>/) || [, ''])[1];
  let md = td.turndown(main).replace(/\n{3,}/g, '\n\n').trim();
  const header = `---\ntitle: ${JSON.stringify(title)}\nurl: ${SITE}${rel.replace(/\.html$/, '')}\nauthor: "Brandon S. Byers, D.Sc."\ndescription: ${JSON.stringify(desc)}\nformat: Markdown twin of the HTML page, generated at build time\n---\n\n`;
  fs.writeFileSync(target, header + md + '\n');
  n++;
}
console.log(`md twins: ${n} written`);
