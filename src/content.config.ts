import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// One Markdown file per essay version, copied verbatim from website/content/writing.
const writing = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/writing' }),
  schema: z
    .object({
      title: z.string(),
      subtitle: z.string().optional(),
      author: z.string(),
      date: z.string(),
      updated: z.string().optional(),
      source: z.string(),
      original_url: z.string().optional(),
      tags: z.array(z.string()).default([]),
      summary: z.string(),
      license: z.string(),
      version: z.number().optional(),
      essay_series: z.string().optional(),
    })
    .passthrough(),
});

export const collections = { writing };
