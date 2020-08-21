import time

import schedule
import logging
import threading

def job():
    print("I'm running on thread %s" % threading.current_thread())


def run_threaded(job_func):
    job_thread = threading.Thread(target=job_func)
    job_thread.start()


def greet(name):
    print('Hello {}'.format(name))



# def job():
#     print("I'm working...")
#
# schedule.every(10).minutes.do(job)
# schedule.every().hour.do(job)
# schedule.every().day.at("10:30").do(job)
# schedule.every().monday.do(job)
# schedule.every().wednesday.at("13:15").do(job)
# schedule.every().minute.at(":17").do(job)
#
# while True:
#     schedule.run_pending()
#     time.sleep(1)



#
# schedule.every().second.do(greet, 'Andrea').tag('daily-tasks', 'friend')
# schedule.every(2).seconds.do(greet, 'John').tag('hourly-tasks', 'friend')
# schedule.every().hour.do(greet, 'Monica').tag('hourly-tasks', 'customer')
schedule.every().second.do(run_threaded, lambda : greet("John")).tag("daily-tasks")
schedule.every(2).seconds.do(run_threaded, lambda : greet("Andrea")).tag("hourly-tasks")

# schedule.every().day.do(greet, 'Derek').tag('daily-tasks', 'guest')

# schedule.clear('daily-tasks')

logger = logging.getLogger()
logger.setLevel(logging.INFO)  # set to logging.DEBUG for additional logging
streamHandler = logging.StreamHandler()
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
streamHandler.setFormatter(formatter)
logger.addHandler(streamHandler)

i = 0
while 1:
    if i == 10:
        schedule.clear('daily-tasks')
    schedule.run_pending()
    time.sleep(1)
    i = i + 1

