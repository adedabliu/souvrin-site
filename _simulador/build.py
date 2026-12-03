head='''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Simulador de crédito com garantia de imóvel | SOUVRIN</title>
<meta name="description" content="Simule Price ou SAC, taxa prefixada ou IPCA, veja o efeito da inflação na parcela e uma estimativa de CET. Imóveis a partir de R$ 1 milhão.">
<link rel="canonical" href="https://www.souvrin.com.br/simulador/">
<link rel="stylesheet" href="/assets/site.css">
<style>
.sg{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:20px;margin-top:40px;align-items:start}@media(max-width:860px){.sg{grid-template-columns:minmax(0,1fr)}}
.pn{background:#fff;border:1px solid var(--line);border-radius:20px;padding:clamp(20px,3vw,32px);display:grid;grid-template-columns:minmax(0,1fr);gap:18px;min-width:0}
.pn input,.pn select{width:100%;min-width:0}.pn input[type=range]{padding:0;border:0;accent-color:var(--cob)}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media(max-width:420px){.duo{grid-template-columns:1fr}}
.big{font:400 clamp(34px,5vw,50px)/1.1 Jost,sans-serif;color:var(--navy)}
.kv{display:flex;justify-content:space-between;gap:14px;border-bottom:1px solid var(--line);padding:9px 0;font-size:14.5px;color:var(--body)}.kv b{color:var(--navy);text-align:right}
.tb{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:13.5px}th,td{padding:10px 6px;border-bottom:1px solid var(--line);text-align:right;color:var(--body)}th:first-child,td:first-child{text-align:left}th{color:var(--navy)}
td input{width:78px!important;min-height:36px;padding:0 6px}
@media(max-width:520px){#tp,#tipca{font-size:12px}#tp th,#tp td,#tipca th,#tipca td{padding:8px 3px}#tc{font-size:12px}#tc th,#tc td{padding:8px 3px}#tc td input{width:52px!important;padding:0 4px;font-size:12px}#cmp{padding:18px 12px}}
.nt{font-size:12.5px;color:var(--aco)}.err{min-height:0}
summary{font-size:16px}.adv{display:grid;gap:12px;padding:0 20px 20px}
</style></head><body>
'''
body='''<header><div class="hd"><a class="logo" href="/" aria-label="Souvrin"><img src="https://www.souvrin.com.br/assets/logo-300.webp" width="130" height="15" alt="SOUVRIN"></a><a class="btn" href="/#atendimento">Agendar conversa</a></div></header>
<main class="band hero-bg"><div class="wrap">
<div class="head"><div class="orn"><i></i></div><span class="mi">Simulador</span><h1 style="font-size:clamp(32px,4.4vw,54px);margin-top:14px">Veja o crédito antes de decidir</h1>
<p class="lead">Simulação prévia, sem valor de proposta. As condições reais podem ser melhores ou piores após a análise de crédito e do imóvel. <a href="/conteudo/como-funciona-o-simulador-souvrin/">Entenda o cálculo</a>.</p></div>
<div class="sg">
<form class="pn" id="f" onsubmit="return false">
<label>Tipo de imóvel<select id="tipo"><option value="res">Residencial em nome de pessoa física</option><option value="pj60">Imóvel em nome de empresa (residencial)</option><option value="com">Comercial (sala, loja, consultório)</option><option value="ter">Terreno urbano (até 3 mil m²)</option></select></label>
<label>Valor do imóvel (mínimo R$ 1 milhão)<input id="imo" inputmode="numeric" value="2.000.000"></label>
<label>Crédito desejado<input id="cred" inputmode="numeric" value="600.000"></label>
<input type="range" id="rg" min="100000" step="10000" aria-label="Ajustar crédito">
<div class="duo"><label>Sistema<select id="tab"><option>Price</option><option>SAC</option></select></label>
<label>Taxa<select id="mod"><option value="pos">Pós-fixada (IPCA)</option><option value="pre">Prefixada</option></select></label></div>
<p class="err" id="err" role="alert"></p>
</form>
<section class="pn" id="res" aria-live="polite">
<div><span class="mi">Primeira parcela estimada</span><div class="big" id="p1"></div><p class="nt">Com seguros e tarifa.</p></div>
<div id="kvs"></div>
<div><h3>O que compõe o CET</h3><div id="comp"></div></div>
<div><h3>Outros prazos</h3><div class="tb"><table id="tp"></table></div></div>
<div id="bipca"><h3>Quanto o IPCA pesa</h3><div class="tb"><table id="tipca"></table></div><p class="nt" id="nipca"></p></div>
<a class="btn cta" id="wa" target="_blank" rel="noopener">Agendar minha conversa reservada</a>
</section></div>
<section class="pn" style="margin-top:20px" id="cmp"><h2 style="font-size:30px">Comparado a outras linhas de crédito</h2>
<p class="nt">Mesmo valor de crédito. Linhas pessoais: médias do Banco Central em outubro de 2026. Linhas de empresa: referências de mercado, sem data oficial.</p>
<div class="tb"><table id="tc"></table></div><p class="nt" id="nc"></p></section>
<p class="nt" style="margin-top:24px">A Souvrin não é instituição financeira: atua na originação e intermediação. Taxas “a partir de” dependem de perfil, imóvel e instituição. Crédito sujeito a análise e avaliação. O imóvel fica alienado fiduciariamente até a quitação e pode ser perdido em caso de inadimplência.</p>
</div></main>
'''
js=r'''<script>
const $=i=>document.getElementById(i);
const num=v=>parseFloat(String(v).replace(/[^\d,]/g,'').replace(',','.'))||0;
const R=v=>v.toLocaleString('pt-BR',{style:'currency',currency:'BRL',maximumFractionDigits:0});
const P=(v,d=2)=>v.toLocaleString('pt-BR',{minimumFractionDigits:d,maximumFractionDigits:d})+'%';
const PREM={aval:3500,reg:.01,mip:.0003,dfi:.00005,adm:25};
let IPCA=4.63,REFIPCA='outubro/2026';
const pmt=(s,r,n)=>r?s*r/(1-Math.pow(1+r,-n)):s/n;
/* saldo corrigido pelo IPCA antes dos juros e da amortização de cada mês */
function crono(v,r,n,tab,im,o){let s=v,L=[];for(let k=1;k<=n;k++){s*=1+im;const j=s*r,rest=n-k+1;const a=tab==='SAC'?s/rest:pmt(s,r,rest)-j;const seg=s*o.mip+o.imo*o.dfi+o.adm;L.push({a,j,t:a+j+seg});s-=a}return L}
function iof(v,L){return v*0.0038+L.reduce((x,p,i)=>x+p.a*0.000082*Math.min((i+1)*30,365),0)}
function tir(liq,L){let a=0,b=1;for(let i=0;i<80;i++){const m=(a+b)/2;const vp=L.reduce((x,p,k)=>x+p.t/Math.pow(1+m,k+1),0);vp>liq?a=m:b=m}return a}
const REF={pf:[['Crédito pessoal sem consignação',6.54,36],['Cheque especial',7.42,0],['Cartão rotativo',15.19,0]],pj:[['Capital de giro até 365 dias',1.89,12],['Capital de giro acima de 365 dias',1.79,36],['Cheque especial PJ',13.68,0]]};
function prazos(){const pre=$('mod').value==='pre',res=$('tipo').value==='res';return pre?[12,24,36,48,60]:res?[60,120,180,240]:[60]}
function calc(){
const imo=num($('imo').value),ltv={res:.6,pj60:.6,com:.5,ter:.4}[$('tipo').value],max=Math.min(imo*ltv,3e6);$('rg').max=max;let v=num($('cred').value);
let e='';
if(imo<1e6)e='Atendemos imóveis a partir de R$ 1 milhão.';else if(v<100000||v>max)e='O crédito deve ficar entre R$ 100 mil e '+R(max)+' ('+ltv*100+'% do imóvel, limitado a R$ 3 milhões).';$('err').textContent=e;$('res').hidden=$('cmp').hidden=!!e;if(e)return;$('rg').value=v;
const pre=$('mod').value==='pre',r=pre?.0172:.0119,l=prazos(),n=pre?60:l.length>1?180:60,tab=$('tab').value,ia=pre?0:IPCA/100,im=Math.pow(1+ia,1/12)-1;
const o={imo,mip:PREM.mip,dfi:PREM.dfi,adm:PREM.adm};
const L=crono(v,r,n,tab,im,o),S=crono(v,r,n,tab,0,o);
const imp=iof(v,S),custos=imp+PREM.aval+v*PREM.reg,liq=v-custos;
const cet=tir(liq,L),cet0=tir(liq,S),tot=L.reduce((x,p)=>x+p.t,0),tot0=S.reduce((x,p)=>x+p.t,0),ult=L[n-1].t;
const aa=m=>P((Math.pow(1+m,12)-1)*100);
$('p1').textContent=R(L[0].t);
$('kvs').innerHTML=[['Prazo de referência',n+' meses'],['Juros a partir de',P(r*100)+' a.m.'+(pre?'':' + IPCA')],['Última parcela'+(pre?'':' (com IPCA)'),R(ult)],['Total pago no prazo',R(tot)],['Valor líquido estimado',R(liq)],['CET estimado'+(pre?'':' com IPCA'),P(cet*100)+' a.m. · '+aa(cet)+' a.a.']].concat(pre?[]:[['CET sem IPCA',P(cet0*100)+' a.m. · '+aa(cet0)+' a.a.']]).map(([k,x])=>`<div class="kv"><span>${k}</span><b>${x}</b></div>`).join('');
const juros=L[0].a+L[0].j,sm=(L[0].t-juros-PREM.adm-imo*PREM.dfi);
const kv=a=>a.map(([k,x])=>`<div class="kv"><span>${k}</span><b>${x}</b></div>`).join('');
$('comp').innerHTML=kv([['Amortização e juros (1ª parcela)',R(juros)],['Seguro morte/invalidez ('+P(PREM.mip*100,3)+' a.m. do saldo)',R(sm)],['Seguro do imóvel ('+P(PREM.dfi*100,3)+' a.m. do valor)',R(imo*PREM.dfi)],['Tarifa de administração mensal',R(PREM.adm)],['IOF',R(imp)],['Avaliação do imóvel',R(PREM.aval)],['Registro e cartório ('+P(PREM.reg*100,1)+')',R(v*PREM.reg)]].concat(pre?[]:[['IPCA projetado ('+REFIPCA+')',P(IPCA)+' a.a.']]))+'<p class="nt">Seguros, avaliação, cartório e tarifa são estimativas: o valor final vem na proposta da instituição.</p>';
$('tp').innerHTML='<tr><th>Prazo</th><th>1ª parcela</th><th>Total pago</th><th>CET a.m.</th></tr>'+l.map(m=>{const X=crono(v,r,m,tab,im,o),c=v-iof(v,crono(v,r,m,tab,0,o))-PREM.aval-v*PREM.reg;return `<tr><td>${m===n?'<b>'+m+'x</b>':m+'x'}</td><td>${R(X[0].t)}</td><td>${R(X.reduce((a,p)=>a+p.t,0))}</td><td>${P(tir(c,X)*100)}</td></tr>`}).join('');
$('bipca').hidden=pre;
const ms=[...new Set([1,12,60,n].filter(m=>m<=n))];
$('tipca').innerHTML='<tr><th>Parcela</th><th>Sem IPCA</th><th>Com IPCA</th><th>Diferença</th></tr>'+ms.map(m=>`<tr><td>${m}ª</td><td>${R(S[m-1].t)}</td><td>${R(L[m-1].t)}</td><td>${R(L[m-1].t-S[m-1].t)}</td></tr>`).join('')+`<tr><td>Total</td><td>${R(tot0)}</td><td>${R(tot)}</td><td>${R(tot-tot0)}</td></tr>`;
$('nipca').textContent=pre?'Na prefixada o IPCA não altera a parcela.':'Projeção com IPCA constante de '+P(ia*100)+' ao ano. O índice real varia a cada mês, para cima ou para baixo.';
const linhas=REF[$('tipo').value==='pj60'||$('tipo').value==='com'?'pj':'pf'];
$('tc').innerHTML='<tr><th>Linha</th><th>% a.m.</th><th>Por mês</th><th>Juros no prazo</th></tr>'+`<tr><td><b>Garantia de imóvel</b> (${n}x)</td><td>${P(r*100)}${pre?'':' + IPCA'}</td><td><b>${R(L[0].t)}</b></td><td>${R(tot-v)}*</td></tr>`+linhas.map(([nm,t,m])=>{const q=m?pmt(v,t/100,m):v*t/100;return `<tr><td>${nm}${m?` (${m}x)`:' (só juros)'}</td><td>${P(t)}</td><td>${R(q)}</td><td>${m?R(q*m-v):'não amortiza'}</td></tr>`}).join('');
$('nc').textContent='*Inclui juros, correção, seguros e tarifa. Prazo longo reduz a parcela, mas pode aumentar o total pago: compare as duas colunas.';
$('wa').href='https://wa.me/5512991346990?text='+encodeURIComponent(`Olá, fiz uma simulação no site da Souvrin.\nImóvel: ${R(imo)}\nCrédito: ${R(v)}\n${pre?'Prefixada':'Pós (IPCA)'}, ${tab}, ${n} meses\nPrimeira parcela estimada: ${R(L[0].t)}`);
}
$('f').addEventListener('input',e=>{if(e.target.id==='rg')$('cred').value=(+e.target.value).toLocaleString('pt-BR')});
$('f').addEventListener('change',e=>{if(['imo','cred'].includes(e.target.id))e.target.value=num(e.target.value).toLocaleString('pt-BR');calc()});
$('rg').addEventListener('input',calc);
calc();
const mes=d=>{IPCA=d.v;REFIPCA=d.r;calc()};
fetch('https://api.bcb.gov.br/dados/serie/bcdata.sgs.13522/dados/ultimos/1?formato=json').then(r=>r.json()).then(d=>mes({v:num(d[0].valor.replace('.',',')),r:d[0].data.slice(3)+', Banco Central'}))
.catch(()=>fetch('https://brasilapi.com.br/api/taxas/v1').then(r=>r.json()).then(d=>{const x=d.find(t=>t.nome==='IPCA');if(x)mes({v:+x.valor,r:'BrasilAPI'})}).catch(()=>{}));
</script></body></html>'''
page=head+body+js
open('simulador.html','w').write(page)
css=open('/home/claude/ref/site-min.css').read() if False else ''
base=":root{--navy:#0B1B33;--ouro:#C9A96A;--cob:#8A6A2C;--ala:#FAF9F6;--line:#E8E4DC;--borda:#D4C5A9;--aco:#5F6B7C;--body:#3F4F66}*{box-sizing:border-box;margin:0}body{font-family:Manrope,system-ui,sans-serif;background:var(--ala);color:var(--navy);line-height:1.6}h1,h2,h3{font-family:Jost,system-ui,sans-serif;font-weight:400;line-height:1.15}p{color:var(--body)}a{color:inherit}img{max-width:100%}.wrap{max-width:1100px;margin:0 auto}.band{padding:56px 18px}.head{text-align:center;max-width:720px;margin:0 auto}.head p{margin-top:16px}.mi{font-size:12px;font-weight:600;letter-spacing:.3em;text-transform:uppercase;color:var(--cob)}.hd{max-width:1100px;margin:0 auto;padding:16px 18px;display:flex;justify-content:space-between;align-items:center}.logo img{width:130px}.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 20px;border-radius:12px;border:1px solid var(--borda);font-size:12px;text-transform:uppercase;text-decoration:none}.btn.cta{background:var(--navy);color:#fff}label{display:grid;gap:8px;font-size:12px;font-weight:600;letter-spacing:.12em;text-transform:uppercase}label[hidden],[hidden]{display:none!important}input,select{font:400 14px Manrope,system-ui,sans-serif;text-transform:none;letter-spacing:0;min-height:48px;padding:0 12px;border:1px solid #9A8A6C;border-radius:12px;background:#fff;color:var(--navy)}details{border:1px solid var(--line);border-radius:14px}summary{padding:16px 20px;cursor:pointer}.err{color:#A3242B;font-weight:600}"
prev=page.replace('<link rel="stylesheet" href="/assets/site.css">','<style>'+base+'</style>')
open('simulador-previa.html','w').write(prev)
open('simulador.html','w').write(page.replace('</style></head>','[hidden]{display:none!important}\n</style></head>'))
