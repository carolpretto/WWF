import sys, zipfile, re, os, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

path = sys.argv[1]
with zipfile.ZipFile(path) as z:
    xml = z.read('word/document.xml').decode('utf-8')

# paragraphs
xml = xml.replace('</w:p>', '\n')
# tabs and breaks
xml = re.sub(r'<w:tab[^>]*/>', '\t', xml)
xml = re.sub(r'<w:br[^>]*/>', '\n', xml)
# keep text runs
out = re.sub(r'<[^>]+>', '', xml)
out = out.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&#39;', "'")
lines = [l.rstrip() for l in out.split('\n')]
print('\n'.join(lines))
