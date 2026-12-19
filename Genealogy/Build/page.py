"""Assemble the private Danish, server-free reading copy and its exports."""
import base64
import json
import os
import re
import struct
import sys
from html import escape
from pathlib import Path
import make
from dansk import localise, read_da, for_web

work = Path(__file__).resolve().parent
os.chdir(work.parent)
os.umask(0o077)

def read(name):
    return (work/name).read_text(encoding="utf-8")

def picture_size(raw):
    """JPEG SOF dimensions for layout reservation without decoding the pictures."""
    assert raw[:2] == b'\xff\xd8'
    pos=2
    while raw[pos]==255:
        code=raw[pos+1]
        if code in (192,193,194,195):
            height,width=struct.unpack_from('>HH',raw,pos+5)
            return width,height
        if code==255:
            pos+=1
        else:
            pos+=2+struct.unpack_from('>H',raw,pos+2)[0]
    raise ValueError("Missing frame in JPEG")

def scan(q,r):
    title,url,name,caption=r
    raw=(Path('Records')/name).read_bytes()
    w,h=picture_size(raw)
    enc=base64.b64encode(raw).decode('ascii')
    return (f'<img id="doc-{q}" width="{w}" height="{h}" loading="lazy" decoding="async" '
            f'data-url="{escape(url)}" alt="" src="data:image/jpeg;base64,{enc}">')

def binary(name,path):
    enc=base64.b64encode(path.read_bytes()).decode('ascii')
    return f'<script type="application/octet-stream" id="file-{name}">{enc}</script>'

def build(preview=False):
    data=localise(make.P,make.F,make.S,preview)
    p,f=for_web(*data[:2])
    s=data[2]
    stories = read_da('stories') if not preview or (work/'da/stories.json').exists() else []
    history = read_da('timeline') if not preview or (work/'da/timeline.json').exists() else []
    if not preview:
        assert stories and history
    assert len({v['id'] for v in stories})==len(stories)
    for story in stories:
        assert story['people'] and set(story['people'])<=set(p),story['id']
        assert story['refs'] and set(story['refs'])<=set(s),story['id']
        if story.get('art'):
            assert story['art'] in story['refs'] and s[story['art']][2],story['id']
    for entry in history:
        assert set(entry['people'])<=set(p),entry
        assert set(entry['refs'])<=set(s),entry
    if not preview:
        make.people()
        import review  # also rebuild the internal evidence review and citation catalogue
    ged=Path('tmp/udkast.ged' if preview else 'Family_Tree.ged')
    make.gedcom(*data, target=ged)
    files={'ged':ged}
    if not preview:
        files['pdf']=Path('output/pdf/Family_Atlas.pdf')
        poster=Path('output/pdf/Stamtrae.pdf')
        if poster.is_file():
            files['poster']=poster
    payload=json.dumps(dict(people=p,families=f,sources=s,stories=stories,timeline=history),
                       ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    symbols=read('symbols.svg')
    def icon(m):
        key='i-'+m[1]
        assert f'id="{key}"' in symbols,key
        return f'<svg class="ic" aria-hidden="true"><use href="#{key}"></use></svg>'
    tpl=re.sub(r'@@i:(\w+)@@',icon,read('view.tpl'))
    parts={'CSS':read('style.css'),'JS':read('tree.js')+'\n'+read('ui.js'),
           'SYMBOLS':symbols,'JSON':payload}
    target=Path('tmp/udkast.html' if preview else 'Family_History.html')
    partial=target.with_suffix('.building')
    with partial.open('w',encoding='utf-8') as out:
        for i,chunk in enumerate(re.split(r'@@([A-Z]+)@@',tpl)):
            if not i%2:
                out.write(chunk)
            elif chunk=='IMAGES':
                for q,r in s.items():
                    if r[2]:
                        out.write(scan(q,r)+'\n')
            elif chunk=='FILES':
                for name,path in files.items():
                    out.write(binary(name,path)+'\n')
            else:
                out.write(parts[chunk])
    partial.replace(target)
    print(f'{target} · {target.stat().st_size/1048576:.1f} MiB · {len(p)} personer og roller · '
          f'{len(stories)} historier · {len(history)} nedslag · {len(s)} kilder')

if __name__=='__main__':
    build('--preview' in sys.argv)
