import struct
import time

from micropython import const
from machine import ADC, I2CTarget, Pin
from neopixel import NeoPixel

# Configuration
try:
    from config import I2C_ADDRESS
except ImportError:
    I2C_ADDRESS = ord("p")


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
    led = (led_r, led_g, led_b)
    led_colors = [
        7, # white
        2, # green
        4, # blue
        1, # red
    ]

    pixel_colors = sum((
        #[(i, 0, 0) for i in range(256)],           # [black,red)
        [(255, i, 0) for i in range(256)],         # [red,yellow)
        [(255 - i, 255, 0) for i in range(256)],   # [yellow,green)
        [(0, 255, i) for i in range(256)],         # [green,cyan)
        [(0, 255 - i, 255) for i in range(256)],   # [cyan,blue)
        [(i, 0, 255) for i in range(256)],         # [blue,magenta)
        #[(255, 0, 255 - i) for i in range(256)],  # [magenta,red)
        #[(255, i, 255) for i in range(256)],       # [magenta,white)
    ), [])


    def irq_handler(i2c_target: I2CTarget):
        flags = i2c_target.irq().flags()
        if flags & I2CTarget.IRQ_END_READ:
            print("controller read target at addr", i2c_target.memaddr)
            mem[:2] = "xo"
        if flags & I2CTarget.IRQ_END_WRITE:
            print("controller wrote target at addr", i2c_target.memaddr)

    mem = bytearray(8)
    i2c = I2CTarget(addr=I2C_ADDRESS, mem=mem)
    i2c.irq(irq_handler)

    while True:
        # Update the current state.
        state = pot.read_u16() & 0xfffc
        if not button_a.value():
            state |= 1
        if not button_b.value():
            state |= 2
        struct.pack_into("<H", mem, 0, state)

        # Update the NeoPixel.
        pixel.fill(pixel_colors[((state >> 2) * len(pixel_colors)) >> 14])
        pixel.write()

        # Update the Tiny2040 LED.
        rgb = led_colors[state & 3]

        led_r.value(rgb & 1 == 0)
        led_g.value(rgb & 2 == 0)
        led_b.value(rgb & 4 == 0)

        time.sleep_ms(10)


if __name__ == "__main__":
    main()
