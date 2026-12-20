// Single source for identity, links and the contact placeholder.
import CV from './data/generated/cv.json';
// Public contact address, confirmed by Brandon on 18 Dec 2026. Assembled in the browser so it never appears as plain text.
export const SITE = 'https://bsbyers.github.io';

export const PERSON = {
  name: 'Brandon S. Byers',
  degree: 'D.Sc.',
  fullName: 'Brandon S. Byers, D.Sc.',
  degreeGloss: 'D.Sc., the Swiss spelling of a PhD',
  title: 'Technology & Venture Consultant',
  headline: 'Deep Tech Commercialization | Technology & Venture Consultant',
  role: 'Technology & Venture Consultant at FedTech; co-founder of the Zurich Institute',
  roleShort: 'Technology & Venture Consultant at FedTech; co-founder, the Zurich Institute',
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

// Essays and decks: CC BY-NC 4.0 (decided 20 Dec 2026).
export const LICENSE = { name: 'CC BY-NC 4.0', url: 'https://creativecommons.org/licenses/by-nc/4.0/', note: 'Share and adapt for noncommercial purposes, with attribution.' };

// Brandon's LinkedIn summary, his own words (mirrored as `bio` in data/cv.yaml).
export const BIO =
  'Dr. Brandon Byers drives progress in upscaling deep tech across the future of heavy industries. As a Technology & Venture Consultant at FedTech he is involved in technology scouting and commercialization across governmental, academic, and private sectors. His technical background spans field engineering with AECOM, including onsite work at Mosul Dam in Iraq, through doctoral research at ETH Zurich, equipping him as a comprehensive anticipatory design scientist (a nod to Buckminster Fuller) with field and academic experience across critical materials, infrastructure, and emerging digital technologies. He holds a BS from Georgia Tech, an MS from Stanford, and a DSc from ETH Zurich, all in civil engineering. Brandon also enjoys writing in the third-person.';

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
  jobTitle: PERSON.title,
  image: `${SITE}/assets/photos/headshot-square.jpg`,
  alumniOf: (CV.education as any[]).map((e) => ({ '@type': 'CollegeOrUniversity', name: e.institution })),
  hasCredential: [
    ...(CV.education as any[]).map((e) => ({
      '@type': 'EducationalOccupationalCredential', name: e.studyType, credentialCategory: 'degree',
      recognizedBy: { '@type': 'CollegeOrUniversity', name: e.institution }, dateCreated: e.endDate,
    })),
    ...((CV.skills as any[]).find((s) => s.name === 'Credentials')?.keywords ?? []).map((k: string) => ({
      '@type': 'EducationalOccupationalCredential', name: k, credentialCategory: 'certification',
    })),
  ],
  award: (CV.awards as any[]).map((a) => a.text),
  worksFor: { '@type': 'Organization', name: 'FedTech', url: 'https://www.fedtech.io/' },
  memberOf: { '@type': 'Organization', name: 'Zurich Institute', url: LINKS.zurichInstitute },
  sameAs: [LINKS.orcid, LINKS.scholar, LINKS.medium, LINKS.linkedin, LINKS.github, LINKS.researchgate],
  knowsAbout: PERSON.knowsAbout,
};
