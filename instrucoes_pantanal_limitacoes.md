# Instruções para desenvolvimento da plataforma web — Cabeceiras do Pantanal

## 1. Objetivo e escopo

Desenvolva uma plataforma web interativa, em português brasileiro, para consultar e analisar a dinâmica histórica da cobertura e uso da terra e do vigor das pastagens nos imóveis rurais cadastrados no Cadastro Ambiental Rural (CAR) localizados nas cabeceiras do Pantanal.

A plataforma deverá permitir análises gerais da área de estudo e análises individualizadas dos imóveis, disponibilizando mapas, gráficos, indicadores, tabelas e downloads para uso em análises técnicas posteriores.

**As cabeceiras do Pantanal constituem uma única área de estudo.** Não criar filtros para diferentes cabeceiras, subdivisões fictícias ou páginas independentes por cabeceira. Municípios e biomas são recortes espaciais dentro dessa área de estudo.

O site deverá ser compatível com GitHub Pages (`github.io`), funcionar sem servidor de aplicação e utilizar HTML, CSS e JavaScript. Utilize o arquivo `pantanal_prototipo_limitacoes.html`, caso esteja disponível, como referência de funcionalidades e identidade visual, mas reorganize a navegação conforme este documento.

**Não implementar gerador de relatórios**, seleção de seções de relatório, relatório automático, impressão de relatório ou exportação consolidada em PDF. O objetivo é que o usuário possa baixar individualmente os produtos e utilizá-los posteriormente em seus próprios relatórios.

## 2. Arquitetura e navegação

A página inicial deve ser uma abertura institucional, e não o painel de análise geral. O visitante escolhe qual caminho deseja seguir.

```mermaid
flowchart TD
    A[Início: Cabeceiras do Pantanal] --> B[Análise geral]
    A --> C[Análise individual por CAR]
    B --> D[Área de estudo completa]
    B --> E[Recortes por município e bioma]
    B --> F[Mapas, gráficos e tabela de CARs]
    F --> C
    C --> G[Busca e seleção do CAR]
    G --> H[Caracterização e análise histórica]
    H --> I[Comparação com contexto territorial]
    B --> J[Downloads individuais]
    C --> J
    A --> K[Metodologia e fontes]
```

Menu fixo ou acessível em todas as páginas: **Início | Análise geral | Consulta por CAR | Downloads | Metodologia**. Destacar a página ativa. O logotipo ou título institucional deve levar à página inicial. Disponibilizar retorno ao início sem recarregar toda a aplicação, quando possível. Permitir abrir diretamente a página de um CAR por URL com seu identificador, mantendo o site compatível com hospedagem estática.

## 3. Página inicial — abertura

A abertura deve apresentar o projeto, explicar brevemente o propósito da plataforma e oferecer dois caminhos claramente separados. Evitar iniciar com excesso de números, filtros e gráficos.

### 3.1. Elementos da abertura

- Cabeçalho com título **Cabeceiras do Pantanal**, espaço reservado para logotipos institucionais e menu de navegação. Não inventar instituições, financiadores ou marcas.
- Seção de destaque com título sugerido: **Monitoramento territorial das cabeceiras do Pantanal**.
- Texto introdutório sugerido: “Explore a dinâmica da cobertura e uso da terra e do vigor das pastagens nas cabeceiras do Pantanal. Consulte informações históricas da região e dos imóveis rurais cadastrados, visualize mudanças espaciais e temporais e acesse os dados para download.”
- Mapa de localização da área de estudo, se houver geometria real disponível, ou imagem de fundo autorizada com créditos. Não utilizar um mapa fictício como representação geográfica real.
- Dois cartões grandes, lado a lado em desktop e empilhados em dispositivos móveis. Ambos devem ter igual destaque visual.

