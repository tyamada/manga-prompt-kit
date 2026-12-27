import csv
from pathlib import Path
from statistics import mean
def read(name):
 with open(name+'.csv',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
refs=read('frames')
exact=[i for i,r in enumerate(refs) if int(r['offset'])==0]
assert len(exact)==35 and len(set(r['id'] for r in refs))==34
html=['''<!doctype html><html lang="ja"><meta charset="utf-8"><title>顔の左右往復の正面原画</title>
<style>body{margin:3%;background:#f3f6fb;font:16px system-ui;color:#223457}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px}article{background:white;border-radius:12px;text-align:center;padding:12px}img{width:100%;display:block;margin:8px 0}a{color:#15619a}h1{font-size:1.5rem}</style>
<h1>瀬尾凪　顔の左右往復　正面原画と時刻</h1>
<p>30fps ／ 原画34枚、35時刻。開始と終了は待機原画 N0278。画像で原画を拡大し、各時刻のリンクで改訂41・42と比較できます。</p><main>''']
for i in exact:
 r=refs[i];src='../v1-turn-r13/hair-art/'+r['id']+'-plain.png'
 assert Path(src).is_file()
 html.append(f"""<article><strong>{r['seconds']} 秒　{i} コマ目</strong><a href="{src}"><img alt="{r['id']}" src="{src}" loading="lazy"></a><a href="cuts/{i}.png">{r['id']} と比較</a></article>""")
html.append('</main><p>コマ番号は0始まり。© 2026 こまいろ日和・校内くらし試作部 ／ <a href="../../../../LICENSE.md">CC BY 4.0</a></p></html>')
Path('references.html').write_bytes(('\n'.join(html)+'\n').encode())
for name,groups,cols in [('contours',['bangs','short'],['contour','shape','gaps','skin']),('short-contour',['L','R'],['edgeDistance','maskXor','earXor','endXor'])]:
 if not Path(name+'.csv').is_file():continue
 rows=read(name)
 if len(rows)!=388:continue
 for g in groups:
  for mode in ['all','exact']:
   sub=[x for x in rows if x.get('zone',x.get('screenSide'))==g and (mode=='all' or x['offset']=='0')]
   print(g,mode,[[round(mean(float(r[c]) for r in sub if r['rev']==v),3) for c in cols] for v in ['41','42']])
 if name=='short-contour':
  for i,side in [(23,'R'),(72,'L'),(32,'R'),(35,'R'),(66,'L'),(94,'L')]:
   print(i,side,[[r[c] for c in cols] for r in rows if r['frame']==str(i) and r['screenSide']==side])
