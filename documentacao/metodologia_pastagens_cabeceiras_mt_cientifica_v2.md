# Metodologia para o mapeamento anual da extensão, da condição biofísica e da produtividade das pastagens na região das Cabeceiras do Pantanal (Mato Grosso, Brasil), 2020–2026

**Documento metodológico — versão para projeto de pesquisa (rascunho 1, novembro de 2026)**
**Contratação SC 006284 — WWF-Brasil**

---

## 1. Introdução e justificativa

A região das Cabeceiras do Pantanal corresponde à porção alta da Bacia do Alto Paraguai (BAP), onde se situam os cursos fluviais que alimentam a planície pantaneira. Nesse território confluem três biomas — Amazônia, Cerrado e Pantanal — e as dinâmicas de uso e cobertura da terra exercem controle direto sobre a disponibilidade e a qualidade hídrica de toda a bacia (WWF-Brasil, 2026). A pecuária extensiva e semi-intensiva constitui o principal uso antrópico da paisagem, de modo que a condição biofísica das pastagens — extensão, vigor, estrutura da vegetação e produtividade primária — opera como um indicador-síntese da resiliência ecológica e produtiva do sistema.

Avaliações nacionais recentes indicam que aproximadamente 39% das pastagens do Cerrado apresentam algum grau de degradação (Pereira et al., 2018; Aguiar et al., 2017), e evidências acumuladas demonstram que a intensidade de pastejo é o fator dominante do controle da biomassa e da fração de vegetação não fotossintética (NPV) em pastagens tropicais (Numata et al., 2007). Contudo, o monitoramento sistemático da condição de pastagens em escala de paisagem ainda depende largamente de produtos derivados de MODIS (250 m), o que limita a detecção de mudanças em escalas de talhão e de piquete. A disponibilização recente de bases de dados globais em resolução intermediária (30 m) — extensão e classe de pastagem (Parente et al., 2024), produtividade primária bruta (GPP; Isik et al., 2025) e altura mediana da vegetação rasteira (Hunter et al., 2025), todos do consórcio Global Pasture Watch —, somada às coleções de cobertura e uso da terra do MapBiomas em 10 m derivadas de Sentinel-2 (MapBiomas, 2026), cria uma oportunidade metodológica inédita para o monitoramento multicritério de pastagens em escalas compatíveis com a gestão territorial e com a assistência técnica gerencial (ATG) em propriedades rurais.

O presente documento apresenta a metodologia que será aplicada ao mapeamento anual da extensão, da condição biofísica e da produtividade das pastagens na região das Cabeceiras do Pantanal (MT), entre 2020 e 2026, nas escalas de paisagem, de municípios prioritários e de propriedades rurais participantes de iniciativas de Agropecuária Responsável indicadas pelo WWF-Brasil.

## 2. Objetivos

**Objetivo geral.** Quantificar, em série anual (2020–2026), a extensão, a condição (vigor e estrutura da vegetação) e a produtividade das pastagens na região das Cabeceiras do Pantanal – MT, de forma comparável entre as escalas de análise, subsidiando o monitoramento de impactos, o reporte de resultados e o aprimoramento da tomada de decisão nas estratégias de produção sustentável e conservação da paisagem.

**Objetivos específicos.**

1. Validar, por inspeção visual estratificada, os mapas anuais de pastagem da mais recente coleção Sentinel-2 do MapBiomas para a paisagem de estudo e consolidar um mapa de pastagens 2020–2026 com procedimentos documentados de controle de qualidade;
2. Analisar a persistência e as transições das áreas de pastagem na série histórica, com definição explícita de classes, limiares e tratamento de ruído interanual;
3. Avaliar a produtividade das pastagens por meio do produto de GPP do Global Pasture Watch, identificando tendências temporais (Theil-Sen/Mann-Kendall) e padrões espaciais;
4. Elaborar, com Sentinel-2 (10 m), uma classificação de vigor complementar às métricas atualmente empregadas pelo MapBiomas (condição de vigor derivada de MODIS);
5. Aplicar o índice de altura mediana da vegetação (MVH — *median vegetation height*, produto GSVH-30m) na avaliação da degradação biofísica de cobertura vegetal associada às áreas de pastagem;
6. Propor e calcular um painel de indicadores para o reporte e a avaliação de impactos das ações de Agropecuária Responsável, incluindo desenho com grupo de comparação.

## 3. Área de estudo e unidades de análise

A área de estudo (paisagem de estudo) compreenderá a união dos municípios prioritários definidos na carta convite — Araputanga, Barra do Bugres, Cáceres, Denise, Lambari D'Oeste, Mirassol d'Oeste e Porto Estrela — complementada, quando acordado com o contratante, pela delimitação da porção alta da BAP. As unidades de análise são: (i) a paisagem de estudo; (ii) cada município prioritário; (iii) o conjunto de propriedades rurais participantes do contexto de ATG vinculado aos projetos do WWF-Brasil (aproximadamente 60.000 ha), cujos polígonos serão fornecidos pelo contratante em formato vetorial, com georreferenciamento auditado no recebimento.

### 3.1 Precondições de dados do contratante

A execução plena da metodologia depende dos seguintes insumos do contratante, com formato mínimo e plano de degradação formal, quando ausentes:

| Insumo | Formato mínimo | Precondição para | Plano de degradação se ausente |
|---|---|---|---|
| Polígonos das propriedades ATG (georreferenciamento auditado) | Shapefile/GPKG | Todas as análises por propriedade; desenho de avaliação | Sem substituição — só paisagem e município são reportáveis |
| Cronologia de entrada na ATG por propriedade | Excel (propriedade × data) | Períodos basal/pós (Seção 4.8.1) | Desenho degrada para comparação por posição relativa contra a paisagem (Seção 4.8.3); limitação declarada |
| Registro da intervenção (quê, onde, quando) | Excel ou vetor | Estratificação do efeito; interpretação do residual | Efeito estimado como médio da propriedade, sem estratificação |
| Dados locais de biomassa/carga animal | Opcional (Excel/CSV) | Recalibração do εLUE_max (Seção 4.5.2) | Produtos interpretados apenas em padrões relativos |

A ausência de qualquer dos três primeiros insumos compromete, no limite, a metade causal do escopo (item 8) e será declarada formalmente no relatório técnico.

## 4. Metodologia

### 4.1 Infraestrutura computacional e princípios gerais

Todo o processamento será realizado no ambiente Google Earth Engine (GEE), plataforma empregada operacionalmente pelo MapBiomas, pelo LAPIG/UFG e pelo consórcio Global Pasture Watch. A adoção do GEE assegura reprodutibilidade (scripts versionados em repositório GitHub entregue ao contratante), ausência de transferência massiva de dados primários e comparabilidade direta com os produtos de referência.

