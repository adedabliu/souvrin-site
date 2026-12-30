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
# Percentual do Banco Central, só na página que o explica. Passa o número exato, nenhum outro, e a página é obrigada a
# trazer as fontes, a data e a ressalva. Frase com percentual não pode citar a Souvrin nem soar como oferta.
OFICIAIS = {'conteudo/previsao-selic-2027-focus/index.html': {
    'numeros': ['15,00%', '13,75%', '13,50%', '13,25%', '13,00%', '12,75%', '12,25%', '11,00%'],
    'fontes': ['https://www.bcb.gov.br/publicacoes/focus/24122026', 'https://www.bcb.gov.br/controleinflacao/historicotaxasjuros'],
    'textos': ['mediana do Relatório Focus publicado pelo Banco Central em 28 de dezembro de 2026',
               'É expectativa de mercado, não promessa', 'Não são taxa, proposta nem condição da Souvrin']}}
OFERTA = r'souvrin|ofert|oferec|proposta|a partir de|garant|noss[ao]|sua (taxa|parcela)'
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
    regra = OFICIAIS[f]
    falhas.extend(f'{f}: falta a fonte {u}' for u in regra['fontes'] if f'href="{u}"' not in h)
    falhas.extend(f'{f}: falta "{t}"' for t in regra['textos'] if t not in texto)
    for bloco in re.split(r'</?(?:p|li|h\d|t[dh]|div|span)\b[^>]*>', re.search(r'<main.*?</main>', h, re.S).group(0)):
        for frase in re.split(r'(?<=[.!?])\s', html.unescape(re.sub(r'<[^>]+>', '', bloco))):
            if '%' in frase and re.search(OFERTA, frase, re.I):
                falhas.append(f'{f}: percentual em frase que cita a Souvrin ou soa como oferta: "{frase.strip()}"')
    return re.sub(r'(?<![\d,.])(' + '|'.join(regra['numeros']) + ')', '', texto)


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
