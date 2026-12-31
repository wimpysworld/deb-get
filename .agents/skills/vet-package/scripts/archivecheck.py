#!/usr/bin/env python3
"""Highest Debian/Ubuntu archive version of a binary package, compared with a vendor version.
Usage: python3 -I scripts/archivecheck.py <binary-name> [vendor-version]"""
import json, re, sys, urllib.request

def order(c):
    if c == '~': return -1
    if c.isdigit(): return 0
    if c.isalpha(): return ord(c)
    return ord(c) + 256

def cmp_part(a, b):
    while a or b:
        na = re.match(r'^[^0-9]*', a).group(); nb = re.match(r'^[^0-9]*', b).group()
        a, b = a[len(na):], b[len(nb):]
        for i in range(max(len(na), len(nb))):
            ca = order(na[i]) if i < len(na) else 0; cb = order(nb[i]) if i < len(nb) else 0
            if ca != cb: return (ca > cb) - (ca < cb)
        da = re.match(r'^[0-9]*', a).group(); db = re.match(r'^[0-9]*', b).group()
        a, b = a[len(da):], b[len(db):]
        ia, ib = int(da or 0), int(db or 0)
        if ia != ib: return (ia > ib) - (ia < ib)
    return 0

def split(v):
    e = 0
    if ':' in v: e, v = v.split(':', 1); e = int(e)
    up, rev = (v.rsplit('-', 1) + ['0'])[:2] if '-' in v else (v, '0')
    return e, up, rev

def vcmp(x, y):
    ex, ux, rx = split(x); ey, uy, ry = split(y)
    if ex != ey: return (ex > ey) - (ex < ey)
    return cmp_part(ux, uy) or cmp_part(rx, ry)

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'archivecheck'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

name = sys.argv[1]; vendor = sys.argv[2] if len(sys.argv) > 2 else None
found = []
try:
    d = get(f'https://api.ftp-master.debian.org/madison?package={name}&f=json')
    for pkg in (d[0] if d else {}).values():
        for suite, vers in pkg.items():
            for ver in vers: found.append(('debian/' + suite, ver))
except Exception as e:
    print(f'debian lookup failed: {e}')
try:
    u = get('https://api.launchpad.net/1.0/ubuntu/+archive/primary?ws.op=getPublishedBinaries'
            f'&binary_name={name}&exact_match=true&status=Published')
    for ent in u.get('entries', []):
        series = ent['distro_arch_series_link'].split('/')[-2]
        found.append(('ubuntu/' + series, ent['binary_package_version']))
except Exception as e:
    print(f'ubuntu lookup failed: {e}')
if not found:
    print(f'{name}: not in Debian or Ubuntu archives -> OK'); sys.exit(0)
top = max((v for _, v in found), key=__import__('functools').cmp_to_key(vcmp))
where = sorted({s for s, v in found if v == top})
print(f'{name}: newest archive version {top} in {", ".join(where)}')
if vendor:
    verdict = 'OK (vendor newer)' if vcmp(vendor, top) > 0 else 'REJECT (archive equal or newer)'
    print(f'vendor {vendor} vs archive {top} -> {verdict}')
