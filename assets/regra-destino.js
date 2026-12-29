/* Regra única de destino dos leads do site (home e bio). Souvrin atende; abaixo do corte vai para a Shield.
   Home equity: imóvel abaixo de R$ 1 milhão. Construção: orçamento (lote e obra) até R$ 500 mil.
   Quem decide de fato é o servidor (CRM); esta regra só escolhe o texto e o botão da tela final. */
(function(){
 var OBRA='Crédito para construção',CORTE_OBRA='Até R$ 500 mil',CORTE_IMOVEL=['Abaixo de R$ 1 milhão','Até R$ 1 milhão'];
 window.SouvrinRegra={OBRA:OBRA,CORTE_OBRA:CORTE_OBRA,CORTE_IMOVEL:CORTE_IMOVEL,
  destino:function(e){
   if(e.objetivo===OBRA)return e.faixa_orcamento===CORTE_OBRA?'shield':'souvrin';
   return CORTE_IMOVEL.indexOf(e.faixa_imovel)>=0?'shield':'souvrin'}};
})();
