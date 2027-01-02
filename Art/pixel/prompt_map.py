"""The Prompt of Dilmun, as she lies on the breakwater of Ashkel: grain ship, thirty years in the trade and never once
late. She came in on the hour, forty nights ago, in the dark, with no fire to steer by, and found the harbour with her
bow. Her bow is up on the stones and dry. Her stern is on the sand, under water.

The plan is the ship, twice: her deck, and under it her hold, bow to the north.

      THE DECK            BELOW
     foredeck            cable tier
      waist              fore hold
     afterdeck           great hold
   master's cabin           "

Awake, the sea stands in her to a line that slants across both: the south and west of her are under it, and what is
under it cannot be walked. Asleep there is no sea (it has not slept since the Horn), and the whole of her is dry.
The way in is the hole in her port quarter where the barley ran out: from the bottom of the harbour, and so only for a
dreamer. A man who wants to be awake in her has to wake where something stands out of the water.

  python3 prompt_map.py"""
import math
import sys
sys.path.insert(0, '/srv/Wakefire/Art/pixel')
import numpy as np
from scipy import ndimage
import kit
import town
import dkit
import mapkit
import ship as sp
import harbour as hb
from dkit import Floor, NW, SW, EW, CW, CH, DW, DH, PX, SIDE0, SIDE1
from forge import Model, M, hash2, fbm, m_planks, m_mottle

SEA = "sea_awake"
# ---- her lines (pixels down a column of cells; the same for the deck and for the hold under it)
YS, YM0, YM1, YE = 40, 330, 640, 884        # the stem; where her sides run parallel from and to; the end of her stern
HWD = 186                                   # half her breadth on deck, at its widest
BELOW = 0.93                                # the hold is that much narrower: the thickness of her side
DECK_CX, HOLD_CX = CW // 2, CW + CW // 2    # the middle line of each
# the sea in her, awake: everything south of a line that slants down to the east (she lies over on her port bilge)
SLANT = 0.5
LINE_DECK, LINE_HOLD = 500, 458             # where that line crosses the middle of the deck, and of the hold
SHALLOW = 13                                # this far past the line it is ankle deep, and walked through
# ---- round her bow (the foredeck's cell): the top of the mole, the crack between it and her side, the stones under her forefoot
KERB = (320, 50, 416, 126)                  # the top of the mole, level with her deck, running off east: x0, y0, x1, y1
GAP_Y = (100, 124)                          # the rows the brow goes across at; the crack runs from her side to the kerb
FACE = 24                                   # how far the kerb stands over the stones below it
POCKET = (306, 150, 398, 206)               # the stones under her bow, a man's height and a half down
HOP_Y = (160, 178)                          # where her rail is stove in, over them
# ---- the hole in her port quarter, and what stands out of the water in her
BREACH_Y = (784, 818)
ISLES = {'breach': (512, 770, 22, 15), 'mid': (612, 664, 27, 18)}       # heaps of barley gone hard: x, y, rx, ry
BUNK = (292, 722, 392, 784)                 # the master's berth: a locker as high as a table across the high corner of his cabin, where there is still air


def half(y, k=1.0):
    """Half the breadth of her, y pixels down the column."""
    y = np.asarray(y, float)
    bow = np.clip((y - YS) / float(YM0 - YS), 0, 1) ** 0.62
    stern = 1 - 0.53 * np.clip((y - YM1) / float(YE - YM1), 0, 1) ** 2.4
    return HWD * k * np.where(y < YM0, bow, np.where(y <= YM1, 1.0, stern))


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


