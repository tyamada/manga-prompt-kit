from gallery import *
data={}
total=[]
for n in names:
    a=read(n)
    assert len(a)==len(json.loads((out/n/'frames.json').read_text()))
    data[n]=[names[n],a]
    total+=a
    frames=[int(r['frame60']) for r in a if r['frame60']]
    assert frames==list(range(len(frames)))
    for r in a:
        assert (out/n/('m'+r['id']+'.png')).is_file()
        for key in ['before','after']:assert (out/n/('r'+r[key]+'.png')).is_file()
    for r in a:
        if (r['kind']=='exact' and r['sec'] in ('0.325','0.2205882','1.821','1.868','1.14','4.6583333','1.85','6.95','0.92','0.43','0.14','0.96','5.05','4.35','1.834933','1.35','0.95','6.23')):
            print(n,r['sec'],r['before_whole_xor_pct'],r['before_knees_band_xor_pct'],*[r[s+'_'+k] or '-' for k in ['palm_diameter','line_equiv','width512','width587','width662','width737'] for s in ['before','model']])
    if n=='gestures-showcase':
        print(len(total),sum(bool(r['frame60']) for r in total),sum(r['kind']=='exact' for r in total))
        for col in ['before_line_equiv','model_line_equiv']:
            z=[float(r[col]) for r in total if r['kind']=='exact' and r[col] and r[col.replace('before','model')] and r[col.replace('model','before')]]
            print(col,len(z),np.median(z))
(out/'data.js').write_text('const data='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
shutil.copyfile(Path(__file__).with_name('viewer.html'),out/'index.html')
(out/'README.md').write_text(Path(__file__).with_name('README.md').read_text().replace('../../../LICENSE.md','https://creativecommons.org/licenses/by/4.0/').replace('[開発版v55](../point-intro-v55/)','開発版v55'))
with (out/'all.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(total[0]),lineterminator='\n');w.writeheader();w.writerows(total)
