const fs=require('fs'),read=p=>fs.readFileSync(p,'utf8').trim().split(/\r?\n/).slice(1).map(x=>x.split(','))
const rigs='../../rigs/v1/Bone/', sk='../../skeleton/',mouth=read(sk+'mouth-v6/inputs.csv'),angles=read(sk+'turn-v3/angles.csv')
const controls=[...new Set(read('../v1/meshes.csv').map(x=>x[3]).filter(Boolean))]
const fields=['ParamBoneFrame',...controls], rows=read(rigs+'frames.csv')
function ramp(x){x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)}
function pose([t,name,f]){
 f=+f
 const wave=name.startsWith('wave'),ex=name.startsWith('explain'),bow=name.startsWith('bow'),shift=name.startsWith('shift'),turn=name.startsWith('turn'),talk=name.startsWith('mouth')
 const gate=(a,b,c,d)=>ramp((f-a)/(b-a))*ramp((d-f)/(d-c))
 const reach=wave?gate(0,10,69,81):ex?gate(0,13,69,84):0
 const bend=bow?gate(0,17,55,80):0,sway=shift?gate(0,13,88,102):0
 const yaw=turn?Math.min(1,Math.abs(+angles[f][3])/15):0
 // Local frame windows from front artwork. Preserve the measured mouth sequence.
 const blink=wave?Math.max(gate(30,33,33,36),gate(68,73,76,80)):ex?gate(70,73,74,78):bow?Math.max(gate(10,14,15,19),gate(29,33,47,51)):shift?Math.max(gate(5,8,9,12),gate(54,57,60,63),gate(90,93,96,100)):0
 const eye=talk?+mouth[f][3]:1-blink
 const open=talk?+mouth[f][2]:wave?Math.max(.38*gate(1,3,6,9),.44*gate(21,24,27,30),.68*gate(30,33,33,36),.42*gate(36,39,39,42),.4*gate(66,69,69,72)):ex?Math.max(.4*gate(0,3,6,9),.55*gate(39,42,42,45),.38*gate(45,48,48,51)):bow?.5*gate(69,72,72,75):shift?.44*gate(8,11,12,15):0
 const hand=wave?gate(36,40,58,62)-gate(12,16,28,32):ex?gate(14,19,61,66):bow?-gate(8,16,56,72):0
 let p={ParamBoneFrame:+t,ParamEyeROpen:eye,ParamEyeLOpen:eye,ParamMouthOpenY:open,ParamHandViewR:hand,ParamHandViewL:bow?hand:0}
 for(const id of controls)if(id.startsWith('ParamFill')){
  let r=id.endsWith('R'),arm=r?reach:0
  let v=id.includes('Sleeve')?Math.max(arm,bend,sway*.78):id.includes('Hand')?Math.max(arm,bend*.7,sway*.4)*(1-Math.abs(hand)):
  id.includes('Leg')?sway*.75:id.includes('Skirt')?Math.max(bend*.85,sway):
  id.includes('Shirt')?Math.max(reach,bend,sway):id.includes('Neck')?Math.max(reach*.7,bend,sway,yaw*.4):
  id.endsWith('Face')?Math.max(1-eye,open,yaw,bend):id.includes('Face')?Math.max(yaw*.5,bend*.4)*eye:
  Math.max(bend,sway*.6,reach*.65,yaw)
  p[id]=v
 }
 return fields.map(id=>+p[id].toFixed(6))
}
const data=rows.map(pose)
fs.writeFileSync('inputs.csv',[fields,...data].join('\n')+'\n')
const dir='viewer'
fs.mkdirSync(dir,{recursive:true})
const Motions={}
for(const name of ['all',...new Set(rows.map(x=>x[1]).filter(n=>n!='idle'))]){
 const fn=name+'.motion3.json'
 fs.copyFileSync(rigs+fn,dir+'/'+fn)
 Motions[name]=[{File:fn,FadeInTime:0,FadeOutTime:0}]
}
fs.writeFileSync(dir+'/Nagi.model3.json',JSON.stringify({Version:3,FileReferences:{Moc:'Nagi.moc3',Textures:['atlas.png'],Motions}},null,2)+'\n')
