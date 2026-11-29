# Phase 2 — Five-Channel DPSS Laser Driver with Camera and Stage Synchronization

**Raspberry Pi Pico 2 (MicroPython + PIO) · 5 × Wavelength PLD500 laser drivers · single 5 V medical adapter · hardware safety chain · KiCad · ngspice / Python**

Phase 2 replaces the LEDs of Phase 1 with **DPSS lasers** (diode-pumped solid-state), starting with the **Thorlabs DJ532-40** (532 nm, 40 mW), and adds what a scanning microscope needs: every image must be taken **with exactly one laser on, at a known time, after the stage has stopped moving**.

The system has three players:

- **Host PC (the master):** holds the scan plan, moves the Holmarc XYZ-θ stage, controls the PCO.panda 4.2 bi camera and stores the images.
- **Driver board (this project):** a Pico 2 that sets the current of up to five lasers and switches each one on and off in sync with the stage and camera signals.
- **Hardware safety chain:** key switch, interlock, temperature-OK and a watchdog that cut the laser current **without depending on the firmware**.

As in Phase 1, everything was verified in simulation; no hardware was built.

Report (IEEE format): [`docs/DPSS_Laser_Driver_Phase2_Report_IEEE.pdf`](docs/DPSS_Laser_Driver_Phase2_Report_IEEE.pdf)
Requirements and architecture, Rev 4: [`docs/DPSS_Laser_Driver_Phase2_Requirements_Architecture_Rev4.pdf`](docs/DPSS_Laser_Driver_Phase2_Requirements_Architecture_Rev4.pdf)

<p align="center">
  <img src="../docs/images/phase2/fig_system.png" width="760" alt="System block diagram, Rev C">
</p>

---

## Rev C: what changed after the review

At the Phase 2 review my supervisor asked for two changes: **a different power supply** and **a driver that can handle four to five lasers**. Instead of stretching my discrete current channel (Rev B), I redesigned the board around commercial parts:

| | Rev B (before) | Rev C (now) |
|---|---|---|
| Laser driver | Discrete sink per channel: OPA4197 + NDT3055L + 1 Ω sense, REF3025 clamp, G6K relay | **One Wavelength PLD500 module per laser** (500 mA, latching current limit, shorting relay, slow start, current monitor) |
| Channels | 4 | **5** (two DAC8565) |
| Power | 12 V jack + LM2596 (+5 V) + LM2596 inverting (−3.3 V) + TPS60403 (−5 V) | **One 5 V, 6 A medical adapter** (MEAN WELL GSM60A05, IEC 60601-1) |
| Laser connection | Anode (case) at ground | Anode (case) at **+5 V**, so the laser mounts must be isolated |
| Board | 170 × 120 mm | 202 × 150 mm |
| Worst stress | −3.3 V converter at 77 % | Adapter at 43 %, every part ≤ 50 % |

The firmware, the safety chain, the camera interface and the timing are the same design, and everything was verified again for Rev C. Rev B is still in the Git history (commit `eebac19`, "Rewrite the main README…").

---

## How one stage position works

For every position of the snake-by-row scan, the board runs this sequence once per laser. The Pico's PIO state machines execute it in hardware, so the CPU doesn't have to:

```
stage "in position" edge → wait SETTLE → laser k ON → wait LEAD (laser output stabilizes)
→ camera exposure → camera's Status Expos falls → laser k OFF (13 ns later) → wait GAP → next laser
```

Each image therefore gets light from only one laser. Two more state machines time-stamp every stage and camera edge with nanosecond resolution and send the time stamps to the PC.

---

## Step by step: what was done

### Step 0 — Requirements and architecture (4 revisions)

The supervisor set the main decisions: lasers switched only through their drive current, the PC as master, Python as the language, microsecond-level trigger timing, and the camera treated as something that must never be put at risk. From these I wrote the requirements, grouped as functional (F), electrical (E), safety (S), interface (I) and thermal (T), each with a test. Revision 3 corrected a camera setting that the Step 6 simulation showed was wrong; **Revision 4** records the Rev C hardware and adds requirement E7 (power input).

### Step 1 — A model of the laser

The DJ532-40 was modeled in **ngspice**: a pump diode fitted to the datasheet's voltage curve, plus a green output that grows with the square of the current above threshold (the laser uses frequency doubling), P = K(I − I<sub>th</sub>)², with K = 1.027 W/A² and I<sub>th</sub> = 162 mA.

