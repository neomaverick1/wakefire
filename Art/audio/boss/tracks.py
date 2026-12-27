"""The seven fights, and the seven ways in. Each has a tune, a beat and a band of its own, and all of it comes out of what the thing is:
fingers drumming under a bed; two generals who play a game of seven-eighths against each other; a herd that answers its horn; a sun that
is rolled uphill and falls down the other side; a crew hauling on a cable; a furnace on four legs; and a lullaby that is not let end."""
from score import Song, key

ALL = ['boss_bed', 'boss_piece', 'boss_herd', 'boss_roll', 'boss_bower', 'boss_bull', 'boss_king']


# ================================================================== the Underbed: D minor with a hole in it, 148
def boss_bed():
    s = Song('boss_bed', 148, 40, hall=1.9, wet=1.1, seed=11)
    RIFF = ["D3:.5' D3:.5' F3:.5' D3:.5' Ab3:.5^ G3:.5 F3:.5 Eb3:.5", "D3:.5' D3:.5' F3:.5' D3:.5' Bb3:.5^ A3:.5 Ab3:.5 F3:.5", "D3:.5' D3:.5' F3:.5' D3:.5' Ab3:.5^ G3:.5 F3:.5 Eb3:.5", "C#3:.5' C#3:.5' E3:.5' G3:.5' Bb3:.5^ A3:.5 G3:.5 E3:.5", "Eb3:.5' Eb3:.5' G3:.5' Eb3:.5' Bb3:.5^ A3:.5 Ab3:.5 F3:.5"]
    TUNE = "D4:3 Eb4:1 | D4:2 C4:1 Bb3:1 | Ab3:3 Bb3:1 | A3:4 | D4:3 F4:1 | Eb4:2 D4:1 C#4:1 | D4:2 Ab4:2^~ | A4:3 r:1"
    CRADLE = "D6:1.5 C#6:.5 D6:1 A5:1 | Bb5:1.5 A5:.5 F5:2 | G5:1.5 A5:.5 Bb5:1 C#6:1 | D6:3 r:1 | F6:1.5 E6:.5 D6:1 C#6:1 | D6:1 A5:1 F5:2 | E5:1 G5:1 Bb5:1 C#6:1 | D6:3 r:1"
    UNDER = ['D4 F4 A4', 'D4 F4 Bb4', 'E4 G4 Bb4', 'D4 F4 A4', 'F4 A4 D5', 'D4 F4 A4', 'E4 G4 C#5', 'D4 F4 A4']

    def fingers(b, side, v=.62):      # five of them, one after another, and a thumb
        for i, k in enumerate((520, 480, 455, 430, 350)): s.note('knock', b + i * .125, .2, float(k), v * (.7 + .1 * i), side * (.55 - .07 * i), tight=True)

    def creep(t, bars, v):            # the plucked bass that comes out along the floor
        for b in range(bars):
            for (o, k) in ((0, 'D2'), (1.5, 'D2'), (3, 'Eb2')) if b % 2 == 0 else ((0, 'D2'), (1.5, 'Ab2'), (2.5, 'G2'), (3, 'F2'), (3.5, 'Eb2')): s.note('gut', t + b * 4 + o, .9, k, v, -.1); s.note('dbass', t + b * 4 + o, .45, key(k) - 0, v * .55)

    def beat(t, bars, hard=1.0, open_=False):
        for b in range(bars):
            a = t + b * 4
            s.hits('taiko', a, 'X..x..x.', .82 * hard, k='B1'); s.hits('kick', a, 'x..x..x.', .70 * hard); s.hits('side', a, '..x...X.', .52 * hard, pan=.1); s.hits('tek', a, '.oxo.oxo', .34 * hard, pan=.35); s.hits('gourd', a, 'xoxoxoxo' * 2, .22 * hard, .25, pan=-.4)
            if b % 4 == 3: s.roll('taiko', a + 3, 1, 'D2', .45, .95, .25, -.2)
        if open_: s.note('crash', t, 4, None, .55, .3); s.note('boom', t, 2, None, .7)

    # A: it is only the wood, settling
    creep(0, 8, .78)
    for b in range(8):
        fingers(b * 4 + 2.0, -1 if b % 2 else 1); s.hits('knock', b * 4, 'x.....x.' if b % 2 else 'x...x...', .5, k=300.0, pan=.2 if b % 2 else -.2)
        if b > 1: s.line('spic', b * 4, "D4:.5 Eb4:.5 D4:.5 F4:.5 Eb4:.5 D4:.5 C#4:.5 D4:.5" if b % 2 == 0 else "D4:.5 Eb4:.5 F4:.5 Ab4:.5 G4:.5 F4:.5 Eb4:.5 C#4:.5", .40 + .05 * b, pan=.25)
        if b > 3: s.hits('taiko', b * 4, 'x..x..x.', .45 + .05 * b, k='B1'); s.hits('gourd', b * 4, 'xoxoxoxo', .2, pan=-.4)
    s.note('creak', 9.0, 1.6, 520.0, .5, .5); s.note('creak', 21.0, 1.9, 430.0, .55, -.5); s.note('duduk', 16, 7.5, 'D3', .5, -.3); s.note('duduk', 24, 3.8, 'Eb3', .55, -.3, a=-1.0, b=.25); s.note('duduk', 28, 3.6, 'C#3', .6, -.3, a=2.0, b=.25)
    s.note('riser', 28, 4, 'D1', .55); s.roll('side', 30, 2, None, .2, .75, .125)
    # B: it is not
    for r in range(2):
        t = 32 + r * 16
        for b, i in enumerate((0, 4 if r else 1, 2, 3)): s.line('bite', t + b * 4, RIFF[i], .80, pan=.12); s.line('bass', t + b * 4, RIFF[i], .82, up=-12); s.line('dbass', t + b * 4, RIFF[i], .62, up=-12)
        beat(t, 4, 1.0, r == 0)
    s.line('tbn', 32, TUNE, .78, pan=.15); s.line('horn', 32, TUNE, .66, pan=-.25)
    for i, (b, ks) in enumerate(((3, 'A2 E3 A3 C#4'), (7, 'A2 E3 G3 C#4'))): s.chord('tbn', 32 + b * 4, .4, ks, .9); s.chord('tbn', 32 + b * 4 + 1.5, .4, ks, .95); s.chord('tpt', 32 + b * 4 + 1.5, .4, 'G4 C#5', .75)
    for b in range(0, 8, 2): fingers(32 + b * 4 + 3.0, 1 if b % 4 else -1, .7)
    # C: a tune somebody was sung to sleep with, coming up from underneath
    s.line('box', 64, CRADLE, .62, pan=.2); s.line('box', 64, CRADLE, .26, up=12, pan=-.3)
    for b, ks in enumerate(UNDER):
        a = 64 + b * 4; k = ks.split(); s.chord('choir', a, 3.8, ks, .34, .4, b=0); [s.note('lyre', a + i * .5, 1.2, key(k[j]) - 12, .42, -.35) for i, j in enumerate((0, 1, 2, 1, 0, 1, 2, 1))]
        fingers(a + (1.5 if b % 2 else 3.5), 1 if b % 2 else -1, .55); s.note('kick', a, .3, None, .6); s.note('kick', a + .75, .3, None, .45)
        if b % 2: s.note('gut', a, 1.8, 'D2', .55)
    s.note('creak', 66.5, 1.4, 700.0, .5, -.6); s.note('creak', 82, 2.2, 380.0, .65, .6); s.note('gong', 64, 6, 'D2', .34, .2, b=.8); s.note('drone', 64, 31, 'D2', .45)
    s.note('riser', 92, 4, 'D1', .7); s.roll('taiko', 94, 2, 'D2', .3, 1.0, .125)
    # D: and the same tune with its own voice
    for r in range(2):
        t = 96 + r * 16
        for b in range(4): s.line('bite', t + b * 4, ("D4:.25 D4:.25 F4:.25 D4:.25 Ab4:.25^ D4:.25 G4:.25 D4:.25 F4:.25 D4:.25 Eb4:.25 D4:.25 C#4:.25 D4:.25 Eb4:.25 F4:.25", "D4:.25 D4:.25 Bb4:.25^ D4:.25 A4:.25 D4:.25 Ab4:.25^ D4:.25 G4:.25 D4:.25 F4:.25 D4:.25 Eb4:.25 D4:.25 C#4:.25 E4:.25", "C#4:.25^ A3:.25 E4:.25 A3:.25 G4:.25^ A3:.25 Bb4:.25 A3:.25 A4:.25^ A3:.25 G4:.25 A3:.25 E4:.25^ A3:.25 C#4:.25 E4:.25", "D4:.25 D4:.25 F4:.25 D4:.25 Ab4:.25^ D4:.25 G4:.25 D4:.25 F4:.25 D4:.25 Eb4:.25 D4:.25 C#4:.25 D4:.25 Eb4:.25 F4:.25")[b], .62, pan=.3)
        for b, i in enumerate((0, 1, 3, 0)): s.line('bass', t + b * 4, RIFF[i], .85, up=-12); s.line('dbass', t + b * 4, RIFF[i], .70, up=-12)      # (the cradle's own chords: it is home again in its fourth bar)
        beat(t, 4, 1.1, True)
    s.line('tpt', 96, CRADLE, .80, up=-12, pan=-.1); s.line('tbn', 96, CRADLE, .84, up=-24, pan=.15); s.line('choir', 96, CRADLE, .52, up=-12, b=2)
    # E: more of them, and more
    for i, (up, ks) in enumerate(((0, 'D3 Ab3 D4'), (1, 'Eb3 A3 Eb4'), (3, 'F3 B3 F4'), (4, 'F#3 C4 F#4'))):
        t = 128 + i * 4; s.line('bite', t, RIFF[0], .84, up=up); s.line('bite', t, RIFF[0], .60, up=up + 12, pan=.3); s.line('bass', t, RIFF[0], .86, up=up - 12); s.line('dbass', t, RIFF[0], .7, up=up - 12); s.chord('tbn', t, .8, ks, .9); s.chord('tbn', t + 1.5, .4, ks, .85); s.chord('horn', t + 2.5, 1.4, ks, .8); s.chord('men', t, 1.4, ks, .75, .4, b=2, c=1)
        fingers(t + 3, 1 if i % 2 else -1, .8)
    beat(128, 4, 1.15, True)
    s.line('bite', 144, "G4:.5 Bb4:.5 C#5:.5 E5:.5 G4:.5 Bb4:.5 C#5:.5 E5:.5 | A4:.5 C#5:.5 E5:.5 G5:.5 Bb5:2^", .85); s.chord('tbn', 144, 3.5, 'A2 E3 G3 C#4', .85); s.chord('tbn', 148, 1.8, 'A2 G3 Bb3 C#4', .92); s.chord('tpt', 148, 1.8, 'E4 Bb4', .8); s.note('bass', 144, 7, 'A1', .9); s.note('dbass', 144, 3.5, 'A1', .7); s.note('dbass', 148, 2, 'A1', .7)
    s.roll('timp', 144, 6, 'A2', .35, .95, .25); s.hits('taiko', 144, 'X..x..x.X..x', .9, k='B1'); s.note('crash', 150, 3, None, .6, .3); s.note('boom', 150, 2, None, .8); fingers(151, 1, .8); fingers(151.4, -1, .85)
    # F: under the bed again, and quiet
    creep(152, 2, .82); fingers(154, 1, .7); fingers(158, -1, .75); s.note('gong', 152, 6, 'D2', .5, 0, b=.9); s.line('box', 152, "D6:1.5 C#6:.5 D6:1 A5:1 | Bb5:1.5 A5:.5 F5:2", .5, pan=.2); s.note('duduk', 152, 7, 'D3', .5, -.3); s.note('riser', 157, 3, 'D1', .4)
    return s


