# Column-width (3.45 in) versions of the timing figures for the two-column IEEE report.
import os, sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../firmware'), os.path.join(HERE, '../pc')]
from piosim import *                      # run_frames, edges, P, C, F
OUT = os.path.join(HERE, 'results', 'column'); os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Liberation Serif', 'Times New Roman', 'DejaVu Serif'],
                     'mathtext.fontset': 'stix', 'font.size': 8, 'axes.linewidth': 0.6})
W = 3.45


def digital(ax, t, sig, lw=0.9, label_x=None):
    n = len(sig)
    for i, (name, y) in enumerate(sig):
        y0 = (n - 1 - i) * 1.45
        ax.step(t, y0 + 0.9 * np.asarray(y), where='post', color='k', lw=lw)
        ax.text(label_x, y0 + 0.45, name, ha='right', va='center', fontsize=7)
    ax.set_yticks([])
    for sp in ('left', 'right', 'top'): ax.spines[sp].set_visible(False)


# ---------------------------------------------------------------- 1) PIO frame waveforms
def regs(settle, lead, trig, wait=True):
    return (P.reg_for(settle, F, P.OVH_SETTLE if wait else P.OVH_GAP), P.reg_for(lead, F, P.OVH_LEAD),
            P.reg_for(trig, F, P.OVH_TRIG))


def waveforms(mode_b):
    S, L, Tw, G = 6.0, 8.0, 1.0, 5.0
    s1, l1, w1 = regs(S, L, Tw, True); s2, l2, w2 = regs(G, L, Tw, False)
    fr = [P.frame_words(True, s1, l1, w1, 1), P.frame_words(False, s2, l2, w2, 2)]
    t_st = int(3e-6 * F)
    if mode_b:
        tr, _ = run_frames(fr, t_stage_cyc=t_st, cam_delay_cyc=int(0.5e-6 * F), cam_exp_cyc=int(7e-6 * F))
    else:
        ext = [(int(18.4e-6 * F), int(26.0e-6 * F)), (int(44.0e-6 * F), int(50.5e-6 * F))]
        tr, _ = run_frames(fr, t_stage_cyc=t_st, expos_external=ext)
    cc = np.array([c for c, _ in tr]); t = cc / F * 1e6
    v = np.array([pv for _, pv in tr]); bit = lambda p: (v >> p) & 1
    stage = (cc >= t_st).astype(int)
    expos = np.zeros_like(stage)
    if mode_b:
        for tt, lvl in edges(tr, C.PIN_CAM_TRIG):
            if lvl:
                a = tt + int(0.5e-6 * F); expos[(cc >= a) & (cc < a + int(7e-6 * F))] = 1
    else:
        for a, b in ext: expos[(cc >= a) & (cc < b)] = 1
    return t, [('STAGE_IN', stage), ('LASER_ON1', bit(C.PIN_LASER_ON_BASE)), ('LASER_ON2', bit(C.PIN_LASER_ON_BASE + 1)),
               ('CAM_TRIG', bit(C.PIN_CAM_TRIG) if mode_b else np.zeros_like(stage)), ('Status Expos', expos)]


fig, axs = plt.subplots(2, 1, figsize=(W, 4.3), sharex=True)
for ax, mb, ttl in ((axs[0], True, '(a) Mode B: board triggers the camera'),
                    (axs[1], False, '(b) Mode A: PC triggers, board follows Expos')):
    t, sig = waveforms(mb)
    digital(ax, t, sig, label_x=-0.8)
    ax.set_title(ttl, fontsize=8, loc='left', pad=2); ax.set_xlim(0, t[-1] + 1)
axs[0].annotate('', xy=(3, 5.95), xytext=(9, 5.95), arrowprops=dict(arrowstyle='<->', lw=0.6))
axs[0].text(6, 6.1, 'settle', ha='center', fontsize=6.5)
axs[0].annotate('', xy=(9, 4.5), xytext=(17, 4.5), arrowprops=dict(arrowstyle='<->', lw=0.6))
axs[0].text(13, 4.65, 'lead', ha='center', fontsize=6.5)
axs[1].set_xlabel('Time (µs), PIO emulated at 150 MHz (intervals shortened)')
fig.subplots_adjust(left=0.22, right=0.98, top=0.95, bottom=0.11, hspace=0.3)
fig.savefig(os.path.join(OUT, 'col_pio.png'), dpi=400); plt.close(fig)

