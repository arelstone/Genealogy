import json
from pathlib import Path
from datetime import datetime
import re
from html import escape as h
work=Path(__file__).parent
d=json.loads((work/'genealogy.json').read_text())
P,F,S=d['people'],d['families'],d['sources']
PARENTS={child:tuple(x for x in (a,b) if x) for a,b,children,*etc in F for child in children}
def full(k):
    if k in ['you','father','mother']: return k.capitalize()
    return (P[k]['given']+' '+P[k]['family']).strip()
def fmt(s):
    if not s: return ''
    if re.fullmatch(r'\d{4}-\d\d-\d\d',s): return datetime.strptime(s,'%Y-%m-%d').strftime('%-d %B %Y')
    if s.startswith('BEF '): return 'Before '+datetime.strptime(s[4:],'%d %b %Y').strftime('%-d %B %Y')
    if s.startswith('ABT '): return 'About '+s[4:]
    if s.startswith('BET '): return 'Around '+s[4:].replace(' AND ','–')
    return s
def path(k): return 'People/'+k+'.md'
def kin(k):
    if k not in P:return k.capitalize()
    return '['+full(k)+']('+k+'.md)'
def refline(q):
    title,url,*etc=S[q]
    img,caption=(etc+[None,None])[:2]
    first='['+title+']('+url+')' if url else '['+title+'](../Data_Inventory.md)'
    return '- '+first+(' · [Read the excerpt](../Records/'+img+')' if img else '')+(' — '+caption if caption else '')
def relation(k):
    p=P[k]
    if k=='perO':return 'Adoptive father of Yvonne’s grandfather Frederik'
    if p.get('relative'):return p['relative']
    who=['grandfather','grandmother'][p['sex']=='F']
    n=p['generation']-2
    prefix='great-'*n if n<3 else str(n)+'× great-'
    return ['Paternal','Maternal'][p['side'] in ('h','m')]+' '+prefix+who
def country(place):
    return place if place.endswith((', Danmark',', Norge',', Tyskland',', Sverige')) else place+', Danmark'
def withplace(date,place):
    return fmt(date)+(' · '+place if place else '')
def baptism(k,p):
    return withplace(p['bapt'],p.get('baptplace'))+(' at home' if p.get('homebapt') or k in ('birthe','georgine','michael') else '')
def people():
    for k,p in P.items():
        name=full(k)
        fld=[('type','person'),('name',json.dumps(name,ensure_ascii=False))]
        if p.get('born'):fld.append(('born',p['born']))
        if re.fullmatch(r'\d{4}-\d\d-\d\d',p.get('death','')):fld.append(('died',p['death']))
        fld+=[('life_status','deceased'),('family',json.dumps(p['family'] or 'Unknown',ensure_ascii=False)),('evidence_tier',p.get('tier','strong_signal')),('profile_status',p.get('profile','partial')),('created','2026-12-18'),('updated','2026-12-19'),('tags','[genealogy, person]')]
        keys=p['refs'].split()
        lines=['---']+[a+': '+b for a,b in fld]+['sources:']+['  - '+json.dumps(S[q][0],ensure_ascii=False) for q in keys]+['---','','# '+name,'','*'+relation(k)+'*','','[Family tree](../Family_Tree.md) · [Research notes](../Records/'+p['doc']+'.md)','','## Life and family','','| Detail | Reading |','|---|---|']
        def row(label,what):
            if what:lines.append('| '+label+' | '+what+' |')
        if 'born' in p:row('Born',withplace(p['born'],p.get('birthplace')))
        if 'bapt' in p:row('Baptised',baptism(k,p))
        if p.get('aliases'):row('Other recorded names',', '.join(a+' '+b for a,b,*_ in p['aliases']))
        if p.get('confirmation'):row('Confirmed',withplace(p['confirmation'],p.get('confplace')))
        row('Occupation',p.get('work'))
        if p.get('residence'):
            row('Residence, family recollection',p['residence'])
        if 'death' in p:row('Died',fmt(p['death'])+(' · '+p['deathplace'] if 'deathplace' in p else '')+(' (family)' if k=='niels' else ''))
        if p.get('deathNote'):row('Death, uncertain date',p['deathNote'])
        if k=='yvonne':row('Died','Mid-2000s (family estimate)')
        if 'memorial' in p:row('Burial, family recollection',p['memorial'])
        if 'burial' in p:row('Urn interred',p['burial'])
        if 'cremation' in p:row('Cremated',withplace(p['cremation'],p.get('cremationplace')))
        if 'interment' in p:row('Buried',withplace(p['interment'],p.get('intermentplace')))
        if k=='frederik':
            row('Birth mother',kin('christianeO'))
            row('Adoptive father',kin('perO'))
            row('Adoption authorised','14 November 1893 · Copenhagen')
        elif k in PARENTS:row('Parents',' and '.join(kin(parent) for parent in PARENTS[k]))
        for a,b,children,date,place,q in F:
            if k not in [a,b]:continue
            co=a if b==k else b
            other=kin(co) if co else None
            if date:row('Marriage',other+' · '+withplace(date,place))
            elif other:row('Spouse' if a=='perO' else 'Other parent',other)
            row('Adopted son' if k=='perO' else 'Children covered here',', '.join(kin(c) if c in P else 'Researcher’s '+c for c in children))
        lines+=['','## Biography','',p['story'],'','## Reading the evidence','',p['note'],'','## Sources','']+[refline(q) for q in keys]
        Path(path(k)).write_text('\n'.join(lines)+'\n')
    Path('People.md').write_text('# People in the tree\n\nLiving relatives are shown by role in the [family tree](Family_Tree.md). Each profile lists the documents used and any gaps.\n\n'+'\n'.join('- ['+full(k)+']('+path(k)+') · '+relation(k) for k in sorted(P,key=lambda k:((P[k]['family'] or P[k]['given']).casefold(),P[k]['given'].casefold())))+'\n')
