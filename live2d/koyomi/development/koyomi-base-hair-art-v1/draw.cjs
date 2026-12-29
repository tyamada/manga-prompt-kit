// Original hair study, coordinates relative to the central 450 px of the sheet.
const fs=require('fs')
const palette={
 F1:'#f2638b',F2:'#ff8356',F3:'#ffbd39',F4:'#ffe481',F5:'#ffae94',
 SR1:'#19b4c7',SR2:'#5ee1de',SL1:'#29c798',SL2:'#94ebbc',
 LR1:'#3d60c9',LR2:'#6197f8',LL1:'#4189cc',LL2:'#80c9fc',
 B1:'#c88ae2',B2:'#9650a1',B3:'#aa78d6',B4:'#814581',B5:'#b862a5',B6:'#9965bd',B7:'#d68bc3',B8:'#ab91e8'
}
const modes=['bangs','short','long','back','all']
const flip=id=>id.startsWith('B')?'B'+(9-Number(id[1])):id.startsWith('F')?'F'+(6-Number(id[1])):id[0]+(id[1]==='R'?'L':'R')+id[2]
const ink='#382338'
let mode,mirror,code,used;
function path(d,fill,stroke=ink,w=1.25,opacity=1){
 code+='<path d="'+d+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+w+'" opacity="'+opacity+'"/>'
}
function stroke(d,color=ink,w=1,a=.7){path(d,'none',color,w,a)}
function start(s){code+='<g '+s+'>'}
function end(){code+='</g>'}
function color(id){return palette[mirror?flip(id):id]}
function shade(id,d){path(d,'#3a153f','none',0,.24)}
function lock(id,d,shadow,glint,lines){
 const label=mirror?flip(id):id
 if(!palette[label])throw Error(label);used.add(label)
 let uid='f'+(++counter)
 start('data-lock="'+label+'"')
 code+='<defs><clipPath id="'+uid+'"><path d="'+d+'"/></clipPath></defs>'
 path(d,color(id))
 start('clip-path="url(#'+uid+')"')
 if(shadow)shade(id,shadow)
 if(glint)path(glint,'#fffbea','none',0,.53)
 if(lines)stroke(lines,ink,.85,.64)
 end();stroke(d,ink,1.22,1);end()
}
let counter=0
function clip(x,y,r){
 start('transform="translate('+x+' '+y+') rotate('+r+')"')
 path('M-16 -12 H14 Q18 -12 18 -8 V8 Q18 12 14 12 H-16 Q-19 12 -19 8 V-8 Q-19 -12 -16 -12 M-11 -5 V5 H11 V-5Z','#ff8793',ink,1.65)
 stroke('M-15 5V-8H12','#ffdbb9',1.8,.9);end()
}
function fringe(){
 lock('F1','M236 53 C196 26 129 89 145 164 Q148 188 159 193 C146 163 204 79 236 53Z','M237 57 Q152 159 166 211 Q132 197 172 115Z','M133 115L163 101 158 112 183 95 171 82 144 92Z','M150 176Q150 129 182 94')
 lock('F5','M235 53 C272 34 330 106 299 187 C296 151 283 95 235 53Z','M235 53Q301 111 299 191L287 209 234 87Z','M267 79L274 100 278 94 292 113 310 106 288 83Z','M276 83Q308 124 298 186')
 lock('F4','M235 53 C277 60 302 132 282 178 C285 132 248 97 235 53Z','M234 57 Q266 119 283 149 L279 185 251 119Z','M248 84L263 104 264 98 283 116 278 97 260 79Z','M265 98 Q282 126 282 154')
 lock('F2','M236 53 C183 45 158 126 155 180 Q171 159 185 137 L177 160 C202 143 218 97 236 53Z','M239 52 Q203 115 175 144 L158 176 187 164 229 103Z','M171 92L204 84 205 100 198 110 198 103 183 113 185 104 167 115Z','M202 104Q194 133 177 151')
 lock('F3','M236 53 C207 78 228 144 201 187 Q223 179 235 148 L229 178 Q246 161 249 136 L249 158 C268 110 251 71 236 53Z','M238 54 Q262 120 226 176 L217 190 252 165 269 96Z','M213 93Q225 106 231 97L232 105 240 100 243 106 256 93 253 120 244 116 239 124 236 116 214 124Z','M235 117Q237 144 223 164 M235 56Q249 81 248 97')
}
function symmetrical(fn){
 fn()
 const was=mirror;mirror=!mirror;start('transform="translate(450 0) scale(-1 1)"');fn();end();mirror=was
}
function shortFront(){symmetrical(()=>{
 lock('SR1','M159 91 C122 135 135 235 181 241 C154 219 164 154 160 91Z','M144 141 Q143 211 178 237L148 232Z','M132 131L149 121 148 131 166 120 168 145 149 147 134 156Z','M146 171 Q145 205 164 225')
 lock('SR2','M164 101 C143 138 137 211 179 229 Q154 200 164 101Z','M165 106 L158 196 184 226 174 233 150 192Z','M140 139 L154 128 154 136 170 128 171 146 145 155Z','M152 180 Q151 207 166 219')
})}
function longFront(){symmetrical(()=>{
 lock('LR1','M165 66 C119 90 74 281 160 296 Q143 284 139 251 Q152 284 186 293 C124 229 148 125 165 66Z','M122 176 Q107 263 159 291L194 299 142 169Z','M111 125L145 107 140 117 164 108 161 133 142 131 138 143 134 137 112 150Z','M121 190Q106 249 141 282 M147 110Q132 164 137 181')
 lock('LR2','M169 73 C128 122 105 248 177 285 C143 247 138 194 146 168 Q130 247 186 267 C135 222 170 112 169 73Z','M172 66 Q143 174 152 221 L182 284 185 236Z','M137 124L151 116 149 124 173 107 172 132 156 134 153 141 130 151Z','M135 177Q123 237 159 264')
})}
function backFront(){
 symmetrical(()=>{
 lock('B4','M228 26 C103 25 59 286 201 295 Q190 285 185 265 L202 291 Q238 237 230 171Z','M150 72L225 38 216 320 169 288Z',null,'M156 206Q156 265 189 284')
 lock('B3','M224 28 C140 -13 55 259 161 294 Q142 275 137 245 Q155 286 183 291 C136 225 169 60 224 28Z','M153 89Q95 210 146 273L195 307 199 125Z','M105 112L156 77 132 122 92 143Z','M112 180 Q100 254 144 283')
 lock('B2','M230 34 C158 -16 98 142 105 173 Q61 252 120 289 Q98 260 101 236 Q109 275 132 285 C102 212 166 40 230 34Z','M117 131 Q73 245 123 284 L140 306 162 96Z','M106 118 L139 94 136 103 157 99 171 67 122 84Z','M109 191Q77 244 115 276')
 lock('B1','M227 28 C178 -6 129 58 95 123 C78 155 41 193 75 224 C61 198 74 171 93 156 C89 183 51 220 66 251 Q72 266 89 270 C47 234 120 186 124 128 Q159 48 227 28Z','M224 24 Q164 46 119 136 L76 219 116 210 187 97Z','M103 104L141 77 139 88 167 65 153 91 129 106 129 99 96 130Z','M107 124 Q124 80 163 51')
 })
}
function front(){
 if(has('back')){
 code+='<defs><clipPath id="cut"><path clip-rule="evenodd" d="M0 0H450V330H0Z M225 67 C165 68 135 115 137 180 Q119 176 136 214 Q143 232 159 233 C167 257 183 261 195 270 L196 306 H254 L255 270 Q283 254 291 233 Q313 230 319 197 Q322 177 313 179 C314 119 283 67 225 67Z"/></clipPath></defs>'
 start('clip-path="url(#cut)"');backFront();end()
 }
 if(has('long'))longFront()
 if(has('short'))shortFront()
 if(has('bangs'))fringe()
 if(mode==='all')clip(129,140,18)
}
function has(k){return mode===k||mode==='all'}
// Cubic pairs define the two silhouettes of each independently colored lock.
function tuft(id,x,y,a,b,c,d,u,v,e,f,g,h,shine=.32){
 const L=[x,y,a,b,c,d,u,v],R=[x,y,g,h,e,f,u,v]
 const point=(A,t,i)=>(1-t)**3*A[i]+3*t*(1-t)**2*A[2+i]+3*t*t*(1-t)*A[4+i]+t**3*A[6+i]
 function p(t,w){
  return [0,1].map(i=>+(point(L,t,i)*(1-w)+point(R,t,i)*w).toFixed(2)).join(' ')
 }
 let shape='M'+x+' '+y+'C'+[a,b,c,d,u,v,e,f,g,h,x,y].join(' ')+'Z'

 let shadow='M'+p(.05,1.08)+' Q'+p(.36,.68)+' '+p(.55,.81)+' Q'+p(.84,.6)+' '+p(.99,.06)+' L'+p(.97,1.3)+' '+p(.82,1.4)+' '+p(.64,1.4)+' '+p(.45,1.3)+' '+p(.25,1.35)+' '+p(.10,1.4)+'Z'
 let q=shine
 let glint=q?'M'+[p(q,-.2),p(q+.018,.19),p(q-.01,.28),p(q+.025,.31),p(q+.01,.67),p(q-.02,1.2),p(q+.065,1.3),p(q+.093,.79),p(q+.058,.66),p(q+.085,.59),p(q+.074,.52),p(q+.105,.50),p(q+.071,.29),p(q+.107,-.1)].join(' ')+'Z':null
 lock(id,shape,shadow,glint,'M'+p(.08,.27)+' Q'+p(.16,.16)+' '+p(.26,.17)+' M'+p(.74,.23)+' Q'+p(.86,.14)+' '+p(.94,.16))
}
function rear(){
 // The inner four locks cross the nape. The two outer locks on each side flare out.
 symmetrical(()=>{
 tuft('B1',219,25,130,14,9,283,93,266,33,233,181,22,.29)
 tuft('B2',217,23,114,17,23,283,119,283,44,229,201,39,.32)
 tuft('B3',223,25,106,11,27,299,155,288,78,241,205,41,.30)
 })
 // Close the cap under the individual back strands.
 lock('B5','M225 25 C141 -1 84 145 112 226 Q114 278 195 289 Q241 300 283 284 C368 249 321 -10 225 25Z','M102 217 Q234 292 333 215 L300 303 113 307Z',null)
 symmetrical(()=>{
 tuft('B3',222,25,119,0,22,286,164,290,78,256,224,42,.30)
 tuft('B4',224,25,134,1,64,303,195,292,114,260,226,47,.30)
 })
 tuft('B4',225,26,158,15,119,303,223,294,185,259,240,56,.285)
 tuft('B5',225,25,281,31,228,287,269,291,171,307,210,45,.31)
}
function rearQuarter(){
 // left side is near, face is pointing away towards screen left
 if(has('bangs'))tuft('F5',174,52,141,50,97,133,124,181,111,135,154,81,.26)
 if(has('short')){
 tuft('SL1',153,88,117,97,92,219,148,236,119,201,145,113,.28)
 tuft('SL2',148,96,117,121,105,203,136,219,118,188,151,127,.25)
 }
 if(has('long')){
 tuft('LL1',177,49,96,93,62,284,168,280,114,242,170,98,.33)
 tuft('LL2',161,62,103,93,66,275,148,285,97,248,145,91,.31)
 }
 if(has('back')){
 lock('B3','M207 22C139 16 113 96 139 203 Q126 279 200 288 Q220 301 291 278 C368 265 346 18 228 18Z','M153 200Q246 280 341 177L313 304 149 301Z',null)
 tuft('B1',223,28,314,-6,422,260,336,263,390,218,288,42,.31)
 tuft('B2',235,19,344,4,414,297,309,274,383,241,288,23,.29)
 tuft('B3',231,19,328,2,411,277,288,284,366,245,277,41,.32)
 tuft('B4',223,21,335,11,368,284,258,286,331,247,269,19,.31)
 tuft('B5',220,21,298,17,338,291,226,291,291,257,254,41,.32)
 tuft('B6',221,21,265,71,210,279,241,291,143,282,149,38,.30)
 tuft('B7',218,21,140,4,100,298,203,287,152,256,200,65,.29)
 tuft('B8',215,22,114,14,59,271,178,287,92,227,177,49,.28)
 // narrow outer curl at the near ear
 lock('B8','M171 44 Q117 91 89 177 Q65 235 115 257 C70 218 116 143 171 44Z','M92 167 Q68 219 100 248L116 251Z',null)
 }
 if(mode==='all'&&mirror)clip(126,138,-10)
}
function profile(){
 if(has('back')){
 lock('B5','M161 40 C242 -14 362 38 345 201 Q369 296 246 288 Q234 202 241 161 Q235 88 161 40Z','M225 154L259 179Q291 278 324 273L226 300Z',null)
 tuft('B2',201,25,283,-11,445,247,349,265,413,202,275,9,.30)
 tuft('B3',210,24,329,0,420,288,317,274,393,229,289,26,.30)
 tuft('B4',186,27,313,-2,415,284,290,282,362,228,260,19,.32)
 tuft('B5',180,31,296,-26,388,293,262,287,313,236,259,24,.31)
 tuft('B6',176,34,268,-24,356,296,242,289,298,242,223,23,.29)
 tuft('B7',176,32,250,5,282,249,261,291,214,278,233,59,.30)
 lock('B8','M165 39 C283 -28 425 227 334 262 C397 198 278 22 165 39Z','M238 33 Q360 65 363 204 L382 91Z','M265 69L309 92 292 75 320 85 298 53 257 36Z')
 }
 if(has('long')){
 tuft('LL1',168,39,246,30,316,259,222,288,282,229,211,58,.33)
 tuft('LL2',168,43,231,42,272,245,213,284,254,178,167,74,.30)
 }
 if(has('short')){
 tuft('SL1',160,60,220,74,243,215,179,240,213,209,188,85,.31)
 tuft('SL2',169,67,196,75,221,219,173,226,202,197,164,95,.25)
 }
 if(has('bangs')){
 tuft('F2',166,38,123,54,71,136,88,169,92,147,161,70,.34)
 tuft('F3',171,38,134,27,78,120,98,181,105,128,168,111,.42)
 tuft('F4',165,38,128,46,93,127,119,163,113,100,171,85,.41)
 tuft('F5',168,35,143,42,138,110,179,178,176,117,209,68,.38)
 }
 if(mode==='all'&&mirror)clip(194,132,-14)
}
function threeQuarter(){
 let contour=mirror?'M108 125 Q126 63 162 68 Q234 72 251 179 Q275 154 282 181 Q297 199 250 229 Q238 247 248 300 L182 301 Q181 284 178 270 Q158 277 151 272 C133 253 111 245 111 215 Q111 185 108 177Z':'M105 118 Q126 63 162 68 Q234 72 251 179 Q262 160 275 177 Q298 202 252 228 Q244 243 248 304 L191 300 L187 270 Q167 278 159 273 C143 258 117 247 117 203 Q113 182 105 160Z'

 if(has('back')){
 code+='<defs><clipPath id="cut"><path clip-rule="evenodd" d="M0 0H450V330H0Z '+contour+'"/></clipPath></defs>'
 start('clip-path="url(#cut)"')
 lock('B5','M173 26 C87 43 59 268 167 283 Q193 293 254 284 C392 252 317 -34 173 26Z','M88 142 Q214 222 328 170L300 304 81 298Z',null)
 tuft('B2',172,26,78,33,12,267,131,275,56,244,99,41,.32)
 tuft('B1',175,24,78,26,18,274,89,264,43,231,96,52,.32)
 tuft('B3',175,22,281,-11,424,277,326,264,402,238,257,6,.31)
 tuft('B4',187,20,314,5,402,270,305,278,375,218,275,23,.35)
 tuft('B5',185,21,296,-6,390,292,287,284,356,248,256,17,.30)
 tuft('B6',178,24,266,-18,388,279,262,288,331,244,244,18,.32)
 tuft('B7',179,25,260,-12,338,286,237,287,301,244,230,28,.32)
 lock('B8','M175 25 C260 -10 301 73 326 131 Q398 197 345 229 C385 188 314 146 291 106 Q248 27 175 25Z','M174 21 Q296 12 321 138 L218 61Z','M261 68L291 80 285 66 305 86 283 49 247 38Z')
 end()
 }
 if(has('long')){
 tuft('LR1',127,69,80,98,50,261,151,280,93,237,94,124,.29)
 tuft('LR2',125,70,87,112,54,220,130,269,95,221,111,104,.29)
 tuft('LL1',209,48,285,56,330,285,237,288,305,239,245,79,.31)
 tuft('LL2',211,52,262,69,312,244,219,278,270,229,241,90,.32)
 }
 if(has('short')){
 tuft('SR1',126,94,95,118,89,203,120,222,99,181,119,126,.25)
 tuft('SR2',121,107,107,128,92,193,119,215,110,192,121,148,.28)
 tuft('SL1',213,70,258,99,271,213,205,238,250,207,219,107,.29)
 tuft('SL2',215,86,248,106,252,215,197,226,228,203,221,114,.29)
 }
 if(has('bangs')){
 tuft('F1',175,43,129,25,74,119,101,173,94,127,161,77,.40)
 tuft('F2',173,43,140,32,89,112,114,152,112,105,163,90,.43)
 tuft('F5',175,43,225,17,269,132,232,181,241,124,186,77,.42)
 tuft('F4',175,43,214,41,242,115,215,151,219,114,175,92,.42)
 lock('F3','M175 43 C143 58 160 140 135 172 Q150 166 162 140 L152 169 Q199 130 175 43Z','M182 45 Q182 132 139 185L188 174Z','M141 86L160 96 164 88 171 98 186 87 188 110 175 116 172 110 145 121Z','M165 97 Q164 134 150 153')
 }
 if(mode==='all'&&mirror)clip(245,131,-12)
}
function angled(deg){
 mirror=deg>180
 const tr={45:'translate(0 0)',90:'translate(0 0)',135:'translate(0 0)',180:'translate(0 0)',225:'translate(424 -5) scale(-.99 1)',270:'translate(412 3) scale(-.96 1)',315:'translate(408 1) scale(-1.02 1.01)'}
 start('transform="'+tr[deg]+'"')
 if(deg===45||deg===315)threeQuarter()
 else if(deg===90||deg===270)profile()
 else if(deg===135||deg===225)rearQuarter()
 else if(deg===180){
 if(has('long'))symmetrical(()=>{tuft('LL1',149,96,82,143,71,274,143,285,98,234,158,141,.22);tuft('LL2',143,113,118,135,80,252,157,284,101,232,141,147,.27)})
 if(has('back')){mirror=true;rear();mirror=false}
 }
 end()
}
const cp=require('child_process'),os=require('os'),pathlib=require('path')
fs.writeFileSync('palette.json',JSON.stringify(palette,null,2)+'\n')
const tmp=fs.mkdtempSync(pathlib.join(os.tmpdir(),'koyomi-hair-'))
for(const degree of process.argv.slice(2)){
 let png=fs.readFileSync('../koyomi-base-art-v1/art/'+degree+'.png').toString('base64'),batch=[]
 for(mode of modes){
 mirror=false;used=new Set();counter=0;code=''
 if(degree==='000')front();else angled(+degree)
 const svg='<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1536" viewBox="0 0 1024 1536"><g transform="translate(287)" stroke-linejoin="round" stroke-linecap="round">'+code+'</g></svg>'
 fs.mkdirSync('locks/'+mode,{recursive:true});fs.mkdirSync('art/'+mode,{recursive:true})
 fs.writeFileSync('locks/'+mode+'/'+degree+'.svg',svg+'\n')
 batch.push(Buffer.from(svg).toString('base64'))
 }
 let doc=`<html><body><script>
 async function start(){
 const img=src=>new Promise((ok,no)=>{let q=new Image();q.onload=()=>ok(q);q.onerror=no;q.src=src;document.body.appendChild(q)})
 let baseImg=img('data:image/png;base64,${png}'),out=[];
 let group=await Promise.all([baseImg,...${JSON.stringify(batch)}.map(d=>img('data:image/svg+xml;base64,'+d))]),bg=group.shift()
 for(let data of group){
 let c=document.createElement('canvas');c.width=1024;c.height=1536;
 let ctx=c.getContext('2d');ctx.drawImage(bg,0,0);
 ctx.drawImage(data,0,0)
 out.push(c.toDataURL().split(',')[1])}
 document.body.textContent=JSON.stringify(out)}
 start().catch(e=>document.body.textContent=String(e))
 </script></body></html>`
 fs.writeFileSync(tmp+'/art.html',doc)
 let result=cp.execFileSync('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless','--disable-background-networking','--no-first-run','--disable-sync','--user-data-dir='+tmp+'/browser','--dump-dom','--virtual-time-budget=10000','file://'+tmp+'/art.html'],{maxBuffer:40000000,encoding:'utf8',stdio:['ignore','pipe','ignore']})
 let imgs=JSON.parse(result.split('<body>')[1].split('</body>')[0])
 imgs.forEach((data,i)=>fs.writeFileSync('art/'+modes[i]+'/'+degree+'.png',Buffer.from(data,'base64')))
 console.log(degree,imgs.length)
}
