from engine import *
cases={
'wave':{'Shoulder.R':[46,49,26],'Elbow.R':[110,58],'Wrist.R':[-18,10],'Head':[6,22,-10],'Chest':[3,-8,4]},
'fold':both({'Shoulder':[-21,7,37],'Elbow':[89,12],'Wrist':[12,3]}),
'reach':both({'Shoulder':[-23,69,24],'Elbow':[31,5],'Wrist':[-8,0]})|{'Chest':[8,8,0]},
'face':{'Shoulder.R':[-12,39,38],'Elbow.R':[140,22],'Wrist.R':[12,8],'Head':[19,-14,4],'Neck':[11,0,4]},
'bow':both({'Shoulder':[-17,-13,10],'Elbow':[14,0]})|{'Waist':[14,0,0],'Spine':[15,0,0],'Chest':[11,0,0],'Neck':[14,0,0]},
'twist':{'Waist':[4,10,5],'Spine':[6,12,9],'Chest':[8,14,6],'Thorax':[4,6,5],'Head':[6,29,3],'Shoulder.R':[-18,5,17],'Elbow.R':[39,30]},
'crouch':both({'Hip':[86,3,0],'Knee':[116],'Ankle':[-18,0,0],'Shoulder':[6,50,0],'Elbow':[19,0]})|{'Waist':[11,0,0],'Spine':[9,0,0]},
'step':{'Hip.R':[73,-15,6],'Knee.R':[97],'Ankle.R':[13,0,0],'Hip.L':[-8,0,0],'Knee.L':[12],'Shoulder.L':[2,28,0],'Elbow.L':[22,0],'Chest':[4,-11,4]},
'raise':both({'Clavicle':[12,17],'Shoulder':[123,24,48],'Elbow':[34,42]})|{'Chest':[-6,0,0],'Head':[-12,0,0]},
'sit':both({'Hip':[96,-7,0],'Knee':[94],'Ankle':[3,0,0],'Shoulder':[-10,13,5],'Elbow':[58,10]})|{'Spine':[12,0,0],'Chest':[6,0,0]}
}
def inspect(cases):
    for name,case in cases.items():
        g=tests(case,np.linspace(0,1,31))
        print(name,', '.join('%s %.1f'%(k,v.min()) for k,v in g.items() if v.min()<-.001))
if __name__=='__main__':inspect(cases)
