import zipfile
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q=lambda t:f'{{{W}}}{t}'
_z=zipfile.ZipFile(r'C:/Users/GPC/OneDrive/Desktop/FYP2/FYP1_final/5 chapters+SDD+SRS+STD.docx')
_els=list(etree.fromstring(_z.read('word/document.xml')).find(q('body')))
def _pt(p):
    s=''
    for e in p.iter():
        if e.tag==q('t'): s+=e.text or ''
        elif e.tag==q('tab'): s+='\t'
    return s
def para(n): return _pt(_els[n-1]).strip()
def table(n):
    rows=[]
    for tr in _els[n-1].iter(q('tr')):
        rows.append([[ _pt(p).strip() for p in tc.iter(q('p'))] for tc in tr.findall(q('tc'))])
    return rows
def media(name): return _z.read('word/media/'+name)
