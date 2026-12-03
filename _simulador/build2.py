import re,glob,markdown
old=open('build.py').read()
ns={}; exec(old.split("page=head+body+js")[0],ns)
head,js1=ns['head'],ns['js']
base=re.search(r'^base="(.*)"$',old,re.M).group(1)
css='''<style>
#vsim:not([hidden]),#vart:not([hidden]){display:grid;grid-template-columns:minmax(0,1fr) minmax(0,560px);gap:28px;align-items:start}
.band:has(#vsim),.band:has(#vart){padding-top:24px}
.capa{position:sticky;top:104px;height:calc(100vh - 132px);min-height:520px;max-height:760px;border-radius:20px;overflow:hidden;display:flex;flex-direction:column;justify-content:flex-end;padding:clamp(24px,3.5vw,48px);background:linear-gradient(180deg,rgba(11,27,51,.05) 0%,rgba(11,27,51,.62) 50%,rgba(11,27,51,.95) 100%),url(/assets/fotos/casa-pedra.webp) 72% center/cover #0B1B33}
.capa h1,.capa p,.capa li,.capa .mi{color:#fff}.capa .mi{color:#E3C98F}.capa h1{font-size:clamp(30px,3.6vw,48px);margin:12px 0 14px}.capa ul{list-style:none;padding:0;margin:20px 0 0;display:grid;gap:10px;font-size:15px}.capa li{border-top:1px solid rgba(201,169,106,.45);padding-top:10px}
.capa.casal{background:linear-gradient(180deg,rgba(11,27,51,0) 38%,rgba(11,27,51,.72) 66%,rgba(11,27,51,.95) 100%),url(/assets/fotos/hero-casal.webp) 50% 20%/cover #0B1B33}.capa.casal h1{font-size:clamp(28px,3vw,40px)}
@media(max-width:940px){.capa.casal{min-height:560px;background-position:50% 0}#vsim:not([hidden]),#vart:not([hidden]){grid-template-columns:minmax(0,1fr);gap:20px}.capa{position:static;height:auto;min-height:420px;max-height:none}}
#vsim .col,#vart .col{margin:0;max-width:640px;width:100%;justify-self:center}
.col{max-width:640px;margin:0 auto;display:grid;grid-template-columns:minmax(0,1fr);gap:20px}.pn[hidden]{display:none!important}
.bar{display:grid;gap:5px;font-size:13px;color:var(--body)}.bar div{display:flex;justify-content:space-between;gap:10px}.bar b{color:var(--navy);white-space:nowrap}.bar i{display:block;height:12px;border-radius:6px;background:#C4C9D2}.bar.me i{background:var(--cob)}.bar.me span{font-weight:700;color:var(--navy)}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chips span{border:1px solid var(--line);border-radius:99px;padding:6px 12px;font-size:13px;color:var(--navy)}
svg{width:100%;height:auto}.amz{border:1px solid var(--ouro);background:#FBF6EA;border-radius:14px;padding:14px 16px;display:grid;gap:6px}.amz p{color:var(--navy);font-size:15px}.leia{display:flex;justify-content:space-between;gap:12px;padding:14px 0;border-bottom:1px solid var(--line);color:var(--navy);font-size:15px;text-decoration:none}.leia span{color:var(--cob)}.art h2{font-size:24px;margin:26px 0 10px}.art p,.art li{color:var(--body);margin-bottom:10px}.art ul,.art ol{padding-left:20px}
</style>'''
# motor de cálculo único para as duas páginas
core=js1[js1.index("const num="):js1.index("function prazos(){")]
core=core.replace("let ref=JSON.parse(JSON.stringify(REF));\n","")
core+=r'''function prazos(t,m){return m==='pre'?[12,24,36,48,60]:t==='res'?[60,120,180,240]:[60]}
const CAT={casa:'res',sobrado:'res',casacond:'res',apto:'res',cob:'res',sala:'com',consult:'com',loja:'com',terreno:'ter',terrcond:'ter',pj:'pj60'};
const LTV={res:.6,pj60:.6,com:.5,ter:.4};
const padrao=l=>l.includes(180)?180:60;
/* amortização extra: reduz o prazo mantendo a parcela. Em meses o resultado independe do IPCA. */
function amort(c,r,n,tab,quando){let s=c,k=0,pago=0;const P0=pmt(c,r,n),a=c/n;while(s>0.01&&k<n){k++;const j=s*r,am=Math.min(s,tab==='SAC'?a:P0-j);s-=am;pago+=j+am;if(s>0.01&&quando(k)){const e=Math.min(s,j+am);s-=e;pago+=e}}return{meses:k,pago}}
function cortes(q,x){const base=amort(q.c,x.r,x.n,q.s,()=>false),f=g=>{const y=amort(q.c,x.r,x.n,q.s,g);return{menos:base.meses-y.meses,meses:y.meses,eco:base.pago-y.pago}};
return{uma:[1,12,60].filter(m=>m<x.n).map(m=>({m,...f(k=>k===m)})),ano:f(k=>k%12===0)}}
function sim(q){const pre=q.m==='pre',r=pre?.0172:.0119,l=prazos(CAT[q.t],q.m),n=l.includes(q.n)?q.n:padrao(l),im=pre?0:Math.pow(1+IPCA/100,1/12)-1;
const o={imo:q.i,mip:PREM.mip,dfi:PREM.dfi,adm:PREM.adm},run=(m,x)=>crono(q.c,r,m,q.s,x,o),soma=L=>L.reduce((a,p)=>a+p.t,0);
const L=run(n,im),S=run(n,0),imp=iof(q.c,S),liq=q.c-imp-PREM.aval-q.c*PREM.reg;
return {pre,r,n,im,L,S,imp,liq,tot:soma(L),tot0:soma(S),cet:tir(liq,L),cet0:tir(liq,S),
prazos:l.map(m=>{const X=run(m,im),c=q.c-iof(q.c,run(m,0))-PREM.aval-q.c*PREM.reg;return{m,p1:X[0].t,tot:soma(X),cet:tir(c,X)}}),
linhas:REF[['pj60','com'].includes(CAT[q.t])?'pj':'pf'].map(([nm,t,m])=>{const p=m?pmt(q.c,t/100,m):q.c*t/100;return{nm,t,m,p,j:m?p*m-q.c:null}})}}
function destaque(q,x){const k=cortes(q,x),u=k.uma.find(y=>y.m===12)||k.uma[0];return `<span class="mi">Você decide o prazo</span><p><b>Antecipe 1 parcela no mês ${u.m} e termine cerca de ${u.menos} ${u.menos>1?'meses':'mês'} antes.</b></p><p>Com 1 parcela extra por ano, o prazo cai de ${x.n} para cerca de <b>${k.ano.meses} meses</b>.</p>`}
const aa=m=>P((Math.pow(1+m,12)-1)*100),am=m=>P(m*100)+' a.m.';
const kv=a=>a.map(([k,x])=>`<div class="kv"><span>${k}</span><b>${x}</b></div>`).join('');
const hash=q=>new URLSearchParams(q).toString();
function le(){const p=new URLSearchParams(location.hash.slice(1)),i=+p.get('i'),c=+p.get('c'),t=p.get('t');
if(!(t in CAT)||!(i>=1e6&&i<1e9)||!(c>=i*.3&&c<=Math.min(i*LTV[CAT[t]],25e6)))return null;
return{t,i,c,n:+p.get('n'),s:p.get('s')==='SAC'?'SAC':'Price',m:p.get('m')==='pre'?'pre':'pos'}}
const zap=(q,x)=>'https://wa.me/5512991346990?text='+encodeURIComponent(`Olá, fiz uma simulação no site da Souvrin.\nImóvel: ${R(q.i)}\nCrédito: ${R(q.c)}\n${x.pre?'Prefixada':'Pós (IPCA)'}, ${q.s}, ${x.n} meses\nPrimeira parcela estimada: ${R(x.L[0].t)}`);
function buscaIPCA(cb){const mes=(v,r)=>{IPCA=v;REFIPCA=r;cb()};
fetch('https://api.bcb.gov.br/dados/serie/bcdata.sgs.13522/dados/ultimos/1?formato=json').then(r=>r.json()).then(d=>mes(num(d[0].valor.replace('.',',')),d[0].data.slice(3)+', Banco Central'))
.catch(()=>fetch('https://brasilapi.com.br/api/taxas/v1').then(r=>r.json()).then(d=>{const x=d.find(t=>t.nome==='IPCA');if(x)mes(+x.valor,'BrasilAPI')}).catch(()=>{}));}
'''
form=ns['body'][ns['body'].index('<form'):ns['body'].index('</form>')+7]
op=lambda g,l:f'<optgroup label="{g}">'+''.join(f'<option value="{v}">{t}</option>' for v,t in l)+'</optgroup>'
sel='<select id="tipo">'+op('Residencial',[('casa','Casa'),('sobrado','Sobrado'),('casacond','Casa em condomínio'),('apto','Apartamento'),('cob','Cobertura')])+op('Comercial',[('sala','Sala ou conjunto comercial'),('consult','Consultório ou clínica'),('loja','Loja')])+op('Terreno',[('terreno','Terreno de rua (até 3 mil m²)'),('terrcond','Terreno em condomínio')])+op('Outros',[('pj','Imóvel residencial em nome de empresa'),('consulta','Galpão, prédio ou rural (sob consulta)')])+'</select>'
form=re.sub(r'<select id="tipo">.*?</select>',lambda m:sel,form,flags=re.S)
form=form.replace('<p class="err"','<label>Prazo<select id="n"></select></label>\n<p class="err"')
for a,b in [('>Sistema<','>Como pagar<'),('<option>Price</option>','<option value="Price">Parcela inicial menor (Price)</option>'),('<option>SAC</option>','<option value="SAC">Quitar o saldo mais rápido (SAC)</option>'),('>Taxa<select','>Tipo de taxa<select'),('Pós-fixada (IPCA)','Menor, corrigida pela inflação'),('>Prefixada<','>Fixa até o fim<'),('Valor do imóvel (mínimo R$ 1 milhão)','Valor do imóvel (a partir de R$ 1 milhão)')]:
    assert a in form,a; form=form.replace(a,b)