The datasheet does not give the optical response time τ, so I swept it from 10 µs to 1 ms. With a **5 ms lead time** before each exposure, the light deficit is below 0.07 % even in the worst case.

<p align="center"><img src="../docs/images/phase2/fig_liv.png" width="440" alt="Laser model vs datasheet"></p>

### Step 2 / 2C — One laser channel

In Rev C each laser has its own **PLD500** module. It is a linear driver (no switching ripple), it takes a 100 mA/V analog set point, and it brings the protections I had to build by hand in Rev B: a latching current limit, a relay that shorts the laser while it is disabled, and a slow start.

<p align="center"><img src="../docs/images/phase2/sch_channel_revc.png" width="460" alt="Rev C laser channel"></p>

The DAC voltage passes an analog switch only when ENABLE **and** LASER_ON are high, then an OPA197 multiplies it by 1.6 and feeds the PLD500. That keeps the same scale as Rev B: **I = 1.6 × 100 mA/V × V<sub>DAC</sub> = 160 mA/V × V<sub>DAC</sub>**, and **400 mA** at the DAC's 2.5 V full scale. The PLD500's own limit is set to 420 mA as a backstop.

The PLD500 has no SPICE model, so I built a behavioral one from its datasheet (Step 2C):

| Test | Result |
|---|---|
| DC transfer | 160.00 mA/V, 400.0 mA at full scale |
| Compliance, adapter at 4.75 V, laser at 2.2 V | 400.0 mA, 2.53 V of headroom |
| Switching (100 µs gated pulse at 40 mW) | 10–90 % in 6.4 µs, **0 % overshoot** |
| Slow start after ENABLE | 0 mA for 1.5 s, then a 250 ms ramp |
| ENABLE falls while emitting | below 1 % in 12.9 µs |
| Interface fault asking for 460 mA | latched off in 2.9 µs (peak 430 mA) |

<p align="center"><img src="../docs/images/phase2/fig_s2c_overview.png" width="620" alt="Step 2C results"></p>

The discrete Rev B channel and its simulation are kept in [`simulation/Step2_Current_channel/`](simulation/Step2_Current_channel/) for reference.

### Step 3 — Full schematic with real parts

A hierarchical KiCad project: a top sheet, power, controller (Pico 2, two DACs, current-monitor ADC, camera, stage and temperature interfaces), safety, and one laser-channel sheet used five times. In total **186 parts and 158 nets**.

| Function | Part |
|---|---|
| Controller | Raspberry Pi Pico 2 (RP2350) |
| Set-point DACs | 2 × DAC8565, 16 bit, 2.5 V reference |
| Laser drivers | 5 × Wavelength PLD500 |
| Interface | OPA197 (×1.6), 74LVC1G08 + TS5A3159 gate, 74AHCT1G125 for LD Enable |
| Current monitor | ADS7830 (I²C), reads the five I Monitor outputs |
| Safety logic | 74LVC2G17 Schmitt buffer, 74LVC1G11 AND, 74LVC2G74 latch, TPS3823 watchdog |
| Power | MEAN WELL GSM60A05 5 V adapter, 4 A fuse, AO3401A reverse-polarity FET, SMAJ6.0A TVS |

### Step 4 — Safety chain simulation (and the Rev B fix)

The key switch and interlock close a CHAIN line. CHAIN, TEMP_OK and the watchdog go into an AND gate that clears a latch. The latch output is **ENABLE**, which gates all five set points, enables the PLD500 modules and lights the emission LED. ENABLE comes back only when everything is OK **and** the firmware sends a reset edge.

<p align="center"><img src="../docs/images/phase2/sch3_safety.png" width="520" alt="Safety chain"></p>

I simulated the whole path, from the interlock contact to the laser light. **This found a real problem** back in Rev A: with the original 10 kΩ/100 nF filter, CHAIN falls slowly into a normal CMOS input, and with the worst-case input threshold the laser took **1.45 ms** to turn off, which fails the 1 ms requirement. **Rev B** added a Schmitt buffer (74LVC2G17) and reduced the capacitor to 10 nF. Rev C keeps that chain and was simulated again with the PLD500 channel:

| Case | Current below 1 % | Requirement S1 (≤ 1 ms) |
|---|---|---|
| Interlock, Rev A, worst case | 1.45 ms | **Fail** |
| Interlock or key, Rev B | 0.18 ms | Pass |
| Interlock or key, **Rev C** | 0.157 ms | Pass |
| TEMP_OK lost, **Rev C** | 0.057 ms | Pass |
| Watchdog reset, **Rev C** | 0.013 ms | Pass |

