import machine
import struct
import time

from machine import ADC, I2CTarget, Pin, freq
from neopixel import NeoPixel

from ppad import DEFAULT_ADDRESS, Register


# Configuration
try:
    from config import I2C_ADDRESS
except ImportError:
    I2C_ADDRESS = DEFAULT_ADDRESS
try:
    from config import SPIN_WAIT_MS as DEFAULT_SPIN_WAIT_MS
except ImportError:
    DEFAULT_SPIN_WAIT_MS = const(10)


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


last_write_addr = None

def on_end_write(i2c_target: I2CTarget) -> None:
    global last_write_addr
    write_addr = i2c_target.memaddr
    if last_write_addr is None or write_addr < last_write_addr:
        last_write_addr = write_addr


def main_loop() -> None:
    regs = bytearray(18)
    struct.pack_into("<I", regs, Register.CPU_HZ, freq())
    regs[Register.SPIN_WAIT_MS] = DEFAULT_SPIN_WAIT_MS

    # Force an update of the NeoPixel and status LED
    global last_write_addr
    last_write_addr = Register.NEOPIXEL_R

    i2c = I2CTarget(addr=I2C_ADDRESS, mem=regs)
    i2c.irq(on_end_write, trigger=I2CTarget.IRQ_END_WRITE)

    while True:
        if last_write_addr is not None:
            # Handle CPU frequency changes.
            if last_write_addr <= Register.CPU_HZ:
                new_freq = struct.unpack_from("<I", regs, Register.CPU_HZ)[0]
                print(f"Setting CPU frequency to {new_freq} Hz")
                try:
                    freq(new_freq)
                except ValueError
                    pass
                struct.pack_into("<I", regs, Register.CPU_HZ, freq())

            # Handle NeoPixel updates.
            if last_write_addr <= Register.NEOPIXEL_B:
                pixel.fill(regs[Register.NEOPIXEL_R:Register.NEOPIXEL_R + 3])
                pixel.write()

            # Handle status LED updates.
            if last_write_addr <= Register.LED_R:
                led_r.value(not regs[Register.LED_R])
            if last_write_addr <= Register.LED_G:
                led_g.value(not regs[Register.LED_G])
            if last_write_addr <= Register.LED_B:
                led_b.value(not regs[Register.LED_B])

            last_write_addr = None

        # Update the current state.
        state = pot.read_u16() & 0xfffc
        if not button_a.value():
            state |= 1
        if not button_b.value():
            state |= 2
        struct.pack_into("<H", regs, Register.STATE, state)

        time.sleep_ms(regs[Register.SPIN_WAIT_MS])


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

    led_r.low()


if __name__ == "__main__":
    main()
