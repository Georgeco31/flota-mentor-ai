export type Source = {
  id: string;
  content: string;
  metadata: {title: string; url: string};
};

export function sourceAnchor(messageIndex: number, sourceIndex: number) {
  return `message-${messageIndex}-source-${sourceIndex + 1}`;
}

// Only IDs returned as evidence by the backend become source references.
// Stored answers and evidence stay unchanged; numbering is local to each answer.
export function readableCitations(content: string, sources: Source[], messageIndex: number, pending = false) {
  const references = new Map(sources.map((source, index) => [source.id.toLowerCase(), index]));
  return content.replace(/`?\[?\b([a-f\d]{12,64})\b\]?`?/gi, (match, id: string) => {
    const index = references.get(id.toLowerCase());
    if (index !== undefined) {
      return `[${index + 1}](#${sourceAnchor(messageIndex, index)})`;
    }
    // Partial IDs can arrive before the final evidence event during streaming.
    if (pending) return 'Referencia pendiente';
    return id.length === 64 ? 'Referencia no verificada' : match;
  });
}

export function safeSourceUrl(url: string) {
  try {
    const parsed = new URL(url);
    return ['https:', 'http:'].includes(parsed.protocol) ? parsed.href : undefined;
  } catch {
    return undefined;
  }
}
