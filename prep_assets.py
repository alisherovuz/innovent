import os, shutil, glob
from PIL import Image
IMG='/home/claude/img/'; OUT='/home/claude/innovent/dist/assets/'
os.makedirs(OUT+'img',exist_ok=True); os.makedirs(OUT+'fonts',exist_ok=True); os.makedirs(OUT+'brand',exist_ok=True)
photos={
 'building':'l-008.png','lawn':'x-002.jpg','hall-talk':'x-007.jpg','vr':'x-009.jpg','lab-woman':'x-005.jpg','lathe':'x-008.jpg',
 'th-award':'x-012.jpg','computer-room':'x-013.jpg','red-hall':'x-016.jpg','robot-girls':'x-017.jpg','lawn-group':'x-020.jpg','big-hall':'x-021.jpg',
 'th-hall':'x-026.jpg','th-stage':'x-027.jpg','th-team':'x-028.jpg',
 'mil-pcs':'x-031.jpg','mil-drone':'x-032.jpg','mil-workshop':'x-033.jpg',
 'fest-stage':'x-036.jpg','fest-robot':'x-037.jpg','fest-robowar':'x-038.jpg','fest-flags':'x-039.jpg',
 'km-group':'x-042.jpg','km-laser':'x-043.jpg','km-weld':'x-044.jpg','km-car':'x-045.jpg','il-group':'x-046.jpg','il-flask':'x-047.jpg','il-micro':'x-048.jpg','il-certs':'x-049.jpg',
 'big-night':'x-052.jpg','big-cars':'x-053.jpg','big-robotics':'x-054.jpg','big-guinness':'x-055.jpg','big-night2':'x-056.jpg','big-robowar':'x-057.jpg',
 'pk-1':'x-060.jpg','pk-2':'x-061.jpg','pk-3':'x-062.jpg',
 'pr-1':'x-065.jpg','pr-2':'x-066.jpg','pr-3':'x-067.jpg','pr-4':'x-068.jpg','pr-5':'x-069.jpg','pr-6':'x-070.jpg',
 'lab-1':'x-073.jpg','lab-2':'x-074.jpg','lab-3':'x-075.jpg','lab-4':'x-076.jpg','lab-5':'x-077.jpg',
 'sign':'x-098.jpg','event-hall':'x-099.jpg','lab-men':'x-100.jpg','lead-1':'x-094.jpg','lead-2':'x-095.jpg'}
for n,f in photos.items():
    im=Image.open(IMG+f).convert('RGB')
    for w in (800,1600):
        if w==1600 and im.width<1200: continue
        r=im if im.width<=w else im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
        r.save(f'{OUT}img/{n}-{w}.jpg',quality=78,progressive=True)
        r.save(f'{OUT}img/{n}-{w}.webp',quality=74,method=5)
    print(n, im.size)
for n in ['innovent_dark','innovent_white']:
    shutil.copy(f'/home/claude/site/assets/logo_{n}.png',OUT+f'brand/{n}.png')
for n in ['mark_dark','mark_white']:
    shutil.copy(f'/home/claude/site/assets/{n}.png',OUT+f'brand/{n}.png')
FS='/home/claude/fonts/node_modules/@fontsource/'
for fam,weights in [('onest',[400,500,600]),('source-serif-4',[400,600])]:
    for w in weights:
        for sub in ['latin','latin-ext','cyrillic','cyrillic-ext']:
            shutil.copy(f'{FS}{fam}/files/{fam}-{sub}-{w}-normal.woff2',OUT+'fonts/')
print('ok')
