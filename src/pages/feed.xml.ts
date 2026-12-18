import rss from '@astrojs/rss';
import writing from '../data/generated/writing.json';
import { SITE } from '../config';

export function GET() {
  const items = writing.series.map((s: any) => {
    const v = s.versions[s.versions.length - 1];
    return {
      title: v.title + (v.subtitle ? `: ${v.subtitle}` : ''),
      pubDate: new Date(v.date + 'T12:00:00Z'),
      description: v.summary,
      link: `/writing/${s.slug}/`,
      categories: v.tags,
      customData: `<dc:creator>Brandon S. Byers, D.Sc.</dc:creator>`,
    };
  });
  return rss({
    title: 'Brandon S. Byers, D.Sc.: writing',
    description: 'Essays on circular construction, product passports, decentralized data, intellectual property and human agency. Each essay has a versioned Markdown source.',
    site: SITE,
    items,
    xmlns: { dc: 'http://purl.org/dc/elements/1.1/' },
    customData: '<language>en</language>',
  });
}
