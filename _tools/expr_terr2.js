(() => {
  const o = {};
  o.terr = document.getElementById('terr-nivel').value + ' / ' + document.getElementById('terr-nome').value;
  o.agg = (typeof AGG !== 'undefined' && AGG) ? Object.keys(AGG.biomas || {}) : 'AGG nulo';
  o.agu = (typeof AGG_UF !== 'undefined' && AGG_UF) ? Object.keys(AGG_UF.ufs || {}) : 'AGG_UF nulo';
  const box = document.getElementById('terr-vigor');
  o.box = box ? box.innerHTML.slice(0, 120) : 'sem div';
  return JSON.stringify(o);
})()