| Cartão | Conteúdo | Botão |
|---|---|---|
| Análise geral | Explore as cabeceiras do Pantanal como um todo ou por município e bioma. Consulte indicadores, séries temporais, mudanças de uso e vigor. | Acessar análise geral |
| Análise individual por CAR | Localize um imóvel rural pelo código do CAR ou pelo mapa e consulte seu histórico, composição e contexto regional. | Consultar um CAR |

- Abaixo dos cartões, opcionalmente apresentar até quatro indicadores sintéticos da base real: área de estudo, número de CARs, municípios abrangidos e período disponível. Se não houver dados reais, omitir ou identificar como demonstração.
- Rodapé com fontes dos dados, informações do projeto, créditos, data de atualização e acesso à metodologia.

### 3.2. Esquema visual de referência

```text
┌──────────────────────────────────────────────────────────────┐
│ LOGO    Cabeceiras do Pantanal          Início | Análises ...│
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  MONITORAMENTO TERRITORIAL             Mapa de localização   │
│  DAS CABECEIRAS DO PANTANAL            da área de estudo     │
│  Texto breve de apresentação                                 │
│                                                              │
├──────────────────────────────┬───────────────────────────────┤
│ ANÁLISE GERAL                │ ANÁLISE INDIVIDUAL POR CAR   │
│ Cabeceiras, municípios       │ Caracterização e histórico   │
│ e biomas                     │ do imóvel rural              │
│ [Acessar análise geral]      │ [Consultar um CAR]           │
├──────────────────────────────┴───────────────────────────────┤
│ Sobre os dados | Metodologia | Créditos                     │
└──────────────────────────────────────────────────────────────┘
```

## 4. Página de análise geral

### 4.1. Filtros

Apresentar filtros integrados para município (todos ou específico), bioma (todos ou específico), ano inicial, ano final, ano de referência dos mapas/indicadores e unidade de apresentação (ha ou %). Popular opções com os dados disponíveis, e não com uma lista fixa inventada. A seleção conjunta de município e bioma deve representar a interseção espacial dos recortes. Permitir limpar filtros. Por padrão, apresentar toda a área de estudo disponível e o último ano válido para os indicadores atuais.

Se existirem dados completos para a região e para os CARs, incluir seletor de abrangência: “Toda a área de estudo” ou “Somente áreas dos CARs”. Se só existirem dados recortados aos CARs, apresentar explicitamente “Áreas dos CARs nas cabeceiras” e não oferecer uma opção fictícia de cobertura integral.

Todos os gráficos, indicadores, mapas, tabelas e arquivos baixados devem responder aos filtros pertinentes. Exibir permanentemente o recorte e o período ativos. Quando não houver dados, apresentar mensagem de ausência de informação, distinguindo de valor zero.

### 4.2. Indicadores e mapa

Organizar cartões compactos no topo, com área analisada (ha), número de CARs distintos, área de vegetação nativa, área de pastagem, área de agricultura, proporção de pastagens de baixo vigor e, quando calculável, área com melhoria/redução do vigor. Indicar ano de referência, denominador e variação em relação ao ano inicial quando aplicável. Não misturar contagem de imóveis com área espacial.

O mapa deve ocupar uma área de destaque, com legenda dinâmica, zoom, enquadramento do recorte e identificação ao clicar. Camadas previstas: limite das cabeceiras, municípios, biomas, limites dos CARs, cobertura e uso da terra anual, vigor anual, transições de uso e mudanças de vigor, quando disponíveis. Incluir mapa de fundo autorizado com atribuição e controles de opacidade. Ao clicar em um CAR, mostrar código, área e botão para abrir sua análise individual. Disponibilizar seleção do ano e comparação de dois anos (mapas sincronizados ou controle deslizante).

### 4.3. Gráficos e análises de uso e cobertura da terra

