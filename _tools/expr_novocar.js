(() => {
  const o = {};
  const g = id => document.getElementById(id) || {};
  o.cod = (g('cod').textContent || '').slice(0, 50);
  o.kpis = [...document.querySelectorAll('#car-kpis .kpi .num')].map(e=>e.textContent);
  o.plots = [...document.querySelectorAll('.plot')].map(p => p.querySelector('canvas') ? 'ok' : 'vazio:'+p.id);
  o.pers = g('pers-car').textContent;
  o.msg = g('msg').textContent;
  const s = g('car-vig-ano');
  o.mapYears = (s.options && s.options.length) ? [s.options[0].value, s.options[s.options.length-1].value] : null;
  o.painel = (g('painel').style || {}).display;
  return JSON.stringify(o);
})()
