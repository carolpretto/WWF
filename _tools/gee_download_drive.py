"""Baixa os CSVs de exportação do folder 'GEE_Cabeceiras' no Drive e consolida."""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

CLIENT_ID = ('517222506229-vsmmajv00ul0bs7p89v5m89qs8eb9359.apps.googleusercontent.com')
CLIENT_SECRET = 'RUP0RZ6e0pPhDzsqIJ7KlNd1'
CREDS_PATH = os.path.expanduser('~/.config/earthengine/credentials')
OUT_DIR = r'C:\Users\anaca\Desktop\WWF\export_cep'
FOLDER_GID = None  # resolvido na hora

import requests
from google.oauth2 import credentials as oauth
from google.auth.transport import requests as gauth_requests
import pandas as pd

stored = json.load(open(CREDS_PATH, encoding='utf-8'))
creds = oauth.Credentials(token=None, refresh_token=stored['refresh_token'],
    token_uri='https://oauth2.googleapis.com/token', client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET, scopes=['https://www.googleapis.com/auth/drive'])
creds.refresh(gauth_requests.Request())
H = {'Authorization': f'Bearer {creds.token}'}


def drive_get(url, **kw):
    r = requests.get(url, headers=H, timeout=120, **kw)
    if r.status_code == 401:  # token expirou: renova e repete
        creds.refresh(gauth_requests.Request())
        H['Authorization'] = f'Bearer {creds.token}'
        return drive_get(url, **kw)
    r.raise_for_status()
    return r


def listar_folder():
    q = "name = 'GEE_Cabeceiras' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
    r = drive_get('https://www.googleapis.com/drive/v3/files', params={'q': q}).json()
    files = r.get('files', [])
    if not files:
        print('folder GEE_Cabeceiras ainda não existe no Drive')
        return None
    return files[0]['id']


def baixar():
    fid = listar_folder()
    if fid is None:
        return 0
    os.makedirs(OUT_DIR, exist_ok=True)
    q = f"'{fid}' in parents and mimeType = 'text/csv' and trashed = false"
    files = []
    page_token = None
    while True:
        params = {'q': q, 'pageSize': 200, 'fields': 'nextPageToken, files(id,name)'}
        if page_token:
            params['pageToken'] = page_token
        r = drive_get('https://www.googleapis.com/drive/v3/files', params=params).json()
        files += r.get('files', [])
        page_token = r.get('nextPageToken')
        if not page_token:
            break
    for f in files:
        dest = os.path.join(OUT_DIR, f['name'])
        if os.path.exists(dest):
            continue
        r = drive_get(f"https://www.googleapis.com/drive/v3/files/{f['id']}", params={'alt': 'media'})
        with open(dest, 'wb') as fh:
            fh.write(r.content)
        print('baixado:', f['name'], len(r.content))
    return len(files)


if __name__ == '__main__':
    n = baixar()
    csvs = [os.path.join(OUT_DIR, c) for c in sorted(os.listdir(OUT_DIR)) if c.endswith('.csv')] if os.path.isdir(OUT_DIR) else []
    soma = [c for c in csvs if 'car_soma' in c]
    dur = [c for c in csvs if 'car_dur' in c]
    if soma and dur:
        a = pd.concat([pd.read_csv(c, dtype={'cod_imov': str}) for c in soma], ignore_index=True)
        b = pd.concat([pd.read_csv(c, dtype={'cod_imov': str}) for c in dur], ignore_index=True)
        a = a.sort_values(['cod_imov']).drop_duplicates(['system:index'], keep='first')
        b = b.sort_values(['cod_imov']).drop_duplicates(['system:index'], keep='first')
        m = pd.merge(a, b[['system:index'] + [c for c in b.columns if c.startswith('dur')]],
                     on='system:index', how='left', suffixes=('', '_d'))
        out = os.path.join(OUT_DIR, 'TABELA_CAR_CABECEIRAS.csv')
        m.to_csv(out, index=False)
        print('consolidado:', out, len(m), 'linhas')
    else:
        print(f'download: {n} arquivos; soma={len(soma)} dur={len(dur)}')
