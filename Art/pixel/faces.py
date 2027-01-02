"""faces.py -> Resources/Textures/faces.png and faces_who.txt: a face for everybody, drawn pixel by pixel, sixteen by sixteen to a cell, a row to a person.

The people are models photographed very small, and a face five pixels wide is not a face. So the head is a model and the face on it is a drawing: the game lays it
over the head at the pixel between the eyes (Stance.Steady says which that is), and picks the cell by which way he looks and whether he is awake, blinking, talking or asleep.
Cells: 0 to us, 1 eyes shut, 2 talking, 3 to the left, 4 eyes shut, 5 talking, 6 asleep, 7 asleep to the left. (To the right is to the left, turned round.)
The pixel between the eyes is (7, 7) of every cell; for a head turned to the left it is the bridge of the nose.

A face is said in words (WHO, below): eyes, brows, nose, mouth, beard, and what else there is to see. Skin, hair and beard come from the people's own list (Cast.cs).

  python3 faces.py [sheet.png]      (with a name: a big sheet of all of them as well, for looking at)"""
import os, re, sys
import numpy as np
from PIL import Image, ImageDraw
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CAST = [f'{ROOT}/Assets/Wakefire/Scripts/Actors/{n}.cs' for n in ('Cast', 'Neighbours')]
OUT = f'{ROOT}/Assets/Wakefire/Resources/Textures'
# How big a head is now beside the one these faces were laid out for (3.1.11's, nine pixels across): the game's ModelDefs.Size x ModelDefs.Heads. A smaller head
# gets the same face drawn in towards the pixel between the eyes. WHOLE: those whose heads were left as they were (the seven fights are kept).
HEADS = 1.0
WHOLE = {'king'}