# ================================================================== the Last Piece: seven eighths, two sides of a board, 132
def boss_piece():
    B = 3.5; s = Song('boss_piece', 132, 40, B, hall=1.7, wet=1.0, seed=12)
    RED = ["D3:.5^ D4:.5 Eb4:.5 F#4:.5^ G4:.5 A4:.5^ F#4:.5 | G4:.5^ F#4:.5 Eb4:.5^ D4:.5 C4:.5^ D4:1", "D3:.5^ D4:.5 Eb4:.5 F#4:.5^ A4:.5 Bb4:.5^ A4:.5 | G4:.5^ A4:.25 G4:.25 F#4:.5^ Eb4:.5 D4:1.5^"]
    BLUE = ["Bb5:.5^ A5:.5 G5:.5^ F#5:.5 Eb5:.5^ F#5:.5 A5:.5 | A5:.5^ F#5:.5 G5:.5^ A5:.5 C6:.5^ D6:1", "Bb5:.5^ C6:.25 Bb5:.25 A5:.5^ G5:.5 F#5:1.5^ | A5:.5^ F#5:.5 G5:.5^ A5:.5 C6:.5^ D6:.5 C6:.5",
            "Bb5:.5^ A5:.5 G5:.5^ A5:.5 C6:.5^ D6:.5 C6:.5 | Bb5:.5^ C6:.25 Bb5:.25 A5:.5^ G5:.5 F#5:1.5^"]
    PIECE = "D3:1^ Eb3:1 F#3:1.5^ | G3:1^ F#3:1 Eb3:1.5 | A3:1^ Bb3:1 A3:1.5^ | F#3:1 Eb3:1 D3:1.5 | D3:1^ F#3:1 A3:1.5^ | C4:1^ Bb3:1 A3:1.5 | G3:1^ A3:.5 G3:.5 F#3:1 Eb3:.5 | D3:3.5^"
    # what stands under them, and from which beat of the bar: it goes where the two lines go, and they do not wait for a bar to be over
    D_, G_, C_ = ('D2', 'A3 F#4'), ('G2', 'D4 Bb4'), ('C2', 'G3 Eb4'); ONE, TWO = {0: G_, 2: C_, 2.75: D_}, {0: G_, 1: D_}; UNDER = [{0: D_}, ONE, {0: D_}, TWO, {0: D_}, TWO, {0: D_}, ONE]
    G2_, Cm, Fm, A7 = ('G2', 'D4 B4', 'D3 B3'), ('C3', 'Eb4 C5', 'Eb3 C4'), ('F2', 'C4 Ab4', 'C3 Ab3'), ('A2', 'E4 C#5', 'C#3 G3'); OVER = [{0: G2_}, {0: Cm, 2: G2_}, {0: G2_}, {0: Cm, 1: G2_}, {0: G2_}, {0: Fm, 2.5: G2_}, {0: G2_}, {0: Cm, 1: G2_, 2: A7}]
    now = lambda bar, o: bar[max(x for x in bar if x <= o)]

    def click(t, bars, v=1.0, full=True):      # pieces, put down
        for b in range(bars):
            a = t + b * B; s.hits('clay', a, 'X.o.x.o.X.ooo.', .55 * v, .25, 1450.0, -.45); s.hits('clay', a, '..x...x...x.x.', .45 * v, .25, 1900.0, .45)
            if full: s.hits('pot', a, 'X..o..x.X..o..', .80 * v, .25, 98.0, -.05); s.hits('tek', a, '..o.x...o.x.o.', .36 * v, .25, pan=.25)

    def army(t, bars, v=1.0):
        for b in range(bars):
            a = t + b * B; s.hits('taiko', a, 'X...x...X..x..', .84 * v, .25, 'C2'); s.hits('kick', a, 'x...x...x.....', .70 * v, .25); s.hits('side', a, '....x.....x.xo', .50 * v, .25, pan=-.1); s.hits('gourd', a, 'xoxoxoxoxoxoxo', .22 * v, .25, pan=.4); s.hits('coin', a, '..x...x...x...', .20 * v, .25, pan=.5)
    red = lambda t, i, v=.80, up=0: (s.line('oud', t, RED[i], v, up, pan=-.55), s.line('tanbur', t, RED[i], v * .55, up, pan=-.40))
    blue = lambda t, i, v=.74, up=0: (s.line('santur', t, BLUE[i], v, up, pan=.55), s.line('ney', t, BLUE[i], v * .50, up, pan=.40))
    # A: your move; and mine
    for i in range(2): red(i * 4 * B, i); blue((i * 4 + 2) * B, i)
    click(0, 8, .95); s.note('drone', 0, 27, 'D2', .38, -.2)
    for b in range(4, 8): s.hits('gut', b * B, 'x...x...x..o..', .62, .25, 'D2')
    # A2: neither waits for the other to finish
    for i in range(2): red((8 + i * 4) * B, i, .82); blue((9 + i * 4) * B, i, .74); red((10 + i * 4) * B, 1 - i, .84); blue((11 + i * 4) * B, 1 - i, .78)
    click(8 * B, 8)
    for b in range(8):
        a = (8 + b) * B; [(s.note('gut', a + o, .5, now(UNDER[b], o)[0], .72 * v), s.note('dbass', a + o, .5, now(UNDER[b], o)[0], .55), s.chord('spic', a + o, .4, now(UNDER[b], o)[1], .48 * v)) for o, v in ((0, 1.1), (1, .9), (2, 1.1), (2.75, .9))]
        if b > 3: s.hits('taiko', a, 'x...x...x..x..', .5 + .05 * b, .25, 'C2')
    s.note('riser', 14 * B, 2 * B, 'D1', .5); s.roll('side', 15 * B + 1.5, 2, None, .2, .8, .125)
    # B: the piece they have between them gets up and walks
    t = 16 * B; s.line('tbn', t, PIECE, .86, pan=.1); s.line('horn', t, PIECE, .70, 0, pan=-.2); s.line('bass', t, PIECE, .84, -12); s.line('dbass', t, PIECE, .62, -12)
    army(t, 8, 1.05); click(t, 8, .8, False); s.note('crash', t, 3, None, .55, .2); s.note('boom', t, 2, None, .75)
    for b in range(8): s.line('bite', t + b * B, "D5:.25 Eb5:.25 D5:.25 C5:.25 D5:.25 Eb5:.25 F#5:.25 Eb5:.25 D5:.25 Eb5:.25 D5:.25 C5:.25 Bb4:.25 C5:.25" if b % 2 == 0 else "D5:.25 F#5:.25 G5:.25 A5:.25 G5:.25 F#5:.25 Eb5:.25 F#5:.25 G5:.25 F#5:.25 Eb5:.25 D5:.25 C5:.25 Eb5:.25", .52, pan=.2)
    for b in (3, 7): s.chord('tpt', t + b * B + 2, .4, 'A4 D5', .8); s.chord('tpt', t + b * B + 2.75, .4, 'A4 D5', .85)
    # C: from both sides at once, a fourth up, with everybody watching
    t = 24 * B
    for i in range(4): red(t + i * 2 * B, i % 2, .84, 5); blue(t + i * 2 * B, 2 * (i % 2), .78, -7)
    for b in range(8): a = t + b * B; h = OVER[b]; ends = sorted(h)[1:] + [B]; [(s.chord('men', a + o, e - o - .12, h[o][2], .46, .5, b=1), s.note('bass', a + o, e - o - .1, h[o][0], .72)) for o, e in zip(sorted(h), ends)]; [s.note('dbass', a + o, .5, now(h, o)[0], .52) for o in (0, 1, 2, 2.75)]; [s.chord('spic', a + o, .4, now(h, o)[1], .43) for o in (.5, 1.5, 3)]
    army(t, 8, .85); click(t, 8, .8)
    s.note('riser', t + 6 * B, 2 * B, 'G1', .6); s.roll('timp', t + 7 * B, B, 'A2', .4, .95, .125)
    # D: the whole board
    t = 32 * B; s.line('tbn', t, PIECE, .90, pan=.1); s.line('tpt', t, PIECE, .74, 12, pan=-.1); s.line('choir', t, PIECE, .56, 12, b=2); s.line('bass', t, PIECE, .88, -12); s.line('dbass', t, PIECE, .68, -12); army(t, 7, 1.15); click(t, 7, .9, False); s.note('crash', t, 3, None, .6, .2); s.note('crash', t + 4 * B, 3, None, .5, -.3); s.note('boom', t, 2, None, .8)
    RED.append(RED[0].replace('C4:.5^ D4:1', 'C4:.5^ Eb4:1'))
    for i in range(3): red(t + i * 2 * B, (2, 1, 0)[i], .66); blue(t + (i * 2 + 1) * B, i % 2, .62)
    # and somebody puts one down, and takes his hand away
    a = t + 7 * B; s.chord('tbn', a, .5, 'D2 A2 D3 F#3', .95); s.chord('tpt', a, .5, 'A4 D5 F#5', .85); s.chord('bite', a, .5, 'D4 A4 D5', .85); s.note('taiko', a, 1, 'C2', 1.1); s.note('boom', a, 2, None, .7); s.note('clay', a + 2, .3, 1450.0, .95, -.4); s.note('clay', a + 3, .3, 1900.0, .75, .4)
    return s