Quatro princípios orientam o desenho amostral e analítico:

1. **Condicionalidade à máscara de pastagem.** Nenhuma métrica de condição ou produtividade será calculada sem sobreposição explícita do mapa consolidado de pastagens (Seção 4.2).
2. **Estrutura pré/pós-intervenção.** Nas propriedades, o triênio 2020–2022 constituirá o período basal (pré-intervenção) sempre que compatível com a cronologia de entrada de cada propriedade na ATG.
3. **Inferência de padrões relativos.** Em função dos vieses documentados nos produtos globais de GPP em ambientes tropicais (Seção 4.4.4), priorizar-se-ão anomalias relativas, tendências e contrastes entre unidades de análise, em detrimento de estimativas absolutas de biomassa.
4. **Padronização de decisões de limiar.** Todo limiar (persistência, classes de vigor, altura estrutural, significância) será registrado em livro de limiares versionado, com justificativa e análise de sensibilidade.

### 4.2 Fontes de dados

**Tabela 1.** Fontes de dados primárias e derivadas.

| Produto | Resolução/período | Função na proposta |
|---|---|---|
| MapBiomas Cobertura 10 m, Coleção 4 (Sentinel-2; ATBD Collection 4 v1.1) | 10 m; 2017–2025 | Mapeamento da extensão de pastagem (classe 15) e transições |
| MapBiomas Cobertura 30 m, Coleção 11 | 30 m; 1985–2025 | Contexto histórico de trajetórias, estatísticas de referência |
| MapBiomas Condição de Vigor da Pastagem, Coleção 11 | 30 m; 2000–2025; três classes | Referência de vigor; base conceitual da complementação com Sentinel-2 |
| Global Pasture Watch — GGC-30m (extensão e classe de pastagem) | 30 m; 2000–2022 (ext. 2024) | Máscara independente; distinção pasto cultivado/natural |
| Global Pasture Watch — GGPP-30m (GPP) | 30 m; bimestral, 2000–2022 | Produtividade primária |
| Global Pasture Watch — GSVH-30m (MVH) | 30 m; 2000–2022 (+2024); `height`, p05/p95, `trend` | Estrutura vertical da vegetação; degradação biofísica |
| Sentinel-2 S2_SR_HARMONIZED (processamento próprio) | 10 m; 2019–2026 | Vigor complementar; insumo de validação; extensão da série |
| CHIRPS | 5 km; 1981–presente | Covariável climática para controle de tendências |

### 4.3 Mapeamento e validação da extensão de pastagens (correspondente ao item 2 do cronograma da carta convite)

#### 4.3.1 Definição conceitual e escopos de mapeamento

Será adotada a classe 15 — Pastagem da legenda MapBiomas, definida no Apêndice Pastagem do ATBD da Coleção 11 como "área de pastagem predominantemente plantada, vinculada à pecuária". Três escopos serão considerados: (i) **pastagem estrita** — exclusivamente a classe 15, garantindo comparabilidade com a série pública; (ii) **pastagem ampliada**, aplicada apenas nas escalas de propriedade, incluindo pixels de Formação Campo (classe 12) e Wetland (classe 11) internos a limites de propriedades com uso pecuário confirmado na validação visual — necessário em razão de as pastagens nativas (campos pantaneiros) serem predominantemente classificadas nessas categorias; e (iii) registro analítico (não correção) da presença, na classe 15, de áreas recém-convertidas de vegetação nativa e de pequenas áreas agrícolas, comportamento documentado no ATBD. Em áreas de regime de inundação, a regra de prevalência da Coleção 4 aloca "pastagens abandonadas e estágios iniciais de regeneração" à classe 21 (Mosaic of Uses); esse conflito receberá tratamento especial na amostragem de validação.

#### 4.3.2 Protocolo de validação por inspeção visual

O protocolo combina o procedimento de inspeção visual temporal (TVI — *Temporal Visual Inspection*) desenvolvido pelo LAPIG/UFG (Nogueira et al., 2017; Parente et al., 2021) com a estimativa estratificada de áreas e acurácia recomendada por Olofsson et al. (2014). O desenho contempla:

1. **Universo amostral:** mapas anuais da Coleção 4 para a série completa 2020–2025 (e o mapa de 2026 produzido nesta consultoria — Seção 4.3.3), recortados na paisagem de estudo, com dois regimes de amostragem: **anos focais** (2020, 2022, 2024, 2025) com amostragem plena, e **anos intermediários** (2021, 2023, 2026) com amostragem reduzida complementada por regra de estabilidade — a acurácia do ano intermediário assume-se nos padrões dos anos focais adjacentes quando as diferenças interanuais de área e taxa de transição não excedem limiares definidos no livro L1; essa suposição será explicitamente testada e reportada.
2. **Estratificação:** pontos estratificados por (a) classe mapeada (15; 21; classes naturais) e (b) ocorrência de transição no intervalo interanual — estratos de maior proporção amostral, dada a predominância de erro de omissão da classe Pastagem em relação a Floresta e Savana reportada no Apêndice de Acurácia da Coleção 11 (acurácia do produtor ≈ 75% no início da série, elevando-se a ≈ 88% nas amostras recentes). A dimensão municipal será tratada como variável auxiliar: as estimativas por município serão produzidas pela ponderação da amostra, com IC declarado — evitando dezenas de estratos simultâneos, que com n viável inviabilizariam a estimativa estratificada.
3. **Tamanho amostral e meta de precisão:** os tamanhos serão definidos pela alocação de Olofsson et al. (2014) — n ≈ 700–900 pontos nos anos focais, suficiente para IC de ±5% na acurácia global e IC da acurácia do usuário da classe Pastagem da ordem de ±4 a ±5 p.p. (dada a proporção de área da classe), e n ≈ 250–400 nos anos intermediários. A meta de ±5% aplica-se à acurácia global; os ICs por classe serão reportados conforme obtidos, sem superestimação.
4. **Procedimento de interpretação:** cada ponto será rotulado por dois intérpretes independentes em cinco categorias (pastagem plantada; agricultura; vegetação nativa; mosaico de usos; não observável), com resolução de conflitos por um intérprete sênior. A interpretação será conduzida em janela temporal (imagens anteriores e posteriores ao ano-alvo), empregando-se mosaicos Sentinel-2 das estações chuvosa e seca, série MOD13Q1 NDVI e imagens de alta resolução do Google Earth.
5. **Métricas de acurácia:** matriz de confusão ponderada por área; acurácia global; acurácias do usuário (comissão) e do produtor (omissão) da classe Pastagem; intervalos de confiança de 95% segundo a estimativa estratificada (Olofsson et al., 2014; Stehman, 2014). Cabe registrar que a avaliação de acurácia da classe Pastagem de nível 2 na linha 10 m do MapBiomas não foi publicada (a avaliação independente da Coleção 4 foi realizada ao nível 1, com acurácia global de 91,8%; IC95% 89,5–94,1%; Pantanal 82,3%; Cerrado 85,0%), configura-se a validação ora proposta como preenchimento direto dessa lacuna metodológica para o território de estudo.

