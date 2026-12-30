"""Guarda da copy da home aprovada pelo Andrew em 29/12/2026. Uso: python3 _blog/testes/copy_home.py
Regera a home e a página de cartas em memória e compara com o publicado: quem editar só o HTML gerado
(foi assim que a frase retirada no PR #51 voltou no build seguinte) quebra aqui."""
import html, pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
falhas = []
GERADAS = ['index.html', 'carta-contemplada/index.html']
antes = {f: (ROOT / f).read_text() for f in GERADAS}
sys.path.insert(0, str(ROOT / '_blog'))
sys.dont_write_bytecode = True
import build
fixas = {f: f.read_text() for f in [ROOT / '404.html', *ROOT.glob('*/index.html')]}
try:
    build.paginas()
    for f in GERADAS:
        if (ROOT / f).read_text() != antes[f]:
            falhas.append(f'{f}: o HTML publicado não sai da fonte em _blog/paginas/; edite a fonte e rode o build')
finally:
    for f, t in antes.items():
        (ROOT / f).write_text(t)
    for f, t in fixas.items():
        f.write_text(t)

limpa = lambda h: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<!--.*?-->|<svg.*?</svg>', ' ', h, flags=re.S))).replace('\xa0', ' ')).replace(' .', '.')
home = antes['index.html']
corpo = limpa(re.search(r'<main.*?</main>', home, re.S).group(0))
RETIRADAS = r'a conta não fecha|a gente não avança|simples assim|sua renda e sua reserva|um especialista entra em contato|perder o meu imóvel'
JARGAO = r'com dono e data|\besteira\b|originaç|entregáve'
fonte = (ROOT / '_blog/paginas/index.html').read_text()
for nome, texto, rx in (('home', corpo, RETIRADAS + '|' + JARGAO + r'|contemplad|consórcio'), ('fonte da home', fonte, RETIRADAS)):
    for m in re.finditer(rx, texto, re.I):
        falhas.append(f'{nome}: texto proibido: "...{texto[max(0, m.start() - 40):m.end() + 40]}..."')
RODAPE = 'atua na consultoria e intermediação de operações concedidas por instituições financeiras'
for f in GERADAS:  # rodapé legal e, na página de cartas, também o corpo
    rodape = limpa(re.search(r'<footer.*?</footer>', antes[f], re.S).group(0))
    if RODAPE not in rodape:
        falhas.append(f'{f}: rodapé legal sem o texto aprovado')
    texto = rodape if f == 'index.html' else limpa(re.search(r'<body.*?</footer>', antes[f], re.S).group(0))
    for m in re.finditer(JARGAO, texto, re.I):
        falhas.append(f'{f}: jargão: "...{texto[max(0, m.start() - 40):m.end() + 40]}..."')
# textos que o Duet reprovou no head 15b47e3 por não estarem no lote aprovado
FORA_DO_LOTE = r'dentro do banco|na consultoria e na intermediação|terreno ou da obra|agendar conversa reservada'
for f in GERADAS:
    for m in re.finditer(FORA_DO_LOTE, antes[f], re.I):
        falhas.append(f'{f}: texto fora do lote aprovado: "{m.group(0)}"')
APROVADAS = [
    'transforma o patrimônio que você já tem em dinheiro para resolver, sem vender a casa e sem mudar a rotina.',
    'Você sai da primeira conversa sabendo se cabe no seu caixa',
    'Antes de falar em valor máximo, a gente mostra qual parcela cabe no seu mês sem apertar a casa nem a empresa. Se não couber com folga, a gente diz isso na conversa.',
    'Você conta o que precisa resolver', 'Você compara o custo inteiro', 'Você sabe em que pé está',
    'Para resolver sem vender o que você construiu.',
    'Para trocar dívida cara e prazo curto por uma parcela que cabe no mês, continuando no imóvel e sabendo o custo inteiro antes de assinar.',
    'Construir o próximo imóvel', 'Terreno e obra na mesma estrutura, com o recurso acompanhando a construção.', 'Começar por aqui →',
    'Construir a casa da família, no seu ritmo', 'Construir para vender, com a obra avançando por etapas', 'Apoio à produção para quem incorpora',
    'Preciso me mudar ou deixar de usar o imóvel?',
    'Você não precisa juntar tudo de uma vez. A gente pede por etapa e diz exatamente o que falta para a próxima.',
    'A gente combina um horário reservado com você',
    'Você levou anos para construir. Não precisa vender para seguir em frente.',
    'Entre vender e pagar caro, existe um terceiro caminho.', 'O que é seu continua sob o seu comando.']
falhas += [f'home: falta o texto aprovado: "{t}"' for t in APROVADAS if t not in corpo]
falhas += [f'home: âncora #{i} sumiu' for i in ('para-quem', 'como-funciona', 'solucoes', 'origem', 'atendimento', 'duvidas', 'guias', 'simulador') if f'id="{i}"' not in home]
for f in GERADAS:
    pasta = (ROOT / f).parent
    for link in set(re.findall(r'href="([^"]+)"', antes[f])):
        alvo = re.split(r'[?#]', link)[0]
        if not alvo or re.match(r'\w+:', alvo):
            continue
        destino = (ROOT / alvo.lstrip('/')) if alvo.startswith('/') else (pasta / alvo)
        if not (destino / 'index.html' if destino.is_dir() else destino).exists():
            falhas.append(f'{f}: link quebrado: {link}')
print('\n'.join(falhas) if falhas else 'copy da home: ok')
sys.exit(bool(falhas))