# ================================================================== the Bronze Herdsman: a herd on the move, twelve eighths, 94
def boss_herd():
    s = Song('boss_herd', 94, 26, hall=2.6, wet=1.2, seed=13); T = 1 / 3
    GROOVE = ["A1:1 A1:.6667 Bb1:.3333 C#2:.6667 Bb1:.3333 A1:.6667 G1:.3333", "A1:1 A1:.6667 Bb1:.3333 C#2:.6667 D2:.3333 E2:.6667 C#2:.3333", "D2:1 D2:.6667 E2:.3333 F2:.6667 E2:.3333 D2:.6667 C#2:.3333", "Bb1:1 Bb1:.6667 C#2:.3333 D2:.6667 C#2:.3333 Bb1:.6667 G1:.3333"]
    TUNE = "E4:1.6667^ F4:.3333 E4:1 D4:1 | C#4:1.6667 D4:.3333 C#4:.6667 Bb3:.3333 A3:1 | D4:1.6667^ E4:.3333 F4:1 G4:1 | E4:3 r:1 | A4:1.6667^ Bb4:.3333 A4:1 G4:1 | F4:1.6667 G4:.3333 F4:.6667 E4:.3333 D4:1 | E4:.6667 F4:.3333 E4:.6667 D4:.3333 C#4:1 Bb3:1 | A3:3 r:1"
    HIGH = "A5:2 G5:.6667 F5:.3333 E5:1 | F5:.6667 E5:.3333 D5:.6667 C#5:.3333 E5:2 | D5:.6667 E5:.3333 F5:.6667 G5:.3333 A5:.6667 Bb5:.3333 A5:1 | G5:.3333 F5:.3333 E5:.3333 F5:.3333 E5:.3333 D5:.3333 C#5:2"

    def tread(t, bars, v=1.0, bells=True):      # so many feet, and the bells on their necks
        for b in range(bars):
            a = t + b * 4; s.hits('feet', a, 'X..x..X..x.o', .85 * v, T); s.hits('taiko', a, 'X.....x..o.x', .85 * v, T, 'A1'); s.hits('kick', a, 'x.....x.....', .65 * v, T); s.hits('side', a, '...x.....X.o', .46 * v, T, pan=.1)
            if bells: s.hits('cow', a, 'x.o.x.o.x.oo', .30 * v, T, 587.3, -.5); s.hits('cow', a, '..x..o..x..o', .24 * v, T, 440.0, .55); s.hits('gourd', a, 'xooxooxooxoo', .22 * v, T, pan=.3)

    def low(t, i, v=.85): s.line('bass', t, GROOVE[i], v); s.line('dbass', t, GROOVE[i], v * .85, up=0); s.line('tbn', t, GROOVE[i], v * .62, up=12, pan=.2)
    def call(t, v=.9): s.note('shofar', t, .55, 'A3', v, -.35); s.note('shofar', t + .6667, 1.9, 'E4', v * 1.05, -.35, a=-3.0, b=.05); s.note('shofar', t + 2.6667, 1.1, 'F4', v, -.35, a=-1.0, b=.06)
    def herd(t, v=.8):      # what comes back out of the dark
        for i, (k, p) in enumerate((('A2', .1), ('E3', .45), ('Bb3', .6), ('D3', .3))): s.note('tbn', t + .08 * i, 2.6, k, v * (.95 - .08 * i), p, a=-2.5, b=.35)
        s.note('shofar', t + .2, 2.4, 'A2', v * .8, .55, a=2.0, b=.5); s.note('bellows', t, 3.0, 150.0, .32 * v, .5)
    # the call, and what answers it
    call(0); herd(4, .78); call(8, .95); herd(12, .92); tread(0, 2, .55, False); tread(8, 2, .72); s.note('drone', 0, 16, 'A1', .5); s.note('gong', 0, 8, 'A1', .5, .1, b=1.1); s.note('riser', 13, 3, 'A1', .5); s.roll('taiko', 15, 1, 'A1', .4, 1.0, T / 2)
    # on the move
    tread(16, 8); s.note('crash', 16, 3, None, .5, .3); s.note('boom', 16, 2, None, .75)
    for b, i in enumerate((0, 1, 2, 0, 0, 2, 3, 1)): low(16 + b * 4, i)
    s.line('horn', 16, TUNE, .84, pan=-.15); s.line('horn', 16, TUNE, .50, -12, pan=-.3); s.line('str', 32, TUNE.split('| A4')[1].join(['A4', '']), .50, 12, pan=.25)
    # one pipe, over all their backs
    t = 48; tread(t, 4, .85); [low(t + b * 4, i, .78) for b, i in enumerate((0, 1, 2, 1))]; s.line('zurna', t, HIGH, .70, pan=.2); s.chord('men', t, 7.6, 'A2 E3', .5, .3, b=1); s.chord('men', t + 8, 3.7, 'D3 A3', .52, .3, b=1); s.chord('men', t + 12, 3.7, 'C#3 A3', .54, .3, b=1)
    # he calls again; they are nearer
    call(64, 1.0); herd(68, 1.0); tread(64, 2, .9); s.note('dbass', 64, 3.6, 'A1', .7); s.note('bass', 64, 7.6, 'A1', .7); s.roll('timp', 68, 4, 'A2', .3, .95, T / 2); s.note('riser', 68, 4, 'A1', .7)
    # all of them
    t = 72; tread(t, 8, 1.15); s.note('crash', t, 3, None, .6, .3); s.note('crash', t + 16, 3, None, .5, -.3); s.note('boom', t, 2, None, .85)
    for b, i in enumerate((0, 1, 2, 0, 0, 2, 3, 1)): low(t + b * 4, i, .92); s.hits('bite', t + b * 4, 'xooxooxooxoo', .55, T, {0: 'A4', 1: 'A4', 2: 'D5', 3: 'Bb4'}[i], .3)
    s.line('tbn', t, TUNE, .82, 0, pan=.15); s.line('horn', t, TUNE, .82, pan=-.15); s.line('choir', t, TUNE, .56, 12, b=2); s.line('tpt', t + 16, TUNE.split('| A4')[1].join(['A4', '']), .70, 12, pan=-.05); s.line('zurna', t, HIGH, .46, pan=.3)
    # he bangs the foot of his goad on the floor, twice
    s.chord('tbn', 100.6667, .3, 'A2 E3 A3 C#4', .9); s.chord('tbn', 101.6667, .3, 'Bb2 F3 Bb3 D4', .95); s.chord('tpt', 101.6667, .3, 'F4 Bb4', .8); s.note('anvil', 100, 1, 'A4', .6); s.note('anvil', 102, 1, 'A4', .7); s.note('boom', 102, 2, None, .7)
    return s


