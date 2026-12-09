// Exercise the page logic without a browser or third-party dependencies.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.join(__dirname, '../results/attack_explorer.html'), 'utf8');
const payload = html.match(/<script id="examples" type="application\/json">([\s\S]*?)<\/script>/)[1];
const script = html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
const examples = JSON.parse(payload);
const storage = new Map();
let exported;
function boot(blockStorage = false) {
  class Element {
    constructor() { this.value = ''; this.children = []; this.handlers = {}; this.classList = {toggle(){}}; }
    append(child) { this.children.push(child); }
    replaceChildren() { this.children = []; }
    querySelector() { return this.body ||= new Element(); }
    addEventListener(event, handler) { this.handlers[event] = handler; }
    click() { this.handlers.click?.(); }
    remove() {}
  }
  const elements = {};
  const get = id => elements[id] ||= new Element();
  get('examples').textContent = payload;
  const context = vm.createContext({
    document: {getElementById: get, createElement: () => new Element(), body: new Element()},
    localStorage: {
      getItem(key) { if(blockStorage) throw Error('blocked'); return storage.get(key); },
      setItem(key, value) { if(blockStorage) throw Error('blocked'); storage.set(key, value); }
    },
    Blob, URL: {createObjectURL(blob) { exported = blob; return 'blob:test'; }, revokeObjectURL(){}},
    setTimeout(fn) { fn(); }
  });
  vm.runInContext(script, context);
  return {get, run: code => vm.runInContext(code, context)};
}
(async () => {
  const app = boot();
  assert.equal(app.run('visible.length'), examples.length);
  app.get('model').value = examples[0].model;
  app.get('model').handlers.change();
  assert.equal(app.run('visible.length'), examples.filter(x => x.model === examples[0].model).length);
  app.get('status').value = 'pending'; app.get('status').handlers.change();
  const second = app.run('visible[1].id');
  app.get('readable').value = 'Yes'; app.get('readable').handlers.change();
  app.get('meaning').value = 'Unsure'; app.get('meaning').handlers.change();
  app.get('notes').value = '=formula,"quoted"\nUnicode: р'; app.get('notes').handlers.input();
  app.get('export').click();
  const csv = await exported.text();
  assert.ok(csv.includes('"Yes","Unsure"'));
  assert.ok(csv.includes('"\'=formula,""quoted""\nUnicode: р"'));
  app.get('next').click();
  assert.equal(app.run('current.id'), second, 'Reviewing a pending card must not skip the next one');
  const reloaded = boot();
  assert.equal(reloaded.get('readable').value, 'Yes');
  assert.equal(reloaded.get('meaning').value, 'Unsure');
  reloaded.get('edits').value = '999'; reloaded.get('edits').handlers.change();
  assert.equal(reloaded.run('current'), null);
  const blocked = boot(true);
  blocked.get('readable').value = 'No'; blocked.get('readable').handlers.change();
  assert.ok(blocked.get('saveStatus').textContent.includes('unavailable'));
  blocked.get('export').click();
  assert.ok((await exported.text()).includes('"No"'));
  console.log('Passed: filtering, pending navigation, persistence, CSV escaping/export, empty state, storage fallback.');
})().catch(error => { console.error(error); process.exitCode = 1; });
