import json, os
from PIL import Image, ImageDraw
ROOT = 'src/main/resources/assets/neonskins'
COLORS = ['ff1f2d','d8121f','a80d18','7a0812','ff4a3d','c4002b','8f0024','5c0610',
          '34343c','24242b','17171c','4a4a52','2e1f24','3b1116','101014','5e5e66',
          'ffffff','e8e8f0','d0d0da','b8b8c4']

def c(h, f=1.0):
    return tuple(min(255, int(int(h[i:i+2], 16) * f)) for i in (0, 2, 4)) + (255,)

def save(path, data):
    path = f'{ROOT}/{path}'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(data, dict):
        with open(path, 'w') as f:
            json.dump(data, f)
    else:
        data.save(path)

def outline(im):
    out = im.copy()
    for x in range(16):
        for y in range(16):
            near = any(0 <= x+a < 16 and 0 <= y+b < 16 and im.getpixel((x+a, y+b))[3]
                       for a, b in ((1,0), (-1,0), (0,1), (0,-1)))
            if near and not im.getpixel((x, y))[3]:
                out.putpixel((x, y), (20, 12, 32, 255))
    return out

def katana(d, h):
    d.line([(5,10),(9,7),(12,4),(14,1)], fill=c(h))
    d.line([(5,9),(9,6),(13,1)], fill=c(h, 1.35))
    d.line((3,9,6,12), fill=c('33333f'))
    d.line((1,14,4,11), fill=c('8a1c2b'))

def broad(d, h):
    d.polygon([(4,9),(10,2),(14,1),(13,5),(6,11)], fill=c(h))
    d.line((5,10,13,2), fill=c(h, .55))
    d.line((2,8,7,13), fill=c('c9ced8'), width=2)
    d.line((1,14,3,12), fill=c('5a3a22'))

def dagger(d, h):
    d.line((7,8,11,4), fill=c(h), width=3)
    d.line((7,8,12,3), fill=c('ffffff'))
    d.line((4,8,8,12), fill=c('ffd75e'))
    d.line((3,12,5,10), fill=c('333344'))

def sword(d, h, n):
    style = n // 20
    if style:
        return (katana, broad, dagger)[style - 1](d, h)
    wide = n % 2 == 1
    d.line((5,9,13,1), fill=c(h), width=2 if wide else 1)
    d.line((6,10,14,2), fill=c(h, .6))
    d.line((5,10,13,2), fill=c(h, 1.3))
    d.line((3,8,7,12), fill=c('ffd75e'))
    d.line((2,13,4,11), fill=c('5a2d6e'))

def chest(d, h, n):
    for r in ((2,2,5,5), (10,2,13,5), (4,4,11,13)):
        d.rectangle(r, fill=c(h))
    d.line((4,4,11,4), fill=c(h, 1.3))
    d.rectangle((7,7,8,8), fill=c('ffffff'))

def helmet(d, h, n):
    d.rectangle((3,4,12,8), fill=c(h))
    d.rectangle((2,8,4,11), fill=c(h, .7))
    d.rectangle((11,8,13,11), fill=c(h, .7))

def legs(d, h, n):
    d.rectangle((4,2,11,5), fill=c(h))
    d.rectangle((4,6,6,13), fill=c(h, .8))
    d.rectangle((9,6,11,13), fill=c(h, .8))

def boots(d, h, n):
    for r in ((3,5,6,13), (9,5,12,13), (2,11,6,13), (9,11,13,13)):
        d.rectangle(r, fill=c(h))

def pearl(d, h, n):
    d.ellipse((3,3,12,12), fill=c(h, .65))
    d.ellipse((5,5,10,10), fill=c(h))
    d.rectangle((5,5,6,6), fill=c('ffffff'))

def totem(d, h, n):
    d.rectangle((5,1,10,6), fill=c(h))
    d.rectangle((1,7,14,8), fill=c(h, .7))
    d.rectangle((4,7,11,11), fill=c(h))
    d.rectangle((6,12,9,14), fill=c(h, .6))
    d.point((6,3), fill=c('ffffff'))
    d.point((9,3), fill=c('ffffff'))