#### 4.3.3 Consolidação do mapa de pastagens

O mapa consolidado resultará de três procedimentos, todos registrados em camada de auditoria separada do produto original: (i) filtro de consistência interanual com regra de persistência mínima de dois anos (Seção 4.4.1), destinado à supressão de ruído interanual sem eliminação de conversões reais; (ii) filtro de área mínima mapeável de 0,25 ha, em conformidade com a MMU da Coleção 4; e (iii) correções pontuais restritas a erros grosseiros identificados pela validação (estratos com acurácia do usuário < 80%), vedada qualquer reclassificação semântica ampla. Os produtos consolidados serão anualizados (2020–2026), em formato GeoTIFF (raster) e GeoPackage (vetorial), acompanhados de metadados descritivos. A série 2026 será produzida por classificação própria Sentinel-2 — Random Forest replicando o pipeline descrito no ATBD da Coleção 4 — com três salvaguardas: (i) **independência da validação** — a amostra de pontos de 2026 será delineada e rotulada antes do treinamento, sem reuso dos pontos de treino como pontos de teste; (ii) **back-testing** — o mesmo modelo será avaliado nos anos já validados (2020–2025) como medida de transferibilidade temporal, com calibração da distribuição de probabilidades quando necessário; e (iii) amostragem de treino para 2026 estratificada por classe (não apenas por transição, evitando viés de amostragem para o mapa do ano). O produto é rotulado como extensão analítica da coleção oficial (que encerra em 2025).

O produto GGC-30m do Global Pasture Watch será empregado exclusivamente como (i) **verificação cruzada** do mapa consolidado (matriz de concordância 2×2 e quantificação das áreas de discordância, por classe de pastagem cultivada/natural) e (ii) **covariável** para a distinção pasto cultivado/nativo nos indicadores; nenhuma análise será condicionada ao GGC (a condicionalidade permanece no mapa consolidado da Seção 4.3.3), evitando a mistura das definições incompatíveis de "pastagem" entre os dois programas.

### 4.4 Análise de persistência e transições (item 3)

#### 4.4.1 Definição operacional das trajetórias

A análise operará sobre um raster anual de condição (extensão × vigor), obtido pela junção do mapa consolidado (Seção 4.3.3) com o raster de vigor (Seção 4.6) e, para contexto histórico (1985–2025), com a Coleção 11 (30 m). As trajetórias, seus limiares e suas regras de decisão constam da Tabela 2.

**Tabela 2.** Classes de trajetória (livro de limiares L1).

| Código | Trajetória | Definição operacional |
|---|---|---|
| T1 | Pastagem persistente | classe Pastagem nos anos N, N−1 e N−2 (persistência ≥ 3 anos) |
| T2 | Conversão vegetação nativa → pastagem | transição para a classe 15 com persistência ≥ 2 anos |
| T3 | Conversão pastagem → outro uso | transição da classe 15 para Agricultura, Área Não Vegetada ou Urbanizada, com persistência ≥ 2 anos |
| T4 | Pastagem em regeneração/abandono | transição da classe 15 para classe natural ou Mosaic of Uses associada a tendência estrutural de ganho de altura (Seção 4.7) |
| T5 | Flutuação interanual (ruído) | mudança de classe não confirmada em ≥ 2 anos; excluída das transições reportadas |
| T6 | Mudança de condição | classe 15 estável com transição entre classes de vigor (perda: vigor médio→baixo; ganho: vigor baixo→médio/alto); avaliada apenas em pixels não alagados no ano (máscara de inundação — Seção 4.6.2) |

#### 4.4.2 Procedimentos analíticos

1. **Matriz de transição anual** por unidade de análise, codificada segundo a convenção do MapBiomas — código da transição = (classe do ano I × 100) + classe do ano II (ex.: 315 = Floresta→Pastagem; 1518 = Pastagem→Agricultura) — assegurando interoperabilidade com os produtos públicos de transição da plataforma.
2. **Análise de sequência de classes por pixel** (número de classes, número de mudanças, áreas estáveis), recomputada para 2020–2026 na linha 10 m e para 1985–2025 na linha 30 m.
3. **Matriz de transição de vigor 3×3** (baixo, médio, alto) entre pares de anos consecutivos, restrita à máscara de pastagem persistente (T1), gerando os indicadores de degradação progressiva e de recuperação. O desenho segue a abordagem de anomalias e tendência desenvolvida para o Cerrado por Pereira et al. (2018).
4. **Controle de ruído e erros de classificação:** (i) regra de persistência mínima de dois anos para toda transição reportada; (ii) suavização modal em janela 3×3×3 prévia à contagem; (iii) sinalização de transições improbáveis bidirecionais (natural→antrópico→natural em intervalo ≤ 2 anos); (iv) verificação visual das transições identificadas nas propriedades, na forma do protocolo da Seção 4.3.2, antes do reporte final; (v) **fechamento de série** — as transições identificadas na janela 2025–2026 não podem ser confirmadas pela regra de persistência futura (não há "ano seguinte" para confirmar) e serão reportadas com qualificador de provisórias, sujeito a confirmação na próxima atualização; e (vi) **sensibilidade da regra de persistência** — todas as quantificações serão recursadas com persistência mínima de 1 e de 3 anos, reportadas como faixa (livro L1), caracterizando o efeito da decisão sobre os indicadores I2 e I3.

**Produtos:** mapas de transição em cada par de anos consecutivos (GPKG/GeoTIFF); tabelas de área por município × trajetória; diagramas de Sankey por município.

### 4.5 Produtividade das pastagens: GPP do Global Pasture Watch (item 4)

#### 4.5.1 Fundamentação do produto

