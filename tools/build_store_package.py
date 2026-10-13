#!/usr/bin/env python3
"""Build a clean Chrome Web Store ZIP from the extension at the repo root.

No private signing key, GitHub update_url, or unrelated repo files are included.
"""
import argparse
import json
from pathlib import Path
import re
import zipfile

ALLOWED_EXT = {'.html', '.js', '.css', '.json', '.png', '.jpg', '.jpeg', '.webp', '.svg', '.woff', '.woff2', '.gif', '.wasm'}


def build(repo: Path, output: Path, tag: str = ''):
    repo = repo.resolve()
    manifest_file = repo / 'manifest.json'
    manifest = json.loads(manifest_file.read_text('utf-8'))
    version = str(manifest.get('version', ''))
    if not re.fullmatch(r'\d+(?:\.\d+){0,3}', version):
        raise ValueError('Manifest version is invalid.')
    if tag and tag != f'v{version}':
        raise ValueError(f'Release tag {tag!r} does not match manifest v{version}.')

    # The store decides the update source and the identity for the existing
    # item. Never send self-hosted manifest settings to the store.
    manifest.pop('key', None)
    manifest.pop('update_url', None)
    manifest['host_permissions'] = [x for x in manifest.get('host_permissions', [])
                                    if x != 'https://niobium-exe.github.io/*']

    output.parent.mkdir(parents=True, exist_ok=True)
    file_count = 0
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('manifest.json', json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
        file_count += 1
        # Runtime files are at repository root; do not include tools, docs,
        # build artifacts, test data, source maps, signing keys, or workflows.
        for path in sorted(repo.iterdir()):
            if not path.is_file() or path.name.startswith('.') or path.name == 'manifest.json':
                continue
            if path.suffix.lower() not in ALLOWED_EXT:
                continue
            archive.write(path, path.name)
            file_count += 1

    with zipfile.ZipFile(output) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == file_count
        check = json.loads(archive.read('manifest.json'))
        assert check['version'] == version
        assert 'key' not in check and 'update_url' not in check
    print(f'Created Chrome Web Store ZIP: {output} (v{version}, {file_count} files)')
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path('.'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--tag', default='')
    args = parser.parse_args()
    build(args.repo, args.out, args.tag)
