# -*- coding: utf-8 -*-
# Gabarito · exemplo mínimo. Gera um produto de mentira ("Balcão", pedidos de uma padaria) com a spec completa, as
# pranchas do flow e o manifesto do Hub. Serve de modelo do formato e de teste dos gates:
#
#   python3 examples/mini/gerar.py /tmp/balcao
#   python3 scripts/spec_check.py  /tmp/balcao/spec --root /tmp/balcao/app/project
#   python3 scripts/ready_check.py /tmp/balcao/spec
#   python3 scripts/flow_replay.py /tmp/balcao/spec --root /tmp/balcao/app/project --out /tmp/balcao/verify/flows --provas /tmp/balcao/state/provas.json
#   python3 scripts/hub.py --manifest /tmp/balcao/state/manifest.json --spec /tmp/balcao/spec --provas /tmp/balcao/state/provas.json --out /tmp/balcao/hub/index.html
import json, os, sys

dest = sys.argv[1] if len(sys.argv) > 1 else "balcao"


def w(path, data):
    p = os.path.join(dest, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=1))


def estados(**vale):
    """Catálogo inteiro marcado: o que não vier em `vale` fica 'não vale' com um motivo padrão do exemplo."""
    chaves = ["vazio-primeira-vez", "vazio-filtro", "um-item", "muitos", "texto-longo", "campos-faltando", "carregando",
              "atualizando", "nao-carregou", "offline", "falha-parcial", "lento", "mudou-enquanto-via", "feito-por-outro",
              "expirado", "em-andamento", "concluido-desfazer", "pausado-vs-falhou", "papel-permissao",
              "primeira-vez-vs-recorrente"]
    return {k: ("vale: " + vale[k.replace("-", "_")]) if k.replace("-", "_") in vale else "não vale: a tela não tem esse caso no v1"
            for k in chaves}


w("spec/produto.json", {"nome": "Balcão", "slug": "balcao", "release": "v1", "idioma_base": "pt",
                        "superficies": [{"id": "app", "nome": "App do balcão", "artifact": "https://claude.ai/artifact/EXEMPLOappBalcao0000001"}],
                        "papeis": [{"id": "atendente", "nome": "Atendente"}]})

w("spec/telas.json", [
    {"id": "1.1", "nome": "Pedidos de hoje", "superficie": "app", "arquivo": "A-011-Pedidos", "estados": estados(
        vazio_primeira_vez="\"Nenhum pedido ainda. Compartilhe o link da loja\" + Copiar link",
        vazio_filtro="\"Nenhum pedido com 'croissant'\" + Limpar filtro", muitos="60 pedidos, cabeçalho fixo, lista virtualizada",
        texto_longo="nome do cliente em 1 linha com reticências", carregando="skeleton no layout final, amostra de 6 pedidos",
        atualizando="lista fica, aviso pequeno \"Atualizando\"", nao_carregou="\"Não foi possível carregar os pedidos\" + Tentar de novo",
        offline="mantém os últimos dados e mostra \"Sem conexão desde 10:31\"", feito_por_outro="\"Ana já marcou como pronto às 9:12\"")},
    {"id": "1.2", "nome": "Pedido", "superficie": "app", "arquivo": "A-012-Pedido", "estados": estados(
        campos_faltando="pedido sem telefone e sem observação", carregando="skeleton no layout final, amostra de 1 pedido com 4 itens",
        nao_carregou="\"Não foi possível abrir o pedido\" + Tentar de novo", mudou_enquanto_via="\"Este pedido mudou. Ver de novo\"")},
    {"id": "1.3", "nome": "Comprovante", "superficie": "app", "arquivo": "A-013-Comprovante", "estados": estados(
        em_andamento="barra de progresso com Cancelar", concluido_desfazer="\"Comprovante salvo\" + Abrir",
        pausado_vs_falhou="\"Não foi possível baixar o comprovante\" + Tentar de novo", offline="\"Sem conexão. O download recomeça sozinho\"")},
])