Será empregado o produto GGPP-30m (versão 1) do Global Pasture Watch: GPP de pastagens a 30 m, em cadência bimestral (seis composições anuais), série 2000–2022, expresso em gC m⁻² dia⁻¹, com agregação anual em gC m⁻² ano⁻¹ (Isik et al., 2025). O produto deriva de um modelo de eficiência de uso da luz (*light use efficiency*, LUE) na forma GPP = PAR × fAPAR × εLUE, com εLUE derivado de NDVI (série Landsat GLAD ARD-2 livres de nuvens), componentes térmicos provenientes de MOD11A2 e radiação fotossinteticamente ativa do CERES/NASA SYN1deg, recalibrado para pastagens com εLUE_max = 0,86 gC m⁻² dia⁻¹ MJ⁻¹ aplicado como fator de escala editável nos metadados — o que permite recalibração pelo usuário final. A escolha do produto fundamenta-se no fato de ser o único GPP público em 30 m com série anual contínua para pastagens, de já ser empregado internamente pelo MapBiomas no módulo Biomass (Coleções 9–11) e de o consórcio produtor contar com a participação do LAPIG/UFG, cuja experiência de validação em pastagens de Cerrado é diretamente transferível à área de estudo.

#### 4.5.2 Processamento e análise

1. **Agregação e resumo zonal:** soma anual por pixel (2020–2024); médias zonais por propriedade, município e paisagem, restringidas à máscara de pastagem.
2. **Tendência temporal:** regressão de Theil-Sen por pixel e por unidade com teste de Mann-Kendall (α = 0,05) e pré-branqueamento (*prewhitening*, método de Yue-Pilon) para a autocorrelação anual — método consolidado na literatura de detecção de tendências de produtividade em escalas de paisagem (Pereira et al., 2018; Justino et al., 2025). **Poder estatístico declarado:** com n = 7 (janela 2020–2026), a rejeição da hipótese nula só ocorre sob monotonicidade quase perfeita; por isso, a tendência da janela completa será reportada como observação exploratória, e as tendências primárias serão calculadas sobre as séries nativas longas (2000–2022/2024) — sempre reportadas separadamente das janelas com proxy (2023–2026), nunca concatenadas num único teste.
3. **Anomalias interanuais e controle climático:** z-scores anuais por pixel em relação ao baseline 2000–2019 (ou ao triênio basal, no quadro de propriedades); regressão de GPP sobre precipitação (CHIRPS, com componente sazonal defasado) e **extensão alagada** (NDWI/JRC Global Surface Water) — ajustada sobre a **série longa nativa (2000–2022/2024) por região climática, com *partial pooling*** (desvios por unidade), e não apenas na janela do projeto, pois o número de pares anuais disponíveis nesta é insuficiente; n e ICs dos coeficientes serão declarados por unidade. O residual — **porção da produtividade não explicada por clima e alagamento** — constitui indicador de efeito para o reporte (Seção 4.8) e não prova causal isolada. A necessidade do controle decorre do domínio do sinal climático sobre o NDVI/GPP em áreas sazonais (Pereira et al., 2018; Justino et al., 2025).
4. **Integração com estrutura da vegetação:** cruzamento com o GSVH-30m (Seção 4.7), conforme o enquadramento conceitual do próprio consórcio produtor, para distinguir declínio efetivo de produtividade do estrato herbáceo (GPP decrescente com estrutura estável) de realocações de biomassa para o estrato lenhoso (GPP estável com altura crescente — lenhificação), correspondendo às noções de degradação biológica e agronômica (Land & Carbon Lab, 2025).
5. **Calibração local:** quando disponibilizados dados locais (amostras de biomassa, taxas de lotação das propriedades ATG), o GPP será contrastado ponto a ponto e testa-se a recalibração regional de εLUE_max, registrada como versão derivada com metadados próprios.

#### 4.5.3 Incerteza e limitações

A validação publicada do produto, contra 527 torres de fluxo (FluxNet2015, AmeriFlux, ICOS, OzFlux; incluindo 92 torres em pastagens), reporta R² entre 0,51 e 0,70 e RMSE inferior a 2,1 gC m⁻² dia⁻¹ para pastagens, com viés negativo sistêmico atribuído ao εLUE_max herdado do MOD17 e sub-representação declarada de ecossistemas tropicais no conjunto de calibração (Isik et al., 2025). O produto não publica camadas de intervalo de confiança. Adotam-se, por conseguinte: (i) interpretação prioritária de padrões relativos e tendências, e não de magnitudes absolutas; (ii) análise de sensibilidade de ±20% sobre εLUE_max com reporte da robustez das tendências; e (iii) para estimativas absolutas de biomassa seca eventualmente requeridas, utilização da conversão documentada no módulo Biomass do MapBiomas (com fator de conversão declarado), acompanhada da qualificação explícita da incerteza.

#### 4.5.4 Tratamento do término da série

A série formal do produto encerra-se em 2022 (com uGPP listado no catálogo GEE até 2024). O desenho analítico contempla: (i) **hierarquia de fontes** — emprego do produto nativo (uGPP/GPP de pastagem) em todos os anos disponíveis, com teste de consistência de nível no período de sobreposição (2020–2022, desvio reportado) para harmonizar versões, e emprego do proxy **apenas nos anos sem produto nativo**; (ii) para esses anos, extensão analítica mediante proxy de produtividade derivado de Sentinel-2 (NDVI/fAPAR a 10 m dessazonalizado — Seção 4.6), calibrado por regressão local por município no período de sobreposição, com R² e estrutura de resíduos reportados e incerteza propagada — ressalvado de que, por o GPP nativo já conter fAPAR derivado de NDVI, a calibração captura principalmente a relação NDVI→produtividade local (ajuste reportado como tal, não como validação independente); (iii) para os **desfechos de avaliação de impacto** (Seção 4.8), a série de produtividade será construída em **cadeia sensor única** (Sentinel-2, em anomalias, 2020–2026), evitando que a imperfeição da calibração se manifeste como deslocamento de nível em 2023 interpretado como efeito da intervenção — o GPW fica reservado ao contexto, à calibração climática e à validação cruzada; e (iv) monitoramento da publicação de atualizações oficiais do consórcio para substituição das extensões pela série nativa, caso disponível durante a execução.

### 4.6 Condição de vigor das pastagens com Sentinel-2 (item 5)

#### 4.6.1 Posicionamento metodológico

O MapBiomas classifica a Condição de Vigor da Pastagem em três classes (Baixo; Médio; Alto; série 2000–2025) com base na mediana (percentil 50) do EVI do MOD13Q1 mensal, dessazonalizada por decomposição de séries temporais, com preenchimento de lacunas e **normalização por unidade espacial/regional** (estados e regiões climáticas nas Coleções 10–11) (MapBiomas, 2026). Historicamente, o índice normalizado 0–1 por bioma adotava limiares de não degradado (> 0,6), degradação leve (0,5–0,6), moderada (0,4–0,5) e severa (< 0,4) (Santos et al., 2022; Andrade et al., 2013), migrando posteriormente para três classes. Os limites dos referidos limiares não são publicamente documentados, o que impõe replicação formal dos procedimentos em vez de uso direto dos limiares.

