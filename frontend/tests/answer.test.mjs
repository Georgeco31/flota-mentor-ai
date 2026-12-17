import {test, after} from 'node:test';
import assert from 'node:assert/strict';
import {mkdir, mkdtemp, readFile, writeFile, rm} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import {execFileSync} from 'node:child_process';
import React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';

await mkdir('.next', {recursive: true});
const temporary = await mkdtemp(`${process.cwd()}/.next/answer-tests-`);
execFileSync(process.execPath, ['node_modules/typescript/bin/tsc', '--ignoreConfig', '--target', 'es2022',
  '--module', 'esnext', '--moduleResolution', 'bundler', '--jsx', 'react-jsx', '--skipLibCheck',
  '--outDir', temporary, 'app/answer.tsx', 'app/citations.ts']);
for (const file of ['citations', 'answer']) {
  const source = (await readFile(`${temporary}/${file}.js`, 'utf8')).replace("'./citations'", "'./citations.mjs'");
  await writeFile(`${temporary}/${file}.mjs`, source);
}
after(() => rm(temporary, {recursive: true, force: true}));
const {readableCitations, safeSourceUrl} = await import(pathToFileURL(`${temporary}/citations.mjs`));
const {default: Answer} = await import(pathToFileURL(`${temporary}/answer.mjs`));
const id = 'bf68daf298c67db75dcd15a7c904c23579a4afda146eb1b91ec8a2915b301c85';
const second = 'a'.repeat(64);
const unknown = 'c'.repeat(64);
const sources = [
  {id, content: 'Revisar frenos y luces.', metadata: {title: 'Inspección previa al viaje', url: 'https://example.org/inspeccion'}},
  {id: second, content: 'Control de carga.', metadata: {title: 'Control de carga', url: 'https://example.org/carga'}},
];
const render = (content, evidence = sources) => renderToStaticMarkup(React.createElement(Answer, {content, sources: evidence, messageIndex: 3}));

test('existing answers with multiple bare, bracketed and backtick IDs use matching numbers', () => {
  const answer = readableCitations(`Frenos (${id}, ${second}). Fuente [${id}]. ID \`${second}\`.`, sources, 3);
  assert.equal(answer, 'Frenos ([1](#message-3-source-1), [2](#message-3-source-2)). Fuente [1](#message-3-source-1). ID [2](#message-3-source-2).');
});
test('unknown IDs cannot become verified citations', () => {
  const html = render(`Dato (${unknown}).`, sources);
  assert.match(html, /Referencia no verificada/);
  assert.ok(!html.includes(unknown));
  assert.ok(!html.includes('class="citation"'));
});
test('streamed IDs stay pending until matching evidence arrives', () => {
  assert.equal(readableCitations(id.slice(0, 27), [], 0, true), 'Referencia pendiente');
  assert.equal(readableCitations(id, [], 0, true), 'Referencia pendiente');
  assert.equal(readableCitations(id, sources, 0, true), '[1](#message-0-source-1)');
});
test('bold, lists and verified source links render as semantic HTML without raw IDs', () => {
  const html = render(`1. **Sistemas de seguridad:** Revisar frenos (${id}).\n2. **Carga:** Asegurar (${second}).`);
  assert.match(html, /<strong>Sistemas de seguridad:<\/strong>/);
  assert.match(html, /<ol>/);
  assert.match(html, /href="#message-3-source-1"/);
  assert.match(html, /aria-label="Fuente 1: Inspección previa al viaje"/);
  assert.match(html, /id="message-3-source-1"/);
  assert.match(html, /href="https:\/\/example.org\/inspeccion"/);
  assert.ok(!html.includes(id));
  assert.ok(!html.includes('**'));
});
test('citations belong to each answer and retain evidence ordering', () => {
  const html = render(`Dato ${id}.`, [...sources].reverse());
  assert.match(html, /aria-label="Fuente 2: Inspección previa al viaje"/);
  assert.match(html, /href="#message-3-source-2"/);
});
test('raw HTML, image tracking and executable links are not rendered', () => {
  const html = render('<script>alert(1)</script>\n\n![imagen](https://tracker.invalid/a) [Abrir](javascript:alert%281%29)', []);
  assert.ok(!html.includes('<script'));
  assert.ok(!html.includes('<img'));
  assert.ok(!html.includes('javascript:'));
});
test('unsafe evidence URLs are shown as source titles without active links', () => {
  assert.equal(safeSourceUrl('javascript:alert(1)'), undefined);
  assert.equal(safeSourceUrl('data:text/html,unsafe'), undefined);
  assert.equal(safeSourceUrl('/relative'), undefined);
  const html = render(id, [{...sources[0], metadata: {title: 'Fuente', url: 'javascript:alert(1)'}}]);
  assert.ok(!html.includes('javascript:'));
  assert.match(html, /Fuente/);
});
