#!/usr/bin/env python3
"""Pinned, local Linux x86_64 tools only. No global installation."""
import hashlib
from pathlib import Path
import platform
import tarfile
import urllib.request

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT / '.tools'
TOOLS.mkdir(exist_ok=True)

def download(url, name, digest):
    path = TOOLS / name
    if not path.exists():
        with urllib.request.urlopen(url) as response:
            path.write_bytes(response.read())
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f'Checksum mismatch: {path}; remove and retry')
    print(f'SHA256 OK: {name}')
    return path

download('https://repo.maven.apache.org/maven2/org/itsallcode/openfasttrace/'
         'openfasttrace/4.10.0/openfasttrace-4.10.0.jar',
         'openfasttrace-4.10.0.jar',
         '8449a1652f140841a89fb053b71130b9c880fe2b7dd06f3490ae9c740a0c5e08')
if platform.system() != 'Linux' or platform.machine() != 'x86_64':
    raise SystemExit('Bundled JRE setup supports Linux x86_64 only; use JAVA with Java 17+ elsewhere')
archive = download('https://cdn.azul.com/zulu/bin/'
                   'zulu21.40.17-ca-jre21.0.6-linux_x64.tar.gz', 'jre.tar.gz',
                   '8524ef3c76ae1e00bb020044557c5ae1a59d985eee0394d71fc9b2414d083d33')
if not (TOOLS / 'jre').exists():
    with tarfile.open(archive) as tar:
        tar.extractall(TOOLS, filter='data')
    (TOOLS / 'zulu21.40.17-ca-jre21.0.6-linux_x64').rename(TOOLS / 'jre')
print('Local tools ready. Install syntax-check dependencies with npm ci --ignore-scripts.')
