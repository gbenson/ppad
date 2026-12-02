import struct

from machine import I2C
from micropython import const

DEFAULT_ADDRESS = const(0x70)  # ord("p")


class _PPad:
    def __init__(self, i2c: I2C, address: int = DEFAULT_ADDRESS):
        self._i2c = i2c
        self._addr = address

    def read(self, reg: int, n: int) -> bytes:
        return self._i2c.readfrom_mem(self._addr, reg, n)

    def write(self, reg: int, data: bytes) -> None:
        self._i2c.writeto_mem(self._addr, reg, data)

    def read_uint16(self, reg: int) -> int:
        return struct.unpack("<H", self.read(reg, 2))[0]

    def read_3uint8(self, reg: int) -> tuple[int, int, int]:
        return struct.unpack("3B", self.read(reg, 3))

    def write_3uint8(self, reg: int, value: tuple[int, int, int]) -> None:
        self.write(reg, bytearray(value))


class State:
    BUTTON_A = const(0x0001)
    BUTTON_B = const(0x0002)
    POSITION = const(0xfffc)

    def __init__(self):
        self._encoded = -1

    @property
    def position(self) -> int:
        position = self._encoded & self.POSITION  # max(position) is 0xfffc;
        return position | (position >> 14)  # make max(self.position) be 0xffff

    def pressed(self, button: int) -> bool:
        return bool(self._encoded & button)


class LED:
    def __init__(self, pad: _PPad, base_register: int):
        self._pad = pad
        self._reg = base_register

    @property
    def rgb(self) -> tuple[int, int, int]:
        return tuple(self._pad.read_3uint8(self._reg))

    @rgb.setter
    def rgb(self, rgb: tuple[int, int, int]) -> None:
        self._pad.write_3uint8(self._reg, rgb)


class PPad:
    REG_STATE         = const(0x00)  # ADC+buttons LSB
    _REG_STATE_MSB    = const(0x01)  # ADC+buttons MSB
    # reserved 2      = const(0x02)
    # reserved 3      = const(0x03)
    # reserved 4      = const(0x04)
    REG_LED_R         = const(0x05)  # Status LED R
    REG_LED_G         = const(0x06)  # Status LED G
    REG_LED_B         = const(0x07)  # Status LED B
    REG_NEOPIXEL_R    = const(0x08)  # NeoPixel R
    REG_NEOPIXEL_G    = const(0x09)  # NeoPixel G
    REG_NEOPIXEL_B    = const(0x0a)  # NeoPixel B
    # reserved 11     = const(0x0b)
    # reserved 12     = const(0x0c)
    # reserved 13     = const(0x0d)
    # reserved 14     = const(0x0e)
    REG_LOOP_DELAY_MS = const(0x0f)  # Main loop delay

    def __init__(self, i2c: I2C, address: int = DEFAULT_ADDRESS):
        self._pad = _PPad(i2c, address)
        self._led = LED(self._pad, self.REG_LED_R)
        self._pixel = LED(self._pad, self.REG_NEOPIXEL_R)
        self._state = State()

    @property
    def led(self) -> LED:
        return self._led

    @property
    def pixel(self) -> LED:
        return self._pixel

    @property
    def state(self) -> State:
        state = self._state
        state._encoded = self._pad.read_uint16(self.REG_STATE)
        return state
