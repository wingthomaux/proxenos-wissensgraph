const fs = require('fs');
const vm = require('vm');
const assert = require('assert');

(async () => {
  for (const file of ['index.html', 'en.html', 'en/index.html']) {
    const html = fs.readFileSync(file, 'utf8');
    const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
    const code = scripts.find(s => s.includes("getElementById('search')"));
    assert.ok(code, file + ': search script missing');
    const objects = {
      search: { value: '', focus() { this.focused = true; } },
      'search-type': { value: 'all' },
      'clear-search': {},
      'search-status': { textContent: '' },
      results: { innerHTML: '' },
    };
    for (const obj of Object.values(objects)) obj.addEventListener = function(name, fn) { this[name] = fn; };
    const news = { hidden: false };
    const nodes = [
      {id:'muller', title:'Müller & Söhne', desc:'Person', tags:['Person']},
      {id:'company', title:'Müller Company', desc:'Technology', tags:[file === 'index.html' ? 'Unternehmen' : 'Company']},
      {id:'unsafe', title:'<script>alert(1)</script>', desc:'unsafe', tags:[]},
    ];
    const document = { getElementById: id => objects[id], querySelector: () => news };
    const context = { document, fetch: async () => ({ json: async () => nodes }) };
    vm.runInNewContext(code, context);
    await new Promise(resolve => setImmediate(resolve));
    assert.match(objects.results.innerHTML, /<details class="group">/, file + ': collapsed browse groups');
    objects.search.value = 'mueller';
    objects.search.input();
    assert.equal(news.hidden, true, file);
    assert.match(objects.results.innerHTML, /Müller &amp; Söhne/, file);
    assert.match(objects['search-status'].textContent, /^2 /, file);
    objects['search-type'].value = 'person';
    objects['search-type'].change();
    assert.match(objects['search-status'].textContent, /^1 /, file);
    assert.doesNotMatch(objects.results.innerHTML, /Müller Company/, file);
    objects.search.value = 'script';
    objects['search-type'].value = 'all';
    objects.search.input();
    assert.doesNotMatch(objects.results.innerHTML, /<script>/, file);
    assert.match(objects.results.innerHTML, /&lt;<mark>script<\/mark>&gt;/, file);
    objects['clear-search'].click();
    assert.equal(news.hidden, false, file);
    assert.equal(objects.search.value, '', file);
    assert.equal(objects['search-type'].value, 'all', file);
    assert.equal(objects.search.focused, true, file);
    console.log(file + ': normalization, filters, count, safe highlights, reset passed');
  }
})().catch(err => { console.error(err); process.exitCode = 1; });