class Ship(Floor):
    """The Prompt. Her rooms are cut out of her own outline, not out of boxes."""
    four = False

    def setup(self):
        H, W = self.H, self.W
        self.yy, self.xx = np.mgrid[0:H, 0:W]
        col = self.xx // CW
        cx = np.where(col == 0, DECK_CX, HOLD_CX)
        k = np.where(col == 0, 1.0, BELOW)
        self.dx = self.xx + 0.5 - cx                                   # how far east of her middle line
        self.inside = np.abs(self.dx) <= half(self.yy, 1.0) * k        # within her sides
        line = np.where(col == 0, LINE_DECK, LINE_HOLD)
        self.depth = self.yy - (line + SLANT * self.dx)                # how far past the water's edge (pixels); under 0 is dry
        self.isles = np.zeros((H, W), bool)                            # what stands out of the water
        self.extra = np.zeros((H, W), bool)                            # ground that is not her deck: the mole's kerb, the stones under her bow
        self.gap = np.zeros((H, W), bool)                              # the crack between her side and the mole (a drop, until the brow is across it)
        self.floors = {}
        xx, yy = self.xx, self.yy
        east = DECK_CX + half(yy)                                      # her starboard side, on deck
        fore = (xx < CW) & (yy < CH)
        def rect(q):
            return (xx >= q[0]) & (xx < q[2]) & (yy >= q[1]) & (yy < q[3])
        self.kerb = rect(KERB)
        self.gap = fore & (xx > east) & (xx < KERB[0]) & (yy >= GAP_Y[0]) & (yy < GAP_Y[1])
        self.face_k = rect((KERB[0], KERB[3], KERB[2], KERB[3] + FACE))
        self.pocket = rect(POCKET) & (xx > east + 7) & ~self.face_k
        self.hop = fore & (xx > east - 1) & (xx <= east + 4) & (yy >= HOP_Y[0]) & (yy < HOP_Y[1])
        self.port = fore & (xx > east - 3) & (xx <= east + 1) & (yy >= GAP_Y[0] + 2) & (yy < GAP_Y[1] - 2)     # the gangway: a gap in her rail
        self.extra = self.kerb | self.pocket | self.hop | self.port
        # the hole in her quarter: from her side out to the edge of the cell
        west = HOLD_CX - half(yy, BELOW)
        self.breach = (xx >= CW + EW + 2) & (xx < west + 3) & (yy >= BREACH_Y[0]) & (yy < BREACH_Y[1]) & (yy >= 2 * CH)
        for (x, y, rx, ry) in ISLES.values():
            self.isles |= ((xx + 0.5 - x) / rx) ** 2 + ((yy + 0.5 - y) / ry) ** 2 <= 1
        self.isles |= rect(BUNK) & self.inside

    # ---- the plan
    def lay(self):
        self.setup()
        T = self.T = self.m.lay(seed=self.seed)
        Bd = self.Bd = self.m.lay_bed(seed=self.seed + 50)
        H, W = self.H, self.W
        xx, yy = self.xx, self.yy
        T.put(T.all(), 'basalt', np.full((H, W), 0.0), 0.0)
        Bd.put(Bd.all(), 'basalt', np.full((H, W), 0.0), 0.0)
        self.bedmask = np.zeros((H, W), bool)
        for k, rm in enumerate(self.rooms.values()):
            sd = self.seed + 3 * k
            rm._sd = sd
            whole = T.rect(rm.ox, rm.oy, rm.w, rm.h)
            inner = T.rect(rm.ox + EW, rm.oy + NW, rm.w - 2 * EW, rm.h - NW - SW)
            fl = self.inside & inner
            # the doorways: through the face of the wall at the north, and the gap in the top of the one at the south
            ways = T.none()
            for l in self._north(rm):
                ways |= T.rect(self.door_x(l) - 17, rm.oy, 34, NW)
            for l in self._south(rm):
                ways |= T.rect(self.door_x(l) - 18, rm.oy + rm.h - SW - 2, 36, SW + 2)
            if rm.deck:
                # (the deck runs on under the sail and the awning: the band at the foot of the room is deck too)
                ways_deck = self.inside & T.rect(rm.ox + EW, rm.oy + rm.h - SW, rm.w - 2 * EW, SW)
            else:
                ways_deck = T.none()
            if rm.id == 'hold':
                fl = fl | self.breach
            self.floors[rm.id] = fl
            rm.fmask = fl | (self.extra & whole) | (self.gap & whole)
            rm.ways = ways
            rm.band = ways_deck
            if rm.deck:
                self.deck_look(T, Bd, rm, sd, whole, fl | ways | rm.band)
            else:
                self.hold_look(T, Bd, rm, sd, whole, fl | ways)
        self.bunk_look(T)
        return T

    def _wet(self, mask):
        """What of this the sea is over, awake (ankle deep does not count: a man walks through that)."""
        return mask & (self.depth > SHALLOW) & ~self.isles & ~self.extra & ~self.gap

    def _sea(self, T, mask, seed, deep=34.0):
        """Water standing in her (or round her): pale at its edge, dark a little way in."""
        if not mask.any():
            return
        X, Y = self.xx, self.yy
        d = np.clip(self.depth, 0, 1e9)
        wob = (fbm(X / 18.0, Y / 9.0, self.seed + seed, 2) - 0.5) * 6
        t = np.clip((d + wob) / deep, 0, 1)
        tone = 4.0 - np.round(t * 3.0 * 2) / 2
        swell = np.sin(Y * 0.55 + fbm(X / 26.0, Y / 26.0, self.seed + seed + 1, 2) * 7 + X * 0.05) > 0.88
        tone = tone + 0.5 * swell
        T.put(mask, 'water', tone, np.full((self.H, self.W), -1.0))

    def _awash(self, T, mask, seed):
        """The first of the water over a floor: the boards show through it, less and less."""
        d = self.depth
        band = mask & (d > 0) & (d < 26)
        show = band & ((d <= SHALLOW) | (BAYER[self.yy % 4, self.xx % 4] > ((d - SHALLOW) / 13.0) * 1.05))
        return show

    def deck_look(self, T, Bd, rm, sd, whole, fl):
        H, W = self.H, self.W
        xx, yy = self.xx, self.yy
        out = whole & ~self.inside
        # ---- round her: the stones of the mole close under her starboard bow, the sea everywhere else
        mole = out & ((self.dx > 0) | ((yy < 52) & (xx > 168))) & (yy < 2 * CH - 40 + (fbm(xx / 30.0, yy / 30.0, sd + 9, 2) - 0.5) * 30)
        T.cobbles(mole, seed=sd + 1, cell=13, ramp='cobble', base=2.4, jitter=1.5)
        T.hgt[mole] += 2.0
        big = mole & (fbm(xx / 14.0, yy / 12.0, sd + 31, 2) > 0.6)
        T.tone[big] += 0.7; T.hgt[big] += 1.5
        if rm.id == 'fore':
            # the top of the mole, dressed and level; its face; the stones under her forefoot; the crack her brow went down
            T.slabs(self.kerb, seed=sd + 11, rows=(18, 16, 20), wmin=22, wmax=34, ramp='cobble', base=4.3, jitter=0.9, whole=False, wear=0.5)
            T.hgt[self.kerb] = 3.0
            edge = self.kerb & ~ndimage.binary_erosion(self.kerb, iterations=2)
            T.tone[edge] += 0.8
            fk = self.face_k
            T.put(fk, 'cobble', 2.2 + 0.5 * (((yy - KERB[3]) // 8 + xx // 17) % 2) - 0.12 * (yy - KERB[3]), 0.0)
            T.tone[fk & (((yy - KERB[3]) % 8) == 7)] -= 1.0
            T.tone[fk & (((xx + ((yy - KERB[3]) // 8) * 9) % 17) == 0)] -= 0.8
            pk = self.pocket
            T.rock(pk, seed=sd + 12, base=2.3, ramp='cobble')
            T.hgt[pk] = 0.0
            T.contact(KERB[0], KERB[3], KERB[2], KERB[3] + FACE, reach=9, strength=1.5)
            sh = pk & ndimage.binary_dilation(self.inside, iterations=16)
            T.tone[sh] -= 0.9
            gp = self.gap
            T.put(gp, 'basalt', 0.6 + 0.6 * (hash2(xx // 3, yy // 2, sd + 15) > 0.82), -1.0)
            T.tone[gp & (yy < GAP_Y[0] + 2)] += 0.6
            mole = mole & ~(self.kerb | fk | pk | gp)
        sea = out & ~mole & ~(self.extra | self.gap | self.face_k)
        self._sea(T, sea & (self.depth > -60), sd + 2)
        T.put(sea & (self.depth <= -60), 'water', np.full((H, W), 1.0) + 0.5 * (np.sin(yy * 0.55 + xx * 0.05) > 0.9), np.full((H, W), -1.0))
        # (the sea is over everything outside her, whatever the line says: she is in it)
        T.put(sea, 'water', np.clip(T.tone, 0.0, 2.0), np.full((H, W), -1.0))
        # the fog-pale edge where it meets her side
        edge = sea & ndimage.binary_dilation(self.inside, iterations=3)
        T.tone[edge & (hash2(xx // 2, yy, sd + 4) < 0.6)] += 1.6
        # ---- the deck: boards running fore and aft, a margin plank inside the rail, the rail
        T.planks(fl, seed=sd, w=7, along='x', base=3.9, ramp='plank')
        butt = fl & ((yy + (xx // 7) * 37) % 61 == 0)
        T.tone[butt] -= 1.6
        d_in = ndimage.distance_transform_edt(self.inside)
        margin = fl & (d_in < 7)
        T.put(margin, 'plank', np.full((H, W), 3.1) + (hash2(xx // 3, yy // 9, sd + 5) - 0.5) * 0.7, 1.4)
        T.tone[fl & (np.abs(d_in - 7) < 0.6)] -= 1.5
        rail = whole & self.inside & (d_in < 3)
        T.put(rail, 'plank', np.full((H, W), 4.6), 3.2)
        # stanchions along the rail
        post = whole & self.inside & (d_in < 4) & ((yy % 26) < 3)
        T.put(post, 'plank', np.full((H, W), 5.4), 4.2)
        # ---- the sea on her, awake
        over = (fl | (whole & self.inside & (d_in < 7))) & (self.depth > 0) & ~self.isles
        show = self._awash(T, over, sd)
        self._sea(T, over & ~show, sd + 3)
        T.tone[show] -= 1.2
        wet = over & (self.depth > SHALLOW)
        # ---- the dream's: the same deck dry, with what forty nights under the sea leave on wood; and the bed, a long way down
        dry = (fl | (whole & self.inside & (d_in < 7))) & (self.depth > -6) & ~self.isles      # (a little further up than the sea: the foam's edge is the waking world's)
        self._dry(Bd, (fl | (whole & self.inside & (d_in < 7))) & (self.depth > -16), sd, kind='deck')
        wet = dry
        far = sea
        Bd.seabed(far, seed=sd + 7, base=1.8, weed=0.3)
        Bd.tone[far] = np.clip(Bd.tone[far] - 0.4, 0, 9)
        Bd.hgt[far] *= 0.4
        shade = far & ndimage.binary_dilation(self.inside, iterations=22)
        Bd.tone[shade] -= 0.9
        shade2 = far & ndimage.binary_dilation(self.inside, iterations=8)
        Bd.tone[shade2] -= 0.8
        self.bedmask |= wet | far

    def _dry(self, Bd, mask, sd, kind='deck'):
        """The same floor in the dream, where she has not shipped a drop: her boards, laid exactly as they are where she is dry, and nothing on them."""
        if not mask.any():
            return
        H, W = self.H, self.W
        xx, yy = self.xx, self.yy
        deck = kind == 'deck'
        Bd.planks(mask, seed=sd, w=7 if deck else 8, along='x', base=3.9 if deck else 3.0, ramp='plank')
        d_in = ndimage.distance_transform_edt(self.inside if deck else self.inside & (xx // CW == 1))
        if deck:
            Bd.tone[mask & ((yy + (xx // 7) * 37) % 61 == 0)] -= 1.6
            Bd.put(mask & (d_in < 7), 'plank', np.full((H, W), 3.1) + (hash2(xx // 3, yy // 9, sd + 5) - 0.5) * 0.7, 1.4)
            Bd.tone[mask & (np.abs(d_in - 7) < 0.6)] -= 1.5
            Bd.put(mask & (d_in < 3), 'plank', np.full((H, W), 4.6), 3.2)
        else:
            Bd.put(mask & (d_in < 30) & ((yy % 26) < 5), 'plank', np.full((H, W), 2.4) + 0.7 * ((yy % 26) == 0), 1.8)
            Bd.tone[mask & (d_in < 30) & ((yy % 26) == 5)] -= 1.2
            keel = mask & (np.abs(self.dx) < 6)
            Bd.put(keel, 'plank', np.full((H, W), 3.7) + (hash2(xx // 2, yy // 11, sd + 3) - 0.5) * 0.6, 2.2)
            Bd.tone[mask & (np.abs(np.abs(self.dx) - 6) < 0.6)] -= 1.6
            Bd.tone[keel & ((yy % 26) == 2) & (np.abs(self.dx) < 2)] -= 2.0

    def hold_look(self, T, Bd, rm, sd, whole, fl):
        H, W = self.H, self.W
        xx, yy = self.xx, self.yy
        # ---- her side, seen from within: the heads of the frames, dark
        T.put(whole & ~fl, 'basalt', np.full((H, W), 0.5), 0.0)
        skin = whole & ~fl & ndimage.binary_dilation(fl, iterations=7)
        T.put(skin, 'plank', np.full((H, W), 1.5) + 0.6 * ((yy % 26) < 5), 2.5)
        # ---- the floor of the hold: ceiling plank fore and aft, the frames showing at the turn of the bilge, the keelson
        T.planks(fl, seed=sd, w=8, along='x', base=3.0, ramp='plank')
        d_in = ndimage.distance_transform_edt(self.inside & (self.xx // CW == 1))
        frames = fl & (d_in < 30) & ((yy % 26) < 5)
        T.put(frames, 'plank', np.full((H, W), 2.4) + 0.7 * ((yy % 26) == 0), 1.8)
        T.tone[fl & (d_in < 30) & ((yy % 26) == 5)] -= 1.2
        keel = fl & (np.abs(self.dx) < 6)
        T.put(keel, 'plank', np.full((H, W), 3.7) + (hash2(xx // 2, yy // 11, sd + 3) - 0.5) * 0.6, 2.2)
        T.tone[fl & (np.abs(np.abs(self.dx) - 6) < 0.6)] -= 1.6
        bolt = keel & ((yy % 26) == 2) & (np.abs(self.dx) < 2)
        T.tone[bolt] -= 2.0
        # ---- the sea in her, awake
        over = fl & (self.depth > 0) & ~self.isles
        show = self._awash(T, over, sd)
        self._sea(T, over & ~show, sd + 3)
        T.tone[show] -= 1.0
        wet = over & (self.depth > SHALLOW)
        damp = fl & ~over & (self.depth > -26)
        T.tone[damp] -= 0.7
        # ---- what stands out of it: barley, run out of a split sack forty nights ago and set as hard as the sand
        for (x, y, rx, ry) in ISLES.values():
            dd = ((xx + 0.5 - x) / rx) ** 2 + ((yy + 0.5 - y) / ry) ** 2
            heap = fl & (dd <= 1)
            if heap.any():
                T.put(heap, 'straw', 3.3 + np.round((1 - dd) * 2.2 * 2) / 2 + (hash2(xx, yy, sd + 41) > 0.85) * 0.6, (1 - dd) * 5.0 + 0.5)
                rim = fl & (dd > 1) & (dd <= 1.25) & (hash2(xx, yy, sd + 42) > 0.45)
                T.put(rim & ~over, 'straw', 2.4, 0.4)
        # ---- the hole in her quarter
        br = self.breach & whole
        if br.any():
            edge = br & ~ndimage.binary_erosion(br, iterations=2)
            T.tone[edge] += 0.8
        # ---- the dream's
        self._dry(Bd, fl & (self.depth > -40), sd, kind='hold')
        if br.any():
            Bd.seabed(br & ~self.inside, seed=sd + 61, base=3.0, weed=0.4)
            spill = br | (fl & (((xx - (HOLD_CX - half(801, BELOW))) / 40.0) ** 2 + ((yy - 801) / 26.0) ** 2 <= 1))
            # (the barley that ran out by the hole: one heap of it, in three steps, the light on top)
            deep_ = ndimage.distance_transform_edt(spill)
            Bd.put(spill, 'straw', 3.0 + 0.8 * (deep_ > 3) + 0.8 * (deep_ > 9), 0.6 + np.minimum(deep_, 9) * 0.3)
        self.bedmask |= over | damp

    def bunk_look(self, T):
        xx, yy = self.xx, self.yy
        b = (xx >= BUNK[0]) & (xx < BUNK[2]) & (yy >= BUNK[1]) & (yy < BUNK[3]) & self.inside
        T.planks(b, seed=self.seed + 71, w=6, along='y', base=4.4, ramp='plank')
        T.hgt[b] += 5.0
        rim = b & ~ndimage.binary_erosion(b, iterations=2)
        T.tone[rim] += 0.7
        foot = ndimage.binary_dilation(b, iterations=5) & ~b & self.inside & (yy >= BUNK[3])
        T.put(foot, 'plank', np.full((self.H, self.W), 1.6) + 0.5 * ((xx % 6) == 0), 0.0)

    def _through(self, l):
        """What is seen in a doorway is the floor in front of it, carried on (Floor._through). In front of hers stands the sea: it stood on its head in the opening, and was there in the dream as well.
        So her boards go on through, dry, which is the dream's picture; and the sea is on them only as far as the sea comes."""
        m = self.m
        if l["side"] != 'n' or l["kind"] in dkit.SECRET or l["kind"] == 'wall' or self.cells.get((l["c"], l["r"])) is None or self.cells.get((l["c"], l["r"] - 1)) is None or m.bed_rgba is None:
            return Floor._through(self, l)
        a, n = m.ground.a, m.ground_n
        dx, end = self.door_x(l), l["r"] * CH + NW + 3
        box = (slice(end - int(round(dkit.DH * 16)), end + 2), slice(dx - dkit.DOOR // 2, dx + dkit.DOOR // 2))
        wet_a, wet_n = a.copy(), n.copy()
        on = m.bed_rgba[..., 3] > 0
        a[on] = m.bed_rgba[on]; n[on] = m.bed_n[on]                      # (the dream's floor in front of it ...)
        Floor._through(self, l)
        dry_a, dry_n = a[box].copy(), n[box].copy()
        a[...] = wet_a; n[...] = wet_n
        Floor._through(self, l)                                           # (... and the waking one)
        d = self.depth[box]; sea = d > 0
        m.bed_rgba[box][sea] = dry_a[sea]; m.bed_n[box][sea] = dry_n[sea]
        m.bed.rid[box[0].start:box[0].stop, box[1].start - 8:box[1].stop + 8] = m.bed.names.index('plank')      # (and wood to walk on; the picture is made already)
        boards = (d <= SHALLOW) | (BAYER[self.yy[box] % 4, self.xx[box] % 4] > ((d - SHALLOW) / 13.0) * 1.05)
        damp = (boards & (d > 0))[..., None]
        show = np.where(damp, (dry_a * 0.8).astype(np.uint8), dry_a); show[..., 3] = 255
        a[box] = np.where(boards[..., None], show, a[box]); n[box] = np.where(boards[..., None], dry_n, n[box])

    # ---- her walls, after the bake
    def _bake_shaped(self, rm, holes):
        m = self.m
        cx = rm.ox + rm.w // 2
        y = rm.oy + NW
        hb_ = float(half(y, 1.0 if rm.deck else BELOW))
        width = min(rm.w, int(2 * hb_) + (8 if not rm.deck else 0))
        x0 = cx - width // 2
        doors = [(self.door_x(l) - x0) / 16.0 for l in holes if l["kind"] not in dkit.SECRET]
        face = self.face(rm, width / 16.0, doors)
        if face is not None:
            m.set_into_ground(face, x0, y, seed=rm._sd)
            rm._faces.append((x0, y, width, [self.door_x(l) for l in holes]))
        # where a man may stand: her floor and the ways through; the rest is her side, a wall, or the sea round her
        free = (rm.fmask | rm.ways)[rm.oy:rm.oy + rm.h, rm.ox:rm.ox + rm.w]
        self._boxes(rm.ox, rm.oy, ~free)

    def _boxes(self, ox, oy, solid, layer=0, kind=None, need=None, cell=1):
        """A mask as few boxes as will do: runs along each row, stacked while they stay the same."""
        m = self.m
        h = solid.shape[0]
        open_runs = {}
        for y in range(h + 1):
            runs = []
            if y < h:
                row = solid[y]
                edges = np.flatnonzero(np.diff(np.concatenate(([0], row.view(np.int8), [0]))))
                runs = [(int(a), int(b)) for a, b in zip(edges[::2], edges[1::2])]
            nxt = {}
            for run in runs:
                nxt[run] = open_runs.pop(run) if run in open_runs else y
            for (a, b), y_from in open_runs.items():
                m.solid(ox + a * cell, oy + y_from * cell, ox + b * cell, oy + y * cell, layer, kind, need)
            open_runs = nxt

    def _door(self, i, l):
        if l["kind"] != 'flap':
            return Floor._door(self, i, l)
        # the way through the sail, let down and laced: it answers to a rope cut on its far side, as a grille answers to a flag
        m = self.m
        dx, y = self.door_x(l), l["r"] * CH
        self._overlay(f"{self.name}_lintel_{i}", dx - 26, y, dx + 26, y + NW - 30, y + NW)
        data = {"id": l["id"], "text": l.get("when", ""), "who": ""}
        m.model("pr_flap", sp.flap(), dx, y + NW + 3, box=(-20, -7, 20, 0), kind="bars", data=data, shadow=False)
        m.model("pr_flap_back", sp.flap(h=1.2), dx, y - 3, box=(-20, -11, 20, 0), kind="bars", data=data, shadow=False)

    def face(self, rm, length, doors):
        if rm.id in ('fore', 'tier'):
            return None
        if rm.id == 'waist':
            return sp.sail_wall(length, doors)
        if rm.id == 'after':
            return sp.awning_front(length, doors)
        if rm.id == 'cabin':
            return sp.cabin_front(length, doors)
        cx = rm.w / 32.0
        x0 = (rm.ox + rm.w // 2 - length * 8)
        tide = None
        y = rm.oy + NW
        d0 = y - (LINE_HOLD + SLANT * (x0 + 0.5 - HOLD_CX))                 # how deep the water is at the wall's west end
        if d0 > -40:
            tide = lambda X, d0=d0: np.clip((d0 - SLANT * X * 16.0) / 16.0 * 0.5, -1, 2.4)
        hang = {'tier': [(2.2, 'coil'), (4.0, 'coil'), (length - 2.6, 'lamp')], 'forehold': [(3.0, 'tally'), (length - 3.0, 'lamp')], 'hold': [(length - 2.4, 'lamp')]}.get(rm.id, ())
        return sp.bulkhead(length, doors, tide=tide, seed=rm._sd, hang=hang)


# the fore hold's loose jars and the Holdfasts by them (sizes in map pixels, from LooseJar.cs, Holdfast.cs and Anchor.cs)
JAR_ROWS = (118, 154, 190)
JAR_HX, JAR_HY = 8, 10                  # a jar on its side: half 0.46 x 0.6 tiles, rounded up
HF_HX, HF_HY = 5, 3                     # a Holdfast lying: half 0.28 x 0.14 tiles, rounded up
SENSE_PX = 2.7 * 16                     # Holdfast.Sense: how far off it feels a jar go by
ANCHOR_REACH = 2.0                      # tiles in front of him the anchor finds a thing (Step 1.15 + 0.95, less a little)


def solids_of(m):
    """Everything a jar or a Holdfast can not be in, waking (map pixels, x0, y0, x1, y1): walls, water and solid props."""
    R = [(b[0], b[1], b[2], b[3]) for b in m.boxes if b[4] in (0, 1) and not (len(b) > 6 and b[6])]
    R += [(o['x'] + o['bx0'], o['y'] + o['by0'], o['x'] + o['bx1'], o['y'] + o['by1']) for o in m.objects
          if o.get('solid') and o.get('layer', 0) in (0, 1) and not o.get('need')]
    return R


def clear_spot(m, x, y, hx, hy, extra=(), most=12):
    """The nearest place to (x, y), at most `most` pixels off, where a box of half size hx, hy is in nothing."""
    R = solids_of(m) + list(extra)
    for r in range(0, most + 1):
        for dx in range(-r, r + 1):
            for dy in (-r, r) if abs(dx) != r else range(-r, r + 1):
                qx, qy = x + dx, y + dy
                if not any(qx - hx < q[2] and qx + hx > q[0] and qy - hy < q[3] and qy + hy > q[1] for q in R):
                    return qx, qy
    raise AssertionError(f"no room near {x},{y}")


def seg_dist(x, y, a, b, ry):
    """How far (x, y) is from the line a jar rolls along: the row ry, from a to b."""
    cx = min(max(x, a), b)
    return ((x - cx) ** 2 + (y - ry) ** 2) ** 0.5


def stillable(feels, n, anchors=1):
    """Whichever jar each Holdfast takes (one each, a jar it can feel), are the jars left over few enough for the anchor?"""
    import itertools
    choices = [f + [None] if not f else f for f in feels]
    for pick in itertools.product(*choices):
        taken = [j for j in pick if j is not None]
        if len(taken) != len(set(taken)):
            continue                    # (two can not hold the one jar: the second waits for another)
        if n - len(taken) > anchors:
            return False
    return True


def clear_run(m, y, x0, x1, hx=8, hy=10):
    """The longest stretch of the row y (map pixels) a great jar on its side can roll along in the waking world without
    meeting anything solid: (length, west end, east end)."""
    R = [(b[0], b[1], b[2], b[3]) for b in m.boxes if b[4] in (0, 1) and not (len(b) > 6 and b[6])]
    R += [(o['x'] + o['bx0'], o['y'] + o['by0'], o['x'] + o['bx1'], o['y'] + o['by1']) for o in m.objects
          if o.get('solid') and o.get('layer', 0) in (0, 1) and not o.get('need')]
    best, cur = (0, 0, 0), None
    for x in range(x0, x1):
        if any(x - hx < r[2] and x + hx > r[0] and y - hy < r[3] and y + hy > r[1] for r in R):
            cur = None
            continue
        cur = (cur[0], x) if cur else (x, x)
        best = max(best, (cur[1] - cur[0], cur[0], cur[1]))
    return best


def slabs_of(rm, cx, k):
    """Her outline inside a room, as a few slabs, for the plan on the map page."""
    out = []
    y = NW
    while y < rm.h - SW:
        y1 = min(rm.h - SW, y + 20)
        hw = float(half(rm.oy + (y + y1) / 2.0, k))
        x0, x1 = max(EW, int(cx - hw)), min(rm.w - EW, int(cx + hw))
        if x1 - x0 > 8:
            out.append((x0, y, x1, y1))
        y = y1
    return out


def prompt():
    F = Ship("prompt", 2, 4, 'ship', dungeon='prompt', label='1', order=1, music='sea', seed=233)
    fore = F.room("fore", 0, 0, name="The Foredeck", opts="sky")
    waist = F.room("waist", 0, 1, name="The Waist", opts="sky")
    after = F.room("after", 0, 2, name="The Afterdeck", opts="sky")
    cabin = F.room("cabin", 0, 3, name="The Master's Cabin", opts="dim")
    tier = F.room("tier", 1, 0, name="The Cable Tier", opts="dim")
    forehold = F.room("forehold", 1, 1, name="The Fore Hold", opts="dim")
    hold = F.room("hold", 1, 2, 1, 2, name="The Great Hold", opts="dim")
    for rm in F.rooms.values():
        rm.deck = rm.id in ('fore', 'waist', 'after')
        rm.floor = slabs_of(rm, rm.w // 2, 1.0 if rm.c == 0 else BELOW)
    fore.mark = "mini"
    # the way through the sail is laced shut on its far side: only somebody on the foredeck can let it go
    F.link(0, 0, 's', 'flap', id="pr_flap", when="on:pr_lacing")
    F.link(0, 1, 's')
    F.link(0, 2, 's', 'bars', id="pr_cabin", when="flag:dead_pr_bower")
    F.link(1, 0, 's')
    F.link(1, 1, 's')
    F.lay()
    F.m.bake_bed(F.bedmask)
    F.bake()
    m = F.m
    put = lambda rm, key, model, x, y, **kw: m.model(key, model, rm.ox + x, rm.oy + y, **kw)

    # ================================================================ the sea, to anybody awake
    # a wall of water he cannot walk into, and going in if he wakes over it
    for rm in F.rooms.values():
        fl = rm.fmask | rm.ways | getattr(rm, 'band', F.T.none())
        wet = F._wet(fl)[rm.oy:rm.oy + rm.h, rm.ox:rm.ox + rm.w]
        g = wet[:wet.shape[0] // 4 * 4, :wet.shape[1] // 4 * 4].reshape(wet.shape[0] // 4, 4, wet.shape[1] // 4, 4).mean((1, 3)) > 0.5
        F._boxes(rm.ox, rm.oy, g, 0, "sea", None, cell=4)

    # ================================================================ the foredeck: where the cable is made fast
    east = lambda y: DECK_CX + float(half(y))
    # the two bitts (the Best Bower's whole fight is these two posts: they stand clear of everything)
    for k, bx in enumerate((208 - 54, 208 + 54)):
        put(fore, "pr_bitt", sp.bitt(k), bx, 152, box=(-5, -7, 5, 0), kind="look", data={"id": "pr_bitt"})
        m.marker("bitt", fore.ox + bx, fore.oy + 149, id=f"pr_bitt{k}")
    m.marker("enemy", fore.ox + 208, fore.oy + 84, who="bower", id="pr_bower", text="once")
    m.marker("hawse", fore.ox + 208, fore.oy + 58)
    # the fore scuttle: the ladder up from the cable tier comes out here
    sx, sy = 132, 182
    put(fore, "pr_scuttle", sp.hatch(1.5, 1.0), sx, sy, box=None, shadow=False)
    m.marker("warp", fore.ox + sx - 9, fore.oy + sy - 14, w=18, h=10, id="ladder", text="tier_ladder")
    m.spawn("fore_scuttle", fore.ox + sx, fore.oy + sy + 9, "down")
    # the lacing of the sail's way through, on this side of it
    put(fore, "pr_lacing", sp.lacing(), 208, 207, box=(-14, -4, 14, 0), kind="rope", data={"id": "pr_lacing"}, shadow=False)
    # ---- the gangway, the crack, the mole
    gx = int(east((GAP_Y[0] + GAP_Y[1]) / 2.0))
    gy = (GAP_Y[0] + GAP_Y[1]) // 2
    for y in range(GAP_Y[0], GAP_Y[1], 8):
        x0 = int(east(y + 4)) + 1
        m.solid(x0, y, KERB[0], y + 8, 0, "pit")
    put(fore, "pr_brow_socket", sp.brow_socket(), gx - 3, gy, box=None, kind="plankgap", data={"id": "pr_brow", "who": "brow"}, shadow=False)
    put(fore, "pr_brow_socket", sp.brow_socket(), KERB[0] + 1, gy, box=None, kind="plankgap", data={"id": "pr_brow", "who": "brow"}, shadow=False)
    span = (KERB[0] - gx + 14) / 16.0
    put(fore, f"pr_brow_laid", sp.gangplank(span), gx - 7, gy, box=None, kind="plank",
        data={"id": "pr_brow", "who": "brow", "text": f"{int(east(GAP_Y[0])) - 2},{GAP_Y[0] - 1},{KERB[0] + 1},{GAP_Y[1] + 1}"}, lights=False, shadow=False)
    put(fore, "pr_port_look", sp.port_posts(), gx - 5, gy + 12, box=None, kind="look", shadow=False,
        data={"id": "say", "need": "!on_pr_brow",
              "text": "The gangway: a gap in her rail, and two bronze shoes for the brow to ride in: the plank a crew walks ashore on.^The mole is three paces off, across a crack that goes down to the stones.| "
                      "The mate put the brow out at this port every night for thirty years. He put it out forty nights ago, on to a quay that was not there.~~"
                      "In the dream the gangway is as it always is at dusk: open, and waiting for a plank.^Three paces off, the top of the mole. A long way down between, something pale is lying on the stones."})
    # off her on to the mole, and so to the harbour
    # (as deep as half a man and a step: a way out answers to where his feet are, and his shoulder meets the end of the kerb first)
    m.exit(KERB[2] - 14, KERB[1] + 6, KERB[2], KERB[3] - 6, "harbour", "mole_brow")
    m.spawn("kerb", KERB[2] - 24, (GAP_Y[0] + GAP_Y[1]) // 2, "left")
    # ---- the stones under her forefoot: over the rail where it is stove in, and no way back up
    hx = int(east((HOP_Y[0] + HOP_Y[1]) / 2.0))
    m.solid(hx + 1, HOP_Y[0], hx + 5, HOP_Y[1], 0, f"ledge_e:{FACE}:anchor")
    m.marker("stove", hx, (HOP_Y[0] + HOP_Y[1]) // 2)
    put(fore, "pr_brow_broken", sp.brow_broken(), 356, 196, box=None, layer=1, kind="look",
        data={"id": "say", "text": "A plank as broad as a door, in two pieces, where it went down between the ship and the stones.^It was the brow: the way ashore.| It is not a way anywhere now."})
    put(fore, "pr_brow_dream", sp.gangplank(2.2), 340, 192, box=None, layer=2, kind="dreamthing", data={"id": "pr_browthing", "text": "brow"}, lights=False, shadow=False)
    F.chest(fore, 382, 176, "pr_stones", "shekels:100")
    for k, (x, y, r_, hgt) in enumerate(((304, 212, 0.55, 0.5), (398, 150, 0.5, 0.6), (402, 204, 0.6, 0.7))):
        put(fore, f"pr_rock_{k}", hb.sea_rock(k + 3, r_, hgt), x, y, box='foot')
    # her stem, and the hole her cable goes out through
    put(fore, "pr_stem", sp.stem_post(), 208, 60, box=(-5, -6, 5, 0), kind="look",
        data={"id": "say", "text": "Her stem post, and under it the hole her cable goes out through.^From here you can see the top of the mole, and over it the Harbour Fire, burning.| "
                                   "She was four lengths from seeing that, forty nights ago."})
    m.light(fore.ox + 360, fore.oy + 30, 9.0, (1.0, 0.72, 0.4), 0.75, flicker=True, h=3.0, need="on_harbour_fire")

    # ================================================================ the waist
    put(waist, "pr_mast", sp.mast_stump(), 208, 132, box=(-7, -8, 7, 0), kind="look",
        data={"id": "say", "text": "The stump of her mast.^The rest of it went over the side when she struck, and took the yard, the sail and the lookout's good name with it.~~"
                                   "In the dream the mast is standing, and the sail is set and drawing, and she is making five knots.^She has been making five knots for forty nights. She is very nearly there."})
    hx_, hy_ = 304, 178
    put(waist, "pr_hatch", sp.hatch(2.2, 1.5, cover=True), hx_, hy_, box=None, shadow=False)
    m.marker("warp", waist.ox + hx_ - 12, waist.oy + hy_ - 20, w=24, h=12, id="ladder", text="fh_ladder")
    m.spawn("waist_hatch", waist.ox + hx_, waist.oy + hy_ + 10, "down")
    for k, (x, y) in enumerate(((60, 150), (76, 142))):
        kit.pot(m, waist.ox + x, waist.oy + y, big=k == 0)
    put(waist, "pr_firebox", sp.firebox(), 112, 108, box=(-10, -10, 10, 0), kind="look",
        data={"id": "say", "text": "The cook's fire box. The pot is still on its three stones, and full to the brim.^Of sea.~~"
                                   "In the dream it is lentils, and they are done.^They have been done for forty nights. He is keeping them hot. Nobody is going to say he served late."})
    put(waist, "pr_coil", sp.cable_coil(1, 0.62), 330, 96, box=None, shadow=False)
    # her people, where they stopped (the waking world's), and where they think they are (the dream's)
    m.marker("npc", waist.ox + 136, waist.oy + 116, who="pr_cook")
    m.marker("npc", waist.ox + 300, waist.oy + 74, who="pr_lookout")
    m.marker("npc", waist.ox + 228, waist.oy + 152, who="pr_lookout_self")
    m.marker("npc", waist.ox + 262, waist.oy + 190, who="pr_mate")
    m.marker("npc", waist.ox + 150, waist.oy + 198, who="pr_helm")

    # ================================================================ the afterdeck
    ax, ay = 322, 92
    put(after, "pr_hatch_aft", sp.hatch(1.8, 1.3), ax, ay, box=None, shadow=False)
    m.marker("warp", after.ox + ax - 10, after.oy + ay - 18, w=20, h=11, id="ladder", text="gh_ladder")
    m.spawn("after_hatch", after.ox + ax, after.oy + ay + 10, "down")
    for side, x in ((-1, 208 - 150), (1, 208 + 150)):
        put(after, f"pr_oar_{'p' if side < 0 else 's'}", sp.steering_oar(side=side), x, 186, box=(-4, -5, 4, 0), layer=2, kind="look",
            data={"id": "say", "text": "One of her two steering oars, lashed amidships.^Somebody put her helm dead straight, and made it fast, and went forward to see what the shouting was about."})
    m.marker("npc", after.ox + 208, after.oy + 176, who="pr_helm_self")

    # ================================================================ the master's cabin
    F.bigchest(cabin, 322 - cabin.ox, 752 - cabin.oy, "pr_anchor", "anchor")
    put(cabin, "pr_table", sp.masters_table(), 112, 112, box=(-15, -13, 15, -1), layer=2, kind="look",
        data={"id": "say", "text": "The ship's log, on clay: the day's tablet, still soft.^{t}NIGHT THE FIRST. ASHKEL IN SIGHT. NO FIRE ON THE MOLE.{/}| {t}ENTERED HARBOUR AT DUSK PRECISELY.{/}^"
                                   "The last line is pressed deeper than the rest, by a man who meant it."})
    put(cabin, "pr_stool", sp.stool(), 112, 126, box=None, layer=2)
    put(cabin, "pr_bunk", sp.bunk(), 360 - cabin.ox, 746 - cabin.oy, box=(-17, -15, 17, 0), kind="look",
        data={"id": "say", "text": "The master's berth, in the high corner of his cabin, where there is still air.^The blanket is folded square, to the finger. He has not been in it.| He does not turn in until the cargo is ashore."})
    m.marker("npc", 356, 768, who="pr_master")
    F.plaque(cabin, 300, "{g}'MASTER. KNOCK.'{/}^Under it, smaller: {g}'AND WAIT.'{/}")
    m.marker("npc", cabin.ox + 112, cabin.oy + 95, who="pr_master_self")
    m.spawn("bunk", 322, 772, "up")

    # ================================================================ the cable tier
    lx, ly = 132, 170
    put(tier, "pr_ladder_foot", sp.ladder_foot(), lx, ly, box=(-6, -5, 6, 0), shadow=False)
    m.marker("warp", tier.ox + lx - 9, tier.oy + ly + 1, w=18, h=8, id="ladder", text="fore_scuttle")
    m.spawn("tier_ladder", tier.ox + lx, tier.oy + ly + 16, "down")
    m.light(tier.ox + lx, tier.oy + ly - 8, 4.5, (0.55, 0.62, 0.9), 0.5, flicker=False, h=2.0)
    put(tier, "pr_spares", sp.spare_anchors(1, 4), 150, 150, box=(-7, -9, 7, 0), kind="look",
        data={"id": "say", "text": "Her spare anchors: stone, one hole each, stowed flat. A ship her size carries a dozen.^There are four here.| "
                                   "Eight are out there somewhere on the ends of cables that parted, still doing the only thing they know."})
    for k, (x, y, r_) in enumerate(((262, 120, 0.7), (286, 176, 0.56))):
        put(tier, f"pr_coil_{k}", sp.cable_coil(k + 2, r_), x, y, box=None, shadow=False)
    F.chest(tier, 250, 190, "pr_tier", "shekels:50")
    for k, (x, y) in enumerate(((166, 110), (232, 150), (184, 190))):
        F.enemy(tier, "holdfast", x, y, f"pr_hf{k}")
    m.marker("cable", tier.ox + 208, tier.oy + 100)

    # ================================================================ the fore hold: three great jars, loose
    F.ladder(forehold, 304, "fh_ladder", "waist_hatch", h=2.5)
    # (her two Holdfasts in here are put by the jars' rows: see the end of build())
    # the master's own stores, behind a grille that lets go when nothing in the hold is moving
    gx_ = 112
    for px_ in (gx_ - 46, gx_ + 38):
        m.set_into_ground(sp.stores_side(52 / 16.0), forehold.ox + px_, forehold.oy + 100, seed=F.seed + px_)
        m.solid(forehold.ox + px_, forehold.oy + 48, forehold.ox + px_ + 8, forehold.oy + 100)
    F.bars(forehold, gx_, 104, "pr_stores", "flag:pr_jars_held", w=4.75,
           say="The last of the great jars stops.^For the first time in forty nights nothing in the fore hold is moving, and something that was waiting for that lets go.")
    F.chest(forehold, gx_, 84, "pr_vessel", "vessel")
    put(forehold, "pr_sacks_a", sp.sack_stack(3, 4, 3), 60, 204, box=(-20, -10, 20, 0))
    put(forehold, "pr_jars_a", sp.jar_row(3, 5), 348, 78, box=(-24, -9, 24, 0), kind="look",
        data={"id": "say", "text": "Barley, in jars as tall as a boy, each stopped with clay and sealed with the mark of a house in Dilmun.^Three of the rack are missing.| You can hear where they went."})

    # ================================================================ the great hold
    F.ladder(hold, 320, "gh_ladder", "after_hatch", h=2.5)
    bx0 = CW + EW + 2
    m.exit(bx0, BREACH_Y[0] + 2, bx0 + 8, BREACH_Y[1] - 2, "harbour", "wreck_breach", need="@dream")
    m.markers[-1]["need"] = "!dead_pr_bower"                    # (when she settles, the hole she was holed by is under her)
    ia = ISLES['breach']
    m.spawn("breach", bx0 + 40, (BREACH_Y[0] + BREACH_Y[1]) // 2, "right", dry="breach_dry")
    m.spawn("breach_dry", ia[0], ia[1] + 2, "down")
    # when she settles, what was left of her cargo goes into the hole she came by
    put(hold, "pr_breach_shut", sp.breach_plug(), bx0 + 40 - hold.ox, BREACH_Y[1] + 3 - hold.oy, box=(-40, -40, 24, 0), kind="plug", data={"id": "pr_plug"})
    ib = ISLES['mid']
    kit.chest(m, ib[0], ib[1] + 3, "pr_map", "map_prompt")
    F.chests.append({"id": "pr_map", "room": "hold", "big": False})
    for k, (x, y, n) in enumerate(((120, 150, 4), (300, 250, 4), (140, 268, 3), (296, 396, 4))):
        o = put(hold, f"pr_jars_{n}_{k % 2}", sp.jar_row(n, 11 + k % 2), x, y, box=(-8 * n - 2, -9, 8 * n + 2, 0), layer=2, kind="look",
                data={"id": "say", "text": "Barley, in jars as tall as a boy, each sealed with the mark of a house in Dilmun.^Forty nights under the sea, awake. Dry as the day they were stopped, asleep.| "
                                           "A seal is a promise. Dilmun keeps them."})
    for k, (x, y, c, t) in enumerate(((84, 236, 4, 3), (332, 150, 3, 2), (220, 300, 4, 3))):
        put(hold, f"pr_sacks_{c}{t}", sp.sack_stack(20 + c, c, t), x, y, box=(-6 * c - 2, -10, 6 * c + 2, 0), layer=2)
    put(hold, "pr_ingots", hb.ingots(3), 250, 190, box=(-8, -8, 8, 0), layer=2, kind="look",
        data={"id": "say", "text": "Copper, in the shape of ox-hides: twelve talents of it, for the smiths of Ashkel.^Each ingot has been tried with a chisel, and a merchant has scratched on it what he thought.| "
                                   "Most of them say {t}FINE.{/} One says {t}I WOULD LIKE A WORD WITH EA-NASIR.{/}"})
    m.marker("holdfirst", hold.ox + 208, hold.oy + 330)
    for k, (x, y) in enumerate(((150, 280), (270, 330), (200, 200))):
        F.enemy(hold, "holdfast", x, y, f"pr_gh{k}")

    # ================================================================ light: she has none of her own
    m.light(fore.ox + 60, fore.oy + 160, 7.0, (0.55, 0.62, 0.9), 0.45, flicker=False, h=2.0)
    m.light(waist.ox + 208, waist.oy + 150, 9.0, (0.55, 0.62, 0.9), 0.4, flicker=False, h=2.0)
    m.light(after.ox + 208, after.oy + 130, 9.0, (0.55, 0.62, 0.9), 0.4, flicker=False, h=2.0)
    # the dream's: the gold from under the sea, coming up through the hole in her
    m.light(bx0 + 20, 801, 11.0, (1.0, 0.76, 0.34), 0.8, flicker=False, h=0.4, layer=2)
    m.light(HOLD_CX, 640, 9.0, (1.0, 0.76, 0.34), 0.35, flicker=False, h=0.4, layer=2)
    m.spawn("start", *fore.p(208, 190), "down")
    # the three loose jars: each on a row of the fore hold with nothing across it, the length of the clear run (they roll
    # through nothing: it is measured here, against everything already put down, so that it stays true when the hold changes).
    # The rows are a jar's height and a man's width apart, so that he can stand between two of them and wait, or throw.
    rows = []
    for k, y in enumerate(JAR_ROWS):
        L, a, b = clear_run(m, forehold.oy + y, forehold.ox + 30, forehold.ox + CW - 30)
        assert L > 160, f"fore hold row {y}: only {L}px clear for a jar"
        rows.append((forehold.oy + y, a, b))
        m.marker("enemy", a + (b - a) * (k + 1) // 4, forehold.oy + y, who="loosejar", id=f"pr_jar{k}", text=f"beat:{a},{b}")
    for (y0, _, _), (y1, _, _) in zip(rows, rows[1:]):
        assert (y1 - y0) - 2 * JAR_HY >= 12, f"no room for him between the jar rows at {y0} and {y1}"
        assert (y1 - y0) / 2.0 / 16.0 <= ANCHOR_REACH, f"from between the rows at {y0} and {y1} the anchor does not reach"
    # her two Holdfasts in here: one by the stores, a short throw above the first row; one between the last two rows, by her
    # starboard side. Each where it can feel a jar go by and is in nothing; and whichever jars they take, the anchor can
    # take the one left: the hold can always be made still.
    bands = [(a - JAR_HX, ry - JAR_HY, b + JAR_HX, ry + JAR_HY) for ry, a, b in rows]
    feels = []
    for k, (x, y) in enumerate(((forehold.ox + 58, rows[0][0] - 24), (forehold.ox + 348, (rows[1][0] + rows[2][0]) // 2))):
        x, y = clear_spot(m, x, y, HF_HX, HF_HY, extra=bands)
        F.enemy(forehold, "holdfast", x - forehold.ox, y - forehold.oy, f"pr_fh{k}")
        feels.append([j for j, (ry, a, b) in enumerate(rows) if seg_dist(x, y, a, b, ry) < SENSE_PX * 0.8])
        print(f"  fore hold Holdfast {k} at {x},{y}: feels jar rows {feels[-1]}")
    assert stillable(feels, len(rows), anchors=1), f"the fore hold can not always be made still: the Holdfasts feel rows {feels}"
    F.save()


if __name__ == "__main__":
    prompt()
