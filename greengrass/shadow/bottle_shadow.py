import asyncio
import json
import logging

from configs import IOT_ENDPOINT
from configs import IOT_ENDPOINT_PORT
from configs import PATH_TO_ROOT_CA
from configs import PATH_TO_THING_CERTIFICATE
from configs import PATH_TO_THING_PRIVATE_KEY
from configs import SHADOW_NAME
from greengrass.shadow.shadow_service import ShadowService

STATE = {
    "water_in_the_bottle": int,
    "water_type_in_the_bottle": str,
    "schedules": {
        "15:12": 100,
    }
}


class BottleShadow(object):
    _logger = logging.getLogger(__name__)

    def __init__(self, shadow_name=SHADOW_NAME):
        # In the doc, sometime the Endpoint could be 127.0.0.1 recorded in the ggc-host file
        self.bottle_shadow = ShadowService(
            shadow_name=shadow_name,
            endpoint=IOT_ENDPOINT,
            endpoint_port=IOT_ENDPOINT_PORT,
            root_ca_path=PATH_TO_ROOT_CA,
            private_key_path=PATH_TO_THING_PRIVATE_KEY,
            certificate_path=PATH_TO_THING_CERTIFICATE)

    def get_weight(self):
        return self.bottle_shadow.get_state().get("weight")

    def get_water_type_in_the_bottle(self):
        return self.bottle_shadow.get_state().get("water_type")

    def get_schedules(self):
        return json.loads(self.bottle_shadow.get_state().get("schedules"))

    def set_water_type_in_the_bottle(self, type):
        self.bottle_shadow.update_state({"water_type": type})

    def set_weight(self, weight):
        self.bottle_shadow.update_state({"weight": weight})

    def replace_schedules(self, schedules):
        self.bottle_shadow.update_state({"schedules": json.dumps(schedules)})

    def remove_schedule(self, time_):
        current_schedules = self.get_schedules()
        try:
            del current_schedules[time_]
            self.replace_schedules(current_schedules)
        except KeyError as ke:
            self._logger.info("{} is not exist in the schedule {}".format(time_, current_schedules.keys()))

    def add_schedule(self, time, water):
        current_schedules = self.get_schedules()
        # self._logger.info(current_schedules)
        current_schedules[time] = water
        # self._logger.info(current_schedules)
        self.replace_schedules(current_schedules)


async def main():
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)  # set to logging.DEBUG for additional logging
    streamHandler = logging.StreamHandler()
    formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    streamHandler.setFormatter(formatter)
    logger.addHandler(streamHandler)
    shadow = BottleShadow()

    # There is a bug that some of schedule may miss because we only update state when we receive delta or send get request.
    # shadow.add_schedule("06:44", "100")
    # shadow.add_schedule("11:14", "117")
    # shadow.add_schedule("04:12", "124")
    # shadow.remove_schedule("3:23")
    # shadow.remove_schedule("12:00")
    # shadow.set_water_type_in_the_bottle("Coke")
    shadow.bottle_shadow.update_state({
        "weight": 0,
        "schedules": "{\"13:00\": \"130\", \"14:00\": \"140\", \"14:17\": \"124\", \"03:23\": \"100\", \"06:44\": \"100\"}",
        "water_type": "Coke"
    })

    while True:
        shadow.get_schedules()
        await asyncio.sleep(1)

    # while True:
    #     bottle_shadow.set_water_in_the_bottle(10)
    #     time.sleep(1)
    #     print(bottle_shadow.get_water_in_the_bottle())


if __name__ == '__main__':
    asyncio.run(main())
