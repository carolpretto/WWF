# _tools — scripts do pipeline

Todos os scripts usam caminhos absolutos para `C:\Users\anaca\Desktop\WWF`; podem ser
executados de qualquer diretório, por exemplo:

```
python _tools\site\check_js.py docs\analise-geral.html
python _tools\gee\queue_status.py
```

`tiff_lzw_reader.py` fica na raiz de `_tools/` porque é importado pelos scripts de análise
(via `sys.path.insert(0, ROOT/_tools)`).

## Pastas

### `gee/` — Earth Engine
Consultas, exportações e acompanhamento de tarefas.

| Script | Para quê |
|---|---|
| `queue_status.py` | lista tarefas `vig_c11_*`/`vterr_*` e o estado |
| `gee_status.py`, `gee_watch_tasks.py` | status de tarefas por projeto |
| `raster_export_driver.py`, `export_vig_single_years.py` | envio de exports de raster |
| `raster_resubmit_missing.py`, `raster_resubmit_vigor_first.py` | reenvio de exports faltantes |
| `download_tif.py`, `drive_list.py`, `fetch_old_drive.py` | download/limpeza do Drive |
| `task_timing.py`, `cancel_duplicates.py`, `reorder_vigor_reverse.py` | utilitários de fila |
| `gee_car_diamantino*.py` | cálculo do CAR fora do recorte (Diamantino) |
| `gee_car_extras_full.py` | composição, conversões e transições dos CARs solicitados |
| `gee_territorio_stats.py`, `gee_vigor_territorio.py` | estatísticas territoriais (bloqueadas por cota) |
| `car_export_driver.py`, `car_spec2_driver.py`, `gcs_upload_car.py` | rotinas antigas de export por CAR |

### `dados/` — análise local e geração de planilhas
| Script | Para quê |
|---|---|
| `analyze_cars_series.py` | série de uso por CAR (tif de cobertura) |
| `analyze_composition_transitions.py` | composição e transições por CAR |
| `analyze_conversoes_codigos.py` | conversões por código original de destino |
| `analyze_vigor_pixels.py` | matriz de vigor, persistência e conversão × vigor (pixel) |
| `car_dentro_stats.py` | porção DENTRO das cabeceiras para imóveis de borda |
| `car_faltante_resposta_par.py` | resposta à lista LAPIG (cálculo paralelo por CAR) |
| `vigor_local_missing.py` | vigor local para CARs sem série do GEE |
| `build_spreadsheets.py`, `build_vigor_xlsx.py` | planilhas de download (uso e vigor) |
| `build_terr_spreadsheets.py`, `build_terr_mun_spreadsheet.py` | estatísticas por bioma/estado/município |
| `fetch_oficial_mapbiomas.py`, `fetch_terr_municipios.py` | estatísticas oficiais (agrobr) |
| `car_clip.py`, `car_upload_prep.py`, `build_footprint.py`, `region_mask.py` | preparação espacial |
| `biome_stats.py` | agregação por bioma |

### `site/` — geração e verificação do GitHub Pages
| Script | Para quê |
|---|---|
| `build_site_data.py`, `agg_*.py` | agregados e séries do site |
| `build_car_lookup.py`, `build_car_extras.py` | shards da consulta por CAR |
| `build_car_solicitados_site.py` | inclui os 276 CARs da lista LAPIG na consulta |
| `agg_vigor_2019.py` | persistência/boxplot só com 2019–2025 |
| `render_annual_maps.py`, `render_car_maps.py`, `render_maps_fine.py`, `render_uso_maps_hi.py`, `render_vigor_maps.py` | PNGs dos mapas |
| `check_js.py`, `check_struct.py`, `check_dom.py`, `check_page.py` | checagens estáticas e de página |
| `cdp_eval.py`, `cdp_debug.py`, `shot_el.py` | diagnóstico no navegador (Edge headless/CDP) |

### `diagnostico/` — investigação pontual
Comparação de sobreposições de CARs, calibração de grade entre TIFFs, busca de códigos,
inspeção de geometria e checagens de área.

### `util/` — conversões de arquivo
Extração de texto de DOCX, MD → DOCX, leitura de XLSX.

## Fora do git
`_legado/` (scripts antigos) e `_vendor/` (numpy/tifffile copiados) continuam apenas no
disco; não são versionados.
