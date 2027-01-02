"""The tunes of the three homes, and the one they make together (3.1.12).
  python3 homes.py <out folder> [vell tock rook clock ...]
The Vell, the Tock and the Rook built a clock between them and have not spoken since, and it can be heard in their music: three tunes that could not be less alike, each exactly one minute long (thirty bars
at two beats to the second), over the same chords in the same order. Nobody in any of the three places knows that. Played at once they are one piece, and that is heard once: when the clock on the square goes.
In the dream none of the three is there (they are awake): what is left is the place, going on by itself."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boss'))
import score
from score import Song, key

BARS, BPM = 30, 120
# bar by bar: four to come in, eight, eight, eight, two to go round
CHORDS = 'D D C D  D C G D D C Em A  G D C G Em C G A  D C G D Bm G A D  C A'.split()
NOTES = {'D': 'D F# A', 'C': 'C E G', 'G': 'G B D', 'Em': 'E G B', 'A': 'A C# E', 'Bm': 'B D F#'}


def at(ch, i, octave, low='C'):
    """the i-th note of a chord, laid into one octave from `low` up, so that the hand does not jump"""
    k = key(NOTES[ch].split()[i % 3] + str(octave)); base = key(low + str(octave))
    while k < base: k += 12
    while k >= base + 12: k -= 12
    return k + 12 * (i // 3)


def arp(ch, i, octave, low='D'):
    """the i-th note of a chord counted from the lowest the hand finds there, so that going up in number goes up in sound"""
    return sorted(at(ch, k, octave, low) for k in range(3))[i % 3] + 12 * (i // 3)


VELL_A = ["A5:.5 B5:.5 A5:1 F#5:1 r:1", "G5:.5 A5:.5 G5:1 E5:1 r:1", "D5:.5 E5:.5 G5:1 B5:1 A5:.5 G5:.5", "A5:2 r:2",
          "A5:.5 B5:.5 D6:1 B5:1 A5:.5 F#5:.5", "G5:1.5 E5:.5 C5:1 r:1", "E5:.5 G5:.5 B5:1 G5:1 E5:1", "E5:1 A5:1 r:2"]
VELL_B = ["D6:1 B5:1 G5:1 r:1", "F#5:1 A5:1 F#5:1 r:1", "E5:1 G5:1 C6:1 B5:.5 A5:.5", "B5:2 r:2",
          "G5:1 B5:1 G5:1 r:1", "E5:1 G5:1 E5:1 r:1", "D5:1 G5:1 B5:1 D6:1", "C#6:1 A5:1 r:2"]
VELL_C = VELL_A[:4] + ["F#5:.5 B5:.5 D6:1 C#6:1 B5:1", "B5:.5 A5:.5 G5:1 D5:1 r:1", "E5:.5 F#5:.5 G5:1 A5:1 C#6:1", "D6:2 r:2"]

TOCK_A = ["D4:1^ F#4:.5 A4:.5 A4:1^ F#4:1", "G4:.5' G4:.5' E4:1^ C4:1 r:1", "B4:1^ B4:.5 A4:.5 G4:1^ B4:1", "A4:2^ r:2",
          "D4:1^ F#4:.5 A4:.5 D5:1^ A4:1", "C5:.5' C5:.5' G4:1^ E4:1 r:1", "G4:.5 A4:.5 B4:1^ G4:1 E4:1", "A4:2^ r:2"]
TOCK_B = ["B4:1.5 A4:.5 G4:1 D5:1", "A4:1.5 G4:.5 F#4:1 D4:1", "E4:1 G4:1 C5:1 E5:1", "D5:3 r:1",
          "B4:1.5 A4:.5 G4:1 E5:1", "C5:1.5 B4:.5 G4:1 E4:1", "D4:1 G4:1 B4:1 D5:1", "C#5:2 E5:2"]
TOCK_C = TOCK_A[:4] + ["B4:1^ D5:.5 F#5:.5 F#5:1^ D5:1", "G4:.5' B4:.5' D5:1^ B4:1 r:1", "A4:.5 B4:.5 C#5:1^ E5:1 C#5:1", "D5:2^ D4:.5' D4:.5' D4:1^"]
ANSWER = {7: "D4:1 A3:1", 11: "E4:1 A3:1", 23: "D4:1 A3:1"}            # (what the rest of them shout back, in the third and fourth beat)

ROOK_A = ["D3:4", "G3:4", "D4:3 B3:1", "A3:4", "A3:2 D4:2", "E4:3 C4:1", "B3:4", "A3:4"]
ROOK_B = ["D4:4", "A3:4", "C4:2 E4:2", "D4:4", "E4:4", "C4:2 G3:2", "B3:4", "A3:2 C#4:2"]
ROOK_C = ["D4:4", "C4:4", "B3:3 G3:1", "A3:4", "F#3:2 B3:2", "D4:4", "C#4:2 E4:2", "D4:4"]


def ticks(s, v, first=0, last=BARS, pan=.15):
    """a second, and a second: every half bar"""
    for b in range(first, last):
        for h in (0, 2): s.note('clock', b * 4 + h, .2, 2300.0 if h == 0 else 1750.0, v, pan if h == 0 else -pan, tight=True)


# ================================================================== the Vell: what is played when somebody might be listening
def vell(dream=False):
    s = Song('vell_dream' if dream else 'vell', BPM, BARS, hall=4.4 if dream else 2.6, wet=1.5 if dream else 1.05, seed=31, level=-19.0 if dream else -17.0)
    ticks(s, .10 if dream else .20)
    for b, ch in enumerate(CHORDS):
        t = b * 4
        if dream:
            if b % 2 == 0: s.note('lyre', t, 3.5, at(ch, 0, 3), .26, -.2); s.note('lyre', t + 2.5, 2.5, at(ch, 2, 4), .18, .3)
            continue
        s.note('gut', t, 1.6, at(ch, 0, 2, 'E'), .40, -.1); s.note('gut', t + 2, 1.2, at(ch, 2, 2, 'E'), .27, -.1)
        # one hand on a lyre, always a little behind the beat, as if it were asking
        if b >= 2:
            for o, i, v in ((.5, 1, .25), (1.5, 2, .30), (2.5, 3, .27), (3.5, 2, .22)): s.note('lyre', t + o, 1.1 if o < 3 else .46, arp(ch, i, 4), v if b >= 12 else v * .85, .32)
    if dream:
        # the same tune, as far as a house with nobody in it remembers: the first note of a bar, and where it used to go
        for b, bar in enumerate(VELL_A + VELL_B + VELL_C): n = bar.split()[0].split(':')[0]; s.note('box', (b + 4) * 4, 3, key(n) + 12 * (b % 4 == 3), .30 if b % 2 == 0 else .17, .4 if b % 2 else -.3)
        for b in (0, 8, 16, 24): s.note('bell', b * 4, 5, 'D6', .10, .5); s.note('bell', b * 4 + 1, 5, 'A5', .08, .5)
        return s
    s.line('box', 16, ' | '.join(VELL_A), .50, pan=-.15); s.line('box', 48, ' | '.join(VELL_B), .44, pan=-.15); s.line('box', 80, ' | '.join(VELL_C), .52, pan=-.15)
    s.line('stop', 48, ' | '.join(VELL_B), .30, up=-12, pan=.25); s.line('santur', 80, ' | '.join(VELL_C), .26, up=-12, pan=.3)
    # somebody else in the lane, two bars later and a good deal quieter
    for b in (7, 15, 23): s.note('box', b * 4 + 2, .9, 'E6' if b == 15 else 'D6', .20, .55); s.note('box', b * 4 + 2.5, 1.2, 'D6' if b == 15 else 'A5', .16, .55)
    # hoods, humming: only in the middle, and only if you stand still
    for i, ks in enumerate(('G3 B3 D4', 'F#3 A3 D4', 'E3 G3 C4', 'D3 G3 B3', 'E3 G3 B3', 'E3 G3 C4', 'D3 G3 B3', 'E3 A3 C#4')): s.chord('choir', 48 + i * 4, 3.9, ks, .20, .5, b=0)
    s.line('ney', 80, "A4:3 r:1 | G4:3 r:1 | B4:2 D5:2 | A4:4 | F#4:2 B4:2 | G4:4 | A4:2 C#5:2 | D5:3 r:1", .22, pan=.45)
    # a key, turned in a lock that is kept oiled: twice round, and the bolt
    for b in (3, 11, 19, 27):
        for o, v in ((2.5, .10), (2.75, .13), (3, .11), (3.25, .15)): s.note('coin', b * 4 + o, .15, 2650.0, v, -.5, tight=True)
        s.note('clay', b * 4 + 3.5, .2, 1180.0, .26, -.5, tight=True)
    # keys, and something small being set down; and the hour, at both ends of the lane
    for b in range(2, BARS, 4): s.note('coin', b * 4 + 3.5, .3, 3100.0, .09, .6); s.note('clay', b * 4 + 1.5, .2, 2050.0, .10, -.6)
    for b, (x, y) in ((0, ('D6', 'A5')), (12, ('G5', 'D6')), (20, ('D6', 'A5')), (28, ('G5', 'E5')), (29, ('A5', 'E5'))): s.note('bell', b * 4, 4, x, .17, -.55); s.note('bell', b * 4 + 2, 4, y, .15, .55)
    return s


# ================================================================== the Tock: a song to hammer to, and the furnace knows the chorus
def tock(dream=False):
    s = Song('tock_dream' if dream else 'tock', BPM, BARS, hall=3.6 if dream else 1.5, wet=1.4 if dream else .75, seed=37, level=-18.0 if dream else -15.0)
    ticks(s, .12 if dream else .26)
    for b in range(0, BARS, 2): s.note('bellows', b * 4, 3.6, None, .30 if dream else .26, -.45 if b % 4 else .45)
    for b, ch in enumerate(CHORDS):
        t = b * 4
        if dream:
            s.note('gut', t, 2.4, at(ch, 0, 2, 'E'), .34)
            if not 12 <= b < 20: s.note('organ', t, 3.9, at(ch, 0, 2, 'E'), .13, -.3); s.note('organ', t, 3.9, at(ch, 2, 3, 'B') - 12, .10, .3)        # (it breathes the chords even when it has no tune)
            continue
        # oom from the floor, pah from the bench
        s.note('bass', t, .9, at(ch, 0, 2, 'E'), .62); s.note('bass', t + 2, .9, at(ch, 2, 2, 'E'), .52); s.note('gut', t, .9, at(ch, 0, 2, 'E'), .50); s.note('gut', t + 2, .8, at(ch, 2, 2, 'E'), .42)
        if b >= 2:
            for o in (1, 3): s.chord('organ', t + o, .38, [at(ch, i, 4, 'B') - 12 for i in range(3)], .30, .5); s.chord('oud', t + o, .4, [at(ch, i, 4, 'D') - 12 for i in range(3)], .24, .5)
        if b >= 2: s.chord('stop', t + 3.5, .3, [at(ch, 1, 4, 'D'), at(ch, 2, 4, 'D')], .26, .5)
        # feet, hammers, and everything on the shelf that will ring
        s.note('feet', t, .4, None, .52); s.note('feet', t + 2, .4, None, .44); s.note('kick', t, .3, None, .42)
        if b >= 1: s.note('anvil', t + 1, 1, 740.0, .30, .35); s.note('anvil', t + 3, 1, 880.0 if b % 2 else 660.0, .26, -.35)
        s.hits('clay', t, '..o.x.o...o.x.oo' if b % 2 else '..o.x.o...o.xoo.', .20, .25, pan=.55); s.hits('cow', t, 'x...o...x..o....', .15, .25, k=620.0, pan=-.55)
        if b >= 4: s.hits('pot', t, 'x..x..x.', .28, k=118.0, pan=-.2); s.hits('tek', t, '.o.o.oxo', .16, pan=.3)
        if b % 8 == 3: s.roll('side', t + 2, 2, None, .10, .34, .125, .1)
    if dream:
        # nobody is singing. The furnace is doing the chorus by itself
        s.line('organ', 48, ' | '.join(TOCK_B), .30, up=-12, legato=1.0); s.line('organ', 48, ' | '.join(TOCK_B), .12, legato=1.0, pan=.4)
        return s
    s.line('horn', 16, ' | '.join(TOCK_A), .60, pan=-.15); s.line('zurna', 16, ' | '.join(TOCK_A), .20, pan=.25)
    # all of them
    s.line('men', 48, ' | '.join(TOCK_B), .66, up=-12, b=2, pan=-.1); s.line('choir', 48, ' | '.join(TOCK_B), .36, b=2, pan=.25); s.line('horn', 48, ' | '.join(TOCK_B), .44, up=-12, pan=.2); s.line('tpt', 48, ' | '.join(TOCK_B), .30, pan=.1)
    for i, ks in enumerate(('D4 G4', 'D4 F#4', 'C4 E4', 'B3 G4', 'B3 E4', 'C4 E4', 'B3 D4', 'A3 E4')): s.chord('men', 48 + i * 4, 3.6, ks, .34, .6, b=1)
    s.line('tpt', 80, ' | '.join(TOCK_C), .46, pan=.15); s.line('horn', 80, ' | '.join(TOCK_C), .56, pan=-.2); s.line('zurna', 80, ' | '.join(TOCK_C), .22, pan=.3)
    # a second voice over the last eight, for whoever could not wait for it
    s.line('horn', 80, "F#4:2 A4:2 | E4:2 G4:2 | D4:2 G4:2 | F#4:2 r:2 | D4:2 B4:2 | B3:2 G4:2 | E4:2 A4:2 | F#4:2 r:2", .30, pan=.45)
    for b, tx in ANSWER.items(): s.line('men', b * 4 + 2, tx, .62, b=2, c=1, legato=.6); s.line('men', b * 4 + 2, tx, .40, up=-12, b=2, c=1, legato=.6, pan=.3)
    # in, and round again
    s.line('gut', 0, "D3:1 A2:1 D3:1 A2:1 | D3:1 F#3:.5 E3:.5 D3:1 A2:1 | C3:1 G2:1 C3:1 E3:1 | D3:1 A2:1 B2:.5 C#3:.5 D3:1", .50, pan=.1)
    s.hits('anvil', 112, 'x..x..x.', .30, k=740.0, pan=.3); s.hits('anvil', 116, 'x..x..xx', .34, k=880.0, pan=-.3); s.chord('horn', 112, 1.3, 'C4 E4 G4', .46); s.chord('horn', 113.5, 1.3, 'C4 E4 G4', .46); s.chord('horn', 116, 1.3, 'A3 C#4 E4', .50); s.chord('horn', 117.5, .9, 'A3 C#4 E4', .50)
    s.line('tpt', 118, "A3:.5' B3:.5' C#4:1", .5); s.note('crash', 48, 3, None, .16, .3); s.note('crash', 80, 3, None, .20, -.3)
    return s


# ================================================================== the Rook: for people who can stand still
def rook(dream=False):
    s = Song('rook_dream' if dream else 'rook', BPM, BARS, hall=5.5 if dream else 4.6, wet=1.6 if dream else 1.35, seed=41, level=-18.5 if dream else -16.5)
    for b, ch in enumerate(CHORDS): s.note('drone', b * 4, 3.9, at(ch, 0, 2, 'C'), .24 if dream else .32)
    # bells on a collar, and the big one
    for b, k, v in ((0, 'D4', .34), (2, 'A3', .22), (12, 'G3', .30), (14, 'E4', .18), (20, 'D4', .34), (28, 'C4', .22), (29, 'A3', .26)): s.note('bell', b * 4, 9, k, v * (.6 if dream else 1), .3 if b % 4 else -.3)
    for b in range(1, BARS, 3): s.note('swing', b * 4 + 1.5, 2.6, None, .10 if dream else .16, .6 if b % 2 else -.6)           # (a wing, moved a little)
    if dream:
        for b in (4, 9, 16, 22): s.note('ney', b * 4, 7, at(CHORDS[b], 2, 4), .16, .4 if b % 2 else -.4)
        return s
    s.note('gong', 0, 12, 'D2', .36, 0, b=.9); s.note('gong', 80, 12, 'D2', .40, 0, b=.9)
    for st, part, up in ((16, ROOK_A, 0), (48, ROOK_B, 0), (80, ROOK_C, 0)): s.line('men', st, ' | '.join(part), .56, b=1, legato=.99, accent=0); s.line('horn', st, ' | '.join(part), .36, legato=.99, accent=0, pan=.2)
    s.line('men', 80, ' | '.join(ROOK_C), .36, up=-12, b=1, legato=.99, accent=0); s.line('shofar', 48, "D4:4 r:12 | E4:4 r:12", .34, pan=-.4); s.line('choir', 80, "A4:4 | G4:4 | G4:4 | F#4:4 | F#4:4 | G4:4 | E4:4 | F#4:4", .26, b=0, legato=1.0, accent=0)
    # what is under them: an organ of stone, two notes and never a third
    for b, ch in enumerate(CHORDS):
        if b < 4: continue
        r, f = at(ch, 0, 2, 'C'), at(ch, 2, 3, 'C') if ch in ('D', 'C', 'G') else at(ch, 2, 3, 'B'); s.note('organ', b * 4, 3.95, r, .26, -.2); s.note('organ', b * 4, 3.95, r + 7, .20, .2)
        if b >= 12: s.note('bass', b * 4, 3.8, r, .30)
        if b >= 20: s.note('timp', b * 4, 1.5, r if r >= key('E2') else r + 12, .30); s.chord('str', b * 4, 3.95, [at(ch, 0, 3, 'G'), at(ch, 2, 3, 'G')], .30, .6)
    # a storm, a long way off, which knows them
    for b, v in ((3, .26), (11, .34), (19, .44), (27, .36)): s.roll('timp', b * 4, 4, 'D2', .06, v, .25); s.note('boom', b * 4 + 4, 3, None, v * .7, .2)
    s.line('box', 64, "r:3 B5:1 | r:4 | r:3 D6:1 | r:4", .12, pan=.6)          # (a drop, off the end of a nose)
    return s


# ================================================================== and all three: the clock on the square
def clock():
    s = Song('clock', BPM, BARS, hall=3.4, wet=1.1, seed=43, level=-14.5, loop=False)
    ticks(s, .34, 0, 28)
    # one after another, each as if it were alone
    s.line('box', 0, "A5:.5 B5:.5 A5:1 F#5:1 r:1 | A5:.5 B5:.5 D6:1 B5:1 A5:1 | G5:1.5 E5:.5 C5:1 r:1 | F#5:1 A5:1 D6:2", .46, pan=-.3)
    for st, v, t, r in ((16, VELL_A, TOCK_A, ROOK_A), (48, VELL_B, TOCK_B, ROOK_B), (80, VELL_C, TOCK_C, ROOK_C)):
        full = st > 16; s.line('box', st, ' | '.join(v), .52, pan=-.35); s.line('santur', st, ' | '.join(v), .28, pan=-.35)
        s.line('horn', st, ' | '.join(t), .50 if full else .34, pan=.25); s.line('men', st, ' | '.join(r), .52 if full else .34, b=1, legato=.99, accent=0); s.line('organ', st, ' | '.join(r), .22, up=-12, legato=.99, accent=0)
        if full: s.line('tpt', st, ' | '.join(t), .34, pan=.3)
    s.line('men', 48, ' | '.join(TOCK_B), .46, up=-12, b=2, pan=.2); s.line('choir', 48, ' | '.join(TOCK_B), .34, b=2, pan=.3); s.line('choir', 80, ' | '.join(TOCK_C), .40, b=2, pan=.1); s.line('choir', 80, ' | '.join(VELL_C), .26, up=-12, b=0, pan=-.3)
    for b, ch in enumerate(CHORDS[:28]):
        t = b * 4; r = at(ch, 0, 2, 'C')
        if b >= 4: s.note('gut', t, 1.4, r, .44); s.note('gut', t + 2, 1.2, at(ch, 2, 2, 'E'), .36)
        for o, i in ((.5, 1), (1.5, 2), (2.5, 3), (3.5, 2)): s.note('lyre', t + o, 1.1 if o < 3 else .46, arp(ch, i, 4), .24, -.2)
        if b >= 12: s.note('bass', t, 3.6, r, .44); s.note('feet', t, .4, None, .40); s.note('feet', t + 2, .4, None, .32); s.note('anvil', t + 1, 1, 740.0, .20, .45); s.note('anvil', t + 3, 1, 880.0, .17, -.45); s.chord('str', t, 3.9, [at(ch, i, 4, 'B') - 12 for i in range(3)], .32, .7)
        if b >= 20: s.note('timp', t, 1.5, r if r >= key('E2') else r + 12, .44); s.hits('side', t, 'x..ox..o', .20); s.note('taiko', t, 1, 'D2', .40)
    for b, k in ((4, 'D4'), (12, 'D5'), (20, 'D4')): s.note('bell', b * 4, 8, k, .36, -.2)
    s.note('crash', 48, 3, None, .22, .3); s.note('crash', 80, 4, None, .34, -.3); s.roll('timp', 76, 4, 'A2', .10, .62, .25); s.roll('timp', 104, 4, 'A2', .12, .70, .25); s.note('riser', 76, 4, 'D2', .30)
    # home, all of it, and then only the clock
    s.chord('str', 108, 9, 'D3 A3 D4 F#4 A4', .44, .7); s.chord('choir', 108, 8, 'D4 F#4 A4 D5', .40, .6, b=2); s.chord('men', 108, 8, 'D3 A3', .46, .3, b=1); s.chord('horn', 110, 6, 'D4 F#4 A4', .40, .4); s.note('gong', 108, 10, 'D2', .44, 0, b=.9); s.note('crash', 108, 5, None, .34, .2)
    for h, v in ((112, .30), (114, .26), (116, .20), (118, .13)): s.note('clock', h, .2, 2300.0 if h % 4 == 0 else 1750.0, v, 0, tight=True)
    return s


TUNES = {'vell': vell, 'vell_dream': lambda: vell(True), 'tock': tock, 'tock_dream': lambda: tock(True), 'rook': rook, 'rook_dream': lambda: rook(True), 'clock': clock}

if __name__ == '__main__':
    import numpy as np
    score.OUT = sys.argv[1]
    for n in sys.argv[2:] or list(TUNES):
        s = TUNES[n](); x = score.master(s.play(), s.level, s.loop); size = score.save(n, x)
        print(f'{n}: {len(x) / score.SR:.2f} s, {len(s.ev)} notes, {size // 1024} KB, {score.loud(x):.1f} LUFS, peak {np.abs(x).max():.2f} | ' + ' '.join(f'{k} {20 * np.log10(v[0] + 1e-6):.0f}' for k, v in s.stats.items() if v[0] > 1e-6), flush=True)