WHO = {
    # the Lower Town and the square
    'baker': 'eyes=tall brows=soft nose=small mouth=smile blush chin',
    'potter': 'eyes=narrow brows=bushy nose=big mouth=line beard=short lines',
    'oracle': 'eyes=kohl brows=thin nose=small mouth=lips gem lashes',
    'fisher': 'eyes=narrow brows=flat nose=long mouth=smirk beard=full',
    'priest': 'eyes=kohl brows=stern nose=long mouth=line beard=curled gem',
    'sleeper_a': 'eyes=tall brows=mono nose=small mouth=grin',
    'sleeper_b': 'eyes=dot brows=angry nose=broken mouth=frown beard=full',
    'sleeper_c': 'eyes=wide brows=raised nose=small mouth=open',
    'captain_child': 'eyes=none nose=small mouth=grin freckles',
    'gran': 'eyes=happy nose=big mouth=toothless lines blush',
    'belu': 'eyes=tall brows=raised nose=red mouth=smile beard=long lines',
    'poet': 'eyes=kohl brows=one nose=long mouth=smirk beard=thin',
    'herald': 'eyes=tall brows=raised nose=up mouth=open beard=curled',
    'servant': 'eyes=tall brows=sad nose=long mouth=line',
    # the dead at home, and the thieves
    'namtar': 'eyes=kohl brows=flat nose=long mouth=frown beard=short lines',
    't_sweeper': 'eyes=tall brows=flat nose=small mouth=pout blush',
    't_shepherd': 'eyes=narrow brows=bushy nose=big mouth=smile beard=full lines',
    't_proud': 'eyes=kohl brows=raised nose=up mouth=frown beard=curled',
    't_wife': 'eyes=narrow brows=angry nose=small mouth=frown lashes',
    't_husband': 'eyes=tall brows=sad nose=red mouth=pout beard=short',
    't_rich': 'eyes=dot brows=raised nose=small mouth=smile beard=curled chin blush',
    't_knocker': 'eyes=wide brows=raised nose=long mouth=open',
    't_scribe': 'eyes=narrow brows=flat nose=long mouth=line beard=goatee lines',
    't_listener': 'eyes=happy brows=raised nose=small mouth=smile lines',
    't_watchman': 'eyes=tired brows=bushy nose=big mouth=line beard=walrus',
    'robber': 'eyes=narrow brows=angry mask',
    'robber_b': 'eyes=tall brows=angry nose=broken mouth=smirk beard=stubble scar',
    'shade': 'eyes=hollow',
    'king': 'eyes=kohl brows=angry nose=long mouth=frown beard=curled',
    # the harbour
    'nabu': 'eyes=tired brows=mono nose=big mouth=frown beard=curled chin',
    'ziru': 'eyes=patch brows=bushy nose=broken mouth=smirk beard=full lines',
    'dudu': 'eyes=dot brows=mono nose=broken mouth=frown beard=fork',
    'urkesh': 'eyes=tall brows=bushy nose=big mouth=smile beard=full',
    'docker_a': 'eyes=tall brows=flat nose=broken mouth=teeth',
    'docker_b': 'eyes=tired brows=soft nose=big mouth=line beard=full',
    'customs': 'eyes=narrow brows=one nose=long mouth=frown beard=goatee',
    'ropewalker': 'eyes=dot brows=soft nose=long mouth=whistle beard=stubble freckles',
    'sailor': 'eyes=narrow brows=flat nose=small mouth=gold ring',
    'keeper': 'eyes=wide brows=bushy nose=big mouth=line beard=long lines',
    'fishwife': 'eyes=tall brows=angry nose=small mouth=shout blush',
    'pr_master': 'eyes=kohl brows=one nose=long mouth=line beard=curled lines',
    'pr_mate': 'eyes=tall brows=angry nose=broken mouth=frown beard=full scar ring',
    'pr_cook': 'eyes=happy brows=raised nose=red mouth=grin blush chin',
    'master': 'eyes=tall brows=soft nose=big mouth=smile beard=walrus blush',
    'weigher': 'eyes=wink brows=one nose=long mouth=line',
    'merchant': 'eyes=kohl brows=raised nose=big mouth=gold beard=curled ring',
    'landlady': 'eyes=tall brows=one nose=small mouth=smirk lashes ring blush',
    'wrestler_a': 'eyes=dot brows=angry nose=broken mouth=frown beard=fork',
    'wrestler_b': 'eyes=tall brows=mono nose=broken mouth=teeth beard=stubble scar',
    'teller': 'eyes=wide brows=raised nose=long mouth=open beard=long lines',
    'shipboy': 'eyes=wide brows=raised nose=small mouth=grin freckles',
    'sailmaker': 'eyes=narrow brows=soft nose=small mouth=thread lashes',
    # with a dress of their own
    'raindancer': 'eyes=kohl brows=flat nose=small mouth=line paint',
    'thurifer': 'eyes=tall brows=angry',
    'medusa': 'eyes=snake brows=thin nose=small mouth=lips lashes',
    # the neighbours: who used to go about in somebody else's looks
    'kuri': 'eyes=wide brows=raised nose=big mouth=grin beard=full',
    'hadad': 'eyes=kohl brows=flat nose=long mouth=line',
    'bunk': 'eyes=tired brows=sad nose=big mouth=open',
    'prisoner': 'eyes=wide brows=bushy nose=long mouth=grin beard=long lines',
    'ilubani': 'eyes=narrow brows=stern nose=big mouth=line beard=curled ring',
    'footman': 'eyes=tall brows=raised nose=up mouth=frown',
    'belit': 'eyes=kohl brows=one nose=small mouth=lips lashes ring gem',
    'schoolmaster': 'eyes=narrow brows=angry nose=long mouth=frown beard=goatee lines',
    'lampseller': 'eyes=wide brows=bushy nose=big mouth=smile beard=short lines',
    'figman': 'eyes=tall brows=raised nose=big mouth=shout beard=stubble',
    'ilta': 'eyes=tired brows=sad nose=small mouth=line lines',
    'urbau': 'eyes=dot brows=raised nose=long mouth=whistle',
    'granny': 'eyes=happy brows=soft nose=big mouth=line lines blush',
    'flourboy': 'eyes=wide brows=raised nose=small mouth=open',
    'alewife': 'eyes=tall brows=one nose=small mouth=grin blush ring',
    'drinker_a': 'eyes=happy brows=sad nose=red mouth=open beard=full blush',
    'drinker_b': 'eyes=kohl brows=angry nose=small mouth=shout',
    'roof_drinker': 'eyes=happy brows=raised nose=long mouth=smile beard=short',
    'potboy': 'eyes=tall brows=sad nose=small mouth=teeth freckles',
    'sister_a': 'eyes=narrow brows=angry nose=long mouth=frown lines',
    'sister_b': 'eyes=narrow brows=angry nose=small mouth=frown blush',
    'clerk': 'eyes=tired brows=sad nose=long mouth=line print',
    'taxman': 'eyes=kohl brows=one nose=big mouth=smirk beard=thin',
    'client': 'eyes=wide brows=sad nose=small mouth=frown',
    'oldfisher': 'eyes=narrow brows=bushy nose=big mouth=smile beard=long lines',
    'lover': 'eyes=kohl brows=soft nose=small mouth=lips beard=thin',
    'son': 'eyes=tall brows=angry nose=small mouth=grin',
    'daughter': 'eyes=wide brows=one nose=small mouth=smirk lashes',
    'boy_a': 'eyes=tall brows=raised nose=small mouth=smirk freckles',
    'boy_b': 'eyes=tired brows=soft nose=small mouth=open',
    'boy_c': 'eyes=wide brows=sad nose=up mouth=line freckles',
    'pr_lookout': 'eyes=wide brows=raised nose=up mouth=open freckles',
    # in a helm that is open at the front
    'captain': 'eyes=tall brows=angry nose=big mouth=line beard=walrus scar',
    'general_a': 'eyes=tall brows=angry nose=big mouth=frown beard=walrus lines',
    'general_b': 'eyes=narrow brows=one nose=long mouth=smirk beard=goatee lines',
}
OWN = {'raindancer': ((.72, .48, .32), (.12, .09, .08), (.12, .09, .08)), 'thurifer': ((.72, .48, .32), (.14, .10, .10), (.14, .10, .10)), 'medusa': ((.58, .68, .54), (.10, .20, .14), (.10, .20, .14)),
       'captain': ((.82, .57, .41), (.33, .19, .12), (.40, .24, .15)), 'general_a': ((.82, .58, .42), (.90, .90, .92), (.90, .90, .92)), 'general_b': ((.72, .48, .32), (.74, .73, .76), (.74, .73, .76))}


