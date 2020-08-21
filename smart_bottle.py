import asyncio
import logging
import sched
import threading
from datetime import time, timedelta, date, datetime
from itertools import cycle
from time import sleep
from time import time as now

import schedule

from configs import SMART_BOTTLE_WEIGHT_DETECTION_FREQUENCY
from configs import WEIGHT_SENSOR_MEASURE_DURATION


def run_threaded(job_func):
    job_thread = threading.Thread(target=job_func)
    job_thread.start()


class SmartBottle(object):
    WATER_TYPES = ["Water", "Coke", "Tea", "Cafe"]
    _logger = logging.getLogger(__name__)

    # def __init__(self, led, weight_sensor):
    # TODO try dependency injection way to import weight sensor and led
    # def __init__(self, weight_dout, weight_pd_sck, led_pin):
    #     # TODO switch weight_sensor to GPIOzero device to avoid GPIO management
    #     self.weight_sensor = HX711(weight_dout, weight_pd_sck)
    #
    #     self.weight_sensor.set_reading_format("MSB", "MSB")
    #     self.weight_sensor.set_reference_unit(Configs.WEIGHT_SENSOR_REFERENCE_UNIT)
    #     self.weight_sensor.reset()
    #     self.weight_sensor.tare()
    #
    #     # TODO handle GPIO setting,since HX711 has modified GPIO setting too.
    #     # GPIO.setwarnings(False)
    #     GPIO.setmode(GPIO.BOARD)
    #     GPIO.setup(self.led_pin, GPIO.OUT, initial=GPIO.LOW)
    #
    #     self._shadow_handler = None
    #     self._stream_manager_handler = None
    #     self._auto_sync = False

    def __init__(self, led, weight_sensor, lcd_screen, button):
        self._led = led
        self._weight_sensor = weight_sensor
        self._lcd_screen = lcd_screen
        self._button = button

        self._shadow_handler = None
        self._stream_manager_handler = None
        self._auto_sync = False

        self.weight = 0
        self.water_type = "Water"
        self.schedule = {}
        self.bottle_size = 1000  # 1000 ml
        self.quantity_of_daily_water = 2000

        self.latest_water_remaining = 0  # when hold the bottle, the weight will be 0, so we need another variable to record
        self.weight_sequence = [0]  # the weight sequence in 5 seconds

        ## TODO should load schedule from the cloud shadow.
        self.set_schedule()
        self._button.set_callback(self.button_callback)

        # self._lcd_screen.write_message("Put the bottle")
        # time.sleep(2)
        # self.bottle_weight = self._weight_sensor.weigh()
        # self.water_type = self._shadow_handler.get_water_type_in_the_bottle()
        self.loop = asyncio.get_event_loop()

    def button_callback(self, channel):
        self._logger.info("Button trigger")
        water_type_cycle = cycle(SmartBottle.WATER_TYPES)
        for i in water_type_cycle:
            self._logger.info("{}, {}".format(i, self.water_type))
            if i == self.water_type:
                break
        next_water_type = next(water_type_cycle)
        self.water_type = next_water_type
        if self._shadow_handler:
            self._shadow_handler.set_water_type_in_the_bottle(self.water_type)

        self._lcd_screen.write_drink_type(self.water_type)

    def led_on(self):
        self._led.on()

    def led_off(self):
        self._led.off()

    def weigh(self):
        self.weight = self._weight_sensor.weigh()

        self._lcd_screen.write_weight(self.weight)

        self.weight_sequence.append(self.weight)

        self._logger.info("The newest weight is {}".format(self.weight))
        self._lcd_screen.write_weight(self.weight)

        if self._auto_sync:
            self._sync_to_shadow()
            # self._sync_to_stream()
        return self.weight

    def detect_drink_water(self, interval=10):
        # self._logger.info("Run detection")
        remain_size = int(interval / (SMART_BOTTLE_WEIGHT_DETECTION_FREQUENCY + WEIGHT_SENSOR_MEASURE_DURATION))
        # self._logger.info("Remaining size {}".format(remain_size))
        # self._logger.info("weight sequence {}".format(self.weight_sequence))
        self.weight_sequence = self.weight_sequence[-1 * remain_size:]  # Only keep 10 second weight data

        latest_weight = self.weight_sequence[-1]
        repeat_time = 0
        for i in reversed(self.weight_sequence):
            if abs(i - latest_weight) <= 1:
                repeat_time += 1
            else:
                break

        if repeat_time >= 5 and latest_weight != self.latest_water_remaining:
            if latest_weight > self.latest_water_remaining:
                self._lcd_screen.write_message(
                    "Adding {}ml".format(latest_weight - self.latest_water_remaining, self.water_type))
                self._logger.info(
                    "You have add {} ml {} to the bottle".format(latest_weight - self.latest_water_remaining,
                                                                 self.water_type))
            else:
                self._lcd_screen.write_message(
                    "Drunk {}ml".format(self.latest_water_remaining - latest_weight, self.water_type))
                self._logger.info(
                    "You have drunk {} about {} ml".format(self.latest_water_remaining - latest_weight, self.water_type)
                )
            self.latest_water_remaining = latest_weight

    def _sync_to_shadow(self):
        self._shadow_handler.set_weight(self.weight)

    def _sync_to_stream(self):
        self._stream_manager_handler.append_state(self.weight, self.water_type)

    def set_bottle_size(self, size):
        self.bottle_size = size

    def set_quantity_of_daily_water(self, target):
        self.quantity_of_daily_water = target

    def set_schedule(self, beginning=time(hour=9), end=time(hour=21), interval=timedelta(minutes=45)):
        def add_delta_to_time(time, delta):
            return (datetime.combine(date.min, time) + delta).time()

        duration = datetime.combine(date.min, end) - datetime.combine(date.min, beginning)
        times = int(duration / interval)
        quantity_of_each_time = int(self.quantity_of_daily_water / times)

        for i in range(0, times):
            self.schedule[add_delta_to_time(beginning, i * interval).strftime("%H:%M")] = quantity_of_each_time

    def flash(self, text):
        pass

    def _find_next_alarm_time(self):
        current_datetime = datetime.now() - timedelta(hours=5)
        time_sheet = sorted(self.schedule)

        self._logger.info("Trying to find next alarm time {}".format(time_sheet))
        for i, t in enumerate(time_sheet):
            if current_datetime.time().isoformat() < t:
                next_alert_datetime = datetime.combine(current_datetime.date(), time.fromisoformat(t))
                # self._logger.info("Found the next alarm time {}{}{}", i, t, next_alert_datetime)
                return next_alert_datetime

        # If we have no more alarm today, return tomorrow first alarm
        tomorrow_date = current_datetime.date() + timedelta(days=1)
        tomorrow_first_alert_datetime = datetime.combine(tomorrow_date, time.fromisoformat(time_sheet[0]))
        return tomorrow_first_alert_datetime

    # async def async_alert(self):
    #     next_alert_time = self._find_next_alarm_time()
    #     self._logger.info("The next alarm will be {}".format(next_alert_time))
    #     next_alert_remaining_time_in_second = (datetime.now() - next_alert_time).seconds
    #     self._logger.info("Hey drink more water")

    # async def async_detect_water(self):
    #     return self.detect_drink_water()
    #
    # async def async_weigh(self):
    #     return self.weigh()
    #
    # async def invoke_forever(self, period, corofn, *args):
    #     while True:
    #         then = datetime.now()
    #         # await corofn(*args)
    #         await corofn()
    #         elapsed = datetime.now() - then
    #         await asyncio.sleep(period - elapsed.seconds)

    # def async_start(self):
    #     loop = asyncio.get_event_loop()
    #     loop.create_task(self.invoke_forever(1, self.async_weigh, []))
    #     loop.create_task(self.invoke_forever(5, self.async_detect_water, []))
    #     loop.run_forever()

    def start(self):
        schedule.every(5).seconds.do(run_threaded, self.detect_drink_water)
        schedule.every(1).seconds.do(run_threaded, self.weigh)
        schedule.every(5).seconds.do(run_threaded, self.sync_schedule)
        schedule.every(5).seconds.do(run_threaded, self.sync_water_type)

        self.start_alarm()

        while True:
            schedule.run_pending()
            sleep(1)

    def alarm_handler(self, water):
        print("Hey Drink more water ({}ml)".format(water))
        self._lcd_screen.write_message("To drink {}ml".format(water))
        for i in range(5):
            self.led_on()
            sleep(0.5)
            self.led_off()
            sleep(0.5)

        self._lcd_screen.write_next_drinking_time(self._find_next_alarm_time().strftime("%H:%M"))

    # The correct way here should be the use UTC in the cloud. Then transform into local time zone.
    # But for simplicity
    def start_alarm(self):
        schedule.clear("alarm")
        for k, v in self.schedule.items():
            # TODO try some elegant way, using UTC all the time.
            hour = (int(k[:2]) + 5) % 24
            utc_time = "{:02}".format(hour) + k[2:]
            self._logger.info("Setting alarm at " + utc_time)
            schedule.every().day.at(utc_time).do(run_threaded, lambda: self.alarm_handler(v)).tag("alarm")

        # schedule.every().day.at("03:22").do(run_threaded, lambda : self.alarm_handler(v)).tag("alarm")
        # self._find_next_alarm_time().time()
        self._lcd_screen.write_next_drinking_time(self._find_next_alarm_time().strftime("%H:%M"))

        # self._find_next_alarm_time()

    def sync_water_type(self):
        if self._shadow_handler is None:
            return
        else:
            new_water_type = self._shadow_handler.get_water_type_in_the_bottle()
            if new_water_type != self.water_type:
                self._logger.info("Water type has changed")
                self.water_type = new_water_type

            self._lcd_screen.write_drink_type(self.water_type)

    def sync_schedule(self):
        if self._shadow_handler is None:
            return
        else:
            new_schedule = self._shadow_handler.get_schedules()

            if new_schedule != self.schedule:
                self._logger.info("New schedule is {}, the old schedule is {}".format(new_schedule, self.schedule))
                self.schedule = new_schedule
                self.start_alarm()

    def drink_water(self):
        pass

    def configure_shadow_handler(self, handler):
        self._logger.info("Configuring shadow service...")
        self._shadow_handler = handler

    def enable_auto_sync(self, enable=True):
        if self._shadow_handler is None or self._stream_manager_handler is None:
            raise AttributeError("Miss shadow handler or stream manager handler")
        self._auto_sync = enable

    def configure_stream_manager_handler(self, handler):
        self._logger.info("Configuring Stream Manager service...")
        self._stream_manager_handler = handler

    def test(self):
        scheduler = sched.scheduler(now, sleep)
