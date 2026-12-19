from common import *
w = glob.glob(os.path.join(ME, 'audio_*.wav'))[0]; x, sr = ao.load_wav(w); s2w, _ = ao.clock_fit(w[:-4] + '.timing.jsonl', sr)
dm, h = env(x, sr); tm = s2w(np.arange(len(dm)) * h + h / 2); tm = tm + off(tm)
xv, _ = ao.load_wav(os.path.join(V, 'salty_video_audio.wav')); ds, h = env(xv, sr); tv = (np.arange(len(ds)) * h + h / 2) / sr
me_dn, me_h = presses(ME); me_dn = me_dn + off(me_dn); sa_dn, sa_h = presses(SA)
np.savez(os.path.join(HERE, 'env.npz'), tm=tm, dm=dm, tv=tv, ds=ds, me_dn=me_dn, me_h=me_h, sa_dn=sa_dn, sa_h=sa_h)
print('your rec', tm[0], tm[-1], 'presses', len(me_dn), me_dn[0], me_dn[-1]); print('salty presses', len(sa_dn), sa_dn[0], sa_dn[-1])
