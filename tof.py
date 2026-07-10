from machine import Pin, I2C
import VL53L0X  # you'll need a MicroPython driver library for this

i2c = I2C(0, sda=Pin(0), scl=Pin(1), freq=400000)
tof = VL53L0X.VL53L0X(i2c)
tof.start()

while True:
    print(tof.read())