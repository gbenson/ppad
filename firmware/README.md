# PPad firmware

## Installation

1. Install MicroPython on the board, if you haven't already.  I used v1.29.0
   (2026-08-24) from <https://micropython.org/download/PIMORONI_TINY2040/>,
   but anything recent should work.

2. Connect to the board via USB, then use
   [mpremote](https://docs.micropython.org/en/latest/reference/mpremote.html):

```sh
mpremote mip install --target / github:gbenson/ppad/firmware
```

## Usage

It should just work😊

## Troubleshooting

Try resetting the board with one of the buttons held down if you have
trouble connecting with USB after installing the firmware.  Normally
PPad underclocks the MCU to save power, but either button held down
during startup makes it skip this step and run at normal speed.
