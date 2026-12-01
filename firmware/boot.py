from machine import Pin, freq

# NeoPixel on full white draws ~20mA
# Tiny2040 at 125MHz (the default) draws ~13mA
# Tiny2040 at 48MHz draws ~6mA
# NeoPixel doesn't work lower than 48MHz
#
# [I'm not sure about these numbers... this was measured with the pad
# powered by a Tufty2350 with an INA169 current sensor in the middle
# read by a second Tiny2040 with a display.  The Tufty was running on
# battery, the pad running off the Tufty's I2C VCC, and everything
# else powered by the second Tiny2040's USB power, but the current
# sensor would read 25mA when the pad was on USB but 36mA with the
# Tufty2350 sleeping (and presumably having depowered its Qwiic port:
# multimeter said so, and the pad seemed to be off) so something's
# not right.  But, current consistently rose when the pad powered
# on, and consistently rose again when the NeoPixel went from dark
# to full white, so I'm going by the differences, not the absolute
# values.]

button_a = Pin(6, Pin.IN, Pin.PULL_UP)
button_b = Pin(7, Pin.IN, Pin.PULL_UP)

# Drop the CPU frequency to 48MHz if neither button is pressed.
if button_a.value() and button_b.value():
    freq(48_000_000)
