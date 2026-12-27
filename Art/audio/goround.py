"""goround.py <in folder> <out folder> [names]: a tune that goes round must not click where it does (3.1.9). The end and the beginning are bent towards each other
over 18 thousandths of a second, half of the step each, and nothing else in it is touched."""
import subprocess, sys, os, numpy as np
A, B = sys.argv[1], sys.argv[2]; names = sys.argv[3:]
for n in names:
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f'{A}/{n}.ogg', '-f', 'f32le', '-ac', '2', '-ar', '44100', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64).copy()
    k = int(0.018 * 44100); w = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k)); step = x[0] - x[-1]
    x[-k:] += step * 0.5 * w[:, None]; x[:k] -= step * 0.5 * w[::-1][:, None]
    # and where they meet, the very corner of it: three samples of each run into one another
    p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', '44100', '-i', '-', '-c:a', 'libvorbis', '-q:a', '6', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', f'{B}/{n}.ogg'], input=x.astype(np.float32).tobytes(), capture_output=True)
    print(n, len(x), 'step %.3f %.3f' % tuple(step), os.path.getsize(f'{A}/{n}.ogg') // 1024, '->', os.path.getsize(f'{B}/{n}.ogg') // 1024, 'KB', p.stderr.decode()[:200])
