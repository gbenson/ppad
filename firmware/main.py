import struct
import time

from machine import ADC, I2CTarget, Pin
from neopixel import NeoPixel

from ppad import (
    DEFAULT_ADDRESS,
    FLAG_AUTO_PIXEL,
    FLAG_LED_R,
    FLAG_LED_G,
    FLAG_LED_B,
    REG_FLAGS,
    REG_STATE,
    REG_PIXEL_R,
    REG_PIXEL_G,
    REG_PIXEL_B,
)

# Configuration
try:
    from config import I2C_ADDRESS
except ImportError:
    I2C_ADDRESS = DEFAULT_ADDRESS

# Inputs
pot = ADC(Pin(26))

button_a = Pin(6, Pin.IN, Pin.PULL_UP)
button_b = Pin(7, Pin.IN, Pin.PULL_UP)

# Tiny2040 LED
led_r = Pin(18, Pin.OUT)
led_g = Pin(19, Pin.OUT)
led_b = Pin(20, Pin.OUT)

# NeoPixel
pixel = NeoPixel(Pin(5), 1)

RGB_RAINBOW = sum((
    [(255, i, 0) for i in range(256)],        # [red,yellow)
    [(255 - i, 255, 0) for i in range(256)],  # [yellow,green)
    [(0, 255, i) for i in range(256)],        # [green,cyan)
    [(0, 255 - i, 255) for i in range(256)],  # [cyan,blue)
    [(i, 0, 255) for i in range(256)],        # [blue,magenta)
), [])


def main() -> None:
    try:
        _main()
    except Exception:
        try:
            _crash_handler()
        except Exception:
            pass
        raise


def _crash_handler(num_flashes: int = 5, duration: int = 50) -> None:
    led_g.high()
    led_b.high()

    flash_steps = num_flashes * 2 + 1
    for i in range(flash_steps):
        if i & 1:
            # both red
            led_r.low()
            pixel.fill((255, 0, 0))
        else:
            # both black
            led_r.high()
            pixel.fill((0, 0, 0))

        pixel.write()
        time.sleep_ms(duration)

        if not i & 1:
            time.sleep_ms(duration)

    pause_steps = flash_steps - 2
    time.sleep_ms(duration * pause_steps)
    led_r.low()


def _main() -> None:
    assert REG_PIXEL_G == REG_PIXEL_R + 1
    assert REG_PIXEL_B == REG_PIXEL_G + 1

    regs = bytearray(6)
    i2c = I2CTarget(addr=I2C_ADDRESS, mem=regs)

    while True:
        flags = regs[REG_FLAGS]

        # Update the current state.
        state = pot.read_u16() & 0xfffc
        if not button_a.value():
            state |= 1
        if not button_b.value():
            state |= 2
        struct.pack_into("<H", regs, REG_STATE, state)

        # Update the NeoPixel.
        if flags & FLAG_AUTO_PIXEL:
            rgb = RGB_RAINBOW[((state >> 2) * len(RGB_RAINBOW)) >> 14]
            regs[REG_PIXEL_R:REG_PIXEL_B + 1] = rgb
        else:
            rgb = regs[REG_PIXEL_R:REG_PIXEL_B + 1]
        pixel.fill(rgb)
        pixel.write()

        # Update the Tiny2040 LED.
        led_r.value(flags & FLAG_LED_R == 0)
        led_g.value(flags & FLAG_LED_G == 0)
        led_b.value(flags & FLAG_LED_B == 0)

        time.sleep_ms(10)


if __name__ == "__main__":
    main()
