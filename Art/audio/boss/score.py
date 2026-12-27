"""Writes the notes for the boss music and turns what synth.c plays into tracks that go round without a seam.
  python3 score.py <track> [<track> ...] | all      (tracks.py says what there is)      out: OUT/<name>.ogg and /tmp/bossmusic/<name>.wav"""
import os, struct, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BIN = '/tmp/wf_synth'; OUT = os.environ.get('MUSIC_OUT', '/srv/Wakefire/Assets/Wakefire/Resources/Music'); SR = 44100
STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
INST = {n: i for i, n in enumerate('str spic tbn horn tpt organ drone bass dbass bite men choir oud lyre santur tanbur gut stop zurna duduk ney shofar box bell gong anvil crash coin taiko doum tek side timp feet clap knock clay pot cow gourd boom bellows swing creak clock riser kick'.split())}
#        gain   hp  low shelf  peak 1          peak 2           high shelf   send width
CHAN = {'low': (1.0, 32, 90, 1.5, 260, -2.0, .8, 900, 1.0, .9, 6000, -4, .10, .35), 'str': (1.0, 150, 0, 0, 480, 1.5, .9, 2700, 1.5, .8, 8500, -2.0, .34, 1.7), 'brass': (1.0, 80, 0, 0, 520, 1.5, .9, 1700, 1.5, .8, 7500, -3.0, .30, 1.35),
        'voice': (1.0, 110, 0, 0, 300, -2.0, .8, 2900, 2.0, 1.0, 9000, 1.0, .50, 1.8), 'pluck': (1.0, 110, 0, 0, 240, 1.5, .8, 3200, 2.0, .8, 9000, 1.0, .22, 1.4), 'reed': (1.0, 160, 0, 0, 420, 1.0, .8, 3200, -1.5, .9, 9000, -2.0, .30, 1.3),
        'metal': (1.0, 180, 0, 0, 0, 0, 1, 0, 0, 1, 10000, -1.0, .36, 1.6), 'drum': (1.0, 34, 70, 1.5, 330, -2.5, .8, 3600, 2.0, .8, 0, 0, .13, 1.25), 'top': (1.0, 260, 0, 0, 0, 0, 1, 4200, 1.0, .8, 0, 0, .18, 1.5), 'fx': (1.0, 40, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, .30, 1.5)}
HOME = dict(str='str', spic='str', bite='str', tbn='brass', horn='brass', tpt='brass', organ='reed', drone='low', bass='low', dbass='low', men='voice', choir='voice', oud='pluck', lyre='pluck', santur='pluck', tanbur='pluck', gut='pluck', stop='pluck', zurna='reed', duduk='reed', ney='reed', shofar='brass',
            box='pluck', bell='metal', gong='metal', anvil='metal', crash='metal', coin='top', taiko='drum', doum='drum', tek='top', side='top', timp='drum', feet='drum', clap='top', knock='top', clay='top', pot='drum', cow='top', gourd='top', boom='fx', bellows='fx', swing='fx', creak='fx', clock='top', riser='fx', kick='drum')
# how much each has to be turned up or down for them all to sit where they belong (each was played by itself and measured)
CAL = {'str': 0.8, 'spic': 1.826, 'bite': 0.849, 'tbn': 0.936, 'horn': 0.776, 'tpt': 0.798, 'organ': 0.609, 'drone': 0.447, 'bass': 0.717, 'dbass': 1.102, 'men': 0.812, 'choir': 0.683, 'oud': 1.184, 'lyre': 0.585, 'santur': 0.737, 'tanbur': 0.485, 'gut': 0.601, 'stop': 1.343, 'zurna': 0.799, 'duduk': 0.9, 'ney': 0.652, 'shofar': 0.703, 'box': 0.352, 'bell': 0.282, 'gong': 0.265, 'anvil': 0.314, 'crash': 0.368, 'coin': 0.59, 'taiko': 0.327, 'doum': 0.287, 'tek': 1.119, 'side': 0.695, 'timp': 0.232, 'feet': 0.816, 'clap': 5.201, 'knock': 1.077, 'clay': 0.793, 'pot': 0.5, 'cow': 0.383, 'gourd': 0.602, 'boom': 0.312, 'bellows': 0.662, 'swing': 0.759, 'creak': 4.083, 'clock': 0.924, 'riser': 1.009, 'kick': 0.397}
VOWEL = {'oo': 0, 'oh': 1, 'ah': 2, 'eh': 3}


