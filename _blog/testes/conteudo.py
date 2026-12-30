"""Guarda de conteúdo e de CSS das páginas de atração. Uso: python3 _blog/testes/conteudo.py
Regras do Andrew: só home equity e construção; sem carta de consórcio, banco ou parceiro, taxa, piso,
promessa de aprovação, "empréstimo" ou fala sobre perder o imóvel. O rodapé legal fica fora da leitura."""
import html, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
REFERENCIA = 'conteudo/home-equity-vale-a-pena/index.html'  # artigo antigo e íntegro: padrão de CSS
INICIO = '2026-12-30'  # posts deste lote em diante
PROIBIDO = {
    'consórcio/carta': r'cons[óo]rcio|contemplad',
    'empréstimo': r'empr[ée]stimo',
    'perder o imóvel': r'leil[ãa]o|perder (o|a|seu|sua|meu|minha)\b[^.]{0,20}(im[óo]vel|casa|terreno)|execu[çc][ãa]o da garantia|tomar o im[óo]vel|assumir o im[óo]vel|propriedade passa ao credor',
    'banco ou parceiro': r'makas[íi]|cashme|galleria|velox|creditas|bari\b|ita[úu]\b|bradesco|santander|caixa econ|banco do brasil|\binter\b|daycoval|audax|hs cons',
    'taxa': r'\d+(,\d+)?\s*%|\ba\.\s?[ma]\.|\bCDI\b|IPCA\s*\+',
    'piso ou limite': r'(a partir de|m[íi]nimo de|at[ée]|acima de) R\$',
    'promessa de aprovação': r'aprova[çc][ãa]o (garantida|certa|r[áa]pida|imediata)|cr[ée]dito (garantido|aprovado)\b(?! por)|garantimos',
    'Shield': r'shield',
}
# Nome oficial do relatório do Banco Central e caminho de uma página que já está no ar.
EXCECOES = ['Empréstimos e financiamentos (SCR)', 'Posso perder o imóvel?', 'execução da garantia']  # FAQ da home aprovado em 29/12
# Percentual do Banco Central, só na página que o explica e só nestes trechos exatos. Todos são obrigatórios, com as fontes;
# qualquer outro percentual, em qualquer campo da página, cai na regra da taxa. Mudou o texto aprovado, muda aqui.
OFICIAIS = {'conteudo/previsao-selic-2027-focus/index.html': {
    'fontes': ['https://www.bcb.gov.br/publicacoes/focus/24122026', 'https://www.bcb.gov.br/controleinflacao/historicotaxasjuros',
               'https://www.bcb.gov.br/publicacoes/focus/26122025', 'https://www.bcb.gov.br/detalhenoticia/21173/nota',
               'https://dadosabertos.bcb.gov.br/dataset/expectativas-mercado/resource/27f17add-29cd-446d-8c1a-7194b53dc790'],
    'trechos': [
        'A previsão da Selic para 2027 é de 12,75% ao ano no fim do ano, segundo a mediana do Relatório Focus publicado pelo Banco Central em 28 de dezembro de 2026. '
        'Hoje a taxa básica está em 13,75% ao ano. É expectativa de mercado, não promessa, e nenhum dos dois números é a taxa de um contrato de crédito.',
        'Reunião Mediana do Focus 26 e 27 jan 13,75% 16 e 17 mar 13,75% 27 e 28 abr 13,75% 15 e 16 jun 13,75% 3 e 4 ago 13,50% 21 e 22 set 13,25% 26 e 27 out 13,00% 7 e 8 dez 12,75% '
        'Fonte: Banco Central do Brasil, Sistema Expectativas de Mercado, estatísticas de 24 de dezembro de 2026. Percentuais ao ano.',
        'entre as 149 respostas para o fim de 2027, a menor era de 11,00% e a maior, de 15,00% ao ano, acima da taxa atual.',
        'Não são taxa, proposta nem condição da Souvrin ou de qualquer instituição.',
        'No Focus publicado em 29 de dezembro de 2025, a mediana para a Selic no fim de 2026 era de 12,25% ao ano, com a taxa básica em 15,00%. O ano termina com ela em 13,75%.',
        'leia também Selic a 13,75%: o que muda para quem tem imóvel quitado.',
        '12,75% ao ano, pela mediana do Relatório Focus publicado pelo Banco Central em 28 de dezembro de 2026. É uma projeção de mercado, recalculada toda semana.',
        'Não. São a taxa básica de juros e projeções de mercado divulgadas pelo Banco Central. A Souvrin não promete aprovação, taxa ou condição: cada operação tem custo próprio',
    ]}}
