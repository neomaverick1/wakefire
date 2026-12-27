"""The small things the weather needs a picture of: prints in the snow, breath, powder off a drift, smoke, the crown a foot throws up in a
puddle. Each drawn by hand a pixel at a time, or let out of a noise so that no two edges of a cloud are the same.

  python3 weather_bits.py      writes Objects/print_*.png, breath_*.png, powder_*.png, smoke_*.png, crown_*.png"""
import numpy as np
from PIL import Image
from forge import hexes, fbm, hash2
from mapkit import RES

SNOW = hexes('#2f3c62', '#475a86', '#677ca6', '#8b9ec2', '#b0c0dc', '#d4e0f1', '#f5f9ff')


def write(name, rgba): Image.fromarray(rgba.astype(np.uint8)).save(f'{RES}/Objects/{name}.png')


def grid(rows, key):
    H, W = len(rows), len(rows[0]); a = np.zeros((H, W, 4))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in key: a[y, x] = key[c]
    return a


def main():
    # a sandal: the hollow it made (dark, in the moon's shadow to the north-west), and the snow it pushed up to the south-east
    k = {'#': (*SNOW[0], 215), 'o': (*SNOW[1], 200), '.': (*SNOW[2], 130), '+': (*SNOW[6], 170), '-': (*SNOW[5], 120)}
    write('print_x', grid(['  ... ', ' ##oo#', ' #ooo-', '  ++++', '      ', '      '], k))
    write('print_y', grid(['  .   ', ' ##+  ', ' #o+  ', ' #o+  ', ' oo-  ', '  +   '], k))
    write('print_sx', grid(['      ', '  ##  ', '  oo+ ', '   +  ', '      ', '      '], k))
    write('print_sy', grid(['      ', '  #+  ', '  #o  ', '  o+  ', '      ', '      '], k))
    # clouds: a round of noise that opens, thins and breaks up
    def cloud(name, n, r0, r1, flat, tone, seed, solid, N=16):
        Y, X = np.mgrid[0:N, 0:N].astype(float)
        for f in range(n):
            k_ = f / (n - 1); r = r0 + (r1 - r0) * k_
            cx, cy = N / 2 - 0.5 + k_ * 0.8, N / 2 - 0.5 - k_ * 0.6
            d = np.hypot(X - cx, (Y - cy) * flat) / r + (fbm(X / 3.1 + f * 1.7, Y / 2.6 + seed, seed + f, 2) - 0.5) * (0.9 + 0.9 * k_)
            dens = np.clip((1.0 - d) * 1.9, 0, 1) * (1.0 - 0.45 * k_)
            a = np.round(dens * 4) / 4 * solid
            lit = np.clip(0.55 - (X - cx) * 0.05 - (Y - cy) * 0.10, 0, 1)
            # (tone 0: smoke, in greys, for the game to give its colour to)
            col = SNOW[np.clip(np.round(tone + lit * 2.2), 0, 6).astype(int)] if tone else np.repeat((150 + np.round(lit * 4) / 4 * 105)[..., None], 3, -1)
            write(f'{name}_{f}', np.dstack([col, a * 255]))
    cloud('breath', 5, 1.8, 5.8, 1.25, 4.6, 311, 0.85)
    cloud('powder', 4, 2.6, 6.8, 1.7, 4.4, 377, 0.95)
    cloud('smoke', 6, 2.2, 8.8, 1.05, 0, 401, 0.95, N=24)
    # the crown: a ring of water standing up round a foot, then coming down as drops
    W = {'#': (228, 240, 255, 235), 'o': (150, 178, 222, 215), '.': (86, 112, 160, 170)}
    C = [['', '', '', '', '', '', '', '', '', '     .o#o.', '      ...'],
         ['', '', '', '', '', '', '     #   #', '     o # o', '    .o   o.', '    .ooooo.', '     .....'],
         ['', '', '', '', '   #   #', '     #    #', '    o    o', '   o      o', '   .      .', '   .oo  oo.', '    ......'],
         ['', '', '   #     #', '', '  #    #   #', '', '   o      o', '  .        .', '  .        .', '   ..    ..', '     ....'],
         ['', '', '', '', '  .        .', '', ' o          o', '', '  .        .', '   ..    ..', '     ....']]
    for f, rows in enumerate(C): write(f'crown_{f}', grid([(r + ' ' * 16)[:16] for r in rows] + [' ' * 16] * (16 - len(rows)), W))
    print('prints, breath, powder, smoke, crowns')


if __name__ == '__main__': main()
