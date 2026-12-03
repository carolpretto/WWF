import io, sys, os, json, uuid
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import requests
from google.oauth2 import credentials as oauth

CLIENT_ID = ('517222506229-vsmmajv00ul0bs7p89v5m89qs8eb9359.'
             'apps.googleusercontent.com')
CLIENT_SECRET = 'RUP0RZ6e0pPhDzsqIJ7KlNd1'
CREDS_PATH = os.path.expanduser('~/.config/earthengine/credentials')
PROJECT = 'anapretto-510216'
BUCKET = 'anapretto-510216-gee-upload'
LOCAL_BASE = r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras_Upload'
FILES = ['.shp', '.dbf', '.shx', '.prj', '.cpg']

stored = json.load(open(CREDS_PATH, encoding='utf-8'))
creds = oauth.Credentials(
    token=None,
    refresh_token=stored['refresh_token'],
    token_uri='https://oauth2.googleapis.com/token',
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    scopes=['https://www.googleapis.com/auth/devstorage.full_control'])

from google.auth.transport import requests as gauth_requests
creds.refresh(gauth_requests.Request())  # força refresh do token de acesso
token = creds.token
print('token OK:', bool(token))

headers = {'Authorization': f'Bearer {token}'}

def req(method, url, **kw):
    r = requests.request(method, url, headers=headers, timeout=120, **kw)
    if r.status_code >= 400:
        raise RuntimeError(f'{r.status_code} {url[:120]}: {r.text[:300]}')
    return r

# try bucket; create if missing
r = requests.get(f'https://storage.googleapis.com/storage/v1/b/{BUCKET}', headers=headers, timeout=60)
if r.status_code == 404:
    req('POST', f'https://storage.googleapis.com/storage/v1/b?project={PROJECT}',
        json={'name': BUCKET, 'location': 'southamerica-east1'})
    print('bucket criado:', BUCKET)
elif r.status_code >= 400:
    r.raise_for_status()
else:
    print('bucket existe:', BUCKET)

for ext in FILES:
    path = LOCAL_BASE + ext
    size = os.path.getsize(path)
    name = 'car_cabeceiras/' + os.path.basename(path)
    with open(path, 'rb') as f:
        r = req('POST',
                f'https://storage.googleapis.com/upload/storage/v1/b/{BUCKET}/o',
                params={'uploadType': 'media', 'name': name},
                data=f)
    print(f'upload ok: {name} ({size/1e6:.1f} MB)')
print('CONCLUIDO')
