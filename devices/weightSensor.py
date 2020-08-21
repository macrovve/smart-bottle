from datetime import datetime
from datetime import timedelta

import RPi.GPIO as GPIO

from devices.hx711 import HX711

from configs import WEIGHT_SENSOR_MEASURE_DURATION

class WeightSensor(object):
    def __init__(self, dout, pd_sck, mode=GPIO.BOARD, reference_unit=427):
        self._hx711 = HX711(dout, pd_sck, mode)
        self._hx711.set_reading_format("MSB", "MSB")
        self._hx711.set_reference_unit(reference_unit)

        self.reset()
        self.tare()

    def reset(self):
        self._hx711.reset()

    def weigh(self, duration=WEIGHT_SENSOR_MEASURE_DURATION):
        weight = []
        start_from = datetime.now()
        end_until = start_from + timedelta(seconds=duration)
        while datetime.now() < end_until:
            weight.append(max(0, int(self._hx711.get_weight(5))))

        return int(sum(weight) / len(weight))
        # return max(0, int(self._hx711.get_weight(5)))

    def tare(self):
        self._hx711.tare()