# ================================================================== the Sun Roller: it never stops, and it is always going up. 138
def boss_roll():
    s = Song('boss_roll', 138, 38, hall=2.1, wet=1.05, seed=14)
    ROLL = {'D': ["D4 F#4 A4 D5 C#5 A4 F#4 A4 Bb4 A4 F#4 Eb4 F#4 Eb4 D4 C#4", "D4 F#4 A4 D5 Eb5 D5 A4 F#4 G4 Bb4 A4 F#4 Eb4 F#4 A4 C#5"], 'Gm': ["G4 Bb4 D5 G5 F#5 D5 Bb4 D5 Eb5 D5 Bb4 A4 Bb4 A4 G4 F#4", "D4 G4 Bb4 D5 Eb5 D5 Bb4 G4 A4 Bb4 D5 Bb4 G4 A4 Bb4 D5"],
            'A': ["E4 A4 C#5 E5 D5 C#5 A4 C#5 D5 C#5 A4 G4 A4 G4 E4 C#4"] * 2, 'Cm': ["G4 C5 Eb5 G5 F#5 Eb5 C5 Eb5 F#5 Eb5 C5 Bb4 C5 Bb4 G4 F#4", "G4 C5 Eb5 F#5 G5 Eb5 C5 G4 A4 C5 Eb5 C5 A4 G4 F#4 G4"]}
    WAY = ['D', 'D', 'D', 'A', 'Gm', 'Gm', 'Cm', 'D']; LOWS = {'D': ('D2', 'A1', 'Eb2', 'C#2'), 'Gm': ('G1', 'D2', 'A1', 'F#1'), 'A': ('A1', 'E2', 'Bb1', 'G1'), 'Cm': ('C2', 'G1', 'D2', 'Bb1')}
    RISE = "D4:3^ Eb4:1 | F#4:3^ G4:1 | A4:2^ Bb4:1 A4:1 | C#5:4^ | D5:3^ C#5:1 | Bb4:2 A4:2 | G4:1 F#4:1 Eb4:1 F#4:1 | D4:4"
    FAST = "D5:.5 Eb5:.5 F#5:1^ G5:.5 F#5:.5 Eb5:1 | F#5:.5 G5:.5 A5:1^ Bb5:.5 A5:.5 G5:1 | A5:.5 Bb5:.5 C#6:1^ D6:.5 C#6:.5 Bb5:.5 A5:.5 | F#5:1 Eb5:1 D5:2 | D5:.5 Eb5:.5 F#5:1^ G5:.5 F#5:.5 Eb5:1 | F#5:.5 G5:.5 A5:1^ Bb5:.5 C#6:.5 D6:1 | Eb6:.5 D6:.5 C#6:.5 Bb5:.5 A5:.5 G5:.5 F#5:.5 Eb5:.5 | D5:3 r:1"

    def rolling(t, bars, up, v=.6, both=True, way=WAY):
        for b in range(bars):
            for i, k in enumerate(ROLL[way[b % 8]][b % 2].split()):
                x = t + b * 4 + i * .25; s.note('santur' if i % 2 == 0 or not both else 'spic', x, .3, key(k) + up, v * (1.15 if i % 4 == 0 else .85), -.3 if i % 2 == 0 else .3, **({'b': 1.0} if i % 2 == 0 or not both else {}))

    def floor(t, bars, up, v=.85, way=WAY):      # what it sounds like going over the flags
        for b in range(bars):
            for o, k in zip((0, .75, 1.5, 2, 2.75, 3.25), [LOWS[way[b % 8]][q] for q in (0, 0, 1, 0, 2, 3)]): s.note('dbass', t + b * 4 + o, .4, key(k) + up, v * .8); s.note('gut', t + b * 4 + o, .5, key(k) + up, v)

    def beat(t, bars, v=1.0):
        for b in range(bars):
            a = t + b * 4; s.hits('coin', a, 'xoxoxoxoxoxoxoxo', .36 * v, .25, pan=.35 if b % 2 else -.35); s.hits('kick', a, 'x...x...x...x...', .72 * v, .25); s.hits('taiko', a, 'X..x..x.....x.x.', .74 * v, .25, 'D2'); s.hits('side', a, '....X.......X..o', .52 * v, .25); s.hits('tek', a, '..o...oo..o..o.o', .34 * v, .25, pan=-.3)
    def ramp(t, v=.8): [s.note('taiko', t + 4 * (1 - .82 ** i) / (1 - .82 ** 15), .2, key('D2') + (i // 4), v * (.4 + .045 * i), -.6 + .085 * i) for i in range(15)]; s.note('swing', t, 4, None, .35, a=1.0)      # it gathers speed
    # before dawn: it starts to move
    rolling(0, 8, 0, .50, way=['D', 'D', 'D', 'D', 'Gm', 'D', 'Cm', 'D']); floor(0, 8, 0, .74, way=['D', 'D', 'D', 'D', 'Gm', 'D', 'Cm', 'D']); s.note('drone', 0, 31, 'D2', .4)
    for b in range(8): s.hits('coin', b * 4, 'x.o.x.o.x.o.x.o.', .22 + .02 * b, .25, pan=.3); s.hits('kick', b * 4, 'x...x...x...x...', .5 + .03 * b, .25)
    ramp(12, .6); ramp(28, .8); s.line('duduk', 8, "D4:3 Eb4:1 | F#4:4 | Bb4:3 A4:1 | F#4:4 | Eb4:3 F#4:1 | D4:4", .55, pan=-.2)
    # up
    beat(32, 8); rolling(32, 8, 0, .58); floor(32, 8, 0); s.line('horn', 32, RISE, .80, pan=-.2); s.line('tbn', 32, RISE, .62, -12, pan=.2); s.note('crash', 32, 3, None, .5, .3); s.note('boom', 32, 2, None, .7)
    for b, ks in enumerate(('D3 A3 F#4', 'D3 A3 F#4', 'D3 A3 F#4', 'A2 E3 C#4', 'G2 D3 Bb3', 'G2 D3 Bb3', 'C3 G3 Eb4', 'D3 A3 F#4')): s.chord('str', 32 + b * 4, 3.9, ks, .40, .5)
    # higher, and quicker on its feet
    TWO = ['D', 'D', 'A', 'D', 'D', 'Gm', 'A', 'D']; beat(64, 8, 1.05); rolling(64, 8, 2, .56, way=TWO); floor(64, 8, 2, way=TWO); s.line('zurna', 64, FAST, .56, 2, pan=.15); s.line('bite', 64, FAST, .72, 2, pan=-.15); s.note('crash', 64, 3, None, .5, -.3)
    for b, ks in enumerate(('E3 B3 G#4', 'E3 B3 G#4', 'B2 F#3 D#4', 'E3 B3 G#4', 'E3 B3 G#4', 'A2 E3 C4', 'B2 F#3 D#4', 'E3 B3 G#4')): s.chord('horn', 64 + b * 4, .8, ks, .62, .3); s.chord('horn', 64 + b * 4 + 2.5, .8, ks, .55, .3)
    ramp(92, .9)
    # noon
    t = 96; beat(t, 8, 1.15); rolling(t, 8, 5, .52); floor(t, 8, 5, .9); s.line('tpt', t, RISE, .82, 5, pan=-.1); s.line('tbn', t, RISE, .84, -7, pan=.15); s.line('choir', t, RISE, .62, 5, b=2); s.note('crash', t, 4, None, .65, .3); s.note('crash', t + 16, 4, None, .55, -.3); s.note('boom', t, 2, None, .85); s.note('gong', t, 8, 'G1', .55, b=1.2)
    for b, ks in enumerate(('G3 D4 B4', 'G3 D4 B4', 'G3 D4 B4', 'D3 A3 F#4', 'C3 G3 Eb4', 'C3 G3 Eb4', 'F3 C4 Ab4', 'G3 D4 B4')): s.chord('str', t + b * 4, 3.9, ks, .46, .6); s.note('bass', t + b * 4, 3.8, key(ks.split()[0]) - 12, .7)
    # and down the far side, all of it, to where it began
    t = 128
    for i, up in enumerate((5, 4, 2, 1)): rolling(t + i * 4, 1, up, .6); floor(t + i * 4, 1, up, .85); beat(t + i * 4, 1, 1.05); s.chord('tbn', t + i * 4, 1.2, [key(k) + up for k in ('D3', 'A3', 'F#4')], .82); s.chord('tbn', t + i * 4 + 2.5, .4, [key(k) + up for k in ('D3', 'A3', 'F#4')], .78); s.line('bite', t + i * 4, "D6:.5 C#6:.5 Bb5:.5 A5:.5 G5:.5 F#5:.5 Eb5:.5 D5:.5", .66, up, pan=.2)
    s.line('bite', 144, "Eb5:.25 D5:.25 C#5:.25 Bb4:.25 A4:.25 G4:.25 F#4:.25 Eb4:.25 D4:.25 C#4:.25 Bb3:.25 A3:.25 G3:.25 F#3:.25 Eb3:.25 C#3:.25", .78); s.chord('tbn', 144, 3.5, 'A2 E3 G3 C#4', .8); s.roll('timp', 144, 4, 'A2', .4, .95, .25); ramp(148, 1.0); s.note('boom', 148, 2, None, .8); s.note('riser', 148, 4, 'D1', .4)
    return s


# ================================================================== the Best Bower: a crew that has been hauling for four hundred years. six eighths, E minor
def boss_bower():
    s = Song('boss_bower', 156, 56, 3, hall=2.0, wet=1.05, seed=15)
    A = "E4:1^ E4:.5 G4:1 A4:.5 | B4:1.5^ B4:1 A4:.5 | G4:1^ A4:.5 B4:1 G4:.5 | E4:1.5^ D4:1.5 | E4:1^ E4:.5 G4:1 A4:.5 | B4:1.5^ D5:1 B4:.5 | A4:1^ G4:.5 F#4:1 D4:.5 | E4:3^"
    C = "E5:1.5^ D5:1 B4:.5 | D5:1.5^ B4:1 A4:.5 | G4:1^ A4:.5 B4:1 D5:.5 | B4:1.5^ A4:1.5 | E5:1.5^ D5:1 B4:.5 | D5:1^ E5:.5 D5:1 B4:.5 | A4:1^ G4:.5 F#4:1 D4:.5 | E4:3^"
    LOW = "E3:3^ | F3:2^ E3:1 | Bb3:3^ | A3:1.5 G3:1.5 | F3:3^ | G3:2^ F3:1 | E3:1.5^ F3:1.5 | E3:3"
    HA = ['E3 G3 B3', 'E3 G3 B3', 'G3 B3 D4', 'D3 F#3 A3', 'E3 G3 B3', 'G3 B3 D4', 'D3 F#3 A3', 'E3 G3 B3']; HC = ['C3 E3 G3', 'G3 B3 D4', 'C3 E3 G3', 'D3 F#3 A3', 'C3 E3 G3', 'G3 B3 D4', 'D3 F#3 A3', 'E3 G3 B3']

    def haul(t, bars, v=1.0, drums=True):      # everybody's weight at once, and then everybody's feet
        for b in range(bars):
            a = t + b * 3; s.hits('feet', a, 'X..x..', .85 * v); s.hits('clap', a, '...X..', .42 * v)
            if drums: s.hits('taiko', a, 'X..x.x' if b % 2 else 'X..x..', .80 * v, k='B1'); s.hits('kick', a, 'x..x..', .55 * v); s.hits('tek', a, '.oo.oo', .30 * v, pan=.3); s.hits('side', a, '...x.o', .42 * v, pan=.1); s.hits('gourd', a, 'xooxoo', .20 * v, pan=-.35)
            if b % 8 == 7 and drums: s.roll('taiko', a + 1.5, 1.5, 'D2', .5, 1.0, .25, -.2)

    def swing(t, bars, v=.5):      # it goes over, and it comes back
        for b in range(0, bars, 2): s.note('swing', t + b * 3, 6, None, v, a=1.0 if (b // 2) % 2 == 0 else -1.0); s.note('creak', t + b * 3 + 2.3, 1.3, 340.0 if (b // 2) % 2 else 410.0, .38, .5 if (b // 2) % 2 == 0 else -.5)

    def shout(t, ks='E3 B3', v=.95): s.chord('men', t, .55, ks, v, .5, b=1, c=1); s.chord('men', t + .02, .55, ks, v * .7, .7, b=2, c=1)

    def rest(t, H, up=0, v=.7):      # basses and the box
        for b, h in enumerate(H):
            r = key(h.split()[0]) + up; a = t + b * 3; s.note('bass', a, 1.3, r - 12, v); s.note('bass', a + 1.5, 1.3, r - 5, v * .85); s.note('dbass', a, .8, r - 12, v * .8); s.note('dbass', a + 1.5, .6, r - 12, v * .7)
            for o in (.5, 1, 2, 2.5): s.chord('organ', a + o, .38, [key(k) + up for k in h.split()], v * .48, .3)
    # hands on the cable
    haul(0, 6, .8, False); swing(0, 6, .55); s.note('bell', 0, 6, 'E4', .55, .2); s.note('bell', 9, 6, 'E4', .4, .2); s.note('drone', 0, 18, 'E2', .55)
    for b in (0, 2, 4, 5): shout(b * 3, v=.8 + .03 * b)
    s.line('organ', 12, "B3:1.5 A3:1.5 | G3:1 F#3:.5 D3:1.5", .6); s.roll('taiko', 16.5, 1.5, 'D2', .4, .95, .25)
    # one of them has a box, and knows the tune
    t = 18; haul(t, 8, .9); swing(t, 8, .42); rest(t, HA); s.line('organ', t, A, .78, pan=-.15); s.line('organ', t, A, .42, 12, pan=.25); s.line('men', t, A, .40, -12, b=0); s.note('crash', t, 3, None, .4, .3)
    # the rest of them know it too
    t = 42; haul(t, 8, 1.0); rest(t, HC); s.line('men', t, C, .82, -12, b=1); s.line('men', t, C, .55, 0, b=2, pan=.2); s.line('organ', t, C, .52, pan=-.2); s.line('str', t, C, .52, pan=.3); s.note('crash', t, 3, None, .5, .3)
    for b in (1, 3, 5): shout(t + b * 3 + 1.5, 'G3 D4' if b != 3 else 'A3 D4', .6)
    # the thing on the other end of it
    t = 66; haul(t, 8, 1.1); swing(t, 8, .7); s.line('tbn', t, LOW, .90, pan=.1); s.line('tbn', t, LOW, .72, -12, pan=-.1); s.line('horn', t, LOW, .75, pan=-.3); s.line('bass', t, LOW, .85, -12); s.line('dbass', t, LOW, .7, -12); s.note('boom', t, 2, None, .85); s.note('gong', t, 9, 'E1', .55, .1, b=1.2); s.note('crash', t, 3, None, .55, -.3)
    for b in range(8): s.hits('anvil', t + b * 3, 'x.x.x.', .26, .5, 'E4', .4); s.line('bite', t + b * 3, "E5:.25 F5:.25 E5:.25 D5:.25 E5:.25 F5:.25 G5:.25 F5:.25 E5:.25 D5:.25 C5:.25 D5:.25" if b % 2 == 0 else "E5:.25 G5:.25 Bb5:.25 A5:.25 G5:.25 F5:.25 E5:.25 F5:.25 E5:.25 D5:.25 C5:.25 B4:.25", .52, pan=.25)
    s.chord('men', t + 6, 2.7, 'E3 Bb3', .66, .5, b=2); s.chord('men', t + 18, 1.35, 'E3 Bb3', .66, .5, b=2); s.chord('men', t + 19.5, 1.35, 'F3 Bb3', .70, .5, b=2)
    s.note('bell', t, 3, 'E4', .6, .2); s.note('bell', t + 21, 6, 'E4', .6, .2)
    # it has gone quiet; it is only swinging
    t = 90; swing(t, 8, .8); haul(t, 8, .55, False); s.note('drone', t, 24, 'F#2', .55); s.line('ney', t, A, .62, 14, pan=.1); s.line('gut', t, "F#2:3 | F#2:3 | A2:3 | E2:3 | F#2:3 | A2:3 | E2:3 | F#2:3", .6); s.line('lyre', t, "F#3:.5 C#4:.5 F#4:.5 A4:.5 F#4:.5 C#4:.5 | " * 2 + "A3:.5 C#4:.5 E4:.5 A4:.5 E4:.5 C#4:.5 | E3:.5 B3:.5 E4:.5 G#4:.5 E4:.5 B3:.5 | F#3:.5 C#4:.5 F#4:.5 A4:.5 F#4:.5 C#4:.5 | A3:.5 C#4:.5 E4:.5 A4:.5 E4:.5 C#4:.5 | E3:.5 B3:.5 E4:.5 G#4:.5 E4:.5 B3:.5 | F#3:.5 C#4:.5 F#4:.5 A4:.5 F#4:.5 C#4:.5", .46, pan=-.3)
    s.note('bell', t, 6, 'F#4', .5, .2); s.note('riser', t + 18, 6, 'F#1', .7); s.roll('side', t + 21, 3, None, .2, .85, .125); shout(t + 21, 'F#3 C#4', .8); shout(t + 22.5, 'F#3 C#4', .95)
    # all hands
    t = 114; haul(t, 16, 1.15); rest(t, HA, 2, .8); rest(t + 24, HC, 2, .82); s.note('boom', t, 2, None, .85); [s.note('crash', t + 12 * i, 3, None, .5, .3 - .6 * (i % 2)) for i in range(4)]
    s.line('tpt', t, A, .80, 14, pan=-.1); s.line('tbn', t, A, .78, 2, pan=.15); s.line('organ', t, A, .52, 14, pan=-.3); s.line('men', t, A, .70, 2, b=1); s.line('bite', t, A, .62, 14, pan=.3)
    s.line('choir', t + 24, C, .74, 2, b=2); s.line('men', t + 24, C, .74, -10, b=1); s.line('horn', t + 24, C, .74, 2, pan=-.25); s.line('tpt', t + 24, C, .60, 2, pan=.1); s.line('str', t + 24, C, .58, 14, pan=.3)
    for b in range(1, 15, 2): shout(t + b * 3 + 1.5, {'E3': 'E3 B3', 'D3': 'F#3 A3', 'G3': 'E3 A3', 'C3': 'F#3 A3'}[(HA + HC)[b].split()[0]] if (HA + HC)[b].split()[0] != 'D3' else 'E3 B3', .55)
    # ...and hold
    s.chord('tbn', 162, 2.6, 'B2 F#3 A3 D#4', .85); s.chord('men', 162, 2.6, 'B2 F#3', .8, .5, b=2); s.note('bass', 162, 5.5, 'B1', .8); s.chord('tpt', 165, .5, 'B4 D#5', .8); s.chord('tbn', 165, .5, 'B2 F#3 B3 D#4', .9); s.chord('tbn', 166.5, .5, 'B2 F#3 B3 D#4', .95); shout(166.5, 'B3 F#4', 1.0); s.roll('timp', 162, 4.5, 'B2', .4, .95, .25); s.note('boom', 166.5, 2, None, .7); s.note('swing', 162, 6, None, .5, a=1.0)
    return s


# ================================================================== the Brazen Bull: five in a bar, and hammers. D, 160
def boss_bull():
    B = 5; s = Song('boss_bull', 160, 36, B, hall=2.4, wet=1.15, seed=16)
    OST = ["D2:.5^ D2:.5 Eb2:.5 D2:.5^ D2:.5 F#2:.5 G2:.5^ F#2:.5 Eb2:.5^ C2:.5", "D2:.5^ D2:.5 Eb2:.5 D2:.5^ D2:.5 Ab2:.5 G2:.5^ F#2:.5 Eb2:.5^ C#2:.5"]
    # (the machine goes where the man's tune goes: the same tread on G and on C; and one bar of it that gets back)
    TREAD = {'D': OST, 'Gm': ["G2:.5^ G2:.5 A2:.5 G2:.5^ G2:.5 Bb2:.5 C3:.5^ Bb2:.5 A2:.5^ F#2:.5"] * 2, 'Cm': ["C2:.5^ C2:.5 D2:.5 C2:.5^ C2:.5 Eb2:.5 G2:.5^ F#2:.5 Eb2:.5^ D2:.5"] * 2, 'home': ["Eb2:.5^ Eb2:.5 F2:.5 Eb2:.5^ C2:.5 C2:.5 A1:.5^ A1:.5 C#2:.5^ E2:.5"] * 2}
    HORNS = "D3:3^ A3:2 | Ab3:3^ G3:2 | F#3:3^ Eb3:2 | D3:4 C3:1 | D3:3^ A3:2 | Bb3:3^ Ab3:2 | G3:2^ F#3:1 Eb3:2 | D3:5"
    OVER = "D5:3 Eb5:2 | C5:3 D5:2 | A4:3 Bb4:2 | A4:5 | D5:3 F#5:2 | G5:3 F#5:2 | Eb5:3 C5:2 | D5:5"
    MAN = "D5:1.5^ Eb5:.5 F#5:1 G5:1 A5:1 | Bb5:2^ A5:1 G5:1 F#5:1 | G5:1.5^ F#5:.5 Eb5:1 D5:1 Eb5:1 | F#5:3^ r:2 | D5:1.5^ Eb5:.5 F#5:1 A5:1 C6:1 | Bb5:2^ A5:1 G5:1 A5:1 | F#5:1^ G5:.5 F#5:.5 Eb5:1 D5:1 C5:1 | D5:4^ r:1"
    CH = ['D3 A3 F#4', 'Ab2 Eb3 C4', 'D3 A3 F#4', 'D3 A3 F#4', 'D3 A3 F#4', 'Bb2 F3 D4', 'C3 G3 Eb4', 'D3 A3 F#4']; CM = ['D3 A3 F#4', 'G3 Bb3 D4', 'C3 G3 Eb4', 'D3 A3 F#4', 'D3 A3 F#4', 'G3 Bb3 D4', 'C3 G3 Eb4', 'D3 A3 F#4']

    def forge(t, bars, v=1.0, hammers=True):
        for b in range(bars):
            a = t + b * B; s.hits('taiko', a, 'X..X..X.x.', .84 * v, k='A1'); s.hits('kick', a, 'x..x..x.x.', .66 * v); s.hits('tek', a, '.oo.oo.o.o', .34 * v, pan=.3); s.hits('side', a, '...X....X.', .54 * v, pan=.08); s.hits('gourd', a, 'xoxoxoxoxo', .20 * v, pan=-.4)
            if hammers: s.hits('anvil', a, 'x.....x...', .40 * v, k='A4', pan=-.45); s.hits('anvil', a, '...x....x.', .34 * v, k='D5', pan=.45)
            if b % 4 == 3: s.roll('taiko', a + 4, 1, 'D2', .55, 1.0, .25, .2)

    def engine(t, bars, v=.85, up=0, bow=True, way='D'):
        for b in range(bars): o = TREAD[way.split()[b % len(way.split())]][b % 2]; s.line('dbass', t + b * B, o, v * .85, up, legato=.7); s.line('bass', t + b * B, o, v, up, legato=.7); (s.line('spic', t + b * B, o, v * .72, up + 24, pan=.2) if bow else None)
    breathe = lambda t, v=.6: s.note('bellows', t, 4.6, 170.0, v, 0)
    # it is being heated
    engine(0, 4, .72, bow=False); forge(0, 4, .72, False); [breathe(b * B * 2, .55 + .1 * b) for b in range(2)]; s.hits('anvil', 0, 'x.....x......x....x.x.....x......x....x.', .34, k='A4', pan=-.45); s.note('gong', 0, 9, 'D1', .5, .1, b=1.3); s.note('riser', 15, 5, 'D1', .6); s.chord('tbn', 10, 4.5, 'D2 A2', .6, a=-1.5, b=.6); s.chord('tbn', 15, 4.5, 'D2 A2 Eb3', .72, a=-1.5, b=.6)
    # it lifts its head
    t = 20; engine(t, 8); forge(t, 8); s.line('tbn', t, HORNS, .90, pan=.12); s.line('tbn', t, HORNS, .66, -12, pan=-.12); s.line('horn', t, HORNS, .74, pan=-.25); s.note('crash', t, 3, None, .55, .3); s.note('boom', t, 2, None, .85); [breathe(t + 15 + 20 * i, .5) for i in range(2)]
    s.line('men', t + 20, "D3:3 A3:2 | Bb3:3 Ab3:2 | G3:2 F#3:1 Eb3:2 | D3:5", .60, 0, b=2)
    # and the man in front of it has a tune of his own
    t = 60; engine(t, 8, .84, way='D Gm Cm D D Gm Cm D'); forge(t, 8, 1.05); s.line('tpt', t, MAN, .84, -12, pan=-.12); s.line('horn', t, MAN, .72, -12, pan=.2); s.line('bite', t, MAN, .62, pan=.25); s.note('crash', t, 3, None, .5, -.3); s.note('crash', t + 20, 3, None, .45, .3)
    for b, ks in enumerate(CM): s.chord('tbn', t + b * B, .7, ks, .62); s.chord('tbn', t + b * B + 1.5, .7, ks, .56); s.chord('str', t + b * B, 4.8, ks, .36, .5)
    # it stops, and you can hear it drawing breath
    t = 100
    for b in range(4): s.note('kick', t + b * B, .4, None, .8); s.note('kick', t + b * B + .75, .4, None, .55); s.note('taiko', t + b * B, 1, 'A1', .55); s.note('anvil', t + b * B + 2.5, 1, 'A4', .26, .4 * (-1) ** b); breathe(t + b * B + .2, .60 + .10 * b); s.chord('men', t + b * B, 4.6, ('D3 A3', 'Eb3 A3', 'E3 Bb3', 'F3 B3')[b], .44 + .09 * b, .5, b=(0, 0, 1, 2)[b])
    s.note('drone', t, 20, 'D2', .7); s.note('riser', t + 10, 10, 'D1', .85); s.roll('timp', t + 15, 5, 'D2', .25, 1.0, .125); s.roll('side', t + 17.5, 2.5, None, .2, .85, .125)
    # roaring
    t = 120; engine(t, 8, .95); forge(t, 8, 1.2); s.line('tbn', t, HORNS, .95, pan=.12); s.line('tbn', t, HORNS, .75, -12, pan=-.12); s.line('horn', t, HORNS, .80, pan=-.25); s.line('choir', t, OVER, .78, b=2); s.line('tpt', t, OVER, .60, pan=-.05); s.note('crash', t, 4, None, .65, .3); s.note('crash', t + 20, 4, None, .55, -.3); s.note('boom', t, 2, None, 1.0); s.note('gong', t, 9, 'D1', .6, .1, b=1.3); [breathe(t + 15 + 20 * i, .7) for i in range(2)]
    for b, ks in enumerate(CH): s.line('bite', t + b * B, ' '.join(f'{k}:.25' for k in (['D5', 'Eb5', 'D5', 'C5'] * 5 if b % 2 == 0 else ['F#5', 'G5', 'F#5', 'Eb5'] * 5)), .46, pan=.3)
    # both of them at once
    t = 160; engine(t, 3, .95, way='D Gm home'); forge(t, 3, 1.2); s.line('tpt', t, "D5:1.5^ Eb5:.5 F#5:1 G5:1 A5:1 | Bb5:2^ A5:1 G5:1 F#5:1 | G5:1^ F#5:1 Eb5:1 C#5:1 E5:1", .84, -12, pan=-.1); s.line('tbn', t, "D3:3^ A3:2 | G3:3^ D3:2 | Eb3:2^ C3:1 A2:2", .95); s.line('choir', t, "D5:3 C5:2 | D5:3 C5:2 | Bb4:2 C5:1 G4:2", .68, b=2); s.note('crash', t, 3, None, .5, -.3)
    a = t + 15; [(s.chord('tbn', a + o, .4, 'D2 A2 D3 F#3', .95), s.chord('tpt', a + o, .4, 'D4 A4', .8), s.note('taiko', a + o, .5, 'A1', 1.05), s.note('dbass', a + o, .4, 'D2', .9), s.note('anvil', a + o, .5, 'D5', .55)) for o in (0, 1.5, 3)]; breathe(a + 1, .8); s.note('boom', a, 2, None, .8); s.roll('timp', a + 3.5, 1.5, 'A2', .5, 1.0, .125)
    return s


# ================================================================== Kurashtar, who would not sleep: a lullaby in C minor that never gets home. 172, three in a bar
def boss_king():
    B = 3; s = Song('boss_king', 172, 72, B, hall=3.0, wet=1.3, seed=17)
    SLEEP = "G5:2 Eb5:1 | G5:2 Eb5:1 | G5:1 C6:1 B5:1 | Ab5:3 | F5:2 D5:1 | F5:2 D5:1 | F5:1 B5:1 Ab5:1 | G5:3"
    NOT = "G5:2 Eb5:1 | G5:2 Eb5:1 | G5:1 C6:1 D6:1 | Eb6:3 | D6:1 C6:1 B5:1 | C6:1 Ab5:1 F5:1 | G5:2 B5:1 | B5:3"
    H1 = ['C3 Eb4 G4', 'C3 Eb4 G4', 'Eb3 Eb4 C5', 'F3 C4 Ab4', 'G2 D4 F4', 'G2 D4 F4', 'G2 F4 B4', 'C3 Eb4 G4']; H2 = ['C3 Eb4 G4', 'C3 Eb4 G4', 'Ab2 Eb4 C5', 'C3 G4 C5', 'G2 D4 B4', 'F3 C4 Ab4', 'G2 D4 F4', 'G2 D4 B4']
    CHANT = "C3:2^ C3:1 | Db3:2^ C3:1 | Ab3:2^ G3:1 | F3:1 Eb3:1 Db3:1 | C3:2^ C3:1 | Db3:2^ F3:1 | G3:1^ Ab3:1 F3:1 | G3:3^ | C4:2^ C4:1 | Db4:2^ C4:1 | Ab3:2^ G3:1 | F3:1 Ab3:1 C4:1 | B3:2^ G3:1 | Ab3:2^ F3:1 | D3:1^ F3:1 Ab3:1 | G3:3^"
    SUBJ = "G4:1^ Eb4:.5 F4:.5 G4:.5 Ab4:.5 | G4:1^ Eb4:.5 F4:.5 G4:.5 B4:.5 | C5:.5^ B4:.5 C5:.5 D5:.5 Eb5:.5 C5:.5 | Ab4:.5^ G4:.5 F4:.5 Eb4:.5 D4:.5 F4:.5"

    def waltz(t, H, v=.7, drums=1.0):
        for b, h in enumerate(H):
            k = h.split(); a = t + b * B; s.note('bass', a, 1.0, key(k[0]) - 12, v); s.note('gut', a, 1.2, key(k[0]) - 12, v * .9); s.note('dbass', a, .8, key(k[0]) - 12, v * .55)
            for o in (1, 2): s.chord('spic', a + o, .35, k[1:], v * .72, .5); s.chord('horn', a + o, .3, k[1:], v * .36, .4)
            if drums: s.note('timp', a, 1, key(k[0]) if key(k[0]) > 42 else key(k[0]) + 12, .62 * drums); s.note('kick', a, .4, None, .6 * drums); s.hits('side', a, '..o.x.' if b % 2 else '..o.o.', .40 * drums); s.hits('tek', a, '.o.o.o', .26 * drums, pan=.3); s.hits('taiko', a, 'X.....' if b % 4 else 'X..x.x', .62 * drums, k='C2')
    tick = lambda t, bars, v=.55: [s.note('clock', t + i, .2, 2300.0 if i % 2 == 0 else 1900.0, v * (1.1 if i % 3 == 0 else .8), .35 if i % 2 else -.35, tight=True) for i in range(bars * B)]
    # somebody wound it up, and went away
    s.line('box', 0, SLEEP, .72, pan=.15); s.line('box', 0, SLEEP, .30, 12, pan=-.3); tick(0, 8); s.note('drone', 0, 24, 'C2', .42)
    for b, h in enumerate(H1): k = h.split(); s.note('lyre', b * B, 2.5, k[0], .5, -.3); s.chord('lyre', b * B + 1, 1.0, k[1:], .34, .3); s.chord('lyre', b * B + 2, 1.0, k[1:], .30, .3)
    for i, (b, n, ks) in enumerate(((0, 3, 'C4 G4'), (3, 1, 'C4 Ab4'), (4, 3, 'B3 F4'), (7, 1, 'C4 G4'))): s.chord('choir', b * B, n * B - .3, ks, .30 + .05 * i, .5, b=0)
    s.note('riser', 18, 6, 'C1', .6); s.roll('timp', 21, 3, 'G2', .25, .95, .125)
    # the whole court dances to it
    t = 24; waltz(t, H1 + H2); s.line('bite', t, SLEEP, .82, -12, pan=.15); s.line('bite', t, SLEEP, .58, pan=.3); s.line('tpt', t + 24, NOT, .72, -12, pan=-.1); s.line('bite', t + 24, NOT, .80, -12, pan=.15); s.line('bite', t + 24, NOT, .60, pan=.3); s.line('horn', t + 24, NOT, .56, -12, pan=-.3); s.note('crash', t, 3, None, .55, .3); s.note('boom', t, 2, None, .8); s.note('crash', t + 24, 3, None, .45, -.3); s.line('box', t + 24, NOT, .4, 12, pan=-.4)
    # his name, and what they were made to call him
    t = 72; COURT = [['C4 G4'], ['Db4 Ab4', 'C4 G4'], ['C4 Ab4', 'C4 G4'], ['Db4 Ab4'], ['C4 G4'], ['Db4 Ab4'], ['B3 F4'], ['B3 G4'], ['C4 G4'], ['Db4 Ab4', 'C4 G4'], ['C4 Ab4', 'C4 G4'], ['C4 Ab4'], ['D4 G4'], ['C4 Ab4'], ['D4 Ab4'], ['B3 G4']]
    for b in range(16): a = t + b * B; s.hits('taiko', a, 'X.x.x.' if b % 2 == 0 else 'X..x.x', .84, k='C2'); s.hits('kick', a, 'x..x..', .6); s.hits('side', a, '..x.x.', .44); s.hits('anvil', a, 'x.....' if b % 2 == 0 else '......', .30, k='C5', pan=.4); [s.note('spic', a + i * .5, .4, k, (.50 if i % 2 == 0 else .28), p) for i in range(6) for k, p in zip((COURT[b][-1] if i > 3 else COURT[b][0]).split(), (.25, .35))]
    s.line('men', t, CHANT, .90, b=1); s.line('men', t, CHANT, .60, 12, b=2); s.line('tbn', t, CHANT, .80, pan=.1); s.line('bass', t, CHANT, .82, -12); s.line('dbass', t, CHANT, .66, -12); s.line('organ', t + 24, CHANT.split('| C4')[1].join(['C4', '']), .55, 12); s.note('gong', t, 9, 'C1', .55, b=1.3); s.note('boom', t, 2, None, .85); s.note('crash', t + 24, 3, None, .5, .3); s.note('bell', t + 21, 6, 'G4', .5, .3); s.note('bell', t + 45, 6, 'G4', .5, .3)
    # it goes round and round in his head: one voice, then two, then four
    # (the tune, what goes against it, and the one note under both; each comes in on the fifth above the one before, as they should, and the last time round it does not close)
    CS = "C5:2 Eb5:1 | Eb5:1 C5:1 D5:1 | G5:1.5 Ab5:.5 G5:1 | F5:1 C5:1 B4:1"; TAP = "G4:.5' G4:.5' r:.5 G4:.5' G4:.5 G4:.5' | G4:.5' G4:.5' r:.5 G4:.5' G4:.5 G4:.5' | G4:.5' G4:.5' r:.5 G4:.5' G4:.5 G4:.5' | Ab4:.5' Ab4:.5' r:.5 Ab4:.5' G4:.5 G4:.5'"
    LAST = "G4:1^ Eb4:.5 F4:.5 G4:.5 Ab4:.5 | G4:1^ Eb4:.5 F4:.5 G4:.5 B4:.5 | C5:.5^ B4:.5 C5:.5 D5:.5 Eb5:.5 C5:.5 | Db5:.5^ C5:.5 Bb4:.5 G4:.5 E4:.5 G4:.5"; CS_L = "C5:2 Eb5:1 | Eb5:1 C5:1 D5:1 | G5:1.5 Ab5:.5 G5:1 | F5:1 G5:1 E5:1"
    t = 120
    for b0, inst, what, v, up, pan in ((0, 'spic', SUBJ, .82, -12, -.35),
                                       (1, 'spic', SUBJ, .82, -5, .35), (1, 'spic', CS, .66, -17, -.35), (1, 'horn', CS, .34, -17, -.3),
                                       (2, 'spic', SUBJ, .84, 0, -.10), (2, 'bite', SUBJ, .42, -12, -.10), (2, 'spic', CS, .70, -12, .35), (2, 'horn', CS, .42, -12, .3), (2, 'spic', TAP, .50, -12, -.35),
                                       (3, 'bite', LAST, .74, 7, .20), (3, 'spic', LAST, .80, -5, -.10), (3, 'tbn', LAST, .62, -17, .1), (3, 'spic', CS_L, .74, -5, .35), (3, 'horn', CS_L, .56, -5, -.3), (3, 'spic', TAP.replace('Ab4', 'G4'), .50, -5, -.35)): s.line(inst, t + b0 * 12, what, v, up, pan=pan)
    s.line('organ', t, "C3:12 | G2:12 | C3:12 | G2:12", .46); s.line('organ', t + 24, "Eb4:5 D4:1 | Eb4:3 F4:2 D4:1 | D4:5 F#4:1 | D4:3 Ab4:1 G4:1 F4:1", .34); tick(t, 16, .42)
    for b in range(16): a = t + b * B; s.hits('kick', a, 'x..x..', .50 + .012 * b); s.hits('tek', a, '.o.o.o', .22 + .01 * b, pan=.3); s.hits('taiko', a, 'x.....' if b < 8 else 'X..x.x', .50 + .02 * b, k='C2')
    for b, (k, k2) in enumerate((('C2', 'C2'), ('C2', 'G1'), ('C2', 'C2'), ('F1', 'G1')) + (('G1', 'G1'), ('G1', 'D2'), ('G1', 'G1'), ('C2', 'D2')) + (('C2', 'C2'), ('C2', 'G1'), ('C2', 'C2'), ('F1', 'G1')) + (('G1', 'G1'), ('G1', 'D2'), ('G1', 'G1'), ('F1', 'G1'))): s.note('dbass', t + b * B, .9, k, .62); s.note('dbass', t + b * B + 2, .8, k2, .55); s.note('bass', t + b * B, 1.85, k, .58); s.note('bass', t + b * B + 2, .9, k2, .55)
    s.line('duduk', t + 24, "C5:3 | C5:2 B4:1 | C5:3 | C5:1 Ab4:1 G4:1 | D5:3 | D5:3 | Bb4:3 | Ab4:1 G4:1 B4:1", .58, pan=-.1); s.note('riser', t + 36, 12, 'G1', .8); s.roll('timp', t + 42, 6, 'G2', .25, 1.0, .125); s.roll('side', t + 45, 3, None, .2, .9, .125)
    # everything he has, and the bells
    t = 168; waltz(t, H1 + H2, .85, 1.25); s.line('choir', t, SLEEP, .86, b=2); s.line('men', t, SLEEP, .66, -24, b=1); s.line('tpt', t, SLEEP, .84, -12, pan=-.1); s.line('tbn', t, SLEEP, .78, -24, pan=.1); s.line('bite', t, SLEEP, .66, pan=.3); s.line('choir', t + 24, NOT, .90, b=2); s.line('men', t + 24, NOT, .70, -24, b=1); s.line('tpt', t + 24, NOT, .88, -12, pan=-.1); s.line('tbn', t + 24, NOT, .82, -24, pan=.1); s.line('bite', t + 24, NOT, .70, pan=.3); s.line('organ', t, SLEEP, .40, -12); s.line('organ', t + 24, NOT, .42, -12)
    [s.note('bell', t + 6 * i, 6, ('C4', 'Eb4', 'G3', 'G3', 'C4', 'C4', 'D4', 'G3')[i], .55, .4 * (-1) ** i) for i in range(8)]; s.note('gong', t, 9, 'C1', .6, b=1.3); s.note('boom', t, 2, None, 1.0); s.note('crash', t, 4, None, .65, .3); s.note('crash', t + 24, 4, None, .6, -.3)
    RUN = {'C3': ("C5 B4 C5 D5 Eb5 D5 C5 D5 Eb5 F5 G5 F5", "G5 F5 Eb5 D5 C5 D5 Eb5 C5 G4 C5 D5 Eb5"), 'Eb3': ("G5 F5 Eb5 D5 C5 D5 Eb5 F5 G5 Ab5 G5 Eb5",) * 2, 'F3': ("Ab5 G5 F5 Eb5 D5 C5 Ab4 C5 F5 G5 Ab5 F5",) * 2, 'G2': ("B4 C5 D5 F5 G5 F5 D5 B4 D5 F5 Ab5 F5", "G5 F5 D5 C5 B4 D5 F5 D5 B4 G4 B4 D5"), 'Ab2': ("Eb5 D5 C5 Bb4 Ab4 C5 Eb5 F5 Eb5 C5 Ab4 C5",) * 2}
    [[s.note('spic', t + b * B + i * .25, .23, k, .40, -.35) for i, k in enumerate(RUN[h.split()[0]][b % 2].split())] for b, h in enumerate((H1 + H2)[:14])]
    # ...and it is not over. It is only the clock
    s.note('boom', 213, 2, None, .7); tick(213, 1, .8)
    return s


# ================================================================== the ways in: what is heard while the picture is up. Four cuts: the place at 0, what is in it at CUT, the man in front of it at HIS, and at NAME it says who it is
CUT, HIS, NAME, END = 3.0, 6.0, 9.0, 13.4


def _in(of, low, seed, up):
    s = Song('in_' + of, 60, END, 1, hall=3.0, wet=1.3, seed=seed, loop=False, level=-16.0); s.low = low      # (a beat is a second)
    s.note('boom', 0, 2, None, .55); s.note('drone', 0, 9.2, low, .55); s.note('boom', HIS, 2, None, .45); s.note('riser', HIS + .3, NAME - HIS - .3, key(low) - 12, .80); s.roll('timp', NAME - 1.6, 1.6, key(low) if key(low) > 42 else key(low) + 12, .15, .95, .075)
    s.line('horn', HIS + .05, "D4:.62 Eb4:.20 F#4:.40 G4:.40 A4:.95", .80, up, pan=-.15); s.line('ney', HIS + .05, "D5:.62 Eb5:.20 F#5:.40 G5:.40 A5:.95", .42, up, pan=.3); [(s.note('kick', HIS + x, .3, None, .75), s.note('kick', HIS + x + .22, .3, None, .5)) for x in (0, .8, 1.5, 2.1, 2.55)]; s.chord('str', HIS, 2.9, [key(low) + 12, key(low) + 19, key(low) + 24], .45, .5); return s


def _name(s, ks, hi, v=1.0):      # who it is
    s.chord('tbn', NAME, 2.6, ks, .95 * v, .3); s.chord('bass', NAME, 2.6, [key(s.low) - 12], .95 * v); s.note('dbass', NAME, 1.4, s.low, .9 * v); s.chord('tpt', NAME, 2.4, hi, .75 * v, .3); s.chord('choir', NAME, 2.8, hi, .62 * v, .6, b=2); s.note('boom', NAME, 2, None, 1.1 * v); s.note('gong', NAME, 4, key(s.low) - 12, .75 * v, b=1.1); s.note('crash', NAME, 3, None, .7 * v, .3); s.note('taiko', NAME, 1, 'A1', 1.1 * v); s.note('taiko', NAME + .02, 1, 'D2', .8 * v, .4)


def in_bed():
    s = _in('bed', 'D2', 31, 0)
    for i in range(3): [s.note('knock', .55 + i * .85 + j * .075, .2, 520.0 - 25 * j, .75 + .04 * j, (.5 - .08 * j) * (-1) ** i, tight=True) for j in range(5)]
    s.line('box', .4, "D6:.6 C#6:.2 D6:.4 A5:.8", .55, pan=.2); s.note('creak', 1.6, 1.3, 430.0, .8, -.4); s.note('creak', 3.1, 1.8, 330.0, 1.0, .4)
    for i in range(5): [s.note('knock', 3.4 + i * .5 + j * .06, .2, 480.0 - 25 * j, .7 + .06 * i, (.6 - .1 * j) * (-1) ** i, tight=True) for j in range(5)]
    s.chord('bite', CUT, 2.9, 'D3 Eb3 Ab3', .55, .5); s.line('duduk', .8, "D3:1.6 Eb3:.7~", .6); _name(s, 'D2 Ab2 D3', 'Ab4 D5'); [s.note('knock', NAME + 1.9 + j * .10, .2, 520.0 - 25 * j, .9, .4 - .1 * j, tight=True) for j in range(5)]; return s


def in_piece():
    s = _in('piece', 'D2', 32, 0); s.line('oud', .3, "D3:.23 D4:.23 Eb4:.23 F#4:.23 G4:.23 A4:.23 F#4:.6", .85, pan=-.5); s.line('santur', 1.75, "Bb5:.15 A5:.15 G5:.15 F#5:.15 Eb5:.15 F#5:.15 A5:.4", .8, pan=.5)
    [s.note('clay', x, .3, k, .9, p) for x, k, p in ((.05, 1450.0, -.4), (1.6, 1900.0, .4), (3.0, 1450.0, -.4), (3.7, 1900.0, .4), (4.4, 1450.0, -.4), (5.0, 1900.0, .4), (5.5, 1450.0, -.4), (5.8, 1900.0, .4))]
    s.chord('men', CUT, 2.9, 'D3 A3', .6, .5, b=0); s.line('tbn', CUT, "D3:1 Eb3:1 F#3:.9", .75); _name(s, 'D2 A2 D3 F#3', 'A4 D5'); s.note('clay', NAME - .12, .3, 1450.0, 1.0, 0); s.line('oud', NAME + 1.8, "A4:.15 G4:.15 F#4:.15 Eb4:.15 D4:.6", .7, pan=-.4); return s


def in_herd():
    s = _in('herd', 'A1', 33, -5); s.note('shofar', .4, .4, 'A3', .85, -.4); s.note('shofar', .8, 1.5, 'E4', .95, -.4, a=-3.0, b=.05)
    [s.note('tbn', CUT + .12 * i, 2.5, k, .85 - .06 * i, p, a=-2.5, b=.35) for i, (k, p) in enumerate((('A2', .2), ('E3', .5), ('Bb3', .6)))]; [s.note('feet', x, .4, None, .5 + .05 * x, .3 * (-1) ** i) for i, x in enumerate((.2, 1.2, 2.2, 3.0, 3.7, 4.4, 5.0, 5.5, 7.4, 7.9, 8.3, 8.6, 8.8))]
    [s.note('cow', .3 + .37 * i, .3, (587.3, 440.0, 659.3)[i % 3], .30, (-.6, .6, .1)[i % 3]) for i in range(15)]; s.note('bellows', 3.0, 3, 150.0, .5); _name(s, 'A1 E2 A2 C#3', 'E4 A4 C#5'); s.note('anvil', NAME, 1, 'A4', .6); s.note('shofar', NAME + 1.8, 1.8, 'F4', .6, -.3, a=-1.0, b=.06); return s


def in_roll():
    s = _in('roll', 'D2', 34, 0); [s.note('coin', .2 + .16 * i, .2, None, .5, .5 * (-1) ** i) for i in range(35)]; [s.note('taiko', 2.95 * (1 - .9 ** i) / (1 - .9 ** 22), .2, 'D2', .35 + .022 * i, -.7 + .06 * i) for i in range(22)]; s.note('swing', 0, 3.2, None, .5, a=1.0); s.note('swing', 3, 3.0, None, .7, a=-1.0)
    s.line('santur', .3, "D4:.11 F#4:.11 A4:.11 D5:.11 C#5:.11 A4:.11 F#4:.11 A4:.11 Bb4:.11 A4:.11 F#4:.11 Eb4:.11 F#4:.11 Eb4:.11 D4:.11 C#4:.11 D4:.5", .7); s.line('tbn', CUT, "D3:.7 Eb3:.35 F#3:.7 G3:.35 A3:.8", .78); s.line('santur', CUT + .1, "D5:.11 F#5:.11 A5:.11 D6:.11 C#6:.11 A5:.11 F#5:.11 A5:.11 Bb5:.11 A5:.11 F#5:.11 Eb5:.11 F#5:.11 Eb5:.11 D5:.11 C#5:.11 D5:.5", .6, pan=.3); _name(s, 'D2 A2 D3 F#3', 'F#4 A4 D5'); [s.note('coin', NAME + 1.6 + .09 * i, .2, None, .6 - .04 * i, .4 * (-1) ** i) for i in range(12)]; return s


def in_bower():
    s = _in('bower', 'E2', 35, 2); s.note('bell', .15, 5, 'E4', .7, .2); s.note('bell', 2.95, 5, 'E4', .7, .2); s.note('creak', .7, 1.7, 390.0, .9, -.4); s.note('creak', 3.4, 2.1, 310.0, 1.0, .4); s.note('swing', .5, 2.6, None, .7, a=1.0); s.note('swing', 3.2, 2.7, None, .9, a=-1.0); s.note('swing', 6.2, 2.7, None, .7, a=1.0)
    s.line('organ', .6, "E4:.38 E4:.19 G4:.38 A4:.19 B4:.9", .55, pan=-.2); [s.chord('men', x, .4, 'E3 B3', .7 + .05 * i, .5, b=1, c=1) for i, x in enumerate((3.0, 4.15, 5.1))]; [s.note('feet', x, .4, None, .9) for x in (3.0, 4.15, 5.1)]; _name(s, 'E2 B2 E3 G3', 'E4 B4 E5'); s.note('creak', NAME + 1.6, 2.0, 280.0, .9, .2); return s


def in_bull():
    s = _in('bull', 'D2', 36, 0); s.note('bellows', .1, 2.8, 150.0, .75); s.note('bellows', 3.0, 3.0, 190.0, 1.0); s.note('bellows', 6.3, 2.6, 160.0, .7); [s.note('anvil', x, 1, k, .45 + .02 * i, p) for i, (x, k, p) in enumerate(((.3, 'A4', -.4), (1.0, 'D5', .4), (1.5, 'A4', -.4), (2.2, 'D5', .4), (3.0, 'A4', -.4), (3.7, 'D5', .4), (4.2, 'A4', -.4), (4.7, 'D5', .4), (5.1, 'A4', -.4), (5.45, 'D5', .4), (8.2, 'A4', -.4), (8.5, 'D5', .4), (8.75, 'A4', -.4)))]
    s.line('tbn', 1.4, "D2:1.5 Ab2:1.3~", .7); s.line('tbn', CUT, "D3:1.2 A3:.8 Ab3:.95", .85); s.line('horn', CUT, "D3:1.2 A3:.8 Ab3:.95", .7); _name(s, 'D2 A2 D3 F#3', 'D4 A4 D5'); s.note('bellows', NAME + 1.4, 2.8, 170.0, .9); return s


def in_king():
    s = _in('king', 'C2', 37, -2); s.line('box', .25, "G5:.7 Eb5:.35 G5:.7 Eb5:.35 G5:.35 C6:.35 B5:.35 Ab5:1.2", .75, pan=.15); [s.note('clock', .1 + .35 * i, .2, 2300.0 if i % 2 == 0 else 1900.0, .8, .35 if i % 2 else -.35, tight=True) for i in range(25)]
    s.chord('men', CUT, 1.3, 'C3 G3', .8, .5, b=1); s.chord('men', CUT + 1.4, 1.5, 'Db3 Ab3', .9, .5, b=2); s.chord('tbn', CUT, 1.3, 'C2 G2', .7); s.chord('tbn', CUT + 1.4, 1.5, 'Db3 Ab3', .8); _name(s, 'C2 G2 C3 Eb3', 'G4 C5 Eb5'); s.note('bell', NAME, 4, 'C4', .8, .2); s.line('box', NAME + 2.1, "G5:.45 Eb5:.45 G5:.9", .55); return s


INS = ['in_bed', 'in_piece', 'in_herd', 'in_roll', 'in_bower', 'in_bull', 'in_king']


def make(name): return globals()[name]()
