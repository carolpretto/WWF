(() => {
  const o = {};
  const years = [...document.querySelectorAll('#c-vigor-bar canvas')].length;
  o.canvases = document.querySelectorAll('.plot canvas').length;
  o.vigBarLabel = (() => { const c = document.querySelector('#c-vigor-bar canvas'); if(!c) return null;
    const ch = Chart.getChart(c); return ch ? ch.data.labels : null; })();
  o.vigLine = (() => { const c = document.querySelector('#c-vigor-line canvas'); if(!c) return null;
    const ch = Chart.getChart(c); return ch ? ch.data.labels : null; })();
  o.vpPairFirst = (() => { const s = document.getElementById('vp-pair'); return s ? [...s.options].slice(0,2).map(x=>x.value) : null; })();
  o.pers = (document.getElementById('pers-med')||{}).textContent;
  o.mapYears = (() => { const r = document.getElementById('map-vig-ano'); return r ? {min:r.min,max:r.max,label:(document.getElementById('map-vig-label')||{}).textContent} : null; })();
  o.terrVigorYears = (() => { const c = document.querySelector('#terr-vigor canvas'); if(!c) return null;
    const ch = Chart.getChart(c); return ch ? [ch.data.labels[0], ch.data.labels.at(-1)] : null; })();
  return JSON.stringify(o);
})()
