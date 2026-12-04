(async function(){
  const $ = id => document.getElementById(id);
  const antes = $('cod').textContent;
  $('q').value = 'MT-5101704-5B7512AEF1DD47EAAA2F5CA11DF7A2C1';
  $('buscar').click();
  await new Promise(function(r){ setTimeout(r, 7000); });
  const depois = $('cod').textContent;
  const cv = $('car-uso-mapa');
  const ctx = cv.getContext('2d');
  const d = ctx.getImageData(0, 0, cv.width, cv.height).data;
  let naoFundo = 0;
  for (let i = 0; i < d.length; i += 4) {
    if (d[i] !== 249 || d[i+1] !== 249 || d[i+2] !== 249) naoFundo++;
  }
  return JSON.stringify({
    antes: antes,
    depois: depois,
    painel: getComputedStyle($('painel')).display,
    kpiPasto2020: $('car-kpis') ? $('car-kpis').textContent.slice(0, 60) : null,
    pixelsMapa: naoFundo,
    sankeyVazio: $('tr-sankey-car') ? $('tr-sankey-car').innerText.length : null
  });
})()
