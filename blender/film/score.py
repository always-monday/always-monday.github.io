"""score.py room.wav out.wav : the room's own sounds, and one soft struck note each time something goes, every one lower than the last."""
import sys, json, wave, numpy as np
from numpy.fft import rfft, irfft
R = 48000; w = wave.open(sys.argv[1]); room = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).astype(float) / 32768; N = len(room); J = json.load(open(sys.argv[1] + '.json')); marks = J['marks']; rng = np.random.default_rng(3)
def hp(x, f, o=2): F = np.fft.rfftfreq(len(x), 1 / R); g = 1 / np.sqrt(1 + (f / np.maximum(F, 1e-3)) ** (2 * o)); return irfft(rfft(x, axis=0) * (g[:, None] if x.ndim > 1 else g), len(x), axis=0)
def note(f, d=3.2, v=1.):
    t = np.arange(int(d * R)) / R; s = np.zeros_like(t)
    for k, a in enumerate((1, .42, .20, .10, .05, .025), 1): fk = f * k * np.sqrt(1 + .0004 * k * k); s += a * np.sin(2 * np.pi * fk * t + k) * np.exp(-t * (1.1 + .55 * k) * (f / 440) ** .35)
    s *= 1 - np.exp(-t / .004); n = int(.03 * R); s[:n] += hp(rng.normal(size=n), 900) * np.exp(-np.arange(n) / R / .006) * .035; e = int(.4 * R); s[-e:] *= np.linspace(1, 0, e) ** 2; return s * v
SC = [1174.7, 987.8, 880, 740, 659.3, 587.3, 493.9, 440, 370, 329.6, 293.7, 246.9, 220];  UP = 'up' in sys.argv[3:]; SC = SC[::-1] if UP else SC; dry = np.zeros((N + 5 * R, 2)); print('notes at', [round(m, 2) for m in marks]); assert len(marks) == len(SC), len(marks)
def put(t, f, v, pan): i = int(t * R); s = note(f, v=v); dry[i:i + len(s)] += s[:, None] * np.array([1 - pan, 1 + pan]) * .5
for i, (m, f) in enumerate(zip(marks, SC)): put(m, f, 1, .25 * (-1) ** i); put(m + .012, f / 2, .45, 0)
for f, v, d in (((293.7, .6, 0), (587.3, .6, .03), (740, .5, .07), (880, .5, .11), (1174.7, .5, .16)) if UP else ((146.8, .8, 0), (220, .6, .02), (293.7, .7, .05), (440, .3, .09))): put(J['last'] + d, f, v, 0)
for f, v, d in (((146.8, .6, .02), (220, .5, .12), (293.7, .4, 2.5)) if UP else ((293.7, .5, .02), (740, .45, .10), (1174.7, .5, .30), (880, .4, 3.3))): put(d, f, v, .1)      # it opens at the top of the same scale
L = int(2.2 * R); ir = rng.normal(size=(L, 2)) * np.exp(-np.arange(L) / R / .42)[:, None]; ir = hp(ir, 180); k = np.exp(-np.arange(64) / 9.); k /= k.sum(); ir = np.stack([np.convolve(ir[:, c], k)[:L] for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); M = len(dry) + L
wet = np.stack([irfft(rfft(dry[:, c], M) * rfft(ir[:, c], M), M)[:len(dry)] for c in (0, 1)], 1); mus = (dry + .5 * wet)[:N]; mus /= abs(mus).max()
bed = hp(room, 170, 2); env = np.sqrt(np.convolve((bed ** 2).mean(1), np.ones(R // 5) / (R // 5), 'same')); bed = bed * np.minimum(3.2, (.05 / np.maximum(env, 1e-4)) ** .55)[:, None]      # the quiet days up, the loud ones down
mix = .42 * mus + bed * .9; mix /= max(1, abs(mix).max() / .95); o = wave.open(sys.argv[2], 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(R); o.writeframes((mix * 32767).astype('<i2').tobytes()); o.close()
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print('second: notes / room dB'); print(' '.join(f'{i}:{db(.42*mus[i*R:(i+1)*R]):.0f}/{db(.9*bed[i*R:(i+1)*R]):.0f}' for i in range(N // R)))
