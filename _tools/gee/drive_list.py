import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import requests
from google.oauth2 import credentials as oauth
from google.auth.transport import requests as gauth_requests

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
fs = requests.get('https://www.googleapis.com/drive/v3/files', headers=H, params={'q': q}).json().get('files', [])
print('folder:', fs[0]['id'] if fs else 'NAO EXISTE')
if fs:
    q2 = f"'{fs[0]['id']}' in parents and trashed = false"
    r = requests.get('https://www.googleapis.com/drive/v3/files', headers=H,
                     params={'q': q2, 'pageSize': 200, 'fields': 'files(name,size,mimeType)'}).json()
    tot = 0
    for f in sorted(r.get('files', []), key=lambda x: x['name']):
        sz = int(f.get('size', 0)); tot += sz
        print(f"{f['name']:<30} {sz/1e6:9.1f} MB  {f['mimeType']}")
    print('TOTAL: %.2f GB' % (tot / 1e9))
