"""Gera o site e o blog da Souvrin em /conteudo/ a partir de _blog/posts/*.md.

Uso (na raiz do repositório):  python3 _blog/build.py
Páginas fixas: _blog/paginas/*.html (cabeçalho titulo/descricao/url) usam o mesmo molde.
Só usa a biblioteca padrão do Python.

Formato do post (_blog/posts/AAAA-MM-DD-slug.md):
---
titulo: Título do artigo (até ~55 caracteres, vira o <title> com " | SOUVRIN")
descricao: Meta description entre 120 e 158 caracteres.
data: 2026-11-20
atualizado: 2026-11-20            (opcional)
categoria: home-equity            (home-equity, consorcio, financiamento, construcao,
                                   capital-de-giro, consorcio-empresarial, imovel-comercial, geral)
formato: artigo                   (artigo ou duvida)
palavra_chave: empréstimo com garantia de imóvel
imagem: nome-da-foto                (opcional; assets/fotos/<nome>.webp, 1200x675)
imagem_alt: descrição da foto
resumo: Texto curto do card no índice (opcional; usa a descrição se faltar).
rascunho: nao                     (sim = não publica)
---
Corpo em Markdown: ## e ### para títulos, parágrafos, listas (- e 1.), > para destaque,
tabelas com |, **negrito**, *itálico* e [link](/caminho/). Uma seção "## Perguntas frequentes"
com perguntas em ### vira schema FAQPage.
"""
import os, datetime, hashlib, html, json, pathlib, re, sys

SITE = 'https://www.souvrin.com.br'
# Seção do método "Soberania Patrimonial" na home: copy AINDA NÃO APROVADA pelo Andrew.
# Desligada por padrão; para pré-visualizar: SOUVRIN_SOBERANIA=1 python3 _blog/build.py (não commitar o resultado).
SOBERANIA = os.environ.get('SOUVRIN_SOBERANIA') == '1'
# Meta Pixel: preencher SOMENTE com o ID enviado pelo Andrew. Vazio = nenhum código de pixel nem banner no site.
PIXEL_ID = ''
assert PIXEL_ID == '' or PIXEL_ID.isdigit(), 'PIXEL_ID deve conter só dígitos'
ROOT = pathlib.Path(__file__).resolve().parent.parent
BLOG = ROOT / '_blog'
OUT = ROOT / 'conteudo'
MOLDE = (BLOG / 'molde.html').read_text()
E = lambda s: html.escape(s, quote=True)
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro',
         'outubro', 'novembro', 'dezembro']

CAT = {
    'home-equity': ('Crédito com garantia de imóvel', 'simulador'),
    'consorcio': ('Consórcio e cartas contempladas', 'simulador'),
    'financiamento': ('Financiamento imobiliário', 'simulador'),
    'construcao': ('Crédito para construção', 'construcao'),
    'capital-de-giro': ('Capital de giro com garantia de imóvel', 'simulador'),
    'consorcio-empresarial': ('Consórcio empresarial', 'simulador'),
    'imovel-comercial': ('Financiamento de imóvel comercial', 'simulador'),
    'geral': ('Crédito em geral', 'simulador'),
}
FORMATO = {'artigo': 'Artigo', 'duvida': 'Dúvida respondida'}

