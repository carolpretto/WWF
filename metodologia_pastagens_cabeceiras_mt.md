# Metodologia — Mapeamento anual da extensão, condição biofísica e produtividade das pastagens nas Cabeceiras do Pantanal (MT), 2020–2026

**Documento de apoio à Proposta Técnica — SC 006284 (WWF-Brasil)**
**Versão:** rascunho 1 — 26/11/2026

---

## 0. Visão geral e princípios metodológicos

A consultoria será executada integralmente em **Google Earth Engine (GEE)**, ambiente utilizado operacionalmente pelo MapBiomas, pelo LAPIG/UFG e pelo consórcio Global Pasture Watch — o que garante reprodutibilidade (scripts versionados em GitHub), ausência de download massivo de imagens e comparabilidade direta com os produtos de referência.

**Período de análise:** 2020–2026 (janela centrada no período de implementação das ações de Agropecuária Responsável). Onde os produtos públicos terminam antes de 2026, a metodologia prevê o tratamento explícito (verificar seção de cada demanda); nenhum produto será extrapolado sem que a extensão seja documentada e validada.

**Escalas de análise:** (i) paisagem — região das Cabeceiras do Pantanal/MT, delimitada pela união dos 7 municípios prioritários (Araputanga, Barra do Bugres, Cáceres, Denise, Lambari D'Oeste, Mirassol d'Oeste, Porto Estrela) e, complementarmente, pela porção alta da Bacia do Alto Paraguai, conforme definição acordada com o WWF-Brasil; (ii) municipal — os 7 municípios prioritários individualmente; (iii) propriedade — polígonos das propriedades participantes do contexto de Assistência Técnica associadas aos projetos do WWF-Brasil (~60 mil ha), fornecidos pelo WWF em formato vetorial (idealmente com georreferenciamento consistente e, quando disponível, delimitação de piquetes/benfeitorias).

**Princípios transversais:**

