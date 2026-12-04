(() => {
  const c = document.querySelector('#terr-vigor canvas');
  const ch = c && Chart.getChart(c);
  if (!ch) return 'sem chart';
  const x = ch.scales.x, y = ch.scales.y;
  return JSON.stringify({
    type: x.type, labels: ch.data.labels.slice(0, 5), nlab: ch.data.labels.length,
    d0: ch.data.datasets[0].data.slice(0, 5), d0len: ch.data.datasets[0].data.length,
    xmin: x.min, xmax: x.max, left: x.left, right: x.right,
    chartW: ch.width, chartH: ch.height, ds0w: ch.getDatasetMeta(0).data.map(r => Math.round(r.width))
  });
})()
