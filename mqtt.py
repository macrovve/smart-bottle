import json
import AWSIoTPythonSDK.MQTTLib as AWSIoTPyMQTT

# Define ENDPOINT, CLIENT_ID, PATH_TO_CERT, PATH_TO_KEY, PATH_TO_ROOT, MESSAGE, TOPIC, and RANGE
ENDPOINT = "as1ywgpwk5jyp-ats.iot.us-east-1.amazonaws.com"
CLIENT_ID = "testDevice"
# PATH_TO_CERT = "certificates/a1b23cd45e-certificate.pem.crt"
PATH_TO_CERT = "72e75366bc.cert.pem"
# PATH_TO_KEY = "certificates/a1b23cd45e-private.pem.key"
PATH_TO_KEY = "72e75366bc.private.key"
# PATH_TO_ROOT = "certificates/root.pem"
PATH_TO_ROOT = "root-ca-cert.pem"
MESSAGE = "Hello World"
TOPIC = "test/testing"
RANGE = 20

myAWSIoTMQTTClient = AWSIoTPyMQTT.AWSIoTMQTTClient(CLIENT_ID)
myAWSIoTMQTTClient.configureEndpoint(ENDPOINT, 8883)
myAWSIoTMQTTClient.configureCredentials(PATH_TO_ROOT, PATH_TO_KEY, PATH_TO_CERT)

myAWSIoTMQTTClient.connect()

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
