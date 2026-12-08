# Site — Pastagens nas Cabeceiras do Pantanal

Página estática (HTML/JS) publicada via **GitHub Pages**. Conteúdo:

- KPIs da paisagem (área, nº de imóveis, pastagem);
- filtros por **ano**, **classe de uso** e **município**;
- matriz **classe × ano** (hectares);
- composição do uso da terra por grupo;
- mapas anuais (uso/cobertura e vigor) com seletor de ano;
- mapa dos imóveis rurais por status do CAR;
- **consulta por CAR** (código completo): série de pastagem e vigor + downloads
  (PNG dos gráficos, PNG do mapa do imóvel, CSV da série).

## Como publicar (GitHub Pages)

1. No GitHub Desktop, faça o commit da pasta `docs/` e **Push origin**;
2. No site do repositório: **Settings → Pages**;
3. Em *Build and deployment*: **Source: Deploy from a branch**;
4. Branch: **master** · Pasta: **/docs** → **Save**;
5. Em ~1 min o site estará em `https://carolpretto.github.io/WWF/`.

## Estrutura

```
docs/
├── index.html            página principal (sem build, JS puro + Chart.js via CDN)
├── img/
│   ├── mapa_cars.png     mapa dos CARs por status
│   └── mapas/            mapas anuais (uso_AAAA.png, vigor_AAAA.png, manifest.json)
└── data/
    ├── regional_serie.json   série regional 1985–2020: grupos e classes por ano
    ├── car_amostra.json      amostra de 64 mil CARs: série anual + municípios
    ├── kpis.json             indicadores gerais
    └── cars/                 consulta por CAR
        ├── index.json        cod_imov → arquivo (shard por município)
        └── <municipio>.json  atributos + série + geometria simplificada
```

## Privacidade

A página pública contém **apenas dados agregados** e dados públicos do SICAR
(perímetros e código do CAR). A tabela completa por imóvel (planilha de trabalho)
não está no repositório.

## Atualização dos dados

Regenerar após nova exportação/série:

```powershell
python -I _tools\site\build_site_data.py     # séries regionais + amostra + mapa
python -I _tools\site\build_car_lookup.py    # consulta por CAR (shards)
python -I _tools\site\render_annual_maps.py  # mapas anuais (PNG)
```

