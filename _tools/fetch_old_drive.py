"""Baixa os arquivos da pasta GEE_Cabeceiras do Drive da conta ANTIGA
(carolpretto) usando a credencial backup. Baixa cov tifs e car_soma CSVs."""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import requests
from google.oauth2 import credentials as oauth
from google.auth.transport import requests as gauth_requests

CLIENT_ID = '517222506229-vsmmajv00ul0bs7p89v5m89qs8eb9359.apps.googleusercontent.com'
CLIENT_SECRET = 'RUP0RZ6e0pPhDzsqIJ7KlNd1'
CRED = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/.config/earthengine/credentials.bak_anapretto')
WANT = sys.argv[2] if len(sys.argv) > 2 else 'cov'   # cov | csv | all

st = json.load(open(CRED, encoding='utf-8'))
c = oauth.Credentials(token=None, refresh_token=st['refresh_token'],
                      token_uri='https://oauth2.googleapis.com/token',
                      client_id=CLIENT_ID, client_secret=CLIENT_SECRET,
                      scopes=['https://www.googleapis.com/auth/drive'])
c.refresh(gauth_requests.Request())
H = {'Authorization': f'Bearer {c.token}'}

q = "name = 'GEE_Cabeceiras' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
fs = requests.get('https://www.googleapis.com/drive/v3/files', headers=H, params={'q': q}).json().get('files', [])
if not fs:
    print('pasta nao encontrada nessa conta'); sys.exit(1)
fid = fs[0]['id']
q2 = f"'{fid}' in parents and trashed = false"
allf = []
tok = None
while True:
    params = {'q': q2, 'pageSize': 200, 'fields': 'nextPageToken, files(id,name,size)'}
    if tok: params['pageToken'] = tok
    r = requests.get('https://www.googleapis.com/drive/v3/files', headers=H, params=params).json()
    allf += r.get('files', [])
    tok = r.get('nextPageToken')
    if not tok: break

os.makedirs(r'C:\Users\anaca\Desktop\WWF\rasters_c11', exist_ok=True)
os.makedirs(r'C:\Users\anaca\Desktop\WWF\csv_v1', exist_ok=True)
for f in sorted(allf, key=lambda x: x['name']):
    name = f['name']
    if WANT == 'cov' and not (name.startswith('cov_c11') and name.endswith('.tif')):
        continue
    if WANT == 'csv' and not (name.startswith('car_soma') and name.endswith('.csv')):
        continue
    dest = os.path.join(r'C:\Users\anaca\Desktop\WWF\rasters_c11', name) if name.endswith('.tif') \
        else os.path.join(r'C:\Users\anaca\Desktop\WWF\csv_v1', name)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        continue
    r = requests.get(f"https://www.googleapis.com/drive/v3/files/{f['id']}", headers=H,
                     params={'alt': 'media'}, timeout=900)
    open(dest, 'wb').write(r.content)
    print('baixado:', name, len(r.content), flush=True)
print('FIM')
