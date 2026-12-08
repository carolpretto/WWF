# Guia de reconstrução — Pastagens nas Cabeceiras do Pantanal (CARs do MT/MS)

**Projeto:** SC 006284 — WWF-Brasil / LAPIG-UFG · Mapeamento de pastagens (2020–2026)
**Documento gerado em:** 01/12/2026 · **Atualizar este arquivo ao avançar etapas**
**Pasta de trabalho:** `C:\Users\anaca\Desktop\WWF`

---

## 1. Contexto e decisões já tomadas

| Decisão | Registro |
|---|---|
| Escopo de análise | Somente **dado original** (Col. 11 MapBiomas, 30 m). Sem novas análises Sentinel-2 nesta fase |
| Prioridade (Duda, 27/11/2026) | Vigor de pastagem por **CAR e por cabeceiras**; conversão × vigor ("a partir de quantos anos em baixo vigor vira agricultura") |
| Como gerar | **Uma única varredura GEE**: exportar rasters → análise 100% local (numpy/rasterio) — para poupar cota do projeto `anapretto-510216` |
| Recortes espaciais | (a) Região de cabeceiras = shape `BAP_Cabeceiras_Pantanal.shp` (uma única região); (b) CARs que interseptam a paisagem: **FULL** (área integral) e **DENTRO** (porção dentro da paisagem) |
| Formato das tabelas | Por linha: `cod_imov` (código CAR completo) + métricas **em hectares**. **Sem porcentagens** (decisão da especificação) |
| Filosofia | Preservar o máximo de detalhe; quem usa filtra depois (coluna `status` presente: AT/SU/CA/PE todos incluídos) |
| Status dos CARs | Todos mantidos (AT 69.620 · SU 8.887 · CA 4.410 · PE 1.719). Se quiserem excluir CA das métricas → filtro na consolidação, sem rodar GEE de novo |

**Documentos-fonte do escopo:**
- `2026_CartaConvite_MapeamentoPastagens_LAPIG_CabeceirasMT_SC 006284.pdf` — 6 demandas da carta
- Especificação executiva (colada pelo usuário, 30/11/2026) — "Análise da dinâmica das pastagens nas regiões de cabeceiras de MT", com **11 itens** e prioridade de execução no item 11. **Este documento é quem manda.**
- `documentacao/metodologia_pastagens_cabeceiras_mt.md` e `documentacao/..._cientifica_v2.md` — metodologia da proposta técnica

**Procedência dos dados:**
- CARs: portal **car.gov.br (SICAR)**, download **30/11/2026** → `CAR_MT.zip` / `CAR_MS.zip` → `AREA_IMOVEL_1.shp` (EPSG:4674, SIRGAS 2000)
- Paisagem: `BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp` (SAD69 Albers 102033 — converter para 4674 ao usar)
- MapBiomas Col. 11: asset GEE `projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3` (classificação 1985–2025) e `..._pasture_vigor_v1` (vigor 2000–2025, 3 classes; fora da pastagem = máscara)

---

## 2. Estado atual (04/12/2026)

| Etapa | Status |
|---|---|
| Recorte dos CARs pela paisagem | ✅ 85.116 únicos → `CAR_Cabeceiras` (GPKG); **69.713 ativos (AT)** usados nas métricas |
| Filtro de geometria | ✅ 84.636 sólidos + 1 paisagem → `footprint_cabeceiras.json` (união, ~237 mil km²) |
| Exportação dos rasters (GEE) | ⚠️ **bloqueada por cota** — projeto `anapretto` entrou em modo restrito (04/12/2026). Rasters baixados: uso 1985–2025 (parcial), vigor 2000–2002 e 2019–2025. Fila parada: `vig_c11_2018` (RUNNING sem progresso), `vig_c11_2017` e 5 `vterr_*` (READY) |
| Motor local de análise (itens 1–9 da spec) | ✅ raster 30 m → CSV por CAR (`entregas/tabelas/*.csv`) |
| Plataforma GitHub Pages | ✅ `docs/` (5 abas), publicada em `carolpretto/WWF` (Pages a partir de `/docs`) |
| Planilhas por CAR | ✅ vigor 2000–2025 (54.276 imóveis), uso 1985–2025 (69.713), conversões por código, porção DENTRO |
| Estatísticas por bioma/estado | ✅ uso oficial (agrobr/MapBiomas) + vigor e ganho/perda dos CARs ativos |
| Estatísticas municipais oficiais | 🔄 `_tools/dados/fetch_terr_municipios.py` (80 municípios) → `docs/data/terr_municipios.json` |
| Vigor territorial (território inteiro) | ❌ indisponível: não há planilha oficial de vigor por bioma/UF e o GEE está em modo restrito. Substituto na plataforma: vigor somando os **CARs ativos** do bioma/UF/município |

