// Facts with href link to where they are shown in full.
// The only fun facts the site may state (Brandon's own, from his previous site; spec section 3).
export const FACTS = [
  { text: 'Through-hiked the John Muir Trail.', tag: 'fact · verified by blisters', r: '-2deg' },
  { text: 'Zürich to Geneva, by bicycle, in one day.', tag: 'fact', r: '1.5deg' },
  { text: 'Erdős number: 4.', tag: 'fact · see the chain', r: '-1deg', href: '/margins/#erdos' },
  { text: 'Optimism is a moral imperative.', tag: 'belief', r: '2.2deg' },
  { text: 'Still writes letters. In cursive.', tag: 'habit · see footer', r: '-2.5deg' },
  { text: 'Eight months at Mosul Dam, on the grouting program for the foundation.', tag: 'fact · 2018 to 2019', r: '1deg' },
  { text: 'Has lived and worked in six countries.', tag: 'fact', r: '-1.4deg' },
  { text: 'Second in the county in a high school critical literature essay competition.', tag: 'fact', r: '1.8deg' },
  { text: 'Biked across two countries.', tag: 'fact', r: '-1.2deg' },
  { text: 'Read 1,000 pages in under 24 hours, across four books.', tag: 'fact', r: '2deg' },
  { text: 'Favorite cookie: Girl Scout Samoas.', tag: 'preference', r: '-2.2deg' },
  { text: 'Formerly a Certified Drafter and a WELL Accredited Professional.', tag: 'fact', r: '1.2deg' },
  { text: 'Eagle Scout.', tag: 'fact', r: '-1.6deg' },
];
// Six facts per visit, chosen in the browser; without JavaScript the first six show.
export const FACTS_SHOWN = 6;
export const LETTER_PLAYLIST = 'https://open.spotify.com/playlist/4XDS4eSmpQaD4z5tHTJfet';
