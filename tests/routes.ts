export const ROUTES = [
  '/', '/work-with-me/', '/writing/', '/writing/when-scarcity-inverts/', '/writing/when-scarcity-inverts/v4/',
  '/writing/circular-economy-is-about-mitigating-entropy/', '/papers/', '/papers/byers-2025-data-carriers-circular-construction/',
  '/talks/', '/constellation/', '/shelf/', '/listening/', '/margins/', '/cv/', '/colophon/', '/404.html',
];
export const slug = (r: string) => (r === '/' ? 'home' : r.replace(/^\/|\/$/g, '').replace(/\//g, '_').replace('.html', ''));
