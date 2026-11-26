# Step 2C analysis: prints the results of the five ngspice tests (run the .cir files first)
import numpy as np
col = lambda a, k: a[:, 2 * k + 1]
out = []
def p(s): out.append(s); print(s)
a = np.loadtxt('t1_nom.txt'); x = a[:, 0]; I = col(a, 0)
p('T1 DC transfer (5.00 V adapter, Step 1 laser model):')
p('   ' + '  '.join('%.3f V -> %.1f mA' % (v, I[np.argmin(abs(x - v))] * 1e3) for v in (0, 0.5, 1.0, 2.0, 2.244, 2.5)))
lin = (x > 0.2) & (x < 2.45); k = np.polyfit(x[lin], I[lin], 1)
p('   slope %.2f mA/V, offset %.3f mA, max non-linearity %.4f mA' % (k[0] * 1e3, k[1] * 1e3, abs(I[lin] - np.polyval(k, x[lin])).max() * 1e3))
p('   driver headroom at 400 mA: V(cathode) = %.2f V (needs >= 2.0 V)' % col(a, 2)[-1])
b = np.loadtxt('t1_worst.txt'); xb = b[:, 0]; Ib = col(b, 0)
p('T1b compliance worst case (4.75 V adapter, laser 2.2 V = model + 0.65 ohm): I(2.5 V) = %.1f mA, V(cathode) = %.2f V (needs >= 2.0 V)' % (
    Ib[-1] * 1e3, col(b, 2)[-1]))
c = np.loadtxt('t2_gate.txt'); t = c[:, 0]; I = col(c, 0)
on = (t > 560e-6) & (t < 595e-6); Ion = np.median(I[on]); pk = I[(t > 500e-6) & (t < 650e-6)].max()
def tc(fr, up, t0):
    k = np.argmax((t > t0) & ((I >= fr * Ion) if up else (I <= fr * Ion))); return (t[k] - t0) * 1e6
p('T2 gating at 40 mW (DAC 2.244 V): I_on = %.1f mA, overshoot %.3f %%' % (Ion * 1e3, (pk / Ion - 1) * 100))
p('   rise 10-90 %% = %.2f us (t50 %.2f us); fall 90-10 %% = %.2f us (t50 %.2f us); off current %.3f mA' % (
    tc(.9, 1, 500e-6) - tc(.1, 1, 500e-6), tc(.5, 1, 500e-6), tc(.1, 0, 600e-6) - tc(.9, 0, 600e-6), tc(.5, 0, 600e-6),
    abs(np.median(I[(t > 700e-6) & (t < 890e-6)])) * 1e3))
w = (t >= 500e-6) & (t < 700e-6)
p('   charge delivered in a 100 us gate = %.1f %% of ideal' % (np.trapezoid(I[w], t[w]) / (Ion * 100e-6) * 100))
d = np.loadtxt('t3_start.txt'); t = d[:, 0]; I = col(d, 0)
t_first = t[np.argmax(I > 1e-3)]; t_full = t[np.argmax(I > 0.99 * I.max())]
p('T3 slow start (ENABLE at 0.100 s, set point already present): no current before %.3f s; 99 %% at %.3f s; max %.1f mA, overshoot %.3f %%' % (
    t_first, t_full, I.max() * 1e3, (I.max() / np.median(I[t > 2.0]) - 1) * 100))
e = np.loadtxt('t4_off.txt'); t = e[:, 0]; I = col(e, 0); I0 = np.median(I[(t > 0.8e-3) & (t < 0.99e-3)])
f10 = t[np.argmax((t > 1e-3) & (I < 0.1 * I0))]; f1 = t[np.argmax((t > 1e-3) & (I < 0.01 * I0))]
p('T4 ENABLE falls while emitting %.1f mA: current < 10 %% after %.2f us, < 1 %% after %.2f us' % (I0 * 1e3, (f10 - 1e-3) * 1e6, (f1 - 1e-3) * 1e6))
g = np.loadtxt('t5_limit.txt'); t = g[:, 0]; I = col(g, 0)
off = t[np.argmax((t > 1e-3) & (I < 1e-3))]
p('T5 interface fault (demand 460 mA > 420 mA limit at 1.000 ms): peak %.1f mA, laser off after %.2f us; max current 1.1-8 ms (latched, then disabled, then slow start) %.3f mA' % (
    I[(t > 1e-3) & (t < 1.1e-3)].max() * 1e3, (off - 1e-3) * 1e6, abs(I[t > 1.1e-3]).max() * 1e3))
open('step2c_results.txt', 'w').write('\n'.join(out) + '\n')