A limitação técnica a ser suprimida é o compromisso espacial da base MOD13Q1 (250 m), insuficiente para piquetes e para a escala de manejo em propriedades de dimensões médias, além da frequência útil de observações em estação chuvosa. A presente demanda, portanto, reproduz a estrutura conceitual do produto MapBiomas com Sentinel-2 a 10 m, elevando a sensibilidade à detecção de mudanças nas escalas de propriedade e de piquete.

#### 4.6.2 Processamento (série 2020–2026)

1. **Composições mensais** Sentinel-2 (10 m) por mediana, filtradas por probabilidade de nuvem/sombra (QCM), para 2019–2026.
2. **Índices espectrais:** NDVI (índice primário), EVI e SAVI — robustos à variação do sinal de solo em pastagens (Junges et al., 2016) —, e índices do infravermelho médio (NDII/NDWI; NBR), cuja relevância decorre da captura da fração NPV em pasto com biomassa senescente (Numata et al., 2007), particularmente relevante na estação seca.
3. **Métricas anuais por pixel:** medianas sazonais (estação chuvosa, out–abr; estação seca, jun–set); percentis 75 e 90 da estação chuvosa (proxy do vigor máximo anual, menos sensível a nuvens); percentil 25 da estação seca (proxy de biomassa residual/palha); amplitude sazonal (indicador de fenologia). A priorização da estação chuvosa fundamenta-se na maior separabilidade espectral de estágios de degradação nesse período (Dal Colletto et al., 2020), o SWIR compensando a saturação do NDVI na estação seca.
4. **Dessazonalização, normalização e máscara de inundação:** decomposição STL sobre as séries mensais, em espelho ao procedimento MapBiomas; padronização (z-score) por município e região climática, replicando a estratégia de normalização regional das Coleções 10–11. Será aplicada **máscara de água anual e sazonal** (NDWI sobre as composições; extensão dinâmica do JRC Global Surface Water) sobre todas as composições de vigor, com exclusão dos pixels alagados no ano do cálculo de classes, transições e anomalias — indispensável em razão da supressão do NDVI pela água sobre a lâmina/copa alagada. Nos campos nativos inundáveis (escopo "ampliado"), os indicadores de vigor serão reportados com qualificador de confiabilidade e, nos anos de pulso forte, restritos à porção não alagada. Reconhecendo que a fase do pulso de inundação varia interanualmente em relação às janelas climatológicas fixas, os índices por estação estarão acompanhados da **extensão alagada no ano como covariável** e a interpretação será estratificada em anos de pulso forte e fraco (livro de limiares L2).
5. **Classificação em três classes de vigor:** por **limiares fixos** do índice normalizado — tercis da distribuição regional do período basal 2020–2022, calibrados uma única vez e mantidos fixos ao longo de toda a série —, evitando que a requantificação anual por região gere transições definicionais (relabels sem mudança biofísica). A composição por classe será reportada em paralelo ao índice contínuo (mediana e quantis por unidade), e a composição sob limiar fixo será confrontada com a composição por tercis requantificados à maneira MapBiomas como contraprova documentada (livro de limiares L2). O pipeline é aplicado primeiramente à entrada MOD13Q1 para reprodutibilidade e validação cruzada frente ao produto público da Coleção 11 (asset GEE público), e posteriormente à entrada Sentinel-2 10 m, assegurando a comparabilidade direta exigida para a caracterização de complementaridade.
6. **Controle de ruído interanual:** baseline plurianual (2020–2022) por município; anomalias cumulativas e regressão OLS da tendência 2020–2026, no modelo de Pereira et al. (2018) (que operou anomalias sobre baseline decenal com filtro de Savitzky-Golay); descarte de anos-chave com cobertura de nuvens > 40%; regra de consistência segundo a qual transição de classe só é reportada se confirmada no ano seguinte (±1 classe) sob a máscara de pastagem (Seção 4.3.3) — as transições de vigor na janela 2025–2026 seguem a regra de fechamento de série (Seção 4.4.2, qualificador de provisórias).
7. **Validação:** interpretação visual de ≥ 200 pontos estratificados por classe de vigor (protocolo da Seção 4.3.2) e correlação pixel a pixel (κ ponderado) com o vigor MapBiomas/MODIS sob a mesma máscara; concordância mínima esperada de 0,7, com discordâncias decompostas por diferença de resolução.

**Produtos:** mapa anual de vigor (10 m, três classes), índice contínuo de vigor, tabelas por município e propriedade, e análise comparativa com o produto MapBiomas.

### 4.7 Degradação biofísica pela altura mediana da vegetação — MVH (item 6)

#### 4.7.1 Produto

Será aplicado o índice MVH (*median vegetation height*) na forma do produto GSVH-30m (*Global Short Vegetation Height*) do Global Pasture Watch: mapas anuais (2000–2022; estendidos a 2024) da altura mediana da vegetação rasteira (pastagens, savanas e formações arbustivas) a 30 m, derivados de *ensemble* de dez modelos LightGBM treinados com aproximadamente 32 milhões de segmentos do lidar orbital ICESat-2 ATL08 (~24,8 bilhões de fototons), empregando composições Landsat (GLAD ARD-2), climatologias MODIS e variáveis topográficas (Hunter et al., 2025). O produto inclui a banda de altura (m; fator de escala 0,1; domínio 0–10 m), percentis 5 e 95 (intervalo de predição) e camada de tendência (2000–2024). A opção pela mediana — em detrimento de métricas superiores do perfil lidar — foi validada em 40 sítios de pastagem na bacia do Rio Vermelho (Goiás, Cerrado), ecossistema estruturalmente análogo às pastagens cultivadas do planalto das Cabeceiras (Hunter et al., 2025). As métricas de ajuste reportadas são RMSE de 2,35 m; R² = 0,515; CCC = 0,77, com desempenho superior para alturas de 1–7 m.

#### 4.7.2 Aplicação metodológica

