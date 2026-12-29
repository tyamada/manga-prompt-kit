from pathlib import Path
import numpy as np,csv,json
def table(file):
    with open(file+'.csv') as f:return list(csv.DictReader(f))
report={}
for mode in ['normal','lift','full']:
    vals=json.loads(Path(mode+'-report.json').read_text())[mode]
    assert not any(vals['contacts']) and max(vals['max_errors'])<.001
    assert len(table(mode+'-alignment'))==1440
    for version in ['v20','v21']:
        rows=table(mode+'-'+version+'-self')
        assert len(rows)==1440
        n=sum(len(r['whole_after'].split()) for r in rows)
        if version=='v21':assert n==0
        report[mode+'_'+version+'_self']=n
    rows=table(mode+'-tips')
    assert len(rows)==21
    for metric in ['step','second','travel']:
        peaks=[]
        for label in ['old','new']:
            key=label+'_'+metric
            top=max(rows,key=lambda r:float(r[key]))
            peaks.append([top['lock'],float(top[key])])
        report[mode+'_'+metric]=peaks
        assert peaks[1][1]<=peaks[0][1]+1e-6
        report[mode+'_'+metric+'_increase']=[r['lock'] for r in rows if float(r['new_'+metric])>float(r['old_'+metric])+1e-6]
rows=table('shoulders')
assert len(rows)==41 and not sum(int(r['contact_frames_summed']) for r in rows)
for width in ['0.009','0.00012']:
    rows=[r for r in table('visibility') if r['width']==width]
    assert len(rows)==216
    report['cut_'+width]=dict(total=sum(int(r['pixels_over_12']) for r in rows),
        maximum=max(int(r['pixels_over_12']) for r in rows),cluster=max(int(r['largest_component']) for r in rows),
        leaks=sum(int(r['light_leak']) for r in rows))
Path('summary.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