<p align="center"><img src="../docs/images/phase2/fig_s4_interlock.png" width="440" alt="Interlock opening"></p>

### Step 5 — Firmware (MicroPython + PIO)

The firmware is seven MicroPython files, and only one of them (`hw_pico.py`) touches the hardware. That lets the same core run on the Pico and in the PC simulators. Three PIO programs handle the timing: `frame_seq` runs the frames, `edge_ts` time-stamps edges, and `pulse` drives the stage output.

Safety in firmware: at power-up everything is zero and disabled. Set points above the per-laser limit (default 330 mA) are rejected. For Rev C the firmware also waits 2 s after ENABLE for the PLD500 slow start, and treats a latched driver limit or a current on a channel with no set point as a fault. Any fault switches the lasers off, zeroes the DACs and **stops feeding the watchdog**, so the hardware latch opens too.

With no hardware available, the firmware was validated four ways:

| Check | Result |
|---|---|
| PIO opcodes vs. an independent assembler | 36/36 identical |
| MicroPython syntax (mpy-cross) | 7/7 files compile |
| Unit tests against the requirements | **20/20 pass** |
| Interval error (100 random intervals, cycle-accurate) | ≤ 3.3 ns (requirement 1 µs) |
| Time-stamp error (120 edges) | ≤ 6.7 ns |
| End of exposure → laser off | 13.3 ns |
| Snake scan 4 × 5 positions × **5 lasers** | **100/100** images correctly lit, 9.95 s |
| Firmware on a virtual Pico (Wokwi, Rev B build) | Boot, fault, hardware-timed frame: OK |

<p align="center"><img src="../docs/images/phase2/fig_fw_scan_timeline.png" width="620" alt="Snake scan with five lasers"></p>

Two bugs were found and fixed this way back in Rev B: the stage and camera pins were not configured as inputs, and the main loop did not yield to the USB stack.

See [`firmware/README.md`](firmware/README.md) for the full command set and how to run the verification (`python run_all.py`).

### Step 6 — Camera and stage synchronization

The PC client ran complete snake scans against the simulated board, with a **rolling-shutter camera model** built from the pco.panda manual. The camera's 2048 lines start one after another, 12.17 µs apart, so the last line starts 24.9 ms after the first.

**Finding 1: the camera setting matters.** The board turns the laser off when the camera's Status Expos signal falls, so that signal has to cover the exposure of *every* line. Only the setting **"Status Expos = overall time of All lines"** lights every row. With "First Line", 1555 of the 2048 rows got less than half the light, and that is the kind of mistake no electrical check would ever catch.

<p align="center"><img src="../docs/images/phase2/fig_s6_expos_setting.png" width="460" alt="Light per row for each Status Expos setting"></p>

**Finding 2: who triggers the camera.** I compared mode B (the board triggers the camera) with mode A (the PC triggers it by software), using three assumed PC latency profiles. Each case ran 400 images (four lasers); I re-ran it with the Rev C firmware and got identical results:

| Mode | Exposure start after laser stable | Unused light per image | 4 × 5 scan time |
|---|---|---|---|
| B (board) | 0.031 ms | 5.0 ms | 10.44 s |
| A1 (tuned PC loop) | 1.5 ms | 6.5 ms | 10.57 s |
| A2 (typical Python) | 3.4 ms | 8.4 ms | 10.71 s |
| A3 (15.6 ms Windows timer) | 9.9 ms | 14.9 ms | 11.23 s |

Every image came out correct in every mode: a late trigger costs time, not images. **Mode A is recommended** because it needs no electrical connection to the camera input, and it only costs 1–8 % of scan time.

<p align="center"><img src="../docs/images/phase2/fig_s6_timeline.png" width="620" alt="Mode A vs Mode B timeline"></p>

### Step 7 — PCB and fabrication package (Rev C)

- **Four layers, 202 × 150 mm.** 5 V input at the top left, Pico 2 in the center, camera, stage and safety at the top right, and the five PLD500 modules along the bottom, each above its laser connector.
- **Layer stack:** In1 is a solid ground plane, In2 is a +5 V plane that carries the laser currents.
- **PLD500 footprint:** drawn from the mechanical drawing in the datasheet (15 pins on 2.54 mm, 4-40 screw). It should be checked with a 1:1 print before ordering.
- **Routing:** Freerouting with net classes (1 mm for the input and laser currents, 0.3 mm for power, 0.25 mm for signals).
- **Checks:** **DRC 0 errors, 0 unconnected items**; the netlist has no unconnected pins or single-pin nets. The files were generated with the KiCad 7 tools and open in KiCad 10, where the ERC has to be run.