w("spec/features.json", [
    {"id": "F-01", "nome": "Ver os pedidos do dia", "prioridade": "must", "papel": "atendente", "origem": "ideia inicial, 02/12",
     "historias": ["Como atendente, quero ver os pedidos de hoje em ordem de retirada, para saber o que preparar primeiro."],
     "aceite": [{"id": "AC-01", "dado": "que há 14 pedidos hoje", "quando": "abro o app", "entao": "vejo os 14 em ordem de horário de retirada"}],
     "flows": ["FL-01"], "telas": ["1.1", "1.2"]},
    {"id": "F-02", "nome": "Baixar o comprovante em PDF", "prioridade": "must", "papel": "atendente", "origem": "ideia inicial, 02/12",
     "historias": ["Como atendente, quero baixar o comprovante de um pedido, para mandar ao cliente."],
     "aceite": [{"id": "AC-02", "dado": "um pedido pago", "quando": "toco em Baixar comprovante", "entao": "o PDF é salvo e posso abrir"},
                {"id": "AC-03", "dado": "que a conexão cai no meio", "quando": "o download falha", "entao": "vejo o erro com Tentar de novo e nada fica pela metade"}],
     "flows": ["FL-01"], "telas": ["1.2", "1.3"]},
])

na = lambda motivo: {"na": motivo}


def ficha(**k):
    base = {"acao": "", "dados": "", "estados": "", "limites": na("passo de leitura, sem limite próprio"),
            "arquivos": na("não mexe com arquivo"), "erros": "", "concorrencia": na("leitura"),
            "performance": "", "acessibilidade": "", "evento": "", "privacidade": na("sem dado sensível novo"), "aceite": []}
    base.update(k)
    return base


