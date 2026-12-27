const fs=require('fs'),vm=require('vm')
let el={},doc={getElementById(id){return el[id]??={selectedIndex:0,checked:true,setAttribute(){},append(e){el[e.id]=e}}},createElement(){return {}}}
let code=fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0]
vm.runInNewContext(code+`
let peak=0
for(let i=0;i<567;i++){
 let r=solve(i)
 names.forEach((k,j)=>{for(let a=0;a<2;a++)peak=Math.max(peak,Math.abs(data.bone[i][2*j+a]-r.J['J'+k][a]))})
 $('view').selectedIndex=i%4;show(i)
 if(/NaN|undefined|Infinity/.test($('stage').innerHTML))throw Error(i)
}
if(!(peak<.001))throw Error(peak)
$('view').selectedIndex=0
let img='<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="666" viewBox="0 0 1200 666"><rect width="1200" height="666" fill="white"/>'
for(let [n,t,title] of [[0,0,'待機'],[1,130,'説明　0.833 秒'],[2,56,'あいさつ　1.367 秒']]){
  show(t)
  img+='<text x="'+(200+n*400)+'" y="34" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="19" fill="#14344b">'+title+'</text><svg x="'+(10+n*400)+'" y="42" width="380" height="572" viewBox="2128 0 2048 4096">'+$('stage').innerHTML+'</svg>'
}
img+='<text x="600" y="644" font-family="sans-serif" text-anchor="middle" font-size="15" fill="#263b58">瀬尾 凪　／　フェーズ3版　　支点とワープ格子　　本人の右は画面左</text></svg>'
fs.writeFileSync('pivots.svg',img)
console.log('OK',peak)
`,{document:doc,console,fs})
