# Generates the .drawio files of the use case diagrams in specs.py and exports them to PNG.
#   python build_diagrams.py [uc003 ...]
import os, sys
from drawio_gen import sequence, activity, export_png
from specs import SD, AD

HERE = os.path.dirname(os.path.abspath(__file__))
only = set(sys.argv[1:])
for key, (parts, steps) in SD.items():
    if only and key not in only: continue
    src = os.path.join(HERE, 'drawio', f'{key}_sd.drawio')
    sequence(src, parts, steps)
    export_png(src, os.path.join(HERE, 'png', f'{key}_sd.png'))
for key, seq in AD.items():
    if only and key not in only: continue
    src = os.path.join(HERE, 'drawio', f'{key}_ad.drawio')
    activity(src, seq)
    export_png(src, os.path.join(HERE, 'png', f'{key}_ad.png'))
print('done')
