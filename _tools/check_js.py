"""Verifica a sintaxe dos <script> inline das páginas do site com QuickJS."""
import io, sys, re, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import quickjs

for p in sorted(glob.glob(r'C:\Users\anaca\Desktop\WWF\docs\*.html')):
    html = open(p, encoding='utf-8').read()
    blocks = re.findall(r'<script(?![^>]*src=)[^>]*>(.*?)</script>', html, re.S)
    ok = True
    for i, b in enumerate(blocks):
        if not b.strip():
            continue
        ctx = quickjs.Context()
        try:
            ctx.eval('(function(){\n' + b + '\n})')
        except Exception as e:
            ok = False
            print(f'{p.split(chr(92))[-1]} bloco {i+1}: ERRO -> {type(e).__name__}: {str(e)[:200]}')
    if ok:
        print(f'{p.split(chr(92))[-1]}: OK ({len(blocks)} blocos)')