**Modo restrito do GEE:** ambos os projetos (`anapretto-510216`, `mestrado-manejo`, `anapretto`) já estouraram a cota não-comercial; exports novos não progridem. Não insistir em reenviar tarefas — concluir o que falta com dados locais/planilhas oficiais.

Versões antigas do pipeline (v1: tasks `car_soma_*`, `car_dur_*`) estão **supersseded** — definição de conversão errada (Col. 11: código 33 = Rio/Lago/Oceano, não agricultura; faltavam 39/41). Descartar os CSVs que tenham sido baixados dessas.

---

## 3. Arquitetura final definida

```
GEE (só uma vez, já feito)
  └─ 23 export tif → Drive pasta 'GEE_Cabeceiras'
      ├─ cov_c11_{AAAA_AAAA}` : cobertura int8 (classe LULC), 3 anos/tif, EPSG:5880, 30 m
      └─ vig_c11_{AAAA_AAAA}` : vigor int8, unmask(-99) [fora da pasto = -99; fora do footprint = nodata]
      clip = união(car 84.636 sólidos + paisagem) → ~1/3 pixels do bbox

LOCAL (o corpo do trabalho; zero GEE)
  └─ motor Python (a construir — seção 5)
      ├─ rasteriza CARs (FULL e DENTRO) na MESMA grade das tifs → raster de índice + area/ha
      ├─ processa em faixas (strips) → numpy
      └─ gera as tabelas dos 11 itens (ha, long/sparse) → CSV + Excel
```

**Por que local:** streaks/frequência/idade/transições são aritmética temporal **por pixel** — derivável do raster baixado, sem nova varredura no GEE. Rasterizar 85 mil CARs localmente é barato (rasterio C-loop) e a mesma grade do export garante alinhamento pixel-perfect.

---

## 4. Para retomar amanhã — roteiro passo a passo

### Passo 1 — Verificar fila GEE
```powershell
python -I -W ignore "C:\Users\anaca\Desktop\WWF\_tools\gee\gee_status.py"   # (ajustar prefixo p/ cov_/vig_ se preciso)
python -I -W ignore "C:\Users\anaca\Desktop\WWF\_tools\gee\gee_watch_tasks.py"   # roda e avisa quando todas terminarem
```
Estado esperado: 23 tasks `cov_c11_*` + `vig_c11_*`. Se alguma FAILED, re-enviar só ela via `raster_export_driver.py`.

