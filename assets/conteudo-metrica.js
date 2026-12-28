/* Métrica agregada de conteúdo: visita, "Útil" e clique no CTA.
   Sem login, sem nome, sem cookie e sem identificador enviado ao servidor.
   O navegador guarda só a marca local de que já reagiu / já contou a visita. */
(function () {
  var API = 'https://gfzqczskhmdxdbfqowhk.supabase.co/functions/v1/conteudo-metrica';
  var box = document.querySelector('[data-conteudo-metrica]');
  var ranking = document.querySelector('[data-conteudo-ranking]');

  function enviar(slug, tipo) {
    return fetch(API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ slug: slug, tipo: tipo }),
      keepalive: true
    }).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
  }

  if (box) {
    var slug = box.getAttribute('data-conteudo-metrica');
    var btn = box.querySelector('button');
    var nota = box.querySelector('[data-metrica-nota]');
    var chaveUtil = 'souvrin-util-' + slug;
    var chaveVisita = 'souvrin-visita-' + slug;

    function marcarUtil(total) {
      btn.disabled = true;
      btn.setAttribute('aria-pressed', 'true');
      btn.textContent = 'Obrigado pelo retorno';
      nota.textContent = total > 1 ? total + ' pessoas marcaram como útil.' : '';
    }
    if (localStorage.getItem(chaveUtil)) marcarUtil(0);

    if (!sessionStorage.getItem(chaveVisita)) {
      sessionStorage.setItem(chaveVisita, '1');
      enviar(slug, 'visita');
    }
    btn.addEventListener('click', function () {
      if (localStorage.getItem(chaveUtil)) return;
      btn.disabled = true;
      enviar(slug, 'util').then(function (d) {
        if (d && d.ok) {
          localStorage.setItem(chaveUtil, '1');
          marcarUtil(Number(d.uteis) || 0);
        } else {
          btn.disabled = false;
          nota.textContent = 'Não foi possível registrar agora.';
        }
      });
    });
    document.querySelectorAll('.post .box .btn.cta').forEach(function (cta) {
      cta.addEventListener('click', function () {
        var chave = 'souvrin-cta-' + slug;
        if (sessionStorage.getItem(chave)) return;
        sessionStorage.setItem(chave, '1');
        enviar(slug, 'cta');
      });
    });
  }

  if (ranking) {
    fetch(API + '?ranking=5').then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.itens || !d.itens.length) return;
        var lista = ranking.querySelector('ol');
        var feitos = 0;
        d.itens.forEach(function (item) {
          var card = document.querySelector('[data-card-slug="' + item.slug + '"]');
          if (!card) return;
          var li = document.createElement('li');
          var a = document.createElement('a');
          a.href = card.getAttribute('href');
          var titulo = card.querySelector('h2');
          a.textContent = titulo ? titulo.textContent : item.slug;
          li.appendChild(a);
          lista.appendChild(li);
          feitos++;
        });
        if (feitos) ranking.hidden = false;
      }).catch(function () {});
  }
})();