1. **Estatísticas de estrutura por unidade:** média, mediana, percentil 90 e proporção de área acima de limiar de altura, por propriedade, município e classe de pastagem, por ano. **Escopo temporal explícito:** as camadas anuais do GSVH cobrem formalmente até 2022 (versão estendida a 2024 no repositório do consórcio); em consequência, os indicadores estruturais anuais abrangem 2020–2024, e a camada de tendência (2000–2024) constitui o insumo primário do diagnóstico estrutural do período. Para 2025–2026, o estado estrutural será estimado mediante proxy derivado de Sentinel-2 — índice textural (GLCM) e métricas de NPV do infravermelho médio sobre a máscara de pastagem, calibrados por regressão local contra o GSVH no período de sobreposição (2020–2024) —, rotulado como extensão analítica, em analogia ao tratamento adotado para o GPP (Seção 4.5.4), com incerteza propagada e documentada. Os indicadores estruturais por propriedade exigirão **mínimo de 100 pixels válidos de GSVH por propriedade-ano** (abaixo do qual o valor será reportado como insuficientemente amostrado); em nível de piquetes, o produto de 30 m não suporta inferência — os indicadores estruturais são declarados, por construção, de escala de propriedade e municipal.
2. **Classificação bidimensional da degradação biofísica**, conforme o enquadramento do consórcio produtor: (i) **degradação por perda de estrutura (rebaixamento)** — tendência de altura decrescente e estatisticamente significativa associada a queda do vigor herbáceo (Seção 4.6); (ii) **degradação por lenhificação** — tendência de altura crescente associada a queda do vigor herbáceo sem incremento proporcional do GPP (Seção 4.5), correspondendo à invasão lenhosa de pastagens.
3. **Calibração de limiar:** não há limiar de altura publicado para o bioma; os limiares serão calibrados localmente a partir (i) da distribuição regional do MVH (quartil 75 como referência de estado estrutural adequado) e (ii) da validação visual de amostras em mosaico Sentinel-2 (presença/ausência de estrato lenhoso), com análise de sensibilidade de ±30% e registro no livro de limiares L3.
4. **Validação local:** emprego do GEDI L2B (2019–2023) para estatísticas de viés local sobre a área de estudo — caráter de referência declarado como de viés local (o GSVH é calibrado no ICESat-2, de modo que o GEDI não é plenamente independente para a altura média, mas é informativo para o viés na área), com protocolo publicado: filtros de qualidade (quality_flag; degrade_flag), sensibilidade do feixe (beam_sensitivity ≥ 0,95), pareamento espaço-temporal footprint–pixel (distância máxima ≤ 15 m; passo anual) e mínimo de três footprints por estrato de estrutura; a distribuição irregular das passadas será descrita por estrato.
5. **Função de alerta precoce:** emprego da camada de tendência e dos intervalos de predição como detector de alteração estrutural anterior à mudança de classe de cobertura, aplicado às propriedades ATG.
6. **Restrição de escopo declarada:** o produto carece de aplicação publicada no Pantanal, e seu desempenho é inferior abaixo de 0,5 m e em campos nativos inundáveis da planície; nessas áreas, os resultados serão acompanhados de qualificador de confiabilidade (contraste GEDI, inspeção visual, NDWI máximo/inundação), sendo o cenário de maior adequação o das pastagens cultivadas do planalto.

**Produtos:** mapa anual de MVH recortado; mapa de estado estrutural (graminídea rasa; graminínea madura; lenhificação; estruturalmente rebaixado); tabela de indicadores estruturais por unidade.

### 4.8 Indicadores para o reporte de impactos da Agropecuária Responsável (item 8)

#### 4.8.1 Desenho de avaliação

A atribuição causal exige grupo de comparação. O desenho contempla:

1. **Períodos:** basal (2020–2022) e pós-intervenção, ajustados à cronologia de entrada de cada propriedade na ATG (precondição — Seção 3.1).
2. **Grupo de controle pareado:** três a cinco propriedades não participantes por propriedade ATG, selecionadas com **distância mínima declarada** (raio > 10 km ou ajuste por contiguidade), para reduzir o risco de **espalhamento (*spillover*)** — a ATG é o tipo de intervenção que difunde por contiguidade, violação potencial do princípio SUTVA cuja possibilidade e sentido de viés serão declarados; pareamento por similaridade em área (± 30%), município e valores basais de vigor, produtividade e extensão de pastagem.
3. **Estimador:** diante da adoção escalonada da intervenção, serão empregados **estimadores apropriados à adoção escalonada — Callaway–Sant'Anna / *event-study*** — em lugar da diferença-em-diferenças de dois períodos, cuja agregação simples é enviesada sob heterogeneidade de efeito no tempo; o desfecho será construído em cadeia sensor única (Sentinel-2, em anomalias — Seção 4.5.4), evitando deslocamento de nível na fronteira de produto.
4. **Pré-condições estatísticas:** teste de tendências paralelas no pré-período (dois deltas anuais disponíveis por propriedade; quando indeterminável, declarado formalmente); declaração de N de propriedades e do **efeito mínimo detectável** (calculados após o recebimento dos polígonos); desfechos calculados por unidade de manejo quando houver polígonos de piquetes disponíveis, e declaração de **diluição ecológica** (efeito médio diluído no mosaico da propriedade) quando não houver.
5. **Inferência:** ICs por bootstrap em nível de propriedade (respeitando a amostra pequena) com correção para testagem múltipla no painel de indicadores. Os resultados serão apresentados como efeitos estimados, condicionados à extensão completa da série 2025–2026.

#### 4.8.2 Painel de indicadores

**Tabela 3.** Painel proposto de indicadores (P: paisagem; M: município; Pr: propriedade).

| # | Indicador | Escalas | Método de cálculo |
|---|---|---|---|
| I1 | Extensão de pastagem (ha; %) | P/M/Pr | Mapa consolidado (4.3) |
| I2 | Conversão vegetação nativa → pastagem | P/M/Pr | Transições, persistência ≥ 2 anos (4.4) |
| I3 | Conversão pastagem → outro uso | P/M/Pr | Transições (4.4) |
| I4 | Proporção de pastagem em vigor baixo/médio/alto | P/M/Pr | Vigor Sentinel-2 (4.6) + referência MapBiomas |
| I5 | Trajetória de vigor (degradação/recuperação) | P/M/Pr | Matriz de vigor (4.4) |
| I6 | GPP médio anual da pastagem | P/M/Pr | GGPP-30m + extensão (4.5) |
| I7 | Tendência de GPP (Theil-Sen; Mann-Kendall; ajuste por CHIRPS) | P/M/Pr | 4.5 |
| I8 | Residual de produtividade não explicado por clima e alagamento | P/M/Pr | Regressão climática na série longa; indicador de efeito, não prova causal isolada (4.5) |
| I9 | Área sob degradação estrutural (rebaixamento; lenhificação) | P/M/Pr | GSVH/MVH (4.7) |
| I10 | Área de pastagem recuperada (ascensão ≥ 2 classes de vigor) | P/M/Pr | 4.4 × 4.6 |
| I11 | Desempenho relativo (GPP sob vigor alto vs. baixo) | Pr | 4.5 × 4.6 |
| I12 | Área de alerta estrutural precoce | Pr | Tendência GSVH + percentil 95 (4.7) |

