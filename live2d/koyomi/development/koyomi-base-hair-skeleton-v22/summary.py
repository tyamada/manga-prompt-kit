from pathlib import Path
import csv,json,hashlib
def rows(file):
    with open(file+'.csv') as f:return list(csv.DictReader(f))
report={}
for mode in ['normal','lift','full']:
    v=json.loads(Path(mode+'-report.json').read_text())[mode]
    assert not any(v['contacts']) and max(v['max_errors'])<.001
    a=rows(mode+'-v22-self')
    assert len(a)==len(rows(mode+'-alignment'))==1440 and not any(x['whole_after'] for x in a)
    tip=rows(mode+'-tips')
    report[mode]={k:max(float(x['new_'+k]) for x in tip) for k in ['step','second','travel']}
assert len(rows('shoulders'))==41 and not sum(int(x['contact_frames_summed']) for x in rows('shoulders'))
for level in [1,2,4,8]:
    for version in ['v21','v22']:
        a=[x for x in rows('visibility') if x['method']==version and int(x['scale'])==level]
        assert len(a)==(216 if level==1 else 3)
        report[version+'_'+str(level)]=dict(count=len(a),pixels=sum(int(x['pixels_over_12']) for x in a),dark=sum(int(x['dark_over_12']) for x in a),peak=max(int(x['peak_rgb']) for x in a))
        if version=='v22':assert report[version+'_'+str(level)]['peak']<=12
a=rows('native')
assert len(a)==27 and all(int(x['visible']) and not int(x['dark_after']) for x in a)
report['mac']={k:sum(int(x[k]) for x in a) for k in ['dark_before','dark_after','visible']}
report['mac']['max_abs_after']=max(int(x['max_abs_after']) for x in a)
check=json.loads(Path('all-hair-check.json').read_text())
assert check['sha256']==hashlib.sha256(Path('all-hair-v22.mp4').read_bytes()).hexdigest()
print(report)
Path('summary.json').write_text(json.dumps(report,indent=2)+'\n')
