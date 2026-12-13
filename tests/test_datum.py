"""Run under Linux with jq and PyYAML. Ownership changes stay inside the fixture."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT/'paperclip-datum'
PINS = json.loads((ROOT/'images/datum/pins.json').read_text())

class Companion(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.hook = self.root/'hooks/pre-start'
        self.hook.parent.mkdir()
        shutil.copy(APP/'hooks/pre-start',self.hook)
        self.old = self.root/'data/datum_gateway_config.json'
        self.config = self.root/'data/settings/datum_gateway_config.json'
        self.env = dict(os.environ,APP_KNOTS_BLAKE2B_NODE_IP='10.21.21.62',APP_KNOTS_BLAKE2B_RPC_PORT='18443',
                        APP_KNOTS_BLAKE2B_RPC_USER='rpc-user',APP_KNOTS_BLAKE2B_RPC_PASS='rpc-pw',APP_PASSWORD='dashboard')
        self.env['PATH']=str(self.root)+':'+self.env['PATH']
        for name,body in [('ip','echo "route src 192.0.2.2"'),('chown','test "$1" = 1000:1000')]:
            f=self.root/name
            f.write_text('#!/bin/sh\n'+body+'\n')
            f.chmod(0o755)

    def launch(self,success=True):
        r=subprocess.run(['bash',self.hook],env=self.env,capture_output=True,text=True)
        self.assertEqual(r.returncode==0,success,r.stdout+r.stderr)
        if success:
            self.assertNotIn('rpc-pw',r.stdout+r.stderr)
            return json.loads(self.config.read_text())

    def test_manifest(self):
        app=yaml.safe_load((APP/'umbrel-app.yml').read_text())
        services=yaml.safe_load((APP/'docker-compose.yml').read_text())['services']
        # The community details view must resolve every dependency even if
        # the user has only added Paperclip alongside the built-in store.
        self.assertEqual(app['dependencies'],['bitcoin'])
        self.assertIn('.node-ready',services['gateway']['command'][0])
        self.assertEqual(app['id'],'paperclip-datum')
        self.assertTrue(app['icon'].endswith('/main/paperclip-datum/icon.png'))
        self.assertTrue((APP/'icon.png').read_bytes().startswith(b'\x89PNG\r\n\x1a\n'))
        self.assertEqual(app['version'],PINS['umbrel_version'])
        self.assertTrue(services['gateway']['image'].startswith('ghcr.io/connorslab/convoy-datum:'+app['version']+'@sha256:'))
        self.assertEqual(app['widgets'][0]['endpoint'],'gateway:7152/umbrel-api')
        self.assertEqual(services['gateway']['ports'],['23334:23334'])
        self.assertEqual(services['gateway']['volumes'],['$'+'{APP_DATA_DIR}/data/settings/:/app/conf/'])
        self.assertEqual(services['app_proxy']['environment']['APP_PORT'],7152)
        self.assertIn(services['gateway']['image'],(ROOT/'images.lock').read_text().splitlines())

    def test_first_boot_and_solo(self):
        c=self.launch()
        self.assertEqual(c['mining']['pool_address'],'')
        self.assertEqual(c['api']['admin_password'],'dashboard')
        self.assertTrue(c['api']['modify_conf'])
        self.assertEqual(c['stratum']['listen_port'],23334)
        self.assertEqual(c['bitcoind']['rpcurl'],'10.21.21.62:18443')
        self.assertEqual(c['bitcoind']['rpcpassword'],'rpc-pw')
        self.assertTrue(c['stratum']['password_difficulty'])
        self.assertTrue(c['stratum']['vardiff_below_pool_min'])
        for key in ['pool_host','pool_port','pool_pubkey']:
            self.assertEqual(c['datum'][key],PINS[key])
        self.assertFalse(c['datum']['pooled_mining_only'])
        c['datum']['pool_host']=''
        c['stratum']['password_difficulty']=False
        self.config.write_text(json.dumps(c))
        self.assertEqual(self.launch(),c)

    def test_upgrade(self):
        old={'datum':{'pool_host':'custom.example','pool_port':28916,'pool_pubkey':'bc'*64,'pooled_mining_only':True},
             'api':{'admin_password':'user-selected','listen_port':7152,'modify_conf':True},
             'mining':{'pool_address':'user-payout','coinbase_tag_primary':'personal'},
             'stratum':{'listen_port':23334,'vardiff_below_pool_min':False}}
        self.old.parent.mkdir()
        self.old.write_text(json.dumps(old))
        new=self.launch()
        for k in ['datum','mining','api']:
            self.assertEqual(new[k],old[k])
        self.assertFalse(new['stratum']['vardiff_below_pool_min'])
        self.assertEqual(json.loads(self.old.read_text()),old)
        new['mining']['pool_address']='updated-payout'
        self.config.write_text(json.dumps(new))
        self.assertEqual(self.launch(),new)

    def test_invalid_legacy(self):
        self.old.parent.mkdir()
        self.old.write_text('{')
        self.launch(False)
        self.assertFalse(self.config.exists())

    def test_legacy_provider_upgrade(self):
        manifest=self.root/'umbrel-app.yml'
        settings=self.root/'settings.yml'
        manifest.write_text('dependencies: [paulscode-knots-blake2b]\n')
        def migrate():
            subprocess.run(['bash','-euc','source "$1"','test',APP/'exports.sh'],
                           env=dict(self.env,EXPORTS_APP_DIR=str(self.root)),check=True)
        migrate()
        self.assertEqual(yaml.safe_load(settings.read_text())['dependencies']['bitcoin'],
                         'paulscode-knots-blake2b')
        self.assertEqual(self.launch()['bitcoind']['rpcurl'],'10.21.21.62:18443')
        settings.write_text('other: saved\ndependencies: {paulscode-knots-blake2b: paulscode-knots-blake2b}\n')
        migrate()
        result=yaml.safe_load(settings.read_text())
        self.assertEqual(result['other'],'saved')
        self.assertEqual(result['dependencies']['bitcoin'],'paulscode-knots-blake2b')
        settings.write_text('dependencies: {bitcoin: btc-bitcoinknots}\n')
        migrate()
        self.assertEqual(yaml.safe_load(settings.read_text())['dependencies']['bitcoin'],'btc-bitcoinknots')
        settings.unlink()
        manifest.write_text('dependencies: [bitcoin]\n')
        migrate()
        self.assertFalse(settings.exists())

    def test_provider_selection(self):
        settings=self.root/'settings.yml'
        ready=self.config.parent/'.node-ready'
        # Include conflicting generic values and leave PaulsCode exports present.
        self.env.update(APP_BITCOIN_RPC_USER='unrelated',APP_BITCOIN_RPC_PASS='wrong-chain')
        for name,prefix,host,port in [
            ('btc-bitcoinknots','APP_BITCOIN_KNOTS','10.21.21.7','9332'),
            ('kilombino-bitcoin-knots','APP_KILOMBINO_KNOTS','10.21.21.90','18453'),
        ]:
            settings.write_text(f'dependencies: {{bitcoin: {name}}}\n')
            for key,value in [('NODE_IP',host),('RPC_PORT',port),('RPC_USER',name),('RPC_PASS','test$pass')]:
                self.env[prefix+'_'+key]=value
            node=self.launch()['bitcoind']
            self.assertEqual(node['rpcuser'],name)
            self.assertEqual(node['rpcpassword'],'test$pass')
            self.assertEqual(node['rpcurl'],host+':'+port)
            self.assertTrue(ready.exists())
            del self.env[prefix+'_RPC_PASS']
            self.launch(False)
            self.assertFalse(ready.exists())
        for name in ('bitcoin','bitcoin-knots','other-node'):
            settings.write_text(f'dependencies: {{bitcoin: {name}}}\n')
            self.launch(False)
            self.assertFalse(ready.exists())

    def test_requires_companion(self):
        del self.env['APP_KNOTS_BLAKE2B_RPC_PASS']
        self.env['APP_BITCOIN_RPC_PASS']='wrong-chain'
        self.launch(False)

if __name__=='__main__':
    unittest.main()
