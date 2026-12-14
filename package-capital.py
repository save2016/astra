from pathlib import Path
from base64 import b64encode
p=Path('capital')
def data(path,kind):
    return 'data:'+kind+';base64,'+b64encode((p/path).read_bytes()).decode()
def code(s):
    return 'data:text/javascript;base64,'+b64encode(s.encode()).decode()
three=data('three.js','text/javascript')
sources=['base','layout','precincts','regions','gardens','palaces','model','view','nav','atlas']
js='\n'.join((p/(f+'.js')).read_text() for f in sources)
(p/'city.js').write_text(js)
for file in ['hdr','reflect']:
    text=(p/(file+'.js')).read_text()
    text=text.replace("from './three.js'",f"from '{three}'")
    js=js.replace('./'+file+'.js',code(text))
js=js.replace('./three.js',three)
res={q.name:data(q.name,'image/jpeg' if q.suffix=='.jpg' else 'application/octet-stream') for q in list(p.glob('*.jpg'))+list(p.glob('*.hdr'))}
js=js.replace('const asset=name=>name','const files='+str(res)+';const asset=name=>files[name]')
html=(p/'index.html').read_text().replace('brush.woff',data('brush.woff','font/woff')).replace('<script type="module" src="city.js"></script>',f'<script type="module">{js}</script>')
for f in ('three-LICENSE','font-LICENSE','NOTICE.txt'):
    html+='\n<!--\n'+(p/f).read_text()+'\n-->\n'
Path('ImperialBeijing.html').write_text(html)
