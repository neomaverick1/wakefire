"""finish.py [Resources/Audio folder]: the last thing that is done to every sound effect, the same for all of them (3.1.9).
Nothing in front of it (a sound that is late is a sound that is wrong), no click at its end, nothing off centre, and as loud as its kind: a step under a blow, a
blow under a door opening on something that matters. A sound is made again from here, not by turning up what plays it: the numbers are what was measured
(calls.py: how loud each one is heard where the game plays it, the loudest twentieth of a second, as an ear weighs it).
Loops (rain, wind) are left as they are; so is music."""
import os, sys, glob, wave
import numpy as np
A = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'Wakefire', 'Resources', 'Audio')
LOOPS = ('rain_loop', 'rain_leaves', 'rain_puddle', 'rain_roof_loop', 'rain_sea', 'rain_stone', 'rain_sheet', 'wind_loop')
# what was too loud for its kind, or could hardly be heard (dB)
GAIN = {'coin_big': -3, 'menu_ok': -5, 'coin': -2.5, 'fall': -5, 'goat': -3, 'reflect': -2, 'medusa_stare': -2, 'fork_2': -1.5, 'unlock': -1.5, 'gust0': -2, 'gust1': -2, 'gust2': -2, 'swing3': -2.5,
        'crab_snap': 9, 'step_wood0': 6, 'step_wood1': 6, 'stone_rest': 10, 'stone_stuck': 8, 'jar_roll': 9, 'reach_tap': 6, 'holdfast_drag': 6, 'stayup_stir': 6, 'scarab': 7, 'thunder_far': 6, 'thunder_far2': 8,
        'god_rumble': 6, 'coin_bounce': 4, 'drum_hand': 5, 'reach_drag': 4, 'yawn_pass': 3, 'door_shut': 6, 'bower_step': 3, 'jar_stop': 2, 'star_stop': 2, 'step0': 1.5, 'step1': 1.5,
        'thunder_mid0': 4, 'plate_up': 2, 'king_slam': 4}
# a swell: it is meant to come up slowly
SLOW = ('gust', 'dawn_swell', 'rain_stick', 'sky_lit', 'snore', 'god_rumble', 'thunder', 'medusa_hiss', 'yawn', 'bed_winded')


def load(p):
    w = wave.open(p); n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate(); assert sw == 2, p
    return np.frombuffer(w.readframes(n), np.int16).astype(np.float64).reshape(-1, ch) / 32768.0, sr


def main():
    out = []
    for p in sorted(glob.glob(A + '/sfx_*.wav')):
        n = os.path.basename(p)[4:-4]
        if n in LOOPS: continue
        x, sr = load(p); m = np.abs(x).max(1); pk = m.max(); did = []
        if pk < 1e-4: continue
        if abs(x.mean()) > 0.002: x = x - x.mean(0); did.append('centred')
        on = np.nonzero(m > pk * 0.016)[0]
        if on[0] > sr * 0.012 and not n.startswith(SLOW): cut = on[0] - int(sr * 0.002); x = x[cut:]; k = int(sr * 0.0015); x[:k] *= np.linspace(0, 1, k)[:, None]; did.append(f'{cut / sr * 1000:.0f} ms of nothing taken off its front')
        m = np.abs(x).max(1); last = np.nonzero(m > pk * 0.0012)[0][-1]
        if last < len(x) - int(sr * 0.06): x = x[:last + int(sr * 0.03)]; did.append('silence taken off its end')
        if m[-int(sr * 0.004):].max() > pk * 0.008:
            k = min(len(x) // 3, int(sr * 0.030)); x[-k:] *= (np.cos(np.linspace(0, np.pi / 2, k)) ** 2)[:, None]; did.append('its end let down')
        g = GAIN.get(n, 0)
        if g: x = x * 10 ** (g / 20); did.append(f'{g:+.1f} dB')
        top = 0.89; over = np.abs(x).max()
        if over > top: s = 0.62; y = np.abs(x); x = np.where(y > s, np.sign(x) * (s + (top - s) * np.tanh((y - s) / (top - s))), x); did.append('rounded off at the top')
        if did:
            w = wave.open(p, 'wb'); w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).round().astype(np.int16).tobytes()); w.close(); out.append((n, ', '.join(did)))
    print(len(out), 'sounds finished'); [print(f'  {n}: {d}') for n, d in out]


if __name__ == '__main__': main()
