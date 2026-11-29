import struct

from machine import I2C
from micropython import const


DEFAULT_ADDRESS = const(0x70)  # ord("p")

REG_STATE = const(0x00)    # u16 little endian (lsb, msb in 0x00, 0x01)
REG_FLAGS = const(0x02)    # u8 FLAG_* bitmask
REG_PIXEL_R = const(0x03)  # NeoPixel R (0..255)
REG_PIXEL_G = const(0x04)  # NeoPixel G (0..255)
REG_PIXEL_B = const(0x05)  # NeoPixel B (0..255)

FLAG_LED_B = const(0x01)  # Tiny2040 LED B
FLAG_LED_G = const(0x02)  # Tiny2040 LED G
FLAG_LED_R = const(0x04)  # Tiny2040 LED R
FLAG_AUTO_PIXEL = const(0x08)  # update pixel color to follow pot position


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
