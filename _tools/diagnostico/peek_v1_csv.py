import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import requests
from google.oauth2 import credentials as oauth
from google.auth.transport import requests as gauth_requests
import pandas as pd

CLIENT_ID = '517222506229-vsmmajv00ul0bs7p89v5m89qs8eb9359.apps.googleusercontent.com'
CLIENT_SECRET = 'RUP0RZ6e0pPhDzsqIJ7KlNd1'
st = json.load(open(os.path.expanduser('~/.config/earthengine/credentials'), encoding='utf-8'))
c = oauth.Credentials(token=None, refresh_token=st['refresh_token'],
                      token_uri='https://oauth2.googleapis.com/token',
                      client_id=CLIENT_ID, client_secret=CLIENT_SECRET,
                      scopes=['https://www.googleapis.com/auth/drive'])
c.refresh(gauth_requests.Request())
H = {'Authorization': f'Bearer {c.token}'}

q = "name = 'GEE_Cabeceiras' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
fid = requests.get('https://www.googleapis.com/drive/v3/files', headers=H, params={'q': q}).json()['files'][0]['id']
q2 = f"'{fid}' in parents and name = 'car_soma_00.csv' and trashed = false"
f = requests.get('https://www.googleapis.com/drive/v3/files', headers=H, params={'q': q2}).json()['files'][0]
r = requests.get(f"https://www.googleapis.com/drive/v3/files/{f['id']}", headers=H,
                 params={'alt': 'media'}, timeout=300)
open(r'C:\Users\anaca\Desktop\WWF\v1_sample.csv', 'wb').write(r.content)
df = pd.read_csv(r'C:\Users\anaca\Desktop\WWF\v1_sample.csv')
print('linhas:', len(df))
cols = list(df.columns)
print('n colunas:', len(cols))
print('exemplo de colunas:', cols[:8], '...', cols[-6:])
anos_p = sorted(set(int(x.split('_')[1]) for x in cols if x.startswith('p_') and x[2:].isdigit()))
anos_v = sorted(set(int(x.split('_')[0][1:]) for x in cols if x.startswith('p') and '_v' in x))
print('anos de area de pasto:', anos_p[:3], '...', anos_p[-3:])
print('anos de vigor:', anos_v[:3], '...', anos_v[-3:])
print('exemplo linha 1: area_ha_s=%.0f p_2000=%.0f p2020_v1=%.0f p2020_v2=%.0f p2020_v3=%.0f' % (
    df.iloc[0]['area_ha_s'], df.iloc[0].get('p_2000', 0), df.iloc[0].get('p2020_v1', 0),
    df.iloc[0].get('p2020_v2', 0), df.iloc[0].get('p2020_v3', 0)))
soma = df.filter(like='_v1').sum(axis=0) + df.filter(like='_v2').sum(axis=0) + df.filter(like='_v3').sum(axis=0)
print('soma v1+v2+v3 (ha) col 2020 vs p_2020:', df.filter(like='2020').filter(like='_v').sum().sum(), df['p_2020'].sum() if 'p_2020' in df else None)
print('cod unicos:', df['cod_imov'].nunique() if 'cod_imov' in df else 'sem coluna')
