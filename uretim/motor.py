# Fıstık ile Bulut - zaman çizelgesi motoru (bölümler bunu kullanır)
import math, bisect
import numpy as np
import ses

FPS = 30

class Track:
    """Yumuşak geçişli sayısal iz."""
    def __init__(self, v):
        self.keys = [(-1e9, -1e9, v, v)]
    def to(self, t0, dur, v, from_v=None):
        v0 = self(t0) if from_v is None else from_v
        self.keys.append((t0, t0 + max(dur, 1e-6), v0, v)); self.keys.sort(key=lambda k: k[0])
    def set(self, t0, v):
        self.to(t0, 1e-6, v)
    def __call__(self, t):
        cur = self.keys[0][3]
        for t0, t1, v0, v1 in self.keys:
            if t0 > t: break
            if t >= t1: cur = v1
            else:
                p = (t - t0)/(t1 - t0); p = p*p*(3 - 2*p)
                cur = v0 + (v1 - v0)*p
        return cur

class Step:
    def __init__(self, v):
        self.ts = [-1e9]; self.vs = [v]
    def set(self, t, v):
        i = bisect.bisect_right(self.ts, t); self.ts.insert(i, t); self.vs.insert(i, v)
    def __call__(self, t):
        return self.vs[bisect.bisect_right(self.ts, t) - 1]

class Director:
    def __init__(self):
        self.T = 0.0
        self.voices = []   # (t, arr)
        self.talk = []     # (t0, env, spk)
        self.fx = []       # (t, arr, gain)
        self.marks = {}
        self.lines = []    # (t, spk, text) altyazı/kayıt
        self.tr = {}
    def track(self, name, v=0.0):
        if name not in self.tr: self.tr[name] = Track(v)
        return self.tr[name]
    def step(self, name, v=None):
        if name not in self.tr: self.tr[name] = Step(v)
        return self.tr[name]
    # --- ses
    def say(self, spk, text, after=0.35, at=None):
        a = ses.tts(spk, text)
        t0 = self.T if at is None else at
        self.voices.append((t0, a)); self.talk.append((t0, ses.envelope(a, FPS), spk)); self.lines.append((t0, spk, text))
        d = len(a)/ses.SR
        if at is None: self.T += d + after
        return t0, d
    def sfx(self, name, gain=1.0, at=None):
        self.fx.append((self.T if at is None else at, ses.sfx(name), gain))
    def wait(self, s):
        self.T += s
    def mark(self, name):
        self.marks[name] = self.T
    def mouth(self, spk, t):
        for t0, env, s in self.talk:
            if s == spk and t0 <= t < t0 + len(env)/FPS:
                i = int((t - t0)*FPS)
                return float(env[min(i, len(env) - 1)])
        return 0.0
    def talking(self, spk, t):
        return self.mouth(spk, t) > 0 or any(s == spk and t0 <= t < t0 + len(e)/FPS for t0, e, s in self.talk)
