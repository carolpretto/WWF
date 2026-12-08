import sys, io, zipfile, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
path = sys.argv[1]
z = zipfile.ZipFile(path)
names = z.namelist()
print("ENTRIES:", len(names))
import xml.etree.ElementTree as ET

# shared strings
ss = []
if 'xl/sharedStrings.xml' in names:
    root = ET.fromstring(z.read('xl/sharedStrings.xml'))
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    for si in root.iter(ns + 'si'):
        ss.append(''.join(t.text or '' for t in si.iter(ns + 't')))

wb = ET.fromstring(z.read('xl/workbook.xml'))
nsr = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
sheets = [ (s.get('name'), wb.find(ns+'sheets')) for s in wb.iter(ns+'sheet') ]
relmap = {}
rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
for r in rels:
    relmap[r.get('Id')] = r.get('Target')

for s in wb.iter(ns + 'sheet'):
    print('=== SHEET:', s.get('name'))
    target = relmap[s.get(nsr + 'id')]
    if not target.startswith('xl/'):
        target = 'xl/' + target
    try:
        data = z.read(target)
    except KeyError:
        continue
    root = ET.fromstring(data)
    for i, row in enumerate(root.iter(ns + 'row')):
        cells = []
        for c in row.iter(ns + 'c'):
            v = c.find(ns + 'v')
            txt = v.text if v is not None else ''
            if c.get('t') == 's' and txt != '':
                txt = ss[int(txt)]
            cells.append(str(txt))
        if any(cells):
            print('\t'.join(cells))
        if i > 120:
            print('...(truncated)')
            break
