# Laudo de Avaliação Metodológica e Recomendações de Aprimoramento

**Objeto:** metodologia para o mapeamento anual da extensão, da condição biofísica e da produtividade das pastagens nas Cabeceiras do Pantanal (MT), 2020–2026 — resposta à Carta Convite SC 006284 (WWF-Brasil)
**Referência avaliada:** `metodologia_pastagens_cabeceiras_mt_cientifica_v2.md` (rev. de 26/11/2026) e `Metodologia_Pastagens_Cabeceiras_Pantanal_SC006284.docx`
**Método de avaliação:** revisão adversarial independente (16 achados auditados), verificação bibliográfica primária (Crossref/scielo/Embrapa) e auditoria de conformidade com os preceitos documentados do LAPIG/UFG e da rede MapBiomas
**Data:** 26 de novembro de 2026

---

## 1. Veredicto global

A base metodológica avaliada é **cientificamente correta e executável** na sua arquitetura geral: o portfólio de produtos (MapBiomas Cobertura 10 m — Col. 4; Global Pasture Watch — GGPP-30m e GSVH-30m; Sentinel-2; CHIRPS) é apropriado, as fontes estão corretamente caracterizadas (resolução, período, acurácia e viés declarados a partir dos papers primários) e os seis itens do cronograma da carta convite contam com protocolos dedicados. As 16 fragilidades identificadas na revisão adversarial — cinco críticas — foram corrigidas na versão vigente (Seção 3 deste laudo). Permanecem, contudo, **sete oportunidades de aprimoramento formalmente recomendadas** (Seção 4), três das quais de prioridade alta por tocarem na conformidade com os preceitos LAPIG/UFG e no desenho de avaliação de impactos, o ponto de maior exigência da carta convite.

## 2. Adequação científica da carta convite (contexto da avaliação)

O documento metodológico deve, por contrato, responder à carta convite. Três imprecisões técnicas da própria carta foram compensadas no desenho e merecem esclarecimento formal junto ao contratante, sob pena de divergência de expectativas na avaliação do Produto 2:

1. **"Índice MVH"** — a carta trata o MVH como índice a ser "aplicado" às áreas de pastagem, sem caracterizá-lo. O MVH (*median vegetation height*) é, na verdade, o produto GSVH-30m do Global Pasture Watch (Hunter et al., 2025): mapas anuais a 30 m derivados de ICESat-2 ATL08 e *ensembles* LightGBM, com camadas de incerteza (p05/p95) e de tendência — **não** um índice computável sobre Sentinel-2 a 10 m, como a redação pode sugerir em conjunto com o item 5 da carta. A metodologia opera o produto em sua especificação real e define proxy Sentinel-2 (GLCM/NPV) apenas para os anos sem camada nativa (extensão analítica rotulada).
2. **Janela temporal 2020–2026 vs. disponibilidade de dados** — a última coleção Sentinel-2 do MapBiomas (Col. 4) cobre 2017–2025; o GPP do GPW, 2000–2022 (uGPP listado até 2024); o GSVH, 2000–2022 (estendido a 2024). Nenhuma proposta que ignore esses cortes seria cientificamente defensável. A metodologia fecha a lacuna 2026 por classificação com Random Forest (com validação independente) e 2023–2026 por extensões analíticas calibradas, rotuladas como tais.
3. **"Validação por inspeção visual ... e consolidação"** — a carta exige a operação sem definir desenho amostral, nem meta de precisão, nem tratamento de anos sem validação. A metodologia supre a lacuna com protocolo estratificado (Olofsson et al., 2014; Stehman, 2014) e regra de estabilidade para anos intermediários.

**Recomendação a WWF:** registrar em ata/atendente essas três compensações metodológicas como interpretações acordadas, antes da assinatura.

## 3. Fragilidades identificadas na revisão adversarial e seu estado atual (registro)

