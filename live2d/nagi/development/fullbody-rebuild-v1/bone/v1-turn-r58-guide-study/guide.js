const labels={
 BangFine:['細い前髪',3,'額の隙間と毛先の向きを固定'],
 BangNeedle:['針状の前髪',3,'先端を一点に収束させ、線の止めを保つ'],
 BangOuter:['外側の前髪',5,'外側の膨らみと内側のくびれを別々に調整'],
 BangTemple:['こめかみの前髪',5,'眉上の肌と短い横髪の接触を確認'],
 BangLong:['中央の長い前髪',5,'分け目と眉を横切る弧を結ぶ'],
 BangSweep:['流れる前髪',5,'斜めの流れと折り返しを追う'],
 ShortRoot:['短い横髪の根元',5,'頭部と一緒に動かし、末端で隣の束と接続を確認'],
 ShortEar:['耳側の短い横髪',3,'耳の露出と隣の束との隙間を保つ'],
 ShortSide:['頬側の短い横髪',5,'頬側の弧と外側の肩を独立に調整'],
 Temple:['こめかみの横髪',3,'生え際と肌の細い境界を追う'],
 LongRoot:['長い横髪の根元',5,'耳の後ろで隠れた流れを推定'],
 LongSide:['長い横髪の主束',5,'重力方向の直線と毛先の反りを分ける'],
 LongFork:['長い横髪の枝',3,'主束と別に先端を追い、二股の谷を保つ']
}
const spec=id=>labels[id.split('_')[1]]
const mix=(a,b,t)=>a.map((x,i)=>x*(1-t)+b[i]*t)
function plan(id){
 const [,b,t]=scans[id][0],cut=(b.at(-1)[3]+t[0][3])/2
 return [b,t].flatMap((set,j)=>set.flatMap((row,i)=>(j?row[3]>cut:row[3]<=cut)?[[j+1,i]]:[]))
}
const order=Object.fromEntries(Object.keys(scans).map(id=>[id,plan(id)]))
function build(id,k,n,spread=1,bend=0){
 const a=scans[id][k],pick=order[id]
 const raw=pick.map(([part,i])=>a[part][i].map(v=>v/10))
 const strips=raw.map((row,i)=>{
  const smooth=i===0||i===raw.length-1?row:mix(row,mix(raw[i-1],raw[i+1],.5),.5)
  const l=smooth.slice(0,2),r=smooth.slice(4),m=mix(l,r,.5)
  const p=i/(raw.length-1),gain=Math.sin(Math.PI*p)**2
  const c=mix(m,smooth.slice(2,4),.24)
  const delta=bend*gain,stretch=1+(spread-1)*gain
  const guide=u=>{const v=mix(c,u<0?l:r,Math.abs(u)*.86*stretch);return [v[0]+delta,v[1]]}
  const g=Array.from({length:n},(_,j)=>guide(2*j/(n-1)-1))
  const edge=v=>mix(g[(n-1)/2],v,1/.86)
  return [edge(g[0]),...g,edge(g.at(-1))]
 })
 return {raw,paths:strips[0].map((_,j)=>strips.map(s=>s[j]))}
}
function spline(points){
 const p=i=>points[Math.min(points.length-1,Math.max(i,0))]
 return points.slice(1).map((v,i)=>[p(i),mix(p(i),p(i+1).map((x,j)=>x+p(i)[j]-p(i-1)[j]),1/6),mix(v,p(i).map((x,j)=>x+v[j]-p(i+2)[j]),1/6),v])
}
