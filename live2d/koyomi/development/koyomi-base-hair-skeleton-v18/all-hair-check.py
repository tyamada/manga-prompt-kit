from pathlib import Path
import csv,hashlib,json,subprocess
import cv2
import numpy as np
root=Path(__file__).resolve().parent
file=root/'all-hair-v18.mp4'
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,nb_frames,duration,avg_frame_rate,pix_fmt','-of','json',str(file)]))['streams']
assert len(meta)==1
s=meta[0]
assert (s['codec_name'],s['width'],s['height'],s['avg_frame_rate'],s['pix_fmt'])==('h264',1920,1080,'60/1','yuv420p')
assert int(s['nb_frames'])==2160 and float(s['duration'])==36
rows=list(csv.DictReader((root/'all-hair-frames.csv').open()))
assert len(rows)==2160
for i,r in enumerate(rows):
    expected=i%720*2 if i<1440 else (i-1440)//90*180
    assert int(r['video_frame'])==i and int(r['stage'])==i//720+1
    assert int(r['locks'])==21 and int(r['model_frame'])==expected
    assert abs(float(r['yaw'])-expected/4)<1e-6
assert min(float(r['min_margin']) for r in rows)>1
cap=cv2.VideoCapture(str(file))
i=0
samples=[]
while True:
    ok,im=cap.read()
    if not ok:break
    if i%30==0 or i==2159:
        for x in (44,980):
            frame=im[173:919,x:x+896]
            assert frame.std()>9
        samples.append(i)
    i+=1
cap.release()
assert i==2160
result=dict(stream=s,decoded_frames=i,checked_panels_at_frames=samples,locks_per_frame=21,
            minimum_margin_px=min(float(r['min_margin']) for r in rows),
            still_angles=[int(float(r['yaw'])) for r in rows[1440::90]],
            bytes=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest())
(root/'all-hair-check.json').write_text(json.dumps(result,indent=2)+'\n')
print(i,result['minimum_margin_px'],result['bytes'],result['sha256'])
