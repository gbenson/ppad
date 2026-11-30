import struct
import time

try:
    from collections.abc import Sequence
except ImportError:
    pass

from machine import ADC, I2CTarget, Pin, freq
from micropython import const
from neopixel import NeoPixel

from ppad import DEFAULT_ADDRESS, PPad, State


# Configuration
try:
    from config import I2C_ADDRESS
except ImportError:
    I2C_ADDRESS = DEFAULT_ADDRESS
try:
    from config import SPIN_WAIT_MS as DEFAULT_SPIN_WAIT_MS
except ImportError:
    DEFAULT_SPIN_WAIT_MS = const(10)


# User inputs
pot = ADC(Pin(26))

button_a = Pin(6, Pin.IN, Pin.PULL_UP)
button_b = Pin(7, Pin.IN, Pin.PULL_UP)


# Tiny2040 LED
led_r = Pin(18, Pin.OUT)
led_g = Pin(19, Pin.OUT)
led_b = Pin(20, Pin.OUT)

def set_status(rgb: Sequence[int]) -> None:
    r, g, b = rgb
    led_r.value(not r)
    led_g.value(not g)
    led_b.value(not b)


# NeoPixel
pixel = NeoPixel(Pin(5), 1)

def set_pixel(rgb: Sequence[int]) -> None:
    pixel[0] = rgb
    pixel.write()


# Colors
BLACK = const((0, 0, 0))
RED = const((255, 0, 0))
YELLOW = const((255, 255, 0))
GREEN = const((0, 255, 0))


# I2C
class IRQHandler:
    def __init__(self, i2c_target: I2CTarget) -> None:
        self._called = False
        self._irq = i2c_target.irq(self, trigger=I2CTarget.IRQ_END_WRITE)

    def __call__(self, i2c_target: I2CTarget) -> None:
        self._called = True

    @property
    def called(self) -> bool:
        if (result := self._called):
            self._called = False
        return result


def main_loop() -> None:
    set_pixel(BLACK)
    set_status(YELLOW)

    regs = bytearray(16)
    regs[PPad.REG_SPIN_WAIT_MS] = DEFAULT_SPIN_WAIT_MS
    struct.pack_into("<I", regs, PPad.REG_CPU_FREQ_HZ, freq())

    i2c = I2CTarget(addr=I2C_ADDRESS, mem=regs)
    irq_handler = IRQHandler(i2c)

    set_status(BLACK)
    while True:
        # Update current state.
        state = pot.read_u16() & State.POSITION
        if not button_a.value():
            state |= State.BUTTON_A
        if not button_b.value():
            state |= State.BUTTON_B
        struct.pack_into("<H", regs, PPad.REG_STATE, state)

        if irq_handler.called:
            set_status(regs[PPad.REG_LED_R:PPad.REG_LED_R + 3])
            set_pixel(regs[PPad.REG_NEOPIXEL_R:PPad.REG_NEOPIXEL_R + 3])

            new_freq = struct.unpack_from("<I", regs, PPad.REG_CPU_FREQ_HZ)[0]
            if new_freq != freq():
                print(f"Setting CPU frequency to {new_freq} Hz")
                try:
                    freq(new_freq)
                except Exception as e:
                    print(f"FAIL: {type(e)}: {e}")
                new_freq = freq()
                print(f"CPU frequency now {new_freq} Hz")
                struct.pack_into("<I", regs, PPad.REG_CPU_FREQ_HZ, new_freq)

        time.sleep_ms(regs[PPad.REG_SPIN_WAIT_MS])


def main() -> None:
    try:
        main_loop()
    except Exception:
        try:
            crash_animation()
        except Exception:
            pass
        raise


def crash_animation(num_flashes: int = 5, duration: int = 50) -> None:
    led_g.high()
    led_b.high()

    for i in range(num_flashes * 2 + 1):
        color = RED if i & 1 else BLACK

        set_status(color)
        set_pixel(color)

        time.sleep_ms(duration)

        if not i & 1:
            time.sleep_ms(duration)

    led_r.low()


if __name__ == "__main__":
    main()
