# DPSS 5-channel laser driver (Rev C) - Pico 2 (RP2350) firmware configuration
# Pin numbers are GPIO numbers and match the KiCad schematic (controller.kicad_sch).

FW_VERSION = "DPSS5CH-FW 0.2 (Phase 2 Rev C, simulation build)"
SYS_CLK_HZ = 150_000_000          # RP2350 default system clock; PIO runs at this clock (divider 1)

# ---- GPIO map (Pico 2 pin -> GPIO) ----
PIN_I2C_SDA = 0                   # I2C0 to the ADS7830 current-monitor ADC
PIN_I2C_SCL = 1
PIN_LASER_ON_BASE = 2             # GPIO2..GPIO6 = LASER_ON1..5 (100 k pull-downs on the board)
N_CH = 5
PIN_FAULT_RST = 7                 # clock of the 74LVC2G74 fault latch (re-arm ENABLE)
PIN_WDI = 8                       # TPS3823 watchdog input (toggle < 1.6 s)
PIN_DRV_FLT = 9                   # PLD500 'LIM I Status' of all channels (wired-OR, low = latched off)
PIN_CAM_EXPOS = 10                # camera "Status Expos" (input, via 74LVC1G17)
PIN_CAM_TRIG = 11                 # camera exposure trigger (output, via 74LVC1G125)
PIN_STAGE_IN = 12                 # stage in-position trigger (input, via 74LVC1G17)
PIN_STAGE_OUT = 13                # trigger to the stage controller (output, via 74LVC1G125)
PIN_TEMP_OK = 14                  # temperature-OK from the lab's temperature unit (opto, active high)
PIN_ENABLE = 15                   # hardware safety chain output (read only)
PIN_CAM_OE_N = 16                 # camera trigger buffer enable, active low (pull-up = disabled)
PIN_DAC_SYNC = 17                 # DAC8565 SYNC (SPI0 CSn, driven by software)
PIN_DAC_SCLK = 18                 # SPI0 SCK
PIN_DAC_DIN = 19                  # SPI0 TX
PIN_STAGE_OE_N = 20               # stage trigger buffer enable, active low
PIN_DAC2_SYNC = 21                # second DAC8565 SYNC (channel 5 on its output A)
DAC_MAP = ((0, 0), (0, 1), (0, 2), (0, 3), (1, 0))   # laser channel -> (DAC device, DAC output)

# ---- current channel (Rev C: commercial Wavelength PLD500 driver per laser) ----
DAC_VREF_V = 2.5                  # DAC8565 internal reference -> full scale 2.5 V
AIN_GAIN = 1.6                    # OPA197 stage: V_AIN = 1.6 x V_DAC (0..4.0 V)
PLD_MA_PER_V = 100.0              # PLD500 analog input transfer function (constant current mode)
GM_MA_PER_V = 160.0               # = AIN_GAIN x PLD_MA_PER_V: I = 160 mA/V * V_DAC (same as Rev B)
I_HW_CLAMP_MA = 400.0             # DAC full scale (2.5 V -> 4.0 V -> 400 mA); DJ532-40 maximum
I_DRV_LIMIT_MA = 420.0            # PLD500 LIMIT I trimpot setting (latching, second hardware limit)
DRV_START_MS = 2000               # PLD500 slow start after LD Enable: >= 1.5 s delay + 250 ms ramp
IMON_MA_PER_V = 200.0             # PLD500 I Monitor output
ADC_ADDR = 0x48                   # ADS7830, A1 = A0 = 0
ADC_VREF_V = 2.5                  # ADS7830 internal reference (8 bit -> 1.95 mA per LSB)
IMON_PERIOD_MS = 100              # current-monitor check period
IMON_IDLE_MAX_MA = 20.0           # with LASER_ON low the driver must give ~0 mA (I SET trimpot at 0)
I_LIMIT_DEFAULT_MA = 330.0        # per-unit firmware limit until the unit is calibrated
                                  # (datasheet: 40 mW typ. at 330 mA; 50 mW max. reached ~382 mA)
RAMP_MIN_MS = 100                 # requirement E5: 0 -> limit takes at least 100 ms
RAMP_STEP_MS = 2                  # ramp update period

# ---- timing defaults (can be changed with commands) ----
SETTLE_US_DEFAULT = 2000          # stage in-position -> laser ON (mechanical settling)
LEAD_US_DEFAULT = 5000            # laser ON -> camera trigger (>= 5 tau of the DPSS output)
TRIG_US_DEFAULT = 10              # camera trigger pulse width (mode B)
STAGE_PULSE_US_DEFAULT = 100      # pulse to the stage controller
MAX_EMIT_MS_DEFAULT = 2000        # laser ON longer than this without end of exposure -> FAULT
HEARTBEAT_MS = 3000               # no command from the PC for this long while emitting -> FAULT
WDI_PERIOD_MS = 200               # watchdog toggle period (TPS3823-33 timeout 1.6 s typ.)

# ---- camera protection (PCO.panda: 3.3 V LVTTL trigger input) ----
CAM_TRIG_MAX_US = 100             # longest trigger pulse the firmware will generate. The camera
                                  # exposure must last longer than the trigger pulse (the PIO
                                  # waits for Status Expos to rise after the pulse; an exposure
                                  # that ends inside the pulse is caught by EXPOSURE_TIMEOUT)
CAM_MIN_PERIOD_US = 25_000        # shortest time between triggers (panda 4.2 bi full frame ~40 fps)

LIMITS_FILE = "limits.json"       # per-unit current limits stored in the Pico flash
