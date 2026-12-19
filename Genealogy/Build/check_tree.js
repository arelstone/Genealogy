/* node Build/check_tree.js — no third-party packages, network or browser required. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {join}=require('node:path');
const vm=require('node:vm');
const source=file=>fs.readFileSync(join(__dirname,file),'utf8');
const makePedigree=vm.runInThisContext(source('tree.js')+'\nmakePedigree;');
const {people,families}=JSON.parse(source('genealogy.json'));
Object.assign(people,{you:{generation:0},father:{generation:1,sex:'M'},mother:{generation:1,sex:'F'}});
families.unshift(['father','mother',['you'],null,null,null]);
const ids=Object.keys(people), expected=new Set(ids);
const keys=new Set(['you','father','mother','niels','yvonne','harry','marion']);
const near=new Set(['you','father','mother']);
for(const narrow of [false,true]){
  const T=makePedigree(people,families,narrow);
  let samples=0;
  function verify(open,extra=false,side='all'){
    const g=T.arrange(open,extra,side);
    const visible=new Set(g.nodes.map(n=>n.id));
    const links=new Set();
    assert.equal(g.positions.size,g.nodes.length);
    assert.deepEqual(visible,new Set(g.positions.keys()));
    for(const n of g.nodes){
      assert.ok(expected.has(n.id));
      assert.equal(n.y,(-people[n.id].generation)*T.height);
      assert.ok(n.x>=g.minX+T.width/2 && n.x<=g.maxX-T.width/2);
      for(const m of g.nodes)if(m!==n){
        assert.ok(Math.abs(n.y-m.y)>=T.card||Math.abs(n.x-m.x)>=T.width,n.id+' overlaps '+m.id);
      }
    }
    for(const f of g.edges){
      for(const a of f.adults)for(const child of f.children){
        assert.ok(visible.has(a)&&visible.has(child));
        assert.ok(T.parents(child).includes(a),a+' is not a parent of '+child);
        links.add(a+' '+child);
      }
    }
    for(const [x,y] of g.bonds){
      assert.ok(T.spouses(x).includes(y)&&visible.has(x)&&visible.has(y));
      links.add('union '+[x,y].sort().join(' '));
    }
    for(const k of visible){
      for(const a of T.parents(k))if(visible.has(a))assert.ok(links.has(a+' '+k));
      for(const f of T.families(k))if(!f[2].length&&visible.has(f[0])&&visible.has(f[1])){
        assert.ok(links.has('union '+f.slice(0,2).sort().join(' ')));
      }
    }
    samples++;
    return visible;
  }
  assert.deepEqual(verify(near),keys);
  assert.deepEqual(verify(near,false,'mother'),new Set(['you','mother','harry','marion']));
  assert.deepEqual(verify(near,false,'father'),new Set(['you','father','niels','yvonne']));
  assert.deepEqual(verify(new Set(['you','father','mother','marion'])),new Set([...keys,'sonjaC','christianD']));
  assert.deepEqual(verify(new Set()),new Set(['you']));
  assert.deepEqual(verify(new Set(T.canOpen),true),expected);
  assert.deepEqual(verify(new Set(T.canOpen)),T.direct);
  assert.deepEqual(new Set(T.routes.keys()),expected);
  assert.deepEqual(new Set(T.owner.keys()),new Set(ids.filter(k=>people[k].relative)));
  assert.deepEqual(T.parents('harry'),[]);
  assert.deepEqual(T.parents('frederik'),['perO','christianeO']);
  assert.ok(people.perO.adoptive);
  assert.deepEqual(T.routes.get('sonjaC'),['you','mother','marion','sonjaC']);
  for(const id of ids){
    const owner=T.owner.get(id)||id,path=T.routes.get(owner);
    const open=new Set(path.slice(0,-1));
    if(owner!==id)open.add(owner);
    assert.ok(verify(open,id!==owner).has(id),'could not reveal '+id);
    assert.ok(verify(open,id!==owner,path[1]||'all').has(id),'side '+id);
  }
  let seed=501;
  function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
  for(let i=0;i<320;i++){
    const expanded=new Set(T.canOpen.filter(k=>k==='you'||random()<.86));
    verify(expanded,random()<.8,['all','mother','father'][i%3]);
  }
  console.log(narrow?'Mobile':'Desktop',samples,'layouts verified, all',ids.length,'profiles reachable');
}