| Produto | Visualização | Conteúdo |
|---|---|---|
| Composição no ano de referência | Barras horizontais | Área e proporção por classe |
| Evolução histórica | Áreas ou barras empilhadas | Composição por ano; alternar ha e % |
| Evolução de classes selecionadas | Linhas | Tendências de vegetação nativa, pastagem, agricultura e demais classes |
| Ganhos, perdas e saldo | Barras divergentes | Comparação espacial entre ano inicial e final; saldo em ha |
| Matriz de transição | Mapa de calor ou tabela | Classe de origem × classe de destino; permanência na diagonal |
| Fluxos de transição | Sankey | Principais origens e destinos, com permanência opcional |
| Conversões anuais de vegetação nativa | Barras empilhadas | Áreas que passaram a usos antrópicos entre anos consecutivos, por destino |

Permitir legenda oficial detalhada e agrupamento simplificado documentado, sem misturar códigos ou duplicar áreas entre classes hierárquicas. Ganhos e perdas devem decorrer de cruzamento espacial, não de simples subtração de totais anuais. A diferença de totais indica apenas saldo líquido. Conversões anuais acumuladas representam eventos e podem incluir reconversões em anos distintos.

### 4.4. Gráficos e análises de vigor das pastagens

Usar as classes baixo, médio e alto vigor, seguindo a legenda do produto efetivamente utilizado. Manter a mesma correspondência de cores em todo o site.

| Produto | Visualização | Conteúdo |
|---|---|---|
| Distribuição histórica do vigor | Barras empilhadas | Classes por ano, em hectares ou % |
| Evolução das classes | Linhas | Série anual de baixo, médio e alto vigor |
| Matriz de transição de vigor | Matriz 3 × 3 | Origem × destino nas áreas de pastagem com vigor válido nos dois anos |
| Balanço das mudanças de vigor | Barras horizontais | Melhoria, estabilidade e redução da classe de vigor |
| Dinâmica da área de pastagem | Barras ou tabela | Novas pastagens, pastagens mantidas nos dois anos e áreas que deixaram de ser pastagem |
| Persistência de baixo vigor | Mapa de frequência e gráfico por faixas | Percentual de anos válidos em que a área apresentou baixo vigor, se houver dados espaciais |

Para as mudanças de vigor, comparar apenas pixels de pastagem com classificação válida nos dois anos extremos. Isso não garante que tenham permanecido como pastagem em todos os anos intermediários. Se for produzida uma análise de persistência contínua, tratá-la como produto separado. Não considerar entrada ou saída da classe pastagem como melhoria ou redução do vigor.

### 4.5. Comparação territorial e distribuição entre imóveis

Criar seção com comparação entre municípios e outra entre biomas, sempre dentro das cabeceiras e respeitando a abrangência dos dados. Utilizar barras horizontais para área de pastagem e vegetação nativa, barras empilhadas para vigor, barras para conversões e mudança de vigor e, opcionalmente, boxplots para distribuição da proporção de baixo vigor entre os CARs. Permitir ordenação por área ou percentual, com identificação do denominador. Comparações regionais agregadas devem utilizar soma de áreas e não média simples de percentuais dos imóveis; boxplots representam a distribuição por imóvel e devem ser identificados como tal.

Incluir gráfico de dispersão (opcional): eixo X = proporção de vegetação nativa no CAR, eixo Y = proporção de baixo vigor entre pastagens válidas, tamanho do círculo proporcional à área do imóvel, cor por município ou bioma. Cada ponto deve permitir identificar e acessar o CAR, sem classificação automática de risco ambiental.

Disponibilizar tabela de CARs pesquisável, paginada, ordenável e exportável, com código, municípios/biomas de interseção, área analisada, áreas de classes principais e indicadores de vigor. Mostrar ausência de informação quando não houver pastagem válida. A tabela deve permitir abrir a análise individual.

## 5. Página de análise individual por CAR

### 5.1. Seleção e caracterização