Os entregáveis correspondentes compreendem: painel tabular (propriedade × ano × indicador; município × ano; paisagem × ano, em Excel/CSV); fichas individuais de propriedade com a série 2020–2026 dos indicadores; carta temática e mapas de estado por município (JPEG 300 dpi; projeto PPKX); e recomendações sobre a frequência de reporte (anual para o painel; continuado para alertas estruturais).

#### 4.8.3 Análises comparativas multiescala (item 7 do cronograma)

As quantificações por escala serão consolidadas em uma análise comparativa dedicada, com procedimentos padronizados:

1. **Hierarquia de agregação consistente:** todos os indicadores (I1–I12) serão calculados do pixel à paisagem por composição zonal aditiva (áreas) ou por médias ponderadas por área (intensidades) — fórmula de ponderação explícita nos metadados —, garantindo que as somas municipais reproduzam os valores da paisagem dentro de erro de arredondamento documentado (condição verificada a cada versão do painel, para métricas de área; para as médias de intensidade, a aditividade vale pela ponderação declarada). Nos cruzamentos entre produtos de 10 m (extensão, vigor) e de 30 m (GPP, MVH), a **granulação de referência será o raster de 30 m** (remoção por maioria do raster de 10 m), com registro documentado da perda de detalhe.
2. **Análise de posição relativa:** cada propriedade ATG será posicionada em relação à distribuição municipal e da paisagem por quantis (percentis 25, 50 e 75) e classificação em tercis por indicador — permitindo verificar, por exemplo, se propriedades assistidas superam a mediana municipal em vigor, GPP e estado estrutural.
3. **Análise inter-municipal:** ranking municipal por indicador no período basal e no período pós, com decomposição das diferenças em componente de área (extensão de pastagem) e componente de intensidade (vigor/GPP), ilustrada em diagramas de Sankey de transição por município.
4. **Confronto com a unidade de paisagem:** comparação das trajetórias das propriedades ATG contra a média da paisagem como referência de segunda ordem (além do grupo pareado da Seção 4.8.1), contextualizando o desempenho local na dinâmica regional.
5. **Produtos comparativos:** tabela-resumo multiescala por ano; gráficos de dispersão propriedade × município × paisagem por indicador; mapas mosaico com hierarquia visual das três escalas.

## 5. Controle de qualidade, gestão de dados e incertezas

1. **Reprodutibilidade:** todos os processadores serão implementados em GEE e versionados em repositório GitHub entregue ao contratante, com documentação por script.
2. **Auditoria de alterações:** toda correção sobre produtos de terceiros (MapBiomas, GPW) será mantida em camada própria, preservando-se o produto-fonte.
3. **Revisão cruzada:** mapas e indicadores-chave (extensão, vigor, estrutura, GPP) serão verificados por dois analistas antes da homologação.
4. **Livro de limiares e análises de sensibilidade mínimas:** registro versionado (L1–L3) de todas as decisões de limiar, com justificativa. As análises de sensibilidade obrigatórias compreendem: (i) limiares de vigor — regra fixa (baseline) vs. requantificação anual, deslocamento de limiar (±0,05; tercis→quartis), exclusão de um ano do baseline; (ii) regra de persistência de transição — 1, 2 e 3 anos; (iii) limiar de estrutura MVH — ±30%; (iv) εLUE_max — ±20%; (v) parâmetros de pareamento do desenho de avaliação — raio de controle e margem de similaridade. Os indicadores serão reportados como estimativa central acompanhada do intervalo dado pela sensibilidade.
5. **Metadados e formatos:** GeoPackage/Shapefile (vetorial), GeoTIFF (raster), Excel/CSV (tabelas), JPEG 300 dpi (mapas), PPKX (projetos de cartografia), metadados descritivos em Excel, e **PDF editável com documentos fonte em Word (.docx)** para os relatórios técnicos (Produtos 1 e 2) — atendendo integralmente às especificações de entrega da carta convite.
6. **Limitações reconhecidas** (transparência metodológica): (i) término da série oficial de GPP em 2022/2024, exigindo extensão analítica 2023–2026 com incerteza declarada; (ii) ausência de aplicação publicada do MVH no Pantanal e degradação do desempenho abaixo de 0,5 m, mitigadas por calibração local e qualificação de confiabilidade; (iii) não publicação dos limiares de vigor do MapBiomas, superada por replicação formal dos procedimentos; (iv) inferência causal condicionada à viabilidade do pareamento e à extensão da série; (v) a classe Pastagem não discrimina pastagens cultivadas de campos nativos — limitação parcialmente contornada pela definição dos dois escopos de mapeamento (Seção 4.3.1).

## 6. Resultados esperados e aplicações

Os resultados esperados compreendem: (i) mapa anual consolidado e validado de extensão de pastagens (2020–2026), com estimativas de acurácia inéditas para o território na linha 10 m; (ii) quantificação de transições e trajetórias, incluindo conversões, recuperações e mudanças de condição; (iii) caracterização espaço-temporal da produtividade (GPP), com decomposição climática/manejo; (iv) mapas de vigor a 10 m e de estado estrutural (MVH); e (v) painel de indicadores multiescala com desenho de avaliação de impactos. Esses resultados subsidiarão: o monitoramento de impactos e o reporte das ações sistêmicas de Agropecuária Responsável; a priorização espacial de investimentos em recuperação de pastagens e intensificação sustentável; e a construção de linhas de base compatíveis com marcos contábeis e de reporte (inclusive compatibilidade com a janela temporal de vinte anos empregada em protocolos de contabilidade de carbono, dada a extensão 2000–2022 dos produtos do Global Pasture Watch).

## 7. Referências

Aguiar, D. A.; Mello, M. P.; Nogueira, S. F.; Gonçalves, F. G.; Adami, M.; Rudorff, B. F. T. (2017). MODIS time series to detect anthropogenic interventions and degradation processes in tropical pasture. **Remote Sensing**, 9(1), art. 73. https://doi.org/10.3390/rs9010073

Andrade, R. G.; Leivas, J. F.; Garçon, E. A. M.; Bayma, G.; Loebmann, D. G. S. W.; Vicente, L. E.; Bolfe, É. L.; Victoria, D. de C. (2013). Indicativo de degradação de pastagens a partir de dados Spot Vegetation. *Anais do XVI Simpósio Brasileiro de Sensoriamento Remoto*, Foz do Iguaçu. São José dos Campos: INPE, p. 6917–6922.

