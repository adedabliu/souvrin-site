// Destino dos leads e CSS real no navegador. Rede simulada, dados fictícios: nada chega ao CRM.
// Uso: python3 -m http.server 8765 & PW=<playwright-core/index.mjs> node _blog/testes/destino.mjs   (OUT=pasta grava os prints)
import fs from 'node:fs'
const { chromium } = await import(process.env.PW || 'playwright-core')
const BASE = process.env.BASE || 'http://127.0.0.1:8765', OUT = process.env.OUT || ''
const REF = '/conteudo/home-equity-vale-a-pena/'
const posts = fs.readdirSync('_blog/posts').filter((f) => f.slice(0, 10) >= '2026-12-30').map((f) => ({ slug: f.slice(11, -3), obra: /^categoria: construcao$/m.test(fs.readFileSync('_blog/posts/' + f, 'utf8')) }))
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] })
const falhas = []; let n = 0
const ok = (c, m) => { n++; if (!c) falhas.push(m) }
// o que o servidor faz com a faixa: imóvel abaixo de R$ 1 milhão ou orçamento de construção até R$ 500 mil vão para a Shield
const servidor = (e) => e.faixa_orcamento ? (e.faixa_orcamento === 'Até R$ 500 mil' ? 'shield' : 'souvrin') : e.faixa_imovel ? (['Até R$ 1 milhão', 'Abaixo de R$ 1 milhão'].includes(e.faixa_imovel) ? 'shield' : 'souvrin') : 'sem destino'
async function nova(vp) {
  const ctx = await browser.newContext({ viewport: vp, reducedMotion: 'reduce' }), page = await ctx.newPage(), envios = [], erros = []
  await page.route('**/*', (r) => {
    const q = r.request(), u = new URL(q.url())
    if (u.hostname.endsWith('supabase.co')) {
      if (q.method() === 'POST') envios.push(JSON.parse(q.postData() || '{}'))
      return r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' }, body: JSON.stringify({ ok: true, valido: true, nome_exibicao: 'Parceiro Fictício', produtos: ['home_equity', 'sfi', 'construcao'] }) })
    }
    return u.hostname === '127.0.0.1' || u.protocol === 'data:' ? r.continue() : r.abort()
  })
  page.on('response', (r) => { if (r.url().startsWith(BASE) && r.status() >= 400) erros.push(r.status() + ' ' + r.url()) })
  page.on('pageerror', (e) => erros.push(String(e)))
  return { ctx, page, envios, erros }
}
const css = (page) => page.evaluate(async () => {
  await document.fonts.ready
  const g = (s, ps) => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e); return ps.map((p) => c[p]).join('|') }
  const f = ['fontFamily', 'fontSize', 'fontWeight', 'lineHeight', 'color']
  return { body: g('body', ['fontFamily', 'color', 'backgroundColor']), h1: g('main h1', ['fontFamily', 'fontWeight', 'color']), header: g('body>header', ['position', 'backgroundColor']), logo: g('header .logo img', ['width']),
    cta: g('header a.btn.cta', [...f, 'backgroundColor', 'borderRadius', 'padding']), rodape: g('footer', ['backgroundColor', 'color']), legal: g('footer .legal', f), fontes: [...document.fonts].filter((x) => x.status === 'loaded').map((x) => x.family).sort().filter((x, i, a) => a.indexOf(x) === i).join() }
})
const artigo = (page) => page.evaluate(() => ['.post', '.post .body p.resposta', '.post .body h2', '.post .body li', '.post .box', '.post .box .btn.cta', '.post .capa img', '.card'].map((s) => { const e = document.querySelector(s); if (!e) return s + ' ausente'; const c = getComputedStyle(e); return [s, c.fontFamily, c.fontSize, c.color, c.backgroundColor, c.maxWidth, c.borderRadius, c.padding].join('|') }).join('\n'))

