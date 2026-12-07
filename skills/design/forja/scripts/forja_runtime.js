/* Forja · forja_runtime.js: runtime mínimo de pranchas .dc.html fora do canvas.
 *
 * Roda o template de uma prancha com a lógica dela (class Component extends DCLogic), como o canvas faz em Play:
 * holes {{ a.b }}, <sc-for list as>, <sc-if value>, atributos com valor cru (função, booleano), eventos JSX
 * (onClick, onInput, onChange, onSubmit, onKeyDown…), setState / forceUpdate, componentDidMount / DidUpdate,
 * ref, <dc-import> de outra prancha e links entre pranchas (href="X.dc.html").
 * É usado pelo protótipo navegável (prototype.py) e pelo gate de saltos de layout (shift_check.py).
 * Não é o runtime do canvas: serve para navegar e medir. O que só o canvas faz (editor, tweaks) fica de fora.
 *
 * Uso (dentro da página da prancha):
 *   ForjaDC.mount(document.getElementById('dc-root'), {template, logic, props, path}, {
 *     boards: {"Card.dc.html": {template, logic, props}},   // para <dc-import>
 *     blobs: {"<id>": "blob:…"},                           // /_blob/<id> → url local (opcional)
 *     onNavigate: (path) => {},                            // clique num link para outra prancha
 *     onError: (msg) => {} });
 */
