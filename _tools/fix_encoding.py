import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\anaca\Desktop\WWF\docs\index.html'
raw = open(p, encoding='utf-8-sig').read()
try:
    fixed = raw.encode('cp1252').decode('utf-8')
    ok = 'â€' not in fixed and 'Ã' not in fixed
    print('tentativa cp1252 ok:', ok)
except Exception as e:
    print('falhou cp1252:', e)
    fixed = raw.encode('latin-1').decode('utf-8')
open(p, 'w', encoding='utf-8', newline='\n').write(fixed)
print('gravado; amostra:', fixed[fixed.find('Uso e cobertura'):fixed.find('Uso e cobertura') + 40])