def worn(h, leggings):
    im = Image.new('RGBA', (64, 32))
    d = ImageDraw.Draw(im)
    def box(u, v, w, dp, rows):
        x = u
        for fw in (dp, w, dp, w):
            for r in rows:
                for k in range(fw):
                    face = w == 8 and dp == 8 and x == u + dp and r >= 3 and 0 < k < fw - 1
                    if not face:
                        edge = k in (0, fw-1) or r == rows[-1]
                        d.point((x+k, v+dp+r), fill=c(h, .65 if edge else 1.0))
            x += fw
    if leggings:
        box(16, 16, 8, 4, range(7, 12))
        box(0, 16, 4, 4, range(9))
    else:
        box(0, 0, 8, 8, range(8))
        d.rectangle((8, 0, 15, 7), fill=c(h, 1.15))
        box(16, 16, 8, 4, range(12))
        box(40, 16, 4, 4, range(6))
        box(0, 16, 4, 4, range(7, 12))
    return im

def thickness(x, y, pixel):
    """Толщина пикселя меча: контур тонкий, гарда самая толстая."""
    if max(pixel[:3]) < 40:
        return 1.0
    along, across = x - y, x + y - 15
    if -10 <= along <= -2 and abs(across) >= 2:
        return 4.0
    if along < -6:
        return 2.0
    return 2.6 if abs(across) <= 1 else 1.6

def voxels(im):
    elements = []
    for x in range(16):
        for y in range(16):
            pixel = im.getpixel((x, y))
            if not pixel[3]:
                continue
            d = thickness(x, y, pixel)
            face = {'uv': [x, y, x+1, y+1], 'texture': '#layer0'}
            elements.append({'from': [x, 15-y, 8-d/2], 'to': [x+1, 16-y, 8+d/2],
                             'faces': {s: face for s in ('north', 'south', 'east', 'west', 'up', 'down')}})
    return elements

def mace(d, h, n):
    style = n // 20 % 4
    d.line((2,13,8,7), fill=c('3a2a2e'), width=2)
    d.point((1,14), fill=c('c9ced8'))
    if style == 0:      # куб с шипами
        d.rectangle((7,2,13,8), fill=c(h))
        d.rectangle((8,3,10,5), fill=c(h, 1.3))
        spikes = ((6,4), (10,1), (14,4), (10,9))
    elif style == 1:    # шар
        d.ellipse((6,1,14,9), fill=c(h))
        d.rectangle((8,3,9,4), fill=c(h, 1.4))
        spikes = ((5,5), (10,0), (15,5), (13,1), (7,1), (13,9))
    elif style == 2:    # молот
        d.polygon([(6,4),(9,1),(14,6),(11,9)], fill=c(h))
        d.line((8,3,12,7), fill=c(h, 1.3))
        spikes = ((5,3), (15,7))
    else:               # звезда
        d.polygon([(10,0),(11,4),(15,5),(11,6),(10,10),(9,6),(5,5),(9,4)], fill=c(h))
        d.rectangle((8,3,12,7), fill=c(h, .75))
        spikes = ((7,2), (13,2), (13,8), (7,8))
    for p in spikes:
        d.point(p, fill=c('c9ced8'))

def mace_voxels(im):
    elements = []
    for x in range(16):
        for y in range(16):
            if not im.getpixel((x, y))[3]:
                continue
            r = ((x - 10) ** 2 + (y - 5) ** 2) ** .5
            d = 7.0 if r <= 2.3 else 5.0 if r <= 3.6 else 2.0
            face = {'uv': [x, y, x+1, y+1], 'texture': '#layer0'}
            elements.append({'from': [x, 15-y, 8-d/2], 'to': [x+1, 16-y, 8+d/2],
                             'faces': {s: face for s in ('north', 'south', 'east', 'west', 'up', 'down')}})
    return elements

SHAPES = {'mace': mace, 'sword': sword, 'helmet': helmet, 'chestplate': chest, 'leggings': legs,
          'boots': boots, 'pearl': pearl, 'totem': totem}