Ao abrir a página sem um CAR definido, apresentar uma tela de busca, não um imóvel arbitrariamente selecionado. Permitir pesquisa pelo código completo ou parcial, seleção a partir de resultados filtrados por município/bioma e seleção geográfica no mapa. Exibir mensagem caso nenhum código seja encontrado.

Após selecionar o CAR, apresentar código, município(s), bioma(s), área total cadastrada (se disponível), área intersectada com as cabeceiras, percentual inserido na área de estudo e indicadores atuais de uso e vigor. Identificar claramente o recorte analisado. Disponibilizar dados do imóvel inteiro somente quando existirem. Por padrão, analisar a porção do imóvel dentro das cabeceiras. Não exibir nome, CPF ou outros dados pessoais do proprietário.

### 5.2. Mapas e gráficos

Apresentar mapa do imóvel com enquadramento automático, limite em destaque, cobertura e uso da terra, vigor e produtos derivados disponíveis. Incluir comparação lado a lado entre os anos selecionados, com zoom e deslocamento sincronizados, legendas compatíveis e exportação individual dos mapas.

Reutilizar os componentes gráficos da análise geral, agora filtrados pelo CAR: composição atual, histórico de uso, ganhos/perdas, matriz e fluxos de transição, histórico de vigor, matriz 3 × 3, balanço de mudanças e conversões anuais de vegetação nativa. Disponibilizar mapas e estatísticas de frequência de baixo vigor, vigor predominante e persistência das pastagens somente quando as trajetórias espaciais estiverem disponíveis. Na frequência, usar número de anos com baixo vigor dividido pelo número de anos com pastagem e vigor válido, apresentando a quantidade de anos observados.

### 5.3. Contexto regional

Comparar o imóvel selecionado com o(s) município(s), o(s) bioma(s) e a área de estudo das cabeceiras. Usar barras empilhadas para a distribuição do vigor e barras horizontais para indicadores de vegetação nativa, pastagem e agricultura. Usar o mesmo ano, os mesmos critérios e denominadores equivalentes. Se o imóvel cruzar mais de um município ou bioma, mostrar cada recorte identificado ou explicitar a agregação adotada; não atribuir toda a área do imóvel a cada território. Deixar claro se a referência regional representa toda a região ou somente áreas de CARs. Incluir no comparativo o próprio CAR, se fizer parte da base regional, e informar esse critério.

## 6. Downloads e exportação

Cada gráfico e tabela deve ter botão de download do CSV dos dados efetivamente apresentados. Cada gráfico deve ser exportável como PNG de alta resolução e, quando viável, SVG vetorial. Cada mapa deve ser exportável como PNG de alta resolução com título, legenda, escala, orientação, fonte, ano(s) e identificação do recorte; manter os elementos cartográficos adequados ao mapa exportado. Se a biblioteca ou o provedor de mapa de fundo impedir captura por CORS/licença, utilizar apenas camadas exportáveis ou informar a limitação, sem gerar arquivos vazios.

A central de downloads deverá organizar os arquivos consolidados disponíveis: séries anuais de uso e vigor, estatísticas por CAR e por recortes territoriais, matrizes e outros produtos processados, limites em GeoJSON/KML e rasters GeoTIFF, se existentes. Não oferecer download de arquivos que não foram fornecidos ou gerados. Incluir metadados e tamanho dos arquivos quando conhecido.

Padronizar nomes dos arquivos com produto, identificador do recorte/CAR, ano ou intervalo e unidade. CSV em UTF-8, com cabeçalhos claros, código de CAR como texto, áreas em hectares e percentuais em escala 0–100. Documentar separador e convenção decimal. Gráficos exportados devem conservar legendas, títulos, cores e filtros; evitar capturas de tela com menus e botões. Não criar botão de gerar relatório.

## 7. Dados, cálculos e metodologia

Antes da implementação real, inspecionar os arquivos fornecidos, campos, identificadores, geometrias, coleções, resolução e anos disponíveis para cada produto. Não presumir que uso da terra e vigor têm a mesma série temporal. Criar filtros específicos quando necessário e restringir análises conjuntas a anos compatíveis. Não inventar estatísticas ou fontes.

