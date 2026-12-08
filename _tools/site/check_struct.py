import io, sys, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
for p in sorted(glob.glob(r'C:\Users\anaca\Desktop\WWF\docs\*.html')):
    t = open(p, encoding='utf-8').read()
    sec_o, sec_c = t.count('<section'), t.count('</section>')
    div_o, div_c = t.count('<div'), t.count('</div>')
    ok = abs(sec_o - sec_c) <= 1 and abs(div_o - div_c) <= 2
    print(f'{p.split(chr(92))[-1]}: section {sec_o}/{sec_c} · div {div_o}/{div_c} · {"OK" if ok else "VERIFICAR"}')