w("spec/flows/FL-01.json", {"id": "FL-01", "nome": "Abrir um pedido e baixar o comprovante", "papel": "atendente",
    "gatilho": "abre o app no começo do turno", "resultado": "comprovante em PDF salvo no aparelho", "inicio": "P1", "passos": [
    {"id": "P1", "linha": "principal", "tela": "1.1", "estado": "padrão", "titulo": "Pedidos de hoje", "arquivo": "FL01-P1", "proximos": ["P2"],
     "ficha": ficha(acao="Toca num pedido → abre o detalhe.", dados="GET /pedidos?dia=hoje; cache de 30 s; revalida ao voltar para a tela.",
                    estados="Carregando com skeleton (amostra de 6 pedidos); vazio, erro e offline como na tela 1.1.",
                    erros="Falha de rede: mantém a lista anterior e mostra o aviso com Tentar de novo.",
                    performance={"padrao": "listas-longas", "difere": "até 60 pedidos por dia: virtualizar acima de 40"},
                    acessibilidade="Cada linha é um botão com nome \"Pedido de <cliente>, retirada às <hora>\".",
                    evento="pedidos_vistos {quantidade}", aceite=["AC-01"])},
    {"id": "P2", "linha": "principal", "tela": "1.2", "estado": "padrão", "titulo": "Pedido", "arquivo": "FL01-P2", "proximos": ["P3"],
     "ficha": ficha(acao="Toca em Baixar comprovante → começa o download.", dados="GET /pedidos/:id; usa o item da lista enquanto carrega.",
                    estados="Carregando com skeleton (amostra de 1 pedido com 4 itens); pedido sem telefone esconde a linha.",
                    erros="404: \"Este pedido não existe mais\" + Voltar. Sessão expirada segue o padrão sessao-e-permissao.",
                    concorrencia="Se o pedido mudou enquanto via, mostra \"Este pedido mudou. Ver de novo\".",
                    performance="Abre em até 300 ms com o dado da lista; o resto entra sem pular.",
                    acessibilidade="Foco vai para o título ao abrir; Voltar devolve o foco à linha de origem.",
                    evento="pedido_aberto {pedido_id}", aceite=["AC-01"])},
    {"id": "P3", "linha": "principal", "tela": "1.3", "estado": "em andamento", "titulo": "Baixando", "arquivo": "FL01-P3", "proximos": ["P4", "R1"],
     "ficha": ficha(acao="Espera → o comprovante termina de baixar. Cancelar volta ao pedido.", dados="GET /pedidos/:id/comprovante.pdf (stream).",
                    estados="Em andamento com barra de progresso; lento depois de 2 s mostra \"Ainda baixando\".",
                    limites="PDF de até 2 MB; tempo máximo de 30 s; 3 tentativas automáticas.",
                    arquivos={"padrao": "arquivos", "difere": "nome do arquivo: comprovante-<nº do pedido>.pdf; salva em Downloads"},
                    erros="Falha no meio apaga o arquivo parcial e vai para R1.",
                    concorrencia="Segundo toque em Baixar enquanto baixa não inicia outro download.",
                    performance="Download em segundo plano; a tela continua respondendo.",
                    acessibilidade="Progresso anunciado a cada 25%; Cancelar alcançável pelo teclado.",
                    evento="comprovante_download_iniciado {pedido_id}", privacidade="O PDF tem nome e telefone do cliente: não vai para log nem analytics.",
                    aceite=["AC-02"])},
    {"id": "P4", "linha": "principal", "tela": "1.3", "estado": "concluído", "titulo": "Comprovante salvo", "arquivo": "FL01-P4", "terminal": True, "proximos": [],
     "ficha": ficha(acao="Toca em Abrir → o sistema abre o PDF.", dados="Nenhuma chamada nova.", estados="Concluído com Abrir e Compartilhar.",
                    arquivos={"padrao": "arquivos"}, erros="Sem app para abrir PDF: oferece Compartilhar.",
                    performance="Nada a carregar.", acessibilidade="Anuncia \"Comprovante salvo\"; foco no botão Abrir.",
                    evento="comprovante_download_concluido {pedido_id, bytes, ms}", aceite=["AC-02"])},
    {"id": "R1", "linha": "ramo", "tela": "1.3", "estado": "falhou", "titulo": "Download falhou", "arquivo": "FL01-R1", "proximos": ["P3", "P2"],
     "ficha": ficha(acao="Toca em Tentar de novo → recomeça o download. Voltar retorna ao pedido.", dados="Nenhuma chamada até tocar.",
                    estados="Falhou: \"Não foi possível baixar o comprovante\"; offline: \"Sem conexão. O download recomeça sozinho\".",
                    limites="Depois de 3 falhas seguidas, mostra \"Tente mais tarde\" e para de tentar sozinho.",
                    arquivos={"padrao": "arquivos"}, erros="Mensagem diz o que falhou e o que fazer; nunca \"Pausado\".",
                    performance="Nada a carregar.", acessibilidade="O erro é anunciado como alerta; foco em Tentar de novo.",
                    evento="comprovante_download_falhou {pedido_id, motivo, tentativa}", aceite=["AC-03"])},
]})

w("spec/perguntas.json", [{"id": "Q-01", "texto": "O comprovante leva o logo da padaria?", "status": "resolvida", "resposta": "Sim, no topo."}])