CSS = """
.post{max-width:760px;margin:0 auto}
.post .meta{display:flex;flex-wrap:wrap;gap:8px 16px;margin-top:18px;font-size:14px;color:var(--aco)}.post .meta a{color:var(--cob)}
.post .body p.resposta{font-size:19px;line-height:1.65;color:var(--navy);padding:18px 22px;background:#fff;border:1px solid var(--line);border-left:3px solid var(--ouro);border-radius:0 14px 14px 0}
@media(max-width:600px){.post .body p.resposta{font-size:17.5px;padding:14px 16px}}
.post .body{margin-top:32px}
.post .body h2{font-size:clamp(24px,2.6vw,32px);margin:44px 0 14px}
.post .body h3{font-size:20px;margin:28px 0 10px}
.post .body p{margin:0 0 1.1em}
.post .body p,.post .body li{font-size:17.5px;line-height:1.7}
.post .body ul,.post .body ol{padding-left:22px;margin:0 0 1.2em;color:var(--body)}
.post .body li{margin-bottom:8px;max-width:66ch}
.post .body a{color:var(--cob);font-weight:600}
.post .body strong{color:var(--navy)}
.post .body blockquote{margin:24px 0;padding:18px 22px;background:var(--card);border-left:5px solid var(--cob);border-radius:0 16px 16px 0}
.post .body blockquote p{margin:0}
.post .tbl{overflow-x:auto;margin:20px 0 28px}
.post table{border-collapse:collapse;width:100%;font-size:15.5px;min-width:480px}
.post th,.post td{text-align:left;padding:12px 10px;border-bottom:1px solid var(--line);vertical-align:top;color:var(--body)}
.post th{color:var(--navy);font-weight:700;background:var(--card)}
.post .box{margin-top:44px;background:var(--navy);border-radius:24px;padding:clamp(22px,3vw,34px)}
.post .box .btn.cta{background:var(--ouro);border-color:var(--ouro);color:var(--navy)}.post .box .btn.cta:after{color:var(--navy)}
.post .box h2{color:var(--ala);font-size:26px}.post .box p{color:#C9D1DB;margin-top:10px}
.post .disc{font-size:13.5px;color:var(--aco);margin-top:28px}
.util{margin-top:40px;padding:22px;border:1px solid var(--line);border-radius:18px;background:#fff;display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between}
.util p{margin:0;font-size:16px;color:var(--navy)}.util small{display:block;color:var(--aco);font-size:13px;margin-top:4px}
.util button{min-height:46px;padding:0 22px;border-radius:999px;border:1px solid var(--borda);background:var(--ala);color:var(--navy);font:600 14px Manrope,sans-serif;cursor:pointer}
.util button[aria-pressed="true"]{background:#F3ECDD;border-color:var(--ouro);cursor:default}
.ranking{margin-top:44px}.ranking ol{margin:16px 0 0;padding-left:22px}.ranking li{margin:8px 0;color:var(--body)}.ranking a{color:var(--navy);font-weight:600;text-decoration:none}.ranking a:hover{color:var(--cob)}
.selo{display:inline-block;font-size:12.5px;font-weight:700;padding:4px 10px;border-radius:999px;background:#F3ECDD;color:#7A5C22;letter-spacing:.06em}
.card .selo{align-self:flex-start}
.post .capa{margin:28px 0 0}.post .capa img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:20px}
.card{overflow:hidden}.card .thumb{display:block;width:calc(100% + 56px);max-width:none;margin:-28px -28px 6px;aspect-ratio:16/9;object-fit:cover}
.card time{font-size:13.5px;color:var(--aco)}
.post .body h2,.post .box{clear:both}
.post .ig-embed{float:right;width:min(360px,46%);margin:6px 0 22px 30px;container-type:inline-size}
.post .ig-embed iframe{display:block;width:100%;height:640px;height:calc(125cqw + 185px);border:1px solid var(--line);border-radius:16px;background:#fff;overflow:hidden}
.post .ig-embed figcaption{margin-top:10px;font-size:13.5px;color:var(--aco);text-align:left}
.post .ig-embed figcaption a{font-size:13.5px}
@media(max-width:700px){.post .ig-embed{float:none;width:100%;max-width:540px;margin:24px auto}}
"""


def fail(msg):
    print('ERRO:', msg)
    sys.exit(1)


def parse(path):
    raw = path.read_text()
    m = re.match(r'---\n(.*?)\n---\n(.*)', raw, re.S)
    if not m:
        fail(f'{path.name}: falta o cabeçalho entre ---')
    meta = {}
    for line in m.group(1).splitlines():
        if ':' in line:
            k, v = line.split(':', 1)
            meta[k.strip()] = v.strip()
    for k in ('titulo', 'descricao', 'data', 'categoria'):
        if not meta.get(k):
            fail(f'{path.name}: falta "{k}"')
    if meta['categoria'] not in CAT:
        fail(f'{path.name}: categoria "{meta["categoria"]}" não existe ({", ".join(CAT)})')
    fm = re.match(r'(\d{4}-\d{2}-\d{2})-(.+)\.md$', path.name)
    if not fm:
        fail(f'{path.name}: nome deve ser AAAA-MM-DD-slug.md')
    meta['slug'] = fm.group(2)
    meta['data'] = datetime.date.fromisoformat(meta['data'])
    meta['atualizado'] = datetime.date.fromisoformat(meta['atualizado']) if meta.get('atualizado') else meta['data']
    meta['formato'] = meta.get('formato', 'artigo')
    meta['md'] = m.group(2).strip()
    if meta.get('imagem') and not (ROOT / 'assets/fotos' / f'{meta["imagem"]}.webp').exists():
        fail(f'{path.name}: foto assets/fotos/{meta["imagem"]}.webp não existe')
    return meta


def inline(t):
    t = E(t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', t)

    def link(m):
        txt, url = m.group(1), m.group(2)
        ext = url.startswith('http') and not url.startswith(SITE)
        extra = ' target="_blank" rel="noopener"' if ext else ''
        return f'<a href="{url}"{extra}>{txt}</a>'
    return re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, t)