1. **Nenhuma métrica é calculada sem máscara de pastagem explícita** — todas as análises de condição e produtividade são condicionadas ao mapa consolidado de pastagens (Demanda 1).
2. **Baseline em contraste com o período de intervenção** — nas propriedades, o período 2020–2022 funciona como pré-intervenção sempre que possível, 2023–2026 como pós (ajuste fino por propriedade conforme datas de início da Assistência Técnica).
3. **Padrões relativos antes de valores absolutos** — os produtos globais de GPP têm viés documentado em ambientes tropicais; os resultados serão priorizados como tendências e comparações entre unidades (municípios, propriedades, grupos), não como estoques absolutos.
4. **Correção por precipitação em toda análise de tendência de vigor/produtividade** — usando CHIRPS (5 km, 1981–presente), pela dominância do sinal climático em áreas semiáridas/sazonais ([Pereira et al. 2018](https://www.mdpi.com/2072-4292/10/11/1761)).
5. **Toda decisão de limiar é documentada** em tabela própria ("livro de limiares"), com justificativa, valor e fonte.

### 0.1 Portfólio de dados de entrada

| # | Produto | Resolução / período | Papel na consultoria | Fonte |
|---|---------|--------------------|----------------------|-------|
| 1 | **MapBiomas Cobertura 10m — Coleção 4** (Sentinel-2) | 10 m; 2017–2025 | Mapeamento da extensão de pastagem (classe 15) + transições | ATBD C4 v1.1 ([brasil.mapbiomas.org](https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/ATBD-Collection-4-Sentinel-v1.1.pdf)) |
| 2 | **MapBiomas Cobertura 30m — Coleção 11** | 30 m; 1985–2025 | Contexto histórico (trajetórias desde 1985), estatísticas | [plataforma.brasil.mapbiomas.org](https://plataforma.brasil.mapbiomas.org) |
| 3 | **MapBiomas Condição de Vigor da Pastagem** (Col. 11) | 30 m; 2000–2025; 3 classes (baixo/médio/alto) | Referência de vigor; base para "métricas atuais" a serem complementadas (Demanda 4) | asset GEE `projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1` |
| 4 | **GPW GGC-30m** (extensão/tipo de pastagem) | 30 m; 2000–2022 (estendida a 2024 no app GEE) | Máscara independente de pastagem + distinção pasto cultivado/natural | [Parente et al. 2024, *Scientific Data*](https://doi.org/10.1038/s41597-024-04139-6) |
| 5 | **GPW GGPP-30m** (GPP) | 30 m; bimestral, 2000–2022 (uGPP listado até 2024 no cat. GEE) | Produtividade (Demanda 3) | [Isik et al. 2025, *PeerJ*](https://doi.org/10.7717/peerj.19774) |
| 6 | **GPW GSVH-30m ("MVH")** | 30 m; 2000–2022 (+2024); bandas `height`, p05/p95, `trend` | Estrutura da vegetação / degradação biofísica (Demanda 5) | [Hunter et al. 2025, *Scientific Data*](https://doi.org/10.1038/s41597-025-05739-6) |
| 7 | **Sentinel-2 S2_SR_HARMONIZED** (processada pela consultoria) | 10 m; 2019–2026 | Vigor complementar (Demanda 4); insumo de validação (Demanda 1); extensão 2025–2026 | Copernicus / GEE |
| 8 | **CHIRPS** | 5 km; 1981–presente | Covariável climática | GEE |
| 9 | **MOD13Q1 / MOD11A2, SRTM** (já embutidos nos produtos GPW) | — | Referências internas dos produtos | GEE |

---

## 1. DEMANDA 1 — Validação dos mapas anuais de pastagem do MapBiomas (coleção Sentinel) e consolidação

### 1.1 Base de dados e preparação

Serão utilizados os mapas anuais da **linha 10 m do MapBiomas (Cobertura 10m, Coleção 4, 2017–2025)**, classe **15 — Pastagem** ("área de pastagem predominantemente plantada, vinculada à pecuária", Apêndice Pastagem). Pontos metodológicos a considerar explicitamente:

- A classe 15 é **uma única classe** — não há subclasses "mista/limeira". Pastagens nativas (campos pantaneiros) caem predominantemente em Formação Campos (12) e Wetland (11), que podem ou não serem pastejadas. **A estratégia de "consolidação de mapa de pastagens" portanto definirá explicitamente o escopo conceitual**: (i) **Pasto estrito** = classe 15 only (recomendado como métrica principal, comparável à série pública); (ii) **Pasto ampliado** = classe 15 + pixels de Formação Campos/Wetland que caem dentro dos limite das propriedades de Assistência Técnica com uso pecuário confirmado na validação visual (métrica secundária, aplicada nas escalas de propriedade).
- Em áreas próximas de desmatamento recente, a classe 15 pode incluir áreas recém-convertidas (comportamento documentado no ATBD); isso será sinalizado, não corrigido.
- O pantanal possui regras próprias de prevalência na classe 21 (Mosaic of Uses inclui "pastagens abandonadas e estágios iniciais de regeneração") — a validação examinará especialmente esse conflito.

### 1.2 Validação por inspeção visual

**Protocolo (inspirado na ferramenta de inspeção visual temporal — TVI/LAPIG, [Nogueira et al. 2017; Parente et al. 2021] — e na amostragem estratificada de [Olofsson et al. 2014]):**

1. **Recorte e preparação:** extração dos mapas anualizados 2020–2025 (Col. 4) para a paisagem de estudo; carregamento dos mosaicos mensais Sentinel-2 do MapBiomas (ou composições próprias: mediana da estação chuvosa out–abr e da estação seca jun–set, por ano), série MODIS NDVI e imagens de alta resolução do Google Earth (histórico) como material de interpretação.
2. **Amostragem estratificada:** ≥ 400 pontos por ano-análise (2020, 2022, 2024 — e 2025 como fechamento), estratificados por: classe mapeada (15 vs 21 vs classes naturais), ocorrência de transição no intervalo (transição = pixels de maior risco de erro) e município. Os pontos de transição recebem n proporcionalmente maior — prática coerente com a avaliação do MapBiomas, em que a acurácia do produtor da Pastagem é o elo fraco (~75% no início da série, omissão principalmente contra Floresta e Savana; Apêndice Pastagem/AC Col. 11).
3. **Interpretação:** cada ponto classificado por **2 intérpretes independentes** em (i) pastagem plantada, (ii) uso agrícola, (iii) área natural, (iv) mosaic/uso múltiplo, (v) não observável; com 3º intérprete sênior para resolução de conflitos (protocolo TVI). A interpretação em série temporal (mesmo ponto ao longo dos 3 anos-alvo, com imagem anterior e posterior) é preferida à interpretação de snapshot, por reduzir erro na distinção pasto/agricultura/campo natural.
4. **Métricas:** matriz de confusão ponderada por área; acurácia global, acurácia do usuário (comissão) e do produtor (omissão) para a classe Pastagem, com intervalos de confiança 95% (equação de estimativa estratificada de Olofsson et al. 2014). Erros de classe ≥ 10% disparam a revisão do mapa consolidado.
5. **Referência de comparação:** acurácias publicadas do MapBiomas servem de benchmark — linha 10 m (Col. 4, 2025): acurácia do bioma Pantanal **82,3%** e Cerrado **85,0%** (nível 1, 1.500 pontos estratificados); classe Farming (que contém Pastagem) com UA/PA ≈ 93%. A avaliação da classe Pastagem nível 2 na linha 10 m não foi publicada pelo consórcio — **a validação desta demanda preenche exatamente essa lacuna para o território de estudo**, o que é um diferencial da consultoria.

### 1.3 Consolidação do mapa de pastagens

1. **Filtro de consistência interanual:** aplicação de regra de persistência mínima (ver Demanda 2 — limiar de 2 anos) para suprimir ruído interanual sem apagar conversões reais; qualquer alteração sobre o mapa original do MapBiomas é registrada em camada de auditoria (polígonos alterados + motivo).
2. **Filtro de área mínima:** remoção de manchas < 0,25 ha em linha com a MMU da Col. 4 (modo de kernel 4-pixel).
3. **Correções pontuais pós-validação:** apenas erros grosseiros (definidos a priori: classe 15 com UA < 80% em determinado estrato) — nunca reclassificação semântica ampla.
4. **Consolidado:** exportação anual 2020–2026 em GeoTIFF (classe + ano) e GeoPackage (vetorial), com metadados (Excel) documentando fonte, versão da coleção, protocolo de validação, limiares e responsáveis.

**Extensão 2025–2026:** a Col. 4 termina em 2025. Para 2026, duas opções documentadas (seleção acordada com o WWF): (a) classificação própria Sentinel-2 com Random Forest treinado com amostras da própria validação (replicando o pipeline do ATBD Col. 4); ou (b) uso do mapa Col. 4 2025 carregado para 2026 com flag analítico. Recomendação: **(a)**, com o mesmo protocolo de validação.

---

## 2. DEMANDA 2 — Persistência e transições das áreas de pastagem (série histórica)

### 2.1 Definição explícita das classes de análise

A análise de persistência/transição opera sobre um **raster de condição por ano** (extensão × vigor), definido pela junção do mapa consolidado (Demanda 1) com o raster de vigor (Demanda 4) e do mapa MapBiomas 30 m (Col. 11, 1985–2025) para contexto histórico.

**Classes de trajetória (livro de limiares L1):**

| Código | Trajetória | Definição operacional |
|--------|-----------|----------------------|
| T1 | **Pastagem persistente** | classe Pastagem em N, N−1 e N−2 (persistência mínima de 3 anos) |
| T2 | **Conversão natural → pastagem** | mudança de classe natural → 15 com persistência ≥ 2 anos (evita conversões espúrias) |
| T3 | **Conversão pastagem → outro uso** | classe 15 → Agricultura/Area Não Vegetada/Urbanizada com persistência ≥ 2 anos |
| T4 | **Pasto recuperado/abandonado** | classe 15 → classe natural ou Mosaic-of-Uses com vegetação lenhosa em ascensão (cruzada com trend do GSVH, Demanda 5) |
| T5 | **Flutuação interanual (ruído)** | mudanças de classe não confirmadas em ≥ 2 anos — tratadas como ruído, não como transição |
| T6 | **Mudança de condição (vigor)** | classe 15 estável, mas transição entre classes de vigor (ex.: vigor médio → baixo = sinal de degradação; baixo → médio/alto = recuperação) |

### 2.2 Métodos

1. **Matriz de transição anual** por escala (paisagem/município/propriedade), com codificação idêntica à usada pelo MapBiomas — **código da transição = (classe ano I × 100) + classe ano II** (ex.: 315 = Floresta→Pastagem; 1518 = Pastagem→Agricultura) — garantindo consistência com os produtos públicos de transição ([página Transição 10 m](https://brasil.mapbiomas.org/iniciativas-e-produtos/cobertura-e-uso-da-terra/cobertura-10m/transicao/)).
2. **Análise da sequência de classes por pixel** ("número de classes", "número de mudanças", "áreas estáveis" — produtos nativos do MapBiomas), recomputada sobre a série 2020–2026 na linha 10 m e sobre 1985–2025 na linha 30 m para context histórico.
3. **Matriz de transição de vigor** (3×3 entre as classes baixo/médio/alto por ano-par, sobre a máscara de pasto persistente T1), gerando indicadores de **degradação progressiva** (deslocamento de área para classes inferiores) e **recuperação** (inverso) — metodologia análoga ao fluxo de "condição" do MapBiomas/LAPIG ([Pereira et al. 2018] para o desenho de anomalias e tendência).
4. **Tratamento de ruído e erros de classificação interanuais:** (i) regra de persistência mínima de 2 anos para toda transição reportada; (ii) suavização modal 3×3×3 antes da contagem; (iii) rejeição de transições improbáveis bi-direcionais (natural→antrópico→natural no intervalo ≤ 2 anos) com flag; (iv) todas as transições nas propriedades são cruzadas com a validação visual (Demanda 1) antes do reporte final.
5. **Saídas:** mapas GPKG/GeoTIFF de transição por intervalo anual (2020–2021 … 2025–2026), tabelas Excel (áreas por município × município × trajetória), gráficos de Sankey por município.

---

## 3. DEMANDA 3 — Produtividade das pastagens por GPP (Global Pasture Watch)

### 3.1 Produto e justificativa

Utilização do **GGPP-30m** do Global Pasture Watch (GGPP, v1): **GPP de pastagens, 30 m, em cadência bimestral (6 períodos/ano), série 2000–2022** em gC/m²/dia, com agregação anual expressa como **gC/m²/ano** ([Isik et al. 2025, *PeerJ*](https://doi.org/10.7717/peerj.19774)). O produto deriva de um modelo clássico de eficiência no uso da luz — **GPP = PAR × fAPAR × εLUE** — com entradas primárias em composições Landsat (GLAD ARD-2) livres de nuvens, fAPAR derivado de NDVI, temperatura de superfície MOD11A2 e PAR do CERES/NASA, permitindo recalibração pelo usuário (o fator de escala εLUEmax = 0,86 gC/m²/dia/MJ para pastagens é aplicado como parâmetro editável nos metadados).

Justificativa da escolha: (i) é o único produto público de GPP em 30 m com série anual contínua para pastagens; (ii) já é adotado internamente pelo MapBiomas no módulo **Biomass** (Coleções 9–11), o que dá rastreabilidade metodológica; (iii) foi calibrado/validado com torres incluindo sítios de pastagem no Cerrado (via LAPIG/UFG, participante do consórcio).

### 3.2 Processamento

1. **Extração bimestral e agregação anual:** soma/média anual por pixel (gC/m²/ano) para 2020–2022 (e 2023–2024 quando a extensão não for formal — ver item 3.4); média zonal por propriedade, município e paisagem sobre a máscara de pasto (Demanda 1/Demanda 5).
2. **Tendência temporal:** regressão **Theil-Sen** por pixel e por unidade espacial + teste **Mann-Kendall** (implementações GEE), janela 2000–2026 (contexto) e 2020–2026 (janela central), sobre a série anual de GPP.
3. **Anomalias interanuais:** z-score anual por pixel em relação ao baseline 2000–2019 (ou 2000–2021 na propriedade), com decomposição em componente climático (anomalia de precipitação CHIRPS, regressão GPP ~ precipitação) e **residual interpreted como efeito de manejo** — essa separação é o elemento analítico central para o reporte de impactos (Demanda 6).
4. **Padrões espaciais:** mapas de GPP médio do quinquênio + mapa de tendência (Sen) por classe de significância (α = 0,05) por município e por propriedade; quantis (p25/p50/p75) de GPP por propriedade para classificação relativa de produtividade.
5. **Combinação com estrutura:** cruzamento GPP × GSVH (Demanda 5) para distinguir **declínio real de produtividade de graminíneas** (GPP caindo com MVH estável/baixo) de **redistribuição de biomassa para estrato lenhoso** (GPP estável com MVH crescente — lenhificação), usando a terminologia de degradação "biológica" vs "agronômica" do próprio Global Pasture Watch ([landcarbonlab.org/insights/global-short-vegetation-height-outside-forest](https://landcarbonlab.org/insights/global-short-vegetation-height-outside-forest/)).
6. **Revalidação em campo:** quando o WWF fornecer dados locais (amostras de biomassa/carga animal de propriedades AT), o GPP será contrastado ponto a ponto, e uma **recalibração local do εLUEmax** será testada (documentada como versão v1.1 do produto derivado).

### 3.3 Acurácia, limitações e tratamento

- Validação publicada: contra 527 torres de fluxo (FluxNet2015/AmeriFlux/ICOS/OzFlux), R² 0,48–0,71; em torres de pastagens (92 sítios), **R² 0,51–0,70, RMSE < 2,1 gC/m²/dia**, r 0,73–0,90.
- **Viés negativo sistêmico em pastagens** (εLUEmax herdado do MOD17) e **sub-representação de ecossistemas tropicais no conjunto de validação**, declarado pelos autores. Consequência metodológica: resultados serão reportados como **anomalias relativas, tendências e diferenças entre unidades** (comparações inter-municipais, inter-propriedades, antes/depois), e não como biomassa absoluta. Para números absolutos de biomassa seca, quando necessários ao reporte do WWF, a consultoria usará a **conversão do módulo Biomass do MapBiomas (fator documentado)** com a ressalva de incerteza explícita.
- O produto **não entrega camadas de intervalo de confiança** — as incertezas serão comunicadas via comparação com acuráciassas de referência e análise de sensibilidade (variação ±20% no εLUEmax, reporte de robustez das tendências).

### 3.4 Tratamento do fim da série

A série GPP do GPW cobre formalmente **2000–2022** (o catálogo GEE lista uGPP até 2024). A metodologia prevê: (i) uso de GPW GPP como **baseline climático 2000–2022** e série 2020–2022 real; (ii) para 2023–2026, cálculo próprio de proxy de produtividade com Sentinel-2 (NDVI/fAPAR 10 m dessazonalizado da Demanda 4, calibrado contra GPW GPP 2020–2022 por regressão local por município) — técnica explicitamente rotulada como **extensão analítica**, com a incerteza descrita; e (iii) verificação trimestral da publicação de atualizações oficiais do GPW para estender a série nativa (a extensão está em andamento no consórcio, mas não confirmada na data desta proposta).

---

## 4. DEMANDA 4 — Condição de vigor das pastagens com Sentinel-2 (complemento ao MapBiomas)

### 4.1 Posicionamento em relação ao produto do MapBiomas

O MapBiomas classifica a **Condição de Vigor da Pastagem** em 3 classes (Baixo = 1, Médio = 2, Alto = 3, série 2000–2025) a partir da **mediana (percentil 50) do EVI do MOD13Q1 mensal**, dessazonalizada (componente sazonal removida por STL), preenchida (TMWM) e **normalizada por região**, com scripts públicos ([página Condição de Vigor](https://brasil.mapbiomas.org/iniciativas-e-produtos/cobertura-e-uso-da-terra/pastagem/condicao-de-vigor/); ATBD Apêndice Pastagem; asset GEE público). Historicamente, o índice de degradação normalizado do MapBiomas dividia-se em não degradado (> 0,6), leve (0,5–0,6), moderada (0,4–0,5) e severa (< 0,4) na Coleção 5, migrando depois para 3 classes com EVI MODIS.

**O gap técnico a atacar:** a base MOD13Q1 tem 250 m — insuficiente para piquetes e áreas de manejo em propriedades de ~1.000 ha, e a frequência útil de observações MODIS na estação chuvosa é limitada por nuvens. A Demanda 4 produz a **mesma estrutura conceitual de vigor com Sentinel-2 a 10 m**, aumentando a sensibilidade para detectar mudanças ao longo do tempo — especialmente nas escalas de propriedade e piquete.

### 4.2 Processamento (série 2020–2026)

1. **Composições mensais Sentinel-2 10 m** mediana para a paisagem (QCM do Sentinel-2 + mediana), para cada ano 2020–2026.
2. **Índices:** NDVI (índice primário), EVI e SAVI (robustos à variação de solo — [Junges et al. 2016, *SciAgricola*] para pastagens do Pampa; [Pereira et al. 2018] para Cerrado) e índices SWIR (**NDII/NDWI, NBR**) — decisivos na estação seca, onde o NDVI satura e o SWIR captura palha/solo exposto ([Numata et al. 2007, *RSE*](https://doi.org/10.1016/j.rse.2007.01.013) para o relacionamento da fração NPV com biomassa/degradação em pasto seco).
3. **Métricas por pixel e por ano:**
   - mediana seasonal da estação chuvosa (out–abr) e da estação seca (jun–set) de cada índice — a evidência brasileira mostra maior separabilidade de níveis de degradação **na estação chuvosa** ([Dal Colletto et al. 2020, GeoPasto/Embrapa]), com SWIR compensando a seca;
   - **percentis p75 e p90** da série dentro da estação chuvosa (proxy de vigor máximo atingido no ano, menos sensível a nuvens de um único momento);
   - mínimo/p25 da estação seca (proxy de carga de palha/biomassa residual);
   - amplitude sazonal (indicador de fenologia: pasto manejado apresenta maior amplitude entre chuva e seca).
4. **Dessazonalização e normalização:** aplicação de STL (ou média móvel) sobre a série mensal, em espelhos ao MapBiomas; **normalização z por município e por região climática** (replicando a estratégia de normalização regional das Coleções 10/11 do MapBiomas) para gerar um índice de vigor comparável espacialmente.
5. **Classificação em 3 classes de vigor (Baixo/Médio/Alto):** por **tercis do índice normalizado por região** (limiares registrados por ano e por município no livro de limiares L2). A classificação MapBiomas 3 classes é replicada primeiro na versão MOD13Q1 (reprodutibilidade/validação cruzada com o produto público) e depois aplicada à versão Sentinel-2 10 m, garantindo a comparabilidade direta exigida pela carta convite.
6. **Robustez contra ruído interanual:** baseline plurianual (média 2020–2022 para estabelecer a distribuição de referência por município); anomalias cumulativas e tendência OLS 2020–2026 por pixel no estilo [Pereira et al. 2018] (que operou anomalias anuais contra baseline de 10 anos com filtro Savitzky-Golay); descarte de anos com cobertura de nuvens > 40% na janela-chuva; **regra de consistência: transição de classe só é reportada se confirmada no ano seguinte dentro de ±1 classe** sobre a máscara do Demanda 1.
7. **Validação:** interpretação visual de ≥ 200 pontos estratificados por classe de vigor Sentinel-2 (protocolo da Demanda 1) sobre imagens Sentinel-2/Google Earth; e correlação pixel a pixel com o vigor MapBiomas 3 classes (MODIS) na mesma máscara — resultado esperado: concordância ≥ 0,7 (κ ponderado, com discordâncias explicadas pela resolução).

**Saídas:** mapa anual 2020–2026 de vigor 3 classes (10 m) em GeoTIFF/GPKG; índice contínuo de vigor; tabelas por município/propriedade; comparativo com vigor MapBiomas (MOD13Q1) por propriedade.

---

## 5. DEMANDA 5 — MVH (altura mediana da vegetação) para degradação biofísica

### 5.1 Produto

Aplicação do índice **MVH — "median vegetation height"**, tal como definido no produto **GSVH-30m (Global Short Vegetation Height)** do Global Pasture Watch: **mapas anuais 2000–2022 (estendidos a 2024 no WRI Data Explorer) da altura mediana da vegetação rasteira (pastagens, savanas, formações arbustivas) a 30 m**, produzidos por **ensemble de 10 modelos LightGBM** treinados com ~32 milhões de segmentos do lidar espacial **ICESat-2 ATL08** (~24,8 bilhões de fótons), com composições Landsat (GLAD ARD-2), climatologias MODIS e terreno (GEDTM30) como preditores ([Hunter et al. 2025, *Scientific Data*](https://doi.org/10.1038/s41597-025-05739-6); dados no [Zenodo](https://doi.org/10.5281/zenodo.15198654); asset GEE `projects/global-pasture-watch/assets/gsvh-30m/v1/short-veg-height_m`).

Características relevantes ao caso de uso:

- **banda `height`** (m, fator de escala 0,1, domínio 0–10 m) + **camadas p05/p95** (intervalo de predição/incerteza) + **camada de tendência (2000–2024)** — ganhos de altura indicam invasão lenhosa/regeneração; declínios indicam remoção de vegetação, expansão agrícola ou pastejo intenso;
- a escolha da **mediana** como métrica foi validada em campo em **40 sítios de pastagem na bacia do Rio Vermelho (Goiás, Cerrado)** — estrutura de ecossistema próxima das pastagens cultivadas das Cabeceiras (planalto), com a ressalva de que o produto ainda **não tem aplicação publicada no Pantanal**, em particular nos **campos naturais inundáveis da planície**;
- Acurácia publicada: RMSE 2,35 m; R² = 0,515; D² = 0,62; CCC = 0,77; desempenho melhor para alturas 1–7 m, pior abaixo de 0,5 m.

### 5.2 Aplicação metodológica

1. **Estatísticas de MVH por unidade:** média, mediana, p90 e % de área acima de limiar de altura por propriedade, município e classe de pastagem, por ano 2020–2024 (e sobre o `trend` para o período completo).
2. **Classificação de degradação biofísica em duas dimensões, alinhada ao enquadramento do próprio GPW:**
   - **Degradação por perda de estrutura (rebaixamento):** `trend` decrescente significativo + vigor Sentinel-2 em queda (Demanda 4) → área em degradação de estrutura.
   - **Degradação por lenhificação:** `trend` crescente significativo + queda de vigor de herbáceas + GPP não acompanhando o ganho de estrutura → invasão lenhosa em pasto.
3. **Limiar de altura:** não há limiar de degradação publicado para o bioma — a consultoria **calibra limiares locais**, com duas âncoras: (i) distribuição regional do MVH (quartil 75 / valor mínimo regional) como referência de "pasto em bom estado estrutural"; (ii) validação visual de amostras na Demanda 1 (classificação presença/ausência de estrato lenhoso sobre o mosaico Sentinel 2-10 m). Os limiares resultantes entram no livro de limiares L3, com registro de sensibilidade (variação do limiar ±30% vs robustez do indicador).
4. **Validação local:** camada **GEDI L2B** (disponível no GEE, 2019–2023) para pontos de treino/validação local, uma vez que ICESat-2 ATL08 sobreestima incerteza em vegetação rasa; comparativo anual GSVH vs GEDI na área de estudo, com estatísticas de viés.
5. **Alerta estrutural precoce:** uso do MVH (`trend` + intervalos p05/p95) como detector pré-reclassificação em mapas categóricos (função "early warning" do GPW) nas propriedades do projeto — área de pasto com alteração estrutural significativa antes de qualquer mudança de classe de uso.
6. **Ressalva explícita nos resultados:** em áreas de campo nativo inundável da planície, o MVH será apresentado com **qualificador de confiabilidade** (comparação GEDI + inspeção visual + inundação CHI/NDWI máx.). Pasto plantado do planalto (caso dominante nas Cabeceiras) é o cenário de melhor adequação do produto.

**Saídas:** mapa anual MVH (30 m) recortado + mapa de "estado estrutural" (3–4 classes: graminínea rasa; graminínea madura; lenhificação; estrutural rebaixado) + tabela de indicadores por unidade.

---

## 6. DEMANDA 6 — Indicadores para reporte e avaliação de impactos da Agropecuária Responsável

### 6.1 Desenho de avaliação (contrafactual)

O reporte de impacto precisa de um **grupo de comparação**, sob pena de atribuir à Assistência Técnica efeitos que são do ciclo climático/municpio. Estrutura proposta:

1. **Baseline: 2020–2022** (agregado anual, média do triênio) por propriedade AT; **pós: 2023–2026** — janelas ajustadas à data de entrada de cada propriedade (fornecedo o WWF cronograma real).
2. **Grupo de controle pareado:** por propriedade AT, seleção de 2–3 propriedades vizinhas não participantes (dentro de 5–10 km, mesmo município, área similar ±30%, mesma classe de cobertura inicial), pareamento pelo índice de similaridade (GPP, vigor, extensão de pasto, MVH no baseline).
3. **Métrica de efeito:** diferença-em-diferenças simples por indicador (Δ pós-pré nas propriedades AT − Δ pós-pré no grupo de controle), com IC via bootstrap sobre propriedades. Resultados serão reportados sempre com a precondição de que o efeito isolado exige a série 2025–2026 completa.

### 6.2 Painel de indicadores (proposta, sujeita a ajuste com o WWF)

| # | Indicador | Escalas | Método de cálculo (fonte) |
|---|-----------|---------|---------------------------|
| I1 | Extensão de pastagem (ha e % do polígono) | P / M / Pd | Mapa consolidado (D1), por ano |
| I2 | Conversão de vegetação nativa → pasto | P / M / Pd | Transições MapBiomas (D2), persistência ≥ 2 anos |
| I3 | Conversão pasto → outro uso (agri/abandono) | P / M / Pd | Transições (D2) |
| I4 | % de pasto em vigor baixo / médio / alto | P / M / Pd | Vigor Sentinel-2 (D4) + vigor MapBiomas (referência) |
| I5 | Trajetória de vigor (degradando vs recuperando) | P / M / Pd | Matriz de vigor (D2) |
| I6 | GPP médio anual da pastagem (gC/m²/ano) | P / M / Pd | GPW GGPP + extensão (D3) |
| I7 | Tendência de GPP (Sen-MK, corrigido por CHIRPS) | P / M / Pd | D3 |
| I8 | Anomalia de GPP residual de clima (efeito de manejo) | P / M / Pd | D3 (seção 3.2.3) |
| I9 | Área com degradação estrutural (rebaixamento + lenhificação) | P / M / Pd | MVH/GSVH (D5) |
| I10 | Área de pasto recuperada (vigor ascendente ≥ 2 classes) | P / M / Pd | D2 × D4 |
| I11 | Eficiência relativa: GPP/vigor alto vs vigor baixo | Pd | cruzamento D3 × D4 |
| I12 | Área de alerta estrutural precoce | Pd | D5 (trend + p95) |

**Deliverables:** painel Excel (por propriedade × ano × indicador; por município × ano; por paisagem × ano), mapas-folha JPEG 300 dpi por município e propriedade, dashboard GEE (aplicativo público com visualização das camadas), fichas de propriedade (uma página por propriedade com série 2020–2026 dos indicadores), e recomendações de uso dos indicadores no ciclo de reporte do WWF (freq. mínima: anual; alertas estruturais: continuados).

---

## 7. Gestão de qualidade, produtos e limitações

### 7.1 Controle de qualidade

- **Scripts:** todos os processamentos em GEE versionados em repositório de GitHub próprio (entregue ao WWF), com README por processo;
- **Auditoria de alterações:** toda correção sobre mapas de terceiros (MapBiomas) em camada separada, nunca no arquivo-fonte;
- **Revisão cruzada por 2 analistas** em mapas/indicadores-chave (extensão, vigor, MVH, GPP) antes do reporte;
- **Livro de limiares L1–L3** único, versionado, com justificativa das decisões.

### 7.2 Produtos (alinhado ao contrato)

1. **Produto 1 (7 dias):** presente documento expandido — metodologia de mapeamento e processamento dos indicadores, com aplicações esperadas.
2. **Produto 2 (127 dias):** relatório técnico final com descrição, quantificação e aplicação das análises, contendo: mapa anual de pastagem validado (2020–2026), matrizes de transição, painel de indicadores por escala, mapa MVH/estrutura, mapas de GPP/vigor e dados brutos em GPKG / GeoTIFF / Shapefile / geodatabase + metadados Excel + tabelas/gráficos Excel + JPEG 300 dpi e PPKX de leiaute.

### 7.3 Limitações declaradas (transparência metodológica)

1. GPP GPW termina em 2022/2024 → extensão analítica própria 2023–2026 com incerteza declarada;
2. MVH/GSVH sem aplicação publicada no Pantanal e menor acurácia abaixo de 0,5 m → validação local + qualificador de confiabilidade na planície;
3. Limiares de vigor do MapBiomas não são públicos → classificação replicada por tercis normalizados, documentada no livro de limiares;
4. A avaliação rigorosa de impacto (D6) depende do cronograma de entrada das propriedades AT e do pareamento viável; a consultoria reporta **efeitos estimados com contravalor de controle**, não causalidade estrita;
5. A classe "Pastagem" (15) não distingue nativo de plantado — o mapeamento "ampliado" nas propriedades (seção 1.1) cobre parcialmente essa limitação com validação visual.

---

## 8. Referências-chave

1. ATBD MapBiomas 10 m, Collection 4 v1.1 (ago/2026) — [PDF](https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/ATBD-Collection-4-Sentinel-v1.1.pdf)
2. Apêndice Pastagem — ATBD Coleção 11 (2026) — [PDF](https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/Pasture-Appendix-ATBD-Collection-11-V1.pdf)
3. Apêndice Análise de Acurácia — Coleção 11 — [PDF](https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/Accuracy-Assessment-Appendix-Collection-11-v1.pdf)
4. MapBiomas — Cobertura 10m, Transição 10m, Condição de Vigor — [brasil.mapbiomas.org](https://brasil.mapbiomas.org)
5. Parente, L. et al. (2024). "Annual 30-m maps of global grassland class and extent (2000–2022) based on spatiotemporal Machine Learning". *Scientific Data* 11:502. [DOI 10.1038/s41597-024-04139-6](https://doi.org/10.1038/s41597-024-04139-6)
6. Isik, M. S.; Parente, L. et al. (2025). "Light use efficiency (LUE) based bimonthly gross primary productivity (GPP) for global grasslands at 30 m (2000–2022)". *PeerJ* 13:e19774. [DOI 10.7717/peerj.19774](https://doi.org/10.7717/peerj.19774)
7. Hunter, M. O.; Parente, L. et al. (2025). "Global 30-m annual median vegetation height maps (2000–2022) based on ICESat-2 data and Machine Learning". *Scientific Data* 12:1470. [DOI 10.1038/s41597-025-05739-6](https://doi.org/10.1038/s41597-025-05739-6)
8. Olofsson, P. et al. (2014). "Good practices for estimating area and assessing accuracy of land change". *Remote Sensing of Environment* 148:42–57.
9. Pereira, O. J. R.; Ferreira, L. G. et al. (2018). "Assessing Pasture Degradation in the Brazilian Cerrado Based on the Analysis of MODIS NDVI Time-Series". *Remote Sensing* 10(11):1761. [DOI 10.3390/rs10111761](https://www.mdpi.com/2072-4292/10/11/1761)
10. Numata, I. et al. (2007). "Characterization of pasture biophysical properties and the impact of grazing intensity using remotely sensed data". *Remote Sensing of Environment* 109(3):314–327. [DOI 10.1016/j.rse.2007.01.013](https://doi.org/10.1016/j.rse.2007.01.013)
11. Junges, A. H. et al. (2016). "Temporal profiles of vegetation indices for characterizing grazing intensity on natural grasslands in Pampa biome". *Scientia Agricola*.
12. LAPIG/UFG — Atlas Brasil das Pastagens — [atlasdaspastagens.ufg.br](https://atlasdaspastagens.ufg.br); GitHub do tema Pastagem: [github.com/mapbiomas/brazil-pasture](https://github.com/mapbiomas/brazil-pasture)
13. Global Pasture Watch — [github.com/wri/global-pasture-watch](https://github.com/wri/global-pasture-watch); Land & Carbon Lab/WRI — [landcarbonlab.org/data/global-grassland-and-livestock-monitoring](https://landcarbonlab.org/data/global-grassland-and-livestock-monitoring/)