def gd(s):
    if re.fullmatch(r'\d{4}-\d\d-\d\d',s):return datetime.strptime(s,'%Y-%m-%d').strftime('%-d %b %Y').upper()
    return s
def gedcom(P, F, S, target=Path('Family_Tree.ged')):
    u=['you','father','mother']+list(P)
    I={k:'@I%d@'%(i+1) for i,k in enumerate(u)}
    IDs={k:'@S%d@'%(i+1) for i,k in enumerate(S)}
    fams=[['father','mother',['you'],None,None,None]]+F
    # Keep birth and adoption links distinct, even in readers that use the first family by default.
    idx=next(i for i,rec in enumerate(fams) if rec[0]=='perO')
    adopted=fams[idx]
    assert adopted[1:3]==['christianeO',['frederik']]
    fams[idx]=[None,'christianeO',['frederik'],None,None,'FO73m']
    fams.append(adopted)
    birth_id='@F%d@'%(idx+1)
    adopted_id='@F%d@'%len(fams)
    z=['0 HEAD','1 SOUR PrivateFamilyTree','2 NAME Privat slægtshistorie','1 SUBM @SUB1@','1 GEDC','2 VERS 5.5.1','2 FORM LINEAGE-LINKED','1 CHAR UTF-8','1 LANG Danish','0 @SUB1@ SUBM','1 NAME Privat slægtsforskning']
    def write(l,tag,txt):
        s=str(l)+' '+tag+' '
        while len((s+txt).encode('utf-8'))>236:
            n=min(len(txt)-1,220)
            while len((s+txt[:n]).encode('utf-8'))>236 or txt[n-1].isspace() or txt[n].isspace():n-=1
            z.append(s+txt[:n])
            txt=txt[n:]
            s=str(l+1)+' CONC '
        z.append(s+txt)
    def cite(n,q):
        z.append(str(n)+' SOUR '+IDs[q])
    for k in u:
        z.append('0 '+I[k]+' INDI')
        p=P.get(k,{})
        if k in P:
            z.append('1 NAME '+p['given']+(' /'+p['family']+'/' if p['family'] else ''))
            z.append('2 GIVN '+p['given'])
            if p['family']:z.append('2 SURN '+p['family'])
            if k=='frederik':
                cite(2,'FO93a')
                z.extend(['1 NAME Frederik Julius /Christensen/','2 TYPE aka'])
                cite(2,'FO91i')
                z.extend(['1 NAME Julius /Christensen/','2 TYPE birth'])
                cite(2,'FO73m')
            elif p.get('aliases'):cite(2,p['refs'].split()[0])
            for given,family,kind,q in p.get('aliases',[]):
                z.extend(['1 NAME '+given+' /'+family+'/','2 TYPE '+kind])
                cite(2,q)
            z.append('1 SEX '+p['sex'])
            if 'born' in p:
                z.extend(['1 BIRT','2 DATE '+gd(p['born'])])
                if p.get('birthplace'):z.append('2 PLAC '+country(p['birthplace']))
                for q in (p.get('brefs') or p.get('bref') or p['refs'].split()[0]).split():
                    cite(2,q)
                if k=='frederik':z.append('2 FAMC '+birth_id)
            if 'bapt' in p:
                z.extend(['1 BAPM','2 DATE '+gd(p['bapt'])])
                if p.get('baptplace'):z.append('2 PLAC '+country(p['baptplace']))
                if p.get('homebapt') or k in ('birthe','georgine','michael'):z.append('2 NOTE Hjemmedøbt.')
                cite(2,p.get('bapref') or p['refs'].split()[0])
            if k=='frederik':
                z.extend(['1 ADOP','2 DATE 14 NOV 1893','2 PLAC København, Danmark'])
                write(2,'NOTE','Adoptionsbevillingen blev givet til stedfaderen efter moderens død.')
                cite(2,'FO93a')
                z.extend(['2 FAMC '+adopted_id,'3 ADOP HUSB'])
            if p.get('confirmation'):
                z+=['1 CONF','2 DATE '+gd(p['confirmation'])]
                if p.get('confplace'):z.append('2 PLAC '+country(p['confplace']))
                cite(2,p['confref'])
            if p.get('work'):write(1,'OCCU',p['work'])
            if p.get('residence'):
                z+=['1 RESI','2 PLAC '+country(p['residence'])]
                write(2,'NOTE','Adressen er bekræftet af familien. De præcise bopælsdatoer er ukendte.')
                cite(2,p['resref'])
            dref=p.get('dref') or {'niels':'F1','senius':'R15','margrethe':'R15','caroline':'O20','christian':'D50','georg':'V64','ellen':'V66','yvonne':'F1'}.get(k)
            if 'death' in p:
                z.extend(['1 DEAT','2 DATE '+gd(p['death'])])
                if p.get('deathplace'):z.append('2 PLAC '+country(p['deathplace']))
                if dref:cite(2,dref)
            else:
                z.append('1 DEAT Y')
                if p.get('deathNote'):
                    write(2,'NOTE',p['deathNote'])
                    for ref in p['deathSources'].split():
                        cite(2,ref)
                elif k=='yvonne':write(2,'NOTE','Død i midten af 2000’erne ifølge familien.');cite(2,'F1')
                else:write(2,'NOTE','Personen regnes for afdød ud fra kildernes alder. Datoen er ukendt.')
            if p.get('cremation'):
                z+=['1 CREM','2 DATE '+gd(p['cremation'])]
                if p.get('cremationplace'):z.append('2 PLAC '+country(p['cremationplace']))
                cite(2,p['cref'])
            if p.get('interment'):
                z+=['1 BURI','2 DATE '+gd(p['interment'])]
                if p.get('intermentplace'):z.append('2 PLAC '+country(p['intermentplace']))
                cite(2,p['iref'])
            if p.get('burial'):
                z+=['1 BURI','2 PLAC '+p['burial']+', Danmark','2 NOTE Urnen blev nedsat her.']
                cite(2,dref)
            if p.get('memorial'):write(1,'NOTE','Familien husker gravstedet på '+p['memorial']+'.')
            if p.get('tier') in ('moderate_signal','speculative'):
                warning='Foreløbig oplysning. Se kildekritiske bemærkninger.' if p['tier']=='speculative' else 'Der er forbehold. Læs kildekritiske bemærkninger, før linjen føres videre.'
                write(1,'NOTE',warning)
            for txt in [p['story'],p['note']]:write(1,'NOTE',txt)
            for q in p['refs'].split():cite(1,q)
        else:
            z.extend(['1 RESN privacy','1 NAME '+{'you':'Dig','father':'Far','mother':'Mor'}[k],'1 NOTE Kun familierollen vises af hensyn til privatlivet.'])
        for i,(a,b,cs,*_) in enumerate(fams):
            if k in (a,b):z.append('1 FAMS @F%d@'%(i+1))
            if k in cs:
                z.append('1 FAMC @F%d@'%(i+1))
                if k=='frederik':z.append('2 PEDI '+('adopted' if a=='perO' else 'birth'))
    for i,(a,b,cs,date,place,q) in enumerate(fams):
        z.append('0 @F%d@ FAM'%(i+1))
        if a:z.append('1 HUSB '+I[a])
        if b:z.append('1 WIFE '+I[b])
        for c in cs:z.append('1 CHIL '+I[c])
        if date:
            z+=['1 MARR','2 DATE '+gd(date)]
            if place:z.append('2 PLAC '+country(place))
            if q:cite(2,q)
            if q in ('PT74','AR2','WB','WTS','HG3'):write(2,'NOTE','Oplysningerne om vielsen stammer fra en trykt kilde.')
        if q:cite(1,q)
        if cs==['father']:cite(1,'F1')
        if a=='harry':cite(1,'F3')
        if a=='jensB':cite(1,'WA65');cite(1,'RB2');write(1,'NOTE','Kilderne er uenige om moderens efternavn. Se Eline.')
        if a=='palle':cite(1,'SST')
        if a=='davidM':write(1,'NOTE','Trykt slægtshistorie. Forbindelsen på moderens side er usikker.')
        used={q}
        for c in cs:
            if c in P:
                person=P[c]
                basis=person.get('linkref') or person.get('bref') or person['refs'].split()[0]
                if basis not in used: cite(1,basis)
                used.add(basis)
        if a=='perO':write(1,'NOTE','Per var adoptivfar. Han adopterede alene Frederik efter sin hustrus død. Hun var Frederiks biologiske mor. Vielsesdatoen er ukendt.')
        elif not (a and b):write(1,'NOTE','Kun den ene forælder er identificeret med tilstrækkelig sikkerhed.')
        elif not date:write(1,'NOTE','Gruppen viser, hvem barnets forældre var. En vielse er ikke dokumenteret.')
    for q,r in S.items():
        z.append('0 '+IDs[q]+' SOUR')
        write(1,'TITL',r[0])
        if r[1]:write(1,'NOTE',r[1])
        if len(r)>3 and r[3]:write(1,'NOTE',r[3])
    z.append('0 TRLR')
    assert all(len(line.encode())<=253 for line in z)
    target.write_bytes(('\r\n'.join(z)+'\r\n').encode('utf-8'))
    print('Exported',len(P),'named people, 3 private roles,',len(fams),'family groups,',len(S),'sources')

if __name__ == '__main__':
    from dansk import localise
    people()
    gedcom(*localise(P,F,S))