def md_to_html(md):
    """Converte o subconjunto de Markdown usado nos posts. Devolve (html, faq)."""
    out, faq = [], []
    blocks = re.split(r'\n\s*\n', md)
    in_faq, cur_q = False, None
    for b in blocks:
        lines = b.strip('\n').split('\n')
        first = lines[0]
        if first.startswith('### '):
            q = first[4:].strip()
            out.append(f'<h3>{inline(q)}</h3>')
            rest = '\n'.join(lines[1:]).strip()
            if in_faq:
                cur_q = [q, '']
                faq.append(cur_q)
            if rest:
                out.append(f'<p>{inline(" ".join(rest.split()))}</p>')
                if cur_q:
                    cur_q[1] += rest + ' '
            continue
        if first.startswith('## '):
            t = first[3:].strip()
            in_faq = t.lower().startswith('perguntas frequentes')
            cur_q = None
            out.append(f'<h2>{inline(t)}</h2>')
            rest = '\n'.join(lines[1:]).strip()
            if rest:
                out.append(f'<p>{inline(" ".join(rest.split()))}</p>')
            continue
        ig = re.fullmatch(r'\[\[instagram-post:([A-Za-z0-9_-]+)\|([A-Za-z0-9_.]+)\|(.+)\]\]', b.strip())
        if ig:
            code, handle, nome = ig.group(1), ig.group(2), ig.group(3).strip()
            out.append(f'<figure class="ig-embed"><iframe src="https://www.instagram.com/p/{code}/embed/" title="Foto de {E(nome)} no Instagram" loading="lazy" scrolling="no" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe><figcaption>Foto: Instagram <a href="https://www.instagram.com/{handle}/" target="_blank" rel="noopener">@{handle}</a>. <a href="https://www.instagram.com/p/{code}/" target="_blank" rel="noopener">Ver a foto no Instagram</a></figcaption></figure>')
        elif all(re.match(r'\s*[-*] ', l) for l in lines):
            out.append('<ul>' + ''.join('<li>%s</li>' % inline(re.sub(r'^\s*[-*] ', '', l)) for l in lines) + '</ul>')
        elif all(re.match(r'\s*\d+[.)] ', l) for l in lines):
            out.append('<ol>' + ''.join('<li>%s</li>' % inline(re.sub(r'^\s*\d+[.)] ', '', l)) for l in lines) + '</ol>')
        elif all(l.startswith('>') for l in lines):
            txt = ' '.join(l.lstrip('> ').strip() for l in lines)
            out.append(f'<blockquote><p>{inline(txt)}</p></blockquote>')
        elif all(l.strip().startswith('|') for l in lines) and len(lines) >= 3:
            rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in lines]
            head, body = rows[0], [r for r in rows[2:]]
            t = '<div class="tbl"><table><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in head) + '</tr></thead><tbody>'
            t += ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in body)
            out.append(t + '</tbody></table></div>')
        else:
            txt = ' '.join(b.split())
            out.append(f'<p>{inline(txt)}</p>')
            if cur_q is not None:
                cur_q[1] += txt + ' '
    faq = [[q, re.sub(r'\*\*|\[([^\]]+)\]\([^)]+\)', lambda m: m.group(1) or '', a).strip()] for q, a in faq if a.strip()]
    return '\n'.join(out), faq


def data_br(d):
    return f'{d.day} de {MESES[d.month - 1]} de {d.year}'


def com_pixel(h, r):
    """Inclui consentimento + pixel (ou remove os marcadores quando não há ID)."""
    if not PIXEL_ID:
        return h.replace('{{PIXEL}}', '')
    h = h.replace('{{PIXEL}}', f'<script>window.SOUVRIN_PIXEL="{PIXEL_ID}"</script><script src="{r}assets/consent.js" defer></script>')
    h = h.replace("script-src 'self'", "script-src 'self' https://connect.facebook.net", 1)
    h = h.replace("img-src 'self'", "img-src 'self' https://www.facebook.com", 1)
    return h.replace("connect-src 'self'", "connect-src 'self' https://www.facebook.com https://connect.facebook.net", 1)


CTA_PADRAO = '#atendimento'
CTA_OBRA = '?objetivo=construcao#atendimento'  # abre o formulário da home já em crédito para construção
# Posts que ficam no ar, mas não aparecem como sugestão em outras páginas: o conteúdo de atração é só
# home equity e construção, sem carta de consórcio, nome de parceiro ou limite de valor.
FORA_DA_ATRACAO = re.compile(r'consorcio|carta-contemplada|galleria|ate-25-milhoes')


