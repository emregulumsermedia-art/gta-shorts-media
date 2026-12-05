#!/usr/bin/env python3
"""Original, procedurally synthesized background beds (no samples, no third-party audio).
music.py dark <seconds> <out.wav>   -> dark trap beat (Vader car)
music.py eerie <seconds> <out.wav>  -> eerie horror drone (creepy secrets)"""
import sys, numpy as np, wave

SR = 44100
rng = np.random.default_rng(7)

def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    e = np.minimum(t / a, 1.0) * np.exp(-t / d)
    return e

def lowpass(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))

def reverb(x, decay=2.2, mix=0.35):
    n = int(SR * decay)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 5.5 / decay)
    ir[0] = 0
    wet = np.fft.irfft(np.fft.rfft(x, len(x) + n) * np.fft.rfft(ir, len(x) + n))[:len(x)]
    wet /= (np.max(np.abs(wet)) + 1e-9); wet *= np.max(np.abs(x))
    return (1 - mix) * x + mix * wet

def put(buf, sig, start):
    s = int(start * SR); e = min(len(buf), s + len(sig))
    if s < len(buf): buf[s:e] += sig[:e - s]

def saw(f, n, detune=0.0):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for dt in (-detune, 0, detune):
        ph = (t * f * (1 + dt)) % 1.0
        out += 2 * ph - 1
    return out / 3

def dark(sec):
    n = int(sec * SR); L = np.zeros(n); R = np.zeros(n)
    bpm = 140; beat = 60 / bpm; bar = beat * 4
    # chord roots (A minor - F - C - E) as pad + 808
    prog = [(110.0, [220.0, 261.63, 329.63]), (87.31, [174.61, 220.0, 261.63]),
            (65.41, [196.0, 261.63, 329.63]), (82.41, [164.81, 207.65, 246.94])]
    t0 = 0.0; k = 0
    while t0 < sec:
        root, chord = prog[k % 4]
        m = int(bar * 2 * SR)
        pad = lowpass(sum(saw(f, m, 0.004) for f in chord) / 3, 900)
        pad *= np.minimum(np.arange(m) / (0.4 * SR), 1) * np.minimum((m - np.arange(m)) / (0.4 * SR), 1)
        put(L, pad * 0.5, t0); put(R, pad * 0.5, t0 + 0.012)
        # 808 on beats 1 and 3-and of each bar
        for b, off in enumerate([0, 2.5, 4, 6.5]):
            dur = int(beat * 1.6 * SR); tt = np.arange(dur) / SR
            f = root / 2 * (1 + 1.5 * np.exp(-tt * 40))
            s808 = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.8)
            s808 = np.tanh(s808 * 2.2) * 0.55
            put(L, s808, t0 + off * beat); put(R, s808, t0 + off * beat)
        t0 += bar * 2; k += 1
    # drums
    t = 0.0; i = 0
    while t < sec:
        step = i % 16
        if step in (0, 10):  # kick
            dur = int(0.25 * SR); tt = np.arange(dur) / SR
            kk = np.sin(2 * np.pi * np.cumsum(50 * (1 + 3 * np.exp(-tt * 35))) / SR) * np.exp(-tt * 14) * 0.7
            put(L, kk, t); put(R, kk, t)
        if step in (4, 12):  # clap
            dur = int(0.2 * SR)
            cl = lowpass(rng.standard_normal(dur), 3500) * env(dur, 0.001, 0.06) * 0.5
            cl = np.diff(np.concatenate([[0], cl]))
            put(L, cl, t); put(R, cl, t + 0.006)
        # hats: 8ths with 16th rolls at end of every 2nd bar
        roll = (i // 16) % 2 == 1 and step >= 12
        if step % 2 == 0 or roll:
            dur = int(0.05 * SR)
            hh = np.diff(np.concatenate([[0], rng.standard_normal(dur)])) * env(dur, 0.0005, 0.012) * 0.035
            pan = 0.7 if step % 4 == 0 else 1.0
            put(L, hh * pan, t); put(R, hh * (1.7 - pan), t)
        t += beat / 4; i += 1
    # bell lead, sparse
    notes = [440.0, 523.25, 493.88, 392.0, 440.0, 329.63, 349.23, 329.63]
    for j, tt0 in enumerate(np.arange(bar * 2, sec, bar)):
        f = notes[j % len(notes)]; dur = int(1.4 * SR); ttt = np.arange(dur) / SR
        bell = (np.sin(2 * np.pi * f * ttt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * ttt) * np.exp(-ttt * 6)) * np.exp(-ttt * 2.6) * 0.22
        put(L, bell, tt0); put(R, bell, tt0 + 0.02)
    return L, R

def eerie(sec):
    n = int(sec * SR); t = np.arange(n) / SR
    # detuned low drone with slow beating + tritone
    drone = (np.sin(2 * np.pi * 55 * t) + np.sin(2 * np.pi * 55.6 * t) + 0.6 * np.sin(2 * np.pi * 77.78 * t + 1)
             + 0.35 * np.sin(2 * np.pi * 110.3 * t)) / 3
    drone *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t)
    # airy noise wind
    wind = lowpass(rng.standard_normal(n) * 1.5, 350) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t + 2))
    L = drone * 0.28 + wind * 0.5; R = drone * 0.28 + np.roll(wind, 3000) * 0.5
    # heartbeat thumps
    hb = 0.0
    while hb < sec:
        for off, amp in ((0, 0.55), (0.28, 0.35)):
            dur = int(0.3 * SR); tt = np.arange(dur) / SR
            th = np.sin(2 * np.pi * np.cumsum(45 * (1 + 1.2 * np.exp(-tt * 30))) / SR) * np.exp(-tt * 12) * amp
            put(L, th, hb + off); put(R, th, hb + off)
        hb += 1.6
    # music-box notes (minor, with a dissonant b2 now and then)
    scale = [440.0, 466.16, 523.25, 587.33, 622.25, 698.46, 880.0]
    tt0 = 1.0; j = 0
    while tt0 < sec - 1:
        f = scale[(j * 5 + j // 3) % len(scale)]; dur = int(2.5 * SR); ttt = np.arange(dur) / SR
        box = (np.sin(2 * np.pi * f * ttt) + 0.3 * np.sin(2 * np.pi * f * 3.01 * ttt) * np.exp(-ttt * 8)) * np.exp(-ttt * 1.8) * 0.11
        pan = 0.5 + 0.4 * np.sin(j)
        put(L, box * (1 - pan) * 2, tt0); put(R, box * pan * 2, tt0)
        tt0 += [1.2, 0.8, 2.0, 1.6][j % 4]; j += 1
    L = reverb(L, 3.0, 0.45); R = reverb(R, 3.2, 0.45)
    return L, R

if __name__ == "__main__":
    kind, sec, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    L, R = (dark if kind == "dark" else eerie)(sec)
    if kind == "dark":
        L = reverb(L, 1.4, 0.18); R = reverb(R, 1.5, 0.18)
    st = np.stack([L, R], 1)
    fade = int(1.5 * SR); st[-fade:] *= np.linspace(1, 0, fade)[:, None]; st[:int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))[:, None]
    st = np.tanh(st / (np.max(np.abs(st)) + 1e-9) * 1.2) * 0.85
    w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes()); w.close(); print(out)