hdr=ns['body'][:ns['body'].index('<main')]
aviso='<p class="nt">A Souvrin não é instituição financeira: atua na originação e intermediação. Simulação prévia, sem valor de proposta. Taxas “a partir de” dependem de perfil, imóvel e instituição. O imóvel fica alienado fiduciariamente até a quitação e pode ser perdido em caso de inadimplência.</p>'
sim_view='''<div id="vsim"><div class="capa"><span class="mi">Simulador</span><h1>Liquidez sem vender o seu patrimônio</h1><p>Use o valor do seu imóvel a favor dos seus planos. Veja em segundos como a parcela pode ficar.</p><ul><li>Você segue morando ou usando o imóvel</li><li>Atendimento reservado e individual</li></ul></div>
<div class="col">'''+form+'''
<section class="pn" id="res" aria-live="polite"><div><span class="mi">Sua parcela começa em cerca de</span><div class="big" id="p1"></div></div>
<div class="chips" id="chips"></div><p class="nt" id="alerta"></p>
<div class="amz" id="amz"></div>

<div><h3>O mesmo valor, por mês, em outras opções</h3></div><div id="bars" style="display:grid;gap:14px"></div><p class="nt" id="nbar"></p>
<a class="btn cta" id="wa" target="_blank" rel="noopener">Agendar minha conversa reservada</a><a class="btn" id="ver">Conhecer minha proposta</a></section>
'''+'<div class="pn" id="consulta" hidden><p>Este tipo de imóvel é avaliado caso a caso.</p><a class="btn cta" target="_blank" rel="noopener" href="https://wa.me/5512991346990?text=Quero%20avaliar%20um%20im%C3%B3vel%20sob%20consulta">Falar com um especialista</a></div>'+aviso+'</div></div>'
md=open(glob.glob('*simulador-souvrin.md')[0]).read()
md=re.sub(r'^---.*?---\s*','',md,flags=re.S)
md=md.replace('são **estimativas da Souvrin**','são **estimativas da Souvrin**')
art_view='''<div id="vart"><div class="capa casal" role="img" aria-label="Casal em casa"><span class="mi">Sua proposta</span><h1>Existe uma forma de usar o patrimônio sem abrir mão dele</h1><p id="intro"></p></div>
<div class="col">
<section class="pn"><h2 style="font-size:24px">Como fica para você</h2><div id="resumo"></div><p>O imóvel continua com você, em uso, enquanto o crédito trabalha pelo seu objetivo: empresa, família, sucessão ou uma nova oportunidade.</p></section>
<section class="pn"><h2 style="font-size:24px">Você decide o prazo</h2><div class="amz" id="amz2"></div><div class="tb"><table id="tam"></table></div><p class="nt">Valores aproximados, sem contar a inflação. Valem as regras do contrato.</p></section>
<section class="pn"><h2 style="font-size:24px">A parcela em outras opções</h2><div id="tc2" style="display:grid;gap:14px"></div><p class="nt" id="nc"></p></section>
<section class="pn" id="sipca"><h2 style="font-size:24px">O que muda com o tempo</h2><p id="tempo"></p><div id="graf"></div></section>
<details><summary>Custos e condições em detalhe</summary><div class="adv"><div id="det"></div><div id="comp"></div><div class="tb"><table id="tp"></table></div><p class="nt" id="nipca"></p></div></details>
<details><summary>Como calculamos</summary><div class="adv art">'''+markdown.markdown(md)+'''</div></details>
<section class="pn"><h2 style="font-size:24px">Para entender antes de decidir</h2><div><a class="leia" href="https://www.souvrin.com.br/conteudo/home-equity-vale-a-pena/">Home equity vale a pena? Quando sim e quando não<span>→</span></a><a class="leia" href="https://www.souvrin.com.br/conteudo/como-funciona-credito-com-garantia-de-imovel-etapas/">O processo completo, etapa por etapa<span>→</span></a><a class="leia" href="https://www.souvrin.com.br/conteudo/documentos-credito-com-garantia-de-imovel/">Documentos necessários<span>→</span></a><a class="leia" href="https://www.souvrin.com.br/conteudo/avaliacao-do-imovel-estimar-valor/">Avaliação do imóvel: como estimar o valor<span>→</span></a><a class="leia" href="https://www.souvrin.com.br/conteudo/esteira-registro-em-cartorio/">Prazo do cartório para registrar a garantia<span>→</span></a></div></section>
<a class="btn cta" id="wa2" target="_blank" rel="noopener">Agendar minha conversa reservada</a><a class="btn" id="volta">Ajustar a simulação</a>'''+aviso+'</div></div>'
jsim=r'''const q0=le();if(q0){$('tipo').value=q0.t;$('imo').value=q0.i.toLocaleString('pt-BR');$('cred').value=q0.c.toLocaleString('pt-BR');$('tab').value=q0.s;$('mod').value=q0.m}
function listaPrazos(pref){const t=$('tipo').value,l=prazos(CAT[t]||'res',$('mod').value),v=l.includes(pref)?pref:padrao(l);$('n').innerHTML=l.map(m=>`<option value="${m}">${m} meses</option>`).join('');$('n').value=v}
listaPrazos(q0&&q0.n);
let atual;
function calc(){const t=$('tipo').value,i=num($('imo').value),c=num($('cred').value),cat=CAT[t],max=Math.min(i*(LTV[cat]||.5),25e6);$('rg').min=i*.3;$('rg').max=max;
$('consulta').hidden=!!cat;if(!cat){$('res').hidden=true;$('err').textContent='';return}
let e='';if(i<1e6)e='Atendemos imóveis a partir de R$ 1 milhão.';else if(i*.3>max)e='Para este valor de imóvel, desenhamos a estrutura sob consulta.';else if(c<i*.3-1||c>max)e='Para este imóvel, o crédito vai de '+R(i*.3)+' a '+R(max)+'.';
$('err').textContent=e;$('res').hidden=!!e;if(e)return;if(document.activeElement!==$('rg'))$('rg').value=c;
const q={t,i,c,n:+$('n').value,s:$('tab').value,m:$('mod').value},x=sim(q);atual=q;
$('p1').textContent=R(x.L[0].t);
$('chips').innerHTML=[x.n+' meses','juros a partir de '+P(x.r*100)+' ao mês'+(x.pre?'':' + IPCA'),'custo total estimado (CET) '+P(x.cet*100)+' ao mês'].map(s=>`<span>${s}</span>`).join('');
$('alerta').textContent=x.pre?'Taxa fixa do começo ao fim. Você continua usando o imóvel.':'A parcela acompanha a inflação (IPCA de '+P(IPCA)+' ao ano, referência '+REFIPCA+'). Você continua usando o imóvel.';
$('amz').innerHTML=destaque(q,x)+'<p class="nt">Valores aproximados. Valem as regras do contrato.</p>';
const b=[{nm:'Com garantia de imóvel',m:x.n,p:x.L[0].t,me:1},...x.linhas],M=Math.max(...b.map(l=>l.p));
$('bars').innerHTML=b.map(l=>`<div class="bar${l.me?' me':''}"><div><span>${l.nm} (${l.m?l.m+'x':'só os juros'})</span><b>${R(l.p)}</b></div><i style="width:${Math.max(3,l.p/M*100)}%"></i></div>`).join('');
$('nbar').textContent='Prazos diferentes. Prazo maior reduz a parcela e aumenta o custo total. Médias do Banco Central '+(['pj60','com'].includes(CAT[q.t])?'para empresas':'para pessoas físicas')+', outubro/2026.';
$('wa').href=zap(q,x);$('ver').href=VER+'#'+hash(q)}
$('f').addEventListener('change',e=>{if(e.target.id==='rg')return;if(['tipo','mod'].includes(e.target.id))listaPrazos(+$('n').value);if(['tipo','imo'].includes(e.target.id)){const i=num($('imo').value),mx=Math.min(i*(LTV[CAT[$('tipo').value]]||.5),25e6),v=num($('cred').value);if(i>=1e6&&i*.3<=mx)$('cred').value=Math.round(Math.min(mx,Math.max(i*.3,v))).toLocaleString('pt-BR')}if(['imo','cred'].includes(e.target.id))e.target.value=num(e.target.value).toLocaleString('pt-BR');calc()});
$('rg').addEventListener('input',()=>{const v=+$('rg').value;$('cred').value=v.toLocaleString('pt-BR');calc();$('rg').value=v});
'''
jart=r'''function grafVelho(x){const W=320,H=170,M=Math.max(...x.L.map(p=>p.t),...x.S.map(p=>p.t))*1.05;
const ln=(a,c)=>`<polyline fill="none" stroke="${c}" stroke-width="2.5" points="${a.map((p,k)=>(k/(a.length-1)*W).toFixed(1)+','+(H-p.t/M*H).toFixed(1)).join(' ')}"/>`;
return `<svg viewBox="0 -4 ${W} ${H+8}" role="img" aria-label="Parcela mês a mês, com e sem IPCA">${ln(x.S,'#9AA3B2')}${ln(x.L,'#8A6A2C')}<line x1="0" y1="${H}" x2="${W}" y2="${H}" stroke="#E8E4DC"/></svg><p class="nt"><b style="color:#8A6A2C">Com IPCA</b>: de ${R(x.L[0].t)} a ${R(x.L[x.n-1].t)} · <b style="color:#5F6B7C">Sem IPCA</b>: de ${R(x.S[0].t)} a ${R(x.S[x.n-1].t)} · mês 1 ao ${x.n}</p>`}
function graf(x){const W=320,H=160,n=x.n,ig=Math.pow(1+IPCA/100,1/12)-1,renda=x.L.map((p,k)=>x.L[0].t/0.3*Math.pow(1+ig,k)),parc=x.L.map(p=>p.t),M=Math.max(...renda,...parc)*1.06;
const pts=a=>a.map((v,k)=>(k/(n-1)*W).toFixed(1)+','+(H-v/M*H).toFixed(1)).join(' ');
return `<svg viewBox="0 -4 ${W} ${H+22}" role="img" aria-label="Ilustração: renda corrigida pela inflação e parcela ao longo do contrato"><polygon fill="#F3EBDA" points="0,${H} ${pts(parc)} ${W},${H}"/><polyline fill="none" stroke="#0B1B33" stroke-width="2.5" points="${pts(renda)}"/><polyline fill="none" stroke="#8A6A2C" stroke-width="2.5" points="${pts(parc)}"/><line x1="0" y1="${H}" x2="${W}" y2="${H}" stroke="#E8E4DC"/><text x="0" y="${H+14}" font-size="10" fill="#5F6B7C">hoje</text><text x="${W}" y="${H+14}" font-size="10" fill="#5F6B7C" text-anchor="end">mês ${n}</text></svg><p class="nt"><b style="color:#0B1B33">━ Sua renda</b>, se acompanhar a inflação<br><b style="color:#8A6A2C">━ Parcela</b>${x.pre?', com taxa fixa':', atualizada pelo IPCA'}<br>Ilustração, não é previsão de renda.</p>`}
function artigo(){const lido=le(),q=lido||{t:'casa',i:2e6,c:6e5,s:'Price',m:'pos'},x=sim(q);
$('intro').textContent=(lido?'Pensada a partir da sua simulação: ':'Um exemplo: ')+`${R(q.c)} com garantia de um imóvel de ${R(q.i)}.`;
$('resumo').innerHTML=kv([['Você recebe cerca de',R(x.liq)],['Começa pagando',R(x.L[0].t)+' por mês'],['Em até',x.n+' meses'],['Juros a partir de',P(x.r*100)+' ao mês'+(x.pre?'':' + IPCA')],['Custo total estimado (CET)',P(x.cet*100)+' ao mês']]);
const k=cortes(q,x);$('amz2').innerHTML=destaque(q,x);
$('tam').innerHTML='<tr><th>Se você antecipar</th><th>Termina antes</th><th>Economia</th></tr>'+k.uma.map(y=>`<tr><td>1 parcela no mês ${y.m}</td><td>${y.menos} ${y.menos>1?'meses':'mês'}</td><td>${R(y.eco)}</td></tr>`).join('')+`<tr><td>1 parcela por ano</td><td>${k.ano.menos} meses</td><td>${R(k.ano.eco)}</td></tr>`;
const op=[{nm:'Com garantia de imóvel',m:x.n,p:x.L[0].t,me:1},...x.linhas],topo=Math.max(...op.map(l=>l.p));
$('tc2').innerHTML=op.map(l=>`<div class="bar${l.me?' me':''}"><div><span>${l.nm} (${l.m?l.m+'x':'só os juros'})</span><b>${R(l.p)}</b></div><i style="width:${Math.max(3,l.p/topo*100)}%"></i></div>`).join('');
$('nc').textContent='Parcela mensal para o mesmo valor. Prazo maior reduz a parcela e aumenta o custo total. '+(['pj60','com'].includes(CAT[q.t])?'Médias do Banco Central para empresas, outubro/2026.':'Médias do Banco Central para pessoas físicas, outubro/2026.');
$('graf').innerHTML=graf(x);$('tempo').textContent=x.pre?'Com taxa fixa, a inflação não corrige a parcela. Se a sua renda crescer, ela passa a pesar menos no orçamento.':'A parcela é atualizada mês a mês pelo IPCA. Se a sua renda acompanhar a inflação, ela segue ocupando uma fatia parecida do orçamento. E você pode antecipar parcelas para encurtar o prazo.';
$('det').innerHTML=kv([['Última parcela estimada',R(x.L[x.n-1].t)],['CET ao ano',aa(x.cet)]].concat(x.pre?[]:[['CET sem inflação',aa(x.cet0)+' ao ano']]));
const j=x.L[0].a+x.L[0].j,dfi=q.i*PREM.dfi;
$('comp').innerHTML=kv([['Seguro de vida e invalidez (1ª parcela)',R(x.L[0].t-j-dfi-PREM.adm)],['Seguro do imóvel (mês)',R(dfi)],['Tarifa mensal',R(PREM.adm)],['IOF',R(x.imp)],['Avaliação do imóvel',R(PREM.aval)],['Registro em cartório',R(q.c*PREM.reg)]]);
$('tp').innerHTML='<tr><th>Prazo</th><th>1ª parcela</th></tr>'+x.prazos.map(p=>`<tr><td>${p.m}x</td><td>${R(p.p1)}</td></tr>`).join('');
$('nipca').textContent=(x.pre?'':'Inflação projetada de '+P(IPCA)+' ao ano ('+REFIPCA+'). ')+'Seguros, avaliação, cartório e tarifa são estimativas.';
$('wa2').href=zap(q,x);$('volta').href=SIM+(lido?'#'+hash(q):'')}
'''
def pagina(corpo,script,link=True):
    h=head.replace('</style></head>','[hidden]{display:none!important}\n</style>'+css+'</head>')
    if not link: h=h.replace('<link rel="stylesheet" href="/assets/site.css">','<style>'+base+'</style>')
    return h+hdr+'<main class="band hero-bg"><div class="wrap">'+corpo+'</div></main><script>\nconst $=i=>document.getElementById(i);\n'+core+script+'</script></body></html>'
