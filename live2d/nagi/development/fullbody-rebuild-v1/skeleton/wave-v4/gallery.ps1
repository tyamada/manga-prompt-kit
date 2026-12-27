Add-Type -AssemblyName System.Drawing
$b=[Drawing.Bitmap]::new(1500,3180);$g=[Drawing.Graphics]::FromImage($b);$g.Clear([Drawing.Color]::White);$i=0
$c=[Drawing.Bitmap]::new(900,1520);$h=[Drawing.Graphics]::FromImage($c);$j=0
foreach($r in (Import-Csv frames.csv)){$tag=([int]$r.frame).ToString('D3');$img=[Drawing.Bitmap]::new("$pwd/preview/F$tag-$($r.id).jpg");$x=$i%3*500;$y=[math]::Floor($i/3)*212;$g.DrawImage($img,[int]$x,[int]$y,500,211);if($r.id -in 'N0248','N0240','N0195','N0266'){$h.DrawImage($img,0,($j*380),900,380);$j++};$img.Dispose();$i++}
$b.Save("$pwd/all.jpg",[Drawing.Imaging.ImageFormat]::Jpeg);$g.Dispose();$b.Dispose();$c.Save("$pwd/focus.jpg",[Drawing.Imaging.ImageFormat]::Jpeg);$h.Dispose();$c.Dispose()
@'
const fs=require('fs'),vm=require('vm'),state={},el=id=>state[id]??={selectedIndex:0,checked:true}
let ctx={document:{getElementById:el},clearInterval}
vm.runInNewContext(fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0],ctx)
let slots=vm.runInNewContext('s.map(o=>o.f)',ctx),count=0
for(let [t,n] of [...Array.from({length:82},(_,i)=>[i,undefined]),...slots.map((x,i)=>[x,i])])for(let i=0;i<5;i++)for(let raw of [true,false]){
el('crop').selectedIndex=i;el('raw').checked=raw;ctx.show(t,n);let txt=el('stage').innerHTML
if(/undefined|NaN|Infinity/.test(txt)||(txt.match(/<image /g)||[]).length!==(slots.includes(t)?5:0))throw Error(t)
for(let [,p] of txt.matchAll(/href="(.*?)"/g))if(!fs.existsSync(p))throw Error(p)
count++}
console.log(count,'ok')
'@|node
