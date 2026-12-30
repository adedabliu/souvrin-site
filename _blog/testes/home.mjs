// Home e página de cartas no navegador, contra um artigo antigo íntegro. Rede simulada: nada chega ao CRM.
// Uso: python3 -m http.server 8765 & PW=<playwright-core/index.mjs> node _blog/testes/home.mjs   (OUT=pasta grava os prints)
const { chromium } = await import(process.env.PW || 'playwright-core')
const BASE = process.env.BASE || 'http://127.0.0.1:8765', OUT = process.env.OUT || ''
const REF = '/conteudo/home-equity-vale-a-pena/'
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] })
const falhas = []; let n = 0
const ok = (c, m) => { n++; if (!c) falhas.push(m) }
async function nova(viewport) {
  const ctx = await browser.newContext({ viewport, reducedMotion: 'reduce' }), page = await ctx.newPage(), envios = [], erros = []
  await page.route('**/*', (r) => {
    const q = r.request(), u = new URL(q.url())
    if (u.hostname.endsWith('supabase.co')) {
      if (q.method() === 'POST') envios.push(JSON.parse(q.postData() || '{}'))
      return r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' }, body: '{"ok":true}' })
    }
    return u.hostname === '127.0.0.1' || u.protocol === 'data:' ? r.continue() : r.abort()
  })
  page.on('response', (r) => { if (r.url().startsWith(BASE) && r.status() >= 400) erros.push(r.status() + ' ' + r.url()) })
  page.on('pageerror', (e) => erros.push(String(e)))
  return { ctx, page, envios, erros }
}
const visual = (page) => page.evaluate(async () => {
  await document.fonts.ready
  const g = (s, ps) => { const e = document.querySelector(s); if (!e) return 'ausente'; const c = getComputedStyle(e); return ps.map((p) => c[p]).join('|') }
  const f = ['fontFamily', 'fontSize', 'fontWeight', 'lineHeight', 'color'], logo = document.querySelector('header .logo img')
  return { folha: document.querySelector('link[rel=stylesheet]').href, corpo: g('body', ['fontFamily', 'color', 'backgroundColor']), titulo: g('main h1', ['fontFamily', 'fontWeight', 'color']),
    cabecalho: g('body>header', ['position', 'backgroundColor']), logo: `${logo.naturalWidth > 0}|${logo.currentSrc}|${g('header .logo img', ['width', 'height'])}`,
    menu: [...document.querySelectorAll('#nav a')].map((a) => a.textContent).join() + '|' + g('#menu', ['display', ...f]) + '|' + g('#nav', ['display']),
    cta: g('header a.btn.cta', [...f, 'backgroundColor', 'borderRadius', 'padding']), rodape: g('footer', ['backgroundColor', 'color']) + document.querySelector('footer').innerText.replace('atua na originação, consultoria', 'atua na consultoria'),
    fontes: [...new Set([...document.fonts].filter((x) => x.status === 'loaded').map((x) => x.family))].sort().join() }
})
async function print(page, nome) {
  if (!OUT) return
  await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 40)) } scrollTo(0, 0) })
  await page.waitForTimeout(300); await page.screenshot({ path: `${OUT}/${nome}.png` }); await page.screenshot({ path: `${OUT}/${nome}-inteira.png`, fullPage: true })
}
for (const [tela, vp] of [['celular', { width: 390, height: 844 }], ['desktop', { width: 1440, height: 900 }]]) {
  const r = await nova(vp); await r.page.goto(BASE + REF, { waitUntil: 'load' }); const base = await visual(r.page)
  ok(base.fontes.includes('Jost') && base.fontes.includes('Manrope') && base.logo.startsWith('true'), `${tela}: a referência não está íntegra (${base.fontes}; ${base.logo})`)
  await print(r.page, `referencia-${tela}`); await r.ctx.close()
  for (const [nome, url] of [['home', '/'], ['carta-contemplada', '/carta-contemplada/']]) {
    const { ctx, page, erros } = await nova(vp); await page.goto(BASE + url, { waitUntil: 'load' }); const v = await visual(page)
    for (const k in base) ok(v[k] === base[k], `${tela} ${nome}: "${k}" difere da referência: ${v[k]} x ${base[k]}`)
    ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${tela} ${nome}: rolagem lateral`)
    if (nome === 'home') {
      ok(await page.evaluate(() => document.querySelector('.retrato img').naturalWidth > 0), `${tela}: capa não carregou`)
      ok(await page.isVisible('.hero .btn.cta'), `${tela}: CTA da capa ausente`)
    }
    await print(page, `${nome}-${tela}`)
    if (tela === 'celular') { await page.click('#menu'); ok(await page.isVisible('#nav a'), `${nome}: o menu não abre no celular`) }
    ok(!erros.length, `${tela} ${nome}: ${erros.join('; ')}`); await ctx.close()
  }
  for (const [modo, faixa] of [...['De R$ 500 mil a R$ 1 milhão', 'De R$ 1 a 3 milhões', 'Acima de R$ 3 milhões', 'Até R$ 500 mil', 'Prefiro falar na conversa'].map((f) => ['obra', f]), ['he', 'De R$ 1 a 2 milhões'], ['he', 'Abaixo de R$ 1 milhão']]) {
    const { ctx, page, envios } = await nova(vp), id = `${tela} formulário ${modo}/${faixa}`, shield = ['Abaixo de R$ 1 milhão', 'Até R$ 500 mil'].includes(faixa)
    await page.goto(BASE + '/', { waitUntil: 'load' })
    if (modo === 'obra') { await page.click('text=Começar por aqui →'); await page.waitForURL('**/?objetivo=construcao#atendimento'); ok(await page.inputValue('#s-obj') === 'Crédito para construção' && !(await page.isVisible('#s-imo')) && await page.isVisible('#s-orc'), `${id}: não abriu em construção`)
      ok(await page.inputValue('#s-orc') !== 'Até R$ 500 mil', `${id}: faixa da Shield veio pré-selecionada`)
      await page.waitForTimeout(400)
      ok(await page.evaluate(() => document.querySelector('#s-nome').parentElement.getBoundingClientRect().top >= document.querySelector('body>header').getBoundingClientRect().bottom), `${id}: o cabeçalho cobre o campo de nome`)
      if (OUT && faixa === 'De R$ 500 mil a R$ 1 milhão') { await page.setViewportSize({ width: vp.width, height: 1500 }); await page.evaluate(() => document.querySelector('#atendimento').scrollIntoView()); await page.waitForTimeout(400); await page.screenshot({ path: `${OUT}/form-construcao-${tela}.png` }); await page.setViewportSize(vp) }
      await page.selectOption('#s-orc', faixa) } else await page.selectOption('#s-imo', faixa)
    await page.fill('#s-nome', 'Lead Fictício'); await page.fill('#s-tel', '(12) 97777-2222'); await page.fill('#s-cid', 'São Paulo/SP')
    await page.click('#f-sim button[type=submit]'); ok(!envios.length, `${id}: enviou sem consentimento`)
    await page.check('#s-ok'); await page.click('#f-sim button[type=submit]'); await page.waitForSelector('#s-res h3')
    const e = envios[0]?.extras || {}, txt = await page.textContent('#s-res')
    ok(envios.length === 1 && e.destino === (shield ? 'shield' : 'souvrin') && txt.includes('Shield') === shield, `${id}: destino ${JSON.stringify(e)}`)
    ok(modo === 'obra' ? !('faixa_imovel' in e) && e.faixa_orcamento === faixa && envios[0].pagina.endsWith('/?objetivo=construcao') : e.faixa_imovel === faixa && !('faixa_orcamento' in e), `${id}: dados ${JSON.stringify(envios[0])}`)
    await ctx.close()
  }
}
await browser.close()
console.log(falhas.length ? falhas.join('\n') : `home no navegador: ${n} verificações ok`)
process.exit(falhas.length ? 1 : 0)
