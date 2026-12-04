/* Antes e depois de cada regra da ui-craft num app de banco fictício ("Banco Exemplo").
   O "depois" usa os tokens de: tokens.py --marca "#0f766e" --personalidade neutra.
   Uso: BANCO_CSS (estilos, escopo .bk) e BANCO (lista {id, mud, a, d}). */
var BANCO_CSS = `
.bk{--f:#f2f8f7;--s:#fff;--s2:#e3eeec;--b:#d1dcda;--t:#2f3736;--t2:#697271;--t3:#808a89;--a:#278077;--as:#d4f3ee;--ast:#0d5249;--mt:#186860;--ok:#00873c;--er:#b9423f;--er50:#fff4f3;--er9:#5e1a19;
 --sh1:0 1px 2px rgb(15 38 36/.06),0 1px 3px rgb(15 38 36/.1);--sh3:0 4px 6px rgb(15 38 36/.05),0 10px 20px rgb(15 38 36/.1);--r:8px;
 font:14px/1.5 Inter,system-ui,sans-serif;background:var(--f);color:var(--t);border-radius:14px;padding:16px;min-height:0;display:flex;flex-direction:column;gap:12px;overflow:hidden;position:relative;text-align:left;letter-spacing:0}
.bk *{box-sizing:border-box}
.bk .lb{font-size:12px;color:var(--t2);font-weight:500}
.bk .cap{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--t2);font-weight:600}
.bk .val{font:700 28px/1.1 Inter,sans-serif;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.bk .h{font:700 18px/1.25 Inter,sans-serif;letter-spacing:-.01em}
.bk .num{font-variant-numeric:tabular-nums;font-weight:600;white-space:nowrap}
.bk .neg{color:var(--t)}.bk .pos{color:var(--ok)}
.bk .row{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid var(--s2)}
.bk .row:last-child{border-bottom:0}
.bk .nm{font-weight:600;font-size:14px}.bk .sm{font-size:12px;color:var(--t2)}
.bk .card{background:var(--s);border-radius:12px;padding:16px;box-shadow:var(--sh1)}
.bk .btn{height:40px;padding:0 16px;border-radius:var(--r);background:var(--a);color:#fff;font-weight:600;font-size:14px;display:inline-flex;align-items:center;justify-content:center;border:0}
.bk .btn2{height:40px;padding:0 16px;border-radius:var(--r);background:var(--as);color:var(--ast);font-weight:600;font-size:14px;display:inline-flex;align-items:center;justify-content:center}
.bk .btn3{height:40px;padding:0 8px;color:var(--mt);font-weight:600;font-size:14px;display:inline-flex;align-items:center}
.bk .acts{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.bk .in{height:44px;border:1px solid var(--b);border-radius:var(--r);background:var(--s);padding:0 12px;display:flex;align-items:center;font-size:15px;color:var(--t)}
.bk .ph{color:var(--t3)}
.bk .ic{width:36px;height:36px;border-radius:50%;background:var(--as);display:grid;place-items:center;flex:none}
.bk .ic svg{width:18px;height:18px;stroke:var(--mt);fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.bk .li{display:flex;gap:12px;align-items:center}
.bk .wide{width:520px;transform:scale(.5);transform-origin:top left;height:0}
.bk .tag{font-size:12px;font-weight:600;padding:2px 8px;border-radius:999px;background:var(--s2);color:var(--t2)}
.bk .mut{color:var(--t2)}.bk .t3{color:var(--t3)}
.bk .sw{display:grid;grid-template-columns:repeat(10,1fr);gap:3px}.bk .sw i{height:28px;border-radius:4px;display:block}
.bk.dk{--f:#091110;--s:#131b1a;--s2:#1c2625;--b:#2a3534;--t:#e6edec;--t2:#afbab8;--t3:#899593;--a:#5db5ab;--as:#142b29;--ast:#b2e5de;--mt:#89d1c8;--ok:#48be6b}
.bk.dk .btn{color:#1b2524}
`;

var _ic = {
  seta: '<svg viewBox="0 0 24 24"><path d="M7 17 17 7M8 7h9v9"/></svg>',
  pix: '<svg viewBox="0 0 24 24"><path d="m12 3 9 9-9 9-9-9z"/><path d="m8 12 4-4 4 4-4 4z"/></svg>',
  cartao: '<svg viewBox="0 0 24 24"><rect x="3" y="6" width="18" height="12" rx="2"/><path d="M3 10h18"/></svg>',
  user: '<svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/></svg>',
  ok: '<svg viewBox="0 0 24 24"><path d="m5 12 5 5 9-10"/></svg>',
  mais: '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
  casa: '<svg viewBox="0 0 24 24"><path d="M3 11 12 4l9 7M5 10v10h14V10"/></svg>',
  dir: '<svg viewBox="0 0 24 24"><path d="m9 6 6 6-6 6"/></svg>',
  baixo: '<svg viewBox="0 0 24 24"><path d="M12 5v14M6 13l6 6 6-6"/></svg>',
  cima: '<svg viewBox="0 0 24 24"><path d="M12 19V5M6 11l6-6 6 6"/></svg>'
};
function _r(nm, sm, v, cls) { return '<div class="row"><div><div class="nm">' + nm + '</div><div class="sm">' + sm + '</div></div><div class="num ' + (cls || 'neg') + '">' + v + '</div></div>'; }
function _ext() { return _r('Mercado Sol', 'Hoje · débito', '− R$ 84,90') + _r('Salário', 'Ontem · Pix', '+ R$ 4.200,00', 'pos') + _r('Farmácia Vida', '12 mar · crédito', '− R$ 37,50'); }
function _saldo() { return '<div><div class="lb">Saldo disponível</div><div class="val">R$ 12.480,35</div></div>'; }
function _i(n) { return '<span class="ic">' + _ic[n] + '</span>'; }

