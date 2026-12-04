(() => {
  const box = document.getElementById('terr-vigor');
  const cs = [...box.querySelectorAll('canvas')];
  return JSON.stringify(cs.map(c => {
    const b = c.getBoundingClientRect(); const ch = Chart.getChart(c);
    return { attr: c.width + 'x' + c.height, css: c.style.width + '/' + c.style.height,
      rect: Math.round(b.width) + 'x' + Math.round(b.height), x: Math.round(b.x),
      chartW: ch ? ch.width : null, dsW: ch ? ch.getDatasetMeta(0).data.slice(0,3).map(r => Math.round(r.width)) : null,
      xs: ch ? ch.scales.x.getPixelForValue(0) + '..' + ch.scales.x.getPixelForValue(25) : null };
  }));
})()
