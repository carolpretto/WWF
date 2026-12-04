import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\anaca\Desktop\WWF\docs\index.html'
t = open(p, encoding='utf-8').read()
t = t.replace('<div class="kpis" id="home-kpis"></div>',
              '<div class="kpis compact" id="home-kpis"></div>')
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('index kpis compact ok' if 'kpis compact' in t else 'nao encontrado')
