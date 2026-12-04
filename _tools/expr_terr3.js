(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const nv = document.getElementById('terr-nivel'), nm = document.getElementById('terr-nome');
  const out = [];
  for (const [n, v] of [['uf','MT'], ['mun','Cáceres'], ['bio','Pantanal']]) {
    nv.value = n; nv.dispatchEvent(new Event('change'));
    nm.value = v; nm.dispatchEvent(new Event('input'));
    await sleep(700);
    const box = document.getElementById('terr-vigor');
    out.push(n + '/' + v + ' -> ' + (box.querySelector('canvas') ? 'canvas ok' : 'vazio') + ' | ' + box.textContent.slice(0, 60));
  }
  return JSON.stringify(out);
})()
