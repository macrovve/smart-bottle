import os
import logging

logger = logging.getLogger(__name__)

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))  # project root
WEIGHT_SENSOR_DOUT = 29
WEIGHT_SENSOR_PD_SCK = 31
WEIGHT_SENSOR_MEASURE_DURATION = 0.25
LED_PIN = 12
WEIGHT_SENSOR_REFERENCE_UNIT = 427
BUTTON_PIN = 15

GGC_MAX_DISCOVERY_RETRIES = 10  # MAX tries at discovery before giving up
GGC_GROUP_PATH = os.path.join(ROOT_DIR, "groupCA")  # directory storing discovery info
GGC_CA_PATH = os.path.join(GGC_GROUP_PATH, "root-ca.crt")  # stores GGC CA cert
GGC_HOST_PATH = os.path.join(GGC_GROUP_PATH, "ggc-host")  # stores GGC host address

IOT_ENDPOINT = "as1ywgpwk5jyp-ats.iot.us-east-1.amazonaws.com"
IOT_ENDPOINT_PORT = 8883

# TODO what difference between from GCC_CA_NAME and ROOT_CA_PATH, are they same?
PATH_TO_ROOT_CA = os.path.join(ROOT_DIR, "root-ca-cert.pem")
PATH_TO_THING_CERTIFICATE = os.path.join(ROOT_DIR, "72e75366bc.cert.pem")
PATH_TO_THING_PRIVATE_KEY = os.path.join(ROOT_DIR, "72e75366bc.private.key")
THING_NAME = "Weight_Sensor"

SHADOW_NAME = "Weight_Sensor"

STREAM_MANAGER_OUTPUT_IOT_CHANNEL = "water_channel"
STREAM_NAME = "BOTTLE_STREAM"

SMART_BOTTLE_WEIGHT_DETECTION_FREQUENCY = 0.5


logger.info("The current project root is ", ROOT_DIR)



