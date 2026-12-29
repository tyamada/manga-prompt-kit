const fs=require('fs'),path=require('path'),z=require('zlib'),assert=require('assert')
const root=path.resolve('../motion-v1'),file=path.join(root,'draw.cjs'),local=require('module').createRequire(file)
const {views,plans}=require(file),id=process.argv[2]
const orig=fs.readFileSync(file,'utf8')
const src=orig.slice(0,orig.indexOf(' fs.mkdirSync(id')).replace('function tri(A','const bits=new Uint32Array(W*H),surface=Buffer.alloc(W*H);function tri(A')
.replace('if(d<D[k])continue',`let pixel=(j%3===1&&i%3===1)?Math.floor(j/3)*W+Math.floor(i/3):-1
 let tag=part===80?30:part===81?31:part>=40?part-22:part>=10?part-4:part
 if(part===14||part===44)if(A[4]!==undefined&&B[4]!==undefined&&color===skin&&fore)tag=part===14?4:5
 if(pixel>=0)bits[pixel]|=1<<tag
 if(d<D[k])continue
 if(pixel>=0)surface[pixel]=tag`)
.replace('const bits=', 'let fore=false;const bits=').replace('tube(el,wr,','fore=true;tube(el,wr,').replace('let ax=unit','fore=false;let ax=unit')+
' return {out,bits,surface}};return draw'
const render=Function('require',id==='mouth'?src.replace(/if\(!blink&&abs\(t\).*?return skin/s,''):src)(local)
for(const f of id==='idle'?[0]:plans[id][2])for(let i=0;i<8;i++){
 const {out,bits,surface}=render(id==='idle'?'wave':id,f,i)
 if(id!=='idle'){
 let png=fs.readFileSync(path.join(root,id,id+'-'+String(f).padStart(3,'0')+'-'+views[i]+'.png'))
 assert(z.inflateSync(png.subarray(41,41+png.readUInt32BE(33))).equals(out))
 }
 fs.writeFileSync(path.join(process.env.NAGI_AUDIT,id+f+'_'+i),z.deflateSync(Buffer.concat([surface,Buffer.from(bits.buffer)]),{level:1}))
}
console.log(id,'ok')
