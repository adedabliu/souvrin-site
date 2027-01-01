# Site da Souvrin

Site estático publicado pelo GitHub Pages em https://www.souvrin.com.br (mesmo modelo do `adedabliu/shield-site`).

- Páginas fixas: `_blog/paginas/*.html` (home, sobre, privacidade, 404). O texto de `/sobre/` é o de `_blog/textos/sobre.md`; só muda com aprovação do Andrew.
- Blog (/conteudo/): `_blog/posts/AAAA-MM-DD-slug.md`.
- Gerar tudo: `python3 _blog/build.py` (só biblioteca padrão). Gera páginas, blog, feed e sitemap.
- Simulador: editar `simulador/index.html` direto. O gerador `_simulador/build2.py` está atrás da página publicada (não tem o formulário de lead): rodá-lo apaga o envio ao CRM.
- Visual: `assets/site.css` + `_blog/molde.html`. Formulário do simulador envia pelo WhatsApp (sem backend).
- Plano do blog e regra de conteúdo espelhado com a Shield: `_blog/PLANO.md`.
- Fotos: `assets/fotos/` (WebP). Todo post novo usa `imagem:` e `imagem_alt:` no cabeçalho.
