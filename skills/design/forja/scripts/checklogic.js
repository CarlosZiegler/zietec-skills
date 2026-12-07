// Forja · tests the logic of each .dc.html screen in Node, without a browser.
// For each screen file (Main*, M-*, D-*): validates the data-props JSON, instantiates `class Component` with a fake DCLogic,
// checks that every hole {{ x.y }} of the template exists in renderVals(), fires all the handlers (up to 2 levels of objects)
// (with a fake event: target.value '', checked false, preventDefault) and checks again. Optional: a module with the product's interaction tests.
//
// usage: node checklogic.js <project folder> [logic_tests.js]
//
// logic_tests.js exports { "<base-file>.dc.html": (fresh, chk) => { ... } }, where
//   fresh() returns a new [component, renderVals()] and chk(cond, msg) records a failure.
//   The base file is the name without the language suffix (M-Today-DE.dc.html → M-Today.dc.html); the test runs in every language.
// Example:
//   module.exports = { "Main.dc.html": (fresh, chk) => { let [c, v] = fresh(); chk(v.isM, "monthly by default");
//     v.per_y.pick(); chk(c.renderVals().isY, "yearly toggle"); } };
const fs = require('fs'), path = require('path');
const dir = process.argv[2] || '.';
const tests = process.argv[3] ? require(path.resolve(process.argv[3])) : {};
const files = fs.readdirSync(dir).filter(f => /^(Main|M-|D-)/.test(f) && f.endsWith('.dc.html'));
let bad = 0;
for (const f of files) {
  const s = fs.readFileSync(path.join(dir, f), 'utf8');
  const m = s.match(/<script type="text\/x-dc" data-dc-script data-props='([^']*)'>([\s\S]*?)<\/script>/);
  if (!m) { continue; } // screen without logic
  try { JSON.parse(m[1].replace(/&amp;/g, '&').replace(/&#39;/g, "'").replace(/&quot;/g, '"')); }
  catch (e) { console.log(f, 'invalid data-props:', e.message); bad++; continue; }
  class DCLogic { constructor() { this.props = {}; this.state = undefined; } setState(o) { this.state = Object.assign({}, this.state || {}, o); } }
  let C;
  try { C = eval('(function(){' + m[2] + '; return Component; })()'); } catch (e) { console.log(f, 'error evaluating the logic:', e.message); bad++; continue; }
  const body = (s.split('<x-dc>')[1] || '').split('</x-dc>')[0];
  const holes = [...new Set([...body.matchAll(/\{\{\s*([^}]+?)\s*\}\}/g)].map(x => x[1]))];
  const loopVars = new Set([...body.matchAll(/as="([^"]+)"/g)].map(x => x[1]));
  const check = (v) => { const miss = []; for (const h of holes) { const parts = h.split('.'); if (['true', 'false', '$index'].includes(h) || loopVars.has(parts[0])) continue;
      let cur = v; for (const p of parts) { if (cur == null || !(p in Object(cur))) { miss.push(h); break; } cur = cur[p]; } } return miss; };
  const EV = () => ({ target: { value: '', checked: false, files: [] }, currentTarget: { value: '' }, key: 'Enter', preventDefault() {}, stopPropagation() {} });
  const fire = (obj, depth) => { for (const k of Object.keys(obj)) { const v = obj[k]; if (typeof v === 'function') { v(EV()); } else if (v && typeof v === 'object' && depth < 2 && !Array.isArray(v)) fire(v, depth + 1); } };
  let miss = [];
  try {
    const c = new C(); let vals = c.renderVals(); miss = check(vals);
    fire(vals, 0); vals = c.renderVals(); miss = miss.concat(check(vals));
    fire(vals, 0); vals = c.renderVals(); miss = miss.concat(check(vals));
  } catch (e) { console.log(f, 'error running the handlers:', e.message); bad++; continue; }
  if (miss.length) { console.log(f, 'holes without a value', [...new Set(miss)]); bad++; }
  const base = f.replace(/-(EN|PT|DE)\.dc\.html$/, '.dc.html');
  if (tests[base]) {
    const fresh = () => { const c0 = new C(); return [c0, c0.renderVals()]; };
    const chk = (cond, msg) => { if (!cond) { console.log(f, 'failed:', msg); bad++; } };
    try { tests[base](fresh, chk); } catch (e) { console.log(f, 'test threw an error:', e.message); bad++; }
  }
}
console.log('screens', files.length, bad ? 'PROBLEMS ' + bad : 'all ok');
process.exitCode = bad ? 1 : 0;