Estruturas sugeridas (adaptar aos arquivos reais):

| Base | Campos ou conteúdo mínimo |
|---|---|
| `cars` | `car_id`, área total, área na área de estudo, metadados cadastrais permitidos |
| `limites` | Geometrias reais de cabeceiras, municípios, biomas e CARs |
| `uso_anual` | Tipo e ID do recorte, ano, classe, área em ha |
| `vigor_anual` | Tipo e ID do recorte, ano, classe, área em ha, área válida, área sem informação |
| `transicao_uso` | Recorte, ano inicial, ano final, classe origem, classe destino, área em ha |
| `transicao_vigor` | Recorte, anos comparados, vigor origem/destino, área em ha |
| `persistencia` | Recorte, período, indicador, área em ha ou produto espacial |
| `metadados` | Fonte, coleção, versão, resolução, período, legenda, data de processamento e regras |

Utilizar uma chave territorial consistente. Para imóveis que intersectam municípios ou biomas, calcular a área nas respectivas interseções espaciais; permitir filtros combinados sem duplicação. Para totais territoriais de CARs, tratar sobreposições por união espacial ou procedimento equivalente documentado. Não somar diretamente áreas sobrepostas. Usar áreas calculadas em projeção adequada ou método geodésico, e evitar calcular hectares diretamente em graus.

Percentual de uso = área da classe / área do recorte × 100; registrar explicitamente área sem informação. Percentual de vigor = área da classe de vigor / área total de pastagem com vigor válido × 100. Percentual de mudança de vigor = área de cada tipo de mudança / área comum de pastagem com vigor válido nos dois anos × 100. Denominador zero deve resultar em “não aplicável”. Preservar precisão interna e arredondar apenas na interface. Verificar totais, saldos e margens das matrizes.

**Limitação dos insumos:** se existirem apenas CSVs com totais anuais, implementar composição, séries, saldos líquidos e comparações possíveis. Não reconstruir transições, ganhos/perdas espaciais, persistência ou mapas temáticos com totais agregados. Esses produtos exigem rasters anuais, trajetórias por pixel ou resultados de cruzamento espacial previamente calculados. Se houver apenas transições para determinados pares de anos, restringir os seletores a pares disponíveis.

A página Metodologia deve informar fonte MapBiomas, coleção e versão de cada produto, resolução espacial, período, legenda, unidades, abrangência, procedimentos de agregação, dados ausentes, limitações e incertezas de classificação, com links de referência após confirmação. Ressaltar que baixo vigor não equivale automaticamente à degradação da pastagem e que o CAR não constitui prova de propriedade ou regularidade ambiental. Verificar autorização para publicação de dados cadastrais e geometrias; não incluir credenciais ou dados pessoais no repositório público.


### 7.1. Limitações do vigor e uso responsável (obrigatório)

**O que o vigor representa.** O produto Condição de Vigor do MapBiomas classifica as pastagens em baixo, médio e alto vigor vegetativo. É um indicador indireto da condição da vegetação, derivado de séries temporais de índices espectrais. Não mede diretamente a degradação, a fertilidade do solo, a composição botânica, a produção de forragem ou a capacidade de suporte animal.

**Degradação biológica.** Está associada à perda da capacidade produtiva do solo, à redução da cobertura vegetal e ao aumento da exposição do solo. O vigor apresenta maior correspondência com essas manifestações da degradação biológica. A exposição do solo é um sinal, não um diagnóstico isolado; a condição do solo e as causas precisam ser verificadas.

**Degradação agronômica (ou agrícola).** Caracteriza-se pela redução da participação de plantas forrageiras e pelo aumento de plantas daninhas ou outras espécies não forrageiras. A competição pode reduzir a oferta de forragem enquanto a cobertura e a biomassa vegetal permanecem elevadas. Arbustos e invasoras podem manter ou elevar o sinal espectral e resultar em médio ou alto vigor, mesmo em pastagens agronomicamente degradadas. Os dois tipos de degradação podem coexistir.