PRANCHA = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>%(titulo)s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
body{margin:0;font:16px/1.5 system-ui,sans-serif;color:#17181A;background:#F6F6F4}
.tela{width:390px;height:844px;padding:24px;box-sizing:border-box;display:flex;flex-direction:column;gap:16px}
h1{font-size:28px;line-height:1.1;margin:0}
.btn{display:flex;align-items:center;justify-content:center;height:48px;padding:0 16px;border-radius:12px;background:#17181A;color:#FFFFFF;text-decoration:none}
.sec{background:#FFFFFF;color:#17181A;box-shadow:0 0 0 1px rgba(0,0,0,.08)}
</style>
</helmet>
<div class="tela">
<h1>%(titulo)s</h1>
<p>%(texto)s</p>
%(links)s
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":390,"height":844}}'>
class Component extends DCLogic {
  renderVals() { return {}; }
}
</script>
</body>
</html>
"""


def prancha(arq, titulo, texto, links):
    html = "\n".join('<a class="btn%s" href="%s.dc.html">%s</a>' % (" sec" if i else "", alvo, rot) for i, (alvo, rot) in enumerate(links))
    w("app/project/%s.dc.html" % arq, PRANCHA % {"titulo": titulo, "texto": texto, "links": html})


prancha("FL01-P1", "Pedidos de hoje", "14 pedidos, o próximo às 10:30.", [("FL01-P2", "Abrir pedido de Maria Fernanda")])
prancha("FL01-P2", "Pedido de Maria Fernanda", "4 itens · retirada às 10:30 · pago.", [("FL01-P3", "Baixar comprovante")])
prancha("FL01-P3", "Baixando o comprovante", "62% de 1,4 MB.", [("FL01-P4", "Concluir (simula o fim)"), ("FL01-R1", "Simular falha")])
prancha("FL01-P4", "Comprovante salvo", "comprovante-1042.pdf em Downloads.", [])
prancha("FL01-R1", "Não foi possível baixar o comprovante", "Confira a conexão e tente de novo.", [("FL01-P3", "Tentar de novo"), ("FL01-P2", "Voltar ao pedido")])
for arq, t in (("A-011-Pedidos", "Pedidos de hoje"), ("A-012-Pedido", "Pedido"), ("A-013-Comprovante", "Comprovante")):
    prancha(arq, t, "Tela do inventário.", [])
w("app/project/canvas.json", {"v": 3, "title": "Balcão · App", "pages": [{"id": "telas", "name": "Telas"}, {"id": "fl01", "name": "Flow FL-01"}],
                              "boards": dict([("%s.dc.html" % a, {"page": "telas"}) for a in ("A-011-Pedidos", "A-012-Pedido", "A-013-Comprovante")] +
                                             [("FL01-%s.dc.html" % p, {"page": "fl01"}) for p in ("P1", "P2", "P3", "P4", "R1")])})

w("state/manifest.json", {"produto": "Balcão", "rodada": {"id": "R1", "data": "2026-12-02"}, "itens": [
    {"assunto": "App", "titulo": "App do balcão", "url": "https://claude.ai/artifact/EXEMPLOappBalcao0000001", "oque": "Todas as telas e o flow do comprovante, passo a passo", "estado": "vivo", "atualizado": "2026-12-02", "superficie": "app", "tipo": "canvas"},
    {"assunto": "Documentos", "titulo": "Documentação de produto", "url": "https://claude.ai/artifact/EXEMPLOdocBalcao0000002", "oque": "Visão, PRD, flows, histórias, arquitetura e cronograma", "estado": "vivo", "atualizado": "2026-12-02", "tipo": "doc"},
    {"assunto": "Apresentar", "titulo": "Edição · 02/12 · conversa com o sócio", "url": "https://claude.ai/artifact/EXEMPLOedicaoBalcao00003", "oque": "Cópia congelada do pitch enviada ao sócio", "estado": "edicao", "atualizado": "2026-12-02", "tipo": "deck"}],
    "rodadas": [{"id": "R1", "data": "2026-12-02", "titulo": "Primeira entrega", "entrou": ["F-01 Ver os pedidos do dia", "F-02 Baixar o comprovante em PDF"], "mudou": [], "saiu": []}]})
w("state/artifacts.json", {"artifacts": [
    {"title": "Balcão · App", "url": "https://claude.ai/artifact/EXEMPLOappBalcao0000001"},
    {"title": "Balcão · Documentação de produto", "url": "https://claude.ai/artifact/EXEMPLOdocBalcao0000002"},
    {"title": "Balcão · Edição · 02/12", "url": "https://claude.ai/artifact/EXEMPLOedicaoBalcao00003"}]})
w("build/escala.json", {"fonte": [16, 28], "raio": [12], "sombras_max": 2, "grade": 4, "cores": ["#17181A", "#F6F6F4", "#FFFFFF"]})
print("exemplo gerado em", dest)
