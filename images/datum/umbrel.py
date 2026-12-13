"""Render only the paperclip-datum app directory in the store."""
import json
import re
import shutil
from pathlib import Path
import yaml

def assemble(source, pool, digest, version, upstream_version):
    if not re.fullmatch('sha256:[0-9a-f]{64}', digest):
        raise ValueError('Pass the verified multi-arch image digest')
    root = Path(__file__).resolve().parents[2]
    app = root/'paperclip-datum'
    (app/'hooks').mkdir(exist_ok=True,parents=True)
    shutil.copyfile(source/'icon.png', app/'icon.png')
    shutil.copyfile(Path(__file__).with_name('exports.sh'), app/'exports.sh')
    manifest = yaml.safe_load((source/'umbrel-app.yml').read_text())
    assert manifest['dependencies'] == ['paulscode-knots-blake2b']
    assert manifest['widgets'][0]['endpoint'] == 'gateway:7152/umbrel-api'
    repo = 'https://github.com/connorslab/paperclip-umbrel-app-store'
    manifest.update(id=app.name, name='Paperclip DATUM', port=21002,
        dependencies=['bitcoin'],
        tagline='Mine XBT with Paperclip Pool and solo fallback',
        description='Install an XBT Knots node first. In the Bitcoin dependency picker, select the PaulsCode Knots (BLAKE2b) Companion, Horizon / Retropex Bitcoin Knots or Kilombino Bitcoin Knots. Standard Bitcoin Core and SHA256 Knots cannot provide XBT work. In Config, enter your own payout address before connecting BLAKE2b miners to port 23334. Paperclip Pool is the default with automatic solo fallback. Use Show default credentials for the dashboard login.',
        developer='PaulsCode and Paperclip', submitter='connorslab', submission=repo,
        repo=repo, website='https://paperclip-xbt.xyz', support=repo+'/issues',
        icon=repo.replace('github.com','raw.githubusercontent.com')+'/main/paperclip-datum/icon.png',
        gallery=[], releaseNotes='Fixes the details page when the PaulsCode store is absent. Adds Horizon and Kilombino XBT node options and preserves existing Companion selections.')
    def dump(name, data):
        (app/name).write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=110))
    compose = yaml.safe_load((source/'docker-compose.yml').read_text())
    services = compose['services']
    gateway = services['gateway']
    assert set(services)=={'app_proxy','gateway'}
    assert gateway['image'].startswith('paulscode/datum-blake2b:'+manifest['version']+'@')
    assert gateway['ports']==['23336:23336']
    services['app_proxy']['environment']['APP_HOST']='paperclip-datum_gateway_1'
    del gateway['networks']
    assert manifest['version'] == upstream_version, 'Review the pinned upstream Umbrel version'
    assert version.rsplit('.',1)[0] == upstream_version.rsplit('.',1)[0], 'Review gateway compatibility'
    manifest['version'] = version
    dump('umbrel-app.yml',manifest)
    gateway['image']='ghcr.io/connorslab/convoy-datum:'+version+'@'+digest
    gateway['ports']=['23334:23334']
    # Umbrel ignores unsuccessful pre-start hooks. Do not reuse stale credentials.
    gateway['entrypoint']=['/bin/sh','-ec']
    gateway['command']=['test -f /app/conf/.node-ready || { echo "Select a supported XBT Knots node in DATUM dependencies." >&2; exit 1; }; exec /usr/local/bin/datum_gateway -c /app/conf/datum_gateway_config.json']
    dump('docker-compose.yml',compose)
    lock = root/'images.lock'
    rows = lock.read_text().splitlines()
    index, = [i for i,r in enumerate(rows) if r.startswith('ghcr.io/connorslab/convoy-datum')]
    rows[index]=gateway['image']
    lock.write_text('\n'.join(rows)+'\n')

    conf=json.loads((source/'data/settings/datum_gateway_config.json').read_text())
    text=(source/'hooks/pre-start').read_text()
    start=text.index("<<'DATUMCONF'\n")+len("<<'DATUMCONF'\n")
    end=text.index('\nDATUMCONF',start)
    assert conf==json.loads(text[start:end])
    assert conf['mining']['pool_address']=='' and conf['api']['modify_conf']
    conf['datum'].update(pool)
    text=text[:start]+json.dumps(conf,indent=2)+text[end:]
    text=text.replace('23336','23334')
    text=text[:text.index('# The defaults below')] + (Path(__file__).parent/'legacy.sh').read_text()+'\n'+text[text.index('if [ ! -f "${DATUM_CONFIG_FILE}" ]'):]
    marker='CURRENT_POOL_PUBKEY="$(jq'
    assert text.count(marker)==1
    text=text.replace(marker,'''DEFAULT_POOL_PUBKEY="$CONVOY_POOL_PUBKEY"
case "$(jq -r '.datum.pool_host // ""' "$DATUM_CONFIG_FILE")" in
  pool.paperclip-xbt.xyz|pool.paperclippool.xyz) DEFAULT_POOL_PUBKEY="'''+pool['pool_pubkey']+'''" ;;
esac
'''+marker)
    text=text.replace('jq --arg key "$CONVOY_POOL_PUBKEY"', 'jq --arg key "$DEFAULT_POOL_PUBKEY"')
    text=text.replace("Setting Convoy's pool public key, which is the one this chain needs.",'Setting the default pool key.')
    text=text.replace('DESIRED_OWNER="1000:1000"', 'DESIRED_OWNER="1000:1000"\nrm -f "$APP_DATA_DIR/data/settings/.node-ready"')
    begin=text.index('# The node app exports')
    end=text.index('\n\n',text.index('   "$DATUM_CONFIG_FILE" >',begin))
    text=text[:begin]+Path(__file__).with_name('provider.sh').read_text()+text[end:]
    text+='\ntouch "$APP_DATA_DIR/data/settings/.node-ready"\n'
    hook=app/'hooks/pre-start'
    hook.write_text(text)
    hook.chmod(0o755)