**Outros fatores e escala de observação.** Precipitação, seca, alagamento, sazonalidade, espécies vegetais, manejo do pastejo e intervenções na pastagem podem influenciar a resposta espectral. A documentação da Coleção 11 informa o uso de séries mensais de EVI do MODIS MOD13Q1, de resolução nominal de 250 m, embora o produto seja distribuído na grade de 30 m. A grade de saída não equivale à resolução original do sinal de vigor; áreas pequenas e pixels mistos requerem cautela. Confirmar coleção, resolução e metodologia dos arquivos efetivamente utilizados.

**Regras de interpretação e linguagem:**

- Não converter baixo, médio ou alto vigor em classes ou níveis de degradação.
- Não interpretar alto vigor como ausência de degradação nem baixo vigor como confirmação de degradação.
- Não interpretar aumento de vigor como recuperação comprovada ou redução de vigor como degradação comprovada.
- Não usar vigor isoladamente para estimar área degradada, produtividade forrageira, lotação, regularidade ambiental ou classificar imóveis como degradados.
- Utilizar os mapas e séries para caracterizar condições vegetativas e priorizar verificações de campo, com informações complementares sobre solo, cobertura, forrageiras, plantas daninhas e manejo.

### 7.2. Incertezas no cálculo das áreas por polígonos

**Área vetorial e área raster.** O limite cadastral é uma geometria vetorial, enquanto os mapas temáticos são representados por células. Um pixel pode cruzar a borda de um polígono e ser incluído pelo centro, incluído por qualquer interseção ou ponderado pela fração coberta, conforme o algoritmo. Isso pode produzir diferenças entre a soma das áreas mapeadas e a área geométrica do mesmo recorte.

**Fatores adicionais.** Projeção cartográfica, cálculo da área real do pixel, escala de processamento, alinhamento e reamostragem da grade, máscaras sem dados e arredondamento também podem afetar os valores. Máscaras e diferenças de recorte devem ser identificadas separadamente. Sobreposições de CARs podem causar dupla contagem quando agregadas sem união espacial.

**Como interpretar.** A magnitude da diferença não é fixa nem necessariamente pequena. Polígonos pequenos, estreitos ou com perímetros irregulares podem ser mais sensíveis. A ponderação pela fração de pixel reduz o efeito de borda, mas não aumenta a resolução temática nem elimina as incertezas de classificação. Não atribuir divergências grandes automaticamente à resolução: verificar a geometria, os dados e o procedimento de extração.

**Regras de implementação e controle de qualidade:**

- Distinguir área cadastral declarada (se fornecida), área geométrica do imóvel, área geométrica da interseção com as cabeceiras e área raster mapeada no mesmo recorte; não comparar extensões diferentes como se fossem iguais.
- Registrar área válida, área sem informação e diferença de fechamento (área raster total, incluindo sem informação quando mensurável, menos área vetorial do mesmo recorte), em ha e percentual da área vetorial. Quando não for possível medir a área sem dados, sinalizar a cobertura incompleta em vez de atribuir toda a diferença à borda.
- Documentar projeção, resolução/grade, método de inclusão ou ponderação de pixels e método de cálculo da área. Preferir ponderação pela fração de interseção quando tecnicamente viável; usar área real do pixel e reamostragem apropriada a dados categóricos (por exemplo, vizinho mais próximo quando necessária). Não supor que todo pixel tenha exatamente 900 m² em qualquer projeção.
- Não ajustar os totais à força para igualar a área vetorial, não inventar tolerância universal e não distribuir diferenças entre classes. Definir tolerâncias de controle justificadas pelo método e sinalizar divergências que exigem investigação. Não publicar métricas não calculadas.