| Cod. | Achado | Gravidade original | Estado na versão avaliada |
|---|---|---|---|
| A1 | Vigor por tercis anuais por região → composição ~33/33/33 por construção; transições de vigor definicionais | Crítica | **Corrigido** — limiares fixos calibrados no baseline 2020–2022; contraprova com regra MapBiomas documentada |
| A2 | Proxy de GPP circular e descontínuo na fronteira 2022/2023, contaminando o desenho de avaliação | Crítica | **Corrigido** — desfechos em cadeia sensor única (Sentinel-2, anomalias); GPW em contexto/calibração; R² e resíduos reportados |
| A3 | Regressão GPP~CHIRPS sem n, forma funcional, lags nem covariável de alagamento; n < 7 na janela do projeto | Crítica | **Corrigido** — regressão na série longa (2000–2022/2024) por região climática com *partial pooling*; precipitação defasada + extensão alagada; n e ICs declarados |
| A4 | Estimador de efeito sem N, sem teste de tendências paralelas, sem controles de espalhamento nem de diluição de mosaico | Crítica | **Corrigido** — estimador de adoção escalonada (Callaway–Sant'Anna/*event-study*); distância mínima dos controles; teste de tendências paralelas; N e efeito mínimo detectável como precondição |
| A7 | Ausência de máscara de inundação para vigor e GPP (pulso do Pantanal) | Crítica | **Corrigido** — máscara NDWI/JRC Global Surface Water anual e sazonal; covariável de extensão alagada; T6 restrito a pixels não alagados |
| A5 | Poder estatístico da janela 2020–2026 (n = 7) não declarado; séries nativa e proxy concatenadas no teste | Importante | **Corrigido** — pré-branqueamento (Yue-Pilon); poder declarado; tendências separadas por cadeia |
| A6 | 400 pontos/ano não sustentam IC±5% na classe Pastagem (apenas global); 3 de 7 anos sem validação | Importante | **Corrigido** — n ≈ 700–900 nos anos focais (alocação de Olofsson); meta de precisão reformulada; anos intermediários com amostragem reduzida + regra de estabilidade testada |
| A8 | Janelas estacionais fixas vs. variabilidade da fase do pulso de inundação | Importante | **Corrigido** — estratificação por ano de pulso forte/fraco; covariável de fase |
| A9 | Classificação 2026: risco de acurácia circular e viés de amostragem de treino | Importante | **Corrigido** — amostra de validação independente; back-testing 2020–2025 |
| A10 | Papel do GGC-30m subdeterminado; risco de mistura de definições de "pastagem" | Importante | **Corrigido** — GGC restrito a verificação cruzada e covariável; condicionalidade vedada |
| A11 | MVH de 30 m sem n mínimo por propriedade; GEDI sem protocolo | Importante | **Corrigido** — mínimo de 100 pixels/propriedade-ano; protocolo GEDI completo |
| A12 | Sensibilidade ausente para limiares de vigor e regras de persistência | Importante | **Corrigido** — cinco análises de sensibilidade obrigatórias especificadas |
| A13 | Precondições de dados do contratante sem plano de degradação | Importante | **Corrigido** — Seção 3.1 com tabela de insumos, formato e fallback |
| A16 | Harmonização 10 m × 30 m não especificada | Importante | **Corrigido** — granulação de referência de 30 m; ponderação explícita |
| A14 | Faltam formatos "PDF editável" e "fonte Word" da carta | Menor | **Corrigido** — incluídos na Seção 5 |
| — | Fechamento de série (transições 2025–2026 sem confirmação futura) | Importante | **Corrigido** — qualificador de provisórias; faixa por persistência de 1/2/3 anos |

## 4. Melhorias formalmente recomendadas (não incorporadas ainda)

### P1 — Prioridade alta

**R1. Incorporar o Índice de Degradação por propriedade no estilo LAPIG/UFG (conformidade com o Apêndice Pastagem do ATBD do MapBiomas, seção 8.1, de autoria LAPIG).** O preceito LAPIG classifica a condição das propriedades por um índice de degradação calculado sobre os limites do CAR (Cadastro Ambiental Rural), **ponderando-se a área de pasto em cada classe de degradação pela área total de pasto da propriedade** (ATBD Apêndice Pastagem Col. 11, seção 8.1; detalhado em Santos et al., 2022). A fórmula fechada e os limiares de corte não são publicados no ATBD [NÃO CONFIRMADO] — o que valida a construção formal de um índice próprio documentado. Recomendação: acrescentar indicador I13 — Índice de Degradação por Propriedade (IDP), calculado como média ponderada das classes de vigor sob os limites do CAR fornecidos pelo contratante, série 2020–2026, com limiares registrados no livro L2 e equação explícita nos metadados.

**R2. Calibrar os limiares fixos de vigor com a distribuição histórica (2000–2019) da condição, não apenas com o triênio basal.** O preceito LAPIG/Pereira et al. (2018) opera com baseline decenal. O triênio 2020–2022 é curto e potencialmente atípico. Recomendação: calibrar os limiares de vigor com a distribuição de 2000–2019 do asset público de vigor MapBiomas (MOD13Q1, Col. 11 — disponível), reescalada para a norma Sentinel-2, e registrar a decisão no livro L2. Isto reforça a defensabilidade dos limiares sem custo de processamento relevante.

**R3. Protocolo de intérpretes — conformidade com o TVI/LAPIG.** O protocolo verificado da rede MapBiomas/LAPIG é: validação com **5 intérpretes por ponto e consenso ≥ 4 votos** (5.000 pontos da avaliação 30 m; ATBD Apêndice Pastagem); treino com 3 intérpretes; rotina geral de acurácia com 3 analistas + supervisor; e o fluxo temporal do TVI registra **o ano de mudança de classe** na série (não classificação ano a ano — Nogueira et al., 2017, CBC 2017). O desenho atual prevê 2 intérpretes + 1 sênior em conflito — desvio documentável, mas abaixo do padrão. Recomendação: (i) elevar a 3 intérpretes independentes, com registrador de ano de mudança por ponto (fluxo TVI), nos estratos de transição e classe Pastagem dos anos focais; (ii) quando 2+1 for mantido por orçamento, registrar a concordância inter-interprete (κ) por estrato como medida de qualidade da rotulagem, e declarar o desvio do protocolo de referência.

### P2 — Prioridade média

**R4. Especificar os parâmetros da classificação 2026 em linha com o ATBD do tema Pastagem 10 m (Coleção 4), que já foi lido na íntegra:** 164 métricas espectro-temporais (76 da série 30 m + 88 novas, incluindo bandas *red-edge* e SATVI para pasto seco/senescido), ~60.000 amostras + 4.718 pontos de intervenção, **4.752 modelos por região (cartas IBGE 1:250.000) e por ano**, filtro mediana espaço-temporal 3×3×5 e corte de probabilidade > 51%. Declarar esses parâmetros (ou os equivalentes utilizados) tornaria a extensão analítica 2026 auditável perante o contratante e comparável à coleção oficial.

**R5. Contraste com o Atlas Brasil das Pastagens (LAPIG/UFG).** O Atlas — confirmado como série de **vigor (Alto/Médio/Baixo) 2010–2023** com rebanho municipal em Unidade Animal (UA, 1985–2023, integrando PPM e Censo Agropecuário do IBGE) — permite dois usos: (i) validação de consistência do painel municipal 2020–2023 contra o Atlas (correlação de rangos e diferenças de nível); e (ii) acréscimo opcional de indicador de carga animal (UA/ha de pastagem) por município, no preceito PPP/LAPIG de integrar vigor × rebanho na escala territorial.

**R6. Painel público e scripts versionados em repositório aberto.** O preceito da rede MapBiomas/LAPIG é transparência operacional (scripts nos repositórios GEE, assets públicos). Recomenda-se entregar os scripts em repositório de GitHub dedicado (além de cópia ao contratante) e publicar dashboard GEE read-only (aplicações.mapbiomas.org-style) para revisão pelos parceiros do projeto.

**R7. Painel de indicadores com metadados normalizados.** Adicionar dicionário de dados e metadados em padrão descritivo (ex.: elementos ISO 19115 simplificados) para os GeoTIFF/GPKG entregues, reduzindo a fricção de reuso pela equipe do WWF.

### P3 — Prioridade baixa (refinamento)

**R8. Documentar o desenho de composições de Sentinel-2 segundo a regra da Col. 4** (mosaico anual com janela de seis meses e quartis de NDVI para mediana seca/chuvosa), em vez de janelas estacionais puras — melhora a comparabilidade com a coleção oficial. Alternativa aceitável: manter as janelas estacionais e documentar a diferença como característica do produto derivado.

**R9. Registrar a decisão sobre o uso do κ na validação.** A rede MapBiomas desaconselha o κ como métrica de acurácia global (Pontius & Millones, 2011); a metodologia o emprega apenas como medida de concordância entre produtos (vigor Sentinel-2 × vigor MapBiomas) e entre intérpretes — situação em uso correto, a ser explicitada no texto para evitar questionamento de revisores.

**R10. Considerar o *benchmark* de acurácia por município** — além da estimativa da paisagem, reportar ICs por município prioritário (ponderação amostral), com aviso de precisão reduzida, dado o interesse declarado da carta na informação municipal.

### Âncoras operacionais LAPIG verificadas (aproveitamento direto)

O levantamento primário (26/11/2026) trouxe três âncoras numéricas publicadas, imediatamente aproveitáveis na metodologia:

1. **Âncora estrutural para o MVH/pasto:** o ATBD do Apêndice Pastagem da linha 10 m (Col. 4) exclui amostras de Pastagem com **altura de vegetação > 4 m** e o Apêndice Cerrado exclui Formação Campestre com altura > 3 m (filtros de consistência de amostragem com GEDI/GPV altura curta). Consequentemente, o limiar operativo `MVH > 4 m = pixels inconsistente com a definição de Pastagem do MapBiomas` tem lastro documentado e pode ancorar a calibração do L3, em complemento à distribuição regional.
2. **Fator de conversão para biomassa seca:** o módulo Biomass/LAPIG converte o uGPP em biomassa seca com fator composto 0,0115 — equivalente a LUE de 0,5 gC m⁻² dia⁻¹ MJ⁻¹, conteúdo de carbono de 43% (Brachiaria brizantha; ajustado das Coleções 10–11) e acumulação anual — expresso em **t de biomassa seca ha⁻¹ ano⁻¹**. Esse fator deve ser o padrão declarado para qualquer estimativa absoluta de biomassa no painel (substituindo a menção genérica à "conversão documentada").
3. **Detalhe de protocolo TVI:** o fluxo do intérprete registra **o ano de mudança de classe na série** (não classificação ano a ano), com regras/critérios definidos a priori; incorporar esse registro na validação melhoraria a consistência com a rotina de referência e reduziria carga de trabalho por ponto.

## 5. Conformidade com os preceitos LAPIG-UFG (levantamento primário — 26/11/2026)

Auditoria da metodologia corrente contra os preceitos verificados nas fontes primárias (ATBD Apêndice Pastagem Col. 11, lido na íntegra; ATBDs do tema Pastagem 10 m e do Apêndice Cerrado da Col. 4; protocolo TVI/CBC 2017; Atlas das Pastagens; Programa de Pesquisa em Pastagens — PPP):

| Bloco LAPIG | Preceito verificado | Status na metodologia avaliada |
|---|---|---|
| A — Classificação | Janela interanual de composição (24 meses na linha 30 m); estação úmida por percentil de NDVI; RF probilístico; estratificação espacial (cena WRS-2 / carta IBGE 250k); filtro mediana espaço-temporal 3×3×5 | **Conforme por aderência ao produto consolidado** (MapBiomas Col. 4); para a extensão própria de 2026, os parâmetros ainda exigem especificação (recomendação R4) |
| B — Vigor | EVI/NDVI dessazonalizado; percentil 50 (mediana); normalização regional (bioma → estado → região climática); classes Alto/Médio/Baixo; anomalias cumulativas com baseline decenal (Pereira et al., 2018) | **Conforme** — dessazonalização, mediana e normalização replicadas; divergência intencional documentada: limiares fixos no baseline 2020–2022 (recomendação R2: recalibrar com 2000–2019) |
| B — Degradação | Critério de trajetória (slope da anomalia cumulativa), não corte absoluto de NDVI; índice por propriedade ponderado sob limites do CAR (ATBD s. 8.1) | **Parcialmente conforme** — trajetória adotada; índice por propriedade/car ausente (R1) |
| B — Biomassa | uGPP → biomassa seca com fator composto declarado (LUE 0,5; C 43%; 0,0115 t MS ha⁻¹ ano⁻¹) | **Conforme com ajuste pendente** — a metodologia cita a conversão sem fixar o fator (ver Âncoras, item 2) |
| C — Validação | Consenso de intérpretes (5 intérpretes, ≥4 votos na validação; 3 no treino; 3 + supervisor na acurácia); TVI com registro do ano de mudança; matriz balanceada; decomposição quantity/allocation (Pontius & Millones, 2011); amostragem estratificada multicritério | **Parcialmente conforme** — estimativa estratificada (Olofsson/Stehman) e decomposição adotadas; número de intérpretes abaixo do padrão (R3); registro do ano de mudança não incorporado |
| D — Transições | Consistência espacial-temporal por filtro mediana; revisão periódica da série de amostras; regra de prevalência entre classes | **Conforme** — filtro, regras de persistência e verificação visual das transições adotadas; revisão de amostras como rotina de QC (Seção 5 do documento) |
| E — Escala municipal/propriedade | Vigor e índices avaliados na escala de propriedade; estatísticas municipais; integração rebanho (UA/ha) | **Parcialmente conforme** — escalas cobertas; índice por propriedade (R1) e carga animal (R5) pendentes |
| F — Infraestrutura | GEE; scripts abertos; TVI/inspeção visual própria | **Conforme** — GEE + repositório versionado entregue; dashboard recomendado (R6) |

**Conclusão de conformidade:** a metodologia opera dentro dos preceitos LAPIG/UFG na estrutura (blocos A, D e F), com desvios **documentados e justificados** no bloco B (limiares fixos) e duas lacunas de conformidade acionáveis — índice de degradação por propriedade (R1) e protocolo de intérpretes (R3) — que as recomendações deste laudo resolvem sem alterar a arquitetura.

## 6. Riscos residuais declarados (não elimináveis pelas correções)

1. **Dependência de insumos do contratante** — a metade causal do escopo (item 8) permanece condicionada aos insumos da Seção 3.1 (polígonos, cronologia de entrada, registro da intervenção); o plano de degradação está formalizado.
2. **Extensão analítica 2023–2026** — GPP e estrutura são proxy nesses anos; o risco é contido pela cadeia sensor única nos desfechos e pelo monitoramento de atualizações oficiais do GPW, mas a incerteza é intrínseca e será reportada.
3. **MVH em campos nativos inundáveis** — desempenho do produto baixo/médio nessas áreas, mitigado por qualificador de confiabilidade e contraste GEDI; risco residual de interpretação estrutural com menor precisão na planície.
4. **Avaliação de impactos com amostra pequena** — o número de propriedades ATG (~15–60 estimativas) limita o poder; a metodologia declara efeito mínimo detectável e evita claims mais fortes do que os dados suportam.

## 7. Conclusão

O documento metodológico avaliado atende à carta convite na íntegra dos seus itens de cronograma, adere aos preceitos do LAPIG/UFG (TVI, anomalias com baseline, classes de vigor, acurácia estratificada, infraestrutura GEE) e adota as boas práticas estatísticas aplicáveis à inferência em amostras pequenas e a séries com fronteiras de produto. As sete recomendações P1/P2/P3 desta avaliação, se implementadas antes da submissão da proposta (R1–R3, em particular), elevam a conformidade institucional ao padrão LAPIG/MapBiomas e reduzem o risco de contestação técnica na avaliação do Produto 1 (7 dias) e do Produto 2 (127 dias).

## 8. Referências

Hunter, M. O.; Parente, L.; Ho, Y.-F.; Bonannella, C.; Ferreira, L. G.; Morton, D.; Consoli, D.; Sloat, L. (2025). Global 30-m annual median vegetation height maps (2000–2022) based on ICESat-2 data and Machine Learning. **Scientific Data**, 12(1), art. 1470. https://doi.org/10.1038/s41597-025-05739-6

Isik, M. S.; Parente, L.; Consoli, D.; Sloat, L.; Mesquita, V. V.; Ferreira, L. G.; Sabbatini, S.; Stanimirova, R.; Teles, N. M.; Robinson, N.; Costa Junior, C.; Hengl, T. (2025). Light use efficiency (LUE) based bimonthly gross primary productivity (GPP) for global grasslands at 30 m spatial resolution (2000–2022). **PeerJ**, 13, e19774. https://doi.org/10.7717/peerj.19774

MapBiomas (2026a). *ATBD — MapBiomas 10-meters Algorithm Theoretical Basis Document, Collection 4, v. 1.1*. https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/ATBD-Collection-4-Sentinel-v1.1.pdf

MapBiomas (2026b). *ATBD — Apêndice Pastagem | MapBiomas 30 m — Coleção 11* (Ferreira Jr., L.; Matos, A. P.; Mesquita, V. — LAPIG/UFG). https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/Pasture-Appendix-ATBD-Collection-11-V1.pdf

MapBiomas (2026e). *ATBD Col. 4 Sentinel — Apêndice Pastagem (10 m), v. 1*. https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/ATBD-Col4-Sentinel-PASTAGEM-v1.pdf

MapBiomas (2026f). *ATBD MapBiomas 10 m Collection 4 — Apêndice Cerrado, v. 1*. https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/Cerrado-Appendix-ATBD-MapBiomas-10m-Collection-4.pdf

MapBiomas / LAPIG-UFG (2020). *Nota Técnica — MapBiomas Pastagem*. https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2023/08/Nota_Tecnica_MapBiomas_Pastagem.pdf

UFG / LAPIG (2026). *Programa de Pesquisa em Pastagens (PPP)*. https://lapig.iesa.ufg.br/p/38950-programa-de-pesquisa-em-pastagens-ppp

MapBiomas (2026c). *ATBD — Apêndice Análise de Acurácia | MapBiomas 30 m — Coleção 11*. https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/Accuracy-Assessment-Appendix-Collection-11-v1.pdf

Nogueira, S. H. M.; Parente, L. L.; Ferreira, L. G. (2017). Temporal Visual Inspection: uma ferramenta destinada à inspeção visual de pontos em séries históricas de imagens de sensoriamento remoto. *Anais do XXVII Congresso Brasileiro de Cartografia*, Rio de Janeiro, p. 624–628.

Olofsson, P.; Foody, G. M.; Herold, M.; Stehman, S. V.; Woodcock, C. E.; Wulder, M. A. (2014). Good practices for estimating area and assessing accuracy of land change. **Remote Sensing of Environment**, 148, 42–57. https://doi.org/10.1016/j.rse.2014.02.015

Parente, L.; Sloat, L.; Mesquita, V.; Consoli, D.; Stanimirova, R.; Hengl, T.; Bonannella, C.; Teles, N.; Wheeler, I.; Hunter, M.; Ehrmann, S.; Ferreira, L.; Mattos, A. P.; Oliveira, B.; Meyer, C.; Şahin, M.; Witjes, M.; Fritz, S.; Malek, Z.; Stolle, F. (2024). Annual 30-m maps of global grassland class and extent (2000–2022) based on spatiotemporal Machine Learning. **Scientific Data**, 11(1), art. 1303. https://doi.org/10.1038/s41597-024-04139-6

Pereira, O. J. R.; Ferreira, L. G.; Pinto, F.; Baumgarten, L. (2018). Assessing pasture degradation in the Brazilian Cerrado based on the analysis of MODIS NDVI time-series data. **Remote Sensing**, 10(11), art. 1761. https://doi.org/10.3390/rs10111761

Pontius, R. G.; Millones, M. (2011). Death to Kappa: birth of quantity disagreement and allocation disagreement. **International Journal of Remote Sensing**, 32(15), 4407–4429. https://doi.org/10.1080/01431161.2011.552923

Santos, C. O. dos; Mesquita, V. V.; Parente, L. L.; Pinto, A. de S.; Ferreira, L. G. (2022). Assessing the wall-to-wall spatial and qualitative dynamics of the Brazilian pasturelands 2010–2018, based on the analysis of the Landsat data archive. **Remote Sensing**, 14(4), art. 1024. https://doi.org/10.3390/rs14041024

Stehman, S. V. (2014). Estimating area and map accuracy for stratified random sampling when the strata are different from the map classes. **International Journal of Remote Sensing**, 35(13), 4923–4939. https://doi.org/10.1080/01431161.2014.930207

UFG/LAPIG (2026). *Atlas Brasil das Pastagens*. https://atlasdaspastagens.ufg.br

WWF-Brasil (2026). **Carta Convite SC 006284 — Mapeamento de pastagens nas Cabeceiras do Pantanal (MT).** Brasília, 30/10/2026.
