"""Verify a package archive acquired by fetch-vendor.mjs; never extract or execute JS.
Usage: python tools/verify-vendor.py vendor-acquisition/sortablejs-1.15.6
Metadata must originate from a trusted approved registry acquisition. This is
not signature/provenance verification or a license/security approval.
"""
import base64, hashlib, json, re, sys, tarfile
from pathlib import Path, PurePosixPath

def verify(root: Path):
    meta = json.loads((root / 'metadata.json').read_text(encoding='utf-8'))
    name, version = meta['name'], meta['version']
    if not re.fullmatch(r'@?[a-z0-9][a-z0-9./-]*', name) or not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('Invalid name or non-exact version')
    archives = list(root.glob('*.tgz'))
    if len(archives) != 1:
        raise ValueError('Exactly one .tgz is required')
    archive = archives[0]
    digest = hashlib.sha512()
    with archive.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(block)
    actual = 'sha512-' + base64.b64encode(digest.digest()).decode('ascii')
    if actual not in meta['integrity'].split():
        raise ValueError('SHA-512 integrity mismatch')
    with tarfile.open(archive, 'r:gz') as tar:
        members = tar.getmembers()
        paths = set()
        for m in members:
            p = PurePosixPath(m.name)
            if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0] != 'package' or '\\' in m.name or m.name in paths or not (m.isfile() or m.isdir()):
                raise ValueError('Unsafe or duplicate archive entry: ' + m.name)
            paths.add(m.name)
        member = tar.getmember('package/package.json')
        if not member.isfile() or member.size > 2 * 1024 * 1024:
            raise ValueError('Invalid package.json')
        pkg = json.load(tar.extractfile(member))
        if (pkg.get('name'), pkg.get('version')) != (name, version):
            raise ValueError('Archive identity mismatch')
        licenses = [m.name for m in members if m.isfile() and re.match(r'^(licen[cs]e|copying|notice)([._-].*)?$', PurePosixPath(m.name).name, re.I)]
        if not licenses:
            raise ValueError('License/notice file missing; manual review required')
        if meta.get('license') != pkg.get('license'):
            raise ValueError('License metadata mismatch; manual review required')
    return {'name':name,'version':version,'integrity':actual,'license':pkg.get('license'),'license_files':licenses,'status':'Archive checks passed. Runtime integration, supply-chain and license review pending.'}

if __name__ == '__main__':
    try:
        if len(sys.argv) != 2: raise ValueError('Specify one acquisition directory')
        print(json.dumps(verify(Path(sys.argv[1])),ensure_ascii=False,indent=2))
    except Exception as e:
        print(f'FAIL: {e}',file=sys.stderr);sys.exit(1)
