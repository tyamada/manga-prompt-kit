// Reopen the layer records and PNGs separately. The embedded merged preview is not used.
const fs=require('node:fs'),z=require('node:zlib'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const W=640,H=1024,N=W*H,read=fs.readFileSync
function png(file){
 const f=read(file),w=f.readUInt32BE(16),h=f.readUInt32BE(20),chunks=[]
 assert.equal(f.readUInt16BE(24),0x0806)
 assert.equal(f[28],0)
 for(let n=8;n<f.length;){
  let size=f.readUInt32BE(n)
  if(f.toString('ascii',n+4,n+8)=='IDAT')chunks.push(f.subarray(n+8,n+8+size))
  n+=size+12
 }
 let raw=z.inflateSync(Buffer.concat(chunks)),out=Buffer.alloc(w*h*4),k=0,i=0
 for(let y=0;y<h;y++){
  let code=raw[k++];assert(code<5)
  for(let x=0;x<w*4;x++,i++){
   let a=x<4?0:out[i-4],b=y?out[i-w*4]:0,c=y&&x>=4?out[i-w*4-4]:0
   let p=a+b-c,da=Math.abs(p-a),db=Math.abs(p-b),dc=Math.abs(p-c)
   out[i]=raw[k++]+[0,a,b,(a+b)>>1,da<=db&&da<=dc?a:db<=dc?b:c][code]
  }
 }
 assert.equal(k,raw.length)
 return {w,h,out}
}
function csv(file){
 let [h,...rows]=read(file,'utf8').trim().split(/\r?\n/).map(l=>l.split(','))
 return rows.map(a=>Object.fromEntries(h.map((k,j)=>[k,a[j]])))
}
const parts=csv('manifest.csv'),src='../../../nagi-fullbody-new-art-v3/art/idle.png',ref=png(src).out
const sha=p=>crypto.createHash('sha256').update(read(p)).digest('hex')
assert.equal(sha(src),'f3a1c315a1001d30a47dcede052d930877a03a6e981f22d73bce2623d4f7cea4')
for(let m of ['Bone','Phase3']){
 let ids=new Set(csv('../../rigs/v1/'+m+'/tree.csv').map(e=>e.id))
 parts.forEach(p=>assert(ids.has(p.target),p.target))
}
function compare(out){
 let rgb=0,alpha=0,max=0,missing=0,added=0
 for(let p=0;p<N*4;p+=4){
  let a=out[p+3],b=ref[p+3]
  alpha+=a!=b;missing+=!a&&!!b;added+=!!a&&!b
  if(a||b){
   let diff=Math.max(...[0,1,2].map(k=>Math.abs(out[p+k]-ref[p+k])))
   if(diff)rgb++;max=Math.max(diff,max)
  }
 }
 return {rgb,alpha,max,missing,added}
}
function psd(name,full){
 const f=read(name),ls=[],decl=parts.filter(p=>full||p.type=='original')
 let i=0
 const str=n=>f.toString('ascii',i,(i+=n)),short=()=>f.readInt16BE((i+=2)-2),int=()=>f.readInt32BE((i+=4)-4)
 assert.equal(str(4),'8BPS');assert.equal(short(),1);i+=6;assert.equal(short(),4)
 assert.equal(int(),H);assert.equal(int(),W);assert.equal(short(),8);assert.equal(short(),3)
 assert.equal(int(),0);let resources=int();i+=resources
 const section=int(),end=i+section,len=int(),stop=i+len,count=-short()
 assert.equal(count,decl.length)
 for(let j=0;j<count;j++){
  const y=int(),x=int(),h=int()-y,w=int()-x,n=short(),bands=[],spec=decl[j]
  assert.deepEqual([x,y,w,h],[spec.x,spec.y,spec.width,spec.height].map(Number))
  for(let k=0;k<n;k++){bands.push(short());assert.equal(int(),2+w*h)}
  assert.equal(str(8),'8BIMnorm');assert.equal(f[i++],255);i++
  let hidden=!!(f[i++]&2);i++
  assert.equal(hidden,spec.type=='swap')
  let size=int(),next=i+size,mask=int()
  assert.equal(mask,spec.type=='fill'?20:0)
  if(mask){assert.deepEqual([int(),int(),int(),int()],[y,x,y+h,x+w]);assert.equal(short(),0);i+=2}
  assert.equal(int(),0);assert.equal(str(f[i++]),spec.name);i=next
  ls.push({x,y,w,h,bands,spec,hidden})
 }
 const composite=Buffer.alloc(N*4),raw=Buffer.alloc(N*4),used=Buffer.alloc(N),masks=Buffer.alloc(N)
 let extra=0
 for(const {x,y,w,h,bands,spec,hidden} of ls){
  const ch={}
  for(let k of bands){assert.equal(short(),0);ch[k]=f.subarray(i,i+=w*h)}
  const im=png('parts/'+spec.type+'/'+spec.name+'.png')
  assert.equal(im.w,w);assert.equal(im.h,h)
  let nonzero=0
  for(let j=0;j<w*h;j++){
   let k=x+j%w+(y+Math.floor(j/w))*W,p=k*4
   let a=ch[-1][j]
   assert.equal(a,im.out[4*j+3])
   if(!a)continue
   nonzero++
   for(let c=0;c<3;c++)assert.equal(im.out[4*j+c],ch[c][j])
   if(hidden)continue
   if(spec.type=='original'){used[k]++;assert.equal(a,ref[p+3]);for(let c=0;c<3;c++)assert.equal(ch[c][j],ref[p+c])}
   else{extra++;assert(ref[p+3]);if(ch[-2][j])masks[k]=1}
   for(let out of [composite,raw]){
    if(out===composite&&ch[-2]&&!ch[-2][j])continue
    let factor=out[p+3]*(1-a/255),dest=a+factor
    for(let c=0;c<3;c++)out[p+c]=Math.round((a*ch[c][j]+factor*out[p+c])/dest)
    out[p+3]=Math.round(dest)
   }
  }
  assert.equal(nonzero,+spec.nonzero)
 }
 assert(stop-i<=1&&i<=stop);assert.equal(end,stop+4);assert.equal(f.length,end+2+N*4)
 for(let k=0;k<N;k++)assert.equal(used[k],ref[k*4+3]?1:0)
 let result=compare(composite)
 assert(Object.values(result).every(v=>v===0))
 return {name,sha256:sha(name),layers:count,visiblePixels:used.reduce((a,b)=>a+b,0),overlap:0,fillSamples:extra,activeUnderOpaque:masks.reduce((a,b)=>a+b,0),result,withoutMasks:compare(raw)}
}
let list=[psd('Nagi-Original-v2.psd',false),psd('Nagi-Parts-v2.psd',true)]
let result={source:sha(src),files:list,png:compare(png('preview/reassembled.png').out)}
assert(Object.values(result.png).every(v=>v===0))
fs.writeFileSync('preview/verification.json',JSON.stringify(result,null,2)+'\n');console.log(list)
const hair=parts.filter(v=>v.name.startsWith('Hair_'))
assert.equal(hair.length,40)
for(let [pattern,n] of [[/^Hair_(Short|Temple)/,8],[/^Hair_Bang/,10],[/^Hair_Long/,6],[/^Hair_(SideBack|Back)/,12],[/^Hair_Crown/,4]])assert.equal(hair.filter(v=>pattern.test(v.name)).length,n)
let prev=csv('../parts-v1/manifest.csv')
for(let p of prev.filter(v=>v.type==='swap'||v.type==='original'&&!v.name.startsWith('Hair_'))){
 let q=parts.find(v=>v.name===p.name)
 for(let k of ['x','y','width','height','target','nonzero'])assert.equal(p[k],q[k])
 let f='parts/'+p.type+'/'+p.name+'.png'
 assert.equal(sha(f),sha('../parts-v1/'+f))
}
console.log('40 hair layers, non-hair originals and swaps OK')
