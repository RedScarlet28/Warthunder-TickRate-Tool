"""'Life of one shot' figure for the video (1920x1080, dark). Medians from FINDINGS sections 1-6, Salty's clock.
Output timeline_one_shot.png"""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
SURF, TXT, TXT2, GRID = '#191919', '#efefef', '#9c9c9c', '#333333'
NET, CLI, FLY = '#338ced', '#e76624', '#00a888'            # slots 1-3, dark steps
lanes = [  # (label, [(start, end, kind, text)], end marker text)
    ("Your own shot\n(heard on your PC)", [(0, 156, CLI, 'local: fire + sound')], '156 ms'),
    ("Salty's shot\n(heard on your PC)", [(0, 75, NET, 'net + tick\n75'), (75, 345, CLI, 'held in your client  ~270 ms')], '345 ms'),
    ("A hit\n(impact on your PC)", [(0, 70, NET, 'to server\n70'), (70, 520, FLY, 'shell flight  ~450 ms (383 m)'),
                                    (520, 545, NET, ''), (545, 705, CLI, 'client  160')], '~705 ms'),
]
fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100); fig.patch.set_facecolor(SURF); ax.set_facecolor(SURF)
H = 0.46
for i, (lab, segs, endt) in enumerate(lanes):
    y = len(lanes) - 1 - i
    for s, e, c, t in segs:
        ax.add_patch(FancyBboxPatch((s + 1.5, y - H / 2), e - s - 3, H, boxstyle='round,pad=0,rounding_size=4', fc=c, ec='none', mutation_aspect=1 / 120))
        if t: ax.text((s + e) / 2, y, t, ha='center', va='center', color='#ffffff' if c != FLY else '#0d0d0d', fontsize=17, fontweight='bold' if e - s > 100 else 'normal')
    ax.text(segs[-1][1] + 10, y, endt, va='center', color=TXT, fontsize=22, fontweight='bold')
    ax.text(-15, y, lab, ha='right', va='center', color=TXT, fontsize=20)
ax.axvline(0, color=TXT2, lw=2); ax.text(0, 2.62, 'click', ha='center', color=TXT2, fontsize=18)
ax.set_xlim(-5, 800); ax.set_ylim(-0.6, 2.8)
ax.set_xticks(range(0, 801, 100)); ax.tick_params(colors=TXT2, labelsize=16, length=0)
ax.xaxis.grid(True, color=GRID, lw=1); ax.set_axisbelow(True); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_visible(False)
ax.set_xlabel('milliseconds after the click', color=TXT2, fontsize=18)
fig.suptitle('Life of one shot: where the milliseconds go (median, boats ~0.4 km, ping ~35 ms)', color=TXT, fontsize=28, x=0.06, ha='left', y=0.95)
ax.legend(handles=[Patch(color=NET, label='network + server tick'), Patch(color=FLY, label='shell in flight (server)'), Patch(color=CLI, label='inside the client (your PC)')],
          loc='lower right', frameon=False, fontsize=18, labelcolor=TXT, ncol=3, bbox_to_anchor=(1, -0.2))
fig.text(0.06, 0.03, 'Measured 10 Dec 2026, 2 PCs, packet captures + audio + Salty\'s replay. "Held in client" is inferred: first server message (c000) to sound.',
         color=TXT2, fontsize=14)
plt.subplots_adjust(left=0.17, right=0.97, top=0.86, bottom=0.2)
fig.savefig('timeline_one_shot.png', facecolor=SURF)
