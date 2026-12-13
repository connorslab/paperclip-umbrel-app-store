"""Add the status view and its read-only payout field before CMake embeds www."""
from pathlib import Path
import base64
import json
import re
import sys

theme = Path(__file__).parent
web = Path(sys.argv[1])
pins = theme / 'pins.json'
if not pins.exists():
    pins = theme.parent / 'pins.json'
pool_key = json.loads(pins.read_text())['pool_pubkey']
assert re.fullmatch('[0-9a-f]{128}', pool_key)
api = web.parent / 'src/datum_api.c'
source = api.read_text()
marker = 'DATUM_API_VarEntry var_entries[] = {'
assert source.count(marker) == 1 and 'paperclip_payouts' not in source
payouts = (theme/'payouts.c').read_text().replace('@POOL_KEY@', pool_key)
source = source.replace(marker, 'static bool paperclip_status(struct buf *, const T_DATUM_API_DASH_VARS *);\n' +
                        marker + '\n\t{"PAPERCLIP_ACTIVE", paperclip_status},')
clients = 'enum MHD_Result datum_api_client_dashboard(struct MHD_Connection *connection) {'
auth = 'if (!datum_api_check_admin_password_httponly(connection, datum_api_create_response_authfail_clients)) {\n\t\treturn MHD_YES;\n\t}'
assert source.count(clients) == source.count(auth) == 1
source = source.replace(clients, payouts + '\n' + clients)
api.write_text(source.replace(auth, auth + """
    if (MHD_lookup_connection_value(connection, MHD_GET_ARGUMENT_KIND, "payouts"))
        return paperclip_payouts(connection);"""))
css = web/'assets/style.css'
def url(name):
    return base64.b64encode((theme/name).read_bytes()).decode()
style = (theme/'paperclip.css').read_text().replace('@FONT@', url('manrope.woff2')).replace('@MARK@', url('mark.svg'))
assert '/* Paperclip */' not in css.read_text()
css.write_text(css.read_text() + '\n' + style)
script = '<script>\n' + (theme/'live.js').read_text() + '\n</script>'
header = '<h1>Paperclip <span>DATUM Gateway</span></h1>' + (theme/'toggle.html').read_text()
live = '<div id="pc-live"><span></span><label><input type="checkbox" checked> Auto-refresh · 15s</label><button type="button">Refresh</button></div>'
for name in ['home','clients_top','threads_top','coinbaser_top','config','config_noauth_top','config_errors','config_restart']:
    path = web/(name+'.html')
    html = path.read_text()
    assert html.count('<h1>') == 1 and html.count('</head>') == 1, name
    html = html[:html.index('<h1>')] + header + html[html.index('</h1>')+5:]
    html = html.replace('style="background-color: darkslategrey;"','aria-current="page"')
    if name in ('home','clients_top','threads_top','coinbaser_top'):
        assert html.count('<div class="tables-container">') == 1
        html = html.replace('<div class="tables-container">',live+'<div class="tables-container">')
    if name == 'home':
        view = (theme/'status.html').read_text().replace('<!-- chart -->', (theme/'chart.html').read_text())
        start = html.index('<div class="tables-container">')
        end = html.index('<script>', start)
        fields = set(re.findall(r'\$\{\w+\}', html[start:end]))
        assert fields <= set(re.findall(r'\$\{\w+\}', view)), 'Review new upstream status fields'
        html = html[:start] + view + html[end:]
        scripts = '\n'.join((theme/f'{part}.js').read_text() for part in ('status', 'chart'))
        html = html.replace('</body>', '<script>\n'+scripts+'\n</script></body>')
    path.write_text(html)
for name in ['home','foot','config','config_errors','config_restart']:
    path = web/(name+'.html')
    html = path.read_text()
    assert html.count('</body>') == 1
    html = html.replace('<p class="note">Note: This page does not automatically refresh</p>', '')
    path.write_text(html.replace('</body>', script+'\n</body>'))
