(() => {
  const o = {};
  const c = document.querySelector('#c-vigor canvas');
  o.vigorYears = c ? [Chart.getChart(c).data.labels[0], Chart.getChart(c).data.labels.at(-1)] : null;
  const s = document.getElementById('car-vig-ano');
  o.mapYears = s ? [s.options[0].value, s.options[s.options.length-1].value, s.options.length] : null;
  o.pers = (document.getElementById('pers-car')||{}).textContent;
  o.foot = (document.querySelector('#c-vigor')?.closest('.card')||{}).textContent?.slice(-120);
  return JSON.stringify(o);
})()
