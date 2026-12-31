#!/usr/bin/env python3
"""Inspect a .deb: control fields, maintainer scripts, highest GLIBC symbol.
Usage: python3 -I scripts/debinspect.py <file.deb>   (no dpkg-deb needed)"""
import io, os, re, subprocess, sys, tarfile, tempfile

def ar_members(data):
    if data[:8] != b"!<arch>\n":
        sys.exit("not an ar archive")
    off = 8
    while off < len(data):
        h = data[off:off + 60]
        name = h[:16].decode().strip().rstrip('/')
        size = int(h[48:58])
        yield name, data[off + 60:off + 60 + size]
        off += 60 + size + (size & 1)

def open_tar(name, body):
    if name.endswith('.zst'):
        body = subprocess.run(['zstd', '-dc'], input=body, capture_output=True, check=True).stdout
        return tarfile.open(fileobj=io.BytesIO(body), mode='r:')
    return tarfile.open(fileobj=io.BytesIO(body), mode='r:*')

with open(sys.argv[1], 'rb') as fh:
    data = fh.read()
glibc = []
elf_count = 0
for name, body in ar_members(data):
    if name.startswith('control.tar'):
        t = open_tar(name, body)
        for m in t.getmembers():
            base = os.path.basename(m.name)
            if not m.isfile() or base in ('md5sums', 'conffiles', 'shlibs', 'triggers'):
                continue
            print(f"===== control: {base} =====")
            print(t.extractfile(m).read().decode(errors='replace'))
    elif name.startswith('data.tar'):
        t = open_tar(name, body)
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for m in t.getmembers():
                if not m.isfile() or m.size < 64:
                    continue
                f = t.extractfile(m)
                head = f.read(4)
                if head != b"\x7fELF":
                    continue
                out = os.path.join(tmp, str(len(paths)))
                with open(out, 'wb') as w:
                    w.write(head + f.read())
                paths.append((m.name, out))
            elf_count = len(paths)
            for orig, p in paths:
                r = subprocess.run(['readelf', '-V', '-W', p], capture_output=True, text=True)
                vs = re.findall(r'GLIBC_(\d+\.\d+(?:\.\d+)?)', r.stdout)
                if vs:
                    top = max(vs, key=lambda v: tuple(map(int, v.split('.'))))
                    glibc.append((tuple(map(int, top.split('.'))), top, orig))
print("===== binaries =====")
print(f"ELF files: {elf_count}")
if glibc:
    glibc.sort()
    print(f"Highest GLIBC symbol: {glibc[-1][1]} (in {glibc[-1][2]})")
else:
    print("Highest GLIBC symbol: none (static or non-native)")
