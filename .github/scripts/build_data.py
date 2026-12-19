"""Spiegelt alle luchtruim- en keerpuntbestanden uit de XCSoar data-repository
naar data/x/ en schrijft data/catalog.json voor de app."""
import json, os, urllib.request

REPO = 'XCSoar/xcsoar-data-content'
API = f'https://api.github.com/repos/{REPO}/git/trees/master?recursive=1'
RAW = f'https://raw.githubusercontent.com/{REPO}/master/'
TOKEN = os.environ.get('GITHUB_TOKEN')


def get(url, auth=False):
    h = {'User-Agent': 'taakplanner-data'}
    if auth and TOKEN:
        h['Authorization'] = 'Bearer ' + TOKEN
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=90) as r:
        return r.read()


def meta(path):
    try:
        return json.loads(get(RAW + path))
    except Exception:
        return {}


tree = json.loads(get(API, True))['tree']
paths = {t['path'] for t in tree if t['type'] == 'blob'}
os.makedirs('data/x', exist_ok=True)
old = set(os.listdir('data/x'))
cat, failed = [], []

for p in sorted(paths):
    parts = p.split('/')
    if len(parts) < 5 or parts[0] != 'data' or parts[2] not in ('airspace', 'waypoint'):
        continue
    kind = 'air' if parts[2] == 'airspace' else 'wpt'
    scope, fn = parts[3], parts[-1]
    if parts[1] == 'content':
        if not fn.lower().endswith(('.txt', '.cup')):
            continue
        m = meta(p.rsplit('.', 1)[0] + '.json') if p.rsplit('.', 1)[0] + '.json' in paths else {}
        src, name = RAW + p, fn
    elif parts[1] == 'remote' and fn.endswith('.json'):
        m = meta(p)
        src, name = m.get('uri'), fn[:-5]
        if not src or not name.lower().endswith(('.txt', '.cup')):
            continue
    else:
        continue
    try:
        data = get(src)
    except Exception as e:
        print('MISLUKT', name, e)
        failed.append(name)
        if name not in old:
            continue
        data = open('data/x/' + name, 'rb').read()
    if len(data) < 50 or data[:200].lstrip().lower().startswith(b'<!doctype html') or data[:200].lstrip().lower().startswith(b'<html'):
        print('OVERGESLAGEN (geen data)', name)
        continue
    with open('data/x/' + name, 'wb') as f:
        f.write(data)
    cat.append({'id': name, 'kind': kind, 'scope': scope, 'cc': name.split('-')[0].upper(),
                'desc': m.get('description', ''), 'update': m.get('update', ''),
                'size': len(data), 'file': 'data/x/' + name})

cat.sort(key=lambda c: (c['kind'], c['cc'], c['scope'], c['id']))
with open('data/catalog.json', 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, separators=(',', ':'))
print(len(cat), 'bestanden in catalogus,', len(failed), 'mislukt')
