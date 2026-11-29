from machine import I2C
from micropython import const

DEFAULT_ADDRESS = const(0x70)  # ord("p")


class State:
    def __init__(self):
        self._encoded = -1


class PPad:
    STATE = const(0x00)

    def __init__(self, i2c: I2C, address: int = DEFAULT_ADDRESS):
        self._i2c = i2c
        self._addr = address
        self._state = State()

    def read_state(self) -> State:
        state = self._state
        state._encoded = self._read_uint16(self.STATE)
        return state

    def _read_uint16(self, reg: int) -> int:
        buffer = self._i2c.readfrom_mem(self._addr, reg, 2)
        return struct.unpack("<H", buffer)[0]
