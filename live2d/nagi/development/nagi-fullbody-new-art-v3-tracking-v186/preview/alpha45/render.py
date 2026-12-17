import bpy,sys
from pathlib import Path
s=bpy.context.scene
s.render.filepath=str(Path(sys.argv[-1])/'matched-####')
s.render.image_settings.file_format='PNG'
# The animation is baked. Skip the UI-only eye preview during background rendering.
hooks=bpy.app.handlers.frame_change_post
saved=list(hooks)
try:
 for cb in saved:
  if cb.__module__.endswith('.editor.vrm1.handler'):hooks.remove(cb)
 bpy.ops.render.render(animation=True)
finally:
 hooks.clear()
 hooks.extend(saved)
