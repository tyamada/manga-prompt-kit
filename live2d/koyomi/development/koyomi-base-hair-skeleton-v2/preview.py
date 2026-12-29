from design import *
(home/'index.html').write_text((home/'viewer.template').read_text().replace('/*DATA*/',json.dumps([load(home/'hair.json'),curves],ensure_ascii=False)))
