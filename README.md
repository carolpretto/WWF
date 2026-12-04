# Pastagens nas Cabeceiras do Pantanal — WWF-Brasil (SC 006284)

Análise da dinâmica das pastagens nas regiões de cabeceiras de Mato Grosso com base na
Coleção 11 do MapBiomas (30 m): extensão anual, vigor, persistência do vigor,
transições e conversão para outros usos — na paisagem das Cabeceiras do Pantanal,
por região, e por imóvel rural cadastrado no CAR (FULL e porção DENTRO da paisagem).

## Estrutura da pasta

| Caminho | Conteúdo |
|---|---|
| `guia_pipeline_cabeceiras.md` | **Guia operacional** — estado atual, passo a passo, armadilhas e pendências |
| `README.md` | Este arquivo |
| `metodologia_pastagens_cabeceiras_mt*.md` | Metodologia da proposta técnica |
| `laudo_avaliacao_melhorias_sc006284.md` | Laudo de avaliação |
| `_tools/` | Scripts do pipeline (Python: Earth Engine, geopandas, rasterio, numpy) |
| `_refs/` | Textos de referência (ATBDs) |
| `CAR_MT.zip` / `CAR_MS.zip` | Base SICAR baixada em 30/11/2026 (não versionada) |
| `CAR_Cabeceiras` | GPKG do recorte dos CARs na paisagem (não versionado) |

## Fluxo de dados

1. **SICAR** (car.gov.br, 30/11/2026) → recorte pela paisagem → 85.116 CARs únicos (84.636 sólidos);
2. **GEE** (projeto `mestrado-manejo`) → 23 GeoTIFFs recortados na união CARs+paisagem:
   cobertura Col. 11 1985–2025 e vigor 2000–2025 (EPSG:5880, 30 m, 3 anos por arquivo);
3. **Local** → rasterização dos CARs na grade dos tifs + contagem de hectares (numpy);
4. **Saída** → tabelas por CAR × ano em hectares (sem porcentagens), preservando códigos
   originais de uso e os agrupamentos da especificação.

## Site de análises (GitHub Pages)

A pasta **`docs/`** contém a página pública do projeto (HTML/JS estático, sem build):

- filtros por **ano**, **classe de uso** e **município**;
- matriz classe × ano e composição do uso da terra;
- mapas anuais de uso e de vigor (seção "Acompanhe a mudança");
- **consulta por CAR ativo** (código completo) com gráficos e downloads em PNG/CSV.

Para publicar: **Settings → Pages → Deploy from a branch → master / /docs**.
Instruções detalhadas em `docs/LEIA-ME.md`; regeneração dos dados em
`_tools/build_site_data.py`, `_tools/build_car_lookup.py` e `_tools/render_annual_maps.py`.

## Dados e privacidade

Os zips, GPKG, tifs e CSVs **não são versionados** (ver `.gitignore`). O repositório
guarda apenas código e documentação; a planilha por CAR é entrega interna do projeto.
