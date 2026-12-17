"""Assemble local Blender scripts with the matching alpha45 development files."""
from pathlib import Path
import hashlib,sys
here=Path(__file__).resolve().parent
vr=Path(sys.argv[1])
def read(file,sha):
 raw=(vr/file).read_bytes()
 if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError(file)
 return raw.decode('utf-8-sig').replace('\r\n','\n')
lock=read('build_vroid_lock_motion.py','f56a1a331c646df7fe59721c95a6aeafdbd279aada5486986d64c9836a80154e')
lock=lock.split('s.camera.location')[0].replace('range(1,193)','range(1,98)').replace('192','97').replace('3.6*u','4.5*u').replace('(frames-180)/11','(frames-82)/14').replace("offset *= (1-ease","if 'follow' not in sys.argv:offset *= (1-ease").replace("alpha44's","alpha45's")
check=read('verify_hair_clearance.py','0c42dcaa555c3d76b387dda1a92c196876a39a2f434a651a7407cc240a420626')
check=check[check.index('import importlib'):].split('evaluated.to_mesh_clear()')[0]+'evaluated.to_mesh_clear()'
for key,code in [('build',lock),('verify',check)]:
 text=(here/(key+'.py.in')).read_text(encoding='utf8').replace('# INSERT DEPENDENCY',code)
 compile(text,key,'exec')
 (here/(key+'.py')).write_text(text,encoding='utf8')
