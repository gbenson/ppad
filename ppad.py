import struct

from machine import I2C
from micropython import const

DEFAULT_ADDRESS = const(0x70)  # ord("p")


class State:
    BUTTON_A = const(0x0001)
    BUTTON_B = const(0x0002)
    POSITION = const(0xfffc)

    def __init__(self):
        self._encoded = -1


class PPad:
    REG_STATE        = const(0x00)  # ADC+buttons LSB
    _REG_STATE_MSB   = const(0x01)  # ADC+buttons MSB
    # reserved2      = const(0x02)
    # reserved3      = const(0x03)
    # reserved4      = const(0x04)
    REG_LED_R        = const(0x05)  # Status LED R
    REG_LED_G        = const(0x06)  # Status LED G
    REG_LED_B        = const(0x07)  # Status LED B
    REG_NEOPIXEL_R   = const(0x08)  # NeoPixel R
    REG_NEOPIXEL_G   = const(0x09)  # NeoPixel G
    REG_NEOPIXEL_B   = const(0x0a)  # NeoPixel B
    REG_SPIN_WAIT_MS = const(0x0b)  # Main loop delay
    REG_CPU_FREQ_HZ  = const(0x0c)  # CPU frequency LSB
    # cpu_freq 3of4  = const(0x0d)  # CPU frequency bits 8-15
    # cpu_freq 2of4  = const(0x0e)  # CPU frequency bits 16-23
    # cpu_freq LSB   = const(0x0f)  # CPU frequency MSB

    def __init__(self, i2c: I2C, address: int = DEFAULT_ADDRESS):
        self._i2c = i2c
        self._addr = address
        self._state = State()

    def read(self) -> State:
        state = self._state
        state._encoded = self._read_uint16(self.REG_STATE)
        return state

    def _read_uint16(self, reg: int) -> int:
        buffer = self._i2c.readfrom_mem(self._addr, reg, 2)
        return struct.unpack("<H", buffer)[0]
