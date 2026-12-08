# Pastagens nas Cabeceiras do Pantanal — WWF-Brasil (SC 006284)

Análise da dinâmica das pastagens nas cabeceiras do Pantanal (MT/MS) com a Coleção 11 do
MapBiomas (30 m): extensão anual, condição de vigor, persistência, transições e conversão
para outros usos — na paisagem e por imóvel do CAR.

## Estrutura da pasta

| Caminho | Conteúdo |
|---|---|
| `guia_pipeline_cabeceiras.md` | **Guia operacional** — estado, passo a passo, armadilhas, pendências |
| `docs/` | Site publicado (GitHub Pages, `/docs`): HTML/JS estático + dados JSON + downloads |
| `_tools/` | Scripts do pipeline, organizados por função (ver `_tools/README.md`) |
| `documentacao/` | Metodologia, laudo, instruções do site e referências (ATBDs) |
| `dados_entrada/` | Entradas pontuais (ex.: lista de CARs solicitados pela LAPIG) |

Dados pesados ficam **fora do git** (tifs, shapefiles, CSVs, planilhas e entregas locais —
ver `.gitignore`): `CAR_MT/`, `CAR_MS/`, `rasters_c11/`, `csv_v1/`, `entregas/`.

## Fluxo de dados

1. **SICAR** (car.gov.br, 30/11/2026) → recorte pela paisagem → 85.116 CARs (69.713 ativos).
2. **GEE** → rasters recortados na união CARs+paisagem: cobertura 1985–2025 e vigor
   2000–2025 (EPSG:5880, 30 m). Os TIFFs são lidos localmente por `_tools/tiff_lzw_reader.py`
   (leitor LZW puro em Python, usado porque o rasterio está bloqueado pelo Windows).
3. **Local** → rasterização dos CARs + contagem de hectares (numpy).
4. **Saída** → tabelas por CAR × ano em hectares, planilhas de download e dados do site.

## Site

`docs/` é servido pelo GitHub Pages a partir de `master /docs`:
Início, Análise geral, Consulta por CAR, Downloads e Metodologia.
Regeneração: `_tools/site/build_site_data.py`, `build_car_lookup.py`,
`build_car_solicitados_site.py`, `render_*_maps.py` e `agg_*.py`.

## Repositório

Versiona apenas código, site e documentação. Planilhas publicadas (zip/xlsx) entram por
exceção em `docs/downloads/`. Scripts antigos e dependências vendorizadas foram retirados do
controle de versão e mantidos apenas no disco em `_tools/_legado/` e `_tools/_vendor/`.
