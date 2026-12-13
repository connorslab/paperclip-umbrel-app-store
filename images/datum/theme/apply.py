"""Apply presentation-only changes to the pinned gateway before CMake embeds www."""
from pathlib import Path
import base64
import sys

theme = Path(__file__).parent
web = Path(sys.argv[1])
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
        value = '<td>$'+'{STRATUM_HASHRATE_ESTIMATE}</td>'
        assert html.count(value) == 1
        html = html.replace(value,value.replace('<td>', '<td id="pc-estimate">'))
        html = html.replace(live,live+(theme/'chart.html').read_text())
        html = html.replace('</body>', '<script>\n'+(theme/'chart.js').read_text()+'\n</script></body>')
    path.write_text(html)
for name in ['home','foot','config','config_errors','config_restart']:
    path = web/(name+'.html')
    html = path.read_text()
    assert html.count('</body>') == 1
    html = html.replace('<p class="note">Note: This page does not automatically refresh</p>', '')
    path.write_text(html.replace('</body>', script+'\n</body>'))
