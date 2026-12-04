(function(){
  try {
    var p = document.getElementById('painel');
    var q = document.getElementById('q');
    var msg = document.getElementById('msg');
    var canv = [];
    document.querySelectorAll('canvas').forEach(function(c){ canv.push(c.id + ':' + c.width + 'x' + c.height); });
    return JSON.stringify({
      painel: p ? getComputedStyle(p).display : 'sem painel',
      q: q ? q.value : null,
      msg: msg ? msg.textContent : null,
      canvases: canv.slice(0, 8),
      hasChart: typeof Chart !== 'undefined',
      hasPlotly: typeof Plotly !== 'undefined'
    });
  } catch(e) { return 'ERRO ' + e; }
})()
