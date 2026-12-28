# Plano do blog da Souvrin (/conteudo/)

Mesma cadência, fluxo de revisão (D-012) e regras de conteúdo do blog da Shield
(`adedabliu/shield-site/_blog/PLANO.md`). Diferenças:

## Conteúdo espelhado com a Shield (decisão do Andrew, 26/11/2026)

- Cada pauta publicada na Shield gera também um post na Souvrin, **no mesmo dia, com texto adaptado**:
  título, primeiro parágrafo, intertítulos, exemplos e chamadas reescritos para o público e a voz da Souvrin
  (patrimônio, liquidez, discrição, operações maiores). Mesma pesquisa e mesmos números com fonte.
- Nunca copiar o texto da Shield: conteúdo duplicado entre domínios faz o Google ignorar um dos dois.
- Palavra-chave principal pode ser a mesma; o slug e o título devem ser diferentes.
- Temas que não cabem na Souvrin (consórcio, cartas contempladas, temas locais de São José dos Campos)
  ficam só na Shield.

## Diferenças técnicas

- Domínio: https://www.souvrin.com.br. Páginas de intenção (pilares): `/emprestimo-com-garantia-de-imovel/` (pilar principal do tema, no ar desde 17/12/2026), `/emprestimo-com-garantia-de-imovel-sao-paulo/` (pilar local SP, a partir de 18/12/2026) e `/capital-de-giro-com-garantia-de-imovel/` (pilar PJ, na fila). A página `/construcao/` é a pilar da frente de construção: todo artigo de construção linka para ela. Cada pilar tem palavra-chave própria, cluster de artigos que linka para ela e links entre pilares; nenhuma pilar nova entra sem cluster. As categorias do blog apontam para o simulador da home (`/#simulador`). O simulador de cálculo fica em `/simulador/` (código em `_simulador/`).
- Links internos dos posts: `/#simulador`, `/#duvidas` e outros posts em `/conteudo/slug/`.
- Assinatura: "Equipe Souvrin". Rodapé legal: Souvrin como consultoria e intermediação.
