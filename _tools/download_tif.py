import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import requests
from google.oauth2 import credentials as oauth
from google.auth.transport import requests as gauth_requests

NAME = sys.argv[1]
OUT = os.path.join(r'C:\Users\anaca\Desktop\WWF\rasters_c11', NAME)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
if os.path.exists(OUT):
    print('ja existe:', OUT)
    sys.exit(0)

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
q2 = f"'{fid}' in parents and name = '{NAME}' and trashed = false"
fs = requests.get('https://www.googleapis.com/drive/v3/files', headers=H, params={'q': q2, 'fields': 'files(id,name,size)'}).json()['files']
if not fs:
    print('nao encontrado:', NAME)
    sys.exit(1)
f = fs[0]
r = requests.get(f"https://www.googleapis.com/drive/v3/files/{f['id']}", headers=H,
                 params={'alt': 'media'}, timeout=900)
open(OUT, 'wb').write(r.content)
print('baixado:', OUT, len(r.content))
