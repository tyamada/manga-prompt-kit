from pathlib import Path
import csv,json
base=Path('../turn-hair-v1')
r=list(csv.DictReader((base/'times.csv').open()))
a=list(csv.DictReader(open('../../bone/v1-turn-r42/frames.csv')))
with open('times.csv','w',newline='') as out:
 w=csv.writer(out)
 w.writerow(['seconds','frame','sheet','reference_type','source_left','source_right','weight'])
 for d in r:
  d['left']=a[int(d['previous'])]['id']
  d['right']=a[int(d['next'])]['id']
  w.writerow([d['seconds'],d['frame'],'sheets/'+d['file']+'.png',d['type'],d['left'],d['right'],d['weight']])
s=(base/'template.html').read_text().replace('髪の分割原画','ImageGen 髪の分割原画').replace('下線付きは髪ありに同時刻の正面原画を使った時刻です。ほかは補間です。','下線は下絵に同時刻の正面原画を使った時刻です。ほかは補間した下絵を使いました。').replace('髪なしと各部のみの図では、原画で隠れている部分を推定しています。再合成用の透過層は次のリンクから開けます。','6図ともImageGenで描き起こした参考原画です。顔や衣装に個別差があり、そのまま重ねるとずれます。').replace(' コマ目　／　',' コマ目　／　下絵　')
s=s[:s.index(" $('links').innerHTML")]+""" $('links').innerHTML='<a href="sheets/'+file+'">生成シート</a><a href="../turn-hair-v1/full/'+file+'">髪ありの下絵</a><a href="../turn-hair-v1/index.html">分割下絵の一覧</a>'
"""+s[s.index(' ticks.forEach'):]
Path('index.html').write_bytes(s.replace('DATA',json.dumps(r,ensure_ascii=False)).encode())
