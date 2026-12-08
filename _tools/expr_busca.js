(async () => {
  const ix = await loadIndex();
  const q = 'MT-5101258-EEC9DDA812264463BF9D18FDC1C0056D';
  const chave = Object.keys(ix.mapa).find(k => k === q) || Object.keys(ix.mapa).find(k => k.startsWith(q));
  const out = {chave: chave || null};
  if (chave){
    const shard = ix.mapa[chave];
    try {
      const data = await fetch(`data/cars/${shard}.json`).then(r=>{ if(!r.ok) throw new Error(r.status); return r.json(); });
      out.cars = data.cars.length;
      const car = data.cars.find(c => c.cod === chave);
      out.found = !!car;
      out.anos = data.anos.length;
      const ex = await fetch(`data/cars/extras/${shard}.json`).then(r=>r.json()).catch(()=>null);
      out.extras = ex ? Object.keys(ex).length : 0;
    } catch(e){ out.err = String(e); }
  }
  return JSON.stringify(out);
})()
