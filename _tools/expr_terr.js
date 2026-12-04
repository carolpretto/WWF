(() => {
  const out = {};
  out.terrCharts = ['terr-comp','terr-evo','terr-vigor'].map(id => {
    const el = document.getElementById(id);
    const c = el && el.querySelector('canvas');
    return id + ':' + (c ? (c.width + 'x' + c.height) : 'sem canvas');
  });
  out.nota = (document.getElementById('terr-vigor-nota')||{}).textContent;
  const sel = document.getElementById('terr-nivel');
  return JSON.stringify(out);
})()
