const fs=require('fs'),z=require('zlib'),{plans,views}=require('./draw.cjs'),crypto=require('crypto')
const entries={},log=['motion,frame,seconds,view,path,width,height,x0,y0,x1,y1,sha256']
const ids=fs.readFileSync('../front-points.csv','utf8').trim().split(/\r?\n/).slice(1).map(row=>row.split(','))
const directions=['正面','右前45°','右側面','右後ろ45°','背面','左後ろ45°','左側面','左前45°']
for(const [id,[ver,name,times]] of Object.entries({idle:['wave-v5','待機',[0]],...plans})){
 const p=require('../../fullbody-rebuild-v1/skeleton/'+ver+'/motion.json').positions
 entries[id]={name,frames:times.map(t=>{
 const paths=views.map((v,i)=>{
 let path=id==='idle'?(i?'../idle-v1/'+v+'.png':'../front-v1/idle.png'):id+'/'+id+'-'+String(t).padStart(3,'0')+'-'+v+'.png'
 let b=fs.readFileSync(path),w=b.readUInt32BE(16),h=b.readUInt32BE(20),data=[]
 if(b[25]!==6||b[24]!==8)throw Error(path)
 for(let off=8;off<b.length;){
 let n=b.readUInt32BE(off),end=off+8+n
 if(z.crc32(b.subarray(off+4,end))!==b.readUInt32BE(end))throw Error(path)
 if(b.toString('ascii',off+4,off+8)==='IDAT')data.push(b.subarray(off+8,end))
 off=end+4}
 const im=z.inflateSync(Buffer.concat(data)),stride=4*w+1
 if(im.length!==h*stride)throw Error(path)
 let x0=w,x1=0,y0=h,y1=0
 for(let y=0;y<h;y++){
 let f=im[y*stride]
 for(let x=0;x<w;x++){
 let k=y*stride+4*x+4,a=x?im[k-4]:0,c=y?im[k-stride]:0,d=x&&y?im[k-stride-4]:0
 let pa=Math.abs(c-d),pb=Math.abs(a-d),pc=Math.abs(a+c-2*d)
 im[k]+=[0,a,c,(a+c)>>1,pa<=pb&&pa<=pc?a:pb<=pc?c:d][f]
 if(im[k]>=128){x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=y}
 }}
 if(x0<1||x1>=w-1||y0<1||y1>=h-1||y1-y0<h*.65)console.log('inspect',path,x0,x1,y0,y1)
 log.push([id,t,(t/30).toFixed(3),v,path,w,h,x0,y0,x1,y1,crypto.createHash('sha256').update(b).digest('hex')].join(','))
 return path})
 return {t,paths,points:ids.map(([key])=>p[key][t].map(v=>+v.toFixed(4)))}
 })}
}
fs.writeFileSync('manifest.csv',log.join('\n')+'\n')
fs.writeFileSync('data.js','const poses='+JSON.stringify(entries)+',labels='+JSON.stringify(directions)+',joints='+JSON.stringify(ids)+'\n')
console.log(log.length-1)
