"""Danish reading copy. Preserve the original family data and source identifiers."""
from pathlib import Path
import json

root = Path(__file__).resolve().parent
fields = {'story','note','life','work','relative','birthplace','baptplace','confplace',
          'deathplace','deathNote','cremationplace','intermentplace','memorial','burial'}

def read_da(key):
    return json.loads((root / 'da' / (key + '.json')).read_text(encoding="utf-8"))

def place(s):
    if s:
        for old, new in [('Church','Kirke'),('Funen','Fyn'),('Copenhagen','København'),
                         ('Norway','Norge'), ('Germany','Tyskland'),('Sweden','Sverige')]:
            s=s.replace(old,new)
    return s

def localise(P,F,S,preview=False):
    da = read_da('people')
    ds = read_da('sources')
    if not preview:
        assert set(P) == set(da), sorted(set(P)^set(da))
        assert set(S) == set(ds), sorted(set(S)^set(ds))
    people, sources = {}, {}
    for k,p in P.items():
        wanted=fields.intersection(p)
        tr=da.get(k,{})
        if not preview:
            assert wanted<=set(tr), (k, wanted-set(tr))
            assert all(isinstance(tr[a],str) and tr[a].strip() for a in wanted), k
        people[k]={**p,**{a:tr[a] for a in wanted if tr.get(a)}}
    for q,r in S.items():
        title,url,image,caption = (r+[None,None])[:4]
        if q in ds:
            da_title,da_caption=ds[q]
            if not preview:
                assert isinstance(da_title,str) and da_title.strip(),q
                assert not caption or (isinstance(da_caption,str) and da_caption.strip()),q
            title,caption=da_title,da_caption
        sources[q]=[title,url,image,caption]
    families=[[a,b,cs,date,place(loc),q] for a,b,cs,date,loc,q in F]
    return people,families,sources

def relation(k,p):
    if k=='perO':
        return 'Frederiks adoptivfar'
    if p.get('relative'):
        return p['relative']
    gen=p['generation']
    if gen==2:
        return {'n':'Farfar','y':'Farmor','h':'Morfar','m':'Mormor'}[p['side']]
    who='oldefar' if p['sex']=='M' else 'oldemor'
    if gen==3:
        return who.capitalize()
    return ('' if gen==4 else str(gen-3)+' × ') + ('Tip' if gen==4 else 'tip') + who

def for_web(people, families):
    result={}
    for k,p in people.items():
        name=(p['given']+' '+p['family']).strip()
        profile={field:value for field,value in p.items() if field not in ('doc','profile','check')}
        profile.update(name=name,label=p.get('knownAs',name),role=relation(k,p),refs=p['refs'].split())
        result[k]=profile
    roles=[
        ('you','Dig','Udgangspunkt','',0,'Her mødes de to sider af familien. Din fars gren fører til Niels og Yvonne i Gentofte. På din mors side finder du Harry, der kørte taxa i Odsherred, og Marryon, som voksede op i Brunshuse på Fyn.',[]),
        ('father','Far','Din far','M',1,'Dine bedsteforældre på fars side var Niels Christian Grønbech og Yvonne Feuer Olsson. Det var huset på Brogårdsvej i Gentofte, du genkendte. Via dem kan du følge familierne videre til blandt andet Løkken, Ringkøbing og København.',['F1','F2','G49']),
        ('mother','Mor','Din mor','F',1,'Din mor er datter af Harry Jensen og Marryon Daurehøj. Du husker navnene på Harrys to vognmandsforretninger. Du kendte din mormor som Marion. I den fynske kirkebog står der Marryon.',['F3','F5','F11','SB43'])]
    for k,name,role,sex,gen,story,refs in roles:
        result[k]=dict(name=name,label=name,role=role,sex=sex,generation=gen,given=name,family='',
                       story=story,refs=refs,life='',private=True,
                       note='Af hensyn til privatlivet viser træet de nulevende i familien uden navn og fødselsdato.')
    f=[['father','mother',['you'],None,None,None]]+families
    return result,f
