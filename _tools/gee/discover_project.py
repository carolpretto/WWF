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
                      scopes=['https://www.googleapis.com/auth/cloud-platform'])
c.refresh(gauth_requests.Request())
H = {'Authorization': f'Bearer {c.token}'}

r = requests.get('https://cloudresourcemanager.googleapis.com/v1/projects', headers=H,
                 params={'filter': 'lifecycleState:ACTIVE'}, timeout=60)
print('status:', r.status_code)
if r.status_code == 200:
    projs = r.json().get('projects', [])
    print('projetos ativos:', len(projs))
    for p in projs:
        print('  -', p['projectId'], '|', p.get('name', ''))
else:
    print(r.text[:400])