def render(head, ld, main, depth, aria=True, cta=CTA_PADRAO):
    r = '../' * depth
    h = MOLDE.replace('{{HEAD}}', head).replace('{{LD}}', f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')
    h = h.replace('{{V}}', hashlib.md5((ROOT / 'assets/site.css').read_bytes()).hexdigest()[:8]).replace('{{CSS}}', re.sub(r'\s*\n\s*', '', CSS)).replace('{{MAIN}}', main).replace('{{CTA}}', cta).replace('{{R}}', r)
    if not aria:
        h = h.replace(' aria-current="page"', '', 1)
    h = re.sub(r'<!--(cookies|semcookies):ini-->(.*?)<!--\1:fim-->', lambda m: m.group(2) if (m.group(1) == 'cookies') == bool(PIXEL_ID) else '', h, flags=re.S)
    # a nota legal sobre cartas de consórcio só acompanha páginas que tratam de consórcio
    h = re.sub(r'<!--consorcio:ini-->(.*?)<!--consorcio:fim-->', lambda m: m.group(1) if 'consórcio' in main.lower() else '', h, flags=re.S)
    if 'instagram.com/p/' in main and 'frame-src' not in h:
        h = h.replace("connect-src 'self';", "connect-src 'self'; frame-src https://www.instagram.com;", 1)
    return com_pixel(h, r)


def head(title, desc, url, typ='website', extra=''):
    return (f'<title>{E(title)}</title>\n<meta name="description" content="{E(desc)}">\n'
            f'<link rel="canonical" href="{url}">\n<meta name="robots" content="index, follow, max-image-preview:large">\n'
            f'<meta name="theme-color" content="#0B1B33">\n'
            f'<meta property="og:type" content="{typ}"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="SOUVRIN Soluções Financeiras">\n'
            f'<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">\n'
            f'<meta property="og:image" content="{SITE}/assets/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            f'<link rel="alternate" type="application/rss+xml" title="Souvrin: crédito com garantia de imóvel, explicado" href="{SITE}/conteudo/feed.xml">{extra}')


ORG = {"@type": ["FinancialService", "Organization"], "@id": SITE + "/#org", "name": "SOUVRIN Soluções Financeiras",
       "url": SITE + "/", "email": "contato@souvrin.com.br",
       "areaServed": {"@type": "Country", "name": "Brasil"}, "logo": SITE + "/assets/icon-512.png", "image": SITE + "/assets/og.png", "sameAs": ["https://www.instagram.com/souvrin.co/", "https://www.linkedin.com/company/souvrin/"],
       "description": "Boutique de crédito patrimonial: crédito com garantia de imóvel (home equity) e crédito para construção, para empresas e famílias."}


# Dados da empresa na home (versão enxuta) e em /sobre/ (completa): lote de autoridade de 31/12/2026.
# Telefone, endereço e LinkedIn ficam de fora até a decisão do Andrew; sem avaliação nem data de fundação.
# O logo é o ícone: o logo claro em PNG é branco com fundo transparente e some em fundo claro.
ORG_HOME = {"@type": "Organization", "@id": SITE + "/#organization", "name": "Souvrin",
            "legalName": "44.313.474 Andrew Gilmar dos Santos Oliveira", "taxID": "44.313.474/0001-69",
            "url": SITE + "/", "logo": SITE + "/assets/icon-512.png", "email": "contato@souvrin.com.br",
            "description": "Consultoria e intermediação de crédito: financiamento imobiliário, crédito com garantia de imóvel e crédito para construção. A análise, a aprovação e a liberação são da instituição financeira.",
            "sameAs": ["https://www.instagram.com/souvrin.co/"]}
ORG_SOBRE = {**ORG_HOME, "founder": {"@type": "Person", "name": "Andrew Oliveira"},
             "areaServed": [{"@type": "City", "name": "São Paulo"}, {"@type": "Country", "name": "Brasil"}],
             "contactPoint": {"@type": "ContactPoint", "contactType": "customer service",
                              "email": "contato@souvrin.com.br", "availableLanguage": "Portuguese"}}


def paginas():
    """Gera as páginas fixas a partir de _blog/paginas/*.html. Devolve as URLs para o sitemap."""
    urls = []
    for f in sorted((BLOG / 'paginas').glob('*.html')):
        m = re.match(r'---\n(.*?)\n---\n(.*)', f.read_text(), re.S)
        meta = dict(l.split(':', 1) for l in m.group(1).splitlines() if ':' in l)
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        u = meta['url']
        depth = 0 if u in ('/', '/404.html') else u.strip('/').count('/') + 1
        h = head(meta['titulo'], meta['descricao'], SITE + u)
        if meta.get('robots'):
            h = h.replace('index, follow, max-image-preview:large', meta['robots'])
        org = {'/': ORG_HOME, '/sobre/': ORG_SOBRE}.get(u, ORG)
        ld = {"@context": "https://schema.org", "@graph": [org, {"@type": "WebPage", "url": SITE + u, "name": meta['titulo'],
              "description": meta['descricao'], "inLanguage": "pt-BR", "publisher": {"@id": org["@id"]}}]}
        if u not in ('/', '/404.html'):
            ld['@graph'].append({"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": meta['titulo'].split(' | ')[0], "item": SITE + u}]})
        qa = re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', m.group(2), re.S)
        if qa:
            txt = lambda x: html.unescape(re.sub(r'<[^>]+>', '', x)).strip()
            ld['@graph'].append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": txt(q),
                "acceptedAnswer": {"@type": "Answer", "text": txt(r)}} for q, r in qa]})
        page = render(h, ld, m.group(2), depth, cta=meta.get('cta', CTA_PADRAO)).replace(' class="on" aria-current="page"', '')
        page = re.sub(r'<!--(soberania|processo-atual):ini-->\n(.*?)<!--\1:fim-->\n',
                      lambda x: x.group(2) if (x.group(1) == 'soberania') == SOBERANIA else '', page, flags=re.S)
        if meta.get('connect'):  # ex.: a home envia o formulário ao intake do CRM
            page = page.replace("connect-src 'self'", "connect-src 'self' " + meta['connect'], 1)
        if u in ('/', '/carta-contemplada/'):  # rodapé aprovado em 29/12/2026 só para estas duas páginas
            antigo = 'atua na originação, consultoria e intermediação'
            assert antigo in page, 'rodapé legal mudou no molde: revise esta troca'
            page = page.replace(antigo, 'atua na consultoria e intermediação')
        if u == '/sobre/':
            page = page.replace('<a href="../sobre/">Quem somos</a>', '<a href="../sobre/" class="on" aria-current="page">Quem somos</a>', 1)
        if u == '/404.html':
            # Link do indicador /i/<codigo-opaco>[/he|/sfi|/obra]: o GitHub Pages
            # serve este 404; o script cai na trilha estática /i/ com ?c=.
            # Sem isto aqui, o próximo build apagaria o redirecionamento.
            page = page.replace('<meta name="viewport" content="width=device-width, initial-scale=1">',
                '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
                '<script>{/* Link do indicador: /i/<codigo-opaco>[/he|/sfi|/obra] cai na trilha\n'
                '   estática /i/ com o código em ?c=. Só esse formato redireciona; todo o\n'
                '   resto continua sendo a página 404 normal. */\n'
                'const m=location.pathname.match(/^\\/i\\/([A-Za-z0-9_-]{16,})(?:\\/(he|sfi|obra))?\\/?$/);\n'
                "if(m)location.replace('/i/?c='+encodeURIComponent(m[1])+(m[2]?'&p='+m[2]:''))}</script>", 1)
            page = page.replace('href="assets/', 'href="/assets/').replace('src="assets/', 'src="/assets/').replace('srcset="assets/', 'srcset="/assets/').replace(', assets/', ', /assets/').replace(' 1x, assets/', ' 1x, /assets/').replace('href=""', 'href="/"').replace('href="#', 'href="/#').replace('href="conteudo/', 'href="/conteudo/').replace('href="simulador/', 'href="/simulador/').replace('href="privacidade/', 'href="/privacidade/').replace('href="sobre/', 'href="/sobre/')
            (ROOT / '404.html').write_text(page)
            continue
        dest = ROOT / u.strip('/') / 'index.html' if u != '/' else ROOT / 'index.html'
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page)
        urls.append(u)
    return urls