falhas = []


def visivel(h, com_form=False):
    meta = ' '.join(re.findall(r'<title>(.*?)</title>|<meta (?:name="description"|property="og:[a-z]+") content="(.*?)"', h) and
                    [a or b for a, b in re.findall(r'<title>(.*?)</title>|<meta (?:name="description"|property="og:[a-z]+") content="(.*?)"', h)])
    ld = ' '.join(re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S))
    main = re.search(r'<main.*?</main>', h, re.S).group(0)
    alts = ' '.join(re.findall(r'alt="(.*?)"', main))
    main = re.sub(r'<script.*?</script>|<form.*?</form>|<svg.*?</svg>', ' ', main, flags=re.S)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', main) + ' ' + alts + ' ' + meta + ' ' + ld)
    t = re.sub(r'https?://\S+', ' ', t).replace('\xa0', ' ')
    for e in EXCECOES:
        t = t.replace(e, '')
    return re.sub(r'\s+', ' ', t)


def sem_oficiais(f, h, texto):
    texto = re.sub(r' ([.,])', r'\1', texto)  # a troca de tag por espaço separa a pontuação que vem depois de um link
    falhas.extend(f'{f}: falta a fonte {u}' for u in OFICIAIS[f]['fontes'] if f'href="{u}"' not in h)
    for t in OFICIAIS[f]['trechos']:
        if t not in texto:
            falhas.append(f'{f}: falta o trecho aprovado "{t}"')
        texto = texto.replace(t, ' ')
    return texto


novos = [p for p in sorted((ROOT / '_blog/posts').glob('*.md')) if p.name[:10] >= INICIO]
paginas = ['index.html', 'construcao/index.html'] + [f'conteudo/{p.stem[11:]}/index.html' for p in novos]
folha = lambda h: re.search(r'assets/site\.css\?v=\w+', h).group(0)
estilo = lambda h: re.findall(r'<style>(.*?)</style>', h, re.S)[-1]
fontes = lambda h: sorted(re.findall(r'assets/fonts/\w+\.woff2', h))
ref = (ROOT / REFERENCIA).read_text()
for f in paginas:
    h = (ROOT / f).read_text()
    texto = visivel(h) + ' ' + f
    if f in OFICIAIS:
        texto = sem_oficiais(f, h, texto)
    for regra, rx in PROIBIDO.items():
        for m in re.finditer(rx, texto, re.I):
            falhas.append(f'{f}: {regra}: "...{texto[max(0, m.start() - 40):m.end() + 40]}..."')
    for nome, g in (('folha de estilo', folha), ('CSS interno', estilo), ('fontes', fontes)):
        if g(h) != g(ref):
            falhas.append(f'{f}: {nome} diferente da referência íntegra')
    if re.search(r'\{\{\w+\}\}', h):
        falhas.append(f'{f}: marcador do molde sem preencher')
# todo caminho de construção abre o formulário já em construção
obra = ['construcao/index.html'] + [f'conteudo/{p.stem[11:]}/index.html' for p in novos if re.search(r'^categoria: construcao$', p.read_text(), re.M)]
for f in obra:
    for a in re.findall(r'href="([^"]*#atendimento)"', (ROOT / f).read_text()):
        if '?objetivo=construcao#' not in a:
            falhas.append(f'{f}: CTA sem o objetivo construção: {a}')
print('\n'.join(falhas) if falhas else f'conteúdo e CSS: ok ({len(paginas)} páginas: {", ".join(paginas)})')
sys.exit(bool(falhas))
