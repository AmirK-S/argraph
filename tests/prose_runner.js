// Run the page script against a data.json with a minimal fake DOM and print the generated prose.
// usage: node prose_runner.js <static dir> <data.json>
const fs = require('fs'), vm = require('vm'), path = require('path');
const [dir, dataFile] = process.argv.slice(2);
const data = fs.readFileSync(dataFile, 'utf8');
function node(tag) {
  const n = {tag, textContent: '', dataset: {}, style: {}, children: [], hidden: false, className: '', classList: {toggle() {}, add() {}},
    append(...p) { p.forEach(x => this.children.push(typeof x === 'string' ? {textContent: x, children: []} : x)); },
    prepend(...p) { this.append(...p); },
    replaceChildren(...p) { this.children = []; this.append(...p); },
    attrs: {}, setAttribute(k, v) { this.attrs[k] = v; }, getAttribute(k) { return this.attrs[k] || ''; }, removeAttribute() {}, focus() {}, querySelectorAll() { return []; }, addEventListener() {}};
  return n;
}
const text = n => (n.textContent || '') + (n.children || []).map(text).join(' ');
function run(hash) {
  const els = {};
  const document = {getElementById: id => els[id] || (els[id] = node(id)), createElement: node, createElementNS: (ns, t) => node(t),
    createTextNode: t => ({textContent: t, children: []}), querySelectorAll: () => []};
  els['site-data'] = Object.assign(node('script'), {textContent: data});
  const ctx = {document, location: {hash}, history: {replaceState() {}}, console};
  vm.createContext(ctx);
  for (const f of ['sandbox.js', 'app.js']) vm.runInContext(fs.readFileSync(path.join(dir, f), 'utf8'), ctx, {filename: f});
  return {opening: text(els.opening).trim(), explanation: els['verdict-explanation'].textContent,
          steps: els.steps.children.map(text), gaps: els['gaps-intro'].textContent + ' ' + els['gaps-list'].children.map(text).join(' '),
          errors: els['errors-body'].children.map(text).join(' '), shows: els['shows-list'].children.map(text),
          authors: els['authors'].hidden ? '' : els['authors-notes'].children.map(text).join(' '),
          method: els.method.children.map(text).join(' ') + ' ' + els['preference-text'].children.map(text).join(' '),
          update: (els['update-summary'] || {}).textContent || '',
          curation: els.curation.children.map(text), curationHidden: els['curation-wrap'].hidden,
          curationTitle: (els['curation-title'] || {}).textContent || '',
          findings: els.findings.children.map(text), verdict: els.verdict.children.length};
}
const ids = JSON.parse(data).graphs.map(g => g.id);
console.log(JSON.stringify(Object.fromEntries(ids.map(id => [id, run('#' + id)]))));
