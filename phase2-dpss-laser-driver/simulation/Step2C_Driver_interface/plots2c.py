# Step 2C figures (black and white, IEEE style)
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Liberation Serif', 'DejaVu Serif'], 'mathtext.fontset': 'stix',
                     'font.size': 9, 'axes.linewidth': 0.6})
col = lambda a, k: a[:, 2 * k + 1]
fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.0))
a = np.loadtxt('t1_nom.txt'); b = np.loadtxt('t1_worst.txt')
ax[0, 0].plot(a[:, 0], col(a, 0) * 1e3, 'k', lw=1.2, label='5.00 V adapter')
ax[0, 0].plot(b[:, 0], col(b, 0) * 1e3, 'k--', lw=1.0, label='4.75 V, laser 2.2 V')
ax[0, 0].set_xlabel('DAC output (V)'); ax[0, 0].set_ylabel('Laser current (mA)'); ax[0, 0].set_xlim(0, 2.5); ax[0, 0].set_ylim(0, 420)
ax[0, 0].legend(frameon=False, fontsize=8, loc='upper left'); ax[0, 0].set_title('(a) DC transfer: 160 mA/V, 400 mA at full scale', fontsize=9, loc='left')
c = np.loadtxt('t2_gate.txt'); t = c[:, 0]
m = (t > 460e-6) & (t < 740e-6)
ax[0, 1].plot((t[m] - 500e-6) * 1e6, col(c, 0)[m] * 1e3, 'k', lw=1.2, label='laser current')
ax[0, 1].plot((t[m] - 500e-6) * 1e6, col(c, 2)[m] * 100, 'k:', lw=1.0, label='LASER_ON (x100)')
ax[0, 1].set_xlabel('Time (µs)'); ax[0, 1].set_ylabel('mA'); ax[0, 1].legend(frameon=False, fontsize=8, loc='center right')
ax[0, 1].set_title('(b) Gated 100 µs pulse at 359 mA (40 mW)', fontsize=9, loc='left')
d = np.loadtxt('t3_start.txt'); t = d[:, 0]
ax[1, 0].plot(t, col(d, 0) * 1e3, 'k', lw=1.2, label='laser current')
ax[1, 0].plot(t, col(d, 3) * 100, 'k:', lw=1.0, label='ENABLE (x100)')
ax[1, 0].set_xlabel('Time (s)'); ax[1, 0].set_ylabel('mA'); ax[1, 0].legend(frameon=False, fontsize=8, loc='upper left')
ax[1, 0].set_title('(c) PLD500 slow start after ENABLE', fontsize=9, loc='left')
e = np.loadtxt('t4_off.txt'); t = e[:, 0]; g = np.loadtxt('t5_limit.txt'); tg = g[:, 0]
m = (t > 0.98e-3) & (t < 1.05e-3)
ax[1, 1].plot((t[m] - 1e-3) * 1e6, col(e, 0)[m] * 1e3, 'k', lw=1.2, label='ENABLE falls at 0 µs')
mg = (tg > 0.98e-3) & (tg < 1.05e-3)
ax[1, 1].plot((tg[mg] - 1e-3) * 1e6, col(g, 0)[mg] * 1e3, 'k--', lw=1.0, label='demand 460 mA > limit')
ax[1, 1].set_xlabel('Time (µs)'); ax[1, 1].set_ylabel('Laser current (mA)'); ax[1, 1].legend(frameon=False, fontsize=8, loc='upper right')
ax[1, 1].set_title('(d) Switch-off: safety chain and latching limit', fontsize=9, loc='left')
for x in ax.flat:
    x.grid(lw=0.3, color='0.85')
fig.tight_layout(pad=0.4)
fig.savefig('fig_s2c_overview.png', dpi=300)
print('saved')

# column-width version for the two-column report: (a) gated pulse, (b) slow start, (c) switch-off
fig, ax = plt.subplots(3, 1, figsize=(3.45, 5.4))
plt.rcParams.update({'font.size': 8})
t = c[:, 0]; m = (t > 460e-6) & (t < 740e-6)
ax[0].plot((t[m] - 500e-6) * 1e6, col(c, 0)[m] * 1e3, 'k', lw=1.1, label='laser current')
ax[0].plot((t[m] - 500e-6) * 1e6, col(c, 2)[m] * 100, 'k:', lw=0.9, label='LASER_ON (×100)')
ax[0].set_xlabel('Time (µs)', fontsize=8); ax[0].set_ylabel('mA', fontsize=8)
ax[0].legend(frameon=False, fontsize=7, loc='center right')
ax[0].set_title('(a) Gated 100 µs pulse, 359 mA', fontsize=8, loc='left', pad=2)
t = d[:, 0]
ax[1].plot(t, col(d, 0) * 1e3, 'k', lw=1.1, label='laser current')
ax[1].plot(t, col(d, 3) * 100, 'k:', lw=0.9, label='ENABLE (×100)')
ax[1].set_xlabel('Time (s)', fontsize=8); ax[1].set_ylabel('mA', fontsize=8)
ax[1].legend(frameon=False, fontsize=7, loc='center left', bbox_to_anchor=(0.12, 0.5))
ax[1].set_title('(b) PLD500 slow start after ENABLE', fontsize=8, loc='left', pad=2)
t = e[:, 0]; m = (t > 0.98e-3) & (t < 1.05e-3)
ax[2].plot((t[m] - 1e-3) * 1e6, col(e, 0)[m] * 1e3, 'k', lw=1.1, label='ENABLE falls at 0 µs')
ax[2].plot((tg[mg] - 1e-3) * 1e6, col(g, 0)[mg] * 1e3, 'k--', lw=0.9, label='demand 460 mA > 420 mA limit')
ax[2].set_xlabel('Time (µs)', fontsize=8); ax[2].set_ylabel('mA', fontsize=8)
ax[2].legend(frameon=False, fontsize=7, loc='upper right')
ax[2].set_title('(c) Switch-off: safety chain and latching limit', fontsize=8, loc='left', pad=2)
for x in ax:
    x.grid(lw=0.3, color='0.85'); x.tick_params(labelsize=7)
fig.tight_layout(pad=0.3, h_pad=0.6)
fig.savefig('col_s2c.png', dpi=400)
print('saved column')
