const fs=require('fs'),path=require('path'),z=require('zlib'),assert=require('assert')
const root=path.resolve('../motion-v1'),file=path.join(root,'draw.cjs'),local=require('module').createRequire(file)
const {views,plans}=require(file),orig=fs.readFileSync(file,'utf8')
const render=Function('require',orig.slice(0,orig.indexOf(' fs.mkdirSync(id'))+'return out};return draw')(local)
let log=['frame,view,differentPixels,x0,y0,x1,y1']
for(let f of plans.mouth[2])for(let i=0;i<8;i++){
 let a=render('mouth',f,i),b=fs.readFileSync(path.join(root,'mouth','mouth-'+String(f).padStart(3,'0')+'-'+views[i]+'.png')),c=z.inflateSync(b.subarray(41,41+b.readUInt32BE(33)))
 let n=0,l=640,r=0,t=1024,d=0
 for(let y=0;y<1024;y++)for(let x=0;x<640;x++){
 let k=y*2561+4*x+1;if(a.readUInt32BE(k)!==c.readUInt32BE(k)){n++;l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);d=y}}
 if(n)console.log(f,views[i],n,l,t,r,d)
 log.push([f,views[i],n,...(n?[l,t,r,d]:['','','',''])].join(','))
}
fs.writeFileSync('mouth-check.csv',log.join('\n')+'\n')
