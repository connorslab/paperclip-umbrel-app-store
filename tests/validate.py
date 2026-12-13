import json, pathlib, re, yaml
root=pathlib.Path('.')
for p in root.rglob('*.yml'): yaml.safe_load(p.read_text())
for p in root.rglob('*.json'): json.loads(p.read_text())
apps=sorted(p.parent.name for p in root.glob('*/umbrel-app.yml'))
assert apps==['paperclip-basicswap','paperclip-datum','paperclip-wallet']
for app in apps:
    m=yaml.safe_load((root/app/'umbrel-app.yml').read_text())
    assert m['id']==app and app.startswith('paperclip-')
    c=yaml.safe_load((root/app/'docker-compose.yml').read_text())
    for service in c['services'].values():
        assert not any('8332' in str(port) for port in service.get('ports',[]))
basicswap = yaml.safe_load((root/'paperclip-basicswap'/'docker-compose.yml').read_text())
server = basicswap['services']['server']
assert server['platform'] == 'linux/amd64'
assert re.fullmatch(r'[^@]+@sha256:[0-9a-f]{64}', server['image'])
assert server['image'] in (root/'images.lock').read_text().splitlines()
assert not server['image'].startswith(('localhost', '127.'))
assert server.get('pull_policy') != 'never'
assert server['volumes'] == ['${APP_DATA_DIR}/data:/data']
assert yaml.safe_load((root/'paperclip-datum'/'umbrel-app.yml').read_text())['dependencies']==['bitcoin']
hook=(root/'paperclip-datum/hooks/pre-start').read_text()
for name in ('NODE_IP','RPC_PORT','RPC_USER','RPC_PASS'):
    assert 'APP_KNOTS_BLAKE2B_' + name in hook
assert not re.search(r'APP_BITCOIN_(RPC|NODE)', hook)
assert 'btc-bitcoinknots)' in hook and 'kilombino-bitcoin-knots)' in hook
print('YAML, JSON, IDs, dependency and RPC publication checks passed')
