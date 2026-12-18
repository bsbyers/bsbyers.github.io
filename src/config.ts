// Single source for identity, links and the contact placeholder.
// Public contact address, confirmed by Brandon on 18 Dec 2026. Assembled in the browser so it never appears as plain text.
export const SITE = 'https://bsbyers.github.io';

export const PERSON = {
  name: 'Brandon S. Byers',
  degree: 'D.Sc.',
  fullName: 'Brandon S. Byers, D.Sc.',
  degreeGloss: 'D.Sc., the Swiss spelling of a PhD',
  role: 'Technology and ventures at FedTech; co-founder of the Zurich Institute',
  roleShort: 'technology & ventures at FedTech; co-founder, the Zurich Institute',
  instituteBlurb: 'an independent think tank on knowledge, technology and human agency',
  description:
    'Engineer and writer on circular construction, digital product passports, decentralized identity, critical materials, and human agency.',
  orcid: '0000-0002-8622-8529',
  knowsAbout: [
    'circular economy',
    'building component reuse',
    'material passports',
    'digital product passports',
    'self-sovereign identity',
    'rare earth elements',
    'intellectual property',
    'human agency',
  ],
};

export const CONTACT_EMAIL = 'brandonsbyers@gmail.com';

export const LINKS = {
  orcid: 'https://orcid.org/0000-0002-8622-8529',
  scholar: 'https://scholar.google.com/citations?user=7ksucksAAAAJ',
  medium: 'https://medium.com/@bsquared215',
  linkedin: 'https://www.linkedin.com/in/brandon-s-byers/',
  github: 'https://github.com/bsbyers',
  zurichInstitute: 'https://www.zurichinstitute.org/',
  researchgate: 'https://www.researchgate.net/profile/Brandon-Byers',
};

export const NAV = [
  { href: '/work-with-me/', label: 'work with me' },
  { href: '/writing/', label: 'writing' },
  { href: '/papers/', label: 'papers' },
  { href: '/talks/', label: 'talks' },
  { href: '/constellation/', label: 'constellation' },
  { href: '/shelf/', label: 'shelf' },
  { href: '/listening/', label: 'listening' },
  { href: '/margins/', label: 'margins' },
];

// Google Scholar figures, read once from the public profile (see data/publications_report.md).
export const SCHOLAR = { citations: 616, hIndex: 12, i10: 14, asOf: 'December 2026' };

export const PERSON_JSONLD = {
  '@context': 'https://schema.org',
  '@type': 'Person',
  '@id': `${SITE}/#person`,
  name: PERSON.name,
  honorificSuffix: PERSON.degree,
  url: `${SITE}/`,
  description: PERSON.description,
  jobTitle: 'Technology and ventures',
  alumniOf: [
    { '@type': 'CollegeOrUniversity', name: 'ETH Zurich' },
    { '@type': 'CollegeOrUniversity', name: 'Stanford University' },
    { '@type': 'CollegeOrUniversity', name: 'Georgia Institute of Technology' },
  ],
  worksFor: { '@type': 'Organization', name: 'FedTech' },
  memberOf: { '@type': 'Organization', name: 'Zurich Institute', url: LINKS.zurichInstitute },
  sameAs: [LINKS.orcid, LINKS.scholar, LINKS.medium, LINKS.linkedin, LINKS.github, LINKS.researchgate],
  knowsAbout: PERSON.knowsAbout,
};
