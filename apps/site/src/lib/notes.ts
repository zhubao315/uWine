import { readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const NOTES_DIR = resolve(process.cwd(), '../../data/import/zhu-bao/summary');

export interface LearningNote {
  slug: string;
  title: string;
  excerpt: string;
  body: string;
  words: number;
}

function parse(file: string, slug: string): LearningNote {
  const body = readFileSync(resolve(NOTES_DIR, file), 'utf-8');
  const lines = body.split('\n');
  const title = (lines.find((l) => l.startsWith('# ')) ?? `# ${slug}`).slice(2).trim();
  const candidates = lines
    .filter((l) => l.trim() && !l.startsWith('#') && !l.startsWith('>') && !l.startsWith('!'))
    .map((l) => ({
      prose: !/^\s*([-*]|\d+\.)\s+/.test(l),
      text: l.replace(/^[-*]\s+/, '').replace(/^\d+\.\s+/, '').replace(/[*`|]/g, '').trim(),
    }))
    .filter((c) => c.text.length > 20);
  const excerpt = (candidates.find((c) => c.prose) ?? candidates[0])?.text ?? '';
  return {
    slug,
    title,
    excerpt: excerpt.slice(0, 150),
    body,
    words: body.replace(/\s+/g, '').length,
  };
}

export function listNotes(): LearningNote[] {
  return readdirSync(NOTES_DIR)
    .filter((f) => f.endsWith('.md'))
    .sort()
    .map((f) => parse(f, f.replace(/\.md$/, '')))
    .sort((a, b) => a.title.localeCompare(b.title, 'zh-Hans-CN'));
}

export function getNote(slug: string): LearningNote | undefined {
  return listNotes().find((n) => n.slug === slug);
}
