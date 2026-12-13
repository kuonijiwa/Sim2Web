from bench import *
import re
explicit="""CHANGELOG.md README.md docs/CONFIGURATION.md docs/VALIDATION.md pyproject.toml .zenodo.json src/sim2web/fields.py src/sim2web/geometry.py src/sim2web/validate.py tools/abaqus_odb_to_vtu.py viewer/src/App.vue viewer/src/lib/extremum.js viewer/src/lib/loader.js viewer/src/lib/request.js viewer/tests/lib.test.js tests/test_abaqus_export.py paper_evidence/revision/README.md""".split()
files=explicit+[p.relative_to(ROOT).as_posix() for p in OUT.rglob('*') if p.is_file() and p.suffix in {'.py','.mjs','.md','.png','.csv','.json','.log'} and '__pycache__' not in p.parts]
for name in files:
    p=ROOT/name
    assert p.stat().st_size < 9_000_000
    if p.suffix!='.png':
        assert not re.search(rb'ghp_[a-zA-Z0-9]{24}|github_pat_[a-zA-Z0-9]{12}|Bearer [A-Za-z0-9]{22}|BEGIN RSA PRIVATE KEY-{5}',p.read_bytes()),name
subprocess.run(['git','-c','core.autocrlf=false','--literal-pathspecs','add','-f','--pathspec-from-file=-','--pathspec-file-nul'],input=b'\0'.join(x.encode() for x in files),check=True)
staged=set(subprocess.check_output(['git','diff','--cached','--name-only','-z']).decode().strip('\0').split('\0'))
expected=set(files)|{'paper_evidence/revision/'+f+'/'+name for f,name,*_ in json.loads((OUT/'archive_inventory.json').read_text())}
assert staged==expected,staged^expected
print(len(staged),'staged files checked')
