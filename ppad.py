import struct

from machine import I2C
from micropython import const


DEFAULT_ADDRESS = const(0x70)  # ord("p")

class Register:
    CPU_HZ = const(0x00)  # CPU frequency (u32el, Hz)
    #_CPU_HZ_BITS_8_15 = const(0x01)
    #_CPU_HZ_BITS_16_23 = const(0x02)
    #_CPU_HZ_BITS_24_31 = const(0x03)

    SPIN_WAIT_MS = const(0x04)  # Main loop delay (u8, ms)

    #_RESERVED_0x05 = const(0x05)
    #_RESERVED_0x06 = const(0x06)
    #_RESERVED_0x07 = const(0x07)

    NEOPIXEL_R = const(0x08)  # NeoPixel R (u8)
    NEOPIXEL_G = const(0x09)  # NeoPixel G (u8)
    NEOPIXEL_B = const(0x0a)  # NeoPixel B (u8)

    #_RESERVED_0x0b = const(0x0b)

    LED_R = const(0x0c)  # Status LED R (u8)
    LED_G = const(0x0d)  # Status LED G (u8)
    LED_B = const(0x0e)  # Status LED B (u8)

    #_RESERVED_0x0f = const(0x0f)

    STATE = const(0x10)  # ADC+buttons (u16el)
    #_STATE_BITS_8_15 = const(0x11)


class State:
    def __init__(self):
        self._encoded = -1


class PPad:
    def __init__(self, i2c: I2C, address: int = DEFAULT_ADDRESS):
        self._i2c = i2c
        self._addr = address
        self._state = State()

    def read_state(self) -> State:
        state = self._state
        state._encoded = self._read_uint16(REG_STATE)
        return state

    def _read_uint16(self, reg: int) -> int:
        buffer = self._i2c.readfrom_mem(self._addr, reg, 2)
        return struct.unpack("<H", buffer)[0]