Dal Colletto, L. C.; Galdino, S.; Oliveira, J. E. S.; Barroso, P. A. V. (2020). Estimativa do NDVI utilizando imagens do Sentinel-2 e do SIG SNAP para avaliação de estádios de degradação de pastagens em Alcinópolis-MS. *Anais do 14º Congresso Interinstitucional de Iniciação Científica (CIIC)*. Embrapa (projeto GeoPasto Cerrado).

Hunter, M. O.; Parente, L.; Ho, Y.-F.; Bonannella, C.; Ferreira, L. G.; Morton, D.; Consoli, D.; Sloat, L. (2025). Global 30-m annual median vegetation height maps (2000–2022) based on ICESat-2 data and Machine Learning. **Scientific Data**, 12(1), art. 1470. https://doi.org/10.1038/s41597-025-05739-6

Isik, M. S.; Parente, L.; Consoli, D.; Sloat, L.; Mesquita, V. V.; Ferreira, L. G.; Sabbatini, S.; Stanimirova, R.; Teles, N. M.; Robinson, N.; Costa Junior, C.; Hengl, T. (2025). Light use efficiency (LUE) based bimonthly gross primary productivity (GPP) for global grasslands at 30 m spatial resolution (2000–2022). **PeerJ**, 13, e19774. https://doi.org/10.7717/peerj.19774

Justino, S. T. P.; Silva, R. B.; Guerrini, I. A.; da Silva, R. B. G.; Simões, D. (2025). Monitoring environmental degradation and spatial changes in vegetation and water resources in the Brazilian Pantanal. **Sustainability**, 17(1), art. 51. https://doi.org/10.3390/su17010051

Junges, A. H.; Bremm, C.; Fontana, D. C.; Oliveira, C. A. O.; Schaparini, L. P.; Carvalho, P. C. de F. (2016). Temporal profiles of vegetation indices for characterizing grazing intensity on natural grasslands in Pampa biome. **Scientia Agricola**, 73(4), 332–337. https://doi.org/10.1590/0103-9016-2015-0213

Land & Carbon Lab (2025). *New global data provides the best view yet of vegetation height outside of forests*. World Resources Institute, 5 set. 2025. https://landcarbonlab.org/insights/global-short-vegetation-height-outside-forest/

MapBiomas (2026a). *ATBD — MapBiomas 10-meters Algorithm Theoretical Basis Document, Collection 4, v. 1.1*. https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/ATBD-Collection-4-Sentinel-v1.1.pdf

MapBiomas (2026b). *ATBD — Apêndice Pastagem | MapBiomas 30 m — Coleção 11*. https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/Pasture-Appendix-ATBD-Collection-11-V1.pdf

MapBiomas (2026c). *ATBD — Apêndice Análise de Acurácia | MapBiomas 30 m — Coleção 11*. https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/Accuracy-Assessment-Appendix-Collection-11-v1.pdf

MapBiomas (2026d). *Condição de Vigor da Pastagem*. https://brasil.mapbiomas.org/iniciativas-e-produtos/cobertura-e-uso-da-terra/pastagem/condicao-de-vigor/

Nogueira, S. H. M.; Parente, L. L.; Ferreira, L. G. (2017). Temporal Visual Inspection: uma ferramenta destinada à inspeção visual de pontos em séries históricas de imagens de sensoriamento remoto. *Anais do XXVII Congresso Brasileiro de Cartografia*, Rio de Janeiro, p. 624–628. Código: https://github.com/lapig-ufg/tvi

Numata, I.; Roberts, D. A.; Chadwick, O. A.; Schimel, J.; Sampaio, F. R.; Leonidas, F. C.; Soares, J. V. (2007). Characterization of pasture biophysical properties and the impact of grazing intensity using remotely sensed data. **Remote Sensing of Environment**, 109(3), 314–327. https://doi.org/10.1016/j.rse.2007.01.013

Olofsson, P.; Foody, G. M.; Herold, M.; Stehman, S. V.; Woodcock, C. E.; Wulder, M. A. (2014). Good practices for estimating area and assessing accuracy of land change. **Remote Sensing of Environment**, 148, 42–57. https://doi.org/10.1016/j.rse.2014.02.015

Parente, L.; Silva, A. P.; Baumann, L.; Lopes, V.; Silva, E.; Nogueira, S.; Mesquita, V.; Ferreira, L. (2021). *Multi-decade Land Use and Land Cover Samples for Brazil based on a stratified sampling design and visual interpretation of Landsat data (1985–2018)*. Zenodo (dataset, v. 1.0.1). https://doi.org/10.5281/zenodo.5136666

Parente, L.; Sloat, L.; Mesquita, V.; Consoli, D.; Stanimirova, R.; Hengl, T.; Bonannella, C.; Teles, N.; Wheeler, I.; Hunter, M.; Ehrmann, S.; Ferreira, L.; Mattos, A. P.; Oliveira, B.; Meyer, C.; Şahin, M.; Witjes, M.; Fritz, S.; Malek, Z.; Stolle, F. (2024). Annual 30-m maps of global grassland class and extent (2000–2022) based on spatiotemporal Machine Learning. **Scientific Data**, 11(1), art. 1303. https://doi.org/10.1038/s41597-024-04139-6

Pereira, O. J. R.; Ferreira, L. G.; Pinto, F.; Baumgarten, L. (2018). Assessing pasture degradation in the Brazilian Cerrado based on the analysis of MODIS NDVI time-series data. **Remote Sensing**, 10(11), art. 1761. https://doi.org/10.3390/rs10111761. **Errata:** *Correction*, **Remote Sensing**, 11(21), art. 2491, 2019. https://doi.org/10.3390/rs11212491

Santos, C. O. dos; Mesquita, V. V.; Parente, L. L.; Pinto, A. de S.; Ferreira, L. G. (2022). Assessing the wall-to-wall spatial and qualitative dynamics of the Brazilian pasturelands 2010–2018, based on the analysis of the Landsat data archive. **Remote Sensing**, 14(4), art. 1024. https://doi.org/10.3390/rs14041024

Stehman, S. V. (2014). Estimating area and map accuracy for stratified random sampling when the strata are different from the map classes. **International Journal of Remote Sensing**, 35(13), 4923–4939. https://doi.org/10.1080/01431161.2014.930207

WWF-Brasil (2026). **Carta Convite SC 006284 — Mapeamento de pastagens nas Cabeceiras do Pantanal (MT).** Brasília, 30/10/2026.