def key(n):
    if not isinstance(n, str): return n
    k, i = STEP[n[0]], 1
    while i < len(n) and n[i] in '#b': k += 1 if n[i] == '#' else -1; i += 1
    return 12 * (int(n[i:]) + 1) + k


def hz(k): return 440.0 * 2 ** ((key(k) - 69) / 12)


class Song:
    """bpm counts quarter notes; everything is placed in beats. bars: a list of how many beats each bar has, or a number of bars of `beats`."""
    def __init__(self, name, bpm, bars, beats=4, hall=2.2, wet=.9, seed=7, loop=True, level=-15.0):
        self.name, self.spb, self.beats, self.length = name, 60.0 / bpm, beats, bars * beats if isinstance(bars, (int, float)) else sum(bars)
        self.ev, self.hall, self.wet, self.rng, self.loop, self.level, self.chan, self.trim = [], hall, wet, np.random.default_rng(seed), loop, level, {k: list(v) for k, v in CHAN.items()}, {}
        self.human = .0045

    def note(self, inst, t, d, k, v=.7, pan=0.0, a=0.0, b=0.0, c=0.0, tight=False, bus=None):
        j = 0 if tight else self.human * float(self.rng.normal()); v = float(np.clip(v * (1 + (0 if tight else .05 * self.rng.normal())), .02, 1.25))
        f = 0.0 if k is None else hz(k) if not isinstance(k, float) else k
        self.ev.append((max(0.0, t * self.spb + j), d * self.spb, f, v, pan, a, b, c, INST[inst], list(self.chan).index(bus or HOME[inst])))

    def line(self, inst, t, text, v=.7, up=0, legato=.94, pan=0.0, accent=.10, swell=0.0, **kw):
        """'D5:1.5 Eb5:.5 | r:2 A5:2~' : note:beats; r a rest; ^ after a note: accented; ' after it: short; ~ after it: slid into from the one before"""
        t0, last, toks = t, None, [x for x in text.split() if x != '|']; total = sum(float(x.rstrip("^'~").split(':')[1]) if ':' in x else 1 for x in toks)
        for x in toks:
            m = x[len(x.rstrip("^'~")):]; x = x.rstrip("^'~"); n, d = x.split(':') if ':' in x else (x, 1); d = float(d)
            if n != 'r':
                k = key(n) + up; vv = v + (accent if '^' in m or abs(t / 1 - round(t)) < 1e-6 else 0) + (.12 if '^' in m else 0) + swell * (t - t0) / max(total, 1e-6)
                kw2 = dict(kw)
                if '~' in m and last is not None: kw2.update(a=float(last - k), b=.055)
                self.note(inst, t, d * (.42 if "'" in m else legato), k, vv, pan, **kw2); last = k
            t += d
        return t

    def hits(self, inst, t, pat, v=.8, step=.5, k=None, pan=0.0, **kw):
        """'X' hard, 'x' ordinary, 'o' soft, '.' nothing; spaces and | are only for reading"""
        i = 0
        for ch in pat:
            if ch in ' |': continue
            if ch in 'Xxo': self.note(inst, t + i * step, .4, k, v * {'X': 1.22, 'x': 1.0, 'o': .55}[ch], pan, **kw)
            i += 1
        return t + i * step

    def chord(self, inst, t, d, ks, v=.6, wide=0.0, **kw):
        ks = ks.split() if isinstance(ks, str) else ks
        for i, k in enumerate(ks): self.note(inst, t, d, k, v, wide * (2 * i / max(1, len(ks) - 1) - 1), **kw)

    def roll(self, inst, t, d, k, v0, v1, step=.125, pan=0.0, **kw):
        n = int(round(d / step))
        for i in range(n): self.note(inst, t + i * step, step, k, v0 + (v1 - v0) * (i / max(1, n - 1)) ** 1.5, pan, **kw)

    # -------------------------------------------------------------- from notes to a sound
    def play(self, stems=False):
        src = f'{HERE}/synth.c'
        if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(src): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-Wno-unused', '-o', BIN, src, '-lm'])
        os.makedirs(OUT, exist_ok=True); tail = self.hall + 2.5; secs = self.length * self.spb + tail; p = f'/tmp/bossmusic_{self.name}'
        with open(p + '.bin', 'wb') as f:
            f.write(struct.pack('<ii3f', len(self.ev), len(self.chan), secs, self.hall, self.wet))
            for c in self.chan.values(): f.write(struct.pack('<14f', *c))
            f.write(struct.pack('<i', len(INST)) + struct.pack(f'<{len(INST)}f', *(CAL.get(n, 1.0) * self.trim.get(n, 1.0) for n in INST)))
            for e in self.ev: f.write(struct.pack('<8f2i', *e))
        r = subprocess.run([BIN, p + '.bin', p + '.f32'] + ([p + '.stems'] if stems else []), check=True, capture_output=True, text=True); self.stats = {n: tuple(map(float, l.split()[1:])) for n, l in zip(self.chan, r.stderr.strip().split('\n'))}
        x = np.fromfile(p + '.f32', np.float32).reshape(-1, 2); os.remove(p + '.bin'); os.remove(p + '.f32'); n = int(round(self.length * self.spb * SR))
        if self.loop: y = x[:n].copy(); t = x[n:]; y[:len(t)] += t[:n]          # (what is still ringing at the end is there again at the beginning)
        else: y = x.copy()
        return y


