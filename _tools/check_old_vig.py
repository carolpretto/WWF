import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import requests
from google.oauth2 import credentials as oauth
from google.auth.transport import requests as gauth_requests

CID = '517222506229-vsmmajv00ul0bs7p89v5m89qs8eb9359.apps.googleusercontent.com'
SEC = 'RUP0RZ6e0pPhDzsqIJ7KlNd1'
st = json.load(open(os.path.expanduser('~/.config/earthengine/credentials.bak_anapretto'), encoding='utf-8'))
c = oauth.Credentials(token=None, refresh_token=st['refresh_token'],
                      token_uri='https://oauth2.googleapis.com/token', client_id=CID,
                      client_secret=SEC, scopes=['https://www.googleapis.com/auth/drive'])
c.refresh(gauth_requests.Request())
H = {'Authorization': 'Bearer ' + c.token}
q = "name = 'GEE_Cabeceiras' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
fs = requests.get('https://www.googleapis.com/drive/v3/files', headers=H, params={'q': q}).json().get('files', [])
if not fs:
    print('sem pasta GEE_Cabeceiras na conta antiga')
    sys.exit(0)
fid = fs[0]['id']
r = requests.get('https://www.googleapis.com/drive/v3/files', headers=H,
                 params={'q': "'" + fid + "' in parents and trashed = false", 'pageSize': 200,
                         'fields': 'files(name,size)'}).json()
names = sorted(f['name'] for f in r.get('files', []))
print('vig na conta antiga:', [n for n in names if n.startswith('vig')])
print('cov na conta antiga:', len([n for n in names if n.startswith('cov')]), 'arquivos')
print('total arquivos:', len(names))
