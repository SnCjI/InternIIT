PHASE 2 - STEP 2C: REV C DRIVER CHANNEL (set-point interface + Wavelength PLD500)
Author: Julia Isabel Sanchez Cruz
=================================================================================
Why this step exists
  At the Phase 2 review my supervisor asked for a different power supply and for a
  driver that supports 4-5 lasers. In Rev C each laser has its own commercial
  Wavelength Electronics PLD500 module, and the whole board runs from one 5 V
  adapter (MEAN WELL GSM60A05). This step checks the new channel the same way Step 2
  checked the discrete Rev B channel (Step 2 is kept for reference).

Circuit (revc.lib, KiCad sheet laser_channel.kicad_sch)
  DAC 0-2.5 V -> gate: 74LVC1G08 (ENABLE AND LASER_ON) + TS5A3159 (DAC or GND)
  -> RC 1 k / 2.2 nF -> OPA197 non-inverting x1.6 (12 k / 20 k, 0.1 %)
  -> 100 ohm / 1 nF -> PLD500 Analog Input (100 mA/V)
  I = 1.6 x 100 mA/V x V_DAC = 160 mA/V x V_DAC  -> 400 mA at DAC full scale (2.5 V)
  The PLD500 feeds the laser ANODE from +LD supply (+5 V) and regulates the cathode.
  ENABLE -> 74AHCT1G125 (5 V) -> LD Enable. LIM I Status -> DRV_FLT, I Monitor -> ADS7830.

The PLD500 model (there is no vendor SPICE model; built from the datasheet only)
  - 100 mA/V, single pole at 100 kHz (low end of the 100-200 kHz bandwidth)
  - slow start: no output for 1.5 s after LD Enable, then a 250 ms ramp
  - latching current limit (LIMIT I trimpot set to 420 mA), reset by toggling LD Enable
  - one 5 V supply: 3 V compliance -> the model needs ~2 V across the driver
  - LD Enable low: output off after 1 ms (delay not specified, modelled slow on purpose:
    the fast switch-off is the set-point gate in front of the module); relay shorts the
    laser after ~5 ms
  The laser is the DJ532-40 model of Step 1 (dpss.lib). The OPA197 is behavioural
  (10 MHz, rail-to-rail, output 5 mV from the rails).

Tests and results (ngspice, step2c_results.txt)
  T1  DC transfer, 5.00 V adapter (t1_dc.cir)
      160.00 mA/V, 400.0 mA at 2.5 V, 0.5 mA at zero (op-amp output 5 mV above GND,
      far below the 162 mA laser threshold); headroom at 400 mA: 3.04 V (needs 2.0 V)
  T1b Worst-case compliance: adapter 4.75 V, laser at 2.2 V (t1_worst.cir)
      400.0 mA, cathode at 2.53 V  -> E6 met
  T2  Gated 100 us pulse at 40 mW (359 mA) (t2_gate.cir)
      overshoot 0.000 %, rise and fall 10-90 % = 6.40 us, 100.1 % of the ideal charge
  T3  Slow start (t3_start.cir): ENABLE at 0.1 s with the set point already there
      no current before 1.601 s, 99 % at 1.848 s, no overshoot
  T4  ENABLE falls while emitting 359 mA (t4_off.cir)
      < 10 % after 7.53 us, < 1 % after 12.93 us (set-point gate)
  T5  Interface fault: demand 460 mA > 420 mA limit (t5_limit.cir)
      peak 430.2 mA, output latched off after 2.89 us, stays 0 mA after re-enable
      until the slow start is over. The 430 mA peak is 7.5 % above the laser maximum
      for < 3 us; this is why LIMIT I must not be set above 420 mA.

Files
  revc.lib            OPARR (OPA197), IFACE (gate + x1.6 interface), PLD500 model
  dpss.lib            DJ532-40 laser model (Step 1)
  t1_dc.cir ... t5_limit.cir   one netlist per test; log_*.txt are the ngspice logs
  analyze2c.py        measures everything, writes step2c_results.txt
  plots2c.py          writes fig_s2c_overview.png (2 x 2) and col_s2c.png (report column)

How to run (Linux/WSL or Windows with ngspice in the PATH)
  for f in t1_dc t1_worst t2_gate t3_start t4_off t5_limit; do ngspice -b $f.cir > log_$f.txt; done
  python3 analyze2c.py
  python3 plots2c.py
  On Windows PowerShell:  foreach ($f in "t1_dc","t1_worst","t2_gate","t3_start","t4_off","t5_limit") { ngspice_con -b "$f.cir" > "log_$f.txt" }

Before the first power-up (not something a simulation can check)
  - The laser case (anode) is at +5 V: the laser mounts must be isolated from the table.
  - Set each PLD500: I SET fully counter-clockwise, LIMIT I 420 mA, constant-current mode.
