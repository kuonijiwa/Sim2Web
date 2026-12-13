from bench import *
import re, urllib.parse
def proof(path):
    for ref in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding="utf8")):
        if ref.startswith('http'):continue
        link=(path.parent/ref).resolve()
        assert link.exists(), str(link)
for file in [OUT.parent/'README.md',OUT/'sources.md',OUT/'r17_REPORT.md']:proof(file)
def direct(m):
    ref=m.group(1)
    if ref.startswith('http'):return m[0]
    f=(OUT/ref).resolve()
    kind='tree' if f.is_dir() else 'blob'
    return '](https://github.com/kuonijiwa/Sim2Web/'+kind+'/evidence/r17/'+urllib.parse.quote(f.relative_to(ROOT).as_posix())+')'
for name in ['r17_REPORT.md','sources.md']:
    data=(OUT/name).read_text(encoding='utf8')
    (TEMP/('r17_sources.md' if name=='sources.md' else name)).write_text(re.sub(r'\]\(([^)]+)\)',direct,data),encoding="utf8")
print('Verified local report links and generated Drive copies.')
