"""Cache envelopes on Salty's clock -> env.npz"""
from common import *
tm, dm = envelope(ME); tm = tm + off(tm)
ts, ds = envelope(SA)
me_dn, me_h = presses(ME); me_dn = me_dn + off(me_dn)
sa_dn, sa_h = presses(SA)
np.savez(os.path.join(HERE, 'env.npz'), tm=tm, dm=dm, ts=ts, ds=ds, me_dn=me_dn, me_h=me_h, sa_dn=sa_dn, sa_h=sa_h)
print(len(me_dn), len(sa_dn), tm[0], tm[-1], ts[0], ts[-1])
print('my presses rel. start', np.round(me_dn - ts[0], 1))
print('salty presses rel. start', np.round(sa_dn - ts[0], 1))
print('holds me', np.round(me_h), 'salty', np.round(sa_h))