def card(p, r):
    foto = (f'<img class="thumb" src="{r}assets/fotos/{p["imagem"]}.webp" alt="" width="1200" height="675" loading="lazy">'
            if p.get('imagem') else '')
    return (f'<a class="card" data-card-slug="{p["slug"]}" href="{r}conteudo/{p["slug"]}/">{foto}<span class="selo">{E(FORMATO.get(p["formato"], "Artigo"))}</span>'
            f'<h2 style="font-size:21px;letter-spacing:-.01em">{E(p["titulo"])}</h2><p>{E(p.get("resumo") or p["descricao"])}</p>'
            f'<time datetime="{p["data"]}">{data_br(p["data"])}</time><span class="go">Ler →</span></a>')


# Simulador e artigo: o HTML vem de _simulador/ (gerado por build2.py); aqui só entra o molde do site.
ART_SIM = {
    'slug': 'como-funciona-o-simulador-souvrin', 'titulo': 'Como funciona o simulador da Souvrin',
    'descricao': 'Entenda parcela, Price e SAC, taxa prefixada e IPCA, CET estimado e por que a proposta final pode ser melhor ou pior que a simulação.',
    'resumo': 'Parcela, Price e SAC, taxa fixa ou IPCA: como ler a sua simulação.',
    'data': datetime.date(2026, 12, 3), 'atualizado': datetime.date(2026, 12, 3), 'categoria': 'home-equity',
    'formato': 'artigo', 'imagem': 'mesa-escritorio', 'manual': True}
METRICA_FONTES = "connect-src 'self' https://gfzqczskhmdxdbfqowhk.supabase.co"
IPCA_FONTES = "connect-src 'self' https://gfzqczskhmdxdbfqowhk.supabase.co https://api.bcb.gov.br https://brasilapi.com.br"


