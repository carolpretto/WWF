import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

REPL = [
    ('#c75b46', '#fa6970'),   # baixo — MapBiomas
    ('#e6c357', '#f7b47e'),   # médio — MapBiomas
    ('#b99a2e', '#e29a52'),   # traço médio
    ('#39835b', '#44b160'),   # alto — MapBiomas
]
for p in [r'C:\Users\anaca\Desktop\WWF\docs\analise-geral.html',
          r'C:\Users\anaca\Desktop\WWF\docs\car.html']:
    t = open(p, encoding='utf-8').read()
    n = 0
    for a, b in REPL:
        n += t.count(a)
        t = t.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='\n').write(t)
    print(p.split('\\')[-1], '->', n, 'substituições')