### 7.3. Comunicação das limitações na interface e nos downloads

Inserir um aviso visível na abertura, mantendo os dois caminhos de análise. Nas páginas de análise geral e consulta por CAR, mostrar um aviso persistente antes dos indicadores e gráficos, com link ou botão para a metodologia. Não esconder a ressalva apenas em tooltip. Repetir uma nota curta nas visualizações de vigor e de transições, inclusive nas imagens exportadas. A central de downloads deve apresentar as mesmas orientações e disponibilizar metadados ou README junto aos dados, sem alterar silenciosamente o esquema dos CSVs. Não criar relatórios automáticos.

Textos sugeridos para os avisos:

> **Vigor:** O vigor vegetativo não é um diagnóstico de degradação. Tem relação mais próxima com os sinais de degradação biológica, como a exposição do solo. Plantas daninhas e arbustos podem manter ou elevar o vigor espectral, mesmo quando a produção de forragem diminui.

> **Áreas:** As áreas estimadas a partir de imagens raster podem diferir da área vetorial do CAR ou de outros recortes, devido à resolução, ao alinhamento da grade e ao tratamento dos pixels de borda. A diferença pode ser proporcionalmente maior em polígonos pequenos ou irregulares.

### 7.4. Referências técnicas verificadas

- [MapBiomas Brasil. Condição de vigor da pastagem, Coleção 11.](https://brasil.mapbiomas.org/iniciativas-e-produtos/cobertura-e-uso-da-terra/pastagem/condicao-de-vigor/)
- [MapBiomas Brasil. Condição de vigor da pastagem no Brasil em 2024. Factsheet, 2025, p. 6.](https://brasil.mapbiomas.org/wp-content/uploads/sites/4/2025/12/2025_-Factsheet_Pastagem_09.11-1.pdf#page=7)
- [DIAS-FILHO, M. B. Degradação de pastagens: função das plantas daninhas. Belém: Embrapa Amazônia Oriental, 2024. Documentos 492.](https://www.infoteca.cnptia.embrapa.br/handle/doc/1164829?locale=pt_BR)
- [NASA. MODIS/Terra Vegetation Indices 16-Day L3 Global 250m SIN Grid V061.](https://doi.org/10.5067/MODIS/MOD13Q1.061)
- [GDAL. Raster zonal statistics: inclusão e ponderação dos pixels.](https://gdal.org/en/stable/programs/gdal_raster_zonal_stats.html)
- [Esri. How zonal statistics tools work.](https://doc.esri.com/en/arcgis-pro/latest/tool-reference/spatial-analyst/how-zonal-statistics-works.html)
- [Google. Statistics of an Image Region.](https://developers.google.com/earth-engine/guides/reducers_reduce_region?hl=pt-BR)

## 8. Identidade visual e experiência de uso

Adotar estilo científico, institucional e clean. Fundo claro, verde-escuro como cor de identidade (ex.: `#17493E`), cinzas neutros, tipografia legível (Inter, Montserrat ou fonte de sistema), bordas discretas e espaçamento consistente. Usar paleta oficial da coleção MapBiomas para mapas e classes de uso; para vigor, seguir a legenda oficial, com alternativa provisória baixo = vermelho/alaranjado, médio = amarelo, alto = verde, sempre com rótulos. Para mudanças, diferenciar melhoria, estabilidade e redução com cores e texto. Não depender apenas de cor para comunicar valores. Evitar excesso de animações, gradientes e elementos decorativos.

Organizar dashboards em seções com títulos, subtítulos explicativos e unidades. Em desktop, usar dois gráficos por linha quando legíveis; em celular, empilhar. Manter filtros acessíveis, incluir tooltips com ano, classe, área e percentual e permitir destacar ou ocultar séries. Fornecer estados de carregamento, erro, ausência de dados e orientação de uso. Garantir contraste, navegação por teclado e rótulos acessíveis.

## 9. Implementação técnica para GitHub Pages

Sugestão: HTML semântico, CSS responsivo, JavaScript modular, Leaflet para mapas (ou biblioteca equivalente) e Plotly.js para gráficos interativos, matrizes e Sankey. A escolha pode ser adaptada à infraestrutura disponível. Documentar versões e dependências. Usar caminhos relativos para funcionar também em `usuario.github.io/repositorio/`. Não depender de backend, chaves secretas ou processamento espacial pesado no navegador.

```text
pantanal-monitoramento/
├── index.html            # Abertura institucional
├── analise-geral.html    # Dashboard territorial
├── car.html             # Busca e análise individual
├── downloads.html
├── metodologia.html
├── css/
│   └── style.css
├── js/
│   ├── dados.js
│   ├── filtros.js
│   ├── mapas.js
│   ├── graficos.js
│   ├── exportacao.js
│   ├── analise-geral.js
│   └── car.js
├── dados/               # CSV/JSON e índices de consulta
├── mapas/               # Vetores e referências a camadas raster
├── assets/              # Logos, ícones e imagens autorizadas
└── README.md
```

Pré-processar interseções, áreas, transições e persistência em ambiente geoespacial apropriado. Para grandes volumes, particionar dados por recorte ou CAR, carregar apenas o necessário, simplificar geometrias para visualização sem alterar os limites de cálculo e utilizar tiles raster/vetoriais ou armazenamento externo público autorizado. Não enviar rasters volumosos ao navegador indiscriminadamente. As estatísticas devem ser calculadas a partir da base de análise, nunca a partir de geometrias simplificadas de visualização. Para teste local de páginas que usam `fetch`, documentar a execução de um servidor HTTP local no README; abrir via `file://` pode bloquear carregamento de dados.

## 10. Entregáveis e critérios de aceite

1. Implementar primeiro a página de abertura e os dois caminhos principais de navegação, com identidade visual consistente.
2. Implementar o dashboard geral, filtros integrados, mapas, gráficos e tabela de imóveis.
3. Implementar a busca por CAR e a página individual, com comparação regional e temporal.
4. Implementar downloads individuais e central de dados, além da metodologia.
5. Se os dados reais não estiverem disponíveis, utilizar uma base sintética coerente, explicitamente marcada como **DEMONSTRAÇÃO — DADOS SIMULADOS**, com mapas esquemáticos identificados, sem simular dados de CARs reais. Não confundir demonstração com resultado científico. Separar a base de exemplo da base definitiva.
6. Validar navegação, links diretos, filtros combinados, anos disponíveis, totais e percentuais, dados ausentes, transições e exportação. Testar também seleção de CAR inexistente, CAR sem pastagem, sobreposições, períodos sem dados, dispositivos móveis e carregamento de arquivos grandes.
7. Verificar que CSVs e imagens refletem exatamente a seleção ativa e que os arquivos podem ser abertos. Confirmar que não há botões inativos apresentados como funcionais, erros no console ou opções fictícias de download.
8. Entregar código organizado, protótipo navegável, documentação dos dados esperados e README com instruções de teste local, publicação no GitHub Pages e substituição/atualização dos dados. Informar quais produtos estão implementados com dados reais, quais são demonstrativos e quais dependem de insumos adicionais.
9. Não incluir geração de relatório em nenhuma página, menu, componente ou rotina de exportação.
10. Validar a presença dos avisos de interpretação do vigor e das diferenças de área na abertura, análises, metodologia e downloads. Não apresentar indicadores de degradação derivados somente do vigor.

Priorize a clareza das análises, a consistência científica dos resultados, a facilidade de navegação e a possibilidade de reutilizar os gráficos, mapas e tabelas em trabalhos técnicos externos. A página inicial deve sempre permitir que o visitante escolha entre a visão geral das cabeceiras e a consulta de um imóvel rural específico.
