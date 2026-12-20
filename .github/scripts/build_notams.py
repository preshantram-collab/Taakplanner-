#!/usr/bin/env python3
"""Haalt NOTAM's op voor Nederland en omgeving (FAA NOTAM Search, internationaal
ICAO-formaat) en schrijft data/notams.json met alleen de luchtruim-NOTAM's die een
Q-regel met positie, straal en hoogtes hebben. Bij een fout blijft het oude bestand staan."""
import json, re, sys, time, urllib.parse, urllib.request, datetime, os

LOCS = [
    # FIR's
    'EHAA', 'EDWW', 'EDGG', 'EBBU', 'EDMM',
    # Nederlandse velden
    'EHAM', 'EHRD', 'EHEH', 'EHGG', 'EHBK', 'EHLE', 'EHTW', 'EHDL', 'EHVK', 'EHWO',
    'EHGR', 'EHKD', 'EHTX', 'EHTE', 'EHSE', 'EHMZ', 'EHHV', 'EHDR', 'EHOW', 'EHHO',
    'EHST', 'EHMC', 'EHDP', 'EHTL', 'EHHA', 'EHAL', 'EHMA', 'EHVB', 'EHVE', 'EHLW',
    # Duitse velden dicht bij de grens
    'EDLW', 'EDLN', 'EDLP', 'EDDG', 'EDWM', 'EDLM', 'EDXN', 'EDWD', 'EDDL', 'EDLV',
]
URL = 'https://notams.aim.faa.gov/notamSearch/search'
BASE = dict(searchType='0', designatorForAccountable='', latDegrees='0', latMinutes='0',
            latSeconds='0', longDegrees='0', longMinutes='0', longSeconds='0', radius='10',
            sortColumns='5 false', sortDirection='true', designatorForNotamNumberSearch='',
            notamNumber='', radiusSearchOnDesignator='false', radiusSearchDesignator='',
            latitudeDirection='N', longitudeDirection='W', freeFormText='', flightPathText='',
            flightPathDivertAirfields='', flightPathBuffer='4', flightPathIncludeNavaids='true',
            flightPathIncludeArtcc='false', flightPathIncludeTfr='true',
            flightPathIncludeRegulatory='false', flightPathResultsType='All NOTAMs',
            archiveDate='', archiveDesignator='', notamsOnly='false', filters='',
            minRunwayLength='', minRunwayWidth='', runwaySurfaceTypes='',
            predefinedAbbreviation='', predefinedDesignators='')
Q_RE = re.compile(r'Q\)\s*(\w{4})/Q(\w{2})(\w{2})/(\w*)/(\w*)/(\w*)/(\d{3})/(\d{3})/(\d{2})(\d{2})([NS])(\d{3})(\d{2})([EW])(\d{3})')

def fetch(locs, offset):
    data = dict(BASE, designatorsForLocation=','.join(locs), offset=str(offset))
    req = urllib.request.Request(URL, data=urllib.parse.urlencode(data).encode(),
                                 headers={'User-Agent': 'taakplanner (github.com/preshantram-collab/taakplanner-)',
                                          'Content-Type': 'application/x-www-form-urlencoded'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8', 'replace'))

def iso(s):
    if not s: return None
    s = s.strip()
    if s.startswith('PERM'): return 'PERM'
    m = re.match(r'(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})', s)
    if not m: return None
    y, mo, d, h, mi = map(int, m.groups())
    return f'20{y:02d}-{mo:02d}-{d:02d}T{h:02d}:{mi:02d}:00Z'

def field(msg, k, nxt):
    m = re.search(r'\b' + k + r'\)\s*(.*?)(?=\s\b(?:' + '|'.join(nxt) + r')\)|\Z)', msg, re.S)
    return m.group(1).strip() if m else ''

def parse(n):
    msg = (n.get('icaoMessage') or '').replace('\r', '')
    q = Q_RE.search(msg)
    if not q: return None
    fir, s1, s2, traffic, purpose, scope, lo, hi, lad, lam, ns, lod, lom, ew, rad = q.groups()
    lat = int(lad) + int(lam) / 60; lat = -lat if ns == 'S' else lat
    lon = int(lod) + int(lom) / 60; lon = -lon if ew == 'W' else lon
    rad = int(rad)
    if 'W' not in scope and not s1.startswith(('R', 'W', 'A')): return None
    if rad >= 100: return None
    num = re.search(r'([A-Z]\d{4}/\d{2})', msg)
    return dict(
        id=(num.group(1) if num else n.get('notamNumber') or ''),
        loc=n.get('icaoId') or n.get('facilityDesignator') or '',
        q='Q' + s1 + s2, scope=scope, purpose=purpose,
        lat=round(lat, 4), lon=round(lon, 4), r=rad,
        lo=int(lo) * 100, hi=int(hi) * 100,
        F=field(msg, 'F', ['G']), G=field(msg, 'G', ['ZZZZ']),
        B=iso(field(msg, 'B', ['C', 'D', 'E'])), C=iso(field(msg, 'C', ['D', 'E'])),
        est='EST' in field(msg, 'C', ['D', 'E']),
        D=field(msg, 'D', ['E']), E=field(msg, 'E', ['F', 'G'])[:900],
    )

def main():
    out, seen, errors = [], set(), 0
    for i in range(0, len(LOCS), 10):
        locs, off = LOCS[i:i + 10], 0
        while True:
            try:
                r = fetch(locs, off)
            except Exception as e:
                print('fout', locs, off, e, file=sys.stderr); errors += 1; break
            lst = r.get('notamList') or []
            for n in lst:
                p = parse(n)
                if p and (p['id'], p['loc']) not in seen:
                    seen.add((p['id'], p['loc'])); out.append(p)
            off += len(lst)
            if not lst or off >= int(r.get('totalNotamCount') or 0) or off > 1500: break
            time.sleep(1)
        time.sleep(1)
    now = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
    out = [n for n in out if n['C'] in (None, 'PERM') or n['C'] >= now]
    if not out and errors:
        print('Geen NOTAM-data opgehaald; oud bestand blijft staan'); return
    os.makedirs('data', exist_ok=True)
    json.dump({'generated': now, 'source': 'FAA NOTAM Search (ICAO)', 'count': len(out), 'items': out},
              open('data/notams.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(out), 'luchtruim-NOTAMs')

main()
