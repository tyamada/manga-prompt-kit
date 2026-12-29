from pathlib import Path
import json
root=Path(__file__).resolve().parent
v6=root.parent/'koyomi-base-skeleton-v6'
model=json.loads((v6/'skeleton.json').read_text())
model.update(version=7,clothing='live.js',constraint='live.js')
model.pop('motions',None)
(root/'skeleton.json').write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n')
poses={'両腕交差':{k+s:v for s in ['.R','.L'] for k,v in {'Clavicle':[19,-6],'Shoulder':[-24,29,37],'Elbow':[119,45],'Wrist':[-32,14]}.items()}}
for k,label in [('sit','着座'),('crouch','しゃがみ'),('wave','手振り'),('step','片脚上げ'),('raise','両腕上げ'),('grip','握り込み')]:
    d=json.loads((v6/'motions'/(k+'.json')).read_text())
    poses[label]={j:v[60] for j,v in d['degrees'].items()}
(root/'poses.json').write_text(json.dumps(poses,ensure_ascii=False,indent=2)+'\n')
html=(root/'page.template').read_text().replace('/*ENGINE*/',(root/'live.js').read_text()).replace('/*MODEL*/',json.dumps(model,ensure_ascii=False)).replace('/*POSES*/',json.dumps(poses,ensure_ascii=False))
(root/'live.html').write_text(html)
