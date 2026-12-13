"""Recreate the Paperclip wrapper from an exact PaulsCode tree. Never patch a checkout in place."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
pins = json.loads((here/'pins.json').read_text())
pool = {k: pins[k] for k in ('pool_host','pool_port','pool_pubkey')}
pool['pooled_mining_only'] = False
repos = {'startos': 'datum-blake2b-startos', 'umbrel': 'umbrel-store'}

def checkout(which, dest):
    if dest.exists():
        raise SystemExit(f'{dest} already exists. Use a new output directory.')
    def git(*args):
        subprocess.run(['git','-C',str(dest),*args],check=True)
    dest.mkdir(parents=True)
    git('init','-q')
    git('fetch','-q','--depth=1',f'https://github.com/paulscode/{repos[which]}',pins[which])
    git('checkout','-q','FETCH_HEAD')
    return dest

def change(path, *pairs):
    text = path.read_text()
    for old,new in pairs:
        if text.count(old) != 1:
            raise ValueError(f'Upstream changed in {path}: {old}')
        text = text.replace(old,new)
    path.write_text(text)

def startos(root):
    pkg = root/'startos'
    subprocess.run(['git','apply',str(here/'nodes.patch')], cwd=root, check=True)
    with (root/'.dockerignore').open('a') as f:
        f.write('\n.startos\nnode_modules\njavascript\n*.s9pk\n')
    change(root/'Dockerfile',
           ('ARG DATUM_REF='+pins['gateway']+'\n', 'ARG DATUM_REF='+pins['gateway']+'\n'),
           ('build-essential cmake pkgconf', 'python3 build-essential cmake pkgconf'),
           ('RUN cmake -B build', 'COPY paperclip-theme /theme\nRUN python3 /theme/apply.py /src/www\nRUN cmake -B build'))
    shutil.copytree(here/'theme',root/'paperclip-theme',ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy(here/'pins.json', root/'paperclip-theme/pins.json')
    change(pkg/'manifest/index.ts',
           ("id: 'datum-blake2b'", "id: 'paperclip-datum'"),
           ("title: 'Datum Gateway (BLAKE2b) Companion'", "title: 'Paperclip DATUM'"),
           ('https://github.com/paulscode/datum-blake2b-startos','https://github.com/connorslab/paperclip-umbrel-app-store/tree/main/images/datum'),
           ('https://github.com/OCEAN-xyz/datum_gateway','https://github.com/paulscode/datum_gateway'),
           ('https://ocean.xyz','https://paperclip-xbt.xyz'))
    change(pkg/'utils.ts',('export const stratumPort = 23336','export const stratumPort = 23338'),
           ('export const uiPort = 7153','export const uiPort = 7154'))
    # Seed only on install. An empty host saved later means solo and must stay empty.
    change(pkg/'init/seedFiles.ts',('await storeJson.merge(effects, {})',
        'await storeJson.merge(effects, { config: { datum: '+json.dumps(pool)+' } })'))
    change(pkg/'actions/config/datum.ts',
        ("import { convoyPoolPubkey } from '../../utils'", "const paperclipKey = '"+pool['pool_pubkey']+"'"),
        ('default: convoyPoolPubkey,','default: paperclipKey,'))
    change(pkg/'init/seedPoolPubkey.ts',
        ('pool_pubkey: convoyPoolPubkey,', "pool_pubkey: store?.config?.datum?.pool_host === '"+pool['pool_host']+"' ? '"+pool['pool_pubkey']+"' : convoyPoolPubkey,"))
    # Keep dictionary IDs and translations linked to the original keys.
    for path in [pkg/'actions/config/datum.ts',pkg/'i18n/dictionaries/default.ts']:
        s = path.read_text()
        s = re.sub('The key that authenticates the pool to you, prefilled[^\\n]+?starting\\.', 'Verify the pool public key before saving. Paperclip uses the key published by pool.paperclip-xbt.xyz. Enter the new pool’s 128 hexadecimal characters when switching pools.', s)
        path.write_text(s)
    i18n = pkg/'manifest/i18n.ts'
    i18n.write_text("""const shortEn = 'Mine with Paperclip Pool and fall back to solo mining'
const longEn = 'DATUM Gateway for BLAKE2b ASICs. Use the PaulsCode Knots (BLAKE2b) Companion or Horizon or Kilombino Knots for XBT (29.5.1 revision 4 or later in that series). The Companion takes priority if both are installed. Set your own payout address before starting. New installs use Paperclip Pool with solo fallback.'

"""+'export const short =' + i18n.read_text().split('export const short =',1)[1])
    info = pkg/'versions/current.ts'
    upstream_version = re.search(r"version: '([0-9.:]+)'",info.read_text())[1]
    if upstream_version.split(':')[0] != pins['startos_version'].split(':')[0]:
        raise ValueError('Review the new upstream version and migrations before updating pins.json')
    change(info,("version: '"+upstream_version+"'", "version: '"+pins['startos_version']+"'"))
    notes = "Adds Horizon and Kilombino Knots support for XBT. Existing PaulsCode nodes keep priority, including during a node restart. Mining and payout settings are unchanged."
    info.write_text(re.sub(r'const notes =.*?export const current', "const notes = '"+notes+"'\n\nexport const current", info.read_text(),flags=re.S))
    for name in ('README.md','instructions.md'):
        shutil.copy(root/name,root/('upstream-'+name))
        (root/name).write_text((here/'startos.md').read_text())

if __name__ == '__main__':
    dest = Path(sys.argv[2]).resolve()
    if sys.argv[1]=='startos':
        startos(checkout('startos',dest))
    elif sys.argv[1]=='umbrel':
        from umbrel import assemble
        assemble(checkout('umbrel',dest)/'paulscode-datum-blake2b', pool, sys.argv[3], pins['umbrel_version'], pins['umbrel_upstream_version'])
    else:
        raise SystemExit('Use startos or umbrel')
