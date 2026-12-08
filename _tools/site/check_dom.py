import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
t = open(r'C:\Users\anaca\Desktop\WWF\_shots\dom.html', encoding='utf-8', errors='replace').read()
print('tamanho dom:', len(t))
for id_ in ['f-ano', 'f-mun', 'tr-ini', 'tr-fim', 'vp-pair', 'map-uso-img', 'map-vig-img', 'terr-nome']:
    i = t.find(f'id="{id_}"')
    if i < 0:
        print('==', id_, ':: NAO ENCONTRADO')
        continue
    seg = t[i:i + 320].replace('\n', ' ')
    print('==', id_, '::', seg[:300])