<p align="center"><img src="../docs/images/phase2/fig_pcb.png" width="620" alt="PCB top layer, Rev C"></p>

### Thermal check and test report

With all five lasers at 400 mA the board draws 2.6 A, **43 %** of the adapter's 6 A. Each PLD500 dissipates about 1.3 W of its 9 W, and the reverse-polarity FET is at 29 %. In a normal scan only one laser is on at a time, so the board draws about 0.7 A. Rev C removes the −3.3 V converter that was the weak point of Rev B (77 %).

The test report has 19 test cases: **17 pass**. TC-07 is the Rev A failure that led to Rev B, and TC-18 is waiting for the ERC in KiCad 10.

---

## Before building the board

- [ ] Run ERC, DRC and "Update PCB from schematic" in KiCad 10
- [ ] Print the PCB 1:1 and check the PLD500 footprint against a real module
- [ ] **Mount every laser electrically isolated from the optical table** (the case is at +5 V) and confirm this with the supervisor
- [ ] Set each PLD500: I SET fully counter-clockwise, LIMIT I at 420 mA, constant-current mode

## Future objectives for Phase 2

**Waiting on the supervisor**
- [ ] Confirm the stage's BNC signal: voltage level, direction and real step time (300 ms was assumed)
- [ ] Confirm the electrical form of the temperature-OK signal
- [ ] Confirm the camera settings: Status Expos = "overall time of All lines", and trigger mode A
- [ ] Get the specifications of the other DPSS lasers (up to four more)

**Design improvements**
- [ ] Relax the firmware GAP rule (GAP + LEAD ≥ 25 ms is conservative), saving about 57 ms per stage position
- [ ] Before every scan, have the PC compare the measured Status Expos width with the expected value (exposure + 24.9 ms) to catch a wrong camera setting
- [ ] Re-run the firmware on Wokwi with the Rev C pin map

**Hardware**
- [ ] Fabricate and assemble the board
- [ ] Measure the real DPSS response time τ (a short τ allows a shorter LEAD), the safety-chain timing, and the PC trigger latency using the board's own time stamps
- [ ] Calibrate the current limit of each laser module

---

## Folder contents

| Path | What is inside |
|---|---|
| `docs/` | Phase 2 report (IEEE) and Requirements & Architecture Rev 4 |
| `kicad/` | KiCad hierarchical project: `DPSS_Driver_5ch.kicad_sch` (top), `power`, `controller`, `safety`, `laser_channel` sheets, `.kicad_pcb`, `.kicad_pro`, and the `DPSS_Custom` library (PLD500 symbol and footprint) |
| `fabrication/gerbers/` | 4 copper, 2 mask, 2 paste, 2 silkscreen, outline, job file, PTH/NPTH drill + drill maps |
| `fabrication/assembly/` | Grouped BOM and pick-and-place file |
| `fabrication/docs/` | Schematic PDF, top/bottom PCB images, Gerber preview |
| `fabrication/DPSS_Driver_5ch_Fabrication_Package_RevC.zip` | Everything above in one file, with the fabrication notes |
| `firmware/firmware/` | The seven MicroPython files that go on the Pico 2 |
| `firmware/pc/` | PC client (pyserial) and a snake-scan example |
| `firmware/sim/` | PIO assembler check, PIO emulator runs, board model with a PLD500 model, unit tests, Step 6 camera models; results in `sim/results/` |
| `firmware/wokwi/` | Files to run the (Rev B) firmware on a virtual Pico in Wokwi |
| `simulation/Step1_DPSS_model/` | ngspice laser model and fit |
| `simulation/Step2_Current_channel/` | Rev B discrete channel tests (kept for reference) |
| `simulation/Step2C_Driver_interface/` | Rev C channel: interface + PLD500 model (DC, compliance, gate, slow start, switch-off, limit) |
| `simulation/Step4_Safety_chain/` | ngspice/XSPICE safety-chain cases, Rev A/B and Rev C, results CSV |
| `simulation/Step6_Camera_modes/` | Rolling-shutter results, mode A vs B, Status Expos settings |

Each simulation folder has its own `README.txt` with the exact commands to re-run it.
