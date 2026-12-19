"""Find each ship's own main-gun salvos (big fast rise on that PC) and the other PC's 'distant gun' block."""
import numpy as np, json
Z = np.load('env.npz'); t0 = Z['ts'][0]
def rises(t, d, hi=-33, jump=18, refr=3.0):
    # 5 ms hop: level now vs median of the 100 ms before
    out = []; i = 20
    while i < len(d):
        base = np.median(d[i-20:i])
        if d[i] > hi and d[i] - base > jump:
            # walk back to the start of the rise
            j = i
            while j > i - 10 and d[j-1] > base + 6: j -= 1
            out.append((t[j], base, d[i:i+20].max())); i += int(refr / .005)
        else: i += 1
    return out
for name, t, d in [('me', Z['tm'], Z['dm']), ('salty', Z['ts'], Z['ds'])]:
    r = rises(t, d)
    print(name, [(round(a - t0, 2), round(b), round(c)) for a, b, c in r])