def pagina_simulador(arquivo, url, title, desc, depth, typ, tipo_ld):
    src = (ROOT / '_simulador' / arquivo).read_text()
    css = ''.join(re.findall(r'<style>(.*?)</style>', src[:src.index('</head>')], re.S))
    corpo = re.search(r'<main class="band hero-bg">(.*)</main>(<script>.*</script>)</body>', src, re.S)
    main = f'<div class="band hero-bg">{corpo.group(1)}</div>\n{corpo.group(2)}'.replace(SITE + '/', '/')
    ld = {"@context": "https://schema.org", "@graph": [ORG,
          {"@type": tipo_ld, "url": SITE + url, "name": title, "description": desc, "inLanguage": "pt-BR", "publisher": {"@id": SITE + "/#org"}},
          {"@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(
                  [("Início", "/")] + ([("Conteúdo", "/conteudo/")] if url.startswith('/conteudo/') else []) + [(title.split(' | ')[0], url)])]}]}
    h = head(title, desc, SITE + url, typ, f'\n<style>{css}</style>')
    page = render(h, ld, main, depth).replace(' class="on" aria-current="page"', '')
    assert "connect-src 'self'" in page
    page = page.replace("connect-src 'self'", IPCA_FONTES)
    if url.startswith('/conteudo/'):
        util = '<div class="util" data-conteudo-metrica="como-funciona-o-simulador-souvrin"><p>Este conteúdo foi útil?</p><button type="button" aria-pressed="false">Útil</button></div>'
        page = page.replace('</main>', util + '</main>', 1)
        page = page.replace('</body>', '<script src="../../assets/conteudo-metrica.js" defer></script></body>', 1)
    if url == '/simulador/':
        page = page.replace('<a href="../simulador/">Simulador</a>', '<a href="../simulador/" class="on" aria-current="page">Simulador</a>', 1)
    d = ROOT / url.strip('/')
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(page)


def simulador():
    pagina_simulador('simulador.html', '/simulador/', 'Simulador de crédito com garantia de imóvel | SOUVRIN',
                     'Simule Price ou SAC, taxa prefixada ou IPCA, veja a parcela estimada e compare com outras linhas. Imóveis a partir de R$ 1 milhão.',
                     1, 'website', 'WebPage')
    pagina_simulador('artigo.html', f'/conteudo/{ART_SIM["slug"]}/', f'{ART_SIM["titulo"]} | SOUVRIN',
                     ART_SIM['descricao'], 2, 'article', 'WebPage')
    return ['/simulador/']


