import asyncio

from greengrasssdk.stream_manager import ExportDefinition
from greengrasssdk.stream_manager import IoTAnalyticsConfig
from greengrasssdk.stream_manager import MessageStreamDefinition
from greengrasssdk.stream_manager import Persistence
from greengrasssdk.stream_manager import StrategyOnFull
from greengrasssdk.stream_manager import StreamManagerException
from greengrasssdk.stream_manager.streammanagerclient import StreamManagerClient


import json
import AWSIoTPythonSDK.MQTTLib as AWSIoTPyMQTT

# Define ENDPOINT, CLIENT_ID, PATH_TO_CERT, PATH_TO_KEY, PATH_TO_ROOT, MESSAGE, TOPIC, and RANGE
# ENDPOINT = "as1ywgpwk5jyp-ats.iot.us-east-1.amazonaws.com"
# CLIENT_ID = "testDevice"
# PATH_TO_CERT = "certificates/a1b23cd45e-certificate.pem.crt"
# PATH_TO_CERT = "72e75366bc.cert.pem"
# PATH_TO_KEY = "certificates/a1b23cd45e-private.pem.key"
# PATH_TO_KEY = "72e75366bc.private.key"
# PATH_TO_ROOT = "certificates/root.pem"
# PATH_TO_ROOT = "root-ca-cert.pem"
# MESSAGE = "Hello World"
# TOPIC = "test/testing"
# RANGE = 20

from configs import IOT_ENDPOINT
from configs import IOT_ENDPOINT_PORT
from configs import PATH_TO_ROOT_CA
from configs import PATH_TO_THING_CERTIFICATE
from configs import PATH_TO_THING_PRIVATE_KEY
from configs import SHADOW_NAME

import logging
# myAWSIoTMQTTClient = AWSIoTPyMQTT.AWSIoTMQTTClient(CLIENT_ID)
# myAWSIoTMQTTClient.configureEndpoint(IOT_ENDPOINT, IOT_ENDPOINT_PORT)
# myAWSIoTMQTTClient.configureCredentials(PATH_TO_ROOT_CA, PATH_TO_THING_PRIVATE_KEY, PATH_TO_THING_CERTIFICATE)

# myAWSIoTMQTTClient.connect()

class BottleMQTTClient(object):
    _logger = logging.getLogger(__name__)
    def __init__(self):
        self.mqtt_client = AWSIoTPyMQTT.AWSIoTMQTTClient(SHADOW_NAME)
        self.mqtt_client.configureEndpoint(IOT_ENDPOINT, IOT_ENDPOINT_PORT)
        self.mqtt_client.configureCredentials(PATH_TO_ROOT_CA, PATH_TO_THING_PRIVATE_KEY, PATH_TO_THING_CERTIFICATE)

    def connect(self):
        self._logger.info("Connecting to MQTT Client...")
        self.mqtt_client.connect()


    def configure(self ):
        pass

# print('Begin Publish')
# for i in range (RANGE):
#     data = "{} [{}]".format(MESSAGE, i+1)
#     message = {"message" : data}
#     myAWSIoTMQTTClient.publish(TOPIC, json.dumps(message), 1)
#     print("Published: '" + json.dumps(message) + "' to the topic: " + "'test/testing'")
#     t.sleep(0.1)
# print('Publish End')

def customCallback(client, userdata, message):
    print("Received a new message: ")
    print(message.payload)
    print("from topic: ")
    print(message.topic)
    print("--------------\n\n")


myAWSIoTMQTTClient.subscribe(TOPIC, 1, customCallback)
# myAWSIoTMQTTClient.disconnect()

while True :
    pass
# todo 试下会多次触发吗

