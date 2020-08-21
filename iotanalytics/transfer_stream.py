import asyncio
import logging
import random
import time
import json

from greengrasssdk.stream_manager import (
    ExportDefinition,
    KinesisConfig,
    MessageStreamDefinition,
    ReadMessagesOptions,
    ResourceNotFoundException,
    StrategyOnFull,
    StreamManagerClient,
    IoTAnalyticsConfig
)


# {"state":{"desired":{"property":' + '"' + str(int(weight)) + '"}}}

def main(logger):
    try:
        stream_name = "SomeStream"
        kinesis_stream_name = "MyKinesisStream"

        # Create a client for the StreamManager
        client = StreamManagerClient("127.0.0.1")

        # Try deleting the stream (if it exists) so that we have a fresh start
        try:
            client.delete_message_stream(stream_name=stream_name)
        except ResourceNotFoundException:
            pass

        logger.info("Start to set export from Local to IoT Analytics")
        exports = ExportDefinition(iot_analytics=[
            IoTAnalyticsConfig(identifier="IoTAnalyticsExport" + stream_name, iot_channel="water_channel")])
        # exports = ExportDefinition(
        #     kinesis=[KinesisConfig(identifier="KinesisExport" + stream_name, kinesis_stream_name=kinesis_stream_name)]
        # )
        client.create_message_stream(
            MessageStreamDefinition(
                name=stream_name, strategy_on_full=StrategyOnFull.OverwriteOldestData, export_definition=exports
            )
        )

        # Append two messages and print their sequence numbers
        logger.info(
            "Successfully appended message to stream with sequence number %d",
            # client.append_message(stream_name, '"{"state":{"desired":{"property":' + '"' + str(
            #     random.randint(0, 199)) + '"}}}"'.encode("utf-8")),
            # client.append_message(stream_name, json.dumps({"state": "10"}))
            client.append_message(stream_name, '{"state":"10"}'.encode("utf-8"))
        )
        # logger.info(
        #     "Successfully appended message to stream with sequence number %d",
        #     # client.append_message(stream_name, '{"state":{"desired":{"property":' + '"' + str(
        #     #     int(random.randint(-100, 0))) + '"}}}'.encode("utf-8")),
        #     client.append_message(stream_name, json.dumps({"state": -10})))
        #

        # Try reading the two messages we just appended and print them out
        logger.info(
            "Successfully read 2 messages: %s",
            client.read_messages(stream_name, ReadMessagesOptions(min_message_count=1, read_timeout_millis=1000)),
        )

        logger.info("Now going to start writing random integers between 0 and 1000 to the stream")
        # Now start putting in random data between 0 and 1000 to emulate device sensor input
        while True:
            logger.debug("Appending new random integer to stream")
            # client.append_message(stream_name, '{"state":{"desired":{"property":' + '"' + str(
            #     int(random.randint(1000, 10000))) + '"}}}'.encode("utf-8"))
            # client.append_message(stream_name, json.dumps({"state": 100}))
            client.append_message(stream_name, '{"state":"100"}'.encode("utf-8"))
            client.append_message(stream_name, '{"state":"-100"}'.encode("utf-8"))

            # client.append_message(stream_name, random.randint(0, 1000).to_bytes(length=4, signed=True, byteorder="big"))
            time.sleep(1)

    except asyncio.TimeoutError:
        logger.exception("Timed out while executing")
    except Exception:
        logger.exception("Exception while running")


def function_handler(event, context):
    return


logging.basicConfig(level=logging.INFO)
# Start up this sample code
main(logger=logging.getLogger())
