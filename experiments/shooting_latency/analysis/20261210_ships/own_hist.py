import csv, numpy as np
from common import *
Z = np.load('env.npz'); sa, me = Z['sa_dn'], Z['me_dn']
r = list(csv.DictReader(open(os.path.join(ME, 'onsets_all.csv'))))
t = np.array([float(x['t_wall_s']) for x in r]); t = t + off(t)
clean = np.array([c for c in me if np.min(np.abs(sa - c)) > 3])
print('your clicks', len(me), 'clean', len(clean), ' click gaps median s', np.median(np.diff(me)))
d = np.concatenate([(t[(t > c) & (t < c + 1.2)] - c) * 1000 for c in clean]); h = np.histogram(d, bins=np.arange(0, 1201, 25))[0]
for i, v in enumerate(h): print(f'{i*25:5d} {v:4d} ' + '#' * int(v // 2))
