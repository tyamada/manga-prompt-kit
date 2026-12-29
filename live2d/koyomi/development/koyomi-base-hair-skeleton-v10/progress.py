"""Check saved reports, without loading any model."""
from pathlib import Path
import csv,json
def read(name):
    with Path(name+'.csv').open() as stream:return list(csv.DictReader(stream))
if __name__=='__main__':
    targets=read('targets')
    assert len(targets)==7 and all(int(r['after'])==0 for r in targets)
    assert len(read('positions'))==1179 and max(float(r['error_px']) for r in read('positions'))<.001
    assert len(read('lengths'))==168 and len(read('sweep'))==25
    assert len(read('ramp_hair'))==len(read('ramp'))==5760
    assert all(int(r['LR1_clothing'])==int(r['F1_LR1'])==0 for r in read('sweep'))
    assert all('F1' not in r['LR1_intersecting_hair'].split(',') for r in read('ramp_hair'))
    for m in ('step','second'):
        assert max(float(r['after_'+m]) for r in read('bands'))<=max(float(r['before_'+m]) for r in read('bands'))+1e-8
    report=json.loads(Path('report.json').read_text())
    assert report['cover_inward_clearance']>=1 and report['b6_cover_max_shift']<159.235
    print('OK')
