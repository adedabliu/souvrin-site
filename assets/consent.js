/* Consentimento LGPD + Meta Pixel da Souvrin.
   Só é incluído nas páginas quando PIXEL_ID estiver preenchido em _blog/build.py.
   Nada é carregado antes do "Aceitar". Eventos: PageView, ViewContent (artigo/simulador) e Lead,
   sem nenhum dado pessoal ou financeiro (sem nome, telefone, valores, cidade ou respostas). */
(() => {
  const ID = window.SOUVRIN_PIXEL;
  if (!ID || !/^\d{8,20}$/.test(ID)) return;
  const K = 'souvrin-consentimento-v1';
  const ler = () => { try { return localStorage.getItem(K); } catch (e) { return null; } };
  const gravar = v => { try { localStorage.setItem(K, v); } catch (e) {} };
  let ativo = false;

  function carregar() {
    if (ativo) return; ativo = true;
    /* snippet oficial do Meta Pixel, sem correspondência avançada */
    !function (f, b, e, v, n, t, s) { if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); }; if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = '2.0'; n.queue = []; t = b.createElement(e); t.async = !0; t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s); }(window, document, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
    fbq('set', 'autoConfig', false, ID); /* não captura cliques nem campos de formulário */
    fbq('init', ID);
    fbq('track', 'PageView');
    const p = location.pathname;
    const tipo = /^\/conteudo\/[^/]+\/$/.test(p) ? 'artigo' : p.startsWith('/simulador/') ? 'simulador' : '';
    if (tipo) fbq('track', 'ViewContent', { content_category: tipo });
  }
  document.addEventListener('souvrin:lead', () => { if (ativo && window.fbq) fbq('track', 'Lead'); });

  const css = '.cs{position:fixed;left:12px;right:12px;bottom:12px;z-index:20;max-width:560px;margin:0 auto;background:#0B1B33;color:#E6EAF0;border:1px solid rgba(201,169,106,.45);border-radius:18px;padding:16px;font:400 14px/1.5 Manrope,system-ui,sans-serif;box-shadow:0 20px 40px -20px rgba(0,0,0,.5);transition:opacity .22s cubic-bezier(.2,.7,.2,1),transform .22s cubic-bezier(.2,.7,.2,1)}@starting-style{.cs{opacity:0;transform:translateY(10px)}}.cs p{margin:0;color:#E6EAF0;max-width:none}.cs a{color:#E3C98F;text-decoration:underline}.cs div{display:flex;gap:8px;margin-top:12px}.cs button{flex:1;min-height:44px;border-radius:12px;font:600 14px Manrope,sans-serif;cursor:pointer;border:1px solid rgba(255,255,255,.35);background:transparent;color:#fff}.cs button.a{background:#C9A96A;border-color:#C9A96A;color:#0B1B33}@media (prefers-reduced-motion:reduce){.cs{transition:none}}';

  function perguntar() {
    if (document.querySelector('.cs')) return;
    const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    const raiz = location.pathname.startsWith('/') ? '/' : '';
    const d = document.createElement('div'); d.className = 'cs'; d.setAttribute('role', 'region'); d.setAttribute('aria-label', 'Cookies de medição');
    d.innerHTML = '<p>Usamos cookies de medição da Meta para entender quais conteúdos ajudam você. Só com a sua permissão, e sem enviar seus dados de contato ou do imóvel. <a href="' + raiz + 'privacidade/#cookies">Saiba mais</a></p><div><button type="button" class="n">Recusar</button><button type="button" class="a">Aceitar</button></div>';
    document.body.appendChild(d);
    d.querySelector('.a').onclick = () => { gravar('sim'); d.remove(); carregar(); };
    d.querySelector('.n').onclick = () => { gravar('nao'); d.remove(); };
  }
  /* link para rever a escolha (rodapé ou fim da página) */
  function linkPreferencias() {
    const a = document.createElement('button'); a.type = 'button'; a.textContent = 'Preferências de cookies';
    a.style.cssText = 'all:unset;cursor:pointer;text-decoration:underline;display:inline-block;padding:12px 0;font-size:12px';
    a.onclick = () => { gravar(''); perguntar(); };
    (document.querySelector('footer .legal') || document.querySelector('.lg') || document.body).appendChild(a);
  }
  const escolha = ler();
  if (escolha === 'sim') carregar(); else if (escolha !== 'nao') perguntar();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', linkPreferencias); else linkPreferencias();
})();