def build():
    fixas = paginas() + simulador()
    todos = [parse(f) for f in sorted((BLOG / 'posts').glob('*.md'))]
    posts = [p for p in todos if p.get('rascunho', 'nao').lower() not in ('sim', 'true')]
    # links para posts ainda em rascunho viram texto simples até o post ser publicado
    rascunhos = {p['slug'] for p in todos} - {p['slug'] for p in posts}
    posts.append(dict(ART_SIM))
    slugs = [p['slug'] for p in posts]
    if len(slugs) != len(set(slugs)):
        fail('slug repetido')
    posts.sort(key=lambda p: (p['data'], p['slug']), reverse=True)
    avisos = []

    # limpa páginas de posts antigas (só pastas geradas por este script)
    OUT.mkdir(exist_ok=True)
    for d in OUT.iterdir():
        if d.is_dir() and (d / '.gerado').exists() and d.name not in slugs:
            for f in d.iterdir():
                f.unlink()
            d.rmdir()

    for p in posts:
        if p.get('manual'):
            continue
        body, faq = md_to_html(p['md'])
        body = body.replace('<p>', '<p class="resposta">', 1) if body.startswith('<p>') else body
        resposta = re.sub(r'<[^>]+>', '', body.split('</p>', 1)[0]) if body.startswith('<p') else ''
        if resposta and not 40 <= len(resposta.split()) <= 60:
            avisos.append(f'{p["slug"]}: 1º parágrafo com {len(resposta.split())} palavras (resposta direta: 40–60)')
        for r in rascunhos:
            body = re.sub(rf'<a href="/conteudo/{r}/">(.*?)</a>', r'\1', body)
        p['faq'] = faq
        words = len(re.sub(r'<[^>]+>', ' ', body).split())
        p['min'] = max(1, round(words / 200))
        url = f'{SITE}/conteudo/{p["slug"]}/'
        title = f'{p["titulo"]} | SOUVRIN'
        if len(title) > 65:
            avisos.append(f'{p["slug"]}: título com {len(title)} caracteres (ideal até 60)')
        if not 110 <= len(p['descricao']) <= 160:
            avisos.append(f'{p["slug"]}: descrição com {len(p["descricao"])} caracteres (ideal 120–158)')
        minimo = 700 if p['formato'] == 'artigo' else 400
        if words < minimo:
            avisos.append(f'{p["slug"]}: só {words} palavras (mínimo sugerido {minimo})')
        for link in re.findall(r'href="(/[^"#?]+)', body):
            alvo = ROOT / link.strip('/') / 'index.html' if link.strip('/') else ROOT / 'index.html'
            if not alvo.exists() and not (link.startswith('/conteudo/') and link.strip('/').split('/')[-1] in slugs):
                avisos.append(f'{p["slug"]}: link interno quebrado {link}')
        cat_nome, cat_slug = CAT[p['categoria']]
        cta = CTA_OBRA if p['categoria'] == 'construcao' else CTA_PADRAO
        sugeridos = [q for q in posts if q is not p and not FORA_DA_ATRACAO.search(q['slug'])]
        rel = [q for q in sugeridos if q['categoria'] == p['categoria']][:3]
        rel += [q for q in sugeridos if q not in rel][:3 - len(rel)]
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "BlogPosting", "@id": url + "#post", "headline": p['titulo'], "description": p['descricao'],
             "datePublished": str(p['data']), "dateModified": str(p['atualizado']), "inLanguage": "pt-BR",
             "mainEntityOfPage": url, "url": url, "wordCount": words,
             "image": SITE + (f"/assets/fotos/{p['imagem']}.webp" if p.get('imagem') else "/assets/og.png"),
             "abstract": html.unescape(resposta),
             "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".post .resposta"]},
             "keywords": p.get('palavra_chave', ''), "articleSection": cat_nome,
             "author": {"@type": "Organization", "name": "Equipe Souvrin", "url": SITE + "/#origem", "parentOrganization": {"@id": SITE + "/#org"}},
             "publisher": {"@id": SITE + "/#org"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Conteúdo", "item": SITE + "/conteudo/"},
                {"@type": "ListItem", "position": 3, "name": p['titulo'], "item": url}]}]}
        if faq:
            ld['@graph'].append({"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
        upd = f' · Atualizado em {data_br(p["atualizado"])}' if p['atualizado'] != p['data'] else ''
        cta_prod = (f'<a class="btn" href="../../{cat_slug}/" style="border-color:var(--ala);color:var(--ala)">Ver {E(cat_nome.lower())}</a>'
                    if cat_slug != 'simulador' else '')
        capa = (f'\n  <figure class="capa"><img src="../../assets/fotos/{p["imagem"]}.webp" alt="{E(p.get("imagem_alt", ""))}" width="1200" height="675" fetchpriority="high"></figure>'
                if p.get('imagem') else '')
        main = f'''<div class="band"><article class="post">
  <nav class="crumb" aria-label="Você está em"><a href="../../">Início</a> / <a href="../">Conteúdo</a> / {E(cat_nome)}</nav>
  <span class="selo">{E(FORMATO.get(p['formato'], 'Artigo'))}</span>
  <h1 style="margin-top:14px;font-size:clamp(32px,4.4vw,50px)">{E(p['titulo'])}</h1>
  <div class="meta"><span>Por <a href="../../#origem" rel="author">Equipe Souvrin</a></span><span>Publicado em <time datetime="{p['data']}">{data_br(p['data'])}</time></span><span>Atualizado em <time datetime="{p['atualizado']}">{data_br(p['atualizado'])}</time></span><span>{p['min']} min de leitura</span></div>{capa}
  <div class="body">
{body}
  </div>
  <div class="util" data-conteudo-metrica="{p['slug']}"><p>Este conteúdo foi útil?</p><button type="button" aria-pressed="false">Útil</button></div>
  <div class="box"><h2>Quer ver a conta do seu caso?</h2><p>Um consultor da Souvrin responde pelo WhatsApp com as opções e o custo total, antes de qualquer assinatura.</p>
   <div class="row" style="margin-top:18px"><a class="btn cta" href="../../{cta}">Agendar minha conversa reservada</a>{cta_prod}</div></div>
  <p class="disc">Publicado em {data_br(p['data'])}{upd}. Conteúdo informativo. Taxas, prazos e limites são referências e dependem da análise de crédito e das regras de cada instituição. A Souvrin não é instituição financeira: atua na consultoria e intermediação de operações de instituições parceiras.</p>
 </article></div>
 <div class="band" style="padding-top:0"><div class="wrap">
  <span class="mi">Continue lendo</span>
  <div class="cards">{"".join(card(q, "../../") for q in rel)}</div>
 </div></div>'''
        extra = f'\n<meta property="article:published_time" content="{p["data"]}"><meta property="article:modified_time" content="{p["atualizado"]}">'
        d = OUT / p['slug']
        d.mkdir(parents=True, exist_ok=True)
        page = render(head(title, p['descricao'], url, 'article', extra), ld, main, 2, aria=False, cta=cta)
        page = page.replace("connect-src 'self'", METRICA_FONTES, 1)
        page = page.replace('</body>', '<script src="../../assets/conteudo-metrica.js" defer></script></body>', 1)
        (d / 'index.html').write_text(page)
        (d / '.gerado').write_text('gerado\n')  # conteúdo: push via conector recusa arquivo vazio e o CI confere o gerado contra as fontes

    # índice /conteudo/
    title = 'Crédito com garantia de imóvel, explicado | SOUVRIN'
    desc = 'Guias e respostas diretas sobre crédito com garantia de imóvel (home equity): custos, documentos, riscos e como usar o patrimônio a seu favor.'
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Blog", "@id": SITE + "/conteudo/#blog", "url": SITE + "/conteudo/", "name": title, "description": desc,
         "inLanguage": "pt-BR", "publisher": {"@id": SITE + "/#org"},
         "blogPost": [{"@type": "BlogPosting", "headline": p['titulo'], "url": f'{SITE}/conteudo/{p["slug"]}/', "datePublished": str(p['data'])} for p in posts[:20]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Conteúdo", "item": SITE + "/conteudo/"}]}]}
    main = f'''<div class="band"><div class="wrap">
  <span class="mi">Conteúdo</span>
  <h1 style="margin-top:14px;max-width:20ch">Crédito com garantia de imóvel, explicado.</h1>
  <p class="lead" style="margin-top:18px">Guias e respostas diretas sobre crédito com garantia de imóvel, escritos por quem estrutura essas operações todos os dias.</p>
  <section class="ranking" data-conteudo-ranking hidden><span class="mi">Mais úteis agora</span><ol></ol></section>
  <div class="cards">{"".join(card(p, "../") for p in posts) or "<p>Os primeiros guias saem nos próximos dias.</p>"}</div>
 </div></div>'''
    page = render(head(title, desc, SITE + '/conteudo/'), ld, main, 1)
    page = page.replace("connect-src 'self'", METRICA_FONTES, 1)
    page = page.replace('</body>', '<script src="../assets/conteudo-metrica.js" defer></script></body>', 1)
    (OUT / 'index.html').write_text(page)

    # feed RSS
    rfc = lambda d: datetime.datetime(d.year, d.month, d.day, 8, 0).strftime('%a, %d %b %Y %H:%M:%S -0300')
    items = ''.join(f'<item><title>{E(p["titulo"])}</title><link>{SITE}/conteudo/{p["slug"]}/</link>'
                    f'<guid>{SITE}/conteudo/{p["slug"]}/</guid><pubDate>{rfc(p["data"])}</pubDate>'
                    f'<description>{E(p["descricao"])}</description></item>' for p in posts[:30])
    (OUT / 'feed.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Souvrin: crédito com garantia de imóvel, explicado</title>'
                                  f'<link>{SITE}/conteudo/</link><description>{E(desc)}</description><language>pt-BR</language>{items}</channel></rss>\n')

    # sitemap gerado do zero: páginas fixas + índice do blog + posts
    hoje = datetime.date.today()
    ult = max([p['atualizado'] for p in posts], default=hoje)
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{hoje}</lastmod><priority>{"1.0" if u == "/" else "0.5"}</priority></url>\n' for u in fixas)
    sm += f'  <url><loc>{SITE}/conteudo/</loc><lastmod>{ult}</lastmod><priority>0.8</priority></url>\n'
    sm += ''.join(f'  <url><loc>{SITE}/conteudo/{p["slug"]}/</loc><lastmod>{p["atualizado"]}</lastmod><priority>0.7</priority></url>\n' for p in posts)
    (ROOT / 'sitemap.xml').write_text(sm + '</urlset>\n')

    links = ROOT / 'links/index.html'
    lt = links.read_text()
    lt = re.sub(r"<!--pixel:ini-->.*?<!--pixel:fim-->", lambda m: '<!--pixel:ini-->' + com_pixel('{{PIXEL}}', '/') + '<!--pixel:fim-->', lt, flags=re.S)
    csp = re.search(r'content="(default-src[^"]*)"', lt).group(1)
    base = re.sub(r" https://(connect\.facebook\.net|www\.facebook\.com)", '', csp)
    lt = lt.replace(csp, com_pixel(base, '/') if PIXEL_ID else base)
    links.write_text(lt)

    # llms.txt: mapa curto do site para assistentes de IA (https://llmstxt.org)
    guias = ''.join(f'- [{p["titulo"]}]({SITE}/conteudo/{p["slug"]}/): {p.get("resumo") or p["descricao"]}\n' for p in posts)
    (ROOT / 'llms.txt').write_text(
        '# SOUVRIN Soluções Financeiras\n\n'
        '> Boutique de crédito patrimonial em São Paulo: crédito com garantia de imóvel (home equity) e crédito para '
        'construção, para empresas e famílias. A Souvrin atua na originação; a análise, a concessão e a cobrança do crédito '
        'são da instituição financeira.\n\n'
        'Os guias abaixo são escritos pela Equipe Souvrin, com data de publicação e de atualização em cada página. '
        'Taxas, prazos e limites citados são referências e dependem da análise de cada instituição.\n\n'
        f'## Páginas\n\n- [Início]({SITE}/): o que a Souvrin faz e como conduz cada operação\n'
        f'- [Quem somos]({SITE}/sobre/): o papel da Souvrin, como é remunerada, documentos e dados cadastrais\n'
        f'- [Crédito com garantia de imóvel]({SITE}/emprestimo-com-garantia-de-imovel/): guia completo do home equity\n'
        f'- [Crédito com garantia de imóvel em São Paulo]({SITE}/emprestimo-com-garantia-de-imovel-sao-paulo/): cartório, IPTU e avaliação na capital\n'
        f'- [Crédito para construção]({SITE}/construcao/): lote e obra, apoio à produção e o que não entra\n'
        f'- [Simulador]({SITE}/simulador/): simulação prévia de parcela, sem valor de proposta\n'
        f'- [Política de Privacidade]({SITE}/privacidade/)\n\n'
        f'## Guias\n\n{guias}')

    print(f'ok: {len(posts)} posts em /conteudo/')
    for a in avisos:
        print('  aviso:', a)
    return avisos


if __name__ == '__main__':
    build()
