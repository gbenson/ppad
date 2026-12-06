# PPad

A DIY I2C paddle controller, for Pong, Breakout, etc.

![A PPad plugged into a Tufty 2350 running a test app](assets/20261206_150309.jpg)

## Getting started

To start using PPad in your project, you first need get the `ppad.py`
MicroPython library onto your device.
[mpremote](https://docs.micropython.org/en/latest/reference/mpremote.html)
works, if your board supports it:

```sh
mpremote mip install github:gbenson/ppad
```

Otherwise just copy `ppad.py` across however you normally do that.

Then import the `PPad` class and its default address, create an `I2C`
object on the correct bus and pins for your QwST port, and create a
`PPad` object with the `I2C` instance and the `ADDRESS`:

```python
from machine import I2C
from ppad import PPad, State
from ppad import DEFAULT_ADDRESS as ADDRESS

i2c = I2C(scl=4, sda=3)   # Change the pins to suit your setup
pad = PPad(i2c, ADDRESS)
```

Now you can query its state and set its LED colors:

```python
import time

while True:
    state = pad.state
    level = state.position >> 8
    a = state.pressed(State.BUTTON_A)
    b = state.pressed(State.BUTTON_B)

    pad.led.rgb = (
        255 if a else 0,
        0 if a or b else 255,
        255 if b else 0,
    )
    pad.pixel.rgb = (
        level if a else 255 - level,
        level if b else 255 - level,
        255 - level if b else level,
    )
    time.sleep_ms(10)
```