var BANCO = [
/* ── A. Antes de desenhar ───────────────────────────────────────────── */
{id:'A1', mud:'A primeira tela feita resolve a tarefa (transferir), não a casca com menu e área vazia.',
 a:'<div style="display:flex;gap:8px;height:196px"><div style="width:64px;background:#e3eeec;border-radius:8px;padding:8px;display:flex;flex-direction:column;gap:8px"><i style="height:10px;background:#b9c4c2;border-radius:3px;display:block"></i><i style="height:10px;background:#b9c4c2;border-radius:3px;display:block"></i><i style="height:10px;background:#b9c4c2;border-radius:3px;display:block"></i></div><div style="flex:1;border:2px dashed #b9c4c2;border-radius:8px;display:grid;place-items:center;color:#9ba6a4;font-size:13px">conteúdo aqui</div></div>',
 d:'<div class="h">Transferir</div><div><div class="lb" style="margin-bottom:6px">Para</div><div class="in">Ana Souza · Pix</div></div><div><div class="lb" style="margin-bottom:6px">Valor</div><div class="in num">R$ 250,00</div></div><div class="btn">Transferir R$ 250,00</div>'},
{id:'A2', mud:'Em escala de cinza o saldo continua sendo visto primeiro: 28 px/700 contra 14 px, não só a cor verde.',
 a:'<div style="filter:grayscale(1);display:flex;flex-direction:column;gap:10px"><div style="font-size:14px;color:#4a7">Saldo disponível</div><div style="font-size:15px;color:#0a8">R$ 12.480,35</div><div style="font-size:14px;color:#c55">Fatura do cartão R$ 1.240,00</div><div style="font-size:14px;color:#37c">Investimentos R$ 8.900,00</div></div>',
 d:'<div style="filter:grayscale(1);display:flex;flex-direction:column;gap:12px">' + _saldo() + '<div class="row"><span class="mut">Fatura do cartão</span><span class="num">R$ 1.240,00</span></div><div class="row"><span class="mut">Investimentos</span><span class="num">R$ 8.900,00</span></div></div>'},
{id:'A3', mud:'Uma tela inteira com o estado vazio desenhado, no lugar de três abas “em breve”.',
 a:'<div class="acts"><span class="tag">Investir (em breve)</span><span class="tag">Seguros (em breve)</span><span class="tag">Cripto (em breve)</span></div><div style="flex:1;border:2px dashed #d1dcda;border-radius:8px;display:grid;place-items:center;color:#9ba6a4;font-size:13px">TODO</div>',
 d:'<div class="h">Caixinhas</div><div class="card" style="text-align:center;display:flex;flex-direction:column;align-items:center;gap:8px">' + _i('mais') + '<div class="nm">Guarde para um objetivo</div><div class="sm">Rende 100 % do CDI, com resgate quando quiser.</div><div class="btn" style="margin-top:4px">Criar caixinha</div></div>'},
{id:'A4', mud:'3 raios (0, 6, 20 px) e 3 fontes → raio 8 e uma família só.',
 a:'<div style="font-family:Georgia,serif;font-size:22px;font-style:italic">Meu cartão</div><div style="background:#fff;border-radius:20px;padding:14px;font-family:Courier New,monospace">Final 4417 · R$ 1.240,00</div><div class="acts"><span style="background:#278077;color:#fff;padding:9px 14px;border-radius:0;font-weight:600">Pagar fatura</span><span style="border:1px solid #278077;color:#278077;padding:8px 14px;border-radius:6px">Ajustes</span></div>',
 d:'<div class="h">Meu cartão</div><div class="card li">' + _i('cartao') + '<div style="flex:1"><div class="nm">Final 4417</div><div class="sm">Fatura fecha dia 5</div></div><div class="num">R$ 1.240,00</div></div><div class="acts"><span class="btn">Pagar fatura</span><span class="btn2">Ajustes</span></div>'},
{id:'A5', mud:'Espaços 13, 17 e 22 px e fontes 15 e 17 px → 12, 16 e 24 px dos tokens.',
 a:'<div style="padding:13px;background:#fff;border-radius:9px"><div style="font-size:17px;font-weight:600;margin-bottom:7px">Pix</div><div style="font-size:15px;margin-bottom:22px;color:#697271">Envie em segundos</div><div style="display:flex;gap:13px"><span style="padding:11px 17px;background:#278077;color:#fff;border-radius:5px">Enviar</span><span style="padding:11px 17px;background:#e3eeec;border-radius:11px">Receber</span></div></div>',
 d:'<div class="card"><div class="h" style="margin-bottom:4px">Pix</div><div class="mut" style="margin-bottom:16px">Envie em segundos</div><div class="acts"><span class="btn">Enviar</span><span class="btn2">Receber</span></div></div>'},
/* ── B. Hierarquia ──────────────────────────────────────────────────── */
{id:'B1', mud:'Um primário (saldo), dois secundários (ações) e o resto terciário; antes tudo tinha 14 px e o mesmo peso.',
 a:'<div style="font-size:14px;font-weight:600">Saldo disponível</div><div style="font-size:14px;font-weight:600">R$ 12.480,35</div><div style="font-size:14px;font-weight:600;color:#278077">Pix</div><div style="font-size:14px;font-weight:600;color:#278077">Pagar boleto</div><div style="font-size:14px;font-weight:600;color:#278077">Ver extrato</div>',
 d:_saldo() + '<div class="acts"><span class="btn">Pix</span><span class="btn2">Pagar boleto</span></div><span class="btn3" style="padding:0">Ver extrato</span>'},
{id:'B2', mud:'Título 28 px peso 300 → 18 px peso 700; três cores de texto em vez de uma.',
 a:'<div style="font-size:28px;font-weight:300;line-height:1.1">Fatura de março</div><div style="font-weight:300;color:#2f3736">Fecha em 5 de abril</div><div style="font-weight:300;color:#2f3736">Valor atual R$ 1.240,00</div>',
 d:'<div class="h">Fatura de março</div><div class="sm">Fecha em 5 de abril</div><div><div class="lb">Valor atual</div><div class="val" style="font-size:24px">R$ 1.240,00</div></div>'},
{id:'B3', mud:'Os itens inativos ficaram quietos (cinza); o ativo usa a única cor de destaque.',
 a:'<div style="flex:1"></div><div style="display:flex;justify-content:space-around;background:#fff;border-radius:12px;padding:10px;font-weight:700;font-size:13px"><span style="color:#e11d48">Início</span><span style="color:#2563eb">Pix</span><span style="color:#7c3aed">Cartão</span><span style="color:#d97706">Perfil</span></div>',
 d:'<div style="flex:1"></div><div style="display:flex;justify-content:space-around;background:var(--s);border-radius:12px;padding:10px;font-size:13px;box-shadow:var(--sh1)"><span style="color:var(--mt);font-weight:700">Início</span><span class="t3">Pix</span><span class="t3">Cartão</span><span class="t3">Perfil</span></div>'},
{id:'B4', mud:'Cinza sobre o verde (1,9:1, apagado) → tom 100 da mesma matiz sobre o fundo 700 (5,6:1).',
 a:'<div style="background:#278077;border-radius:12px;padding:16px"><div style="color:#9ca3af;font-size:12px">Limite disponível</div><div style="color:#fff;font:700 26px Inter">R$ 3.760,00</div><div style="color:#9ca3af;font-size:12px">de R$ 5.000,00</div></div>',
 d:'<div style="background:#186860;border-radius:12px;padding:16px"><div style="color:#d4f3ee;font-size:12px">Limite disponível</div><div style="color:#fff;font:700 26px Inter">R$ 3.760,00</div><div style="color:#d4f3ee;font-size:12px">de R$ 5.000,00</div></div>'},
{id:'B5', mud:'“Nome:”, “Valor:”, “Data:” saíram: o valor e a data se explicam sozinhos.',
 a:'<div class="card" style="display:flex;flex-direction:column;gap:4px"><div>Nome: Ana Souza</div><div>Valor: R$ 120,00</div><div>Data: 12/03/2026</div><div>Tipo: Pix enviado</div></div>',
 d:'<div class="card li">' + _i('user') + '<div style="flex:1"><div class="nm">Ana Souza</div><div class="sm">Pix enviado · 12 mar</div></div><div class="num">− R$ 120,00</div></div>'},
{id:'B6', mud:'O título da seção é um h2 semântico, mas visualmente pequeno (12 px, 600, cinza), e o conteúdo manda.',
 a:'<div style="font-size:26px;font-weight:700;line-height:1.1">Últimas transações</div>' + _r('Mercado Sol', 'Hoje', '− R$ 84,90'),
 d:'<div class="cap">Últimas transações</div><div>' + _ext() + '</div>'},
{id:'B7', mud:'Ícones sólidos pretos roubavam a atenção; agora ficam em tom suave e o texto lidera.',
 a:'<div class="li"><span style="width:36px;height:36px;border-radius:8px;background:#111;flex:none"></span><div><div style="font-weight:400">Pix</div></div></div><div class="li"><span style="width:36px;height:36px;border-radius:8px;background:#111;flex:none"></span><div style="font-weight:400">Boleto</div></div><div class="li"><span style="width:36px;height:36px;border-radius:8px;background:#111;flex:none"></span><div style="font-weight:400">Recarga</div></div>',
 d:'<div class="li">' + _i('pix') + '<div class="nm">Pix</div></div><div class="li">' + _i('cartao') + '<div class="nm">Boleto</div></div><div class="li">' + _i('seta') + '<div class="nm">Recarga</div></div>'},
{id:'B8', mud:'“Excluir cartão” deixou de ser o botão vermelho sólido; vira ação de texto, e o primário é “Ver fatura”.',
 a:'<div class="h">Cartão virtual</div><div class="sm">Final 9921</div><div class="acts"><span style="height:40px;padding:0 16px;border-radius:8px;background:#dc2626;color:#fff;font-weight:600;display:inline-flex;align-items:center">Excluir cartão</span><span class="btn2">Ver fatura</span></div>',
 d:'<div class="h">Cartão virtual</div><div class="sm">Final 9921</div><div class="acts"><span class="btn">Ver fatura</span><span class="btn3" style="color:var(--er)">Excluir cartão</span></div>'},
/* ── C. Espaço ──────────────────────────────────────────────────────── */
{id:'C1', mud:'Padding 4 → 16 px, entre linhas 2 → 12 px: começou largo e apertou até ficar certo.',
 a:'<div style="background:#fff;border-radius:8px;padding:4px"><div style="font-weight:700">Resumo do mês</div><div style="display:flex;justify-content:space-between;margin-top:2px"><span>Entradas</span><b>R$ 5.100</b></div><div style="display:flex;justify-content:space-between"><span>Saídas</span><b>R$ 3.240</b></div><div style="display:flex;justify-content:space-between"><span>Rendimento</span><b>R$ 42</b></div></div>',
 d:'<div class="card" style="display:flex;flex-direction:column;gap:12px"><div class="nm">Resumo do mês</div><div class="row" style="padding:0;border:0"><span class="mut">Entradas</span><span class="num">R$ 5.100</span></div><div class="row" style="padding:0;border:0"><span class="mut">Saídas</span><span class="num">R$ 3.240</span></div><div class="row" style="padding:0;border:0"><span class="mut">Rendimento</span><span class="num">R$ 42</span></div></div>'},
{id:'C2', mud:'Margens 7, 13, 19 px → 8, 16, 24 px: os blocos passam a alinhar entre si.',
 a:'<div style="background:#fff;border-radius:8px;padding:13px;margin-left:3px"><div class="nm" style="margin-bottom:7px">Meta: viagem</div><div style="height:8px;background:#e3eeec;border-radius:4px;margin-bottom:19px"><i style="display:block;width:62%;height:8px;background:#278077;border-radius:4px"></i></div><div class="sm">R$ 3.100 de R$ 5.000</div></div><div style="background:#fff;border-radius:8px;padding:9px 13px;margin-left:7px" class="sm">Próximo depósito: dia 10</div>',
 d:'<div class="card"><div class="nm" style="margin-bottom:8px">Meta: viagem</div><div style="height:8px;background:var(--s2);border-radius:4px;margin-bottom:16px"><i style="display:block;width:62%;height:8px;background:var(--a);border-radius:4px"></i></div><div class="sm">R$ 3.100 de R$ 5.000</div></div><div class="card sm" style="padding:12px 16px">Próximo depósito: dia 10</div>'},
{id:'C3', mud:'Rótulo a 6 px do seu campo e 20 px do campo de cima: antes ficava no meio dos dois (16/16).',
 a:'<div class="lb">Chave Pix</div><div style="height:16px"></div><div class="in ph">CPF, e-mail ou celular</div><div style="height:16px"></div><div class="lb">Valor</div><div style="height:16px"></div><div class="in ph">R$ 0,00</div>',
 d:'<div><div class="lb" style="margin-bottom:6px">Chave Pix</div><div class="in ph">CPF, e-mail ou celular</div></div><div style="margin-top:8px"><div class="lb" style="margin-bottom:6px">Valor</div><div class="in ph">R$ 0,00</div></div>'},
{id:'C4', mud:'Cada campo do tamanho da resposta (CEP 9 dígitos, UF 2 letras) em vez de esticar tudo até a borda.',
 a:'<div class="lb">CEP</div><div class="in ph" style="width:100%">00000-000</div><div class="lb">UF</div><div class="in ph" style="width:100%">SP</div><div class="lb">Número</div><div class="in ph" style="width:100%">123</div>',
 d:'<div style="display:flex;gap:12px;flex-wrap:wrap"><div><div class="lb" style="margin-bottom:6px">CEP</div><div class="in ph" style="width:128px">00000-000</div></div><div><div class="lb" style="margin-bottom:6px">UF</div><div class="in ph" style="width:64px">SP</div></div></div><div><div class="lb" style="margin-bottom:6px">Número</div><div class="in ph" style="width:96px">123</div></div>'},
{id:'C5', mud:'Menu lateral com largura fixa de ícones (56 px) e o conteúdo com o resto, em vez de 50 % / 50 %.',
 a:'<div style="display:flex;gap:8px;height:190px"><div style="width:50%;background:#e3eeec;border-radius:8px;padding:8px;font-size:12px;display:flex;flex-direction:column;gap:8px"><span>Início</span><span>Pix</span><span>Cartão</span></div><div style="width:50%;background:#fff;border-radius:8px;padding:8px;font-size:12px">Saldo<br><b>R$ 12.480</b></div></div>',
 d:'<div style="display:flex;gap:8px;height:190px"><div style="width:56px;flex:none;background:var(--s);border-radius:8px;padding:8px 0;display:flex;flex-direction:column;align-items:center;gap:8px;box-shadow:var(--sh1)">' + _i('casa') + _i('pix') + _i('cartao') + '</div><div class="card" style="flex:1">' + _saldo() + '</div></div>'},
{id:'C6', mud:'No celular o título vai de 48 → 24 px enquanto o corpo fica em 16 px (1,5×, não 3×).',
 a:'<div style="font:700 44px/1 Inter;letter-spacing:-.02em;overflow-wrap:anywhere">Empréstimo pessoal</div><div style="font-size:14px">Taxa a partir de 1,9 % ao mês</div>',
 d:'<div style="font:700 24px/1.2 Inter;letter-spacing:-.01em">Empréstimo pessoal</div><div>Taxa a partir de 1,9 % ao mês</div><div class="btn" style="align-self:flex-start">Simular</div>'},
{id:'C7', mud:'Título da seção com 28 px acima e 8 px abaixo: ele pertence ao que introduz.',
 a:_r('Mercado Sol', 'Hoje', '− R$ 84,90') + '<div style="margin:14px 0;font-weight:700">Ontem</div>' + _r('Salário', 'Pix', '+ R$ 4.200,00', 'pos'),
 d:'<div>' + _r('Mercado Sol', 'Hoje', '− R$ 84,90') + '</div><div class="cap" style="margin:16px 0 0">Ontem</div><div style="margin-top:-4px">' + _r('Salário', 'Pix', '+ R$ 4.200,00', 'pos') + '</div>'},
/* ── D. Texto ───────────────────────────────────────────────────────── */
{id:'D1', mud:'7 tamanhos (11, 13, 15, 17, 19, 22, 27 px) → 3 da escala (12, 14, 28).',
 a:'<div style="font-size:13px">Saldo</div><div style="font-size:27px;font-weight:700">R$ 12.480,35</div><div style="font-size:15px">Rendeu R$ 42 este mês</div><div style="font-size:19px;font-weight:600">Cartão</div><div style="font-size:17px">Fatura R$ 1.240</div><div style="font-size:11px">Vence dia 10</div><div style="font-size:22px">Pix</div>',
 d:_saldo() + '<div class="sm">Rendeu R$ 42 este mês</div><div class="row"><div><div class="nm">Cartão</div><div class="sm">Vence dia 10</div></div><span class="num">R$ 1.240</span></div>'},
{id:'D2', mud:'Serifa itálica e Courier na interface → uma sans com 400 e 600 para tudo.',
 a:'<div style="font-family:Georgia,serif;font-style:italic;font-size:20px">Olá, Carlos</div><div style="font-family:Courier New,monospace;font-size:24px;font-weight:700">R$ 12.480,35</div><div style="font-family:Georgia,serif;font-size:14px">Último acesso hoje às 09:12</div>',
 d:'<div class="h">Olá, Carlos</div>' + _saldo() + '<div class="sm">Último acesso hoje às 09:12</div>'},
{id:'D3', largo:1, mud:'Linha esticada até a borda (mais de 120 caracteres no desktop) → max-width: 65ch, cerca de 65 caracteres.',
 a:'<div class="lb">Termos do empréstimo</div><div style="font-size:14px;line-height:1.5">Ao contratar o empréstimo você concorda com a taxa efetiva informada na simulação, com o débito automático das parcelas na data escolhida e com a consulta ao seu histórico de crédito nos órgãos competentes, podendo cancelar a contratação em até sete dias corridos.</div>',
 d:'<div class="lb">Termos do empréstimo</div><div style="font-size:14px;line-height:1.6;max-width:65ch">Ao contratar o empréstimo você concorda com a taxa efetiva informada na simulação, com o débito automático das parcelas na data escolhida e com a consulta ao seu histórico de crédito nos órgãos competentes, podendo cancelar a contratação em até sete dias corridos.</div>'},
{id:'D4', mud:'Corpo com altura de linha 1,05 → 1,5 e título com 1,6 → 1,15.',
 a:'<div style="font:700 22px/1.6 Inter">Seu limite aumentou para R$ 6.000</div><div style="font-size:14px;line-height:1.05">O novo limite já está disponível no cartão físico e no virtual. Você pode ajustar quanto quer usar a qualquer momento.</div>',
 d:'<div style="font:700 22px/1.15 Inter;letter-spacing:-.01em">Seu limite aumentou para R$ 6.000</div><div style="line-height:1.5">O novo limite já está disponível no cartão físico e no virtual. Você pode ajustar quanto quer usar a qualquer momento.</div>'},
{id:'D5', mud:'Título e “Ver tudo” alinhados pela linha de base, não pelo centro.',
 a:'<div style="display:flex;justify-content:space-between;align-items:center"><span style="font:700 22px Inter">Extrato</span><span style="font-size:12px;color:#186860;font-weight:600">Ver tudo</span></div><div>' + _ext() + '</div>',
 d:'<div style="display:flex;justify-content:space-between;align-items:baseline"><span style="font:700 22px Inter;letter-spacing:-.01em">Extrato</span><span style="font-size:13px;color:var(--mt);font-weight:600">Ver tudo</span></div><div>' + _ext() + '</div>'},
{id:'D6', mud:'Uma lista em que tudo é clicável não precisa ser azul sublinhada: peso 600 e seta.',
 a:'<div style="display:flex;flex-direction:column;gap:12px;color:#2563eb;text-decoration:underline"><span>Meus dados</span><span>Segurança e senha</span><span>Limites do Pix</span><span>Ajuda</span></div>',
 d:'<div>' + ['Meus dados', 'Segurança e senha', 'Limites do Pix', 'Ajuda'].map(function (x) { return '<div class="row"><span class="nm">' + x + '</span><span style="width:16px;height:16px;display:inline-block"><svg viewBox="0 0 24 24" style="stroke:#808a89;fill:none;stroke-width:2;width:16px;height:16px"><path d="m9 6 6 6-6 6"/></svg></span></div>'; }).join('') + '</div>'},
{id:'D7', mud:'Texto longo à esquerda; valores à direita com algarismos tabulares.',
 a:'<div style="text-align:center">O rendimento é calculado todo dia útil sobre o saldo guardado e aparece no extrato no dia seguinte.</div><div style="display:flex;flex-direction:column;gap:4px"><div>Jan &nbsp; R$ 38,10</div><div>Fev &nbsp; R$ 141,92</div><div>Mar &nbsp; R$ 9,05</div></div>',
 d:'<div>O rendimento é calculado todo dia útil sobre o saldo guardado e aparece no extrato no dia seguinte.</div><div>' + _r('Jan', '', 'R$ 38,10', 'neg') + _r('Fev', '', 'R$ 141,92', 'neg') + _r('Mar', '', 'R$ 9,05', 'neg') + '</div>'},
{id:'D8', mud:'Caixa alta ganhou +0,08 em de tracking; o título grande, −0,02 em.',
 a:'<div style="text-transform:uppercase;font-size:11px;font-weight:600;color:#697271">Saldo disponível</div><div style="font:700 34px/1.1 Inter">R$ 12.480,35</div>',
 d:'<div class="cap">Saldo disponível</div><div style="font:700 34px/1.1 Inter;letter-spacing:-.02em;font-variant-numeric:tabular-nums">R$ 12.480,35</div>'},
{id:'D9', mud:'Texto de 13 px em peso 300 e cinza claro → 400/600 com cinza de 5:1.',
 a:'<div style="font-weight:300;font-size:13px;color:#9ba6a4">Transferência agendada para amanhã às 08:00</div><div style="font-weight:300;font-size:13px;color:#9ba6a4">Você pode cancelar até as 23:59 de hoje</div>',
 d:'<div class="nm">Transferência agendada para amanhã às 08:00</div><div class="sm">Você pode cancelar até as 23:59 de hoje</div>'},
/* ── E. Cor ─────────────────────────────────────────────────────────── */
{id:'E1', mud:'Tons escolhidos no olho, com saltos irregulares → escala OKLCH com a mesma luz por passo.',
 a:'<div class="lb">Tons do verde, escolhidos um a um</div><div class="sw"><i style="background:#e9f9f4"></i><i style="background:#c5ede1"></i><i style="background:#c0e8dc"></i><i style="background:#5ac2a7"></i><i style="background:#43b08f"></i><i style="background:#1f8d70"></i><i style="background:#1e8a6c"></i><i style="background:#135c48"></i><i style="background:#10503f"></i><i style="background:#0b2e25"></i></div>',
 d:'<div class="lb">Escala OKLCH 50–900</div><div class="sw"><i style="background:#ebfbf8"></i><i style="background:#d4f3ee"></i><i style="background:#b2e5de"></i><i style="background:#89d1c8"></i><i style="background:#5db5ab"></i><i style="background:#3f9890"></i><i style="background:#278077"></i><i style="background:#186860"></i><i style="background:#0d5249"></i><i style="background:#0b3e37"></i></div>'},
{id:'E2', mud:'Sete matizes nas categorias → marca, cinzas e cores de estado; categoria diferencia por ícone e nome.',
 a:'<div class="acts"><span style="background:#e11d48;color:#fff" class="tag">Mercado</span><span style="background:#7c3aed;color:#fff" class="tag">Transporte</span><span style="background:#f59e0b;color:#fff" class="tag">Lazer</span><span style="background:#06b6d4;color:#fff" class="tag">Saúde</span><span style="background:#84cc16;color:#fff" class="tag">Casa</span><span style="background:#ec4899;color:#fff" class="tag">Pets</span></div>',
 d:'<div class="acts"><span class="tag">Mercado</span><span class="tag">Transporte</span><span class="tag">Lazer</span><span class="tag">Saúde</span><span class="tag" style="background:var(--as);color:var(--ast)">Casa</span><span class="tag">Pets</span></div><div class="sm">Selecionada: Casa</div>'},
{id:'E3', mud:'Alerta com fundo 50 e texto 900 da mesma escala (11,2:1); antes, texto 400 sobre 50 (2,3:1).',
 a:'<div style="background:#ebfbf8;border-radius:10px;padding:14px;color:#5db5ab"><b>Pix agendado</b><br>R$ 250,00 para Ana amanhã</div>',
 d:'<div style="background:#ebfbf8;border-radius:10px;padding:14px;color:#0b3e37"><b>Pix agendado</b><br>R$ 250,00 para Ana amanhã</div>'},
{id:'E4', mud:'Tom escuro só escurecido ficava lamacento; o tom 900 com croma mantido continua da família.',
 a:'<div style="background:#2d3b39;color:#e8eeee;border-radius:12px;padding:16px"><div class="lb" style="color:#a7b1b0">Cartão Black</div><div style="font:700 22px Inter">Final 0042</div></div>',
 d:'<div style="background:#0b3e37;color:#d4f3ee;border-radius:12px;padding:16px"><div class="lb" style="color:#89d1c8">Cartão Black</div><div style="font:700 22px Inter">Final 0042</div></div>'},
{id:'E5', mud:'Cinza puro (#888, #eee) → cinzas com um pouco da matiz da marca.',
 a:'<div style="background:#eeeeee;border-radius:12px;padding:14px;color:#333"><div style="color:#888;font-size:12px">Investimentos</div><div style="font:700 20px Inter">R$ 8.900,00</div><div style="color:#888;font-size:12px">+ 0,82 % no mês</div></div>',
 d:'<div style="background:#e3eeec;border-radius:12px;padding:14px;color:#2f3736"><div style="color:#697271;font-size:12px">Investimentos</div><div style="font:700 20px Inter">R$ 8.900,00</div><div style="color:#697271;font-size:12px">+ 0,82 % no mês</div></div>'},
{id:'E6', mud:'Texto secundário de 1,7:1 → 4,9:1 (cinza 600 da escala).',
 a:'<div class="card"><div class="nm">Poupança</div><div style="color:#c4c4c4;font-size:13px">Rendeu R$ 12,40 este mês</div></div>',
 d:'<div class="card"><div class="nm">Poupança</div><div class="sm">Rendeu R$ 12,40 este mês</div></div>'},
{id:'E7', mud:'Entrada e saída não dependem só de verde e vermelho: sinal, seta e palavra.',
 a:'<div class="row"><span>Mercado Sol</span><span style="color:#dc2626;font-weight:600">R$ 84,90</span></div><div class="row"><span>Salário</span><span style="color:#16a34a;font-weight:600">R$ 4.200,00</span></div>',
 d:'<div class="row"><div class="li">' + _i('cima') + '<div><div class="nm">Mercado Sol</div><div class="sm">Saída</div></div></div><span class="num">− R$ 84,90</span></div><div class="row"><div class="li">' + _i('baixo') + '<div><div class="nm">Salário</div><div class="sm">Entrada</div></div></div><span class="num pos">+ R$ 4.200,00</span></div>'},
{id:'E8', mud:'A cor da marca saiu do cabeçalho, dos cards e dos ícones e ficou só na ação.',
 a:'<div style="background:#278077;color:#fff;border-radius:10px;padding:10px;font-weight:700">Início</div><div style="background:#278077;color:#fff;border-radius:10px;padding:12px">Saldo R$ 12.480,35</div><div style="background:#278077;color:#fff;border-radius:10px;padding:12px">Cartão R$ 1.240,00</div><div style="background:#278077;color:#fff;border-radius:10px;padding:10px;text-align:center;font-weight:700">Pix</div>',
 d:'<div class="nm">Início</div><div class="card">' + _saldo() + '</div><div class="card row" style="border:0"><span>Cartão</span><span class="num">R$ 1.240,00</span></div><div class="btn">Pix</div>'},
/* ── F. Profundidade ────────────────────────────────────────────────── */
{id:'F1', mud:'Sombra para o lado (8 px, 0) → para baixo, como se a luz viesse de cima.',
 a:'<div style="background:#fff;border-radius:12px;padding:16px;box-shadow:8px 0 12px rgba(0,0,0,.25)">' + _saldo() + '</div>',
 d:'<div class="card" style="box-shadow:var(--sh3)">' + _saldo() + '</div>'},
{id:'F2', mud:'O menu aberto ganhou nível 3 e o card ficou no nível 1; antes, os dois tinham a mesma sombra.',
 a:'<div style="background:#fff;border-radius:12px;padding:16px;box-shadow:0 2px 6px rgba(0,0,0,.2);position:relative"><div class="nm">Cartão final 4417</div><div class="sm">Fatura R$ 1.240</div><div style="position:absolute;right:12px;top:40px;background:#fff;border-radius:8px;padding:8px 12px;box-shadow:0 2px 6px rgba(0,0,0,.2);font-size:13px;line-height:2">Bloquear<br>Ajustar limite<br>2ª via</div></div>',
 d:'<div class="card" style="position:relative"><div class="nm">Cartão final 4417</div><div class="sm">Fatura R$ 1.240</div><div style="position:absolute;right:12px;top:40px;background:var(--s);border-radius:8px;padding:8px 12px;box-shadow:var(--sh3);font-size:13px;line-height:2">Bloquear<br>Ajustar limite<br>2ª via</div></div>'},
{id:'F3', mud:'Sombra única, preta e sem blur → duas camadas tingidas (ambiente + contato).',
 a:'<div style="background:#fff;border-radius:12px;padding:16px;box-shadow:0 4px 0 #000">' + _saldo() + '</div>',
 d:'<div class="card" style="box-shadow:0 2px 4px rgb(15 38 36/.06),0 8px 16px rgb(15 38 36/.1)">' + _saldo() + '</div>'},
{id:'F4', mud:'Card da mesma cor do fundo sumia; agora o card é branco sobre o fundo tingido, sem sombra.',
 a:'<div style="background:#f2f8f7;border-radius:12px;padding:16px">' + _saldo() + '</div><div style="background:#f2f8f7;border-radius:12px;padding:16px" class="sm">Rendeu R$ 42 este mês</div>',
 d:'<div style="background:var(--s);border-radius:12px;padding:16px">' + _saldo() + '</div><div style="background:var(--s);border-radius:12px;padding:16px" class="sm">Rendeu R$ 42 este mês</div>'},
{id:'F5', mud:'O avatar sobrepõe a faixa do topo e cria camada sem sombra nenhuma.',
 a:'<div style="height:56px;background:#278077;border-radius:12px"></div><div class="li"><span style="width:44px;height:44px;border-radius:50%;background:#b2e5de;flex:none"></span><div><div class="nm">Carlos Ziegler</div><div class="sm">Agência 0001 · Conta 12345-6</div></div></div>',
 d:'<div style="height:56px;background:var(--a);border-radius:12px"></div><div style="margin-top:-38px;padding-left:12px"><span style="width:52px;height:52px;border-radius:50%;background:#b2e5de;display:block;border:4px solid var(--f)"></span></div><div><div class="nm">Carlos Ziegler</div><div class="sm">Agência 0001 · Conta 12345-6</div></div>'},
{id:'F6', mud:'No escuro a sombra não aparece: a elevação vem da superfície mais clara e de 1 px de borda.',
 a:'<div style="background:#091110;margin:-16px;padding:16px;flex:1;display:flex;flex-direction:column;gap:12px"><div style="background:#091110;border-radius:12px;padding:16px;box-shadow:0 8px 24px rgba(0,0,0,.6);color:#e6edec"><div style="font-size:12px;color:#afbab8">Saldo</div><div style="font:700 26px Inter">R$ 12.480,35</div></div></div>',
 d:'<div style="background:#091110;margin:-16px;padding:16px;flex:1;display:flex;flex-direction:column;gap:12px"><div style="background:#131b1a;border-radius:12px;padding:16px;box-shadow:0 0 0 1px rgb(255 255 255/.06);color:#e6edec"><div style="font-size:12px;color:#afbab8">Saldo</div><div style="font:700 26px Inter">R$ 12.480,35</div></div></div>'},
/* ── G. Acabamento ──────────────────────────────────────────────────── */
{id:'G1', mud:'Borda em cada linha, borda e sombra no card → um card com sombra e divisórias leves.',
 a:'<div style="background:#fff;border:1px solid #9ba6a4;border-radius:10px;box-shadow:0 2px 8px rgba(0,0,0,.2);padding:8px;display:flex;flex-direction:column;gap:6px">' + ['Mercado Sol', 'Salário', 'Farmácia Vida'].map(function (x) { return '<div style="border:1px solid #9ba6a4;border-radius:6px;padding:6px">' + x + '</div>'; }).join('') + '</div>',
 d:'<div class="card" style="padding:4px 16px">' + _ext() + '</div>'},
{id:'G2', mud:'Lista com o marcador padrão → checks na cor da marca.',
 a:'<div class="h">Conta Plus</div><ul style="margin:0;padding-left:20px;line-height:1.8"><li>Pix ilimitado</li><li>Cartão sem anuidade</li><li>Saques grátis</li></ul>',
 d:'<div class="h">Conta Plus</div><div style="display:flex;flex-direction:column;gap:10px">' + ['Pix ilimitado', 'Cartão sem anuidade', 'Saques grátis'].map(function (x) { return '<div class="li"><span class="ic" style="width:24px;height:24px"><svg viewBox="0 0 24 24" style="width:14px;height:14px"><path d="m5 12 5 5 9-10"/></svg></span>' + x + '</div>'; }).join('') + '</div>'},
{id:'G3', mud:'Alerta vermelho sólido gritando → fundo suave com uma borda de 4 px à esquerda.',
 a:'<div style="background:#dc2626;color:#fff;border-radius:10px;padding:14px;font-weight:700">FATURA VENCE AMANHÃ! Pague agora para evitar juros!</div>',
 d:'<div style="background:var(--er50);border-left:4px solid var(--er);border-radius:4px 10px 10px 4px;padding:14px;color:var(--er9)"><b>A fatura vence amanhã</b><br>R$ 1.240,00 · pague até 23:59 sem juros</div>'},
{id:'G4', mud:'Gradiente arco-íris → duas matizes vizinhas (≤ 30°) da marca.',
 a:'<div style="background:linear-gradient(90deg,#f43f5e,#f59e0b,#22c55e,#3b82f6,#a855f7);border-radius:14px;padding:18px;color:#fff"><div class="lb" style="color:#fff">Cartão Platinum</div><div style="font:700 22px Inter">Final 7788</div></div>',
 d:'<div style="background:linear-gradient(135deg,#186860,#0b3e37);border-radius:14px;padding:18px;color:#fff"><div class="lb" style="color:#b2e5de">Cartão Platinum</div><div style="font:700 22px Inter">Final 7788</div></div>'},
{id:'G5', mud:'“Nenhum dado.” → o que aparece aqui, por que e a ação que cria o primeiro item.',
 a:'<div class="h">Contatos Pix</div><div style="flex:1;display:grid;place-items:center;color:#9ba6a4">Nenhum dado.</div>',
 d:'<div class="h">Contatos Pix</div><div style="display:flex;flex-direction:column;align-items:center;text-align:center;gap:8px;padding:12px 0">' + _i('user') + '<div class="nm">Seus contatos aparecem aqui</div><div class="sm">Salve quem você paga sempre e mande Pix em dois toques.</div><span class="btn" style="margin-top:4px">Adicionar contato</span></div>'},
{id:'G6', mud:'Select nativo para uma escolha importante → dois cards selecionáveis com o que cada um oferece.',
 a:'<div class="lb">Tipo de conta</div><div class="in" style="justify-content:space-between">Corrente <span>▾</span></div>',
 d:'<div class="lb">Tipo de conta</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px"><div class="card" style="box-shadow:0 0 0 2px var(--a)"><div class="nm">Corrente</div><div class="sm">Pix e cartão</div></div><div class="card"><div class="nm">Poupança</div><div class="sm">Rende todo mês</div></div></div>'},
/* ── H. Imagens e ícones ────────────────────────────────────────────── */
{id:'H1', mud:'Três ilustrações de estilos diferentes → um estilo só (mesma forma, cor e traço).',
 a:'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px"><div style="height:72px;border-radius:8px;background:radial-gradient(circle at 30% 30%,#fde68a,#b45309)"></div><div style="height:72px;border-radius:0;background:repeating-linear-gradient(45deg,#7c3aed 0 6px,#c4b5fd 6px 12px)"></div><div style="height:72px;border-radius:50%;background:#16a34a;border:4px solid #111"></div></div><div class="sm">Investir · Seguros · Empréstimo</div>',
 d:'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px">' + ['seta', 'ok', 'cartao'].map(function (n) { return '<div style="height:72px;border-radius:10px;background:var(--as);display:grid;place-items:center">' + _i(n) + '</div>'; }).join('') + '</div><div class="sm">Investir · Seguros · Empréstimo</div>'},
{id:'H2', mud:'Texto branco sobre a parte clara da “foto” (1,1:1) → véu escuro de 55 % (5,2:1 no pior ponto).',
 a:'<div style="height:150px;border-radius:12px;background:linear-gradient(160deg,#fef3c7,#93c5fd 60%,#1e3a8a);padding:16px;color:#fff;display:flex;flex-direction:column;justify-content:flex-start"><div style="font:700 20px Inter">Viaje sem IOF</div><div style="font-size:13px">Cartão internacional</div></div>',
 d:'<div style="height:150px;border-radius:12px;background:linear-gradient(rgb(0 0 0/.55),rgb(0 0 0/.55)),linear-gradient(160deg,#fef3c7,#93c5fd 60%,#1e3a8a);padding:16px;color:#fff;display:flex;flex-direction:column;justify-content:flex-start"><div style="font:700 20px Inter">Viaje sem IOF</div><div style="font-size:13px">Cartão internacional</div></div>'},
{id:'H3', mud:'Ícone de 24 px ampliado para 64 px fica fino e tosco → 24 px dentro de um círculo de 56 px.',
 a:'<div style="display:flex;flex-direction:column;align-items:center;gap:8px;padding-top:8px"><svg viewBox="0 0 24 24" style="width:72px;height:72px;stroke:#278077;fill:none;stroke-width:1"><path d="m12 3 9 9-9 9-9-9z"/><path d="m8 12 4-4 4 4-4 4z"/></svg><div class="nm">Pix</div></div>',
 d:'<div style="display:flex;flex-direction:column;align-items:center;gap:8px;padding-top:8px"><span class="ic" style="width:56px;height:56px"><svg viewBox="0 0 24 24" style="width:24px;height:24px"><path d="m12 3 9 9-9 9-9-9z"/><path d="m8 12 4-4 4 4-4 4z"/></svg></span><div class="nm">Pix</div></div>'},
{id:'H4', mud:'Foto do contato esticada (proporção perdida) → círculo de 40 px com object-fit: cover.',
 a:'<div class="li"><span style="width:64px;height:28px;border-radius:6px;background:radial-gradient(ellipse 50% 70% at 50% 40%,#e7c3a0 45%,#6b4f3a 46%);flex:none"></span><div class="nm">Ana Souza</div></div><div class="li"><span style="width:20px;height:48px;border-radius:6px;background:radial-gradient(ellipse 50% 30% at 50% 40%,#c9a27e 45%,#2f3736 46%);flex:none"></span><div class="nm">Bruno Lima</div></div>',
 d:'<div class="li"><span style="width:40px;height:40px;border-radius:50%;background:radial-gradient(circle at 50% 40%,#e7c3a0 34%,#6b4f3a 35%);flex:none;box-shadow:inset 0 0 0 1px rgb(0 0 0/.1)"></span><div class="nm">Ana Souza</div></div><div class="li"><span style="width:40px;height:40px;border-radius:50%;background:radial-gradient(circle at 50% 40%,#c9a27e 34%,#2f3736 35%);flex:none;box-shadow:inset 0 0 0 1px rgb(0 0 0/.1)"></span><div class="nm">Bruno Lima</div></div>'},
{id:'H5', mud:'Emoji e ícones de três famílias → um conjunto de linha com o mesmo traço.',
 a:'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;text-align:center;font-size:12px"><div><div style="font-size:26px">💸</div>Pix</div><div><div style="width:28px;height:28px;margin:0 auto;background:#111;border-radius:4px"></div>Boleto</div><div><svg viewBox="0 0 24 24" style="width:28px;height:28px;stroke:#2563eb;fill:none;stroke-width:3"><rect x="3" y="6" width="18" height="12" rx="2"/></svg><br>Cartão</div><div><div style="font-size:26px">📱</div>Recarga</div></div>',
 d:'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;text-align:center;font-size:12px">' + [['pix', 'Pix'], ['cartao', 'Boleto'], ['cartao', 'Cartão'], ['seta', 'Recarga']].map(function (x) { return '<div style="display:flex;flex-direction:column;align-items:center;gap:4px">' + _i(x[0]) + x[1] + '</div>'; }).join('') + '</div>'},
/* ── I. Componentes ─────────────────────────────────────────────────── */
{id:'I1', mud:'Três botões sólidos de cores diferentes → um primário, um secundário e um de texto.',
 a:'<div class="h">Boleto lido</div><div class="sm">R$ 189,90 · vence 15 mar</div><div class="acts"><span style="height:40px;padding:0 14px;border-radius:8px;background:#16a34a;color:#fff;font-weight:600;display:inline-flex;align-items:center">Pagar</span><span style="height:40px;padding:0 14px;border-radius:8px;background:#2563eb;color:#fff;font-weight:600;display:inline-flex;align-items:center">Agendar</span><span style="height:40px;padding:0 14px;border-radius:8px;background:#ea580c;color:#fff;font-weight:600;display:inline-flex;align-items:center">Cancelar</span></div>',
 d:'<div class="h">Boleto lido</div><div class="sm">R$ 189,90 · vence 15 mar</div><div class="acts"><span class="btn">Pagar agora</span><span class="btn2">Agendar</span><span class="btn3">Cancelar</span></div>'},
{id:'I2', mud:'Ícones de 20 px colados → alvos de 44 px com 8 px entre eles.',
 a:'<div class="h">Cartão final 4417</div><div style="display:flex;gap:2px">' + ['cartao', 'ok', 'seta'].map(function (n) { return '<span style="width:20px;height:20px;border-radius:4px;background:#d4f3ee;display:grid;place-items:center"><svg viewBox="0 0 24 24" style="width:12px;height:12px;stroke:#186860;fill:none;stroke-width:2">' + _ic[n].replace(/<\/?svg[^>]*>/g, '') + '</svg></span>'; }).join('') + '</div>',
 d:'<div class="h">Cartão final 4417</div><div style="display:flex;gap:8px">' + ['cartao', 'ok', 'seta'].map(function (n) { return '<span style="width:44px;height:44px;border-radius:10px;background:var(--as);display:grid;place-items:center"><svg viewBox="0 0 24 24" style="width:20px;height:20px;stroke:#186860;fill:none;stroke-width:2">' + _ic[n].replace(/<\/?svg[^>]*>/g, '') + '</svg></span>'; }).join('') + '</div><div class="sm">Bloquear · Desbloquear · Ajustar limite</div>'},
{id:'I3', mud:'Placeholder como rótulo em duas colunas → rótulo acima, uma coluna, fonte de 16 px e erro com a correção.',
 a:'<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px"><div class="in ph" style="font-size:12px;height:32px">Nome</div><div class="in ph" style="font-size:12px;height:32px">CPF</div><div class="in ph" style="font-size:12px;height:32px">Celular</div><div class="in ph" style="font-size:12px;height:32px;border-color:#dc2626">E-mail</div></div><div style="color:#dc2626;font-size:12px">Erro no formulário</div>',
 d:'<div><div class="lb" style="margin-bottom:6px">CPF</div><div class="in" style="font-size:16px">123.456.789-0</div></div><div><div class="lb" style="margin-bottom:6px">E-mail</div><div class="in" style="font-size:16px;border-color:var(--er)">ana@email</div><div style="font-size:12px;color:var(--er);margin-top:4px">Falta o domínio: ana@email.com</div></div>'},
{id:'I4', mud:'Grade completa, números à esquerda e cabeçalho pesado → números à direita e tabulares, linhas leves.',
 a:'<table style="border-collapse:collapse;font-size:13px;width:100%"><tr>' + ['Data', 'Descrição', 'Valor'].map(function (h) { return '<th style="border:1px solid #2f3736;padding:6px;text-align:left;font-weight:800;background:#d1dcda">' + h + '</th>'; }).join('') + '</tr><tr><td style="border:1px solid #2f3736;padding:6px">12/03</td><td style="border:1px solid #2f3736;padding:6px">Mercado</td><td style="border:1px solid #2f3736;padding:6px">84,9</td></tr><tr><td style="border:1px solid #2f3736;padding:6px">11/03</td><td style="border:1px solid #2f3736;padding:6px">Salário</td><td style="border:1px solid #2f3736;padding:6px">4200</td></tr></table>',
 d:'<table style="border-collapse:collapse;font-size:13px;width:100%"><tr>' + [['Data', 'left'], ['Descrição', 'left'], ['Valor', 'right']].map(function (h) { return '<th style="padding:8px 4px;text-align:' + h[1] + ';font-weight:500;color:var(--t2);border-bottom:1px solid var(--b)">' + h[0] + '</th>'; }).join('') + '</tr><tr><td style="padding:10px 4px;border-bottom:1px solid var(--s2)">12 mar</td><td style="padding:10px 4px;border-bottom:1px solid var(--s2)">Mercado</td><td style="padding:10px 4px;border-bottom:1px solid var(--s2);text-align:right;font-variant-numeric:tabular-nums">− 84,90</td></tr><tr><td style="padding:10px 4px">11 mar</td><td style="padding:10px 4px">Salário</td><td style="padding:10px 4px;text-align:right;font-variant-numeric:tabular-nums">+ 4.200,00</td></tr></table>'},
{id:'I5', mud:'Raio interno igual ao externo (20/20) e padding de 6 px → 16 por fora, 8 de padding, 8 por dentro.',
 a:'<div style="background:#fff;border-radius:20px;padding:6px"><div style="background:#d4f3ee;border-radius:20px;padding:12px"><div class="nm">Caixinha Viagem</div><div class="sm">R$ 3.100</div></div></div>',
 d:'<div style="background:var(--s);border-radius:16px;padding:8px;box-shadow:var(--sh1)"><div style="background:var(--as);border-radius:8px;padding:12px"><div class="nm">Caixinha Viagem</div><div class="sm">R$ 3.100</div></div></div>'},
{id:'I6', mud:'“Atenção!” com OK/Cancelar → título que diz a ação, consequência e o verbo no botão primário.',
 a:'<div style="background:rgb(0 0 0/.2);margin:-16px;padding:16px;flex:1;display:flex;align-items:center"><div style="background:#fff;padding:14px;width:100%"><div style="font-weight:700">Atenção!</div><div style="font-size:13px">Deseja continuar?</div><div class="acts" style="margin-top:8px"><span class="btn">OK</span><span class="btn2">Cancelar</span></div></div></div>',
 d:'<div style="background:rgb(15 38 36/.45);margin:-16px;padding:16px;flex:1;display:flex;align-items:center"><div style="background:var(--s);border-radius:12px;padding:16px;width:100%;box-shadow:var(--sh3)"><div class="nm" style="font-size:16px">Excluir a chave Pix?</div><div class="sm" style="margin:4px 0 12px">Quem tiver o seu CPF não vai conseguir te pagar por ela.</div><div class="acts" style="justify-content:flex-end"><span class="btn3">Cancelar</span><span class="btn" style="background:var(--er)">Excluir chave</span></div></div></div>'},
{id:'I7', mud:'O ativo se diferenciava só por um tom de cor; agora tem cor, peso e indicador.',
 a:'<div style="display:flex;gap:16px;border-bottom:1px solid #d1dcda;font-size:14px;padding-bottom:8px"><span style="color:#2f3736">Extrato</span><span style="color:#3f4947">Futuro</span><span style="color:#2f3736">Pix</span></div>' + _r('Mercado Sol', 'Hoje', '− R$ 84,90'),
 d:'<div style="display:flex;gap:16px;border-bottom:1px solid var(--b);font-size:14px"><span style="color:var(--mt);font-weight:700;border-bottom:2px solid var(--a);padding-bottom:8px;margin-bottom:-1px">Extrato</span><span class="t3" style="padding-bottom:8px">Futuro</span><span class="t3" style="padding-bottom:8px">Pix</span></div>' + _r('Mercado Sol', 'Hoje', '− R$ 84,90')},
{id:'I8', mud:'Desabilitado igual ao normal e sem foco visível → repouso, foco com anel, carregando e desabilitado.',
 a:'<div class="acts"><span class="btn">Confirmar</span><span class="btn">Confirmar</span></div><div class="sm">(o segundo está desabilitado, mas não parece)</div>',
 d:'<div class="acts"><span class="btn">Confirmar</span><span class="btn" style="box-shadow:0 0 0 2px var(--f),0 0 0 4px var(--a)">Confirmar</span></div><div class="acts"><span class="btn" style="gap:8px"><i style="width:14px;height:14px;border:2px solid #fff;border-right-color:transparent;border-radius:50%;display:inline-block"></i>Confirmar</span><span class="btn" style="opacity:.45">Confirmar</span></div><div class="sm">repouso · foco · carregando · desabilitado</div>'},
/* ── J. Escuro ──────────────────────────────────────────────────────── */
{id:'J1', mud:'Preto puro com branco puro (21:1, vibra e cansa) → #091110 com texto a 94 % de luz (16:1).',
 a:'<div style="background:#000;margin:-16px;padding:16px;flex:1;color:#fff;display:flex;flex-direction:column;gap:8px"><div style="font-size:12px">Saldo disponível</div><div style="font:700 28px Inter">R$ 12.480,35</div><div style="font-size:13px">Rendeu R$ 42 este mês</div></div>',
 d:'<div style="background:#091110;margin:-16px;padding:16px;flex:1;color:#e6edec;display:flex;flex-direction:column;gap:8px"><div style="font-size:12px;color:#afbab8">Saldo disponível</div><div style="font:700 28px Inter;letter-spacing:-.02em">R$ 12.480,35</div><div style="font-size:13px;color:#afbab8">Rendeu R$ 42 este mês</div></div>'},
{id:'J2', mud:'A cor da marca saturada vibra no escuro → tom 400 da mesma matiz, mais claro e menos saturado.',
 a:'<div style="background:#091110;margin:-16px;padding:16px;flex:1;display:flex;flex-direction:column;gap:12px;color:#e6edec"><div class="nm">Pix</div><span style="height:40px;border-radius:8px;background:#00ffc3;color:#000;font-weight:700;display:flex;align-items:center;justify-content:center">Enviar Pix</span><span style="color:#00ffc3;font-weight:600">Ver limites</span></div>',
 d:'<div style="background:#091110;margin:-16px;padding:16px;flex:1;display:flex;flex-direction:column;gap:12px;color:#e6edec"><div class="nm">Pix</div><span style="height:40px;border-radius:8px;background:#5db5ab;color:#1b2524;font-weight:700;display:flex;align-items:center;justify-content:center">Enviar Pix</span><span style="color:#89d1c8;font-weight:600">Ver limites</span></div>'},
{id:'J3', mud:'Três superfícies da mesma cor → cada nível um tom mais claro (fundo, card e menu).',
 a:'<div style="background:#111;margin:-16px;padding:16px;flex:1;display:flex;flex-direction:column;gap:10px;color:#eee"><div style="background:#111;border-radius:12px;padding:14px;position:relative"><div class="nm">Cartão</div><div style="font-size:12px;color:#999">Final 4417</div><div style="position:absolute;right:10px;top:10px;background:#111;border-radius:8px;padding:6px 10px;font-size:12px">Bloquear</div></div></div>',
 d:'<div style="background:#091110;margin:-16px;padding:16px;flex:1;display:flex;flex-direction:column;gap:10px;color:#e6edec"><div style="background:#131b1a;border-radius:12px;padding:14px;position:relative;box-shadow:0 0 0 1px rgb(255 255 255/.06)"><div class="nm">Cartão</div><div style="font-size:12px;color:#afbab8">Final 4417</div><div style="position:absolute;right:10px;top:10px;background:#1c2625;border-radius:8px;padding:6px 10px;font-size:12px;box-shadow:0 0 0 1px rgb(255 255 255/.08)">Bloquear</div></div></div>'},
{id:'J4', mud:'Os cinzas do tema claro usados no escuro dão 3,9:1 e 2,8:1 → texto-2 do tema escuro (9,6:1).',
 a:'<div style="background:#091110;margin:-16px;padding:16px;flex:1;display:flex;flex-direction:column;gap:8px;color:#e6edec"><div class="nm">Fatura de março</div><div style="font-size:13px;color:#697271">Fecha em 5 de abril · R$ 1.240,00</div><div style="font-size:13px;color:#545d5c">Pagamento mínimo R$ 186,00</div></div>',
 d:'<div style="background:#091110;margin:-16px;padding:16px;flex:1;display:flex;flex-direction:column;gap:8px;color:#e6edec"><div class="nm">Fatura de março</div><div style="font-size:13px;color:#afbab8">Fecha em 5 de abril · R$ 1.240,00</div><div style="font-size:13px;color:#afbab8">Pagamento mínimo R$ 186,00</div></div>'}
];
if (typeof module !== 'undefined') module.exports = { BANCO: BANCO, BANCO_CSS: BANCO_CSS };