### Passo 2 — Baixar tifs do Drive e apagar do Drive (Drive não pode encher)
```powershell
python -I -W ignore "C:\Users\anaca\Desktop\WWF\_tools\gee\download_tif.py"
```
⚠️ O script atual procura `.csv` — adaptar para baixar tifs + `Delete` após download (API Drive: `files.delete`). Destino local: `C:\Users\anaca\Desktop\WWF\rasters_c11\` (criar).

### Passo 3 — Construir e rodar o motor local (o grosso)
Novo script: `_tools\motor_analise.py`. Esqueleto recomendado:
1. **Grade:** abrir tif 1 com rasterio → `transform`, `crs EPSG:5880`, `width×height` = referência de tudo.
2. **Rasterizar CARs:** `rasterio.features.rasterize` com shapes = geometrias sanitizadas (ver seção 6) e valor = índice da tabela de atributos. Duas versões: `FULL` (polígono integral) e `DENTRO` (`intersection(polígono, paisagem)` — só para os CARs com `dentro=True`, ~3.194). Tamanho: uint32, mesma width/height/transform. Rasterizar em memória (263M px × 4 B ≈ 1 GB — ok; se faltar RAM, por faixas).
3. **Processar por faixas** (ex.: 2.000 linhas): para cada faixa ler cobertura (41 camadas) e vigor (26) → numpy e calcular (ver tabela de itens) → acumular por CAR via `np.bincount(idx_car, weights=...)`.
4. **Persistir acumuladores** em tabela longa por CAR × métrica.

### Passo 4 — Tabelas de saída (itens 1–9 da spec)
| Tabela | Conteúdo | Granularidade |
|---|---|---|
| T1 `area_pastagem` | p_ano (ha) + ganho/perda no ano (g/l), 1986–2025 | CAR×ano |
| T2 `vigor` | v_ano ∈ {1,2,3,4=s sem classificação} 2000–2025, por FULL e DENTRO | CAR×ano |
| T3 `idade` | idade do pasto (anos consecutivos desde 2000/1985; flag '1985'=desde início) | CAR×ano |
| T4 `persistencia_vigor` | streak do ano (anos consecutivos na MESMA classe) + frequência histórica (nº anos em cada classe no período) | CAR×ano×classe |
| T5 `transicao_vigor` | 9 combos v(t-1)→v(t) sobre pasto permanente | CAR×ano×combo |
| T6 `conversao_codigo` | pasto(t-1) → código de destino original (cada código isolado) | CAR×ano×código |
| T7 `conversao_grupo` | pasto(t-1) → grupo: perm(15)/soja(39)/outras-culturas/silvi(9)/mosaico(21)/veg-nativa/demais/resto | CAR×ano×grupo |
| T8 `conversao_vigor` | T7 × vigor(t-1) ∈ {1,2,3} | CAR×ano×grupo×vigor |
| T9 `conversao_duracao` | streak(t-1) e idade(t-1) dos pixels convertidos (média+p10/p25/p50/p75/p90) | CAR×ano×grupo |
| Treg | T1/T2/T6/T7 para a região inteira (1 linha/ano) | região×ano |

**Mapa de classes de destino (item 6 da spec — NÃO INVENTAR):**
- Permanência: 15 · Soja: 39 · Outras culturas: 20, 35, 40, 41, 46, 47, 48, 62 · Silvicultura: 9 · Mosaico: 21
- Veg nativa: 1, 3, 4, 5, 6, 7, 10, 11, 12, 49, 50, 77, 84 · Demais: 23, 24, 25, 26, 29, 30, 31, 32, 33, 75, 91 · Resto = tudo fora dessas listas
- ⚠️ Col. 11: **33 = Rio, Lago e Oceano** (não é agro!) e 18/19 provavelmente não existem como valores no raster
- Conversões definidas como pasto(t−1)==15 & destino(t)==código. **Sem filtro de persistência** no destino por padrão (a spec permite; se aplicado, manter colunas separadas)

### Passo 5 — Consolidação e entrega
- Juntar tudo → um CSV por CAR-indexado + aba `atributos` (cod_imov, municipio, uf, status, tipo, area FULL/DENTRO) + aba `metadados` (fonte, data download SICAR, coleção, CRS, limitações)
- Nome sugerido: `TABELA_CAR_CABECEIRAS_<data>.csv` + `LEIA-ME.md`
- **Sem porcentagens** (decisão da spec — respeitada)

### Passo 6 — Atualizar este guia e a memória do projeto
`memory/wwf-cabeceiras-project-context.md` + este arquivo.

---

## 5. Scripts existentes (`_tools/`)

| Script | Função | Reusável? |
|---|---|---|
| `car_clip.py` | SICAR ∩ paisagem → GPKG `CAR_Cabeceiras` | ✅ já rodado |
| `car_upload_prep.py` | shape enxuto p/ upload (rota abandonada) | ❌ supersedado |
| `gcs_upload_car.py` | upload GCS (bloqueado: sem billing) | ❌ não usar |
| `car_export_driver.py` | v1 reduceRegions client-side (payload/definições) | ❌ supersedado |
| `car_spec2_driver.py` | fase 1 v2 reduceRegions | ❌ supersedado pela rota local |
| `build_footprint.py` | união CARs+paisagem sanitizada → footprint json | ✅ já rodado |
| `check_area.py`, `check_status.py` | diagnósticos de área/status | ✅ |
| `cov_classes_probe.py` | sonda de valores de classe no raster | ✅ |
| `raster_export_driver.py` | ⭐ submete as 23 export tifs | ✅ atual |
| `gee_status.py` / `gee_download_drive.py` / `gee_watch_tasks.py` | monitor/fila/download/consolida | ✅ (download precisa adaptar tifs) |
| `extract_docx_text.py`, `xlsx_text.py`, `md_para_docx.py` | utilitários de documentos | ✅ |

**Debian técnico para construir o motor:** `geopandas==1.2`, `pyogrio`, `rasterio==1.4.4`, `shapely`, `numpy`, `pandas`, `ee` (Earth Engine API autenticada no projeto `anapretto-510216`).

---

## 6. Armadilhas conhecidas (lidas até aqui)

1. **Geometria SICAR tem lixo:** 479 CARs são lascas (≤0,5 ha, mediana 0,3 ha) ou polígonos com coordenadas absurdas (ex.: lon −109°, lat 35°). Filtro aplicado: bounds lon [−75, −40], lat [−35, −12] + área [0,5 ha, 500 mil ha]. Reusar esse filtro ao rasterizar.
2. **SICAR tem duplicatas:** mesmo `cod_imovel` repete no shape (85.116 únicos de 88.751 linhas). Usar `drop_duplicates('cod_imovel')` antes de qualquer contagem.
3. **Limite de payload GEE:** requisição ≤ 10.485.760 B — se voltar a trabalhar com geometrias client-side, chunks ≤ 4.000 features simplificadas a ~20 m (tol 0.0002°).
4. **Buckets de GCS:** projeto sem billing → impossível criar bucket → **upload de asset bloqueado**; a rota client-side é viável, mas a rota de export tif é a escolhida (mais leve).
5. **Cota do projeto GEE padrão** (modo restrito por excesso de uso não-comercial): usar sempre `ee.Initialize(project='anapretto-510216')`.
6. **Col. 11 — códigos:** 33 é água (Rio/Lago/Oceano), não agricultura; 18/19 não aparecem no raster da área; soja=39 existe e cresce na paisagem (checado em amostras 2010/2025 em Cáceres/planalto).
7. **Vigor:** colunas = 1/2/3; fora da pastagem = máscara (no export tif: −99); "sem classificação" = vig<0 (fora do footprint tif = nodata, distinguível do −99).
8. **Área:** usar CRS 5880 (Albers SIRGAS) para recalcular área e comparar com `num_area` do SICAR.
9. **FULL × DENTRO:** 3.194 CARs têm porção dentro ≠ 100% da área (margem 1 ha). DENTRO = `intersection(CAR, paisagem)`; FULL usa polígono integral. Diferença = parte fora (local).
10. **Versões v1 dos dados (car_soma*/car_dur*) são inválidas** — descartar qualquer CSV dessas se já baixado.

---

## 7. Pendências / decisões pendentes

| # | Pendência | Quem decide |
|---|---|---|
| 1 | **Sub-regiões de cabeceiras** (item 10 da spec pede "identificador da região de cabeceira"; agora é 1 região só — se quiser por rio/sub-região, preciso do shape) | Usuário / Duda |
| 2 | Excluir `CA` das métricas ou manter com coluna `status` (hoje: mantido) | Usuário |
| 3 | Data do download SICAR (30/11/2026 ✓ registrado) + data de versão da base se houver | Usuário |
| 4 | O que far em CSVs antigos v1 já baixados (se houver): deletar | Usuário |

---

## 8. Metadados para a entrega (usar na aba `metadados`)

- Fonte: MapBiomas Collection 11 (mapbiomas-public no GEE), cobertura 1985–2025 e vigor 2000–2025, 30 m
- CARs: SICAR (car.gov.br), download 30/11/2026; recorte: interseção com paisagem BAP Cabeceiras do Pantanal (WWF)
- CRS dos outputs: EPSG:5880 (SIRGAS 2000 / Albers Sul-América), 30 m
- Filtro de geometria: 480 CARs degenerados excluídos das métricas raster (documentar)
- Conversão definida como transição anual (sem persistência no destino, por padrão)
- Sem porcentagens — áreas em hectares

