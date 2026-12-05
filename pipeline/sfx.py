#!/usr/bin/env python3
"""Synthesized SFX bed (original): whoosh at transitions, boom on hits.
Usage: sfx.py <duration> <out.wav> --whoosh t1,t2 --boom t3,t4"""
import sys, numpy as np, wave, argparse
SR = 44100
rng = np.random.default_rng(3)

def bandsweep(n, f0, f1):
    x = rng.standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    # approximate sweep by mixing several bandpassed slices with moving gain
    out = np.zeros(n); seg = 8
    for i in range(seg):
        fc = f0 * (f1 / f0) ** (i / (seg - 1))
        g = np.exp(-((np.log(f + 1) - np.log(fc)) ** 2) / 0.08)
        b = np.fft.irfft(X * g, n)
        w = np.zeros(n); a = int(n * i / seg); c = int(n * (i + 1) / seg)
        win = np.hanning(2 * (c - a))
        s0 = max(0, a - (c - a) // 2); w[s0:s0 + len(win)] = win[:len(w[s0:s0 + len(win)])]
        out += b * w
    return out

def whoosh():
    n = int(0.42 * SR); t = np.arange(n) / SR
    s = bandsweep(n, 250, 5000)
    env = np.sin(np.pi * np.clip(t / 0.42, 0, 1)) ** 1.6
    s = s * env; return s / np.max(np.abs(s)) * 0.5

def boom():
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 38 + 70 * np.exp(-t * 18)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    click = rng.standard_normal(n) * np.exp(-t * 60) * 0.25
    s = np.tanh((s + click) * 1.8); return s / np.max(np.abs(s)) * 0.8

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("dur", type=float); ap.add_argument("out")
    ap.add_argument("--whoosh", default=""); ap.add_argument("--boom", default="")
    a = ap.parse_args()
    buf = np.zeros(int(a.dur * SR))
    W, B = whoosh(), boom()
    for lst, snd, lead in ((a.whoosh, W, 0.25), (a.boom, B, 0.0)):
        for tt in [float(x) for x in lst.split(",") if x]:
            s = int(max(0, tt - lead) * SR); e = min(len(buf), s + len(snd)); buf[s:e] += snd[:e - s]
    st = np.stack([buf, buf], 1); st = np.clip(st, -0.98, 0.98)
    w = wave.open(a.out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes()); w.close(); print(a.out)
