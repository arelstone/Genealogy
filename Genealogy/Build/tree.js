/* Every position denotes the centre of one person. Generations grow upwards.
   The layout keeps the two ancestral subtrees apart at each shared level. */
function makePedigree(persons, unions, narrow=false) {
  const birth = new Map(), partners = new Map();
  const adults = f => f.slice(0, 2).filter(Boolean);
  for (const f of unions) {
    for (const id of f[2]) birth.set(id, f);
    for (const id of adults(f)) {
      if (!partners.has(id)) partners.set(id, []);
      partners.get(id).push(f);
    }
  }
  const parents = id => birth.has(id) ? adults(birth.get(id)) : [];
  const siblings = id => (birth.get(id)?.[2] || []).filter(k => k !== id);
  const families = id => partners.get(id) || [];
  const children = id => families(id).flatMap(f => f[2]);
  const spouses = id => families(id).flatMap(adults).filter(k => k !== id);
  const neighbours = id => [...parents(id), ...children(id), ...spouses(id)];
  const routes = new Map([['you',['you']]]);
  for (const [id,path] of routes) {
    for (const k of neighbours(id)) if (!routes.has(k)) routes.set(k,[...path,k]);
  }
  const direct = new Set(['you']);
  for (const k of direct) for (const anc of parents(k)) direct.add(anc);
  const canOpen = Array.from(direct).filter(k => parents(k).length);
  // A collateral's family is displayed alongside the closest direct relative.
  const owner = new Map();
  for (const relative of direct) {
    const queue = [...siblings(relative), ...spouses(relative).filter(k => !direct.has(k))];
    for (const id of queue) {
      if (direct.has(id) || owner.has(id)) continue;
      owner.set(id, relative);
      queue.push(...spouses(id),...children(id));
    }
  }
  const step = 238, height = narrow ? 318 : 190, width = 212, card = narrow ? 186 : 112;
  function arrange(open, extra, side='all') {
    const edges = [], bonds = [], expandable = [];
    const make = (id, x=0) => ({id, x, y:-persons[id].generation * height});
    const shift = (nodes, d) => { for (const n of nodes) n.x += d; };
    const limits = (group, choose) => {
      const ext = new Map();
      for (const n of group) ext.set(n.y, choose(n.x, ext.get(n.y) ?? n.x));
      return ext;
    };
    const gap = (a,b) => {
      const r=limits(a,Math.max), l=limits(b,Math.min);
      let dist=step;
      for(const [row,x] of r) if(l.has(row)) dist=Math.max(dist,x-l.get(row)+step);
      return dist;
    };
    function build(id) {
      const group = [make(id)];
      let ps = parents(id);
      if (id === 'you' && side !== 'all') ps = [side];
      if (!ps.length) return group;
      const ab = [id];
      const outward = persons[id].sex === 'M' ? -1 : 1;
      let offset = 0;
      const addNext = k => {
        offset += outward * step;
        group.push(make(k,offset));
      };
      if (extra) {
        for (const partner of spouses(id).filter(k => owner.get(k) === id)) {
          addNext(partner);
          bonds.push([id,partner]);
        }
      }
      if (!open.has(id)) {
        expandable.push(id);
        return group;
      }
      if (extra) {
        for (const sib of siblings(id)) {
          addNext(sib);
          ab.push(sib);
          for (const f of families(sib)) {
            const mate = adults(f).find(k => k !== sib);
            if (mate) { addNext(mate); if (!f[2].length) bonds.push([sib,mate]); }
            if (!f[2].length) continue;
            const pivot = offset - (mate ? outward*step/2 : 0);
            let j = 0;
            for (const child of f[2]) {
              const mate2=spouses(child)[0];
              group.push(make(child,pivot+j*step*outward));
              j++;
              if (mate2) {
                group.push(make(mate2,pivot+j*step*outward)); j++;
                bonds.push([child,mate2]);
              }
            }
            edges.push({adults:adults(f),children:f[2]});
          }
        }
      }
      const dx = ab.length > 1 ? group.find(k => k.id===ab[ab.length-1]).x/2 : 0;
      const left = build(ps[0]);
      const right = ps.length > 1 ? build(ps[1]) : [];
      const separation = right.length ? gap(left,right) : 0;
      shift(left,dx-separation/2);
      shift(right,dx+separation/2);
      // A niece may sit beside the child of this household. Keep both lanes clear.
      for (const branch of [left,right]) {
        if (!branch.length) continue;
        const direction = branch===left ? -1 : 1;
        const outer = limits(group,direction===-1?Math.min:Math.max);
        let move = 0;
        for (const n of branch) if (outer.has(n.y)) {
          move = Math.max(move,step-direction*(n.x-outer.get(n.y)));
        }
        if (move>0) shift(branch,direction*move);
      }
      edges.push({adults:ps,children:ab});
      return group.concat(left,right);
    }
    const nodes=build('you'), positions=new Map(nodes.map(n=>[n.id,n]));
    const minX=Math.min(...nodes.map(n=>n.x))-width/2;
    const minY=Math.min(...nodes.map(n=>n.y))-card/2-21;
    const maxX=Math.max(...nodes.map(n=>n.x))+width/2;
    const maxY=Math.max(...nodes.map(n=>n.y))+card/2;
    return {nodes,positions,edges,bonds,expandable,minX,minY,maxX,maxY};
  }
  return {arrange,parents,children,siblings,spouses,families,routes,owner,direct,canOpen,width,card,step,height};
}