for (const [tela, vp] of [['celular', { width: 390, height: 844 }], ['desktop', { width: 1440, height: 900 }]]) {
  // CSS contra o artigo antigo íntegro
  const r = await nova(vp); await r.page.goto(BASE + REF, { waitUntil: 'load' }); const base = await css(r.page), baseArt = await artigo(r.page)
  ok(base.fontes.includes('Jost') && base.fontes.includes('Manrope'), `${tela}: a referência não carregou as fontes (${base.fontes})`)
  if (OUT) await r.page.screenshot({ path: `${OUT}/referencia-${tela}.png`, fullPage: true }); await r.ctx.close()
  for (const [nome, url, art] of [['home', '/'], ['construcao', '/construcao/'], ['sobre', '/sobre/'], ...posts.map((p) => [p.slug, `/conteudo/${p.slug}/`, true])]) {
    const { ctx, page, erros } = await nova(vp); await page.goto(BASE + url, { waitUntil: 'load' }); const c = await css(page)
    for (const k in base) ok(c[k] === base[k], `${tela} ${nome}: CSS "${k}" difere da referência: ${c[k]} x ${base[k]}`)
    if (art) ok(await artigo(page) === baseArt, `${tela} ${nome}: CSS do artigo difere da referência`)
    ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${tela} ${nome}: rolagem lateral`)
    if (OUT) { // rola a página para carregar as imagens tardias antes do print
      await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 40)) } scrollTo(0, 0) }); await page.waitForTimeout(250)
      await page.screenshot({ path: `${OUT}/${nome}-${tela}.png`, fullPage: true }) }
    ok(!erros.length, `${tela} ${nome}: ${erros.join('; ')}`); await ctx.close()
  }
  // todo CTA de construção chega ao formulário em construção
  for (const url of ['/construcao/', ...posts.filter((p) => p.obra).map((p) => `/conteudo/${p.slug}/`)]) {
    const { ctx, page } = await nova(vp); await page.goto(BASE + url, { waitUntil: 'load' })
    const links = await page.$$eval('a[href*="#atendimento"]', (a) => a.map((x) => x.href)); ok(links.length >= 2, `${tela} ${url}: CTAs ausentes`)
    for (const l of new Set(links)) { await page.goto(l, { waitUntil: 'load' }); ok(await page.inputValue('#s-obj') === 'Crédito para construção', `${tela} ${url}: ${l} não abre em construção`) }
    await ctx.close()
  }
  // formulário da home
  const enviar = async (page) => { await page.fill('#s-nome', 'Lead Fictício'); await page.fill('#s-tel', '(12) 97777-2222'); await page.fill('#s-cid', 'São Paulo/SP'); await page.click('#f-sim button[type=submit]') }
  const casos = [['link', null, 'souvrin'], ...['De R$ 1 a 3 milhões', 'Até R$ 500 mil'].map((f) => ['obra', f, f.startsWith('Até') ? 'shield' : 'souvrin']), ...['De R$ 1 a 2 milhões', 'Abaixo de R$ 1 milhão'].map((f) => ['he', f, f.startsWith('Abaixo') ? 'shield' : 'souvrin'])]
  for (const [modo, faixa, destino] of casos) {
    const { ctx, page, envios } = await nova(vp), id = `${tela} home ${modo}/${faixa}`
    await page.goto(BASE + (modo === 'link' ? '/?objetivo=construcao#atendimento' : '/#atendimento'), { waitUntil: 'load' })
    if (modo === 'he') await page.selectOption('#s-imo', faixa)
    if (modo === 'obra') { await page.selectOption('#s-obj', 'Crédito para construção'); await page.selectOption('#s-orc', faixa) }
    ok(await page.isVisible('#s-imo') === (modo === 'he') && await page.isVisible('#s-orc') === (modo !== 'he'), `${id}: campos do formulário`)
    await enviar(page); ok(!envios.length && (await page.textContent('#s-err')).includes('autorização'), `${id}: enviou sem consentimento`)
    if (OUT && modo === 'link') await page.locator('#atendimento').screenshot({ path: `${OUT}/form-construcao-${tela}.png` })
    await page.check('#s-ok'); await page.click('#f-sim button[type=submit]'); await page.waitForSelector('#s-res h3')
    const e = envios[0]?.extras, txt = await page.textContent('#s-res')
    ok(envios.length === 1 && e.destino === destino, `${id}: destino ${JSON.stringify(e)}`)
    ok(txt.includes('Shield') === (destino === 'shield') && !!(await page.$('#wa-depois')) === (destino === 'souvrin'), `${id}: tela final`)
    if (modo === 'he') ok(e.faixa_imovel === faixa && servidor(e) === destino && !envios[0].pagina.includes('objetivo'), `${id}: home equity mudou`)
    else ok(!('faixa_imovel' in e) && servidor(e) === destino && e.objetivo === 'Crédito para construção' && envios[0].pagina.endsWith('/?objetivo=construcao'), `${id}: destino da construção ${JSON.stringify(envios[0])}`)
    if (OUT && modo === 'link') await page.locator('#atendimento').screenshot({ path: `${OUT}/form-construcao-enviado-${tela}.png` })
    await ctx.close()
  }
  // trilha do indicador: construção até R$ 500 mil vai para a Shield (regra única); home equity continua igual
  for (const [p, faixas] of [['obra', ['Até R$ 500 mil', 'De R$ 500 mil a R$ 1 milhão', 'De R$ 1 a 3 milhões', 'Acima de R$ 3 milhões', 'Prefiro falar na conversa']], ['he', ['Até R$ 1 milhão', 'De R$ 1 a 3 milhões']]]) for (const faixa of faixas) {
    const { ctx, page, envios } = await nova(vp), id = `${tela} indicador ${p}/${faixa}`
    await page.goto(`${BASE}/i/?c=${'x'.repeat(43)}&p=${p}`, { waitUntil: 'load' })
    await page.fill('#nome', 'Lead Fictício'); await page.click('#cont')
    for (let k = 0; k < 2; k++) await page.locator('.op button').first().click()
    await page.fill('#cidade', 'São Paulo/SP'); await page.click('#cont')
    await page.fill('#tel', '(12) 97777-2222'); await page.check('#okc'); await page.click('#cont')
    await page.click(`.op button:has-text("${faixa}")`); const shield = (p === 'he' && faixa === 'Até R$ 1 milhão') || (p === 'obra' && faixa === 'Até R$ 500 mil')
    await page.waitForSelector(shield ? 'h1:has-text("Obrigado")' : '#go')
    const corpo = await page.textContent('body main, body'); ok(envios.length === 1 && (await page.locator('.ex').first().textContent()).includes('Shield') === shield, `${id}: tela final`)
    if (OUT && p === 'obra' && faixa === 'Até R$ 500 mil') await page.screenshot({ path: `${OUT}/indicador-obra-faixa-baixa-${tela}.png` })
    await ctx.close()
  }
}
await browser.close()
console.log(falhas.length ? `FALHAS (${falhas.length} de ${n}):\n` + falhas.join('\n') : `destino e CSS no navegador: ok (${n} verificações)`)
process.exit(falhas.length ? 1 : 0)
