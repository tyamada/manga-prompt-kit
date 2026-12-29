from apply_sequence import *
out=base/'motions'
out.mkdir(exist_ok=True)
files={}
for file in sorted((base/'tracks').glob('*.npz')):
    a=np.load(file)
    dest=out/(file.stem+'.json')
    dest.write_text(json.dumps(export(a['v5'],a['translation']))+'\n')
    files[file.stem]='motions/'+dest.name
    m=json.loads(dest.read_text())
    assert np.array_equal(a['v5'],pack({k:V(v) for k,v in m['degrees'].items()}))
    if file.stem=='sweep':
        (base/'input.json').write_text(json.dumps(export(a['input'],a['translation']))+'\n')
model=json.loads((here/'skeleton.json').read_text())
model.update(version=5,clothing='fit5.py:dress',constraint='sequence.py:correct_path',motions=files)
(base/'skeleton.json').write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n')
