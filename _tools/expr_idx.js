(async () => {
  const r = await fetch('data/cars/index.json', {cache:'reload'});
  const j = await r.json();
  return JSON.stringify({n: Object.keys(j.mapa).length,
    has: !!j.mapa['MT-5101258-EEC9DDA812264463BF9D18FDC1C0056D'],
    shard: j.mapa['MT-5101258-EEC9DDA812264463BF9D18FDC1C0056D']});
})()
