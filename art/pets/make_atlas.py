"""Pack transparent Blender render angles and skinned poses into the desktop 2D atlas."""
from pathlib import Path
import sys
from PIL import Image

renders, assets = [Path(p) for p in sys.argv[1:]]
for name in ('cream-teddy', 'white-westie'):
    tile = 384
    strip = Image.new('RGBA',(tile*5,tile*3))
    frames = ['0','1','2','3','4','blink','tilt','tap-l','tap-r','sleep','pant','wag','yawn']
    for i,frame in enumerate(frames):
        with Image.open(renders/(name+'-atlas-'+frame+'.png')) as cell:
            strip.paste(cell.convert('RGBA'),(tile*(i%5),tile*(i//5)))
    strip.save(assets/(name+'.webp'),format='WEBP',lossless=False,quality=92,method=6,exact=False)