def pattern(im, style):
    for x in range(im.width):
        for y in range(im.height):
            r, g, b, a = im.getpixel((x, y))
            if not a or max(r, g, b) < 40:
                continue
            if style == 1 and (x + y) % 4 < 2:
                r, g, b = r // 2, g // 2, b // 2
            elif style == 2:
                t = (y % 16) / 20
                r, g, b = (int(v * (1 - t)) for v in (r, g, b))
            elif style == 3 and (x // 2 + y // 2) % 2:
                r, g, b = (200, 16, 30) if max(r, g, b) < 100 else (28, 28, 34)
            im.putpixel((x, y), (r, g, b, a))
    return im

for n in range(80):
    h = COLORS[n % 20]
    style = n // 20
    for kind, draw in SHAPES.items():
        name = f'{kind}_{n}'
        im = Image.new('RGBA', (16, 16))
        draw(ImageDraw.Draw(im), h, n)
        save(f'textures/item/{name}.png', pattern(outline(im), style))
        parent = 'item/handheld' if kind in ('sword', 'mace') else 'item/generated'
        model = {'parent': parent, 'textures': {'layer0': f'neonskins:item/{name}', 'particle': f'neonskins:item/{name}'}}
        if kind == 'sword':
            model['elements'] = voxels(pattern(outline(im), style))
            model['gui_light'] = 'front'
        elif kind == 'mace':
            model['elements'] = mace_voxels(Image.open(f'{ROOT}/textures/item/{name}.png').convert('RGBA'))
            model['gui_light'] = 'front'
        save(f'models/item/{name}.json', model)
        save(f'items/{name}.json', {'model': {'type': 'minecraft:model', 'model': f'neonskins:item/{name}'}})
    for layer in ('humanoid', 'humanoid_leggings'):
        save(f'textures/entity/equipment/{layer}/armor_{n}.png', pattern(worn(h, layer != 'humanoid'), style))
    save(f'equipment/armor_{n}.json', {'layers': {l: [{'texture': f'neonskins:armor_{n}'}]
                                                 for l in ('humanoid', 'humanoid_leggings')}})

# PvP-набор: короткие мечи, тёмная броня с яркой полоской, маленький тотем
ACCENTS = ['ff1f2d','d8121f','a80d18','7a0812','ff4a3d','c4002b','8f0024','e0e0e6']
DARK = '2b2b38'
for i, h in enumerate(ACCENTS):
    n = 128 + i
    for kind in SHAPES:
        name = f'{kind}_{n}'
        im = Image.new('RGBA', (16, 16))
        d = ImageDraw.Draw(im)
        if kind == 'sword':
            d.line((6,9,10,5), fill=c(DARK), width=2)
            d.line((6,8,11,3), fill=c(h))
            d.line((4,8,8,12), fill=c(h, .7))
            d.line((3,12,5,10), fill=c('55555f'))
        elif kind == 'totem':
            d.rectangle((7,5,8,6), fill=c(h))
            d.rectangle((5,8,10,8), fill=c(DARK))
            d.rectangle((6,7,9,10), fill=c(DARK))
            d.rectangle((7,8,8,9), fill=c(h))
        elif kind == 'pearl':
            pearl(d, h, n)
        else:
            SHAPES[kind](d, DARK, n)
            box = im.getbbox()
            for x in range(16):
                if im.getpixel((x, box[1]))[3]:
                    d.point((x, box[1]), fill=c(h))
        im = outline(im)
        save(f'textures/item/{name}.png', im)
        parent = 'item/handheld' if kind in ('sword', 'mace') else 'item/generated'
        model = {'parent': parent, 'textures': {'layer0': f'neonskins:item/{name}', 'particle': f'neonskins:item/{name}'}}
        if kind == 'sword':
            model['elements'] = voxels(im)
            model['gui_light'] = 'front'
        elif kind == 'mace':
            model['elements'] = mace_voxels(Image.open(f'{ROOT}/textures/item/{name}.png').convert('RGBA'))
            model['gui_light'] = 'front'
        save(f'models/item/{name}.json', model)
        save(f'items/{name}.json', {'model': {'type': 'minecraft:model', 'model': f'neonskins:item/{name}'}})
    for layer in ('humanoid', 'humanoid_leggings'):
        im = worn(DARK, layer != 'humanoid')
        d = ImageDraw.Draw(im)
        for y in ((20, 27) if layer == 'humanoid' else (27,)):
            for x in range(16, 40):
                if im.getpixel((x, y))[3]:
                    d.point((x, y), fill=c(h))
        if layer == 'humanoid':
            for x in range(32):
                if im.getpixel((x, 9))[3]:
                    d.point((x, 9), fill=c(h))
        save(f'textures/entity/equipment/{layer}/armor_{n}.png', im)
    save(f'equipment/armor_{n}.json', {'layers': {l: [{'texture': f'neonskins:armor_{n}'}]
                                                 for l in ('humanoid', 'humanoid_leggings')}})

# HD мечи
from PIL import Image, ImageDraw
def rgb(h,f=1.0): return tuple(min(255,int(int(h[i:i+2],16)*f)) for i in (0,2,4))+(255,)
# ширина клинка по шагам от гарды к острию: (слева-сверху, справа-снизу)
shapes={'long':lambda t:2.6, 'leaf':lambda t:1.6+2.2*max(0,1-abs(t-7)/5), 'heavy':lambda t:2.4+t*0.18,
        'notch':lambda t:2.8 if t%4 else 1.4, 'slim':lambda t:1.6, 'claw':lambda t:3.6-t*0.2}
def draw(shape,main,guard):
    n=32; im=Image.new('RGBA',(n,n))
    for x in range(n):
        for y in range(n):
            t=((x-10)+(21-y))/2; s=(x+y-31)/1.42
            if 0<=t<=19:
                w=shapes[shape](t)*min(1,(19.5-t)/4)
                if abs(s)<=w:
                    f=1.0
                    if s<-w+1.3: f=1.45
                    elif s>w-1.3: f=0.5
                    elif abs(s)<0.6: f=0.75
                    elif s<0: f=1.15
                    im.putpixel((x,y),rgb(main,f))
    d=ImageDraw.Draw(im)
    d.line((6,19,12,25),fill=rgb(guard,.6),width=3); d.line((6,18,13,25),fill=rgb(guard,1.2))
    d.line((4,27,8,23),fill=rgb('4a3226'),width=3); d.line((4,26,7,23),fill=rgb('8a6248'))
    d.ellipse((1,27,5,31),fill=rgb(guard)); d.point((2,28),fill=rgb('ffffff'))
    d.rectangle((9,21,10,22),fill=rgb(main,1.4))
    o=im.copy()
    for x in range(n):
        for y in range(n):
            if not im.getpixel((x,y))[3] and any(0<=x+a<n and 0<=y+b<n and im.getpixel((x+a,y+b))[3] for a,b in((1,0),(-1,0),(0,1),(0,-1))):
                o.putpixel((x,y),rgb('10121c'))
    return o

def katana_hd(main,guard):
    n=32; im=Image.new('RGBA',(n,n)); d=ImageDraw.Draw(im)
    pts=[(11,20),(16,15),(20,10),(24,6),(29,3)]
    d.line(pts,fill=rgb(main,.6),width=3); d.line([(x,y-1) for x,y in pts],fill=rgb(main,1.45)); d.line(pts,fill=rgb(main))
    d.ellipse((7,18,13,24),fill=rgb(guard)); d.ellipse((9,20,11,22),fill=rgb(guard,1.5))
    d.line((2,29,8,23),fill=rgb('23232e'),width=3)
    for k in range(3): d.point((3+2*k,28-2*k),fill=rgb(guard,1.4))
    o=im.copy()
    for x in range(n):
        for y in range(n):
            if not im.getpixel((x,y))[3] and any(0<=x+a<n and 0<=y+b<n and im.getpixel((x+a,y+b))[3] for a,b in((1,0),(-1,0),(0,1),(0,-1))):
                o.putpixel((x,y),rgb('10121c'))
    return o

COLS=[('d8121f','2a2a32'),('2e2e36','e0141f'),('8a0a16','3a3a42'),('e8e8f0','d8121f')]
NAMES_HD=list(shapes)+['katana']
for r,(m,g) in enumerate(COLS):
    for i,s in enumerate(NAMES_HD):
        n=136+r*7+i; name=f'sword_{n}'
        im=katana_hd(m,g) if s=='katana' else draw(s,m,g)
        els=[]
        for x in range(32):
            for y in range(32):
                p=im.getpixel((x,y))
                if p[3]:
                    t=1.0 if max(p[:3])<40 else 2.2
                    f={'uv':[x/2,y/2,x/2+.5,y/2+.5],'texture':'#layer0'}
                    els.append({'from':[x/2,(31-y)/2,8-t/2],'to':[x/2+.5,(32-y)/2,8+t/2],
                                'faces':{k:f for k in ('north','south','east','west','up','down')}})
        save(f'textures/item/{name}.png',im)
        save(f'models/item/{name}.json',{'parent':'item/handheld','gui_light':'front','elements':els,
             'textures':{'layer0':f'neonskins:item/{name}','particle':f'neonskins:item/{name}'}})
        save(f'items/{name}.json',{'model':{'type':'minecraft:model','model':f'neonskins:item/{name}'}})

# всё, что не красное и не чёрное, перекрашиваем
def red_black(p):
    r, g, b, a = p
    if not a or max(r, g, b) < 50 or min(r, g, b) > 150:
        return p
    if r > g * 1.6 and r > b * 1.4:
        return p
    if max(r, g, b) - min(r, g, b) > 60:
        v = max(r, g, b)
        return (v, v // 10, v // 8, a)
    v = (r + g + b) // 3 // 3
    return (v, v, v + 4, a)

for folder, _, names in os.walk(f'{ROOT}/textures'):
    for name in names:
        path = os.path.join(folder, name)
        im = Image.open(path).convert('RGBA')
        im.putdata([red_black(p) for p in im.getdata()])
        im.save(path)

# заготовки для своих текстур
for kind in ('sword', 'mace', 'pearl', 'totem'):
    name = f'custom_{kind}'
    im = Image.new('RGBA', (16, 16))
    SHAPES[kind](ImageDraw.Draw(im), 'e8e8f0', 0)
    save(f'textures/item/{name}.png', outline(im))
    parent = 'item/handheld' if kind in ('sword', 'mace') else 'item/generated'
    save(f'models/item/{name}.json', {'parent': parent, 'textures': {'layer0': f'neonskins:item/{name}'}})
    save(f'items/{name}.json', {'model': {'type': 'minecraft:model', 'model': f'neonskins:item/{name}'}})

# качество 8x / 32x / 64x
def scale2x(im):
    w, h = im.size
    src = im.load()
    out = Image.new('RGBA', (w*2, h*2))
    dst = out.load()
    for x in range(w):
        for y in range(h):
            p = src[x, y]
            a = src[x, y-1] if y else p
            b = src[x+1, y] if x < w-1 else p
            cc = src[x-1, y] if x else p
            d = src[x, y+1] if y < h-1 else p
            dst[2*x, 2*y] = a if cc == a and cc != d and a != b else p
            dst[2*x+1, 2*y] = b if a == b and a != cc and b != d else p
            dst[2*x, 2*y+1] = cc if d == cc and d != b and cc != a else p
            dst[2*x+1, 2*y+1] = d if b == d and b != a and d != cc else p
    return out

def shade(im):
    src = im.copy().load()
    dst = im.load()
    for x in range(im.width):
        for y in range(im.height):
            r, g, b, a = src[x, y]
            if not a or max(r, g, b) < 50:
                continue
            top = y == 0 or x == 0 or max(src[x-1, y-1][:3]) < 50
            low = x == im.width-1 or y == im.height-1 or max(src[x+1, y+1][:3]) < 50
            f = 1.25 if top else .7 if low else 1.0 - ((x*7 + y*13) % 5) * .03
            dst[x, y] = (min(255, int(r*f)), min(255, int(g*f)), min(255, int(b*f)), a)
    return im

def resize(im, size):
    if im.width > size:
        return im.resize((size, size), Image.NEAREST)
    if im.width < size:
        while im.width < size:
            im = scale2x(im)
        return shade(im)
    return im

for file in os.listdir(f'{ROOT}/models/item'):
    name = file[:-5]
    if name.startswith('custom_'):
        continue
    with open(f'{ROOT}/models/item/{file}') as f:
        model = json.load(f)
    base = Image.open(f'{ROOT}/textures/item/{name}.png').convert('RGBA')
    for size in (8, 32, 64):
        new = f'{name}_r{size}'
        save(f'textures/item/{new}.png', resize(base, size))
        model['textures'] = {'layer0': f'neonskins:item/{new}', 'particle': f'neonskins:item/{new}'}
        save(f'models/item/{new}.json', model)
        save(f'items/{new}.json', {'model': {'type': 'minecraft:model', 'model': f'neonskins:item/{new}'}})