(function () {
  'use strict';
  var ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return ESC[c]; }); }

  function lookup(ctx, path) {
    path = String(path).trim();
    if (path === 'true') return true;
    if (path === 'false') return false;
    if (path === 'null') return null;
    if (/^-?\d+(\.\d+)?$/.test(path)) return parseFloat(path);
    if (/^'.*'$|^".*"$/.test(path)) return path.slice(1, -1);
    var cur = ctx, parts = path.split('.');
    for (var i = 0; i < parts.length; i++) {
      if (cur == null) return undefined;
      cur = cur[parts[i]];
    }
    return cur;
  }

  // fechamento correspondente de <tag ...> aberto em start (com aninhamento)
  function matchClose(s, start, tag) {
    var depth = 0, pos = start, op = '<' + tag, cl = '</' + tag + '>';
    for (;;) {
      var a = s.indexOf(op, pos), b = s.indexOf(cl, pos);
      if (b < 0) throw new Error('<' + tag + '> sem fechamento');
      if (a >= 0 && a < b) { depth++; pos = a + op.length; }
      else { depth--; if (depth === 0) return b; pos = b + cl.length; }
    }
  }

  function camel(s) { return s.replace(/-([a-z])/g, function (_, c) { return c.toUpperCase(); }); }

  var HOLE = /\{\{\s*([^}]+?)\s*\}\}/g;
  var WHOLE = /^\{\{\s*([^}]+?)\s*\}\}$/;

  function Renderer(inst) { this.inst = inst; }

  // atributos de UMA tag: eventos, valores crus, booleanos, interpolação
  Renderer.prototype.attrs = function (tag, attrs, ctx) {
    var self = this, out = [];
    var rx = /([^\s=\/>]+)(?:\s*=\s*("([^"]*)"|'([^']*)'))?/g, m;
    while ((m = rx.exec(attrs))) {
      var name = m[1], hasVal = m[2] !== undefined, raw = m[3] !== undefined ? m[3] : m[4];
      if (!hasVal) { out.push(name); continue; }
      var whole = WHOLE.exec(raw);
      if (whole) {
        var v = lookup(ctx, whole[1]);
        if (/^on[A-Z]/.test(name)) {
          if (typeof v === 'function') out.push('data-dc-ev-' + name.slice(2).toLowerCase() + '="' + self.inst.reg(v) + '"');
          continue;
        }
        if (name === 'ref') { if (v && typeof v === 'object') out.push('data-dc-ref="' + self.inst.reg(v) + '"'); continue; }
        if (tag === 'dc-import') {   // prop crua para o filho
          out.push('data-dc-p-' + name + '="' + self.inst.reg({ v: v }) + '"');
          continue;
        }
        if (v === false || v == null) continue;
        if (v === true) { out.push(name + '=""'); continue; }
        if (typeof v === 'function' || typeof v === 'object') continue;
        out.push(name + '="' + esc(v) + '"');
        continue;
      }
      var val = raw.replace(HOLE, function (_, p) { var x = lookup(ctx, p); return x == null || typeof x === 'object' || typeof x === 'function' ? '' : String(x); });
      if (tag === 'dc-import' && name !== 'name' && !/^hint-/.test(name)) { out.push('data-dc-p-' + name + '="' + self.inst.reg({ v: val }) + '"'); continue; }
      out.push(name + '="' + esc(val).replace(/&amp;(#?\w+;)/g, '&$1') + '"');
    }
    return out.length ? ' ' + out.join(' ') : '';
  };

  Renderer.prototype.fill = function (s, ctx) {
    var out = [], pos = 0, rx = /<(sc-for|sc-if)\s([^>]*)>/g, m;
    rx.lastIndex = 0;
    for (;;) {
      rx.lastIndex = pos;
      m = rx.exec(s);
      if (!m) { out.push(this.leaf(s.slice(pos), ctx)); break; }
      out.push(this.leaf(s.slice(pos, m.index), ctx));
      var tag = m[1], at = m[2], end = matchClose(s, m.index, tag), body = s.slice(m.index + m[0].length, end);
      if (tag === 'sc-for') {
        var lm = /list="\{\{\s*([^}]+?)\s*\}\}"/.exec(at), am = /as="([^"]+)"/.exec(at);
        var list = lm ? lookup(ctx, lm[1]) : [];
        var as = am ? am[1] : 'item';
        (list || []).forEach(function (it, k) {
          var c = Object.create(ctx); c[as] = it; c.$index = k;
          out.push(this.fill(body, c));
        }, this);
      } else {
        var vm = /value="\{\{\s*([^}]+?)\s*\}\}"/.exec(at);
        if (vm && lookup(ctx, vm[1])) out.push(this.fill(body, ctx));
      }
      pos = end + ('</' + tag + '>').length;
    }
    return out.join('');
  };

  // trecho sem sc-for/sc-if: tags (atributos) e texto (holes escapados)
  Renderer.prototype.leaf = function (s, ctx) {
    var self = this;
    return s.replace(/<([a-zA-Z][\w-]*)(\s[^<>]*?)?(\/?)>|([^<]+)/g, function (all, tag, at, slash, text) {
      if (tag) return '<' + tag + (at ? self.attrs(tag.toLowerCase(), at, ctx) : '') + slash + '>';
      if (text) return text.replace(HOLE, function (_, p) {
        var v = lookup(ctx, p);
        if (v == null || typeof v === 'function' || typeof v === 'object') return '';
        return esc(v);
      });
      return all;
    });
  };

  // ---------- reconciliação: mantém os nós (foco, seleção e medição de salto de layout como no canvas) ----------
  function sameKind(a, b) {
    if (a.nodeType !== b.nodeType) return false;
    if (a.nodeType === 1) return a.tagName === b.tagName;
    return true;
  }
  function ws(x) { return x.nodeType === 3 && !/\S/.test(x.nodeValue); }
  function morphAttrs(el, nw) {
    var i, a;
    for (i = el.attributes.length - 1; i >= 0; i--) { a = el.attributes[i]; if (!nw.hasAttribute(a.name)) el.removeAttribute(a.name); }
    for (i = 0; i < nw.attributes.length; i++) { a = nw.attributes[i]; if (el.getAttribute(a.name) !== a.value) el.setAttribute(a.name, a.value); }
    var t = el.tagName;
    if (t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT') {
      var v = nw.getAttribute('value');
      if (t === 'TEXTAREA') v = nw.textContent;
      if (v != null && el.value !== v) el.value = v;
      if (t === 'INPUT') { var c = nw.hasAttribute('checked'); if (el.checked !== c && /checkbox|radio/i.test(el.type)) el.checked = c; }
    }
  }
  function morphChildren(par, nwPar) {
    var oldK = Array.prototype.slice.call(par.childNodes), newK = Array.prototype.slice.call(nwPar.childNodes);
    var i = 0, j = 0;
    while (j < newK.length) {
      var o = oldK[i], n = newK[j];
      if (!o) { par.appendChild(n); j++; continue; }
      if (sameKind(o, n)) { morph(o, n); i++; j++; continue; }
      // inserção: o antigo atual casa com um novo mais adiante (pulando espaços) → insere os novos antes dele
      if (o.nodeType === 1) {
        var k = j + 1; while (newK[k] && ws(newK[k])) k++;
        if (newK[k] && sameKind(o, newK[k])) { while (j < k) { par.insertBefore(newK[j], o); j++; } continue; }
      }
      // remoção: um antigo mais adiante (pulando espaços) casa com o novo atual → tira os antigos do meio
      if (n.nodeType === 1) {
        var q = i + 1; while (oldK[q] && ws(oldK[q])) q++;
        if (oldK[q] && sameKind(oldK[q], n)) { while (i < q) { par.removeChild(oldK[i]); i++; } continue; }
      }
      par.replaceChild(n, o); i++; j++;
    }
    while (i < oldK.length) { if (oldK[i].parentNode === par) par.removeChild(oldK[i]); i++; }
  }
  function morph(o, n) {
    if (o.nodeType === 3 || o.nodeType === 8) { if (o.nodeValue !== n.nodeValue) o.nodeValue = n.nodeValue; return; }
    morphAttrs(o, n);
    if (o.tagName === 'DC-IMPORT') return;   // o conteúdo é do filho
    morphChildren(o, n);
  }

  var EVMAP = { doubleclick: 'dblclick', mouseenter: 'mouseover', mouseleave: 'mouseout', focus: 'focusin', blur: 'focusout' };
  var DELEGATED = ['click', 'dblclick', 'input', 'change', 'submit', 'keydown', 'keyup', 'keypress', 'focusin', 'focusout',
    'pointerdown', 'pointerup', 'pointermove', 'mousedown', 'mouseup', 'mouseover', 'mouseout', 'touchstart', 'touchend', 'scroll', 'wheel'];

  function Instance(root, board, opts, props) {
    this.root = root; this.board = board; this.opts = opts; this.handlers = [];
    this.mounted = false;
    var self = this;
    function DCLogic(p) { this.props = p || {}; this.state = undefined; }
    DCLogic.prototype.setState = function (o, cb) {
      var patch = typeof o === 'function' ? o(this.state || {}, this.props) : o;
      this.state = Object.assign({}, this.state || {}, patch);
      self.schedule(cb);
    };
    DCLogic.prototype.forceUpdate = function (cb) { self.schedule(cb); };
    var C;
    try { C = new Function('DCLogic', (board.logic || 'class Component extends DCLogic { renderVals(){ return {}; } }') + '\n;return Component;')(DCLogic); }
    catch (e) { opts.onError && opts.onError((board.path || '?') + ': erro ao avaliar a lógica: ' + e.message); C = function () {}; C.prototype.renderVals = function () { return {}; }; }
    try { this.c = new C(props || {}); if (!this.c.props) this.c.props = props || {}; }
    catch (e) { opts.onError && opts.onError((board.path || '?') + ': erro no construtor: ' + e.message); this.c = { props: {}, renderVals: function () { return {}; } }; }
    this.pending = false; this.cbs = [];
    // eventos delegados na raiz: o handler é lido do atributo na hora do evento (sobrevive à reconciliação)
    DELEGATED.forEach(function (type) {
      root.addEventListener(type, function (e) { self.dispatch(e, type); }, type === 'scroll' || type === 'focusin' || type === 'focusout' || type === 'mouseover' || type === 'mouseout');
    });
  }
  Instance.prototype.dispatch = function (e, type) {
    var attr = 'data-dc-on-' + type;
    for (var el = e.target; el && el !== this.root.parentNode; el = el.parentNode) {
      if (el.nodeType !== 1) continue;
      if (el.tagName === 'DC-IMPORT' && el !== e.target && el.__dcChild && el.contains(e.target)) return; // o filho trata
      if (el.hasAttribute && el.hasAttribute(attr)) {
        var fn = this.handlers[+el.getAttribute(attr)];
        if (typeof fn !== 'function') return;
        if (type === 'submit') e.preventDefault();
        try { fn.call(null, e); }
        catch (err) { this.opts.onError && this.opts.onError((this.board.path || '?') + ': handler on' + (el.getAttribute('data-dc-handler') || type) + ' lançou: ' + err.message); }
        if (type !== 'mouseover' && type !== 'mouseout') return;
      }
      if (type === 'focusin' || type === 'focusout') return;  // foco não sobe
    }
  };
  Instance.prototype.reg = function (v) { this.handlers.push(v); return this.handlers.length - 1; };
  Instance.prototype.schedule = function (cb) {
    if (cb) this.cbs.push(cb);
    if (!this.mounted || this.pending) return;
    var self = this; this.pending = true;
    Promise.resolve().then(function () { self.pending = false; self.render(); var cbs = self.cbs; self.cbs = []; cbs.forEach(function (f) { try { f(); } catch (e) {} }); });
  };
  Instance.prototype.render = function () {
    var opts = this.opts, board = this.board, vals;
    try { vals = this.c.renderVals ? this.c.renderVals() : {}; }
    catch (e) { opts.onError && opts.onError((board.path || '?') + ': renderVals lançou: ' + e.message); vals = {}; }
    this.handlers = [];
    var tpl = board.template || '';
    if (opts.blobs) tpl = tpl.replace(/\/_blob\/([0-9a-zA-Z_-]+)/g, function (all, id) { return opts.blobs[id] || all; });
    var html;
    try { html = new Renderer(this).fill(tpl, vals || {}); }
    catch (e) { opts.onError && opts.onError((board.path || '?') + ': template: ' + e.message); html = ''; }
    var tmp = this.root.ownerDocument.createElement(this.root.tagName);
    tmp.innerHTML = html;
    this.prep(tmp);
    morphChildren(this.root, tmp);
    this.imports();
    var first = !this.mounted; this.mounted = true;
    try {
      if (first && this.c.componentDidMount) this.c.componentDidMount();
      else if (!first && this.c.componentDidUpdate) this.c.componentDidUpdate(this.c.props, this.c.state);
    } catch (e) { opts.onError && opts.onError((board.path || '?') + ': ciclo de vida: ' + e.message); }
  };
  // marca eventos e refs no HTML novo, antes da reconciliação
  Instance.prototype.prep = function (tmp) {
    var self = this;
    Array.prototype.forEach.call(tmp.querySelectorAll('*'), function (el) {
      Array.prototype.slice.call(el.attributes).forEach(function (a) {
        var m = /^data-dc-ev-(.+)$/.exec(a.name);
        if (!m) return;
        var ev = EVMAP[m[1]] || m[1];
        var tagn = el.tagName.toLowerCase(), typ = (el.getAttribute('type') || '').toLowerCase();
        if (ev === 'change' && (tagn === 'textarea' || (tagn === 'input' && !/checkbox|radio|file|range|color|date/.test(typ)))) ev = 'input';
        el.removeAttribute(a.name);
        el.setAttribute('data-dc-on-' + ev, a.value);
        el.setAttribute('data-dc-handler', ev === 'focusin' ? 'focus' : ev === 'focusout' ? 'blur' : ev);
      });
    });
  };
  Instance.prototype.imports = function () {
    var self = this, opts = this.opts;
    Array.prototype.forEach.call(this.root.querySelectorAll('[data-dc-ref]'), function (el) {
      var r = self.handlers[+el.getAttribute('data-dc-ref')];
      if (r && typeof r === 'object') r.current = el;
    });
    // <dc-import name="Card"> monta a prancha irmã Card.dc.html com as props
    Array.prototype.forEach.call(this.root.querySelectorAll('dc-import'), function (el) {
      if (el.parentNode && el.parentNode.closest && el.parentNode.closest('dc-import')) return; // é de um filho
      var name = el.getAttribute('name'), b = opts.boards && (opts.boards[name + '.dc.html'] || opts.boards[name]);
      var props = {};
      Array.prototype.slice.call(el.attributes).forEach(function (a) {
        var m = /^data-dc-p-(.+)$/.exec(a.name);
        if (m) props[camel(m[1])] = self.handlers[+a.value].v;
      });
      if (!b) { opts.onError && opts.onError((self.board.path || '?') + ': <dc-import name="' + name + '"> sem prancha'); return; }
      var child = el.__dcChild;
      if (child && child.board === b) { child.c.props = Object.assign({}, b.props || {}, props); child.render(); }
      else {
        el.innerHTML = ''; el.style.display = 'contents';
        child = new Instance(el, b, opts, Object.assign({}, b.props || {}, props)); el.__dcChild = child; child.render();
      }
    });
  };

  function mount(root, board, opts) {
    opts = opts || {};
    // links entre pranchas
    root.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href]');
      if (!a || !root.contains(a)) return;
      var h = a.getAttribute('href');
      if (/^https?:|^mailto:|^tel:/.test(h)) { a.setAttribute('target', '_blank'); a.setAttribute('rel', 'noopener'); return; }
      if (h.charAt(0) === '#') return;
      if (/\.dc\.html(#.*)?$/.test(h)) {
        e.preventDefault();
        var base = (board.path || '').split('/').slice(0, -1);
        var target = h.charAt(0) === '/' ? h.slice(1) : base.concat(h.split('/')).join('/');
        var parts = []; target.split('/').forEach(function (p) { if (p === '..') parts.pop(); else if (p && p !== '.') parts.push(p); });
        opts.onNavigate && opts.onNavigate(parts.join('/').replace(/#.*$/, ''));
      }
    }, true);
    var inst = new Instance(root, board, opts, Object.assign({}, board.props || {}));
    inst.render();
    return inst;
  }

  var api = { mount: mount, lookup: lookup, esc: esc };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (typeof window !== 'undefined') window.ForjaDC = api;
})();
