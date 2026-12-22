/**
 * Minimal Markdown renderer for the learning notes (headings, paragraphs,
 * lists, tables, blockquotes, bold/italic/code/links). Deliberately small: the
 * notes are our own files with a known subset, and the site has no Markdown
 * dependency. Raw HTML is escaped first, so notes can never inject markup.
 */
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function inline(s: string): string {
  return esc(s)
    .replace(/`([^`]+)`/g, '<code class="rounded bg-parchment px-1 py-0.5 text-[0.9em]">$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[^*])\*([^*\n]+)\*/g, '$1<em>$2</em>')
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a class="text-vine-dark underline underline-offset-2 hover:text-ink" href="$2">$1</a>');
}

export function renderMarkdown(md: string): string {
  const lines = md.split('\n');
  const out: string[] = [];
  let i = 0;
  let inList = false;
  let inCode = false;
  const closeList = () => { if (inList) { out.push('</ul>'); inList = false; } };
  while (i < lines.length) {
    const line = lines[i];
    const trimmed = line.trim();
    if (trimmed.startsWith('```')) {
      closeList();
      out.push(inCode ? '</code></pre>' : '<pre class="my-5 overflow-x-auto rounded-lg bg-parchment/70 p-4 text-[13px] leading-relaxed"><code>');
      inCode = !inCode; i += 1; continue;
    }
    if (inCode) { out.push(esc(line)); i += 1; continue; }
    if (!trimmed) { closeList(); i += 1; continue; }

    const h = trimmed.match(/^(#{1,4})\s+(.*)$/);
    if (h) {
      closeList();
      const level = h[1].length;
      const cls = level === 1 ? 'font-display text-3xl font-bold text-ink' : level === 2 ? 'mt-10 font-display text-2xl font-bold text-ink' : level === 3 ? 'mt-7 font-display text-xl font-bold text-ink' : 'mt-5 font-display text-lg font-bold text-ink';
      out.push(`<h${level} class="${cls}">${inline(h[2])}</h${level}>`);
      i += 1; continue;
    }

    if (trimmed.startsWith('|')) {
      closeList();
      const rows: string[][] = [];
      while (i < lines.length && lines[i].trim().startsWith('|')) {
        const cells = lines[i].trim().split('|').slice(1, -1).map((c) => c.trim());
        if (!cells.every((c) => /^:?-{2,}:?$/.test(c))) rows.push(cells);
        i += 1;
      }
      if (rows.length) {
        out.push('<div class="my-5 overflow-x-auto"><table class="w-full border-collapse text-left text-sm"><thead><tr class="border-b-2 border-vine-dark text-vine-dark">');
        out.push(rows[0].map((c) => `<th class="py-2 pr-4">${inline(c)}</th>`).join(''));
        out.push('</tr></thead><tbody class="divide-y divide-sun/50">');
        for (const row of rows.slice(1)) {
          out.push('<tr>' + row.map((c, ci) => `<td class="py-2 pr-4 align-top ${ci === 0 ? 'font-semibold text-ink' : 'text-ink/85'}">${inline(c)}</td>`).join('') + '</tr>');
        }
        out.push('</tbody></table></div>');
      }
      continue;
    }

    if (trimmed.startsWith('> ')) {
      closeList();
      const quote: string[] = [];
      while (i < lines.length && lines[i].trim().startsWith('> ')) { quote.push(lines[i].trim().slice(2)); i += 1; }
      out.push(`<blockquote class="my-5 border-l-2 border-sun pl-4 text-sm text-ink/80">${inline(quote.join(' '))}</blockquote>`);
      continue;
    }

    if (/^[-*]\s+/.test(trimmed)) {
      if (!inList) { out.push('<ul class="my-4 list-disc space-y-1.5 pl-5 text-ink/85">'); inList = true; }
      out.push(`<li>${inline(trimmed.replace(/^[-*]\s+/, ''))}</li>`);
      i += 1; continue;
    }

    if (/^\d+\.\s+/.test(trimmed)) {
      closeList();
      out.push(`<p class="my-1.5 pl-1 text-ink/85">${inline(trimmed)}</p>`);
      i += 1; continue;
    }

    closeList();
    const para: string[] = [trimmed];
    i += 1;
    while (i < lines.length && lines[i].trim() && !/^(#{1,4}\s|[-*]\s|\d+\.\s|> |\|)/.test(lines[i].trim()) && !lines[i].trim().startsWith('```')) {
      para.push(lines[i].trim()); i += 1;
    }
    out.push(`<p class="my-4 leading-[1.8] text-ink/85">${inline(para.join(' '))}</p>`);
  }
  closeList();
  if (inCode) out.push('</code></pre>');
  return out.join('\n');
}
