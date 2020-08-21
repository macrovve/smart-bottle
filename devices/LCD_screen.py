from RPLCD.i2c import CharLCD
import threading

# lcd = CharLCD("PCF8574", 0x27)


class LCDScreen(CharLCD):
    def __init__(self):
        super().__init__("PCF8574", 0x27, rows=2, cols=16)
        self._drink_type = ""
        self._weight = "0"
        self._next_drinking_time = ""
        self._message = ""
        self.clear()
        self._value_lock = threading.Lock()

    def flush(self):
        self.clear()
        # template = "{:16msg}\n\r{weight} {drink_type} {next_drinking_time}"

        template = "{:16}\n\r{:4} {:5} {:5}"
        # str = template.format(self._message, self._weight, self._drink_type, self._next_drinking_time)
        # print(str)
        super().write_string(template.format(self._message, self._weight, self._drink_type, self._next_drinking_time))
        # super().write_string(template.format(msg=self._message,
        #                                      weight=self._weight,
        #                                      next_drinking_time=self._next_drinking_time,
        #                                      drink_type=self._drink_type))

    def write_weight(self, weight):
        self._weight = weight
        with self._value_lock:
            self.flush()

    def write_drink_type(self, drink_type):
        self._drink_type = drink_type
        with self._value_lock:
            self.flush()

    def write_next_drinking_time(self, next_drinking_time):
        self._next_drinking_time = next_drinking_time
        with self._value_lock:
            self.flush()

    def write_message(self, message):
        self._message = message
        with self._value_lock:
            self.flush()


if __name__ == "__main__":
    lcd = LCDScreen()
    lcd.clear()
