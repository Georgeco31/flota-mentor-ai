import Markdown from 'react-markdown';
import {readableCitations, safeSourceUrl, sourceAnchor, type Source} from './citations';

export default function Answer({content, sources = [], messageIndex, pending = false}: {
  content: string; sources?: Source[]; messageIndex: number; pending?: boolean;
}) {
  return <>
    <div className="message markdown">
      <Markdown skipHtml allowedElements={['p','strong','em','ol','ul','li','a','code','pre','blockquote','br','hr','h1','h2','h3','h4']}
        components={{a: ({href, children}) => {
          const index = sources.findIndex((_, i) => href === '#' + sourceAnchor(messageIndex, i));
          if (index >= 0) return <a className="citation" href={href}
            aria-label={`Fuente ${index + 1}: ${sources[index].metadata.title}`}
            onClick={event => {
              event.preventDefault();
              const source = document.getElementById(sourceAnchor(messageIndex, index));
              const details = source?.closest('details');
              if (details) details.open = true;
              source?.scrollIntoView({block: 'nearest'});
              source?.focus({preventScroll: true});
            }}>[{children}]</a>;
          const safeHref = href && safeSourceUrl(href);
          return safeHref ? <a href={safeHref} target="_blank" rel="noopener noreferrer">{children}</a> : <span>{children}</span>;
        }}}>{readableCitations(content, sources, messageIndex, pending)}</Markdown>
    </div>
    {!!sources.length && <details className="answer-sources">
      <summary>Pasajes recuperados · {sources.length}</summary>
      {sources.map((source, index) => {
        const url = safeSourceUrl(source.metadata.url);
        return <div className="source" id={sourceAnchor(messageIndex, index)} tabIndex={-1} key={source.id}>
          <p className="source-title"><span className="source-number">[{index + 1}]</span>{' '}
            {url ? <a href={url} target="_blank" rel="noopener noreferrer">{source.metadata.title}</a> : source.metadata.title}
          </p>
          <p>{source.content}</p>
        </div>;
      })}
    </details>}
  </>;
}
