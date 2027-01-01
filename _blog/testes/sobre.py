"""Guarda da página /sobre/ e dos dados da empresa. Uso: python3 _blog/testes/sobre.py
O texto público é o de _blog/textos/sobre.md, palavra por palavra. Mudou uma palavra? Precisa de nova aprovação do Andrew."""
import html, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
falhas = []
ok = lambda c, m: c or falhas.append(m)
junta = lambda t: re.sub(r'\s+', ' ', t).strip()
limpa = lambda h: junta(html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'</(p|h\d|li|summary|details|nav)>', ' ', h))))
aprovado, faq = (ROOT / '_blog/textos/sobre.md').read_text().split('\n## FAQ\n')
md = lambda t: junta(re.sub(r'^(#+|-) ', '', re.sub(r'\*\*|\[Botão: (.+)\]', lambda m: m.group(1) or '', t), flags=re.M))
pergs = re.findall(r'^### (.+)\n(.+)$', faq, re.M)
corpo, conversa = aprovado.split('### Conversa reservada')

pag, home = (ROOT / 'sobre/index.html').read_text(), (ROOT / 'index.html').read_text()
main = re.search(r'<main.*?</main>', pag, re.S).group(0)
esperado = ' '.join(['Início / Quem somos', md(corpo), 'Perguntas frequentes', md(faq), 'Conversa reservada', md(conversa)])
ok(limpa(main) == esperado, 'sobre: o texto da página difere do texto aprovado')
ok(len(pergs) == 9, f'sobre: {len(pergs)} perguntas no texto aprovado, esperadas 9')

grafo = lambda h: {(n['@type'] if isinstance(n['@type'], str) else n['@type'][-1]): n for n in json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1))['@graph']}
gs, gh = grafo(pag), grafo(home)
ok([(q['name'], q['acceptedAnswer']['text']) for q in gs['FAQPage']['mainEntity']] == pergs, 'sobre: FAQPage diferente das perguntas visíveis')
for nome, g in (('sobre', gs), ('home', gh)):
    o = g['Organization']
    ok((o['@id'], o['@type'], o['name'], o['taxID']) == ('https://www.souvrin.com.br/#organization', 'Organization', 'Souvrin', '44.313.474/0001-69'), f'{nome}: Organization fora do lote')
    ok(g['WebPage']['publisher']['@id'] == o['@id'], f'{nome}: publisher aponta para outra organização')
    ok((ROOT / o['logo'].split('.com.br/')[1]).exists(), f'{nome}: logo inexistente')
    # telefone e LinkedIn esperam decisão do Andrew; endereço, data de fundação e avaliação não entram
    ok(not re.search(r'DECISAO|telephone|"address"|streetAddress|foundingDate|aggregateRating|"review"|linkedin', json.dumps(g), re.I), f'{nome}: campo sem decisão ou inventado no JSON-LD')
ok(not re.search(r'DECISAO|wa\.me|tel:|\(?\d{2}\)?\s?9\d{4}-?\d{4}', main), 'sobre: telefone ou marcador de decisão no texto da página')
for f in [ROOT / 'index.html', ROOT / '404.html', *ROOT.glob('conteudo/**/index.html'), *(ROOT / p / 'index.html' for p in ('construcao', 'simulador', 'privacidade', 'sobre'))]:
    h = f.read_text()
    for onde, rx in (('menu', r'<nav class="main".*?</nav>'), ('rodapé', r'<footer.*?</footer>')):
        m = re.search(r'href="([^"]*)"[^>]*>Quem somos<', re.search(rx, h, re.S).group(0))
        alvo = m and ((ROOT / m.group(1).lstrip('/')) if m.group(1).startswith('/') else (f.parent / m.group(1))).resolve()
        ok(alvo == (ROOT / 'sobre').resolve(), f'{f.relative_to(ROOT)}: link Quem somos ausente ou quebrado no {onde}')
ok('/sobre/</loc>' in (ROOT / 'sitemap.xml').read_text(), 'sitemap sem /sobre/')
print('\n'.join(falhas) if falhas else 'sobre: texto aprovado, FAQ, dados da empresa e links: ok')
sys.exit(bool(falhas))