# ---------------------------------------------------------------- 2) snake scan, first two positions
from sim_board import SimLink
from dpss_client import DPSSDriver
from scan_example import snake_positions
MOVE_US = 300_000; SETTLE, LEAD, EXPOSURE, GAP = 2000, 5000, 10_000, 30_000
link = SimLink(); hw = link.hw; drv = DPSSDriver(link)
link.step(1000); drv.reset(); drv.wait_drivers()
for ch, ma in zip((1, 2, 3, 4, 5), (300, 280, 320, 250, 300)): drv.set_current(ch, ma)
drv.arm()
for _ in range(150): link.step(1000)
drv.mode('TRIG'); drv.settle(SETTLE); drv.lead(LEAD); drv.trig_width(10); drv.gap(GAP); drv.camera_trigger(True)
hw.cam_exposure_us = EXPOSURE
moves = []
for (r, c, x, y) in list(snake_positions(1, 2, 0.5, 0.5)):
    drv.position([1, 2, 3, 4, 5], wait=True); t_move = hw.t_us
    hw.stage_arrive(t_move + MOVE_US); moves.append((t_move, t_move + MOVE_US)); drv.wait_frames(5)
fl = hw.frame_log
t0 = moves[0][0]; tend = fl[9]['t_off'] + 20_000
ms = lambda u: (u - t0) / 1e3
tt = np.linspace(0, ms(tend), 40000)
def lvl(iv): return np.array(sum(((tt >= ms(a)) & (tt < ms(b))) for a, b in iv) > 0, int)
sig = [('Stage moving', lvl(moves)), ('STAGE_IN', lvl([(b, b + 1000) for a, b in moves]))]
for k in range(5):
    sig.append(('LASER_ON%d' % (k + 1), lvl([(f['t_on'], f['t_off']) for f in fl[:10] if f['mask'] == 1 << k])))
sig.append(('Status Expos', lvl([f['exp'] for f in fl[:10]])))
fig, ax = plt.subplots(figsize=(W, 3.0))
digital(ax, tt, sig, label_x=-12)
ax.set_xlim(0, ms(tend)); ax.set_xlabel('Time (ms)')
fig.subplots_adjust(left=0.21, right=0.98, top=0.98, bottom=0.15)
fig.savefig(os.path.join(OUT, 'col_scan.png'), dpi=400); plt.close(fig)

# ---------------------------------------------------------------- 3) one position, mode B vs mode A2 (Step 6)
import mode_compare as M
fig, axs = plt.subplots(2, 1, figsize=(W, 4.4), sharex=True)
for ax, m, ttl in ((axs[0], 'B', '(a) Mode B'), (axs[1], 'A2', '(b) Mode A (profile A2)')):
    r = M.run_scan(m, 1, rows=1, cols=2); fl = r['frames'][4:8]; mv = r['moves'][1]
    t0 = mv[1] - 3000; t1 = fl[-1]['t_off'] + 8000
    msx = lambda u: (u - mv[1]) / 1e3
    tt = np.linspace(msx(t0), msx(t1), 40000)
    def lv(iv): return np.array(sum(((tt >= msx(a)) & (tt < msx(b))) for a, b in iv) > 0, int)
    sig = [('STAGE_IN', lv([(mv[1], mv[1] + 1000)]))]
    for k in range(4):
        sig.append(('LASER_ON%d' % (k + 1), lv([(f['t_on'], f['t_off']) for f in fl if f['mask'] == 1 << k])))
    trig = [(f['t_trig'], f['t_trig'] + 600) for f in fl] if m == 'B' else [(f['cam']['t_x'], f['cam']['t_x'] + 600) for f in fl]
    sig.append(('Trigger (board)' if m == 'B' else 'Trigger (PC)', lv(trig)))
    sig.append(('Status Expos', lv([f['exp'] for f in fl])))
    digital(ax, tt, sig, label_x=msx(t0) - 4)
    ax.set_title(ttl + ': laser on -> exposure %.1f ms' % ((fl[0]['cam']['t0'] - fl[0]['t_on']) / 1e3), fontsize=8, loc='left', pad=2)
    ax.set_xlim(msx(t0), msx(t1))
axs[1].set_xlabel('Time after the stage in-position edge (ms)')
fig.subplots_adjust(left=0.24, right=0.98, top=0.95, bottom=0.1, hspace=0.3)
fig.savefig(os.path.join(OUT, 'col_modes.png'), dpi=400); plt.close(fig)
print('ok')
