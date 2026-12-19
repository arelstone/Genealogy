from make import *

def marker(k):
    return {'moderate_signal':' *','speculative':' ?'}.get(P.get(k,{}).get('tier'),'')

def pedigree(k='you',pref='',head=''):
    label=full(k)
    if k in P:
        label+=marker(k)+'   '+P[k]['life']
    yield pref+head+label
    parents=('father','mother') if k=='you' else PARENTS.get(k,())
    if head:
        pref+='    ' if head.startswith('└') else '│   '
    for i,a in enumerate(parents):
        yield from pedigree(a,pref,'└── ' if i==len(parents)-1 else '├── ')

def tree():
    f=Path('Family_Tree.md')
    s=f.read_text()
    fence=chr(96)*3
    a,b=s.split(fence+'text\n',1)
    _,c=b.split(fence,1)
    f.write_text(a+fence+'text\n'+'\n'.join(pedigree())+'\n'+fence+c)

def cite(q):
    title,url,*etc=S[q]
    return '['+q+']('+(url or 'Data_Inventory.md')+')'

def audit():
    rows=[]
    tally={'Two records':0,'Review independence':0,'One source':0,'Conflicting readings':0}
    for k in sorted(P,key=lambda k:P[k]['generation']):
        p=P[k]
        rr=p['refs'].split()
        assert len(set(rr))==len(rr),('Repeated reference',k)
        basis=p['check'].split()
        flag=basis.pop() if basis[-1] in ('*','!') else ''
        assert all(q in rr for q in basis),(k,basis)
        assert all(q in S for q in rr)
        state={'*':'Review independence','!':'Conflicting readings'}.get(flag,'One source' if len(basis)==1 else 'Two records')
        tally[state]+=1
        rows.append('| ['+full(k)+']('+path(k)+') | '+str(len(rr))+' | '+' · '.join(map(cite,basis))+' | '+state+' | [Read the evidence](Records/'+p['doc']+'.md) |')
    audit_intro=f"""# Source review

The [audit method](_Toolkit/autoresearch-genealogy/prompts/05-source-citation-audit.md) asks for two independent sources for each person. All **{len(P)} profiles** have a source. Each row points to examples for the identity or life of the person. A pair alone cannot establish every family relationship, every event date or the entire line of descent. Check the notes on the particular link before using it elsewhere.

| Result | People | How to read it |
|---|---:|---|
| Two records | {tally['Two records']} | Two distinct events or independent observations support this person. Some spellings and exact dates still differ. |
| Review independence | {tally['Review independence']} | Two references, with a possible common source or an indirect identification. This includes confirmations that may repeat birth details. |
| Conflicting readings | {tally['Conflicting readings']} | A specific central detail has competing readings. The notes explain the preferred form. |
| One source | {tally['One source']} | Only one source or family of sources can be relied on here. The profile remains provisional. |

The citation count includes context and alternatives. The evidence column avoids counting two pages from one estate, a transcription of the same original, a copied pedigree or a repeated family recollection as independent. Printed studies can have dependencies that are hard to detect. The later Danish and Norwegian generations have stronger firsthand coverage than the earliest published branches.

**Marryon Daurehøj**, remembered as Marion, is represented once in the tree. Her grandchild’s identification on 19 December 2026 links the family account to the [Funen records](Records/Dreslette.md). Sønderby’s 1943 birth entry and Dreslette’s 1957 confirmation name the same parents. Neither establishes her adult surname or death date. The 1980 and 1995 newspaper index hits are leads. The 1993 photographs captioned Madsen do not establish another surname for Harry.

| Person | Citations | Evidence to compare | Assessment | Notes |
|---|---:|---|---|---|
"""
    Path('source_citation_audit.md').write_text(audit_intro+'\n'.join(rows)+'\n\n[Catalogue of citations](Sources.md) · [Discrepancies](cross_reference_audit.md) · [Open questions](Open_Questions.md)\n')
    print('Source review',tally)

def source_catalogue():
    lines=['# Catalogue of citations','','These references are used by the profiles and the GEDCOM. The [family source inventory](Data_Inventory.md) also points to excluded candidates and other research. An extract and its original represent one source. A title links to the custodian whenever possible.','','| Key | Record | Local excerpt | Description |','|---|---|---|---|']
    for q,r in S.items():
        name,url,img,t=(r+[None,None])[:4]
        label=('['+name+']('+url+')') if url else ('['+name+'](Data_Inventory.md)')
        lines.append('| '+q+' | '+label+' | '+('[Image](Records/'+img+')' if img else '')+' | '+(t or '')+' |')
    Path('Sources.md').write_text('\n'.join(lines)+'\n')

tree()
audit()
source_catalogue()
