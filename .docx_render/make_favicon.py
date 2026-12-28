from pathlib import Path
from PIL import Image
root=Path('.')
src=Image.open(root/'img'/'logo.png').convert('RGBA')
bounds=src.getchannel('A').getbbox()
mark=src.crop(bounds)
mark.thumbnail((480,480), Image.Resampling.LANCZOS)
icon=Image.new('RGBA',(512,512),(0,0,0,0))
icon.alpha_composite(mark,((512-mark.width)//2,(512-mark.height)//2))
icon.save(root/'favicon.png', optimize=True)
print('Created favicon.png from the existing transparent Ripple Stock logo:', icon.size)
