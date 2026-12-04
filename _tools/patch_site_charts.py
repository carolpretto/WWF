"""Garante que todo new Chart(...) receba um canvas (cria dentro do div, se preciso)."""
import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

HELPER = """
function cv(id){
  const el = document.getElementById(id);
  if (!el) return null;
  if (el.tagName === 'CANVAS') return el;
  let c = el.querySelector('canvas');
  if (!c) { c = document.createElement('canvas'); el.appendChild(c); }
  return c;
}
"""

for p in [r'C:\Users\anaca\Desktop\WWF\docs\analise-geral.html',
          r'C:\Users\anaca\Desktop\WWF\docs\car.html']:
    t = open(p, encoding='utf-8').read()
    # 1) injeta helper depois da definição de $ (se ainda não existe)
    if 'function cv(id)' not in t:
        anchor = "const $ = (id) => document.getElementById(id);"
        if anchor in t:
            t = t.replace(anchor, anchor + "\n" + HELPER, 1)
        else:
            anchor2 = "const $ = id => document.getElementById(id);"
            t = t.replace(anchor2, anchor2 + "\n" + HELPER, 1)
    # 2) new Chart($('x') -> new Chart(cv('x')
    t = re.sub(r"new Chart\(\$\('([^']+)'\)", r"new Chart(cv('\1')", t)
    t = re.sub(r"new Chart\(gid\('([^']+)'\)", r"new Chart(cv('\1')", t)
    t = re.sub(r"new Chart\(document\.getElementById\('([^']+)'\)", r"new Chart(cv('\1')", t)
    # 3) car.html: compEl/convEl
    t = t.replace("const compEl = $('c-extra-comp');", "const compEl = cv('c-extra-comp');")
    t = t.replace("const convEl = $('c-extra-conv');", "const convEl = cv('c-extra-conv');")
    open(p, 'w', encoding='utf-8', newline='\n').write(t)
    print(p.split('\\')[-1], 'patch ok | cv refs:', t.count('cv('))
