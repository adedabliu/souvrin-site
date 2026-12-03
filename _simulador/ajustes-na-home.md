# Ajustes na home

## 1. Formulário: mínimo de R$ 1 milhão
Substituir o campo `s-imo` por:

```html
<label>Valor aproximado do imóvel (mínimo R$ 1 milhão)<select id="s-imo"><option>De R$ 1 a 2 milhões</option><option>De R$ 2 a 5 milhões</option><option>De R$ 5 a 10 milhões</option><option>Acima de R$ 10 milhões</option></select></label>
```

## 2. Link para o simulador (menu)
```html
<a href="/simulador/">Simulador</a>
```

## 3. "Para quem atendemos"
- H2: Ter patrimônio não deveria obrigar você a escolher entre liquidez e&nbsp;rentabilidade.
- Parágrafo: Na hora de levantar capital, o mercado costuma empurrar quem tem bens para dois extremos: vender ativos fora de hora ou pagar juros de quem não tem garantias. Estruturamos crédito inteligente&nbsp;para:
- Card: Capital de giro, expansão ou aquisição de sede própria usando seus imóveis como garantia — com prazos alongados e taxas muito abaixo do crédito&nbsp;tradicional.

## Publicação
- simulador.html -> simulador/index.html
- artigo -> _blog/posts/ (conferir o cabeçalho com o formato do build.py) e rodar `python3 _blog/build.py`