def people():
    """Skin, hair and beard of everybody, out of the game's own list."""
    s = ''.join(open(p, encoding='utf-8').read() for p in CAST); s = re.sub(r'Add\("(\w+)", new Folk \{(.*?)\}, new Way', r'{ "\1", new Folk {\2} },', s).replace('= C(', '= new Color('); named = {'Warm': (.82, .58, .42), 'Tan': (.72, .48, .32), 'Deep': (.50, .32, .22)}; P = dict(OWN)
    for m in re.finditer(r'\{ "(\w+)", new Folk \{(.*?)\} \},', s):
        def col(k, d):
            q = re.search(r'\b' + k + r' = (?:(Warm|Tan|Deep)|new Color\(([^)]*)\))', m.group(2))
            if not q: return d
            return named[q.group(1)] if q.group(1) else tuple(float(v.strip().rstrip('f')) for v in q.group(2).split(',')[:3])
        P[m.group(1)] = (col('skin', (.80, .56, .40)), col('hair', (.20, .13, .09)), col('beardColour', (.20, .13, .09)))
    return P


def squeeze(v, s):
    """A column or a row of the cell, drawn in towards the pixel between the eyes (7) for a head of that size; what was off the middle stays off it."""
    d = v - 7; a = abs(d); b = int(a * s + 0.5)
    if a >= 1 and b < 1: b = 1
    return 7 + (b if d > 0 else -b)


class Cell:
    def __init__(self, s=1.0): self.a = np.zeros((16, 16, 4), np.uint8); self.s = s
    def put(self, pts, c):
        for (x, y) in pts:
            if self.s < 0.999: x, y = squeeze(x, self.s), squeeze(y, self.s)
            if 0 <= x < 16 and 0 <= y < 16: self.a[y, x] = (*[int(round(min(1, max(0, v)) * 255)) for v in c], 255)
    def both(self, pts, c): self.put(pts, c); self.put([(14 - x, y) for (x, y) in pts], c)      # (and the same on the other side of the nose)


