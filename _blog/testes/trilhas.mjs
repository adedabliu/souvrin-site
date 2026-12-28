// Testes de navegador das trilhas de interesse (home e bio). Dados fictícios, rede simulada.
// Uso: (cd <raiz do site> && python3 -m http.server 8765 &) ; PW=/tmp/pw/node_modules/playwright-core/index.mjs node _blog/testes/trilhas.mjs
const { chromium } = await import(process.env.PW || 'playwright-core')
const BASE = process.env.BASE || 'http://127.0.0.1:8765'
const OUT = process.env.OUT || ''
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] })
const falhas = []
const ok = (c, m) => { if (!c) falhas.push(m) }
async function nova(vp) {
  const ctx = await browser.newContext({ viewport: vp }); const page = await ctx.newPage(); const envios = []
  await page.route('**/*', (r) => {
    const u = new URL(r.request().url())
    if (u.hostname.includes('supabase.co')) { try { envios.push(JSON.parse(r.request().postData() || '{}')) } catch {} return r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: '{"ok":true}' }) }
    if (u.hostname === '127.0.0.1' || u.protocol === 'data:') return r.continue()
    return r.abort()
  })
  return { ctx, page, envios }
}
const etapas = (page) => page.$$eval('.pg i', (i) => i.length)
const h1 = (page) => page.textContent('h1')
const opt = (page, t) => page.click(`.op button:has-text("${t}")`)
async function bioFicha(page, obj, viaCard) {
  await page.goto(`${BASE}/links/`, { waitUntil: 'load' })
  if (viaCard) await page.click(`#${viaCard} button`)
  await page.fill('#nome', 'Lead Fictício'); await page.click('#cont')
  if (!viaCard) await opt(page, obj)
}
async function bioObraAteTel(page, faixa) {
  await bioFicha(page, 'Crédito para construção')
  await opt(page, 'Já tenho o terreno'); await opt(page, 'Projeto aprovado')
  await page.fill('#tel', '(12) 97777-1111'); await page.check('#okc'); await page.click('#cont')
  await opt(page, faixa)
}
for (const [nome, vp] of [['mobile', { width: 390, height: 844 }], ['desktop', { width: 1280, height: 900 }]]) {
  // 1) mesmo número de telas: construção x home equity, pela pergunta e pelo card
  { const a = await nova(vp); await bioFicha(a.page, 'Capital para a empresa'); const he = await etapas(a.page); await a.ctx.close()
    const b = await nova(vp); await bioFicha(b.page, 'Crédito para construção'); const co = await etapas(b.page)
    ok(he === 6 && co === 6, `${nome}: telas HE=${he} construção=${co}`)
    ok((await h1(b.page)).includes('terreno') && await b.page.isVisible('#g-etapa'), `${nome}: tela de obra`)
    if (OUT) await b.page.screenshot({ path: `${OUT}/bio-obra-${nome}.png` }); await b.ctx.close()
    const c = await nova(vp); await bioFicha(c.page, null, 'familia'); const heCard = await etapas(c.page); await c.ctx.close()
    const d = await nova(vp); await bioFicha(d.page, null, 'construcao'); const coCard = await etapas(d.page)
    ok(heCard === 5 && coCard === 5, `${nome}: telas via card HE=${heCard} construção=${coCard}`)
    // 2) vindo do card: não pergunta o objetivo; Voltar volta ao nome e reavança
    ok(!(await h1(d.page)).includes('Prazer') && (await h1(d.page)).includes('terreno'), `${nome}: card repetiu o objetivo`)
    await d.page.click('#bk'); ok((await h1(d.page)).includes('chamar'), `${nome}: Voltar do card não foi ao nome`)
    await d.page.click('#cont'); ok((await h1(d.page)).includes('terreno'), `${nome}: reavançar do nome`)
    await d.ctx.close() }
  // trilha completa: registro único no clique da faixa; sem consentimento nada é enviado; faixa acima do corte → Souvrin
  { const { ctx, page, envios } = await nova(vp)
    await bioFicha(page, 'Crédito para construção')
    await opt(page, 'Já tenho o terreno'); ok((await h1(page)).includes('terreno'), `${nome}: avançou só com o terreno`)
    await opt(page, 'Projeto aprovado'); ok((await h1(page)).includes('WhatsApp'), `${nome}: WhatsApp`)
    await page.fill('#tel', '(12) 97777-1111'); await page.click('#cont')
    ok((await page.textContent('#err')).includes('autorização') && envios.length === 0 && (await h1(page)).includes('WhatsApp'), `${nome}: bio sem consentimento avançou ou enviou`)
    await page.check('#okc'); await page.click('#cont'); ok(envios.length === 0, `${nome}: enviou antes da faixa`)
    await opt(page, 'De R$ 1 a 3 milhões'); await page.waitForSelector('#go')
    const e = envios.at(-1)?.extras
    ok(envios.length === 1 && e?.terreno === 'Já tenho o terreno' && e.etapa_obra === 'Projeto aprovado' && e.faixa_orcamento === 'De R$ 1 a 3 milhões' && e.destino === 'souvrin' && envios[0].consentimento?.aceito === true, `${nome}: payload bio ${JSON.stringify(envios[0])}`)
    if (OUT) await page.screenshot({ path: `${OUT}/bio-final-${nome}.png` }); await ctx.close() }
  // roteamento bio: faixa baixa de construção → Shield (mesmo ramo do home equity < R$ 1 mi); sem botão de WhatsApp da Souvrin
  { const { ctx, page, envios } = await nova(vp)
    await bioObraAteTel(page, 'Até R$ 500 mil'); await page.waitForSelector('h1:has-text("Obrigado")')
    ok(envios.length === 1 && envios[0].extras.destino === 'shield' && envios[0].extras.faixa_orcamento === 'Até R$ 500 mil', `${nome}: bio faixa baixa ${JSON.stringify(envios[0]?.extras)}`)
    ok((await page.textContent('#q')).includes('Shield Crédito') && !(await page.$('#go')), `${nome}: bio faixa baixa sem ramo Shield`)
    if (OUT) await page.screenshot({ path: `${OUT}/bio-faixa-baixa-shield-${nome}.png` }); await ctx.close() }
  // regressão bio home equity: < R$ 1 mi → Shield; demais → Souvrin
  for (const [valor, dest] of [['Até R$ 1 milhão', 'shield'], ['De R$ 3 a 10 milhões', 'souvrin']]) {
    const { ctx, page, envios } = await nova(vp)
    await bioFicha(page, 'Capital para a empresa'); await opt(page, 'Casa ou sobrado')
    await page.fill('#tel', '(12) 98888-7777'); await page.check('#okc'); await page.click('#cont'); await opt(page, valor)
    await page.waitForSelector('#q h1:has-text("quer continuar"), #q h1:has-text("Obrigado")')
    const e = envios.at(-1)?.extras
    ok(envios.length === 1 && e.faixa_imovel === valor && e.tipo_imovel === 'Casa ou sobrado' && !('terreno' in e) && e.destino === dest, `${nome}: regressão HE ${valor} ${JSON.stringify(e)}`)
    ok(dest === 'shield' ? !(await page.$('#go')) : !!(await page.$('#go')), `${nome}: regressão HE tela final ${valor}`)
    await ctx.close() }
  // 3) cabeçalho de /construcao/ pré-seleciona; outras páginas inalteradas
  { const { ctx, page } = await nova(vp)
    await page.goto(`${BASE}/construcao/`, { waitUntil: 'load' })
    ok((await page.getAttribute('header a.btn.cta', 'href')) === '../?objetivo=construcao#atendimento', `${nome}: CTA do cabeçalho`)
    await page.evaluate(() => document.querySelector('header a.btn.cta').click()); await page.waitForURL(/objetivo=construcao/)
    ok((await page.inputValue('#s-obj')) === 'Crédito para construção', `${nome}: cabeçalho não pré-selecionou`)
    await page.goto(`${BASE}/simulador/`, { waitUntil: 'load' })
    ok((await page.getAttribute('header a.btn.cta', 'href')) === '../#atendimento', `${nome}: cabeçalho de outra página mudou`)
    await ctx.close() }
  // 4) home: sem consentimento nada é enviado; roteamento por faixa; objetivo comum inalterado
  for (const [construcao, faixa, dest] of [[true, null, 'souvrin'], [true, 'Até R$ 500 mil', 'shield'], [false, null, 'souvrin'], [false, 'Abaixo de R$ 1 milhão', 'shield']]) {
    const { ctx, page, envios } = await nova(vp)
    await page.goto(`${BASE}/${construcao ? '?objetivo=construcao' : ''}#atendimento`, { waitUntil: 'load' })
    await page.fill('#s-nome', 'Lead Fictício'); await page.fill('#s-tel', '(12) 97777-2222'); await page.fill('#s-cid', 'São Paulo/SP')
    if (construcao) { await page.selectOption('#s-etapa', { index: 1 }); await page.selectOption('#s-orc', faixa || { index: 2 }) }
    else if (faixa) await page.selectOption('#s-imo', faixa)
    await page.click('#f-sim button[type=submit]')
    ok(envios.length === 0 && (await page.textContent('#s-err')).includes('autorização'), `${nome}: home enviou sem consentimento`)
    if (OUT && faixa && construcao) await page.screenshot({ path: `${OUT}/home-faixa-baixa-form-${nome}.png` })
    await page.check('#s-ok'); await page.click('#f-sim button[type=submit]'); await page.waitForSelector('#s-res h3')
    const e = envios.at(-1)?.extras
    ok(envios.length === 1 && e.destino === dest && (construcao ? e.objetivo === 'Crédito para construção' && !('faixa_imovel' in e) : e.objetivo === 'Capital para a empresa' && 'faixa_imovel' in e && !('terreno' in e)), `${nome}: home ${construcao}/${faixa} payload ${JSON.stringify(e)}`)
    const txt = await page.textContent('#s-res')
    ok(dest === 'shield' ? txt.includes('Shield Crédito') : txt.includes('Recebemos o seu pedido'), `${nome}: home ${construcao}/${faixa} resultado`)
    if (OUT && faixa) await page.screenshot({ path: `${OUT}/home-${construcao ? 'construcao' : 'he'}-shield-resultado-${nome}.png` })
    await ctx.close()
  }
}
// regra única: home, bio e indicador usam a mesma definição (assets/regra-destino.js), sem cópia do corte nos HTML
{
  const regra = (e) => ({ obraBaixo: e.destino({ objetivo: e.OBRA, faixa_orcamento: 'Até R$ 500 mil' }), obraAlto: e.destino({ objetivo: e.OBRA, faixa_orcamento: 'De R$ 1 a 3 milhões' }), heBaixo: e.destino({ objetivo: 'Capital para a empresa', faixa_imovel: 'Abaixo de R$ 1 milhão' }), heAlto: e.destino({ objetivo: 'Capital para a empresa', faixa_imovel: 'De R$ 1 a 2 milhões' }) })
  for (const url of ['/', '/links/', '/i/?c=' + 'x'.repeat(43) + '&p=obra']) {
    const { ctx, page } = await nova({ width: 390, height: 844 }); await page.goto(BASE + url, { waitUntil: 'load' })
    const r = await page.evaluate(`(${regra.toString()})(window.SouvrinRegra)`)
    ok(r.obraBaixo === 'shield' && r.obraAlto === 'souvrin' && r.heBaixo === 'shield' && r.heAlto === 'souvrin', `regra única em ${url}: ${JSON.stringify(r)}`)
    await ctx.close()
  }
  const fs = await import('node:fs')
  for (const f of ['_blog/paginas/index.html', 'links/index.html', 'i/index.html'])
    ok(!/===\s*'Até R\$ 500 mil'/.test(fs.readFileSync(f, 'utf8')), `${f}: corte duplicado fora de assets/regra-destino.js`)
}
await browser.close()
console.log(falhas.length ? 'FALHAS:\n' + falhas.join('\n') : 'TUDO OK')
process.exit(falhas.length ? 1 : 0)
