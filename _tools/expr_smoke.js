(() => ({ title: document.title, canvases: document.querySelectorAll('canvas').length,
  plots: [...document.querySelectorAll('.plot')].map(p => (p.querySelector('canvas') ? 'ok' : 'vazio:' + p.id)) }))()
