// Confere que a parcela exibida no simulador é a mesma gravada no CRM (arredondamento de reais). Uso: node _simulador/teste-valor-exibido.js (extrai o script de simulador/index.html)
const fs=require('fs');let src=fs.readFileSync('/tmp/sim.js','utf8');
src=src.split('const $=i=>document.getElementById(i);')[1].split('function buscaIPCA')[0];
const R=null;
const fn=new Function(src.replace(/const R=.*\n/,"const R=v=>v.toLocaleString('pt-BR',{style:'currency',currency:'BRL',maximumFractionDigits:0});\n")+"\nconst x=sim({t:'apto',i:2000000,c:600000,n:180,s:'Price',m:'pos'});return {exibido:R(x.L[0].t),guardado:Math.round(x.L[0].t*100)/100,r:x.r,cet:x.cet}");
const o=fn();console.log(o, o.exibido.replace(/\s/g,' '), Math.round(o.guardado));
