"""A look at a track, since it cannot be heard here: how loud through time, what is where in it, how it sits beside the music the game has.
  python3 check.py <name> [...]      reads /tmp/bossmusic/<name>.wav or a track of the game's own; writes /tmp/bossmusic/look_<name>.png and a line of numbers"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import loud, SR
BANDS = [(20, 60), (60, 120), (120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000)]


def load(n):
    p = f'/tmp/bossmusic/{n}.wav'
    if not os.path.exists(p): p = f'/srv/Wakefire/Assets/Wakefire/Resources/Music/{n}.ogg'
    a = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']); return np.frombuffer(a, np.float32).reshape(-1, 2)


def spec(x, n=2048, hop=1024):
    m = x.mean(1); w = np.hanning(n); k = (len(m) - n) // hop; return np.abs(np.fft.rfft(np.stack([m[i * hop:i * hop + n] * w for i in range(k)]), axis=1)) / n * 4


for n in [a for a in sys.argv[1:] if a != '-n']:
    x = load(n); S = spec(x); f = np.fft.rfftfreq(2048, 1 / SR); P = (S ** 2).mean(0); tot = P.sum(); bal = [10 * np.log10(P[(f >= a) & (f < b)].sum() / tot + 1e-9) for a, b in BANDS]
    win = SR // 2; e = [20 * np.log10(np.sqrt((x[i:i + win] ** 2).mean()) + 1e-6) for i in range(0, len(x) - win, win)]; wide = 20 * np.log10(np.std(x[:, 0] - x[:, 1]) / np.std(x[:, 0] + x[:, 1]) + 1e-6)
    print(f'{n:12s} {len(x) / SR:5.1f}s {loud(x):6.1f} LUFS peak {np.abs(x).max():.2f} side {wide:5.1f} dB | ' + ' '.join(f'{b:5.0f}' for b in bal) + f' | quiet {min(e):.0f} loud {max(e):.0f}')
    if '-n' in sys.argv: continue
    W = min(1200, S.shape[0]); idx = (np.linspace(0, S.shape[0] - 1, W)).astype(int); fr = np.geomspace(40, 16000, 300); im = np.zeros((300, W)); db = 20 * np.log10(S[idx] + 1e-7)
    for r, q in enumerate(fr): im[299 - r] = db[:, min(len(f) - 1, int(round(q / (SR / 2048))))]
    im = np.clip((im + 95) / 75, 0, 1); rgb = np.stack([np.clip(im * 2.2 - .7, 0, 1), np.clip(im * 1.6 - .35, 0, 1) ** 1.3, np.clip(im * 1.4, 0, 1) * (1 - im * .6)], 2); I = Image.fromarray((rgb * 255).astype(np.uint8)); d = ImageDraw.Draw(I)
    for q in (100, 1000, 10000): y = 299 - int(np.interp(np.log(q), np.log(fr), np.arange(300))); d.line([(0, y), (12, y)], fill=(255, 255, 255)); d.text((14, y - 5), str(q), fill=(255, 255, 255))
    I.save(f'/tmp/bossmusic/look_{n}.png')
