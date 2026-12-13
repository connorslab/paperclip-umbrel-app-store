"""Check the upstream companion pair. Only --write updates the reviewed lock file."""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path
import yaml
from prepare import checkout, here, pins, repos, startos

parser = argparse.ArgumentParser()
parser.add_argument('--write',action='store_true',help='update pins.json after checking both wrappers')
parser.add_argument('--pinned',action='store_true',help='check the current locked revisions offline from branch tips')
parser.add_argument('--release',help='new StartOS package version, including :revision')
args = parser.parse_args()
original = pins.copy()
with tempfile.TemporaryDirectory() as tmp:
    for which, repo in repos.items():
        if not args.pinned:
            pins[which] = subprocess.check_output(['git','ls-remote','https://github.com/paulscode/'+repo,'HEAD'],text=True).split()[0]
        checkout(which,Path(tmp)/which)
    wrapper = Path(tmp)/'startos'
    app = Path(tmp)/'umbrel/paulscode-datum-blake2b'
    pins['gateway'] = re.search(r'^ARG DATUM_REF=([a-f0-9]{40})$',(wrapper/'Dockerfile').read_text(),re.M)[1]
    manifest=yaml.safe_load((app/'umbrel-app.yml').read_text())
    assert manifest['dependencies']==['paulscode-knots-blake2b']
    assert 'knots-blake2b' in (wrapper/'startos/dependencies.ts').read_text()
    if pins['umbrel_upstream_version'] != manifest['version']:
        parser.error('Review the new upstream Umbrel version and update both version pins before rebuilding')
    if args.release:
        assert re.fullmatch(r'\d+\.\d+\.\d+:\d+',args.release)
        pins['startos_version']=args.release
    for k in pins:
        if original[k]!=pins[k]:
            print(k,original[k],'->',pins[k])
    startos(wrapper)
    print('Review upstream changes, especially the gateway revision and the node RPC exports.')
    if args.write:
        if pins['startos']!=original['startos'] and not args.release:
            parser.error('Supply the new StartOS --release version')
        (here/'pins.json').write_text(json.dumps(pins,indent=2)+'\n')