ART='/conteudo/como-funciona-o-simulador-souvrin/'
open('simulador.html','w').write(pagina(sim_view,f"const VER='{ART}';\n"+jsim+"calc();buscaIPCA(calc);"))
h=pagina(art_view,"const SIM='/simulador/';\n"+jart+"artigo();buscaIPCA(artigo);")
h=h.replace('<title>Simulador de crédito com garantia de imóvel | SOUVRIN</title>','<title>Como funciona o simulador da Souvrin | SOUVRIN</title>').replace('href="https://www.souvrin.com.br/simulador/"',f'href="https://www.souvrin.com.br{ART}"')
open('artigo.html','w').write(h)
# prévia: as duas telas em um só arquivo
rota=r'''const VER='',SIM='';
'''+jsim+jart+r'''function rota(){const a=location.hash.startsWith('#a&');$('vsim').hidden=a;$('vart').hidden=!a;if(a){const h=location.hash;artigo()}else calc();scrollTo(0,0)}
'''
rota=rota.replace("$('ver').href=VER+'#'+hash(q)","$('ver').href='#a&'+hash(q)").replace("$('volta').href=SIM+(lido?'#'+hash(q):'')","$('volta').href='#'+hash(q)")
open('simulador-previa.html','w').write(pagina(sim_view+art_view,rota+"addEventListener('hashchange',rota);rota();",False))