def mix(a, b, k): return tuple(p + (q - p) * k for p, q in zip(a, b))
def mul(a, k): return tuple(v * k for v in a)


def face(words, skin, hair, beard, size=1.0):
    W = dict(w.split('=') if '=' in w else (w, True) for w in words.split())
    ink, shade, deep, lit = (.09, .06, .08), mul(skin, .74), mul(skin, .50), mix(mul(skin, 1.14), (1, .95, .85), .18)
    blush, red, white, gold = mix(skin, (.88, .30, .28), .42), (.52, .13, .13), (.97, .95, .90), (.98, .80, .30)
    brow = beard if W.get('beard') and sum(beard) > sum(hair) else hair
    if sum(brow) > sum(skin) * 1.02 and sum(brow) < sum(skin) * 1.25: brow = mul(brow, .72)
    bl, bd, bh = mix(beard, (1, 1, 1), .16), mul(beard, .66), beard
    eyes, brows, nose, mouth, hairy = (W.get(k, '') for k in ('eyes', 'brows', 'nose', 'mouth', 'beard'))
    out = []
    for cell in range(8):
        c = Cell(size); side = cell in (3, 4, 5, 7); shut = cell in (1, 4, 6, 7); talk = cell in (2, 5); sleep = cell in (6, 7)
        if not side:
            # ---- beard first, the face goes over it
            if hairy == 'full': c.both([(4, 9), (4, 10), (4, 11), (5, 11), (5, 12), (6, 12), (7, 12), (6, 13), (7, 13), (5, 10)], bh); c.both([(5, 12), (6, 13)], bd); c.both([(5, 10)], bl)
            if hairy == 'short': c.both([(4, 10), (4, 11), (5, 11), (5, 12), (6, 12), (7, 12)], bh); c.both([(5, 12)], bd)
            if hairy in ('long', 'curled'):
                c.both([(x, y) for y in range(10, 16) for x in range(4 if y < 13 else 5, 8)] + [(4, 9)], bh)
                if hairy == 'curled': c.both([(x, y) for y in (11, 13, 15) for x in range(4 if y < 13 else 5, 8) if (x + y // 2) % 2 == 0], bd); c.both([(x, y) for y in (12, 14) for x in range(5, 8) if (x + y // 2) % 2 == 0], bl)
                else: c.both([(5, 13), (6, 14), (5, 15), (7, 15)], bd); c.both([(6, 12), (7, 13)], bl)
            if hairy == 'fork': c.both([(4, 10), (4, 11), (5, 11), (5, 12), (6, 12), (5, 13), (5, 14), (6, 13)], bh); c.both([(5, 14), (6, 13)], bd)
            if hairy == 'goatee': c.both([(6, 12), (7, 12), (7, 13), (7, 14)], bh); c.put([(7, 14)], bd)
            if hairy == 'walrus': c.both([(4, 11), (4, 10), (5, 10), (6, 10), (7, 10), (5, 11), (4, 12)], bh); c.both([(5, 11), (4, 12)], bd); c.both([(6, 10)], bl)
            if hairy == 'thin': c.both([(5, 10), (6, 10)], bh); c.put([(7, 12)], bh)
            if hairy == 'stubble': c.both([(4, 10), (5, 11), (6, 12), (4, 12), (7, 12 + 1)], mix(skin, beard, .55))
            # ---- eyes
            if sleep and eyes not in ('hollow', 'none', 'snake'): c.both([(4, 8), (5, 9), (6, 8)], ink)
            elif shut and eyes not in ('none',): c.both([(4, 8), (5, 8), (6, 8)], ink)
            elif eyes == 'tall': c.both([(5, 7), (5, 8)], ink)
            elif eyes == 'kohl': c.both([(5, 7), (5, 8), (4, 7), (3, 6)], ink)
            elif eyes == 'dot': c.both([(5, 8)], ink)
            elif eyes == 'narrow': c.both([(4, 8), (5, 8)], ink); c.both([(4, 7), (5, 7)], shade)
            elif eyes == 'happy': c.both([(4, 8), (5, 7), (6, 8)], ink)
            elif eyes == 'wide': c.both([(4, 7), (4, 8), (5, 7), (5, 8)], white); c.both([(5, 7), (5, 8)], ink)
            elif eyes == 'tired': c.both([(5, 8), (4, 8)], ink); c.both([(4, 7), (5, 7)], mul(skin, .62)); c.both([(4, 9), (5, 9)], shade)
            elif eyes == 'wink': c.put([(5, 7), (5, 8)], ink); c.put([(8, 8), (9, 8), (10, 8)], ink)
            elif eyes == 'patch':
                c.put([(9, 7), (9, 8)], ink); c.put([(4, 7), (5, 7), (6, 7), (4, 8), (5, 8), (6, 8), (5, 9)], ink); c.put([(7, 6), (8, 5), (9, 4), (10, 3), (3, 8)], (.20, .13, .10))
            elif eyes == 'hollow': c.both([(4, 7), (5, 7), (4, 8), (5, 8), (4, 9)], ink); c.both([(5, 8)], (.62, .92, 1.0))
            elif eyes == 'snake': c.both([(4, 7), (5, 7), (4, 8), (5, 8)], (.80, .95, .45)); c.both([(5, 7), (5, 8)], ink)
            if sum(skin) < 1.25 and not shut and not sleep:
                if eyes in ('tall', 'dot'): c.both([(4, 8)], white)
                elif eyes == 'narrow': c.both([(4, 8)], mix(white, skin, .25)); c.both([(5, 8)], ink)
                elif eyes == 'tired': c.both([(4, 8)], mix(white, skin, .30))
            if eyes == 'patch' and shut: c.put([(4, 7), (5, 7), (6, 7), (4, 8), (5, 8), (6, 8), (5, 9)], ink); c.put([(7, 6), (8, 5), (9, 4), (10, 3), (3, 8)], (.20, .13, .10))
            if W.get('lashes'): c.both([(3, 7) if not shut else (3, 9)], ink)
            if W.get('scar'): c.put([(10, 5), (10, 6), (9, 9), (9, 10)], lit)
            if W.get('print'): c.put([(10, 9), (9, 10), (11, 10), (10, 11)], mix(skin, (.42, .27, .17), .6))      # (the tablet he slept on)
            # ---- brows
            up = -1 if talk else 0
            B = {'soft': [(4, 5), (5, 5)], 'thin': [(4, 5), (5, 5), (6, 5)], 'flat': [(4, 6), (5, 6), (6, 6)], 'bushy': [(3, 6), (4, 5), (5, 5), (6, 5), (4, 6), (5, 6), (6, 6)], 'stern': [(4, 5), (5, 5), (6, 6)],
                 'angry': [(3, 5), (4, 5), (5, 6), (6, 6)], 'sad': [(4, 6), (5, 5), (6, 5)], 'raised': [(4, 4), (5, 4), (6, 4)], 'mono': [(4, 6), (5, 6), (6, 6), (7, 6)]}
            if brows == 'one': c.put([(4, 6), (5, 6), (6, 6)], brow); c.put([(8, 4), (9, 4), (10, 4 + 1)], brow)
            elif brows: c.both([(x, y + (up if brows not in ('bushy', 'mono') else 0)) for x, y in B[brows]], brow)
            # ---- nose
            if nose == 'small': c.put([(7, 9)], shade)
            elif nose == 'long': c.put([(7, 7), (7, 8)], lit); c.put([(8, 7), (8, 8), (7, 9)], shade)
            elif nose == 'big': c.put([(7, 7), (6, 8), (7, 8)], lit); c.put([(8, 7), (8, 8), (6, 9), (7, 9), (8, 9)], shade)
            elif nose == 'red': c.put([(6, 9), (7, 9), (8, 9), (7, 8)], blush); c.put([(7, 9)], mix(skin, (.90, .22, .20), .62))
            elif nose == 'broken': c.put([(7, 8), (6, 9)], shade); c.put([(7, 9), (8, 9)], deep)
            elif nose == 'up': c.put([(7, 8)], lit); c.both([(6, 9)], deep)
            # ---- mouth
            low = 11
            up1 = low - 1                       # (two rows of mouth begin a row higher: there is a chin under them)
            if sleep and not W.get('mask'): c.put([(7, up1), (8, up1)], red); c.put([(7, low)], mul(red, .7))
            elif talk and not W.get('mask') and eyes != 'hollow': c.put([(6, up1), (7, up1), (8, up1), (6, low), (7, low), (8, low)], red); c.put([(6, up1), (7, up1), (8, up1)], white if mouth in ('teeth', 'gold', 'shout') else mul(red, .7))
            elif mouth == 'line': c.put([(6, low), (7, low), (8, low)], deep)
            elif mouth == 'smile': c.put([(5, low - 1), (9, low - 1), (6, low), (7, low), (8, low)], deep)
            elif mouth == 'grin': c.put([(6, low - 1), (7, low - 1), (8, low - 1)], white); c.put([(5, low - 1), (9, low - 1), (6, low), (7, low), (8, low)], deep)
            elif mouth in ('teeth', 'gold'):
                c.put([(6, low), (7, low), (8, low)], deep); c.put([(5, up1), (6, up1), (7, up1), (8, up1), (9, up1)], white)
                if mouth == 'gold': c.put([(8, up1)], gold)
            elif mouth == 'frown': c.put([(5, low + 1), (9, low + 1), (6, low), (7, low), (8, low)], deep)
            elif mouth == 'smirk': c.put([(5, low), (6, low), (7, low), (8, low), (9, low - 1)], deep)
            elif mouth == 'pout': c.put([(6, low), (7, low), (8, low)], mix(skin, (.80, .24, .24), .55)); c.put([(7, low + 1)], shade)
            elif mouth == 'lips': c.put([(6, low), (7, low), (8, low)], (.66, .14, .20)); c.put([(7, low + 1)], (.50, .10, .16))
            elif mouth == 'open': c.put([(6, up1), (7, up1), (8, up1), (6, low), (7, low), (8, low)], red); c.put([(6, up1), (7, up1), (8, up1)], mul(red, .7))
            elif mouth == 'shout': c.put([(5, up1), (6, up1), (7, up1), (8, up1), (9, up1)], white); c.put([(5, low), (6, low), (7, low), (8, low), (9, low), (6, low + 1), (7, low + 1), (8, low + 1)], red)
            elif mouth == 'whistle': c.put([(7, low)], ink); c.put([(6, low), (8, low), (7, low + 1), (7, low - 1)], mix(skin, (.80, .24, .24), .45))
            elif mouth == 'toothless': c.put([(5, low - 1), (9, low - 1)], deep); c.put([(6, low), (7, low), (8, low)], red); c.put([(8, low)], white)
            elif mouth == 'thread': c.put([(6, low), (7, low), (8, low)], deep); c.put([(9, low + 1), (10, low + 2), (10, low + 3)], white)
            # ---- and what else there is to see
            if W.get('blush'): c.both([(4, 10)], blush)
            if W.get('freckles'): c.both([(4, 9), (5, 10), (6, 9)], shade)
            if W.get('lines'): c.both([(3, 9)], shade); c.put([(6, 3), (7, 3), (8, 3)], shade)
            if W.get('chin'): c.put([(5, 13), (6, 14), (7, 14), (8, 14), (9, 13)] if hairy == '' else [], shade)
            if W.get('gem'): c.put([(7, 4)], (.22, .42, .95)); c.put([(7, 3)], gold)
            if W.get('ring'): c.both([(2, 10), (2, 11)], gold)
            if W.get('paint'): c.both([(4, 9), (3, 9), (4, 10)], (.24, .44, .86)); c.put([(7, 3), (7, 4), (7, 5)], (.24, .44, .86))
            if W.get('mask'): c.both([(x, y) for y in range(9, 14) for x in range(3 if y < 12 else 4, 8)], (.17, .15, .19)); c.both([(5, 11), (6, 12)], (.27, .24, .29))
        else:
            # ---- turned to the left: the bridge of the nose is at 7, his ear is a good way to the right
            if hairy in ('full', 'short', 'fork'): c.put([(8, 12), (9, 12), (10, 12), (11, 12), (9, 13), (10, 13), (11, 11), (12, 11), (12, 10), (8, 11) if hairy != 'short' else (9, 12)], bh); c.put([(10, 13), (11, 12)], bd)
            if hairy in ('long', 'curled'):
                c.put([(x, y) for y in range(11, 16) for x in range(7, 11 if y > 12 else 13)] + [(12, 10)], bh)
                c.put([(x, y) for y in (12, 14) for x in range(7, 11) if (x + y // 2) % 2 == 0], bd); c.put([(x, 13) for x in (8, 10)], bl)
            if hairy == 'goatee': c.put([(8, 12), (9, 12), (8, 13), (7, 13), (7, 14)], bh)
            if hairy == 'walrus': c.put([(7, 10), (8, 10), (9, 10), (10, 10), (10, 11), (9, 11)], bh); c.put([(10, 11)], bd)
            if hairy == 'thin': c.put([(7, 10), (8, 10), (9, 10), (8, 12)], bh)
            if hairy == 'stubble': c.put([(8, 12), (10, 12), (11, 11), (9, 13)], mix(skin, beard, .55))
            if sleep and eyes not in ('hollow', 'none', 'snake'): c.put([(8, 8), (9, 9), (10, 8)], ink)
            elif shut and eyes != 'none': c.put([(8, 8), (9, 8), (10, 8)], ink)
            elif eyes in ('tall', 'dot', 'wink'): c.put([(9, 7), (9, 8)] if eyes != 'dot' else [(9, 8)], ink)
            elif eyes == 'kohl': c.put([(9, 7), (9, 8), (10, 7), (11, 6)], ink)
            elif eyes == 'narrow': c.put([(9, 8), (10, 8)], ink); c.put([(9, 7), (10, 7)], shade); c.put([(10, 8)] if sum(skin) < 1.25 else [], mix(white, skin, .25))
            elif eyes == 'happy': c.put([(8, 8), (9, 7), (10, 8)], ink)
            elif eyes == 'wide': c.put([(10, 7), (10, 8)], white); c.put([(9, 7), (9, 8)], ink)
            elif eyes == 'tired': c.put([(9, 8), (10, 8)], ink); c.put([(9, 7), (10, 7)], mul(skin, .62)); c.put([(10, 9)], shade)
            elif eyes == 'patch': c.put([(8, 7), (9, 7), (10, 7), (8, 8), (9, 8), (10, 8), (9, 9)], ink); c.put([(11, 6), (12, 5)], (.20, .13, .10))
            elif eyes == 'hollow': c.put([(8, 7), (9, 7), (8, 8), (9, 8), (9, 9)], ink); c.put([(9, 8)], (.62, .92, 1.0))
            elif eyes == 'snake': c.put([(10, 7), (10, 8), (9, 7), (9, 8)], (.80, .95, .45)); c.put([(9, 7), (9, 8)], ink)
            if W.get('scar'): c.put([(10, 5), (10, 6), (10, 9), (10, 10)], lit)
            B = {'soft': [(9, 5), (10, 5)], 'thin': [(8, 5), (9, 5), (10, 5)], 'flat': [(8, 6), (9, 6), (10, 6)], 'bushy': [(8, 5), (9, 5), (10, 5), (8, 6), (9, 6), (10, 6), (7, 6)], 'stern': [(8, 6), (9, 5), (10, 5)],
                 'angry': [(8, 6), (9, 6), (10, 5), (11, 5)], 'sad': [(8, 5), (9, 5), (10, 6)], 'raised': [(8, 4), (9, 4), (10, 4)], 'mono': [(7, 6), (8, 6), (9, 6), (10, 6)], 'one': [(8, 4), (9, 4), (10, 5)]}
            if brows: c.put(B[brows], brow)
            if nose in ('long', 'big', 'red', 'up'): c.put([(7, 9), (7, 8)], blush if nose == 'red' else lit); c.put([(7, 10)] if hairy != 'walrus' else [], shade)
            elif nose in ('small', 'broken'): c.put([(7, 9)], shade if nose == 'small' else deep)
            low = 11
            if W.get('mask'): c.put([(x, y) for y in range(9, 14) for x in range(7, 13)], (.17, .15, .19)); c.put([(9, 11), (11, 12)], (.27, .24, .29))
            elif sleep: c.put([(7, low), (8, low)], red)
            elif eyes == 'hollow': pass
            elif talk or mouth in ('open', 'shout'): c.put([(7, low), (8, low), (9, low), (7, low + 1), (8, low + 1)], red); c.put([(7, low), (8, low), (9, low)], white if mouth in ('teeth', 'gold', 'shout') else mul(red, .7))
            elif mouth in ('smile', 'smirk', 'grin', 'toothless'): c.put([(7, low), (8, low), (9, low), (10, low - 1)], deep); c.put([(8, low - 1), (9, low - 1)] if mouth == 'grin' else [], white)
            elif mouth in ('teeth', 'gold'): c.put([(7, low), (8, low), (9, low)], white); c.put([(7, low + 1), (8, low + 1), (9, low + 1), (10, low - 1)], deep)
            elif mouth == 'frown': c.put([(7, low), (8, low), (9, low), (10, low + 1)], deep)
            elif mouth in ('lips', 'pout'): c.put([(7, low), (8, low)], (.66, .14, .20) if mouth == 'lips' else mix(skin, (.80, .24, .24), .55))
            elif mouth: c.put([(7, low), (8, low), (9, low)], deep)
            if W.get('blush'): c.put([(11, 10)], blush)
            if W.get('freckles'): c.put([(9, 10), (11, 9), (10, 10)], shade)
            if W.get('ring'): c.put([(13, 10), (13, 11)], gold)
            if W.get('paint'): c.put([(9, 9), (10, 9), (11, 9)], (.24, .44, .86))
        out.append(c.a)
    return out


def main():
    # (--heads 0.68 --name faces_try2: the same faces for another size of head, under another name, for looking at)
    args = sys.argv[1:]; heads, name = HEADS, 'faces'
    if '--heads' in args: i = args.index('--heads'); heads = float(args[i + 1]); del args[i:i + 2]
    if '--name' in args: i = args.index('--name'); name = args[i + 1]; del args[i:i + 2]
    P = people(); names = [n for n in WHO if n in P]; miss = [n for n in WHO if n not in P]
    S = np.zeros((16 * len(names), 16 * 8, 4), np.uint8)
    for r, n in enumerate(names):
        for k, a in enumerate(face(WHO[n], *P[n], size=1.0 if n in WHOLE else heads)): S[r * 16:r * 16 + 16, k * 16:k * 16 + 16] = a
    os.makedirs(OUT, exist_ok=True); Image.fromarray(S).save(f'{OUT}/{name}.png')
    if name == 'faces': open(f'{OUT}/faces_who.txt', 'w').write('\n'.join(names) + '\n')
    print(len(names), 'faces', S.shape, 'nobody of that name:', miss)
    if args:
        z = 6; cols = 9; cw, ch = 16 * z * 2 + 8, 16 * z + 16; R = Image.new('RGB', (cols * cw, ((len(names) + cols - 1) // cols) * ch), (70, 74, 96)); D = ImageDraw.Draw(R)
        for i, n in enumerate(names):
            skin = P[n][0]; x, y = (i % cols) * cw, (i // cols) * ch
            for k, cell in enumerate((0, 3)):
                b = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.ellipse((3, 2, 11, 13) if cell == 0 else (6, 2, 14, 13), fill=tuple(int(v * 255) for v in skin) + (255,))
                f = Image.fromarray(S[i * 16:i * 16 + 16, cell * 16:cell * 16 + 16]); b.alpha_composite(f); b = b.resize((16 * z, 16 * z), 0); R.paste(b, (x + k * 16 * z, y), b)
            D.text((x + 4, y + 16 * z + 2), n, fill=(255, 255, 200))
        D.text((4, 2), 'INTERNAL TEST', fill=(255, 255, 0)); R.save(args[0]); print(R.size)


if __name__ == '__main__':
    main()