def loud(x):
    """how loud it is, as an ear has it (BS.1770 without the gate): LUFS"""
    from scipy.signal import lfilter
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585]; b2, a2 = [1, -2, 1], [1, -1.99004745483398, .99007225036621]
    y = lfilter(b2, a2, lfilter(b1, a1, x, axis=0), axis=0); return -.691 + 10 * np.log10((y ** 2).mean(0).sum() + 1e-12)


def master(x, level, loop=True):
    """held together a little, brought to its level, and kept under full scale by turning down what would go over"""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    mode = 'wrap' if loop else 'nearest'; x = x - x.mean(0); x = x * 10 ** ((level - loud(x)) / 20)
    for _ in range(2):
        e = np.sqrt(uniform_filter1d((x ** 2).mean(1), int(.030 * SR), mode=mode)); th = 10 ** (-13 / 20); g = np.where(e > th, (np.maximum(e, 1e-9) / th) ** -.34, 1.0); g = uniform_filter1d(g, int(.045 * SR), mode=mode); x = x * g[:, None]; x = x * 10 ** ((level - loud(x)) / 20)
        pk = maximum_filter1d(np.abs(x).max(1), int(.006 * SR), mode=mode); lim = 10 ** (-1.0 / 20); g = np.minimum(1, lim / np.maximum(pk, 1e-9)); g = uniform_filter1d(g, int(.005 * SR), mode=mode); x = np.clip(x * g[:, None], -lim, lim)
    return x


def save(name, x, q=4):
    os.makedirs(OUT, exist_ok=True); os.makedirs('/tmp/bossmusic', exist_ok=True); w = f'/tmp/bossmusic/{name}.wav'
    import wave
    with wave.open(w, 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', w, '-c:a', 'libvorbis', '-q:a', str(q), f'{OUT}/{name}.ogg'])
    return os.path.getsize(f'{OUT}/{name}.ogg')


if __name__ == '__main__':
    import time, tracks
    names = tracks.ALL + tracks.INS if sys.argv[1:] == ['all'] else sys.argv[1:]
    for n in names:
        t = time.time(); s = tracks.make(n); x = master(s.play(), s.level, s.loop); size = save(n, x)
        print(f'{n}: {len(x) / SR:.1f} s, {len(s.ev)} notes, {size // 1024} KB, {loud(x):.1f} LUFS, peak {np.abs(x).max():.2f}, made in {time.time() - t:.0f} s | ' + ' '.join(f'{k} {20 * np.log10(v[0] + 1e-6):.0f}' for k, v in s.stats.items() if v[0] > 1e-4), flush=True)
