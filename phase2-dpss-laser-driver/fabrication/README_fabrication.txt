DPSS_Driver_5ch - Fabrication package, Rev C (2026-11-26)
Author: Julia Isabel Sanchez Cruz - IEEE EMBS SBC internship 2026, Phase 2

Board: 4 layers, 202 x 150 mm, FR-4 1.6 mm, 1 oz copper.
Layer use: F.Cu signals + GND pour | In1.Cu GND plane | In2.Cu +5 V plane (laser
supply) | B.Cu signals + GND pour.
Gerber file names: In1.Cu = *-In1_Cu.g2, In2.Cu = *-In2_Cu.g3 (KiCad 7 naming; the
job file lists the stack-up).
Checks: DRC 0 errors, 0 unconnected items (KiCad 7 engine, zones refilled).
Netlist: 186 parts, 158 nets, no unconnected pins, no single-pin nets.

1_Gerbers_and_Drill  Gerber X2 (4 copper, 2 mask, 2 paste, 2 silkscreen, edge cuts,
                     job file), Excellon PTH and NPTH with drill maps
2_Assembly           BOM (grouped by value and footprint), component positions (mm)
3_Documentation      Schematic PDF (9 sheets), PCB top/bottom images, Gerber preview
4_KiCad_Sources      KiCad project: schematic (5 files), PCB, project rules, custom
                     library DPSS_Custom (PLD500 symbol and footprint)

Rev C (requested at the Phase 2 review: new power supply, 4-5 lasers):
- One Wavelength Electronics PLD500 laser driver module per laser, 5 channels
  (U105..U505). The modules are bought separately and plug into the board.
- Gated set point + OPA197 x1.6 into the PLD500 Analog Input (100 mA/V):
  160 mA/V, 400 mA at DAC full scale (2.5 V).
- Single 5 V input: MEAN WELL GSM60A05-P1J (5 V, 6 A, IEC 60601-1), 2.1 mm
  centre-positive plug, 4 A fuse, AO3401A reverse-polarity FET, SMAJ6.0A TVS.
  The 12 V jack and the LM2596 / TPS60403 converters of Rev B are removed.
- Second DAC8565 (CH5), ADS7830 for the five I Monitor outputs, DRV_FLT line.

BEFORE ORDERING
1. Open the project in KiCad 10 (it opens KiCad 7 files directly) and run ERC,
   DRC and "Update PCB from schematic" (parity). The ERC was not run on the build
   machine (KiCad 7 command line has no ERC).
2. Print the PCB 1:1 and check the PLD500 footprint against a real module
   (15 pins 0.025" square on 0.1" pitch, holes >= 0.965 mm, 4-40 screw hole
   3.27 mm). The footprint was drawn from the datasheet mechanical drawing.
3. Confirm the stage BNC level and the temperature-OK signal with the supervisor.

BEFORE THE FIRST POWER-UP
- The PLD500 connects the laser ANODE to +5 V. The DJ532-40 case is its anode, so
  the laser case is at +5 V: mount every laser electrically isolated from the
  optical table (insulating holder or pad). Confirm this with the supervisor.
- Set each PLD500 before connecting a laser: I SET trimpot fully counter-clockwise
  (it adds to the Analog Input), LIMIT I trimpot to 420 mA (read on LIM I Monitor),
  constant-current operation as in the PLD datasheet.
- Jumpers JP801 (camera trigger) and JP802 (stage output) are left OPEN.
- After ENABLE rises the PLD500 waits >= 1.5 s and ramps for 250 ms (slow start);
  the firmware refuses ON/POS for 2 s.
