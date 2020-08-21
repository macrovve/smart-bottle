# TODO add some example to use led and hx711

from devices import LED, WeightSensor
from time import sleep
import RPi.GPIO as GPIO


def led_example():
    led = LED(12)
    while True:
        led.on()
        sleep(1)
        led.off()
        sleep(1)


def weight_sensor_example():
    weight_sensor = WeightSensor(29, 31)
    while True:
        print(weight_sensor.weigh())
        sleep(1)


GPIO.setmode(GPIO.BOARD)
# led_example()
weight_sensor_example()
