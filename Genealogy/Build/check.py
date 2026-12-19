"""Local consistency checks. No network use. Run with python3 -B Build/check.py."""
import base64
import hashlib
import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
def read(name):
    return (ROOT / name).read_text(encoding="utf-8")

data = json.loads(read("Build/genealogy.json"))
people, families, sources = (data[key] for key in ("people", "families", "sources"))
roles = {"you": 0, "father": 1, "mother": 1}
gens = {**roles, **{k: p["generation"] for k, p in people.items()}}
parents = {"you": ["father", "mother"]}
used = set()
for dad, mum, children, date, place, ref in families:
    assert dad or mum
    if dad:
        assert people[dad]["sex"] == "M", dad
    if mum:
        assert people[mum]["sex"] == "F", mum
    if ref:
        used.add(ref)
    assert not date or (ref and dad and mum)
    for child in children:
        assert child not in parents, child
        parents[child] = [k for k in (dad, mum) if k]
        assert all(gens[k] == gens[child] + 1 for k in parents[child]), child

def ancestors(k):
    yield k
    for parent in parents.get(k, []):
        yield from ancestors(parent)

direct = set(ancestors("you")) - roles.keys()
assert direct == {k for k, p in people.items() if not p.get("relative")}
assert parents["mother"] == ["harry", "marion"]
assert "harry" not in parents
assert "born" not in people["harry"] and people["harry"]["resref"] == "F12"
assert people["harry"]["residence"] == 'Skolegade 13, 4534 Hørve'
assert {"F12","Htitle","HSG","HF80","HF85a","HF85m","H93wed","HS95","HO78","HT79"} <= set(people["harry"]["refs"].split())
assert {"F13","M80H","M80HD","HF80"} <= set(people["marion"]["refs"].split())
assert parents["marion"] == ["christianD", "sonjaC"]
assert parents["christianD"] == ["martinD", "annaJ"]
assert parents["sonjaC"] == ["hansAdolf", "almaAugusta"]
assert parents["annaJ"] == ["karenUng"]
assert {"F11","SB43","DR57"} <= set(people["marion"]["refs"].split())
for key, p in people.items():
    refs = p["refs"].split()
    assert refs and len(refs) == len(set(refs)), key
    assert (ROOT/"People"/(key + ".md")).is_file()
    assert (ROOT/"Records"/(p["doc"] + ".md")).is_file()
    if p.get('deathNote'):
        assert not p.get('death') and set(p['deathSources'].split()) <= set(refs), key
    used.update(refs)
    for given, family, kind, cite in p.get("aliases",[]):
        assert given and family and kind in ("aka","married","birth") and cite in refs, key
    for field in ("bref", "dref", "bapref", "iref", "cref", "linkref", "confref", "resref"):
        if p.get(field):
            assert p[field] in refs, (key, field)
assert used == sources.keys(), sorted(used ^ sources.keys())
print(f"Tree: {len(direct)} direct ancestors, {len(people) - len(direct)} collateral relatives, {len(sources)} sources")

reader_sources = sources

