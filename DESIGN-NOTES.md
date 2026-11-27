# Direção de arte — PULSO / Service Desk Insights

## Briefing

**Produto:** ferramenta local para transformar exportações CSV de chamados em uma leitura operacional rápida.

**Público:** analistas de suporte, service desk, infraestrutura, operações e pessoas que precisam apresentar tendências sem implantar uma plataforma de BI.

**Tarefa principal:** entender rapidamente o tamanho da fila, o cumprimento do SLA demonstrativo e a concentração de demanda.

## Conceito visual: caderno editorial de dados

A interface deve parecer uma página de análise publicada, não um painel administrativo. A hierarquia é editorial: manchete grande, contexto de corte, linha de indicadores e análises organizadas em uma grade de relatório. A tipografia serifada dá personalidade ao título; a monoespaçada aparece apenas em etiquetas técnicas.

Essa linguagem contrasta deliberadamente com o Armazém 07, que utiliza referências industriais e registro operacional. PULSO adota uma composição editorial, mais contemplativa e orientada à leitura de dados.

## Referências e método

1. **Figma Make** — https://www.figma.com/pt-br/make/ — referência de processo para transformar briefing e contexto em uma proposta visual iterável antes de codificar.
2. **Skillteca** — https://www.skillteca.com.br/ — referência metodológica para detalhar hierarquia, composição, tipografia, responsividade e intenção dos componentes de frontend.
3. **Figma Community / Make** — https://www.figma.com/pt-br/comunidade/make — referência adicional para explorar abordagens visuais e prototipagem a partir do contexto do produto.

As referências orientam o processo. Nenhuma tela, marca, código, ilustração ou asset proprietário foi copiado ou incorporado.

## Sistema visual

- **Papel (`#F4F0E8`):** fundo principal com caráter de papel editorial.
- **Tinta (`#211D2B`):** texto, títulos e estrutura com alto contraste.
- **Ameixa (`#56366F`):** identidade e barras principais de distribuição.
- **Lima (`#C9E65A`):** destaque de segunda camada e identificação de recortes.
- **Coral (`#D96750`):** alerta para leitura de atenção, não como decoração.
- **Superfície (`#FFFDF9`):** áreas de análise e agrupamento dos gráficos.

**Tipografia:** Georgia para a manchete e títulos editoriais; pilha system-ui para leitura; Consolas/SF Mono para metadados e pequenas etiquetas. Não há download de fontes nem dependências de rede.

## Grid e hierarquia

- Cabeçalho de publicação com marca compacta e identificação da edição.
- Abertura assimétrica em duas colunas: manchete/explicação e carimbo temporal.
- Quatro indicadores em uma faixa horizontal dividida por linhas, sem cartões flutuantes.
- Seção de análise em matriz 2 × 2 com barras horizontais comparáveis.
- Mobile reorganiza abertura, indicadores em duas colunas e análises em coluna única.

## Componentes e conteúdo visual

- Marca tipográfica com um pequeno selo circular; sem logotipo externo.
- Indicadores de volume, backlog, SLA e mediana de resolução.
- Barras horizontais de categoria, prioridade, equipe e canal.
- Carimbo de data/hora para explicitar o recorte dos dados.
- Sem imagens de banco, ícones decorativos ou ilustrações desnecessárias: o próprio dado é o elemento visual principal.

## Microinterações e acessibilidade

A saída é um relatório estático, portanto não há animações essenciais nem interações que dependam de JavaScript. Há link para pular ao conteúdo, títulos semânticos, rótulos textuais para os gráficos, contraste, layout responsivo e suporte a `prefers-reduced-motion`.

## Responsividade

- **Desktop (≥ 900 px):** abertura assimétrica, indicadores em quatro colunas e análises em 2 × 2.
- **Tablet (600–899 px):** mantém a abertura em duas zonas quando houver espaço; análises continuam 2 × 2 e a tipografia reduz progressivamente.
- **Mobile (≤ 760 px):** abertura em uma coluna, indicadores em 2 × 2 e análises em coluna única.
- **Mobile estreito (≤ 420 px):** manchete e valores reduzem sem overflow horizontal; cabeçalho permite quebra.

## Validação visual

A implementação inclui breakpoints e estados de relatório sem dados por recorte. A inspeção visual real por screenshot em desktop e mobile não foi executada neste ambiente; essa validação permanece pendente e não é declarada como aprovada.
