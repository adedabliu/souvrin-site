"""Guarda de conteúdo e de CSS das páginas de atração. Uso: python3 _blog/testes/conteudo.py
Regras do Andrew: só home equity e construção; sem carta de consórcio, banco ou parceiro, taxa, piso,
promessa de aprovação, "empréstimo" ou fala sobre perder o imóvel. O rodapé legal fica fora da leitura."""
import hashlib, html, pathlib, re, sys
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
# Única exceção à regra da taxa: a página que explica a projeção do Banco Central. Os percentuais dela só passam se título,
# descrições, texto, links, imagens e dados estruturados forem exatamente os conferidos; o código é o SHA-256 disso tudo.
# Mudou uma vírgula, a regra volta a valer na página inteira. Só troque o código depois de nova revisão e aprovação.
CONFERIDO = {'conteudo/previsao-selic-2027-focus/index.html': 'e0fc93fe223eb063c1d8e3e2c5572e04d09452f5ca112e30af15a6aed5aec3d2'}
PARTES = re.compile(r'<title>.*?</title>|<meta (?:name="(?:description|twitter:\w+)"|property="og:\w+")[^>]*>|<script type="application/ld\+json">.*?</script>'
                    r'|<main.*?(?=<span class="mi">Continue lendo</span>)', re.S)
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


def fora_do_conferido(f, h):
    """Onde percentual segue proibido: só os cards, se o conteúdo for o conferido; a página inteira, se não for."""
    codigo = hashlib.sha256('\n'.join(PARTES.findall(h)).encode()).hexdigest()
    if codigo != CONFERIDO[f]:
        falhas.append(f'{f}: conteúdo diferente do conferido (código atual: {codigo})')
        return visivel(h)
    return visivel(PARTES.sub(lambda m: '<main>' if m[0].startswith('<main') else '', h))


novos = [p for p in sorted((ROOT / '_blog/posts').glob('*.md')) if p.name[:10] >= INICIO]
paginas = ['index.html', 'construcao/index.html'] + [f'conteudo/{p.stem[11:]}/index.html' for p in novos]
folha = lambda h: re.search(r'assets/site\.css\?v=\w+', h).group(0)
estilo = lambda h: re.findall(r'<style>(.*?)</style>', h, re.S)[-1]
fontes = lambda h: sorted(re.findall(r'assets/fonts/\w+\.woff2', h))
ref = (ROOT / REFERENCIA).read_text()
for f in paginas:
    h = (ROOT / f).read_text()
    texto = visivel(h) + ' ' + f
    for regra, rx in PROIBIDO.items():
        t = fora_do_conferido(f, h) if regra == 'taxa' and f in CONFERIDO else texto
        for m in re.finditer(rx, t, re.I):
            falhas.append(f'{f}: {regra}: "...{t[max(0, m.start() - 40):m.end() + 40]}..."')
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