class Gallery(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.targets, self.remote, self.images = set(), set(), set(), {}
        self.record = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        ident = a.get("id")
        if ident:
            assert ident not in self.ids, ident
            self.ids.add(ident)
        if a.get("href", "").startswith("#"):
            self.targets.add(a["href"][1:])
        if tag == "script":
            assert not a.get("src")
        if tag == "html":
            assert a["lang"] == "da"
        if ident and ident.startswith("doc-"):
            self.record = ident[4:]
            assert a["data-url"] == reader_sources[self.record][1]
        if a.get("src"):
            assert tag == "img" and a["src"].startswith("data:image/jpeg;base64,")
            content = base64.b64decode(a["src"].split(",", 1)[1], validate=True)
            assert content[:2] == b"\xff\xd8" and content[-2:] == b"\xff\xd9"
            assert self.record and self.record not in self.images
            self.images[self.record] = hashlib.sha256(content).digest()
            self.record = None
        if tag == "a" and a.get("href", "").startswith("http"):
            self.remote.add(a["href"])
            assert "noreferrer" in a["rel"]
        assert tag not in ("iframe", "embed", "object", "form", "link")

html = read("Family_History.html")
gallery = Gallery()
gallery.feed(html)
gallery.close()
assert not gallery.targets - gallery.ids, gallery.targets - gallery.ids
assert {"tree","world","nodes","edges","stories","timeline","archive","people","panel","viewer","lookup","sheet","data","file-pdf","file-poster","file-ged"} <= gallery.ids
assert '<html lang="da">' in html and not re.search(r'@@(?:[A-Z]+|i:\w+)@@',html)
reader = json.loads(html.split('<script id="data" type="application/json">',1)[1].split('</script>',1)[0])
assert set(reader['people']) == people.keys()|roles.keys()
assert set(reader['sources']) == sources.keys()
da_people = json.loads(read("Build/da/people.json"))
da_sources = json.loads(read("Build/da/sources.json"))
assert set(da_people)==set(people) and set(da_sources)==set(sources)
for k,p in reader['people'].items():
    assert p['label'] and p['role'] and p['story'] and p['note']
    if k in roles:
        assert p['private'] and not any(p.get(key) for key in ['born','death','memorial','work','birthplace'])
        continue
    for field,s in da_people[k].items():
        assert s and s==p[field], (k,field)
    assert p['refs']==people[k]['refs'].split()
    assert p['name']==(people[k]['given']+' '+people[k]['family']).strip()
    assert p.get('tier')==people[k].get('tier') and p.get('adoptive')==people[k].get('adoptive')
    assert set(p['refs'])<=reader['sources'].keys()
assert 'mormor' in da_people['marion']['story'] and 'farmor' not in da_people['marion']['story']
assert reader['people']['harry']['role']=='Morfar' and reader['people']['marion']['role']=='Mormor'
assert reader['people']['niels']['role']=='Farfar' and reader['people']['yvonne']['role']=='Farmor'
assert reader['families'][0]==['father','mother',['you'],None,None,None]
assert len(reader['families'])==len(families)+1
for found,expected in zip(reader['families'][1:],families):
    assert found[:4]==expected[:4] and found[5]==expected[5]
for k,(title,url,photo,caption) in reader['sources'].items():
    r=(sources[k]+[None,None])[:4]
    assert title and (not r[3] or caption) and [title,caption]==da_sources[k]
    assert [url,photo]==r[1:3] and (not url or urlsplit(url).scheme in ['http','https']),k
for part in ['stories','timeline']:
    assert reader[part]==json.loads(read('Build/da/'+part+'.json'))
    for entry in reader[part]:
        assert entry['people'] and set(entry['people'])<=people.keys()
        assert entry['refs'] and set(entry['refs'])<=sources.keys()
for s in reader['stories']:
    assert s['title'] and s['paras'] and s['lead'] and s['id'].isascii()
    for q in filter(None,[s.get('art'),*s.get('pictures',[]) ]):
        assert q in s['refs'] and reader['sources'][q][2]
    for label,url in s.get('links',[]):
        assert label and urlsplit(url).scheme in ['https','http']
    assert set((s.get('photoLabels') or {}).keys())<=set(s['refs'])
assert len({s['id'] for s in reader['stories']})==len(reader['stories'])>=59
assert {'harry','skolegade','harrys-familie','emmerich','ordrup','tank','telt','barndom','cykel','brogardsvej','olsson','navnet'}<={s['id'] for s in reader['stories']}
assert {k for story in reader['stories'] for k in story['people']} == people.keys(), 'Every named person must have a story'
years=[e['year'] for e in reader['timeline']]
assert len(years)>=209 and years==sorted(years)
for typ,name in [('ged','Family_Tree.ged'),('pdf','output/pdf/Family_Atlas.pdf'),('poster','output/pdf/Stamtrae.pdf')]:
    raw=html.split(f'id="file-{typ}">',1)[1].split('</script>',1)[0]
    assert base64.b64decode(raw,validate=True)==(ROOT/name).read_bytes(),typ
print(f"Reading copy: Danish text with {len(reader['stories'])} stories and {len(years)} linked events, three downloads match disk")
assert "connect-src 'none'" in html and "no-referrer" in html
excerpts = {q: r[2] for q, r in reader_sources.items() if len(r) > 2 and r[2]}
assert gallery.images.keys() == excerpts.keys()
for key, name in excerpts.items():
    assert hashlib.sha256((ROOT/"Records"/name).read_bytes()).digest() == gallery.images[key], key
print(f"HTML: {len(gallery.ids)} unique IDs, all local targets resolved, {len(excerpts)} embedded scans match disk")

ged = (ROOT / "Family_Tree.ged").read_bytes()
assert b"\n" not in ged.replace(b"\r\n", b"")
assert max(map(len, ged.splitlines())) <= 253
lines = ged.decode("utf-8").splitlines()
assert lines[0] == "0 HEAD" and lines[-1] == "0 TRLR"
assert "1 CHAR UTF-8" in lines and "2 VERS 5.5.1" in lines and "1 LANG Danish" in lines
records, kinds, pointers = {}, {}, set()
last, current = 0, None
for line in lines:
    level, token, *other = line.split(" ", 2)
    assert int(level) <= last + 1, line
    last = int(level)
    if not last:
        current = token if token.startswith("@") else None
        if current:
            assert current not in records
            records[current], kinds[current] = [], other[0]
    elif current:
        records[current].append(line)
    if last and other and re.fullmatch(r"@\w+@", other[0]):
        pointers.add(other[0])
assert pointers <= records.keys(), pointers - records.keys()
assert Counter(kinds.values()) == {"SUBM":1, "INDI":len(gens), "FAM":len(families)+2, "SOUR":len(sources)}
role_count = 0
for id_, kind in kinds.items():
    block = records[id_]
    if kind == "INDI":
        if "1 RESN privacy" in block:
            role_count += 1
            assert not any(" DATE " in s for s in block)
        else:
            assert any(s.startswith("1 SOUR ") for s in block)
        links = [s.split()[-1] for s in block if s.startswith("1 FAMC ")]
        if "1 NAME Frederik Julius /Olsson/" in block:
            assert len(links) == 2 and "1 ADOP" in block
            assert "1 NAME Frederik Julius /Christensen/" in block and "1 NAME Julius /Christensen/" in block
            assert "2 DATE 14 NOV 1893" in block
            birth, adoption = links
            assert block[block.index("1 FAMC " + birth) + 1] == "2 PEDI birth"
            assert block[block.index("1 FAMC " + adoption) + 1] == "2 PEDI adopted"
            assert block[block.index("2 FAMC " + adoption) + 1] == "3 ADOP HUSB"
            assert not any(s.startswith("1 HUSB ") for s in records[birth])
            def family_name(family, parent):
                ref = next(s.split()[2] for s in records[family] if s.startswith("1 " + parent + " "))
                return next(s for s in records[ref] if s.startswith("1 NAME "))
            assert family_name(birth,"WIFE") == family_name(adoption,"WIFE") == "1 NAME Christiane /Christensen/"
            assert family_name(adoption,"HUSB") == "1 NAME Per /Olsson/"
        else:
            assert len(links) <= 1 and "1 ADOP" not in block
    for line in block:
        if not re.match(r"1 (HUSB|WIFE|CHIL|FAMS|FAMC) ", line):
            continue
        _, relation, other = line.split()
        partner = {"HUSB": ("FAMS",), "WIFE": ("FAMS",), "CHIL": ("FAMC",), "FAMS": ("HUSB", "WIFE"), "FAMC": ("CHIL",)}
        assert any("1 " + rel + " " + id_ in records[other] for rel in partner[relation]), (id_, line)
assert role_count == 3 and lines.count('1 ADOP') == 1
for key in ("marion","christianD","sonjaC"):
    p = people[key]
    assert p["given"]+" "+p["family"] in html
    assert lines.count("1 NAME "+p["given"]+" /"+p["family"]+"/") == 1, key
harry = next(block for block in records.values() if "1 NAME Harry /Jensen/" in block)
assert {"1 RESI","2 PLAC Skolegade 13, 4534 Hørve, Danmark"} <= set(harry)
assert "1 BIRT" not in harry and not any(l.startswith("1 NAME Harry Frode ") for l in harry)
assert not any(l.startswith("2 DATE 8 JUN 1995") or l.startswith("2 DATE 1 MAY 1995") for l in harry)
marryon = next(block for block in records.values() if "1 NAME Marryon /Daurehøj/" in block)
for block in (harry, marryon):
    assert "1 DEAT Y" in block
    assert "1 DEAT" not in block
assert {"1 NAME Marion /Daurehøj/", "1 CONF", "2 DATE 7 APR 1957", "2 DATE 17 MAR 1943"} <= set(marryon)
assert not any("1 NAME Marion /Jensen/" in block for block in records.values())
print(f"GEDCOM: {len(gens)} individuals, {len(families)+2} families, 3 private roles, all pointers and relationships resolved")

notes = [p for d in ("", "People", "Records", "Build") for p in (ROOT / d).glob("*.md")]
targets = set()
for file in notes:
    for dest in re.findall(r"\[[^\]\n]*\]\(([^)\n]+)\)", file.read_text()):
        uri = urlsplit(dest)
        if uri.scheme or not uri.path:
            continue
        loc = (file.parent / unquote(uri.path)).resolve()
        assert loc.exists(), (file.name, dest)
        targets.add(loc)
missing = set((ROOT / "Records").glob("*.jpg")) - targets
assert not missing, sorted(missing)
names = re.findall(r"\*\*([^*]+)\*\*", read("Private_Notes.md"))
for name in names:
    words = name.removeprefix("possibly ").strip().split()
    if words:
        pattern = r"\b" + re.escape(words[0]) + r"\b"
        assert not re.search(pattern, html, re.IGNORECASE) and not re.search(pattern, ged.decode("utf-8"), re.IGNORECASE)
print(f"Notes: {len(notes)} local files, all relative paths found, all record images linked")
