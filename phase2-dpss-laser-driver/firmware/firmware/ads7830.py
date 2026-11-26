# ADS7830 (TI, 8-bit, 8-channel, I2C) driver for the PLD500 current monitors (Rev C).
# Command byte (ADS7830 datasheet, SBAS302): SD C2 C1 C0 PD1 PD0 x x
#   SD = 1 single-ended; channel select bits are interleaved: CH0..CH7 -> 0,4,1,5,2,6,3,7;
#   PD1:PD0 = 11 -> internal 2.5 V reference on, converter on.
SEL = (0, 4, 1, 5, 2, 6, 3, 7)


def command(channel):
    if not 0 <= channel <= 7:
        raise ValueError("channel")
    return 0x80 | (SEL[channel] << 4) | 0x0C


def code_to_volts(code, vref=2.5):
    return code * vref / 256


class ADS7830:
    def __init__(self, i2c, addr=0x48):
        self.i2c = i2c                  # machine.I2C(0, sda=Pin(0), scl=Pin(1), freq=400_000)
        self.addr = addr

    def read(self, channel):
        self.i2c.writeto(self.addr, bytes((command(channel),)))
        return self.i2c.readfrom(self.addr, 1)[0]
